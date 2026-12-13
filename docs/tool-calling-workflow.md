# Tool-Calling Workflow

This document describes how the Course Deadlines Assistant lets the LLM choose and use tools, and how errors are handled at each stage.

## Tool definitions

The tools are registered in `src/tool_registry.py` with JSON schemas that are sent to the model with every request.

| Tool | Purpose | Required argument | Result |
|---|---|---|---|
| get_course_info | Title, credits and exam date of a course | course_id (string, for example AI101) | course_id, title, credits, exam_date |
| list_deadlines | All deadlines of a course in chronological order | course_id (string) | course_id, deadlines |
| days_until | Days from today to a date, negative if the date is in the past | target_date (string, YYYY-MM-DD) | date, days |

Every schema sets `additionalProperties` to false, so unexpected arguments are rejected.

## Workflow

1. `run_agent` validates the question (non-empty, at most 500 characters) and builds the messages: a system prompt with today's date and the user question.
2. The model receives the question and the tool schemas and either answers directly or requests one or more tool calls with a tool name and JSON arguments. The application does not choose tools by matching text.
3. For every requested call `handle_tool_call` parses the JSON arguments and `execute_tool` validates them against the schema (known tool, object type, required arguments, no extra arguments, string types).
4. A valid call is executed. The tool itself validates the values (course ID format, date format, real calendar date) and returns a structured result or `{"error": "..."}`.
5. The result is sent back to the model as a tool message. The model may request more tools (for example list_deadlines and then days_until) or write the final answer from the returned data.
6. The loop stops when the model answers without a tool call or when the step limit (5) is reached.
7. Each question, tool call with arguments and result, retry, error and answer is appended to `logs/tool_calls.jsonl`.

## Error handling

| Situation | Behavior |
|---|---|
| Arguments are not valid JSON | The tool is not executed; an error result is returned to the model |
| Unknown tool name, missing, extra or wrong-type argument | Rejected by validation; an error result is returned to the model |
| Unknown course, invalid course ID, invalid date | The tool returns `{"error": "..."}`; the model explains the problem to the user |
| Exception inside a tool | Caught; `{"error": "Tool ... failed: ..."}` is returned to the model |
| Missing or broken data file | The tool returns an error result |
| API failure | Wrapped into a clear `LLMError` message |
| Too many steps or too many tool calls in one response | The agent stops with an error |

## Tool execution examples

Tool results for sample inputs (reference date 2026-12-13):

```
get_course_info("AI101")        -> {"course_id": "AI101", "title": "Artificial Intelligence", "credits": 5, "exam_date": "2026-12-15"}
get_course_info("CS999")        -> {"error": "Course not found"}
get_course_info("hello world")  -> {"error": "course_id must look like AI101"}
list_deadlines("ML201")         -> {"course_id": "ML201", "deadlines": ["2026-12-12", "2026-12-18"]}
days_until("2026-12-20")        -> {"date": "2026-12-20", "days": 7}
days_until("15.12.2026")        -> {"error": "date must be in YYYY-MM-DD format"}
```

Evidence that the model selects the tools is produced by `python src/evaluate.py`, which compares the tools the model called with the expected tools for each example question and saves the table to `docs/evaluation-results.md`.
