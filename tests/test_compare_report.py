"""The comparison must say what is clear, what is not, and what the pairs leave out."""

from datetime import UTC, datetime

from cases import CASES
from compare_report import comparison_markdown
from report import CaseRun, EvalReport
from scoring import CaseScore

from mini_estimator.agent import AgentResult, StopReason
from mini_estimator.llm import LLMSettings

FAILED = {"valid_output": False, "item_recall": 0.0}
PERFECT = {
    "valid_output": True,
    "item_recall": 1.0,
    "item_precision": 1.0,
    "quantity_accuracy": 1.0,
    "markup_correct": True,
    "total_error": 0.0,
}


def make_report(label: str, *scores: dict[str, float | bool]) -> EvalReport:
    """One run per case, with scores chosen by hand."""
    result = AgentResult(estimate=None, stop_reason=StopReason.STEP_LIMIT, llm_calls=1, latency_s=1)
    return EvalReport(
        label=label,
        created_at=datetime(2026, 1, 2, tzinfo=UTC),
        git_commit="abc1234",
        uncommitted_changes=False,
        llm=LLMSettings(),
        runs=[
            CaseRun(case=case, result=result, score=CaseScore(case_id=case.id, **score))
            for case, score in zip(CASES, scores, strict=False)
        ],
    )


def row(text: str, start: str) -> str:
    return next(line for line in text.splitlines() if line.startswith(f"| {start} |"))


def test_a_clear_gain_is_better_and_counts_the_cases() -> None:
    a = make_report("a", *[FAILED] * 8, *[PERFECT] * 4)
    b = make_report("b", *[PERFECT] * 12)
    line = row(comparison_markdown(a, b), "Valid output")
    assert line.startswith("| Valid output | 33.3% | 100.0% | +66.7 |")
    assert line.endswith("| 12 | 8 / 0 | **B is better** |")


def test_a_small_mixed_change_is_not_clear() -> None:
    a = make_report("a", FAILED, FAILED, *[PERFECT] * 10)
    b = make_report("b", PERFECT, PERFECT, FAILED, *[PERFECT] * 9)
    assert row(comparison_markdown(a, b), "Valid output").endswith("| 12 | 2 / 1 | not clear |")


def test_a_larger_total_error_is_worse_even_when_it_is_too_cheap() -> None:
    a = make_report("a", *[PERFECT] * 12)
    b = make_report("b", *[PERFECT | {"total_error": -0.5}] * 12)
    line = row(comparison_markdown(a, b), "Total cost error (absolute)")
    assert "| +50.0 |" in line
    assert line.endswith("| 0 / 12 | **B is worse** |")


def test_few_cases_have_no_interval() -> None:
    a, b = make_report("a", *[FAILED] * 9), make_report("b", *[PERFECT] * 9)
    assert row(comparison_markdown(a, b), "Valid output").endswith(
        "| +100.0 | - | 9 | 9 / 0 | too few cases |"
    )


def test_a_new_estimate_with_a_mistake_is_shown_outside_the_pairs() -> None:
    a = make_report("a", FAILED, *[PERFECT] * 10)
    b = make_report("b", PERFECT | {"item_precision": 0.5}, *[PERFECT] * 10)
    text = comparison_markdown(a, b)
    assert row(text, "Item precision").endswith("| - | 10 | 0 / 0 | no case changed |")
    assert f"| {CASES[0].id} | B | 50.0% |" in text


def test_only_the_cases_that_changed_are_listed() -> None:
    a = make_report("a", PERFECT, PERFECT)
    b = make_report("b", FAILED, PERFECT)
    changed = comparison_markdown(a, b).split("## Cases that changed")[1]
    assert f"| {CASES[0].id} | Valid output | 100.0% | 0.0% | **worse** |" in changed
    assert CASES[1].id not in changed


def test_equal_reports_have_no_changes() -> None:
    a = make_report("a", PERFECT)
    assert comparison_markdown(a, a).count("None.") == 2
