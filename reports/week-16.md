# Semester Week 16 Progress Report

## Completed Work

Ran the full test suite and recorded the results in docs/test-results.md with a new script (src/record_tests.py). Ran the evaluation script with the real model and saved the results in docs/evaluation-results.md. The first evaluation passed 5 of 7 cases. The two failures (the exam date question and the deadlines question) were caused by an unnecessary extra call to days_until; the answers were correct, but the model used a tool the question did not need. I restricted days_until in the system prompt to questions that explicitly ask about days remaining or passed, and the second evaluation passed 7 of 7 cases. The initial results are kept in docs/evaluation-results-initial.md.

## Important Commits

- Commit hash: 5b5ee00
- Description: Add test result recording script and recorded results
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/5b5ee00

- Commit hash: 652eacd
- Description: Record evaluation results with the real model
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/652eacd

## Current Functionality

The agent answers course questions with tools chosen by the LLM, validates arguments, handles tool and API errors, retries temporary failures and logs all calls. The test suite (49 tests) passes and the evaluation results are recorded.

## Problems Encountered

The first evaluation with the real model passed only 5 of 7 cases. The answers were correct, but for the exam date question and the deadlines question the model made an unnecessary extra call to days_until, so the tools it used did not match the expected tools. Also, my first attempt to record the test results ran outside the project's virtual environment, so the required packages were missing and only 18 tests ran with a failed result.

## Solutions

I kept the first results in docs/evaluation-results-initial.md as evidence and restricted days_until in the system prompt to questions that explicitly ask how many days remain or have passed, then repeated the evaluation. For the test results I activated the virtual environment and ran the recording script again, and all 49 tests passed.

## What I Learned

How to evaluate an agent in two ways: unit tests with a fake model verify the application logic, and an evaluation with the real model verifies that the model really chooses the right tools. I also learned to read failed cases to decide whether the problem is in the prompt, in the tool descriptions or in the code.

## Next Week

Finalize the documentation: the final README, reports/final-report.md with the AI assistance disclosure, the final commit hash and preparation for the demonstration and defense.
