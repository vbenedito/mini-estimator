"""Run the agent on one scope, print the estimate and the link to its Langfuse trace.

Usage: uv run python scripts/run_agent.py "Replace the floor of a 6 m2 bathroom" "Denver"
"""

import argparse
import sys

from dotenv import load_dotenv
from langfuse import get_client

from mini_estimator.agent import AgentResult, run_agent
from mini_estimator.models import Scope


def print_result(result: AgentResult) -> None:
    print(f"stop reason: {result.stop_reason} ({result.llm_calls} LLM calls)")
    if result.estimate is None:
        return
    estimate = result.estimate
    for line in estimate.line_items:
        print(f"  {line.item_code:<18}{line.quantity:>9} {line.unit:<10}{line.unit_cost:>10}{line.total:>12}")
    print(f"  subtotal {estimate.subtotal}, markup {estimate.markup_amount}, total {estimate.grand_total} USD")
    for assumption in estimate.assumptions:
        print(f"  - {assumption}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("description", help="free-text remodeling scope")
    parser.add_argument("region", help='for example "Denver"')
    args = parser.parse_args()

    load_dotenv()
    langfuse = get_client()
    if not langfuse.auth_check():
        sys.exit("Langfuse auth failed: check the keys and LANGFUSE_BASE_URL in .env")

    try:
        result = run_agent(Scope(description=args.description, region=args.region))
    finally:
        langfuse.flush()  # a failed run is the one we most want to see
    print_result(result)
    print(f"time: {result.latency_s:.1f}s")
    print(f"tokens: {result.input_tokens} in, {result.output_tokens} out")
    print(f"trace: {langfuse.get_trace_url(trace_id=result.trace_id)}")


if __name__ == "__main__":
    main()
