import json
from tools import get_course_info, list_deadlines, days_until

CALLS = [
    ("get_course_info", get_course_info, ("AI101",)),
    ("get_course_info", get_course_info, ("CS999",)),
    ("list_deadlines", list_deadlines, ("ML201",)),
    ("days_until", days_until, ("2026-12-15",)),
    ("days_until", days_until, ("15.12.2026",)),
]


def main():
    for name, function, args in CALLS:
        result = function(*args)
        print(f"{name}{args} -> {json.dumps(result, ensure_ascii=False)}")


if __name__ == "__main__":
    main()
