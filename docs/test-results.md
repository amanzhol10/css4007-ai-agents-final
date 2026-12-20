# Test Results

Run time (UTC): 2026-12-20 11:33:02

Command: `python src/record_tests.py` (runs `python -m unittest discover -s tests`)

- Tests run: 48
- Failures: 0
- Errors: 0
- Result: PASSED

## Output

```text
test_answer_without_tool_call_is_returned (test_agent.AgentTestCase.test_answer_without_tool_call_is_returned) ... ok
test_api_failure_is_wrapped (test_agent.AgentTestCase.test_api_failure_is_wrapped) ... ok
test_empty_model_answer_is_rejected (test_agent.AgentTestCase.test_empty_model_answer_is_rejected) ... ok
test_empty_question_is_rejected (test_agent.AgentTestCase.test_empty_question_is_rejected) ... ok
test_extra_argument_is_rejected (test_agent.AgentTestCase.test_extra_argument_is_rejected) ... ok
test_invalid_json_arguments_do_not_crash (test_agent.AgentTestCase.test_invalid_json_arguments_do_not_crash) ... ok
test_missing_argument_is_rejected (test_agent.AgentTestCase.test_missing_argument_is_rejected) ... ok
test_model_selected_tool_is_executed_and_result_returned_to_model (test_agent.AgentTestCase.test_model_selected_tool_is_executed_and_result_returned_to_model) ... ok
test_multi_step_tool_calls (test_agent.AgentTestCase.test_multi_step_tool_calls) ... ok
test_too_many_steps_stops_the_agent (test_agent.AgentTestCase.test_too_many_steps_stops_the_agent) ... ok
test_tool_calls_are_logged (test_agent.AgentTestCase.test_tool_calls_are_logged) ... ok
test_tool_definitions_describe_three_tools (test_agent.AgentTestCase.test_tool_definitions_describe_three_tools) ... ok
test_tool_exception_is_caught (test_agent.AgentTestCase.test_tool_exception_is_caught) ... ok
test_tools_are_sent_to_the_model (test_agent.AgentTestCase.test_tools_are_sent_to_the_model) ... ok
test_unknown_course_error_is_passed_to_model (test_agent.AgentTestCase.test_unknown_course_error_is_passed_to_model) ... ok
test_unknown_tool_name_is_rejected (test_agent.AgentTestCase.test_unknown_tool_name_is_rejected) ... ok
test_valid_arguments_pass_validation (test_agent.AgentTestCase.test_valid_arguments_pass_validation) ... ok
test_wrong_argument_type_is_rejected (test_agent.AgentTestCase.test_wrong_argument_type_is_rejected) ... ok
test_connection_error_is_retried_and_succeeds (test_reliability.ReliabilityTestCase.test_connection_error_is_retried_and_succeeds) ... ok
test_evaluate_case_fails_when_wrong_tool_is_used (test_reliability.ReliabilityTestCase.test_evaluate_case_fails_when_wrong_tool_is_used) ... ok
test_evaluate_case_passes_when_expected_tool_is_used (test_reliability.ReliabilityTestCase.test_evaluate_case_passes_when_expected_tool_is_used) ... ok
test_evaluate_case_records_error (test_reliability.ReliabilityTestCase.test_evaluate_case_records_error) ... ok
test_evaluate_case_without_tools_expected (test_reliability.ReliabilityTestCase.test_evaluate_case_without_tools_expected) ... ok
test_format_markdown_contains_table_and_counts (test_reliability.ReliabilityTestCase.test_format_markdown_contains_table_and_counts) ... ok
test_non_retryable_error_is_not_retried (test_reliability.ReliabilityTestCase.test_non_retryable_error_is_not_retried) ... ok
test_rate_limit_is_retried_with_growing_delay (test_reliability.ReliabilityTestCase.test_rate_limit_is_retried_with_growing_delay) ... ok
test_retries_are_limited (test_reliability.ReliabilityTestCase.test_retries_are_limited) ... ok
test_retry_and_failure_are_logged (test_reliability.ReliabilityTestCase.test_retry_and_failure_are_logged) ... ok
test_step_limit_is_logged (test_reliability.ReliabilityTestCase.test_step_limit_is_logged) ... ok
test_too_long_question_is_rejected_without_api_call (test_reliability.ReliabilityTestCase.test_too_long_question_is_rejected_without_api_call) ... ok
test_too_many_tool_calls_in_one_step_are_rejected (test_reliability.ReliabilityTestCase.test_too_many_tool_calls_in_one_step_are_rejected) ... ok
test_whitespace_only_answer_is_rejected (test_reliability.ReliabilityTestCase.test_whitespace_only_answer_is_rejected) ... ok
test_broken_json_returns_error (test_tools.ToolsTestCase.test_broken_json_returns_error) ... ok
test_days_until_future_date (test_tools.ToolsTestCase.test_days_until_future_date) ... ok
test_days_until_impossible_date (test_tools.ToolsTestCase.test_days_until_impossible_date) ... ok
test_days_until_invalid_format (test_tools.ToolsTestCase.test_days_until_invalid_format) ... ok
test_days_until_past_date_is_negative (test_tools.ToolsTestCase.test_days_until_past_date_is_negative) ... ok
test_get_course_info_invalid_id_format (test_tools.ToolsTestCase.test_get_course_info_invalid_id_format) ... ok
test_get_course_info_normalizes_case_and_spaces (test_tools.ToolsTestCase.test_get_course_info_normalizes_case_and_spaces) ... ok
test_get_course_info_returns_fields (test_tools.ToolsTestCase.test_get_course_info_returns_fields) ... ok
test_get_course_info_unknown_course (test_tools.ToolsTestCase.test_get_course_info_unknown_course) ... ok
test_get_course_info_wrong_type (test_tools.ToolsTestCase.test_get_course_info_wrong_type) ... ok
test_list_deadlines_missing_field_gives_empty_list (test_tools.ToolsTestCase.test_list_deadlines_missing_field_gives_empty_list) ... ok
test_list_deadlines_sorted (test_tools.ToolsTestCase.test_list_deadlines_sorted) ... ok
test_list_deadlines_unknown_course (test_tools.ToolsTestCase.test_list_deadlines_unknown_course) ... ok
test_load_courses_rejects_non_object (test_tools.ToolsTestCase.test_load_courses_rejects_non_object) ... ok
test_missing_data_file_returns_error (test_tools.ToolsTestCase.test_missing_data_file_returns_error) ... ok
test_normalize_and_parse_helpers (test_tools.ToolsTestCase.test_normalize_and_parse_helpers) ... ok

----------------------------------------------------------------------
Ran 48 tests in 0.975s

OK
```
