import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace

import httpx
from openai import APIConnectionError, OpenAIError, RateLimitError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import agent
import evaluate
from llm_client import LLMError


class FakeCompletions:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class FakeClient:
    def __init__(self, responses):
        self.chat = SimpleNamespace(completions=FakeCompletions(responses))


def text_response(text):
    message = SimpleNamespace(content=text, tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def tool_response(name, arguments, call_id="call_1"):
    call = SimpleNamespace(
        id=call_id, function=SimpleNamespace(name=name, arguments=arguments)
    )
    message = SimpleNamespace(content=None, tool_calls=[call])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def multi_tool_response(count):
    calls = [
        SimpleNamespace(
            id=f"call_{i}",
            function=SimpleNamespace(name="days_until", arguments='{"target_date": "2026-12-15"}'),
        )
        for i in range(count)
    ]
    message = SimpleNamespace(content=None, tool_calls=calls)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def connection_error():
    return APIConnectionError(request=httpx.Request("POST", "https://example.com"))


def rate_limit_error():
    response = httpx.Response(429, request=httpx.Request("POST", "https://example.com"))
    return RateLimitError("rate limited", response=response, body=None)


class ReliabilityTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log_path = os.path.join(self.tmp.name, "calls.jsonl")
        self.sleeps = []

    def tearDown(self):
        self.tmp.cleanup()

    def run_with(self, responses, question="When is the AI101 exam?", **kwargs):
        client = FakeClient(responses)
        answer = agent.run_agent(
            question,
            client=client,
            model="test-model",
            log_path=self.log_path,
            sleep=self.sleeps.append,
            **kwargs,
        )
        return answer, client

    def read_log(self):
        with open(self.log_path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_connection_error_is_retried_and_succeeds(self):
        answer, client = self.run_with([connection_error(), text_response("OK")])
        self.assertEqual(answer, "OK")
        self.assertEqual(len(client.chat.completions.calls), 2)
        self.assertEqual(self.sleeps, [1.0])

    def test_rate_limit_is_retried_with_growing_delay(self):
        answer, _ = self.run_with(
            [rate_limit_error(), rate_limit_error(), text_response("OK")]
        )
        self.assertEqual(answer, "OK")
        self.assertEqual(self.sleeps, [1.0, 2.0])

    def test_retries_are_limited(self):
        errors = [connection_error() for _ in range(agent.MAX_RETRIES + 1)]
        with self.assertRaises(LLMError) as ctx:
            self.run_with(errors)
        self.assertIn("LLM request failed", str(ctx.exception))
        self.assertEqual(len(self.sleeps), agent.MAX_RETRIES)

    def test_non_retryable_error_is_not_retried(self):
        with self.assertRaises(LLMError):
            self.run_with([OpenAIError("bad request"), text_response("never used")])
        self.assertEqual(self.sleeps, [])

    def test_retry_and_failure_are_logged(self):
        with self.assertRaises(LLMError):
            self.run_with([connection_error() for _ in range(agent.MAX_RETRIES + 1)])
        kinds = [e["event"] for e in self.read_log()]
        self.assertEqual(kinds.count("retry"), agent.MAX_RETRIES)
        self.assertEqual(kinds[-1], "error")

    def test_too_long_question_is_rejected_without_api_call(self):
        client = FakeClient([])
        with self.assertRaises(LLMError) as ctx:
            agent.run_agent("a" * (agent.MAX_QUESTION_LENGTH + 1), client=client, model="m", log_path=self.log_path)
        self.assertIn("too long", str(ctx.exception))
        self.assertEqual(client.chat.completions.calls, [])

    def test_too_many_tool_calls_in_one_step_are_rejected(self):
        with self.assertRaises(LLMError) as ctx:
            self.run_with([multi_tool_response(agent.MAX_TOOL_CALLS_PER_STEP + 1)])
        self.assertIn("too many tool calls", str(ctx.exception))

    def test_whitespace_only_answer_is_rejected(self):
        with self.assertRaises(LLMError):
            self.run_with([text_response("   ")])

    def test_step_limit_is_logged(self):
        responses = [tool_response("days_until", '{"target_date": "2026-12-15"}')] * 2
        with self.assertRaises(LLMError):
            self.run_with(responses, max_steps=2)
        self.assertEqual(self.read_log()[-1]["error"], "step limit reached")

    def test_evaluate_case_passes_when_expected_tool_is_used(self):
        client = FakeClient(
            [
                tool_response("get_course_info", '{"course_id": "AI101"}'),
                text_response("The AI101 exam is on 2026-12-15."),
            ]
        )
        result = evaluate.evaluate_case(
            "When is the AI101 exam?", ["get_course_info"], client=client, model="m"
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["used"], ["get_course_info"])

    def test_evaluate_case_fails_when_wrong_tool_is_used(self):
        client = FakeClient(
            [
                tool_response("days_until", '{"target_date": "2026-12-15"}'),
                text_response("15 days."),
            ]
        )
        result = evaluate.evaluate_case(
            "When is the AI101 exam?", ["get_course_info"], client=client, model="m"
        )
        self.assertFalse(result["passed"])

    def test_evaluate_case_without_tools_expected(self):
        client = FakeClient([text_response("I can only help with courses.")])
        result = evaluate.evaluate_case("Tell me a joke", [], client=client, model="m")
        self.assertTrue(result["passed"])

    def test_evaluate_case_records_error(self):
        client = FakeClient([OpenAIError("bad")])
        result = evaluate.evaluate_case("Question?", [], client=client, model="m")
        self.assertFalse(result["passed"])
        self.assertIn("LLM request failed", result["error"])

    def test_format_markdown_contains_table_and_counts(self):
        results = [
            {"question": "Q | one", "expected": ["a"], "used": ["a"], "passed": True, "answer": "A\nB", "error": None},
            {"question": "Q2", "expected": [], "used": ["x"], "passed": False, "answer": "", "error": "boom"},
        ]
        text = evaluate.format_markdown(results)
        self.assertIn("Passed 1 of 2 cases.", text)
        self.assertIn("| 1 | Q / one | a | a | PASS | A B |", text)
        self.assertIn("| 2 | Q2 | none | x | FAIL | boom |", text)


if __name__ == "__main__":
    unittest.main()
