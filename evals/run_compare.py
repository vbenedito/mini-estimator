"""Compare two saved eval reports and save the result as Markdown. Does not call the LLM.

Usage: uv run python evals/run_compare.py 2026-12-26-baseline-30-cases 2026-12-27-other-report

The names are the report files in evals/reports/ without the extension: first A (before), then B (after).
"""

import argparse
import sys
from pathlib import Path

from compare_report import comparison_markdown
from report import EvalReport

REPORTS_DIR = Path(__file__).parent / "reports"


def load_report(name: str) -> EvalReport:
    path = REPORTS_DIR / f"{name}.json"
    if not path.exists():
        sys.exit(f"{path} does not exist.")
    return EvalReport.model_validate_json(path.read_text())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", help="report before the change")
    parser.add_argument("b", help="report after the change")
    args = parser.parse_args()

    path = REPORTS_DIR / f"compare-{args.a}-vs-{args.b}.md"
    if path.exists():
        sys.exit(f"{path} already exists. Saved reports are never overwritten.")
    try:
        text = comparison_markdown(load_report(args.a), load_report(args.b))
    except ValueError as error:
        sys.exit(f"Cannot compare: {error}")
    path.write_text(text)
    print(f"comparison: {path}")


if __name__ == "__main__":
    main()
