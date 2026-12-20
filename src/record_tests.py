import io
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "docs" / "test-results.md"


def run_suite():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    return result, stream.getvalue()


def format_markdown(result, output, moment):
    status = "PASSED" if result.wasSuccessful() else "FAILED"
    return "\n".join(
        [
            "# Test Results",
            "",
            f"Run time (UTC): {moment.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "Command: `python src/record_tests.py` (runs `python -m unittest discover -s tests`)",
            "",
            f"- Tests run: {result.testsRun}",
            f"- Failures: {len(result.failures)}",
            f"- Errors: {len(result.errors)}",
            f"- Result: {status}",
            "",
            "## Output",
            "",
            "```text",
            output.rstrip(),
            "```",
            "",
        ]
    )


def main():
    result, output = run_suite()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        format_markdown(result, output, datetime.now(timezone.utc)), encoding="utf-8"
    )
    print(f"Ran {result.testsRun} tests, success: {result.wasSuccessful()}. Saved to {OUTPUT_PATH}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
