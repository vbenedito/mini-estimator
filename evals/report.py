"""Turn eval runs into a report: averages, percentiles, and Markdown for people to read.

Pure functions. The JSON file is just EvalReport as JSON. It keeps the full result of every run, so a
new metric can be computed later without calling the LLM again.
"""

from collections import defaultdict
from collections.abc import Callable, Sequence
from datetime import datetime
from math import ceil

from pydantic import BaseModel

from case_format import CaseTag, EvalCase
from mini_estimator.agent import AgentResult
from mini_estimator.llm import LLMSettings
from scoring import CaseScore, fully_right, invented_markup


class CaseRun(BaseModel):
    """One case, what the agent answered, and its scores."""

    case: EvalCase
    result: AgentResult
    score: CaseScore
    trace_url: str | None = None
    seed: int | None = None  # different in each repeated run of a case


class EvalReport(BaseModel):
    """Everything needed to read the numbers later, including what produced them."""

    label: str
    created_at: datetime
    git_commit: str
    uncommitted_changes: bool  # True means the commit alone does not reproduce this report
    llm: LLMSettings
    runs: list[CaseRun]


def average(values: Sequence[float | None]) -> tuple[float | None, int]:
    """Mean of the values that exist, and how many they are."""
    known = [value for value in values if value is not None]
    return (sum(known) / len(known) if known else None), len(known)


def value_by_case(
    runs: Sequence[CaseRun], metric: Callable[[CaseRun], float | None]
) -> dict[str, float | None]:
    """One value per case. Repeated runs are averaged first: ten runs of a case are still one case."""
    values: dict[str, list[float | None]] = defaultdict(list)
    for run in runs:
        values[run.case.id].append(metric(run))
    return {case_id: average(case_values)[0] for case_id, case_values in values.items()}


def percentile(values: Sequence[float], percent: float) -> float:
    """Nearest rank: always a value that really happened. With 10 values, p95 is the largest one."""
    ordered = sorted(values)
    return ordered[max(ceil(percent / 100 * len(ordered)), 1) - 1]


# A metric reads the whole run, so one that is not in CaseScore can also be computed for old reports.
QUALITY_METRICS: list[tuple[str, Callable[[CaseRun], float | None]]] = [
    ("Fully right", lambda r: fully_right(r.score)),
    ("Valid output", lambda r: r.score.valid_output),
    ("Item recall", lambda r: r.score.item_recall),
    ("Item precision", lambda r: r.score.item_precision),
    ("Quantity accuracy", lambda r: r.score.quantity_accuracy),
    ("Markup accuracy", lambda r: r.score.markup_correct),
    ("Invented markup", lambda r: invented_markup(r.case, r.result)),
    ("Missing work reported", lambda r: r.score.missing_work_reported),
    ("Declined correctly", lambda r: r.score.declined_correctly),
    ("Total cost error (absolute)", lambda r: None if r.score.total_error is None else abs(r.score.total_error)),
]


def to_markdown(report: EvalReport) -> str:
    changes = " + uncommitted changes" if report.uncommitted_changes else ""
    lines = [
        f"# Eval report: {report.label}",
        "",
        f"- Date: {report.created_at:%Y-%m-%d %H:%M %Z}",
        f"- Code: `{report.git_commit}`{changes}",
        f"- Model: `{report.llm.model}` ({report.llm.provider}), temperature {report.llm.temperature:g}, "
        f"thinking {'on' if report.llm.thinking else 'off'}",
        f"- Runs: {_run_count(report)}",
        "",
        "## Summary",
        "",
        "Each case has the same weight: repeated runs of a case are averaged first. `Cases` is how many had "
        "a value for that metric.",
        "",
        "| Metric | Average | Cases |",
        "|---|---|---|",
        *_quality_rows(report),
        "",
        "| Cost of one run | Value |",
        "|---|---|",
        *_cost_rows(report),
        "",
        "## Averages by group",
        "",
        "A group has few cases: read it as a hint of where to look, not as proof.",
        "",
        f"| Group | Cases | {' | '.join(name for name, _ in QUALITY_METRICS)} |",
        f"|---|---|{'---|' * len(QUALITY_METRICS)}",
        *_group_rows(report),
        "",
        "## Scores by case",
        "",
        "| Case | Valid | Recall | Precision | Quantity | Markup | Missing work | Declined | Total error "
        "| Time |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *(_score_row(run) for run in report.runs),
        "",
        "## Answers",
        *(line for run in report.runs for line in _answer(run)),
    ]
    return "\n".join(lines) + "\n"


def _run_count(report: EvalReport) -> str:
    cases = len({run.case.id for run in report.runs})
    if len(report.runs) == cases:
        return f"{cases}, one per case"
    return f"{len(report.runs)}, {cases} cases with {len(report.runs) / cases:g} runs each"


def _run_name(run: CaseRun) -> str:
    return run.case.id if run.seed is None else f"{run.case.id} (seed {run.seed})"


def _quality_rows(report: EvalReport) -> list[str]:
    rows = []
    for name, get in QUALITY_METRICS:
        values = value_by_case(report.runs, get)
        mean, count = average(list(values.values()))
        rows.append(f"| {name} | {_percent(mean)} | {count} of {len(values)} |")
    return rows


def _group_rows(report: EvalReport) -> list[str]:
    rows = []
    for tag in CaseTag:
        runs = [run for run in report.runs if run.case.tag == tag]
        if runs:
            by_case = [value_by_case(runs, get) for _, get in QUALITY_METRICS]
            averages = [_percent(average(list(values.values()))[0]) for values in by_case]
            rows.append(f"| {tag} | {len(by_case[0])} | {' | '.join(averages)} |")
    return rows


def _cost_rows(report: EvalReport) -> list[str]:
    latencies = [run.result.latency_s for run in report.runs]
    tokens_in, _ = average([run.result.input_tokens for run in report.runs])
    tokens_out, _ = average([run.result.output_tokens for run in report.runs])
    calls, _ = average([run.result.llm_calls for run in report.runs])
    return [
        f"| Latency p50 | {percentile(latencies, 50):.1f} s |",
        f"| Latency p95 | {percentile(latencies, 95):.1f} s |",
        f"| Input tokens (average) | {_number(tokens_in)} |",
        f"| Output tokens (average) | {_number(tokens_out)} |",
        f"| LLM calls (average) | {calls:.1f} |",
    ]


def _score_row(run: CaseRun) -> str:
    s = run.score
    cells = [
        _run_name(run),
        _yes_no(s.valid_output),
        _percent(s.item_recall),
        _percent(s.item_precision),
        _percent(s.quantity_accuracy),
        _yes_no(s.markup_correct),
        _percent(s.missing_work_reported),
        _yes_no(s.declined_correctly),
        "-" if s.total_error is None else f"{s.total_error:+.1%}",
        f"{run.result.latency_s:.1f} s",
    ]
    return f"| {' | '.join(cells)} |"


def _answer(run: CaseRun) -> list[str]:
    """What was expected next to what came back, to read the failures."""
    case, estimate = run.case, run.result.estimate
    lines = ["", f"### {_run_name(run)}", "", f"> {case.scope.description} ({case.scope.region})", ""]
    lines += [
        f"- Expected: {' or '.join(sorted(item.codes))}, quantity {item.quantity:.2f}"
        for item in case.expected_items
    ]
    if case.expects_estimate:
        lines.append(f"- Expected markup: {case.markup_pct:.0%}")
    else:
        lines.append("- Expected: no estimate, and a text that says why")
    if case.missing_work:
        lines.append(f"- Expected to be reported as missing: {', '.join(case.missing_work)}")
    if estimate is None:
        lines.append(f"- **No estimate**: `{run.result.stop_reason}`")
        if run.result.final_text:
            lines.append(f"- Text: {' '.join(run.result.final_text.split())}")
    else:
        lines += [
            f"- Got: {line.item_code}, quantity {line.quantity:.2f}, {line.total} USD"
            for line in estimate.line_items
        ]
        lines.append(f"- Got markup: {estimate.markup_pct:.0%}, total {estimate.grand_total} USD")
        lines += [f"- Assumption: {text}" for text in estimate.assumptions]
    if run.trace_url:
        lines.append(f"- [Trace]({run.trace_url})")
    return lines


def _percent(value: float | None) -> str:
    return "-" if value is None else f"{value:.1%}"


def _number(value: float | None) -> str:
    return "-" if value is None else f"{value:,.0f}"


def _yes_no(value: bool | None) -> str:
    return "-" if value is None else ("yes" if value else "**no**")
