# Semester Week 14 Progress Report

## Completed Work

No development was committed during the Week 14 reporting window (2026-11-30 to 2026-12-06). The Week 14 goals (complete tool-calling workflow and tool error handling) were already implemented in Week 13. On 2026-12-13 I documented that workflow in docs/tool-calling-workflow.md: tool definitions, the step-by-step workflow, the error handling table and tool execution examples. This work was done after the window and is not backdated; the commit has its real date.

## Important Commits

- Commit hash: c12556d
- Description: Document tool-calling workflow and error handling (committed on 2026-12-13, after the Week 14 window)
- Link: https://github.com/amanzhol10/css4007-ai-agents-final/commit/c12556d

## Current Functionality

The agent lets the LLM choose among three tools, validates the arguments, executes the tools, returns structured results or errors to the model and logs every call. The workflow and error handling are documented.

## Problems Encountered

I did not work on the project during this reporting window and missed it.

## Solutions

I documented the finished workflow, continued with reliability work in Week 15 and plan regular commits in Weeks 16 and 17.

## What I Learned

How to describe a tool-calling workflow so it can be explained and checked: what the model decides, what the application validates and executes, and what happens at each failure point.

## Next Week

Add retries and request limits, an evaluation script and more tests (Week 15).
