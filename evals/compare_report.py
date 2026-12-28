"""Turn the comparison of two eval reports into Markdown for people to read. Pure functions."""

from collections.abc import Sequence

from compare import PairedDifference, pair_cases, paired_difference
from report import QUALITY_METRICS, EvalReport, average, percentile, value_by_case

# Below this no interval is shown. With 2 equal cases its width is 0, which looks like certainty.
MIN_CASES = 10
LOWER_IS_BETTER = {"Invented markup", "Total cost error (absolute)"}
NEEDS_ESTIMATE = [
    (name, get)
    for name, get in QUALITY_METRICS
    if name not in {"Fully right", "Valid output", "Item recall", "Declined correctly"}
]


def comparison_markdown(a: EvalReport, b: EvalReport) -> str:
    lines = [
        f"# A vs B: {a.label} vs {b.label}",
        "",
        "| | A | B |",
        "|---|---|---|",
        *_header_rows(a, b),
        "",
        "## Summary",
        "",
        "Each metric uses only the cases that have a value in both A and B, so an average here can differ "
        "from the one in the report of A or B.",
        "",
        "- **Interval**: where the average difference could be with other cases like these (95%). If it "
        "touches zero, the data does not show a difference. That is not proof that A and B are equal.",
        f"- No interval is shown for a metric with fewer than {MIN_CASES} cases, or when no case changed.",
        "- With many metrics, one can look clear by chance. Trust most the one chosen before the run.",
        "",
        "| Metric | A | B | B - A (points) | 95% interval (points) | Cases | Better / worse | Reading |",
        "|---|---|---|---|---|---|---|---|",
        *_summary_rows(a, b),
        "",
        "## Cost of one run",
        "",
        "| | A | B |",
        "|---|---|---|",
        *_cost_rows(a, b),
        "",
        "## Estimates that exist only in A or only in B",
        "",
        "They have no pair, so they are not in the summary (except in fully right, valid output and recall). "
        "New estimates can show mistakes that a failed run was hiding.",
        "",
        *_one_side_section(a, b),
        "",
        "## Cases that changed",
        "",
        *_changed_section(a, b),
    ]
    return "\n".join(lines) + "\n"


def _header_rows(a: EvalReport, b: EvalReport) -> list[str]:
    def code(report: EvalReport) -> str:
        return f"`{report.git_commit}`{' + uncommitted changes' if report.uncommitted_changes else ''}"

    def model(report: EvalReport) -> str:
        thinking = "on" if report.llm.thinking else "off"
        return f"`{report.llm.model}`, temperature {report.llm.temperature:g}, thinking {thinking}"

    return [
        f"| Date | {a.created_at:%Y-%m-%d %H:%M %Z} | {b.created_at:%Y-%m-%d %H:%M %Z} |",
        f"| Code | {code(a)} | {code(b)} |",
        f"| Model | {model(a)} | {model(b)} |",
        f"| Runs | {len(a.runs)} | {len(b.runs)} |",
    ]


def _summary_rows(a: EvalReport, b: EvalReport) -> list[str]:
    rows = []
    for name, get in QUALITY_METRICS:
        pairs = pair_cases(a.runs, b.runs, get)
        result = paired_difference(pairs)
        if result is None:
            rows.append(f"| {name} | - | - | - | - | 0 | - | no pairs |")
            continue
        changes = [_is_better(name, pair.difference) for pair in pairs if _changed(pair.difference)]
        has_interval = result.cases >= MIN_CASES and changes
        interval = f"{_points(result.low)} to {_points(result.high)}" if has_interval else "-"
        cells = [
            name,
            f"{result.mean_a:.1%}",
            f"{result.mean_b:.1%}",
            _points(result.difference),
            interval,
            str(result.cases),
            f"{changes.count(True)} / {changes.count(False)}",
            _reading(name, result) if changes else "no case changed",
        ]
        rows.append(f"| {' | '.join(cells)} |")
    return rows


def _reading(name: str, result: PairedDifference) -> str:
    if result.cases < MIN_CASES:
        return "too few cases"
    if result.low <= 0 <= result.high:
        return "not clear"
    return "**B is better**" if _is_better(name, result.difference) else "**B is worse**"


def _cost_rows(a: EvalReport, b: EvalReport) -> list[str]:
    def row(name: str, values: Sequence[float | None], form: str) -> str:
        return f"| {name} | {' | '.join('-' if v is None else format(v, form) for v in values)} |"

    sides = [[run.result for run in report.runs] for report in (a, b)]
    return [
        row("Latency p50 (s)", [percentile([r.latency_s for r in side], 50) for side in sides], ".1f"),
        row("Latency p95 (s)", [percentile([r.latency_s for r in side], 95) for side in sides], ".1f"),
        row("Input tokens (average)", [average([r.input_tokens for r in side])[0] for side in sides], ",.0f"),
        row("Output tokens (average)", [average([r.output_tokens for r in side])[0] for side in sides], ",.0f"),
        row("LLM calls (average)", [average([r.llm_calls for r in side])[0] for side in sides], ".1f"),
    ]


def _one_side_section(a: EvalReport, b: EvalReport) -> list[str]:
    """The scores of the cases that ended with an estimate in only one of the two."""
    values_a = {name: value_by_case(a.runs, get) for name, get in NEEDS_ESTIMATE}
    values_b = {name: value_by_case(b.runs, get) for name, get in NEEDS_ESTIMATE}
    rows = []
    for side, here, there in (("A", values_a, values_b), ("B", values_b, values_a)):
        for case_id, precision in here["Item precision"].items():
            if precision is not None and there["Item precision"][case_id] is None:
                scores = [_percent(here[name][case_id]) for name, _ in NEEDS_ESTIMATE]
                rows.append(f"| {case_id} | {side} | {' | '.join(scores)} |")
    if not rows:
        return ["None."]
    names = [name for name, _ in NEEDS_ESTIMATE]
    return [f"| Case | Only in | {' | '.join(names)} |", f"|---|---|{'---|' * len(names)}", *rows]


def _changed_section(a: EvalReport, b: EvalReport) -> list[str]:
    rows = [
        f"| {pair.case_id} | {name} | {pair.a:.1%} | {pair.b:.1%} "
        f"| {'better' if _is_better(name, pair.difference) else '**worse**'} |"
        for name, get in QUALITY_METRICS
        for pair in pair_cases(a.runs, b.runs, get)
        if _changed(pair.difference)
    ]
    return ["| Case | Metric | A | B | |", "|---|---|---|---|---|", *rows] if rows else ["None."]


def _changed(difference: float) -> bool:
    return abs(difference) > 1e-9


def _is_better(name: str, difference: float) -> bool:
    return difference < 0 if name in LOWER_IS_BETTER else difference > 0


def _points(value: float) -> str:
    """A difference between two percentages is in points: from 50% to 60% is +10 points, not +10%."""
    return f"{value * 100:+.1f}"


def _percent(value: float | None) -> str:
    return "-" if value is None else f"{value:.1%}"
