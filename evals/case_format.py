"""The format of an eval case: a request, and what must be true in a good estimate for it.

A case does not store a full "golden" estimate. Prices and totals are computed by our code, so a case
only states what the LLM decides: which items, how much of each, and the markup.

Two levels of validation:
- The Pydantic models check the shape of a case (no typos in field names, no contradictions).
- `reference_problems` checks it against the catalog and the regions, which can change later.
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from mini_estimator.models import Scope, Unit
from mini_estimator.pricing_data import load_catalog
from mini_estimator.regions import UnknownRegionError, normalize_region
from mini_estimator.tools import DEFAULT_MARKUP_PCT

DEFAULT_TOLERANCE = Decimal("0.05")


class _CaseModel(BaseModel):
    # extra="forbid": a misspelled field must fail, not silently weaken the case.
    model_config = ConfigDict(extra="forbid", frozen=True)


class ExpectedItem(_CaseModel):
    """One piece of work the estimate must contain."""

    codes: frozenset[str] = Field(min_length=1, description="Any one of these codes is right.")
    quantity: Decimal = Field(gt=0, description="Total for this work, in the unit of the item.")
    tolerance: Decimal = Field(
        default=DEFAULT_TOLERANCE, ge=0, lt=1, description="Accepted relative error, 0.05 = 5%."
    )


class EvalCase(_CaseModel):
    """One request with its expected result. An item neither expected nor optional is an error."""

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", description="e.g. paint-bedroom-walls")
    scope: Scope
    expected_items: tuple[ExpectedItem, ...] = Field(min_length=1)
    optional_codes: frozenset[str] = Field(
        default=frozenset(), description="Debatable items: no reward and no penalty."
    )
    markup_pct: Decimal = Field(default=DEFAULT_MARKUP_PCT, ge=0, le=1)
    missing_work: tuple[str, ...] = Field(
        default=(),
        description="Work the catalog does not have. The assumptions must mention each keyword.",
    )
    note: str = Field(min_length=10, description="Why this case exists.")

    @model_validator(mode="after")
    def _each_code_has_one_role(self) -> "EvalCase":
        """If a code could match two entries, scoring the case would be ambiguous."""
        seen = set(self.optional_codes)
        for item in self.expected_items:
            if repeated := seen & item.codes:
                raise ValueError(f"codes used more than once in the case: {sorted(repeated)}")
            seen |= item.codes
        return self


def reference_problems(case: EvalCase) -> list[str]:
    """List what is wrong with a case according to the catalog and the regions. Empty means fine."""
    units = {item.code: item.unit for item in load_catalog()}
    problems: list[str] = []
    try:
        normalize_region(case.scope.region)
    except UnknownRegionError as error:
        problems.append(str(error))

    used = case.optional_codes.union(*(item.codes for item in case.expected_items))
    if unknown := used - units.keys():
        problems.append(f"codes not in the catalog: {sorted(unknown)}")

    for item in case.expected_items:
        item_units = {units[code] for code in item.codes if code in units}
        if len(item_units) > 1:
            problems.append(f"{sorted(item.codes)}: one quantity cannot fit different units")
        if Unit.EACH in item_units:
            if item.quantity % 1 != 0:
                problems.append(f"{sorted(item.codes)}: quantity must be a whole number")
            if item.quantity * item.tolerance >= 1:
                problems.append(f"{sorted(item.codes)}: counted items are exact, set tolerance=0")
    return problems
