"""Tools: the plain Python functions the agent will be allowed to call.

The LLM chooses (which item, which region); this code looks up and computes.
There is no LLM here, so every tool can be unit tested like any other function.

Two kinds of errors, on purpose:
- ValueError (UnknownItemError, InvalidMeasurementError, UnknownRegionError...): the input was wrong. The message is written
  for the LLM to read, so it says what is wrong and what would be valid.
- PricingDatabaseMissingError: our setup is broken. The LLM cannot fix it, so it must stop the run.

A tool's signature becomes the schema the LLM sees. Never add internal parameters
(such as a database path) to it.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import ROUND_HALF_UP, Decimal
from difflib import get_close_matches
from math import isfinite
from typing import Annotated, Literal, get_args

from pydantic import BaseModel, Field, WithJsonSchema

from mini_estimator.models import CatalogItem, Estimate, LineItem, Unit, to_cents
from mini_estimator.pricing_data import PRICING_DB
from mini_estimator.regions import normalize_region
from mini_estimator.search import search


LengthUnit = Literal["ft", "m"]
# Python accepts None, but the schema says only "number": Ollama's client drops the "anyOf" of `float | None`.
OptionalNumber = Annotated[float | None, WithJsonSchema({"type": "number"})]
METERS_PER_FOOT = Decimal("0.3048")  # exact, by definition
DEFAULT_HEIGHT_FT = Decimal("8")
DEFAULT_MARKUP_PCT = Decimal("0.20")  # a starting point we chose, not market data
DEFAULT_MARKUP_NOTE = f"Default markup of {DEFAULT_MARKUP_PCT:.0%} applied."  # the evals look for it
MAX_SEARCH_RESULTS = 5


class UnitCost(BaseModel):
    """The price of one unit of an item in a region."""

    item_code: str
    name: str
    region: str = Field(description="Normalized region key, e.g. 'denver_co'.")
    unit: Unit
    unit_cost: Decimal = Field(description="USD per unit.")


class RoomQuantities(BaseModel):
    """Everything we can measure in one rectangular room, in the units the catalog uses."""

    floor_area_sq_ft: Decimal
    ceiling_area_sq_ft: Decimal
    wall_area_sq_ft: Decimal = Field(description="All four walls, openings not deducted.")
    perimeter_linear_ft: Decimal = Field(description="Use for baseboard and trim.")
    assumptions: list[str] = Field(description="Copy these into the estimate.")


class CatalogSearchResult(BaseModel):
    """Candidates for one query. Finding nothing is a valid answer, not an error."""

    items: list[CatalogItem]
    note: str | None = Field(default=None, description="What to do when nothing was found.")


class ItemQuantity(BaseModel):
    """What the LLM decides for each line: which item and how much. No price, on purpose."""

    item_code: str = Field(description='Exact catalog code, e.g. "FLR-TILE-CER".')
    quantity: Decimal = Field(gt=0, description="In the unit of the catalog item.")


class UnknownItemError(ValueError):
    def __init__(self, item_code: str, known: list[str]) -> None:
        self.item_code = item_code
        self.suggestions = get_close_matches(item_code.strip().upper(), known, n=3, cutoff=0.7)
        hint = (
            f"Did you mean: {', '.join(self.suggestions)}?"
            if self.suggestions
            else "No catalog code looks similar."
        )
        super().__init__(
            f"Unknown item code {item_code!r}. {hint} "
            "Call search_catalog to find the valid codes."
        )


class InvalidMeasurementError(ValueError):
    pass


class InvalidEstimateError(ValueError):
    pass


class PricingDatabaseMissingError(RuntimeError):
    def __init__(self) -> None:
        super().__init__(
            f"{PRICING_DB} not found. Build it with: uv run python scripts/build_pricing_db.py"
        )


@contextmanager
def _pricing_db() -> Iterator[sqlite3.Connection]:
    """Open the pricing database read-only: no tool can ever change a price."""
    if not PRICING_DB.exists():
        raise PricingDatabaseMissingError
    conn = sqlite3.connect(f"{PRICING_DB.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def search_catalog(query: str) -> CatalogSearchResult:
    """Find catalog items by keywords. Returns up to 5 candidates, best match first.

    A candidate shares words with the query, but it may still be the wrong item: check its name.

    Args:
        query: One piece of work in a few words, e.g. "vinyl floor" or "remove cabinets".
    """
    with _pricing_db() as conn:
        rows = conn.execute("SELECT code, name, category, unit, aliases FROM catalog_items").fetchall()
    items = {row["code"]: CatalogItem.model_validate(dict(row)) for row in rows}
    documents = {row["code"]: f"{row['name']} {row['category']} {row['aliases']}" for row in rows}
    codes = search(query, documents, limit=MAX_SEARCH_RESULTS)
    if not codes:
        return CatalogSearchResult(
            items=[],
            note=(
                f"No catalog item matches {query!r}. Try other words. If nothing fits, "
                "leave this work out and say so in the assumptions."
            ),
        )
    return CatalogSearchResult(items=[items[code] for code in codes])


def get_unit_cost(item_code: str, region: str) -> UnitCost:
    """Get the price of one unit of a catalog item in a region.

    Args:
        item_code: Exact catalog code, e.g. "FLR-TILE-CER".
        region: City as the user wrote it, e.g. "Denver" or "Denver, CO".
    """
    region_key = normalize_region(region)
    with _pricing_db() as conn:
        row = conn.execute(
            """
            SELECT i.code, i.name, i.unit, c.unit_cost_cents
            FROM catalog_items AS i JOIN unit_costs AS c ON c.item_code = i.code
            WHERE i.code = ? AND c.region_key = ?
            """,
            (item_code.strip().upper(), region_key),
        ).fetchone()
        if row is None:
            codes = [r["code"] for r in conn.execute("SELECT code FROM catalog_items ORDER BY code")]
            raise UnknownItemError(item_code, codes)
    return UnitCost(
        item_code=row["code"],
        name=row["name"],
        region=region_key,
        unit=row["unit"],
        unit_cost=to_cents(Decimal(row["unit_cost_cents"]) / 100),
    )


def room_quantities(
    length: float, width: float, unit: LengthUnit, height: OptionalNumber = None
) -> RoomQuantities:
    """Compute floor, ceiling and wall areas and the perimeter of a rectangular room.

    Use this when the scope gives the length and width of the room.

    Args:
        length: Room length.
        width: Room width.
        unit: Unit of every measure given here: "ft" or "m".
        height: Ceiling height. Omit it if the scope does not say.
    """
    feet_per_unit = _feet_per_unit(unit)
    return _measure_room(
        length_ft=_positive("length", length) * feet_per_unit,
        width_ft=_positive("width", width) * feet_per_unit,
        height_ft=_height_ft(height, feet_per_unit),
        assumptions=[],
    )


def room_quantities_from_area(
    floor_area: float, unit: LengthUnit, height: OptionalNumber = None
) -> RoomQuantities:
    """Compute floor, ceiling and wall areas and the perimeter from the floor area alone.

    Use this only when the scope gives an area ("a 6 m2 bathroom") but no length and width.
    The room is assumed to be square.

    Args:
        floor_area: Floor area, in square feet if unit is "ft", in square meters if unit is "m".
        unit: "ft" or "m". Also the unit of height.
        height: Ceiling height. Omit it if the scope does not say.
    """
    feet_per_unit = _feet_per_unit(unit)
    side_ft = (_positive("floor_area", floor_area) * feet_per_unit**2).sqrt()
    return _measure_room(
        length_ft=side_ft,
        width_ft=side_ft,
        height_ft=_height_ft(height, feet_per_unit),
        assumptions=["Room assumed to be square, because only its floor area was given."],
    )


def build_estimate(
    region: str,
    items: list[ItemQuantity],
    markup_pct: OptionalNumber = None,
    assumptions: list[str] = [],  # not "| None": Ollama's client drops that type and the LLM sees {}
) -> Estimate:
    """Build the final estimate. Prices, totals and markup are computed here, never passed in.

    Args:
        region: City as the user wrote it, e.g. "Denver" or "Denver, CO".
        items: One entry per line of the estimate.
        markup_pct: Overhead and profit as a fraction from 0 to 1. Omit it unless the user gave one.
        assumptions: Everything assumed to fill gaps in the scope.
    """
    if not items:
        raise InvalidEstimateError("items is empty. Add at least one item with a quantity.")
    assumptions = list(assumptions)  # a copy: the default list is shared between calls
    if markup_pct is None:
        markup = DEFAULT_MARKUP_PCT
        assumptions.append(DEFAULT_MARKUP_NOTE)
    elif 0 <= markup_pct <= 1:
        markup = Decimal(str(markup_pct))
    else:
        raise InvalidEstimateError(
            f"markup_pct must be a fraction from 0 to 1 (0.20 = 20%), got {markup_pct}."
        )
    region_key = normalize_region(region)
    return Estimate(
        region=region_key,
        line_items=_price_items(items, region_key),
        markup_pct=markup,
        assumptions=assumptions,
    )


def _price_items(items: list[ItemQuantity], region_key: str) -> list[LineItem]:
    """Price every item. Report all bad items at once, so the LLM can fix them in one retry."""
    lines: list[LineItem] = []
    problems: list[str] = []
    for item in (ItemQuantity.model_validate(i) for i in items):
        try:
            cost = get_unit_cost(item.item_code, region_key)
        except UnknownItemError as error:
            problems.append(str(error))
            continue
        if cost.unit == Unit.EACH and item.quantity % 1 != 0:
            problems.append(
                f"{cost.item_code} is sold by 'each': quantity must be a whole number, "
                f"got {item.quantity}."
            )
            continue
        lines.append(
            LineItem(
                item_code=cost.item_code,
                description=cost.name,
                quantity=item.quantity,
                unit=cost.unit,
                unit_cost=cost.unit_cost,
            )
        )
    if problems:
        raise InvalidEstimateError("\n".join(problems))
    return lines


def _measure_room(
    length_ft: Decimal, width_ft: Decimal, height_ft: Decimal | None, assumptions: list[str]
) -> RoomQuantities:
    if height_ft is None:
        height_ft = DEFAULT_HEIGHT_FT
        assumptions = [*assumptions, f"Ceiling height assumed to be {height_ft} ft."]
    floor_area = length_ft * width_ft
    perimeter = 2 * (length_ft + width_ft)
    return RoomQuantities(
        floor_area_sq_ft=_round_quantity(floor_area),
        ceiling_area_sq_ft=_round_quantity(floor_area),
        wall_area_sq_ft=_round_quantity(perimeter * height_ft),
        perimeter_linear_ft=_round_quantity(perimeter),
        assumptions=[*assumptions, "Doors and windows not deducted from wall area or perimeter."],
    )


def _height_ft(height: float | None, feet_per_unit: Decimal) -> Decimal | None:
    return None if height is None else _positive("height", height) * feet_per_unit


def _feet_per_unit(unit: str) -> Decimal:
    if unit not in get_args(LengthUnit):
        raise InvalidMeasurementError(f"Unknown unit {unit!r}. Use 'ft' or 'm'.")
    return Decimal(1) if unit == "ft" else 1 / METERS_PER_FOOT


def _positive(name: str, value: float) -> Decimal:
    if not isfinite(value) or value <= 0:
        raise InvalidMeasurementError(f"{name} must be greater than 0, got {value}.")
    return Decimal(str(value))  # via str: Decimal(0.1) would keep the float error


def _round_quantity(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
