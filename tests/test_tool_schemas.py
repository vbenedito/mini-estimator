"""What the LLM receives about our tools, after Ollama's client has read the schema.

The client keeps "type" and "items" and silently drops the rest, such as the "anyOf" that `| None` creates.
"""

from langchain_core.utils.function_calling import convert_to_openai_tool
from ollama import Tool

from mini_estimator import tools
from mini_estimator.agent import _as_agent_tool


def test_the_llm_is_told_that_assumptions_is_a_list_of_strings() -> None:
    schema = convert_to_openai_tool(_as_agent_tool(tools.build_estimate))
    sent = Tool.model_validate(schema).model_dump(exclude_none=True)
    parameters = sent["function"]["parameters"]
    assert parameters["properties"]["assumptions"] == {"type": "array", "items": {"type": "string"}}
    assert "assumptions" not in parameters["required"]


def test_the_default_assumptions_are_not_shared_between_calls() -> None:
    item = {"item_code": "FLR-TILE-CER", "quantity": 80}
    first, second = (tools.build_estimate("Denver", [item]) for _ in range(2))
    assert len(first.assumptions) == len(second.assumptions) == 1  # only the default markup note
