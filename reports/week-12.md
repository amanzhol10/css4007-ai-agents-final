# Semester Week 12 Progress Report

## Completed Work

Implemented the core project functions in src/tools.py: get_course_info, list_deadlines and days_until, with a shared course data file (data/courses.json). All functions return structured dictionaries and report problems as {"error": "..."} instead of raising exceptions. Added input validation (course ID format and type, strict YYYY-MM-DD dates, real calendar dates) and handling of a missing or broken data file. Added a demo script (src/demo.py) and the first unit tests in tests/test_tools.py.

## Important Commits

- Commit hash: 85cb7b5
- Description: Add course data and core tool functions with validation
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/85cb7b5

- Commit hash: 7a42ab4
- Description: Add unit tests for core tools
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/7a42ab4

## Current Functionality

The three functions work on their own and return predictable structured results. Unknown courses, invalid course IDs, wrong types, invalid dates and data file errors return clear error dictionaries. The unit tests cover valid input, unknown input, invalid input, sorting, past dates and data file failures. The functions are not yet connected to the LLM; that is the Week 13 work.

## Problems Encountered

Minor difficulty setting up the new files and running the tests in the correct project folder.

## Solutions

Opened the correct project folder in VS Code, activated the virtual environment and ran the tests from the project root with python -m unittest discover -s tests -v.

## What I Learned

Why tools should return structured data with an explicit error field so the LLM can build an answer from them and not invent values. Why dates should be validated strictly and why days_until accepts an optional today argument, which makes the function testable without depending on the real current date. How to test file-dependent code with a temporary data file.

## Next Week

Register the three functions as LLM tools with JSON schemas, implement LLM tool selection and the execution loop, validate tool arguments received from the model, return tool results to the LLM and log every tool call.
