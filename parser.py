import json
import re


def parse_tool_call(response: str) -> dict | None:
    """
    Parse the LLM response to detect a tool-call JSON block.

    Accepts:
      - Pure JSON string
      - JSON wrapped in markdown triple-backticks

    Returns a dict with at least a "tool" key, or None if not a tool call.
    """
    if not response:
        return None

    # 1. Try stripping markdown code fences (```json ... ``` or ``` ... ```)
    cleaned = re.sub(r"```(?:json)?\s*", "", response).strip().rstrip("`").strip()

    # 2. Attempt to parse
    for candidate in (response.strip(), cleaned):
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict) and "tool" in parsed:
                return parsed
        except (json.JSONDecodeError, ValueError):
            continue

    return None


# ─── Quick self-test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    tests = [
        '{"tool": "calculator", "expression": "25**2"}',
        '```json\n{"tool": "calculator", "expression": "sqrt(16)"}\n```',
        "Hello, how are you?",
        "",
    ]
    for t in tests:
        print(repr(t[:60]), "->", parse_tool_call(t))