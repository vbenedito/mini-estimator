"""The comparison must pair the right cases and must not sound more certain than the data."""

import pytest
from cases import CASES
from compare import CasePair, bootstrap_interval, pair_cases, paired_difference
from report import CaseRun
from scoring import CaseScore

from mini_estimator.agent import AgentResult, StopReason


def make_run(case_number: int, recall: float | None) -> CaseRun:
    """A run with a score chosen by hand. Only the score matters here, not the answer."""
    case = CASES[case_number]
    result = AgentResult(estimate=None, stop_reason=StopReason.STEP_LIMIT, llm_calls=1, latency_s=1)
    return CaseRun(case=case, result=result, score=CaseScore(case_id=case.id, item_recall=recall))


def recall(score: CaseScore) -> float | None:
    return score.item_recall


def make_pairs(fixed: int, broken: int, equal: int) -> list[CasePair]:
    sides = [(0, 1)] * fixed + [(1, 0)] * broken + [(1, 1)] * equal
    return [CasePair(case_id=str(number), a=a, b=b) for number, (a, b) in enumerate(sides)]


def test_cases_are_paired_by_id_not_by_position() -> None:
    pairs = pair_cases([make_run(0, 0.0), make_run(1, 1.0)], [make_run(1, 1.0), make_run(0, 0.5)], recall)
    assert [(p.case_id, p.difference) for p in pairs] == [(CASES[0].id, 0.5), (CASES[1].id, 0.0)]


def test_a_case_without_a_value_on_one_side_is_left_out() -> None:
    pairs = pair_cases([make_run(0, None), make_run(1, 1.0)], [make_run(0, 1.0), make_run(1, 1.0)], recall)
    assert [p.case_id for p in pairs] == [CASES[1].id]


def test_repeated_runs_are_averaged_and_count_as_one_case() -> None:
    runs_b = [make_run(0, 1.0), make_run(0, 1.0), make_run(0, 0.0), make_run(0, 0.0)]
    pairs = pair_cases([make_run(0, 0.0)], runs_b, recall)
    assert [(p.a, p.b) for p in pairs] == [(0.0, 0.5)]


def test_a_case_missing_on_one_side_is_an_error() -> None:
    with pytest.raises(ValueError, match=CASES[1].id):
        pair_cases([make_run(0, 1.0), make_run(1, 1.0)], [make_run(0, 1.0)], recall)


def test_a_case_that_was_edited_is_an_error() -> None:
    run = make_run(0, 1.0)
    edited = run.model_copy(update={"case": run.case.model_copy(update={"missing_work": ("window",)})})
    with pytest.raises(ValueError, match="not the same"):
        pair_cases([run], [edited], recall)


def test_the_difference_is_the_average_of_the_pairs() -> None:
    result = paired_difference(make_pairs(fixed=2, broken=1, equal=1))
    assert result is not None
    assert (result.cases, result.mean_a, result.mean_b, result.difference) == (4, 0.5, 0.75, 0.25)
    assert result.low <= result.difference <= result.high


def test_nothing_to_compare_has_no_result() -> None:
    assert paired_difference([]) is None


def test_a_large_effect_is_clear_and_a_small_one_is_not() -> None:
    large = paired_difference(make_pairs(fixed=8, broken=0, equal=20))
    small = paired_difference(make_pairs(fixed=3, broken=2, equal=23))
    assert large is not None and small is not None
    assert large.low > 0
    assert small.low < 0 < small.high


def test_more_cases_give_a_narrower_interval() -> None:
    low_10, high_10 = bootstrap_interval([0, 1] * 5)
    low_100, high_100 = bootstrap_interval([0, 1] * 50)
    assert high_100 - low_100 < high_10 - low_10


def test_the_interval_matches_the_formula_for_a_mean() -> None:
    """For 100 values, half 0 and half 1, theory says 0.5 +- 1.96 * 0.5 / sqrt(100)."""
    assert bootstrap_interval([0, 1] * 50) == pytest.approx((0.402, 0.598), abs=0.015)


def test_the_same_data_always_gives_the_same_interval() -> None:
    assert bootstrap_interval([0, 1, 1]) == bootstrap_interval([0, 1, 1])
