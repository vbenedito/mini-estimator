from decimal import Decimal

import pytest
from pydantic import ValidationError

from mini_estimator.models import CatalogItem, Estimate, LineItem, Scope, Unit


def make_line(quantity: str = "60", unit_cost: str = "12.50") -> LineItem:
    return LineItem(
        item_code="FLR-TILE-CER",
        description="Ceramic floor tile, installed",
        quantity=Decimal(quantity),
        unit=Unit.SQ_FT,
        unit_cost=Decimal(unit_cost),
    )


def test_scope_strips_whitespace() -> None:
    scope = Scope(description="  paint the bedroom  ", region=" Denver ")
    assert scope.description == "paint the bedroom"
    assert scope.region == "Denver"


def test_scope_rejects_empty_description() -> None:
    with pytest.raises(ValidationError):
        Scope(description="   ", region="Denver")


def test_line_item_total_is_computed() -> None:
    assert make_line("60", "12.50").total == Decimal("750.00")


def test_line_item_total_rounds_half_up_to_cents() -> None:
    assert make_line("1", "2.005").total == Decimal("2.01")


@pytest.mark.parametrize("quantity", ["0", "-5"])
def test_line_item_rejects_non_positive_quantity(quantity: str) -> None:
    with pytest.raises(ValidationError):
        make_line(quantity=quantity)


def test_line_item_rejects_unknown_unit() -> None:
    with pytest.raises(ValidationError):
        LineItem(
            item_code="X-1", description="x", quantity=1, unit="m2", unit_cost=1  # type: ignore[arg-type]
        )


def test_estimate_totals() -> None:
    estimate = Estimate(
        region="denver_co",
        line_items=[make_line("60", "12.50"), make_line("2", "100")],
        markup_pct=Decimal("0.20"),
    )
    assert estimate.subtotal == Decimal("950.00")
    assert estimate.markup_amount == Decimal("190.00")
    assert estimate.grand_total == Decimal("1140.00")


def test_estimate_needs_at_least_one_line() -> None:
    with pytest.raises(ValidationError):
        Estimate(region="denver_co", line_items=[], markup_pct=Decimal("0.2"))


def test_estimate_rejects_markup_above_100_percent() -> None:
    with pytest.raises(ValidationError):
        Estimate(region="denver_co", line_items=[make_line()], markup_pct=Decimal("20"))


def test_estimate_ignores_totals_sent_in_input() -> None:
    """An LLM may try to write totals itself; we recompute them from the rows."""
    estimate = Estimate.model_validate(
        {
            "region": "denver_co",
            "line_items": [make_line().model_dump()],
            "markup_pct": "0.10",
            "grand_total": "999999",
        }
    )
    assert estimate.grand_total == Decimal("825.00")


def test_catalog_item_code_format() -> None:
    CatalogItem(code="FLR-TILE-CER", name="Ceramic tile", category="flooring", unit="sq_ft")
    with pytest.raises(ValidationError):
        CatalogItem(code="tile", name="Ceramic tile", category="flooring", unit="sq_ft")
