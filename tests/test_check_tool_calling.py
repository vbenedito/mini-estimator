"""Unit tests for the tool-call validator used by the S01 go/no-go gate (no LLM needed)."""

from types import SimpleNamespace

from check_tool_calling import Case, check_tool_call

CASE = Case("q", item_keyword="drywall", region_keyword="austin")


def make_call(name: str, arguments: object) -> SimpleNamespace:
    return SimpleNamespace(function=SimpleNamespace(name=name, arguments=arguments))


def test_valid_call_passes() -> None:
    ok, _ = check_tool_call([make_call("get_unit_cost", {"item": "Drywall", "region": "Austin, TX"})], CASE)
    assert ok


def test_no_tool_call_fails() -> None:
    assert check_tool_call(None, CASE) == (False, "no tool call")


def test_wrong_function_fails() -> None:
    ok, reason = check_tool_call([make_call("other", {})], CASE)
    assert not ok and "wrong function" in reason


def test_wrong_argument_fails() -> None:
    ok, reason = check_tool_call([make_call("get_unit_cost", {"item": "tile", "region": "Austin"})], CASE)
    assert not ok and "bad item" in reason
