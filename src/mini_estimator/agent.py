"""The agent: an LLM that chooses tools in a loop until it has built an estimate.

    START -> agent -> tools -> agent -> tools -> ... -> END

The LLM decides which tool to call. This code decides when the run is over:
- COMPLETED: build_estimate succeeded.
- NO_TOOL_CALL: the LLM answered with text only. Not retried.
- EMPTY_ANSWER: no text and no tool call. The known cause is a tool call with invalid JSON, which Ollama
  drops without an error. Not retried.
- STEP_LIMIT: MAX_LLM_CALLS was reached without an estimate.
"""

import time
from collections.abc import Callable
from enum import StrEnum
from functools import wraps
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolCall, ToolMessage
from langchain_core.tools import BaseTool, StructuredTool
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel
from pydantic_core import to_json

from mini_estimator import tools
from mini_estimator.llm import get_chat_model
from mini_estimator.models import Estimate, Scope

MAX_LLM_CALLS = 10  # a first guess, to adjust after reading real traces

SYSTEM_PROMPT = """\
You estimate the cost of home remodeling work in the United States.
Turn the user's scope into an estimate by calling the tools.

Rules:
- Find item codes with search_catalog, one search per piece of work. Never invent a code.
- When a quantity depends on the size of a room, get it from a room quantities tool.
- Include only the work the scope asks for.
- Report everything you assumed in the assumptions of build_estimate.
- If a tool returns an error, fix the input and call it again.
- Finish by calling build_estimate. Do not answer with text.
"""

TOOL_FUNCTIONS: list[Callable[..., Any]] = [
    tools.search_catalog,
    tools.get_unit_cost,
    tools.room_quantities,
    tools.room_quantities_from_area,
    tools.build_estimate,
]


class AgentState(TypedDict):
    """The memory of one run. Each node returns only the fields it changes."""

    messages: Annotated[list[AnyMessage], add_messages]  # new messages are appended, not replaced
    estimate: Estimate | None
    llm_calls: int


class StopReason(StrEnum):
    COMPLETED = "completed"
    NO_TOOL_CALL = "no_tool_call"
    EMPTY_ANSWER = "empty_answer"
    STEP_LIMIT = "step_limit"


class AgentResult(BaseModel):
    """How a run ended. estimate is None unless stop_reason is COMPLETED."""

    estimate: Estimate | None
    stop_reason: StopReason
    llm_calls: int
    latency_s: float  # the whole loop: LLM calls and tools, without building the model
    input_tokens: int | None = None  # added up over the LLM calls; None if the provider did not say
    output_tokens: int | None = None
    final_text: str | None = None  # what the LLM wrote when the stop reason is NO_TOOL_CALL
    trace_id: str | None = None  # finds this run in Langfuse


def build_graph(model: BaseChatModel) -> CompiledStateGraph:
    """Wire the two nodes and the rules that choose the next one."""
    agent_tools = {f.__name__: _as_agent_tool(f) for f in TOOL_FUNCTIONS}
    model_with_tools = model.bind_tools(list(agent_tools.values()))

    def agent_node(state: AgentState) -> dict[str, Any]:
        """Send the whole conversation to the LLM and store its answer."""
        answer = model_with_tools.invoke(state["messages"])
        return {"messages": [answer], "llm_calls": state["llm_calls"] + 1}

    def tools_node(state: AgentState) -> dict[str, Any]:
        """Run every tool the LLM asked for. Keep the Estimate object if one was built."""
        update: dict[str, Any] = {"messages": []}
        for call in _tool_calls(state):
            message = _run_tool(call, agent_tools)
            update["messages"].append(message)
            if isinstance(message.artifact, Estimate):
                update["estimate"] = message.artifact
        return update

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", _after_agent)
    graph.add_conditional_edges("tools", _after_tools)
    return graph.compile()


def run_agent(scope: Scope, model: BaseChatModel | None = None) -> AgentResult:
    """Run the agent on one scope, as one trace in Langfuse.

    Setup errors (missing database, unknown model) are raised.
    Short scripts must call langfuse.get_client().flush() before they exit.
    """
    graph = build_graph(model or get_chat_model())
    initial_state = AgentState(
        messages=[
            SystemMessage(SYSTEM_PROMPT),
            HumanMessage(f"Region: {scope.region}\nScope: {scope.description}"),
        ],
        estimate=None,
        llm_calls=0,
    )
    langfuse = get_client()
    # The root of the trace. The handler nests every node, LLM call and tool call under it.
    with langfuse.start_as_current_observation(
        name="estimate", as_type="agent", input=scope.model_dump()
    ) as root:
        start = time.perf_counter()
        state = graph.invoke(initial_state, config={"callbacks": [CallbackHandler()]})
        latency_s = time.perf_counter() - start
        input_tokens, output_tokens = _token_usage(state["messages"])
        stop_reason = _stop_reason(state)
        result = AgentResult(
            estimate=state["estimate"],
            stop_reason=stop_reason,
            llm_calls=state["llm_calls"],
            latency_s=latency_s,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            final_text=state["messages"][-1].text if stop_reason == StopReason.NO_TOOL_CALL else None,
            trace_id=langfuse.get_current_trace_id(),
        )
        root.update(
            output=result.model_dump(mode="json", include={"estimate", "final_text"}),
            metadata={"stop_reason": result.stop_reason.value, "llm_calls": result.llm_calls},
        )
    return result


def _after_agent(state: AgentState) -> Literal["tools", "__end__"]:
    return "tools" if _tool_calls(state) else END


def _after_tools(state: AgentState) -> Literal["agent", "__end__"]:
    if state["estimate"] is not None or state["llm_calls"] >= MAX_LLM_CALLS:
        return END
    return "agent"


def _stop_reason(state: AgentState) -> StopReason:
    if state["estimate"] is not None:
        return StopReason.COMPLETED
    # A run that ends right after the agent node still has the LLM's answer as its last message.
    last = state["messages"][-1]
    if isinstance(last, AIMessage):
        return StopReason.NO_TOOL_CALL if last.text.strip() else StopReason.EMPTY_ANSWER
    return StopReason.STEP_LIMIT


def _token_usage(messages: list[AnyMessage]) -> tuple[int | None, int | None]:
    """Add up the input and output tokens of every LLM call.

    If one call has no count, the sum would be too low and look real, so the answer is None.
    """
    usages = [m.usage_metadata for m in messages if isinstance(m, AIMessage)]
    if not usages or None in usages:
        return None, None
    return sum(u["input_tokens"] for u in usages), sum(u["output_tokens"] for u in usages)


def _tool_calls(state: AgentState) -> list[ToolCall]:
    last = state["messages"][-1]
    return last.tool_calls if isinstance(last, AIMessage) else []


def _as_agent_tool(function: Callable[..., Any]) -> BaseTool:
    """Wrap a plain function so that it returns two things: JSON and the original object.

    The JSON (content) is what the LLM and the trace see. The object (artifact) stays in our code.
    """

    @wraps(function)  # keeps the name, signature and docstring, which become the LLM's schema
    def with_json(*args: Any, **kwargs: Any) -> tuple[str, Any]:
        result = function(*args, **kwargs)
        return to_json(result).decode(), result

    return StructuredTool.from_function(with_json, response_format="content_and_artifact")


def _run_tool(call: ToolCall, agent_tools: dict[str, BaseTool]) -> ToolMessage:
    """Run one tool call and return the message for the LLM.

    ValueError means wrong input: the LLM reads the message and can try again.
    Any other error is our problem, not the LLM's, so it is not caught and stops the run.
    """
    try:
        if call["name"] not in agent_tools:
            raise ValueError(f"Unknown tool {call['name']!r}. Available: {', '.join(agent_tools)}.")
        return agent_tools[call["name"]].invoke(call)
    except ValueError as error:
        return ToolMessage(
            f"Error: {error}", tool_call_id=call["id"], name=call["name"], status="error"
        )
