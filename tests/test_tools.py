import json
import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from tools import (
    DataError,
    days_until,
    get_course_info,
    list_deadlines,
    load_courses,
    normalize_course_id,
    parse_date,
)

SAMPLE = {
    "AI101": {
        "title": "Artificial Intelligence",
        "credits": 5,
        "exam_date": "2026-12-15",
        "deadlines": ["2026-12-15", "2026-12-10"],
    },
    "ML201": {
        "title": "Machine Learning",
        "credits": 6,
        "exam_date": "2026-12-18",
    },
}


class ToolsTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "courses.json")
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(SAMPLE, f)

    def tearDown(self):
        self.tmp.cleanup()

    def test_get_course_info_returns_fields(self):
        result = get_course_info("AI101", path=self.path)
        self.assertEqual(
            result,
            {
                "course_id": "AI101",
                "title": "Artificial Intelligence",
                "credits": 5,
                "exam_date": "2026-12-15",
            },
        )

    def test_get_course_info_normalizes_case_and_spaces(self):
        result = get_course_info("  ml201 ", path=self.path)
        self.assertEqual(result["course_id"], "ML201")
        self.assertEqual(result["credits"], 6)

    def test_get_course_info_unknown_course(self):
        result = get_course_info("CS999", path=self.path)
        self.assertEqual(result, {"error": "Course not found"})

    def test_get_course_info_invalid_id_format(self):
        result = get_course_info("hello world", path=self.path)
        self.assertIn("error", result)

    def test_get_course_info_wrong_type(self):
        result = get_course_info(123, path=self.path)
        self.assertEqual(result, {"error": "course_id must be a string"})

    def test_list_deadlines_sorted(self):
        result = list_deadlines("AI101", path=self.path)
        self.assertEqual(result["deadlines"], ["2026-12-10", "2026-12-15"])

    def test_list_deadlines_missing_field_gives_empty_list(self):
        result = list_deadlines("ML201", path=self.path)
        self.assertEqual(result, {"course_id": "ML201", "deadlines": []})

    def test_list_deadlines_unknown_course(self):
        result = list_deadlines("XX000", path=self.path)
        self.assertEqual(result, {"error": "Course not found"})

    def test_days_until_future_date(self):
        result = days_until("2026-12-15", today=date(2026, 12, 1))
        self.assertEqual(result, {"date": "2026-12-15", "days": 14})

    def test_days_until_past_date_is_negative(self):
        result = days_until("2026-11-01", today=date(2026, 11, 22))
        self.assertEqual(result["days"], -21)

    def test_days_until_invalid_format(self):
        result = days_until("15.12.2026", today=date(2026, 12, 1))
        self.assertEqual(result, {"error": "date must be in YYYY-MM-DD format"})

    def test_days_until_impossible_date(self):
        result = days_until("2026-02-30", today=date(2026, 12, 1))
        self.assertEqual(result, {"error": "date is not a real calendar date"})

    def test_missing_data_file_returns_error(self):
        result = get_course_info("AI101", path=os.path.join(self.tmp.name, "nope.json"))
        self.assertIn("Data file not found", result["error"])

    def test_broken_json_returns_error(self):
        broken = os.path.join(self.tmp.name, "broken.json")
        with open(broken, "w", encoding="utf-8") as f:
            f.write("{not json")
        result = list_deadlines("AI101", path=broken)
        self.assertIn("not valid JSON", result["error"])

    def test_load_courses_rejects_non_object(self):
        wrong = os.path.join(self.tmp.name, "list.json")
        with open(wrong, "w", encoding="utf-8") as f:
            json.dump([1, 2], f)
        with self.assertRaises(DataError):
            load_courses(wrong)

    def test_normalize_and_parse_helpers(self):
        self.assertEqual(normalize_course_id(" ai101"), "AI101")
        self.assertEqual(parse_date("2026-12-15"), date(2026, 12, 15))
        with self.assertRaises(ValueError):
            parse_date(20261215)


if __name__ == "__main__":
    unittest.main()
