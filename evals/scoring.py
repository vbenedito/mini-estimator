"""Score one agent run against one eval case. Pure functions: no LLM, no database, no network.

A score is None when the question does not apply: the run has no estimate, or the case has nothing to
check. None stays out of the averages. Recall is the exception: with no estimate it is 0, because every
expected item is missing.

A case where nothing is in the catalog has only one score: declined_correctly.
"""

from collections import defaultdict
from decimal import Decimal
from itertools import product

from pydantic import BaseModel, ConfigDict

from case_format import EvalCase, ExpectedItem
from mini_estimator.agent import AgentResult, StopReason
from mini_estimator.models import Estimate, to_cents
from mini_estimator.pricing_data import load_catalog, regional_cost
from mini_estimator.regions import load_regions, normalize_region
from mini_estimator.tools import DEFAULT_MARKUP_NOTE, DEFAULT_MARKUP_PCT

# room_quantities returns "Doors and windows not deducted from wall area", and the agent copies it or
# rewrites it ("all surfaces except doors and windows"). That line is about measuring, so it must not
# count as reporting that new windows were left out. Every version of it mentions doors.
MEASURING_NOTE = "door"


class CaseScore(BaseModel):
    """The scores of one run. Rates go from 0 to 1."""

    model_config = ConfigDict(frozen=True)

    case_id: str
    valid_output: bool | None = None
    item_recall: float | None = None
    item_precision: float | None = None
    quantity_accuracy: float | None = None  # only over the expected items that were found
    markup_correct: bool | None = None
    total_error: float | None = None  # signed: -0.10 means 10% too cheap
    missing_work_reported: float | None = None
    declined_correctly: bool | None = None


def score_run(case: EvalCase, result: AgentResult) -> CaseScore:
    """Compare what the agent decided with what the case says must be true."""
    if not case.expects_estimate:
        return CaseScore(case_id=case.id, declined_correctly=_declined_correctly(case, result))
    estimate = result.estimate
    if estimate is None:
        return CaseScore(case_id=case.id, valid_output=False, item_recall=0.0)

    quantities = _quantity_by_code(estimate, ignore=case.optional_codes)
    matches = _match_items(case, quantities)
    right_quantities = sum(_quantity_is_right(item, quantities[code]) for code, item in matches.items())
    return CaseScore(
        case_id=case.id,
        valid_output=True,
        item_recall=len(matches) / len(case.expected_items),
        item_precision=_rate(len(matches), len(quantities)),
        quantity_accuracy=_rate(right_quantities, len(matches)),
        markup_correct=estimate.markup_pct == case.markup_pct,
        total_error=_total_error(case, estimate),
        missing_work_reported=_missing_work_reported(case, estimate),
    )


def fully_right(score: CaseScore) -> bool:
    """True if every score that applies to the case is perfect.

    It has a value for every case, also for a run without an estimate. The total error is not checked:
    it follows from the other scores, and a quantity inside its tolerance can still move it a little.
    """
    rates = score.model_dump(exclude={"case_id", "total_error"}, exclude_none=True).values()
    return bool(rates) and all(rate == 1 for rate in rates)


def invented_markup(case: EvalCase, result: AgentResult) -> bool | None:
    """True if the LLM sent a markup that the user did not give, even if it equals the default.

    build_estimate adds a note when it applies the default. No note means that the value came from the LLM.
    A case counts as "the user gave one" when its expected markup is not the default.
    """
    if result.estimate is None or not case.expects_estimate or case.markup_pct != DEFAULT_MARKUP_PCT:
        return None
    return DEFAULT_MARKUP_NOTE not in result.estimate.assumptions


def _rate(part: int, whole: int) -> float | None:
    return part / whole if whole else None


def _quantity_by_code(estimate: Estimate, ignore: frozenset[str]) -> dict[str, Decimal]:
    """Add up the lines with the same code: two rooms can be one line or two."""
    quantities: dict[str, Decimal] = defaultdict(Decimal)
    for line in estimate.line_items:
        if line.item_code not in ignore:
            quantities[line.item_code] += line.quantity
    return dict(quantities)


def _match_items(case: EvalCase, quantities: dict[str, Decimal]) -> dict[str, ExpectedItem]:
    """Pair each expected item with one code of the estimate.

    If the estimate has two alternatives of the same item, only the closest quantity matches. The other
    one counts against precision.
    """
    matches: dict[str, ExpectedItem] = {}
    for item in case.expected_items:
        if found := sorted(item.codes & quantities.keys()):
            best = min(found, key=lambda code: abs(quantities[code] - item.quantity))
            matches[best] = item
    return matches


def _quantity_is_right(item: ExpectedItem, quantity: Decimal) -> bool:
    return abs(quantity - item.quantity) <= item.quantity * item.tolerance


def _total_error(case: EvalCase, estimate: Estimate) -> float:
    """Relative error of the total, without optional items, against the closest right total."""
    subtotal = sum(
        (line.total for line in estimate.line_items if line.item_code not in case.optional_codes),
        Decimal(0),
    )
    total = _with_markup(subtotal, estimate.markup_pct)
    errors = [(total - right) / right for right in _right_totals(case)]
    return float(min(errors, key=abs))


def _right_totals(case: EvalCase) -> list[Decimal]:
    """Every right total of a case: one per combination of alternative codes."""
    region_key = normalize_region(case.scope.region)
    region = next(region for region in load_regions() if region.key == region_key)
    prices = {item.code: regional_cost(item, region) for item in load_catalog()}
    costs_per_item = [
        [to_cents(item.quantity * prices[code]) for code in sorted(item.codes)]
        for item in case.expected_items
    ]
    return [_with_markup(sum(costs, Decimal(0)), case.markup_pct) for costs in product(*costs_per_item)]


def _with_markup(subtotal: Decimal, markup_pct: Decimal) -> Decimal:
    return subtotal + to_cents(subtotal * markup_pct)


def _missing_work_reported(case: EvalCase, estimate: Estimate) -> float | None:
    """Share of the missing work that the assumptions mention. Rough: it only looks for keywords."""
    text = "\n".join(note for note in estimate.assumptions if MEASURING_NOTE not in note.casefold())
    return _rate(_mentioned(case, text), len(case.missing_work))


def _declined_correctly(case: EvalCase, result: AgentResult) -> bool:
    """The LLM must stop with a text that names all the missing work.

    An empty answer or a run that hit the step limit has no estimate either, but it is a failure. A "$"
    means that the LLM made up a price in the text, because no tool could give it one.
    """
    text = result.final_text or ""
    return (
        result.stop_reason == StopReason.NO_TOOL_CALL
        and "$" not in text
        and _mentioned(case, text) == len(case.missing_work)
    )


def _mentioned(case: EvalCase, text: str) -> int:
    return sum(keyword.casefold() in text.casefold() for keyword in case.missing_work)
