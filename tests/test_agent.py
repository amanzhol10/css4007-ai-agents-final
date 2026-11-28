import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from openai import OpenAIError

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import agent
from llm_client import LLMError
from tool_registry import execute_tool, tool_definitions, validate_arguments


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


class AgentTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log_path = os.path.join(self.tmp.name, "calls.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def run_with(self, responses, question="When is the AI101 exam?", **kwargs):
        client = FakeClient(responses)
        answer = agent.run_agent(
            question, client=client, model="test-model", log_path=self.log_path, **kwargs
        )
        return answer, client

    def read_log(self):
        with open(self.log_path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_tool_definitions_describe_three_tools(self):
        definitions = tool_definitions()
        names = [d["function"]["name"] for d in definitions]
        self.assertEqual(names, ["get_course_info", "list_deadlines", "days_until"])
        for d in definitions:
            self.assertEqual(d["type"], "function")
            self.assertIn("required", d["function"]["parameters"])

    def test_model_selected_tool_is_executed_and_result_returned_to_model(self):
        answer, client = self.run_with(
            [
                tool_response("get_course_info", '{"course_id": "AI101"}'),
                text_response("The AI101 exam is on 2026-12-15."),
            ]
        )
        self.assertEqual(answer, "The AI101 exam is on 2026-12-15.")
        second_call_messages = client.chat.completions.calls[1]["messages"]
        tool_message = second_call_messages[-1]
        self.assertEqual(tool_message["role"], "tool")
        self.assertEqual(tool_message["tool_call_id"], "call_1")
        self.assertEqual(json.loads(tool_message["content"])["exam_date"], "2026-12-15")

    def test_tools_are_sent_to_the_model(self):
        _, client = self.run_with([text_response("Hello")])
        sent = client.chat.completions.calls[0]
        self.assertEqual(len(sent["tools"]), 3)
        self.assertEqual(sent["model"], "test-model")

    def test_answer_without_tool_call_is_returned(self):
        answer, client = self.run_with([text_response("  I can help with courses.  ")])
        self.assertEqual(answer, "I can help with courses.")
        self.assertEqual(len(client.chat.completions.calls), 1)

    def test_multi_step_tool_calls(self):
        answer, client = self.run_with(
            [
                tool_response("list_deadlines", '{"course_id": "ML201"}', "call_1"),
                tool_response("days_until", '{"target_date": "2026-12-12"}', "call_2"),
                text_response("Done."),
            ]
        )
        self.assertEqual(answer, "Done.")
        events = [e for e in self.read_log() if e["event"] == "tool_call"]
        self.assertEqual([e["tool"] for e in events], ["list_deadlines", "days_until"])

    def test_unknown_course_error_is_passed_to_model(self):
        _, client = self.run_with(
            [
                tool_response("get_course_info", '{"course_id": "CS999"}'),
                text_response("Course CS999 was not found."),
            ]
        )
        tool_message = client.chat.completions.calls[1]["messages"][-1]
        self.assertEqual(json.loads(tool_message["content"]), {"error": "Course not found"})

    def test_invalid_json_arguments_do_not_crash(self):
        answer, client = self.run_with(
            [tool_response("get_course_info", "{not json"), text_response("Sorry.")]
        )
        tool_message = client.chat.completions.calls[1]["messages"][-1]
        self.assertIn("not valid JSON", json.loads(tool_message["content"])["error"])
        self.assertEqual(answer, "Sorry.")

    def test_unknown_tool_name_is_rejected(self):
        self.assertEqual(
            validate_arguments("delete_everything", {}), "Unknown tool: delete_everything"
        )
        self.assertEqual(
            execute_tool("delete_everything", {}), {"error": "Unknown tool: delete_everything"}
        )

    def test_missing_argument_is_rejected(self):
        self.assertEqual(
            validate_arguments("get_course_info", {}), "Missing required argument: course_id"
        )

    def test_extra_argument_is_rejected(self):
        error = validate_arguments("get_course_info", {"course_id": "AI101", "x": 1})
        self.assertEqual(error, "Unexpected argument: x")

    def test_wrong_argument_type_is_rejected(self):
        error = validate_arguments("days_until", {"target_date": 20261215})
        self.assertEqual(error, "Argument target_date must be a string")

    def test_valid_arguments_pass_validation(self):
        self.assertIsNone(validate_arguments("list_deadlines", {"course_id": "AI101"}))

    def test_tool_exception_is_caught(self):
        def broken(**kwargs):
            raise RuntimeError("boom")

        with mock.patch.dict(
            "tool_registry.TOOLS",
            {"get_course_info": {**__import__("tool_registry").TOOLS["get_course_info"], "function": broken}},
        ):
            result = execute_tool("get_course_info", {"course_id": "AI101"})
        self.assertEqual(result, {"error": "Tool get_course_info failed: boom"})

    def test_tool_calls_are_logged(self):
        self.run_with(
            [
                tool_response("get_course_info", '{"course_id": "AI101"}'),
                text_response("Done."),
            ]
        )
        events = self.read_log()
        kinds = [e["event"] for e in events]
        self.assertEqual(kinds, ["question", "tool_call", "answer"])
        call = events[1]
        self.assertEqual(call["tool"], "get_course_info")
        self.assertEqual(call["arguments"], {"course_id": "AI101"})
        self.assertEqual(call["result"]["credits"], 5)

    def test_too_many_steps_stops_the_agent(self):
        responses = [tool_response("days_until", '{"target_date": "2026-12-15"}')] * 3
        with self.assertRaises(LLMError):
            self.run_with(responses, max_steps=3)

    def test_api_failure_is_wrapped(self):
        with self.assertRaises(LLMError) as ctx:
            self.run_with([OpenAIError("network down")])
        self.assertIn("LLM request failed", str(ctx.exception))

    def test_empty_question_is_rejected(self):
        with self.assertRaises(LLMError):
            agent.run_agent("   ", client=FakeClient([]), model="m", log_path=self.log_path)

    def test_empty_model_answer_is_rejected(self):
        with self.assertRaises(LLMError):
            self.run_with([text_response("")])


if __name__ == "__main__":
    unittest.main()
