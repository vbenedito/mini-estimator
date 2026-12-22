"""Domain models: the shapes of data that flow through the estimator.

Scope       -> what the user asked for (raw input)
CatalogItem -> one item we know how to price (comes from the database)
LineItem    -> one row of an estimate
Estimate    -> the final, structured answer

Money uses Decimal, never float: float cannot represent cents exactly (0.1 + 0.2 != 0.3).
Totals are computed fields, so the LLM never writes them and they can never disagree with the rows.
"""

from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field

CENT = Decimal("0.01")


def to_cents(value: Decimal) -> Decimal:
    """Round a money value to cents, the way people expect (2.005 -> 2.01)."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


class Unit(StrEnum):
    SQ_FT = "sq_ft"
    LINEAR_FT = "linear_ft"
    EACH = "each"
    HOUR = "hour"


class Category(StrEnum):
    DEMOLITION = "demolition"
    FLOORING = "flooring"
    PAINTING = "painting"
    PLUMBING = "plumbing"
    ELECTRICAL = "electrical"
    CABINETS = "cabinets"
    COUNTERTOPS = "countertops"


class Scope(BaseModel):
    """The user's remodeling request, exactly as it arrived."""

    model_config = ConfigDict(str_strip_whitespace=True)

    description: str = Field(min_length=3, description="Free-text remodeling scope.")
    region: str = Field(min_length=2, description="Region as the user wrote it, e.g. 'Denver'.")


class CatalogItem(BaseModel):
    """An item we know how to price."""

    code: str = Field(pattern=r"^[A-Z]+(-[A-Z0-9]+)+$", description="e.g. FLR-TILE-CER")
    name: str
    category: Category
    unit: Unit


class LineItem(BaseModel):
    """One row of an estimate."""

    item_code: str
    description: str
    quantity: Decimal = Field(gt=0)
    unit: Unit
    unit_cost: Decimal = Field(ge=0, description="USD per unit.")

    @computed_field  # type: ignore[prop-decorator]
    @property
    def total(self) -> Decimal:
        return to_cents(self.quantity * self.unit_cost)


class Estimate(BaseModel):
    """The structured cost estimate for one scope."""

    region: str = Field(description="Normalized region key, e.g. 'denver_co'.")
    line_items: list[LineItem] = Field(min_length=1)
    markup_pct: Decimal = Field(ge=0, le=1, description="Overhead and profit, 0.20 = 20%.")
    currency: Literal["USD"] = "USD"
    assumptions: list[str] = Field(
        default_factory=list, description="Assumptions made to fill gaps in the scope."
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def subtotal(self) -> Decimal:
        return sum((item.total for item in self.line_items), Decimal("0"))

    @computed_field  # type: ignore[prop-decorator]
    @property
    def markup_amount(self) -> Decimal:
        return to_cents(self.subtotal * self.markup_pct)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def grand_total(self) -> Decimal:
        return self.subtotal + self.markup_amount
