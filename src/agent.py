import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

from openai import OpenAIError

from llm_client import LLMError, get_client
from tool_registry import execute_tool, tool_definitions

LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "tool_calls.jsonl"
MAX_STEPS = 5
REASONING_EFFORT = "none"

SYSTEM_PROMPT = (
    "You are an assistant that answers questions about university courses, exam dates and deadlines. "
    "Always use the provided tools to get course data and to calculate the days remaining. "
    "Never guess or invent course data. "
    "If a tool returns an error, explain clearly to the user what went wrong. "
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


def run_agent(question, client=None, model=None, max_steps=MAX_STEPS, log_path=LOG_PATH):
    if not isinstance(question, str) or not question.strip():
        raise LLMError("Question must be a non-empty string")
    model = model or os.getenv("LLM_MODEL")
    if not model:
        raise LLMError("LLM_MODEL is not set")
    client = client or get_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(today=date.today().isoformat())},
        {"role": "user", "content": question.strip()},
    ]
    log_event({"event": "question", "question": question.strip()}, log_path)
    for _ in range(max_steps):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=list(messages),
                tools=tool_definitions(),
                extra_body={"reasoning_effort": REASONING_EFFORT},
            )
        except OpenAIError as e:
            raise LLMError(f"LLM request failed: {e}") from e
        message = response.choices[0].message
        tool_calls = getattr(message, "tool_calls", None)
        if not tool_calls:
            if not message.content:
                raise LLMError("LLM returned an empty answer")
            answer = message.content.strip()
            log_event({"event": "answer", "answer": answer}, log_path)
            return answer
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
    raise LLMError("Agent stopped: too many tool-calling steps")