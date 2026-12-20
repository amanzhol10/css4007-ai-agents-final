# Semester Week 15 Progress Report

## Completed Work

Improved the reliability of the agent. Added automatic retries with growing delay for temporary API failures (connection errors and rate limits), while other API errors fail immediately with a clear message. Added limits: maximum question length, maximum number of tool calls in one model response and the existing step limit, all logged. Rejected whitespace-only model answers. Updated the system prompt so the model refuses topics unrelated to courses. Wrote an evaluation script (src/evaluate.py) that runs example questions through the real agent, checks which tools the model selected and saves the results table to docs/evaluation-results.md. Added 14 reliability and evaluation tests in tests/test_reliability.py.

## Important Commits

- Commit hash: 8224239
- Description: Add retries, request limits and error logging to the agent
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/8224239

- Commit hash: 7325216
- Description: Add evaluation script for tool selection
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/7325216

- Commit hash: 3ec52ae
- Description: Add reliability and evaluation tests
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/3ec52ae

## Current Functionality

The agent survives temporary network and rate limit failures, rejects invalid or oversized input before calling the API, stops on runaway tool-calling, and logs retries, errors, tool calls and answers to logs/tool_calls.jsonl. The evaluation script produces docs/evaluation-results.md with the tools the model chose for each example question. The project now has 49 automated tests.

## Problems Encountered

A temporary connection error occurred during one of the real API requests, which showed that the agent had no protection against short network failures. Also, the new reliability tests failed to import because the httpx library was missing in my virtual environment.

## Solutions

I added automatic retries with a growing delay for connection and rate limit errors, limited the number of retries and added tests that simulate these failures with a fake client. I installed httpx and added it to requirements.txt so the tests run on any machine.

## What I Learned

Which API failures are worth retrying (temporary network and rate limit errors) and which are not (invalid requests), why retry delays grow exponentially, and why every limit and failure should be logged so behavior can be explained afterwards. I also learned how to evaluate tool selection by comparing the tools the model actually called with the expected ones.

## Next Week

Run the full test suite and the evaluation script with the real model, record the results, analyze any failed cases, improve the system prompt or tool descriptions where the model chose wrongly, and update the documentation and README for the final submission.
