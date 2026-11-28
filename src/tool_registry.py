from tools import days_until, get_course_info, list_deadlines

TOOLS = {
    "get_course_info": {
        "function": get_course_info,
        "description": "Get the title, number of credits and exam date of a university course by its course ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "course_id": {
                    "type": "string",
                    "description": "Course ID such as AI101 or ML201.",
                }
            },
            "required": ["course_id"],
            "additionalProperties": False,
        },
    },
    "list_deadlines": {
        "function": list_deadlines,
        "description": "List all deadlines of a university course in chronological order by its course ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "course_id": {
                    "type": "string",
                    "description": "Course ID such as AI101 or ML201.",
                }
            },
            "required": ["course_id"],
            "additionalProperties": False,
        },
    },
    "days_until": {
        "function": days_until,
        "description": "Calculate how many days remain from today until a given date. Negative means the date is in the past.",
        "parameters": {
            "type": "object",
            "properties": {
                "target_date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format, for example 2026-12-15.",
                }
            },
            "required": ["target_date"],
            "additionalProperties": False,
        },
    },
}


def tool_definitions():
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": tool["description"],
                "parameters": tool["parameters"],
            },
        }
        for name, tool in TOOLS.items()
    ]


def validate_arguments(tool_name, arguments):
    tool = TOOLS.get(tool_name)
    if tool is None:
        return f"Unknown tool: {tool_name}"
    if not isinstance(arguments, dict):
        return "Arguments must be a JSON object"
    schema = tool["parameters"]
    properties = schema["properties"]
    for key in schema["required"]:
        if key not in arguments:
            return f"Missing required argument: {key}"
    for key, value in arguments.items():
        if key not in properties:
            return f"Unexpected argument: {key}"
        if properties[key]["type"] == "string" and not isinstance(value, str):
            return f"Argument {key} must be a string"
    return None


def execute_tool(tool_name, arguments):
    error = validate_arguments(tool_name, arguments)
    if error:
        return {"error": error}
    try:
        return TOOLS[tool_name]["function"](**arguments)
    except Exception as e:
        return {"error": f"Tool {tool_name} failed: {e}"}
