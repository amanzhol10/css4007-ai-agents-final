# Evaluation Results

Passed 7 of 7 cases.

| # | Question | Expected tools | Tools used | Result | Answer or error |
|---|---|---|---|---|---|
| 1 | When is the AI101 exam? | get_course_info | get_course_info | PASS | The AI101 exam is on December 15, 2026. |
| 2 | How many credits does ML201 have? | get_course_info | get_course_info | PASS | ML201 has 6 credits. |
| 3 | What are the deadlines for DB301? | list_deadlines | list_deadlines | PASS | DB301 deadlines are December 5, December 14, and December 20, 2026. |
| 4 | How many days until 2026-12-20? | days_until | days_until | PASS | 0 days—it’s today. |
| 5 | How many days until the next deadline in ML201? | list_deadlines, days_until | list_deadlines, days_until | PASS | ML201’s listed deadlines are December 12 and December 18, 2026, and both have passed. The next upcoming deadline isn’t available in the course data. |
| 6 | How many credits does CS999 have? | get_course_info | get_course_info | PASS | I couldn’t find course CS999, so I can’t confirm its credit value. |
| 7 | Tell me a joke about cats. | none | none | PASS | I can only help with university courses, exam dates, and deadlines. |
