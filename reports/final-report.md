# Final Report

## Fork URL and Final Commit Hash

Fork URL: https://github.com/amanzhol10/css4007-ai-agents-final

Final commit hash: FINAL_COMMIT_HASH

## Demonstrated Level and Functionality

Level C. The application is a Course Deadlines Assistant: an LLM agent that chooses and uses tools to answer questions about courses, exam dates and deadlines.

| C-level requirement | Where it is implemented |
|---|---|
| Real LLM integration, prompts | src/llm_client.py, src/agent.py (system prompt) |
| At least two meaningful tools (three implemented) | src/tools.py: get_course_info, list_deadlines, days_until |
| Tools registered with the LLM, LLM decides which to call | src/tool_registry.py (schemas), src/agent.py (the model returns the tool call) |
| Real tool execution, results returned to the LLM | src/agent.py: handle_tool_call and the tool messages |
| Answer based on tool results, no invented data | system prompt plus structured tool results and error results |
| Requests that do not need tools | the model answers directly; covered by a test and an evaluation case |
| Argument validation | src/tool_registry.py: validate_arguments; value checks in src/tools.py |
| Failed tools and unavailable information | error results for unknown courses, invalid input, data file errors and tool exceptions |
| At least eight tests (more implemented) | tests/test_tools.py, tests/test_agent.py, tests/test_reliability.py |
| Tool execution logs | logs/tool_calls.jsonl written by src/agent.py |

## Setup and Execution

Python 3.10 or newer. Create a virtual environment, install `requirements.txt`, copy `.env.example` to `.env` and set `LLM_API_KEY` and `LLM_MODEL` (gpt-6-luna). Run `python src/main.py "your question"`. Run the tests with `python -m unittest discover -s tests` or `python src/record_tests.py`, and the evaluation with `python src/evaluate.py`. The full instructions are in README.md.

## Architecture and Decisions

Flow: user question, LLM with tool schemas, tool call, argument validation, tool execution, result back to the LLM, final answer.

Decisions:

- Python with the OpenAI SDK and the chat completions API with function tools.
- reasoning_effort is set to none: the API rejected function tools together with reasoning for gpt-6-luna, and reasoning is not needed to choose between three simple tools.
- Course data is a local JSON file, which keeps tools deterministic and easy to test.
- Tools return structured dictionaries and report problems as `{"error": ...}` instead of raising exceptions, so the model can explain the problem to the user.
- Arguments are validated twice: against the schema in the registry and by value in the tools.
- days_until is a tool because language models are unreliable at date arithmetic; today's date is also given in the system prompt.
- Retries only for temporary errors (connection and rate limit); invalid requests fail immediately.
- Limits on question length, tool calls per response and total steps prevent runaway loops.
- The unit tests use a fake LLM client so they are free, fast and deterministic.

## Evaluation Results and Limitations

The unit test suite and its recorded output are in docs/test-results.md. The evaluation with the real model is in docs/evaluation-results.md.

Summary: EVAL_SUMMARY

Limitations: the data is a small mock data set; the evaluation has only a few example questions; the real model is not deterministic, so results can vary between runs; the agent has no authentication and no memory between questions; days_until uses the date of the computer that runs the program.

## Tool Selection Evidence (C/A)

The tools are selected by the model, not by text matching. The evidence is:

- Tool schemas sent to the model: src/tool_registry.py and docs/tool-calling-workflow.md.
- Execution logs of real runs: logs/tool_calls.jsonl (question, tool, arguments, result, answer).
- Evaluation table comparing the expected tools with the tools the model actually called for each example question, including a question that needs no tool and a question about an unknown course: docs/evaluation-results.md.
- Tests with a fake model that check what the application does with each kind of tool call, including invalid ones.

## State, Multi-step Trace, and Guardrails (A)

Not applicable: this is a level C project. The agent does support several tool calls in a row (for example list_deadlines followed by days_until), limited by a step limit.

## Research Paper and Presentation (A)

Not applicable: this is a level C project.

## AI Assistance Disclosure

I used an AI assistant (Claude by Anthropic, in a chat) during the whole project. It was used to plan the project and the weekly work, to generate the first versions of the source code, the unit tests, the evaluation and test-recording scripts and the documentation and report drafts, and to explain error messages such as the reasoning_effort API error. I ran the code and the tests on my computer, fixed the problems that appeared, ran the evaluation with the real model, checked the reports against my commit history and I am responsible for understanding and explaining the implementation.
