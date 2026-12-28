"""Run the agent on the eval cases, score each run, and save a report as Markdown and JSON.

Usage: uv run python evals/run_evals.py baseline
       uv run python evals/run_evals.py try-one --case paint-bedroom-walls
       uv run python evals/run_evals.py varied --temperature 0.7 --repeats 3

Cases run one at a time: in parallel they would share the same local model and the latency would be wrong.
"""

import argparse
import subprocess
import sys
from datetime import UTC, datetime
from itertools import product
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


def run_case(case: EvalCase, model: BaseChatModel, seed: int | None = None) -> CaseRun:
    result = run_agent(case.scope, model)
    return CaseRun(
        case=case,
        result=result,
        score=score_run(case, result),
        trace_url=get_client().get_trace_url(trace_id=result.trace_id),
        seed=seed,
    )


def seeds_for(repeats: int, temperature: float) -> list[int | None]:
    """One seed per repetition. At temperature 0 nothing is random, so there is no seed and no repetition."""
    if repeats < 1:
        raise ValueError("--repeats must be 1 or more.")
    if temperature == 0:
        if repeats > 1:
            raise ValueError("At temperature 0 every repetition gives the same answer. Set --temperature too.")
        return [None]
    return list(range(repeats))


def report_files(name: str) -> tuple[Path, Path]:
    """The JSON and Markdown files. Not Path.with_suffix: it would cut "qwen3.5-9b" at the dot."""
    return REPORTS_DIR / f"{name}.json", REPORTS_DIR / f"{name}.md"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", help='name of the report, e.g. "baseline"')
    parser.add_argument("--case", choices=[case.id for case in CASES], help="run only this case")
    parser.add_argument("--repeats", type=int, default=1, help="runs per case, each with its own seed")
    parser.add_argument("--temperature", type=float, help="instead of LLM_TEMPERATURE")
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    load_dotenv()
    settings = LLMSettings.from_env()
    if args.temperature is not None:
        settings = LLMSettings.model_validate(settings.model_dump() | {"temperature": args.temperature})
    try:
        seeds = seeds_for(args.repeats, settings.temperature)
    except ValueError as error:
        sys.exit(str(error))
    now = datetime.now(UTC)
    json_file, markdown_file = report_files(f"{now:%Y-%m-%d}-{args.label}")
    if json_file.exists():
        sys.exit(f"{json_file} already exists. Choose another label: old reports are the comparison.")
    langfuse = get_client()
    if not langfuse.auth_check():
        sys.exit("Langfuse auth failed: check the keys and LANGFUSE_BASE_URL in .env")

    report = EvalReport(
        label=args.label,
        created_at=now,
        git_commit=_git("rev-parse", "--short", "HEAD"),
        uncommitted_changes=bool(_git("status", "--porcelain")),
        llm=settings,
        runs=[],
    )
    get_chat_model(settings).invoke("Say ok.")  # warm-up: loading the model must not count as latency of the first case

    cases = [case for case in CASES if args.case in (None, case.id)]
    try:
        # All cases with one seed, then all with the next: a slow period of the machine hits every case.
        for number, (seed, case) in enumerate(product(seeds, cases), start=1):
            model = get_chat_model(settings.model_copy(update={"seed": seed}))
            run = run_case(case, model, seed)
            report.runs.append(run)
            print(f"[{number}/{len(seeds) * len(cases)}] {case.id}: {run.result.stop_reason}, {run.result.latency_s:.1f}s")
    finally:
        langfuse.flush()

    REPORTS_DIR.mkdir(exist_ok=True)
    json_file.write_text(report.model_dump_json(indent=2) + "\n")
    markdown_file.write_text(to_markdown(report))
    print(f"report: {markdown_file}")


if __name__ == "__main__":
    main()
