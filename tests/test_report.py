"""The report must show the right averages and must not hide failed runs."""

from datetime import UTC, datetime

import pytest
from cases import CASES
from report import CaseRun, EvalReport, average, percentile, to_markdown
from scoring import score_run

from mini_estimator.agent import AgentResult, StopReason
from mini_estimator.llm import LLMSettings
from mini_estimator.models import Estimate, LineItem

CASE = CASES[0]  # paint-bedroom-walls: 352 sq ft of PNT-WALL


def make_run(quantity: int | None, latency_s: float = 10, tokens: int | None = 1000) -> CaseRun:
    """A run of the first case. quantity=None means that it ended without an estimate."""
    estimate = None
    if quantity is not None:
        line = LineItem(
            item_code="PNT-WALL",
            description="Interior wall paint",
            quantity=quantity,
            unit="sq_ft",
            unit_cost="3.15",
        )
        estimate = Estimate(region="denver_co", line_items=[line], markup_pct="0.20")
    result = AgentResult(
        estimate=estimate,
        stop_reason=StopReason.COMPLETED if estimate else StopReason.STEP_LIMIT,
        llm_calls=3,
        latency_s=latency_s,
        input_tokens=tokens,
        output_tokens=tokens,
    )
    return CaseRun(case=CASE, result=result, score=score_run(CASE, result))


def make_report(*runs: CaseRun) -> EvalReport:
    return EvalReport(
        label="test",
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
        git_commit="abc1234",
        uncommitted_changes=False,
        llm=LLMSettings(),
        runs=list(runs),
    )


def test_average_ignores_missing_values_and_says_how_many_it_used() -> None:
    assert average([1, None, 0]) == (0.5, 2)
    assert average([None]) == (None, 0)


@pytest.mark.parametrize(("percent", "expected"), [(50, 5), (95, 10), (0, 1), (100, 10)])
def test_percentile_is_a_value_that_happened(percent: float, expected: float) -> None:
    assert percentile([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], percent) == expected


def test_a_failed_run_counts_in_recall_and_is_visible_in_the_case_counts() -> None:
    text = to_markdown(make_report(make_run(352), make_run(None)))
    assert "| Valid output | 50.0% | 2 of 2 |" in text
    assert "| Item recall | 50.0% | 2 of 2 |" in text
    assert "| Quantity accuracy | 100.0% | 1 of 2 |" in text
    assert "**No estimate**: `step_limit`" in text


def test_total_errors_do_not_cancel_each_other() -> None:
    text = to_markdown(make_report(make_run(176), make_run(528)))  # -50% and +50%
    assert "| Total cost error (absolute) | 50.0% | 2 of 2 |" in text


def test_unknown_tokens_are_a_dash() -> None:
    assert "| Input tokens (average) | - |" in to_markdown(make_report(make_run(352, tokens=None)))


def test_uncommitted_changes_are_shown() -> None:
    report = make_report(make_run(352)).model_copy(update={"uncommitted_changes": True})
    assert "`abc1234` + uncommitted changes" in to_markdown(report)


def test_the_json_file_can_be_loaded_and_scored_again() -> None:
    report = make_report(make_run(352), make_run(None))
    loaded = EvalReport.model_validate_json(report.model_dump_json())
    assert [score_run(run.case, run.result) for run in loaded.runs] == [run.score for run in report.runs]
