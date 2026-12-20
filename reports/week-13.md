# Semester Week 13 Progress Report

## Completed Work

Connected the three tools to the LLM. Created a tool registry (src/tool_registry.py) with JSON schemas for get_course_info, list_deadlines and days_until, argument validation against the schema and safe tool execution. Implemented the agent loop (src/agent.py): the model receives the tool definitions and chooses which tool to call, the application validates and executes the call, the result is returned to the model, and the model writes the final answer. Added a step limit, JSONL logging of questions, tool calls, results and answers, and wrapped API failures into clear errors. Updated src/main.py to use the agent. Added 18 tests with a mocked LLM client in tests/test_agent.py.

## Important Commits

- Commit hash: 71b3ab8
- Description: Add tool registry with schemas and argument validation
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/71b3ab8

- Commit hash: 7b1c23d
- Description: Add agent loop with LLM tool selection and logging
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/7b1c23d

- Commit hash: b2a81d9
- Description: Add agent tests with mocked LLM client
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/b2a81d9

## Current Functionality

The application answers questions about courses by letting the LLM choose the tools. For example, "When is the AI101 exam?" makes the model call get_course_info and answer from the returned data, and a question about days until a deadline can use list_deadlines and days_until in sequence. Invalid tool arguments, unknown tools, unparseable arguments, unknown courses and API failures are handled without crashing. Every tool call is logged to logs/tool_calls.jsonl.

## Problems Encountered

The first real API request failed with a 400 error: function tools are not supported with reasoning enabled for gpt-6-luna in the chat completions endpoint. There was also a temporary connection error on one request.

## Solutions

Following the error message, I set reasoning_effort to none in the request and added a test that checks this parameter is sent. Reasoning is not needed for choosing between three simple tools. The connection error disappeared when the request was repeated.

## What I Learned

How tool calling works end to end: the schemas describe the tools to the model, the model returns a tool name and JSON arguments, my code must validate these arguments before executing anything, and the tool result goes back as a tool message so that the final answer is grounded in real data. I also learned why the agent loop needs a maximum number of steps and why tests use a fake LLM client to check tool selection and error paths without calling the real API.

## Next Week

Complete the tool-calling workflow and improve tool error handling: test the real model on the example requests and edge cases, improve the system prompt where the model chooses wrongly, document the tool definitions and execution examples, and add more tests for failure scenarios.
