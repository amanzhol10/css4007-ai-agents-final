import json
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path

from openai import APIConnectionError, OpenAIError, RateLimitError

from llm_client import LLMError, get_client
from tool_registry import execute_tool, tool_definitions

LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "tool_calls.jsonl"
MAX_STEPS = 5
MAX_TOOL_CALLS_PER_STEP = 5
MAX_QUESTION_LENGTH = 500
MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 1.0
RETRYABLE_ERRORS = (APIConnectionError, RateLimitError)
REASONING_EFFORT = "none"

SYSTEM_PROMPT = (
    "You are an assistant that answers questions about university courses, exam dates and deadlines. "
    "Always use the provided tools to get course data. "
    "Use get_course_info for titles, credits and exam dates, and list_deadlines for deadlines. "
    "Call days_until only when the user explicitly asks how many days remain until, or have passed since, a date. "
    "Do not call days_until for questions that only ask for a date or a list of dates. "
    "Never guess or invent course data. "
    "If a tool returns an error, explain clearly to the user what went wrong. "
    "If the question is not about courses, exam dates or deadlines, say that you can only help with those topics. "
    "Today's date is {today}."
)


def log_event(event, path=LOG_PATH):
    record = {"time": datetime.now(timezone.utc).isoformat(), **event}
    try:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass


def handle_tool_call(call, log_path=LOG_PATH):
    name = call.function.name
    raw_arguments = call.function.arguments
    try:
        arguments = json.loads(raw_arguments) if raw_arguments else {}
    except json.JSONDecodeError:
        arguments = raw_arguments
        result = {"error": "Tool arguments are not valid JSON"}
    else:
        result = execute_tool(name, arguments)
    log_event(
        {"event": "tool_call", "tool": name, "arguments": arguments, "result": result},
        log_path,
    )
    return result


def assistant_message(message):
    return {
        "role": "assistant",
        "content": message.content,
        "tool_calls": [
            {
                "id": call.id,
                "type": "function",
                "function": {
                    "name": call.function.name,
                    "arguments": call.function.arguments,
                },
            }
            for call in message.tool_calls
        ],
    }


def create_with_retry(client, log_path, sleep, **kwargs):
    for attempt in range(MAX_RETRIES + 1):
        try:
            return client.chat.completions.create(**kwargs)
        except RETRYABLE_ERRORS as e:
            if attempt == MAX_RETRIES:
                raise
            log_event(
                {"event": "retry", "attempt": attempt + 1, "error": str(e)},
                log_path,
            )
            sleep(RETRY_DELAY_SECONDS * (2**attempt))


def run_agent(
    question,
    client=None,
    model=None,
    max_steps=MAX_STEPS,
    log_path=LOG_PATH,
    sleep=time.sleep,
):
    if not isinstance(question, str) or not question.strip():
        raise LLMError("Question must be a non-empty string")
    question = question.strip()
    if len(question) > MAX_QUESTION_LENGTH:
        raise LLMError(f"Question is too long (maximum {MAX_QUESTION_LENGTH} characters)")
    model = model or os.getenv("LLM_MODEL")
    if not model:
        raise LLMError("LLM_MODEL is not set")
    client = client or get_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(today=date.today().isoformat())},
        {"role": "user", "content": question},
    ]
    log_event({"event": "question", "question": question}, log_path)
    for _ in range(max_steps):
        try:
            response = create_with_retry(
                client,
                log_path,
                sleep,
                model=model,
                messages=list(messages),
                tools=tool_definitions(),
                extra_body={"reasoning_effort": REASONING_EFFORT},
            )
        except OpenAIError as e:
            log_event({"event": "error", "error": str(e)}, log_path)
            raise LLMError(f"LLM request failed: {e}") from e
        message = response.choices[0].message
        tool_calls = getattr(message, "tool_calls", None)
        if not tool_calls:
            if not message.content or not message.content.strip():
                raise LLMError("LLM returned an empty answer")
            answer = message.content.strip()
            log_event({"event": "answer", "answer": answer}, log_path)
            return answer
        if len(tool_calls) > MAX_TOOL_CALLS_PER_STEP:
            log_event({"event": "error", "error": "too many tool calls in one step"}, log_path)
            raise LLMError("Agent stopped: too many tool calls in one step")
        messages.append(assistant_message(message))
        for call in tool_calls:
            result = handle_tool_call(call, log_path)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
    log_event({"event": "error", "error": "step limit reached"}, log_path)
    raise LLMError("Agent stopped: too many tool-calling steps")
