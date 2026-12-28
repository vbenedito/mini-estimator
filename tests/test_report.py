"""The report must show the right averages and must not hide failed runs."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from case_format import EvalCase
from cases import CASES
from report import CaseRun, EvalReport, average, percentile, to_markdown
from scoring import score_run

from mini_estimator.agent import AgentResult, StopReason
from mini_estimator.llm import LLMSettings
from mini_estimator.models import Estimate, LineItem

REPORTS_DIR = Path(__file__).parents[1] / "evals" / "reports"
CASE = CASES[0]  # paint-bedroom-walls: 352 sq ft of PNT-WALL


def make_run(
    quantity: int | None, latency_s: float = 10, tokens: int | None = 1000, case_id: str = CASE.id
) -> CaseRun:
    """A run of the first case. quantity=None means that it ended without an estimate.

    Another case_id makes it count as another case. The same one makes it a repeated run.
    """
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
    case = CASE.model_copy(update={"id": case_id})
    return CaseRun(case=case, result=result, score=score_run(case, result))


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
    text = to_markdown(make_report(make_run(352), make_run(None, case_id="other")))
    assert "| Valid output | 50.0% | 2 of 2 |" in text
    assert "| Item recall | 50.0% | 2 of 2 |" in text
    assert "| Quantity accuracy | 100.0% | 1 of 2 |" in text
    assert "**No estimate**: `step_limit`" in text


def test_total_errors_do_not_cancel_each_other() -> None:
    text = to_markdown(make_report(make_run(176), make_run(528, case_id="other")))  # -50% and +50%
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


def test_repeated_runs_do_not_give_a_case_more_weight() -> None:
    """One case failed once. The other ran 3 times and always passed. Two cases, so 50%, not 75%."""
    repeated = [make_run(352).model_copy(update={"seed": seed}) for seed in range(3)]
    text = to_markdown(make_report(make_run(None, case_id="other"), *repeated))
    assert "| Valid output | 50.0% | 2 of 2 |" in text
    assert f"| {CASE.id} (seed 2) | yes |" in text


def test_the_header_says_how_many_runs_each_case_had() -> None:
    assert "- Runs: 1, one per case" in to_markdown(make_report(make_run(352)))
    assert "- Runs: 2, 1 cases with 2 runs each" in to_markdown(make_report(make_run(352), make_run(352)))


def test_groups_have_their_own_averages() -> None:
    text = to_markdown(make_report(make_run(352), make_run(None, case_id="other")))
    assert "| basic | 2 | 50.0% | 50.0% | 50.0% | 100.0% |" in text
    assert "| units |" not in text  # a group without runs is left out


def test_a_declined_run_shows_its_text_and_stays_out_of_the_other_averages() -> None:
    case = EvalCase(
        id="new-roof", scope=CASE.scope, expected_items=[], missing_work=["roof"], note="For this test."
    )
    result = AgentResult(
        estimate=None,
        stop_reason=StopReason.NO_TOOL_CALL,
        llm_calls=2,
        latency_s=1,
        final_text="The catalog\nhas no roof.",
    )
    declined = CaseRun(case=case, result=result, score=score_run(case, result))
    text = to_markdown(make_report(make_run(352), declined))
    assert "| Fully right | 100.0% | 2 of 2 |" in text  # the only quality metric that covers both
    assert "| Valid output | 100.0% | 1 of 2 |" in text
    assert "| Declined correctly | 100.0% | 1 of 2 |" in text
    assert "- Text: The catalog has no roof." in text


@pytest.mark.parametrize("path", sorted(REPORTS_DIR.glob("*.json")), ids=lambda path: path.stem)
def test_saved_reports_still_load_and_keep_their_scores(path: Path) -> None:
    """Old reports are the comparison, so a change in the format or the metrics must not break them."""
    report = EvalReport.model_validate_json(path.read_text())
    assert [score_run(run.case, run.result) for run in report.runs] == [run.score for run in report.runs]
