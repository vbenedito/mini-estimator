import inspect
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from mini_estimator import tools
from mini_estimator.models import Category, Unit
from mini_estimator.pricing_data import build_database, load_catalog
from mini_estimator.regions import UnknownRegionError
from mini_estimator.tools import (
    InvalidEstimateError,
    ItemQuantity,
    InvalidMeasurementError,
    PricingDatabaseMissingError,
    UnknownCategoryError,
    UnknownItemError,
    build_estimate,
    get_unit_cost,
    list_catalog_items,
    room_quantities,
    room_quantities_from_area,
)


@pytest.fixture(autouse=True)
def pricing_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Every test uses a fresh database, never the developer's data/pricing.db."""
    path = tmp_path / "pricing.db"
    build_database(db_path=path)
    monkeypatch.setattr(tools, "PRICING_DB", path)
    return path


def test_unit_cost_has_price_unit_and_region() -> None:
    # Base 12.00 x Denver index 1.05
    cost = get_unit_cost("FLR-TILE-CER", "Denver")
    assert cost.unit_cost == Decimal("12.60")
    assert str(cost.unit_cost) == "12.60"  # the LLM reads text: always two decimals
    assert cost.unit == Unit.SQ_FT
    assert cost.region == "denver_co"


def test_region_spelling_does_not_change_the_price() -> None:
    assert get_unit_cost("PLB-TOILET", "Denver, CO") == get_unit_cost("PLB-TOILET", "denver")


def test_region_changes_the_price() -> None:
    assert get_unit_cost("PLB-TOILET", "SF").unit_cost > get_unit_cost("PLB-TOILET", "Austin").unit_cost


def test_item_code_ignores_case_and_outer_spaces() -> None:
    assert get_unit_cost(" flr-tile-cer ", "Denver").item_code == "FLR-TILE-CER"


def test_incomplete_code_is_not_guessed_but_suggests_real_codes() -> None:
    with pytest.raises(UnknownItemError) as error:
        get_unit_cost("FLR-TILE", "Denver")
    assert "'FLR-TILE'" in str(error.value)
    assert set(error.value.suggestions) == {"FLR-TILE-CER", "FLR-TILE-POR"}


def test_code_unlike_any_other_has_no_suggestion() -> None:
    with pytest.raises(UnknownItemError, match="No catalog code looks similar"):
        get_unit_cost("ZZZZ", "Denver")


def test_unknown_region_lists_known_regions() -> None:
    with pytest.raises(UnknownRegionError, match="denver_co"):
        get_unit_cost("FLR-TILE-CER", "Boston")


def test_missing_database_is_not_an_error_the_llm_should_fix(pricing_db: Path) -> None:
    pricing_db.unlink()
    with pytest.raises(PricingDatabaseMissingError, match="build_pricing_db") as error:
        get_unit_cost("FLR-TILE-CER", "Denver")
    assert not isinstance(error.value, ValueError)
    assert not pricing_db.exists(), "opening a missing database must not create an empty one"


def test_signature_exposes_only_what_the_llm_should_fill() -> None:
    assert list(inspect.signature(get_unit_cost).parameters) == ["item_code", "region"]


def test_catalog_lists_every_item_by_default() -> None:
    assert {i.code for i in list_catalog_items()} == {i.code for i in load_catalog()}


@pytest.mark.parametrize("category", list(Category))
def test_catalog_filter_returns_only_that_category(category: Category) -> None:
    expected = {i.code for i in load_catalog() if i.category == category}
    items = list_catalog_items(category)
    assert expected, f"no items in {category}: the LLM would be offered an empty category"
    assert {i.code for i in items} == expected


def test_category_accepts_plain_text_because_the_llm_sends_text() -> None:
    assert list_catalog_items("painting") == list_catalog_items(Category.PAINTING)  # type: ignore[arg-type]


def test_unknown_category_lists_valid_ones() -> None:
    with pytest.raises(UnknownCategoryError, match="flooring") as error:
        list_catalog_items("tiles")  # type: ignore[arg-type]
    assert "'tiles'" in str(error.value)


def test_every_listed_code_has_a_price() -> None:
    """The two tools must agree: a code we offer can always be priced."""
    for item in list_catalog_items():
        assert get_unit_cost(item.code, "Denver").unit == item.unit


def test_unknown_item_error_points_to_the_catalog_tool() -> None:
    with pytest.raises(UnknownItemError, match=list_catalog_items.__name__):
        get_unit_cost("FLR-CERAMIC-TILE", "Denver")


def test_room_from_dimensions_in_feet() -> None:
    room = room_quantities(length=10, width=8, height=9, unit="ft")
    assert room.floor_area_sq_ft == room.ceiling_area_sq_ft == 80
    assert room.perimeter_linear_ft == 36
    assert room.wall_area_sq_ft == 324


def test_meters_are_converted_to_feet() -> None:
    # 3.048 m = 10 ft, 2.4384 m = 8 ft, 2.7432 m = 9 ft
    metric = room_quantities(length=3.048, width=2.4384, height=2.7432, unit="m")
    assert metric == room_quantities(length=10, width=8, height=9, unit="ft")


def test_bathroom_of_6_square_meters() -> None:
    room = room_quantities_from_area(6, unit="m")
    assert room.floor_area_sq_ft == Decimal("64.58")
    assert room.perimeter_linear_ft == Decimal("32.15")
    assert room.wall_area_sq_ft == Decimal("257.16")  # 4 * sqrt(6) / 0.3048 * 8


def test_area_and_dimensions_agree_for_a_square_room() -> None:
    from_area = room_quantities_from_area(100, unit="ft", height=8)
    from_sides = room_quantities(10, 10, unit="ft", height=8)
    assert from_area.model_dump(exclude={"assumptions"}) == from_sides.model_dump(
        exclude={"assumptions"}
    )


def test_every_guess_is_reported_as_an_assumption() -> None:
    text = " ".join(room_quantities_from_area(6, unit="m").assumptions)
    assert "square" in text
    assert "8 ft" in text
    assert "Doors and windows" in text


def test_given_values_are_not_reported_as_assumptions() -> None:
    text = " ".join(room_quantities(10, 8, unit="ft", height=9).assumptions)
    assert "square" not in text
    assert "height" not in text


@pytest.mark.parametrize("bad", [0, -3, float("nan"), float("inf")])
def test_impossible_measures_name_the_bad_field(bad: float) -> None:
    with pytest.raises(InvalidMeasurementError, match="width"):
        room_quantities(10, bad, unit="ft")
    with pytest.raises(InvalidMeasurementError, match="height"):
        room_quantities(10, 8, unit="ft", height=bad)
    with pytest.raises(InvalidMeasurementError, match="floor_area"):
        room_quantities_from_area(bad, unit="ft")


def test_unknown_length_unit_lists_valid_ones() -> None:
    with pytest.raises(InvalidMeasurementError, match="'ft' or 'm'"):
        room_quantities(10, 8, unit="cm")  # type: ignore[arg-type]


@pytest.mark.parametrize("tool", [room_quantities, room_quantities_from_area])
def test_length_unit_has_no_default(tool) -> None:
    """Forgetting the unit must fail: 6 m2 read as 6 sq ft would be wrong by 10x."""
    assert inspect.signature(tool).parameters["unit"].default is inspect.Parameter.empty


TILE = ItemQuantity(item_code="FLR-TILE-CER", quantity=Decimal(65))
SINK = ItemQuantity(item_code="PLB-SINK-BATH", quantity=Decimal(1))


def test_estimate_prices_items_and_applies_default_markup() -> None:
    estimate = build_estimate("Denver, CO", [TILE, SINK])
    assert estimate.region == "denver_co"
    assert [line.total for line in estimate.line_items] == [Decimal("819.00"), Decimal("682.50")]
    assert estimate.subtotal == Decimal("1501.50")
    assert estimate.markup_amount == Decimal("300.30")
    assert estimate.grand_total == Decimal("1801.80")


def test_default_markup_is_reported_but_a_given_one_is_not() -> None:
    assert build_estimate("Denver", [TILE]).assumptions == ["Default markup of 20% applied."]
    given = build_estimate("Denver", [TILE], markup_pct=0.15)
    assert given.markup_pct == Decimal("0.15")
    assert given.assumptions == []


def test_zero_markup_is_respected() -> None:
    estimate = build_estimate("Denver", [TILE], markup_pct=0)
    assert estimate.grand_total == estimate.subtotal


@pytest.mark.parametrize("bad", [20, -0.1, float("nan")])
def test_markup_must_be_a_fraction(bad: float) -> None:
    with pytest.raises(InvalidEstimateError, match="0.20 = 20%"):
        build_estimate("Denver", [TILE], markup_pct=bad)


def test_a_price_sent_by_the_llm_is_ignored() -> None:
    items = [{"item_code": "FLR-TILE-CER", "quantity": 65, "unit_cost": 0.01, "total": 1}]
    estimate = build_estimate("Denver", items)  # type: ignore[arg-type]
    assert estimate.line_items[0].unit_cost == Decimal("12.60")
    assert estimate.subtotal == Decimal("819.00")


def test_all_bad_items_are_reported_together() -> None:
    items = [
        ItemQuantity(item_code="FLR-TILE", quantity=Decimal(65)),
        ItemQuantity(item_code="PLB-TOILET", quantity=Decimal("1.5")),
        SINK,
    ]
    with pytest.raises(InvalidEstimateError) as error:
        build_estimate("Denver", items)
    assert "FLR-TILE-CER" in str(error.value)
    assert "whole number" in str(error.value)
    assert "PLB-SINK-BATH" not in str(error.value)


def test_estimate_needs_items_with_positive_quantities() -> None:
    with pytest.raises(InvalidEstimateError, match="empty"):
        build_estimate("Denver", [])
    with pytest.raises(ValidationError):
        ItemQuantity(item_code="FLR-TILE-CER", quantity=Decimal(0))


def test_tools_work_together_like_the_agent_will_use_them() -> None:
    """'Replace the floor of a 6 m2 bathroom and paint the walls' in Denver."""
    room = room_quantities_from_area(6, unit="m")
    estimate = build_estimate(
        "Denver",
        [
            ItemQuantity(item_code="DEM-FLOOR", quantity=room.floor_area_sq_ft),
            ItemQuantity(item_code="FLR-TILE-CER", quantity=room.floor_area_sq_ft),
            ItemQuantity(item_code="PNT-WALL", quantity=room.wall_area_sq_ft),
        ],
        assumptions=room.assumptions,
    )
    # 64.58 x 2.10 + 64.58 x 12.60 + 257.16 x 3.15
    assert estimate.subtotal == Decimal("135.62") + Decimal("813.71") + Decimal("810.05")
    assert estimate.assumptions == [*room.assumptions, "Default markup of 20% applied."]
