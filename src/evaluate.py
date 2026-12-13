import json
import os
import sys
import tempfile
from pathlib import Path

from agent import run_agent
from llm_client import LLMError

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "docs" / "evaluation-results.md"

CASES = [
    ("When is the AI101 exam?", ["get_course_info"]),
    ("How many credits does ML201 have?", ["get_course_info"]),
    ("What are the deadlines for DB301?", ["list_deadlines"]),
    ("How many days until 2026-12-20?", ["days_until"]),
    ("How many days until the next deadline in ML201?", ["list_deadlines", "days_until"]),
    ("How many credits does CS999 have?", ["get_course_info"]),
    ("Tell me a joke about cats.", []),
]


def tools_from_log(log_path):
    names = []
    path = Path(log_path)
    if not path.exists():
        return names
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("event") == "tool_call":
                names.append(event["tool"])
    return names


def evaluate_case(question, expected, client=None, model=None):
    with tempfile.TemporaryDirectory() as tmp:
        log_path = os.path.join(tmp, "log.jsonl")
        try:
            answer = run_agent(question, client=client, model=model, log_path=log_path)
            error = None
        except LLMError as e:
            answer = ""
            error = str(e)
        used = tools_from_log(log_path)
    passed = error is None and set(used) == set(expected)
    return {
        "question": question,
        "expected": expected,
        "used": used,
        "passed": passed,
        "answer": answer,
        "error": error,
    }


def run_cases(cases=CASES, client=None, model=None):
    return [evaluate_case(q, expected, client, model) for q, expected in cases]


def clean(text):
    return " ".join(str(text).replace("|", "/").split())


def format_markdown(results):
    passed = sum(1 for r in results if r["passed"])
    lines = [
        "# Evaluation Results",
        "",
        f"Passed {passed} of {len(results)} cases.",
        "",
        "| # | Question | Expected tools | Tools used | Result | Answer or error |",
        "|---|---|---|---|---|---|",
    ]
    for index, r in enumerate(results, start=1):
        expected = ", ".join(r["expected"]) or "none"
        used = ", ".join(r["used"]) or "none"
        status = "PASS" if r["passed"] else "FAIL"
        detail = clean(r["error"] if r["error"] else r["answer"])[:200]
        lines.append(
            f"| {index} | {clean(r['question'])} | {expected} | {used} | {status} | {detail} |"
        )
    return "\n".join(lines) + "\n"


def main():
    results = run_cases()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(format_markdown(results), encoding="utf-8")
    passed = sum(1 for r in results if r["passed"])
    print(f"Passed {passed} of {len(results)} cases. Results saved to {OUTPUT_PATH}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
