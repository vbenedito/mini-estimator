"""The agent loop, tested with a scripted LLM: fast, repeatable, and independent of model quality."""

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field

from mini_estimator import tools
from mini_estimator.agent import MAX_LLM_CALLS, StopReason, run_agent
from mini_estimator.models import Scope
from mini_estimator.pricing_data import build_database
from mini_estimator.tools import PricingDatabaseMissingError

SCOPE = Scope(description="New ceramic floor in a 10 x 8 ft bathroom", region="Denver")


class ScriptedModel(BaseChatModel):
    """A fake LLM: returns the scripted answers in order and records what it was sent."""

    script: list[AIMessage]
    received: list[list[BaseMessage]] = Field(default_factory=list)
    tool_names: list[str] = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedModel":
        self.tool_names = [tool.name for tool in tools]
        return self

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> ChatResult:
        self.received.append(list(messages))
        # A copy, as a real LLM returns a new message each time: add_messages replaces a repeated id.
        answer = self.script[len(self.received) - 1].model_copy()
        return ChatResult(generations=[ChatGeneration(message=answer)])

    def last_tool_messages(self) -> list[ToolMessage]:
        """The tool results the LLM saw in its last call."""
        return [m for m in self.received[-1] if isinstance(m, ToolMessage)]


def calls(*requests: tuple[str, dict[str, Any]]) -> AIMessage:
    """An LLM answer that asks for one or more tools."""
    return AIMessage(
        content="",
        tool_calls=[
            {"name": name, "args": args, "id": f"call-{i}"} for i, (name, args) in enumerate(requests)
        ],
    )


def estimate_call(item_code: str = "FLR-TILE-CER") -> AIMessage:
    args = {"region": "Denver", "items": [{"item_code": item_code, "quantity": 80}]}
    return calls(("build_estimate", args))


@pytest.fixture(autouse=True)
def pricing_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "pricing.db"
    build_database(db_path=path)
    monkeypatch.setattr(tools, "PRICING_DB", path)


def test_the_run_ends_when_the_estimate_is_built() -> None:
    model = ScriptedModel(
        script=[
            calls(("list_catalog_items", {"category": "flooring"})),
            calls(("room_quantities", {"length": 10, "width": 8, "unit": "ft"})),
            estimate_call(),
        ]
    )
    result = run_agent(SCOPE, model)
    assert result.stop_reason == StopReason.COMPLETED
    assert result.llm_calls == 3
    assert result.estimate is not None
    assert result.estimate.subtotal == Decimal("1008.00")  # 80 sq ft x 12.60


def test_the_llm_gets_the_scope_and_the_five_tools() -> None:
    model = ScriptedModel(script=[estimate_call()])
    run_agent(SCOPE, model)
    prompt = model.received[0][-1].content
    assert SCOPE.description in prompt and SCOPE.region in prompt
    assert len(model.tool_names) == 5


def test_the_llm_sees_the_result_of_its_tool_call() -> None:
    price = calls(("get_unit_cost", {"item_code": "FLR-TILE-CER", "region": "Denver"}))
    model = ScriptedModel(script=[price, estimate_call()])
    run_agent(SCOPE, model)
    [message] = model.last_tool_messages()
    assert '"unit_cost":"12.60"' in message.content


def test_every_tool_call_in_one_answer_gets_a_result() -> None:
    both = calls(
        ("list_catalog_items", {"category": "flooring"}),
        ("room_quantities", {"length": 10, "width": 8, "unit": "ft"}),
    )
    model = ScriptedModel(script=[both, estimate_call()])
    run_agent(SCOPE, model)
    assert [m.tool_call_id for m in model.last_tool_messages()] == ["call-0", "call-1"]


@pytest.mark.parametrize(
    ("bad_call", "hint"),
    [
        (estimate_call("FLR-TILE"), "Did you mean"),  # our own ValueError
        (calls(("room_quantities", {"length": 10})), "width"),  # argument missing
        (calls(("search_web", {})), "Available: list_catalog_items"),  # tool does not exist
    ],
)
def test_the_llm_reads_the_error_and_can_recover(bad_call: AIMessage, hint: str) -> None:
    model = ScriptedModel(script=[bad_call, estimate_call()])
    result = run_agent(SCOPE, model)
    [message] = model.last_tool_messages()
    assert message.status == "error"
    assert hint in message.content
    assert result.stop_reason == StopReason.COMPLETED


def test_a_text_answer_is_a_failure() -> None:
    model = ScriptedModel(script=[AIMessage("It will cost about $1,000.")])
    result = run_agent(SCOPE, model)
    assert result.stop_reason == StopReason.NO_TOOL_CALL
    assert result.estimate is None


def test_the_run_stops_at_the_step_limit() -> None:
    model = ScriptedModel(script=[estimate_call("WRONG-CODE")] * (MAX_LLM_CALLS + 1))
    result = run_agent(SCOPE, model)
    assert result.stop_reason == StopReason.STEP_LIMIT
    assert result.llm_calls == MAX_LLM_CALLS
    assert result.estimate is None


def test_an_estimate_on_the_last_allowed_call_counts() -> None:
    model = ScriptedModel(script=[estimate_call("WRONG-CODE")] * (MAX_LLM_CALLS - 1) + [estimate_call()])
    assert run_agent(SCOPE, model).stop_reason == StopReason.COMPLETED


def test_a_setup_error_stops_the_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tools, "PRICING_DB", tmp_path / "missing.db")
    model = ScriptedModel(script=[estimate_call()])
    with pytest.raises(PricingDatabaseMissingError):
        run_agent(SCOPE, model)
