"""Run the agent on the eval cases, score each run, and save a report as Markdown and JSON.

Usage: uv run python evals/run_evals.py baseline
       uv run python evals/run_evals.py try-one --case paint-bedroom-walls

Cases run one at a time: in parallel they would share the same local model and the latency would be wrong.
"""

import argparse
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.language_models import BaseChatModel
from langfuse import get_client

from case_format import EvalCase
from cases import CASES
from mini_estimator.agent import run_agent
from mini_estimator.llm import LLMSettings, get_chat_model
from report import CaseRun, EvalReport, to_markdown
from scoring import score_run

REPORTS_DIR = Path(__file__).parent / "reports"


def run_case(case: EvalCase, model: BaseChatModel) -> CaseRun:
    result = run_agent(case.scope, model)
    return CaseRun(
        case=case,
        result=result,
        score=score_run(case, result),
        trace_url=get_client().get_trace_url(trace_id=result.trace_id),
    )


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", help='name of the report, e.g. "baseline"')
    parser.add_argument("--case", choices=[case.id for case in CASES], help="run only this case")
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    load_dotenv()
    now = datetime.now(UTC)
    path = REPORTS_DIR / f"{now:%Y-%m-%d}-{args.label}"
    if path.with_suffix(".json").exists():
        sys.exit(f"{path}.json already exists. Choose another label: old reports are the comparison.")
    langfuse = get_client()
    if not langfuse.auth_check():
        sys.exit("Langfuse auth failed: check the keys and LANGFUSE_BASE_URL in .env")

    settings = LLMSettings.from_env()
    report = EvalReport(
        label=args.label,
        created_at=now,
        git_commit=_git("rev-parse", "--short", "HEAD"),
        uncommitted_changes=bool(_git("status", "--porcelain")),
        llm=settings,
        runs=[],
    )
    model = get_chat_model(settings)
    model.invoke("Say ok.")  # warm-up: loading the model must not count as latency of the first case

    cases = [case for case in CASES if args.case in (None, case.id)]
    try:
        for number, case in enumerate(cases, start=1):
            run = run_case(case, model)
            report.runs.append(run)
            print(f"[{number}/{len(cases)}] {case.id}: {run.result.stop_reason}, {run.result.latency_s:.1f}s")
    finally:
        langfuse.flush()

    REPORTS_DIR.mkdir(exist_ok=True)
    path.with_suffix(".json").write_text(report.model_dump_json(indent=2) + "\n")
    path.with_suffix(".md").write_text(to_markdown(report))
    print(f"report: {path}.md")


if __name__ == "__main__":
    main()
