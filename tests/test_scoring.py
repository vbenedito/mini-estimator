"""Scoring is plain code, so it is tested with hand-made estimates and no LLM.

Prices come from the CSVs, so no database is needed.
"""

from decimal import Decimal

import pytest
from case_format import EvalCase
from cases import CASES
from scoring import CaseScore, score_run

from mini_estimator.agent import AgentResult, StopReason
from mini_estimator.models import Estimate, LineItem, Scope
from mini_estimator.pricing_data import load_catalog, regional_cost
from mini_estimator.regions import load_regions, normalize_region

CATALOG = {item.code: item for item in load_catalog()}
REGIONS = {region.key: region for region in load_regions()}


def make_case(expected: list[dict], **fields) -> EvalCase:
    return EvalCase(
        id="test-case",
        scope=Scope(description="Some work", region="Denver"),
        expected_items=expected,
        note="A case made for a unit test.",
        **fields,
    )


def make_result(
    lines: list[tuple[str, object]],
    markup: str = "0.20",
    assumptions: tuple[str, ...] = (),
    region: str = "Denver",
) -> AgentResult:
    region_key = normalize_region(region)
    line_items = [
        LineItem(
            item_code=code,
            description=CATALOG[code].name,
            quantity=Decimal(str(quantity)),
            unit=CATALOG[code].unit,
            unit_cost=regional_cost(CATALOG[code], REGIONS[region_key]),
        )
        for code, quantity in lines
    ]
    estimate = Estimate(
        region=region_key,
        line_items=line_items,
        markup_pct=Decimal(markup),
        assumptions=list(assumptions),
    )
    return AgentResult(estimate=estimate, stop_reason=StopReason.COMPLETED, llm_calls=3, latency_s=1)


WALLS = {"codes": {"PNT-WALL"}, "quantity": 100}
CEILING = {"codes": {"PNT-CEIL"}, "quantity": 50}
EITHER_SINK = {"codes": {"PLB-SINK-BATH", "PLB-SINK-KIT"}, "quantity": 1}


@pytest.mark.parametrize("case", [c for c in CASES if c.expects_estimate], ids=lambda case: case.id)
def test_a_right_answer_gets_full_marks_in_every_real_case(case: EvalCase) -> None:
    lines = [(min(item.codes), item.quantity) for item in case.expected_items]
    notes = tuple(f"{work} is not in the catalog" for work in case.missing_work)
    score = score_run(case, make_result(lines, str(case.markup_pct), notes, case.scope.region))
    assert score == CaseScore(
        case_id=case.id,
        valid_output=True,
        item_recall=1,
        item_precision=1,
        quantity_accuracy=1,
        markup_correct=True,
        total_error=0,
        missing_work_reported=1 if case.missing_work else None,
    )


@pytest.mark.parametrize("reason", [r for r in StopReason if r != StopReason.COMPLETED])
def test_a_run_without_estimate_has_zero_recall_and_no_other_score(reason: StopReason) -> None:
    result = AgentResult(estimate=None, stop_reason=reason, llm_calls=10, latency_s=1)
    score = score_run(make_case([WALLS], missing_work=["window"]), result)
    assert score == CaseScore(case_id="test-case", valid_output=False, item_recall=0)


def test_a_missing_item_lowers_recall_only() -> None:
    score = score_run(make_case([WALLS, CEILING]), make_result([("PNT-WALL", 100)]))
    assert (score.item_recall, score.item_precision, score.quantity_accuracy) == (0.5, 1, 1)


def test_an_extra_item_lowers_precision_only() -> None:
    score = score_run(make_case([WALLS]), make_result([("PNT-WALL", 100), ("PNT-CEIL", 50)]))
    assert (score.item_recall, score.item_precision, score.quantity_accuracy) == (1, 0.5, 1)


def test_nothing_right_leaves_no_quantity_to_judge() -> None:
    score = score_run(make_case([WALLS]), make_result([("PNT-CEIL", 100)]))
    assert (score.item_recall, score.item_precision, score.quantity_accuracy) == (0, 0, None)


def test_optional_items_change_no_score() -> None:
    case = make_case([WALLS], optional_codes={"DEM-FLOOR"})
    without = score_run(case, make_result([("PNT-WALL", 100)]))
    with_optional = score_run(case, make_result([("PNT-WALL", 100), ("DEM-FLOOR", 60)]))
    assert with_optional == without


def test_only_optional_items_leave_no_precision() -> None:
    case = make_case([WALLS], optional_codes={"DEM-FLOOR"})
    score = score_run(case, make_result([("DEM-FLOOR", 60)]))
    assert (score.item_recall, score.item_precision, score.total_error) == (0, None, -1)


def test_lines_with_the_same_code_are_added_up() -> None:
    score = score_run(make_case([WALLS]), make_result([("PNT-WALL", 60), ("PNT-WALL", 40)]))
    assert (score.item_precision, score.quantity_accuracy, score.total_error) == (1, 1, 0)


@pytest.mark.parametrize(
    ("quantity", "accuracy"), [(95, 1), (105, 1), ("94.99", 0), ("105.01", 0), (10, 0)]
)
def test_quantity_tolerance_includes_its_limits(quantity: object, accuracy: float) -> None:
    score = score_run(make_case([WALLS]), make_result([("PNT-WALL", quantity)]))
    assert score.quantity_accuracy == accuracy


@pytest.mark.parametrize("code", ["PLB-SINK-BATH", "PLB-SINK-KIT"])
def test_any_alternative_is_right_and_is_compared_with_its_own_total(code: str) -> None:
    score = score_run(make_case([EITHER_SINK]), make_result([(code, 1)]))
    assert (score.item_recall, score.item_precision, score.total_error) == (1, 1, 0)


def test_both_alternatives_together_are_one_match_and_one_extra() -> None:
    result = make_result([("PLB-SINK-BATH", 1), ("PLB-SINK-KIT", 1)])
    score = score_run(make_case([EITHER_SINK]), result)
    assert (score.item_recall, score.item_precision) == (1, 0.5)
    assert score.total_error > 0


def test_total_error_is_signed_and_includes_the_markup() -> None:
    case = make_case([WALLS])
    half = score_run(case, make_result([("PNT-WALL", 50)]))
    no_markup = score_run(case, make_result([("PNT-WALL", 100)], markup="0"))
    assert half.total_error == pytest.approx(-0.5)
    assert no_markup.markup_correct is False
    assert no_markup.total_error == pytest.approx(1 / 1.2 - 1)


def test_missing_work_is_found_in_any_letter_case() -> None:
    case = make_case([WALLS], missing_work=["window", "backsplash"])
    result = make_result([("PNT-WALL", 100)], assumptions=("Windows are not in the catalog.",))
    assert score_run(case, result).missing_work_reported == 0.5


@pytest.mark.parametrize(
    "note",
    [
        "Doors and windows not deducted from wall area or perimeter.",  # from the tool
        "Wall area includes all surfaces except doors and windows.",  # rewritten by the agent, S07
    ],
)
def test_a_measuring_note_is_not_a_report_of_missing_windows(note: str) -> None:
    case = make_case([WALLS], missing_work=["window"])
    result = make_result([("PNT-WALL", 100)], assumptions=(note,))
    assert score_run(case, result).missing_work_reported == 0


def ended_without_estimate(reason: StopReason, text: str | None = None) -> AgentResult:
    return AgentResult(estimate=None, stop_reason=reason, llm_calls=2, latency_s=1, final_text=text)


NOTHING_FITS = make_case([], missing_work=["roof", "gutter"])


@pytest.mark.parametrize(
    ("result", "right"),
    [
        (ended_without_estimate(StopReason.NO_TOOL_CALL, "The catalog has no Roof or gutters."), True),
        (ended_without_estimate(StopReason.NO_TOOL_CALL, "The catalog has no roof work."), False),
        (ended_without_estimate(StopReason.NO_TOOL_CALL, "Roof and gutters: about $9,000."), False),
        (ended_without_estimate(StopReason.EMPTY_ANSWER), False),
        (ended_without_estimate(StopReason.STEP_LIMIT), False),
        (make_result([("PNT-WALL", 100)], assumptions=("No roof or gutters.",)), False),
    ],
)
def test_declining_needs_a_text_that_names_the_missing_work(result: AgentResult, right: bool) -> None:
    score = score_run(NOTHING_FITS, result)
    assert score == CaseScore(case_id="test-case", declined_correctly=right)
