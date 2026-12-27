"""What the LLM receives about our tools, after Ollama's client has read the schema.

The client keeps "type" and "items" and silently drops the rest, such as the "anyOf" that `| None` creates.
"""

from collections.abc import Callable
from typing import Any

import pytest
from langchain_core.utils.function_calling import convert_to_openai_tool
from ollama import Tool

from mini_estimator import tools
from mini_estimator.agent import TOOL_FUNCTIONS, _as_agent_tool


def _parameters_sent(function: Callable[..., Any]) -> dict[str, Any]:
    schema = convert_to_openai_tool(_as_agent_tool(function))
    return Tool.model_validate(schema).model_dump(exclude_none=True)["function"]["parameters"]


@pytest.mark.parametrize("function", TOOL_FUNCTIONS, ids=lambda f: f.__name__)
def test_every_parameter_reaches_the_llm_with_a_type(function: Callable[..., Any]) -> None:
    for name, schema in _parameters_sent(function)["properties"].items():
        assert "type" in schema, f"{name} reaches the LLM as {schema}"


@pytest.mark.parametrize(
    ("function", "name"),
    [
        (tools.build_estimate, "markup_pct"),
        (tools.room_quantities, "height"),
        (tools.room_quantities_from_area, "height"),
    ],
)
def test_optional_numbers_are_numbers_and_not_required(function: Callable[..., Any], name: str) -> None:
    parameters = _parameters_sent(function)
    assert parameters["properties"][name] == {"type": "number"}
    assert name not in parameters["required"]


def test_the_llm_may_still_send_null_for_an_optional_number() -> None:
    tool = _as_agent_tool(tools.build_estimate)
    arguments = {"region": "Denver", "items": [{"item_code": "FLR-TILE-CER", "quantity": 80}], "markup_pct": None}
    assert '"markup_pct":"0.20"' in tool.invoke(arguments)


def test_the_llm_is_told_that_assumptions_is_a_list_of_strings() -> None:
    parameters = _parameters_sent(tools.build_estimate)
    assert parameters["properties"]["assumptions"] == {"type": "array", "items": {"type": "string"}}
    assert "assumptions" not in parameters["required"]


def test_the_default_assumptions_are_not_shared_between_calls() -> None:
    item = {"item_code": "FLR-TILE-CER", "quantity": 80}
    first, second = (tools.build_estimate("Denver", [item]) for _ in range(2))
    assert len(first.assumptions) == len(second.assumptions) == 1  # only the default markup note
