"""The eval case format rejects cases that are misspelled, contradictory or impossible to score."""

from decimal import Decimal
from typing import Any

import pytest
from case_format import EvalCase, reference_problems
from pydantic import ValidationError


def make_case(**changes: Any) -> EvalCase:
    data: dict[str, Any] = {
        "id": "paint-bedroom-walls",
        "scope": {"description": "Paint the walls of a 12 x 10 ft bedroom", "region": "Denver"},
        "expected_items": [{"codes": ["PNT-WALL"], "quantity": 2 * (12 + 10) * 8}],
        "note": "A simple case used by the tests.",
    }
    return EvalCase.model_validate(data | changes)


def expected(*codes: str, quantity: float = 1, **more: Any) -> dict[str, Any]:
    return {"codes": codes, "quantity": quantity, **more}


def test_defaults_are_the_ones_we_agreed() -> None:
    case = make_case()
    assert case.markup_pct == Decimal("0.20")
    assert case.expected_items[0].tolerance == Decimal("0.05")
    assert reference_problems(case) == []


@pytest.mark.parametrize(
    "changes",
    [
        {"optional_items": ["DEM-FLOOR"]},  # misspelled field name
        {"id": "Paint Walls"},
        {"expected_items": []},  # nothing expected and nothing missing
        {"expected_items": [], "missing_work": ["roof"], "optional_codes": ["DEM-FLOOR"]},
        {"tag": "no_such_group"},
        {"expected_items": [expected()]},
        {"expected_items": [expected("PNT-WALL", quantity=0)]},
        {"note": ""},
    ],
)
def test_bad_shape_is_rejected(changes: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        make_case(**changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"optional_codes": ["PNT-WALL"]},
        {"expected_items": [expected("PLB-SINK-BATH", "PLB-SINK-KIT"), expected("PLB-SINK-KIT")]},
    ],
)
def test_a_code_cannot_have_two_roles(changes: dict[str, Any]) -> None:
    with pytest.raises(ValidationError, match="more than once"):
        make_case(**changes)


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"scope": {"description": "Paint walls", "region": "Atlantis"}}, "Atlantis"),
        ({"expected_items": [expected("PNT-WALLS")]}, "not in the catalog"),
        ({"optional_codes": ["DEM-ROOF"]}, "not in the catalog"),
        ({"expected_items": [expected("PNT-WALL", "FLR-BASE")]}, "different units"),
        ({"expected_items": [expected("PLB-TOILET", quantity=1.5)]}, "whole number"),
        ({"expected_items": [expected("ELC-OUTLET", quantity=20)]}, "tolerance=0"),
    ],
)
def test_problems_against_the_catalog_are_reported(changes: dict[str, Any], problem: str) -> None:
    problems = reference_problems(make_case(**changes))
    assert len(problems) == 1
    assert problem in problems[0]


def test_a_case_can_have_nothing_in_the_catalog() -> None:
    case = make_case(expected_items=[], missing_work=["roof"])
    assert not case.expects_estimate
    assert reference_problems(case) == []


def test_any_of_several_codes_and_exact_counts_are_fine() -> None:
    items = [
        expected("PLB-SINK-BATH", "PLB-SINK-KIT"),
        expected("ELC-OUTLET", quantity=20, tolerance=0),
    ]
    assert reference_problems(make_case(expected_items=items)) == []
