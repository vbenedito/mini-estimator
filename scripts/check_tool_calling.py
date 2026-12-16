"""S01 go/no-go gate: does the local model return well-formed tool calls?

Sends one tool definition plus a user question to Ollama, several times,
and checks that the model answers with a tool call that has the right
function name and the right arguments.

Run: uv run python scripts/check_tool_calling.py [--runs 5] [--think]
"""

import argparse
import os
import time
from dataclasses import dataclass
from typing import Any

import ollama
from dotenv import load_dotenv

GET_UNIT_COST_TOOL: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "get_unit_cost",
        "description": "Look up the unit cost (USD) of a remodeling line item in a region.",
        "parameters": {
            "type": "object",
            "properties": {
                "item": {"type": "string", "description": "Line item, e.g. 'drywall installation'."},
                "region": {"type": "string", "description": "City or region, e.g. 'Austin, TX'."},
            },
            "required": ["item", "region"],
        },
    },
}


@dataclass(frozen=True)
class Case:
    question: str
    item_keyword: str
    region_keyword: str


CASES = [
    Case("What is the unit cost of drywall installation in Austin, TX?", "drywall", "austin"),
    Case("How much does it cost per square foot to install tile flooring in Denver?", "tile", "denver"),
    Case("Look up the price of interior painting in Seattle, WA.", "paint", "seattle"),
    Case("I need the unit cost for a kitchen sink replacement in Miami.", "sink", "miami"),
    Case("Price per unit for hardwood floor refinishing in Chicago, IL?", "hardwood", "chicago"),
]


def check_tool_call(tool_calls: list[Any] | None, case: Case) -> tuple[bool, str]:
    """Return (ok, reason). ok means exactly one get_unit_cost call with the expected args."""
    if not tool_calls:
        return False, "no tool call"
    if len(tool_calls) != 1:
        return False, f"expected 1 tool call, got {len(tool_calls)}"
    fn = tool_calls[0].function
    if fn.name != "get_unit_cost":
        return False, f"wrong function: {fn.name}"
    args = fn.arguments or {}
    if not isinstance(args, dict):
        return False, f"arguments are not an object: {args!r}"
    item = str(args.get("item", "")).lower()
    region = str(args.get("region", "")).lower()
    if case.item_keyword not in item:
        return False, f"bad item: {args.get('item')!r}"
    if case.region_keyword not in region:
        return False, f"bad region: {args.get('region')!r}"
    return True, f"item={args['item']!r} region={args['region']!r}"


def run(runs: int, think: bool) -> float:
    load_dotenv()
    model = os.getenv("LLM_MODEL", "qwen3:8b")
    client = ollama.Client(host=os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    print(f"model={model} think={think} runs={runs}\n")

    passed = 0
    for i in range(runs):
        case = CASES[i % len(CASES)]
        start = time.perf_counter()
        response = client.chat(
            model=model,
            messages=[{"role": "user", "content": case.question}],
            tools=[GET_UNIT_COST_TOOL],
            think=think,
        )
        elapsed = time.perf_counter() - start
        ok, reason = check_tool_call(response.message.tool_calls, case)
        passed += ok
        print(f"[{'PASS' if ok else 'FAIL'}] run {i + 1} ({elapsed:.1f}s): {reason}")

    rate = passed / runs
    print(f"\nsuccess rate: {passed}/{runs} = {rate:.0%}")
    return rate


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--think", action="store_true", help="enable qwen3 thinking mode")
    args = parser.parse_args()
    rate = run(args.runs, args.think)
    print("GO" if rate >= 0.8 else "NO-GO")


if __name__ == "__main__":
    main()
