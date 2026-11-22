import json
import re
from datetime import date, datetime
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "courses.json"
COURSE_ID_PATTERN = re.compile(r"^[A-Z]{2,4}[0-9]{3}$")
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


class DataError(Exception):
    pass


def load_courses(path=DATA_PATH):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError as e:
        raise DataError(f"Data file not found: {path}") from e
    except json.JSONDecodeError as e:
        raise DataError(f"Data file is not valid JSON: {e}") from e
    if not isinstance(data, dict):
        raise DataError("Data file must contain an object of courses")
    return data


def normalize_course_id(course_id):
    if not isinstance(course_id, str):
        raise ValueError("course_id must be a string")
    value = course_id.strip().upper()
    if not COURSE_ID_PATTERN.match(value):
        raise ValueError("course_id must look like AI101")
    return value


def parse_date(value):
    if not isinstance(value, str):
        raise ValueError("date must be a string in YYYY-MM-DD format")
    text = value.strip()
    if not DATE_PATTERN.match(text):
        raise ValueError("date must be in YYYY-MM-DD format")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError as e:
        raise ValueError("date is not a real calendar date") from e


def _lookup(course_id, path):
    try:
        normalized = normalize_course_id(course_id)
    except ValueError as e:
        return None, None, {"error": str(e)}
    try:
        courses = load_courses(path)
    except DataError as e:
        return None, None, {"error": str(e)}
    course = courses.get(normalized)
    if course is None:
        return None, None, {"error": "Course not found"}
    return normalized, course, None


def get_course_info(course_id, path=DATA_PATH):
    normalized, course, error = _lookup(course_id, path)
    if error:
        return error
    return {
        "course_id": normalized,
        "title": course.get("title"),
        "credits": course.get("credits"),
        "exam_date": course.get("exam_date"),
    }


def list_deadlines(course_id, path=DATA_PATH):
    normalized, course, error = _lookup(course_id, path)
    if error:
        return error
    return {
        "course_id": normalized,
        "deadlines": sorted(course.get("deadlines", [])),
    }


def days_until(target_date, today=None):
    try:
        target = parse_date(target_date)
    except ValueError as e:
        return {"error": str(e)}
    current = today if today is not None else date.today()
    return {"date": target.isoformat(), "days": (target - current).days}
