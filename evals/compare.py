"""Compare two sets of runs, A and B, case by case. Pure functions: no LLM, no database, no network.

Two ideas:
- Paired: the unit is the difference B - A of one case. A hard case is hard for both, so its difficulty
  cancels out instead of looking like noise.
- Bootstrap: draw the cases again with replacement, many times, and see how much the average difference
  moves. The interval says what could happen with other cases like these. It does not cover cases of a
  kind that the set does not have.
"""

import random
from collections import defaultdict
from collections.abc import Callable, Sequence

from pydantic import BaseModel, ConfigDict

from report import CaseRun, average, percentile
from scoring import CaseScore

RESAMPLES = 10_000
SEED = 0  # the same two reports must always give the same interval


class CasePair(BaseModel):
    """One metric of one case, in A and in B. With repeated runs, each side is the average of its runs."""

    model_config = ConfigDict(frozen=True)

    case_id: str
    a: float
    b: float

    @property
    def difference(self) -> float:
        return self.b - self.a


class PairedDifference(BaseModel):
    """The average of B - A over the cases, and its 95% interval."""

    model_config = ConfigDict(frozen=True)

    cases: int
    mean_a: float
    mean_b: float
    difference: float
    low: float
    high: float


def pair_cases(
    runs_a: Sequence[CaseRun], runs_b: Sequence[CaseRun], metric: Callable[[CaseScore], float | None]
) -> list[CasePair]:
    """Put A and B side by side. A case without a value on one side has no difference and is left out."""
    _check_same_cases(runs_a, runs_b)
    values_a, values_b = _value_by_case(runs_a, metric), _value_by_case(runs_b, metric)
    return [
        CasePair(case_id=case_id, a=a, b=b)
        for case_id, a in values_a.items()
        if a is not None and (b := values_b[case_id]) is not None
    ]


def paired_difference(pairs: Sequence[CasePair]) -> PairedDifference | None:
    """Summarize the pairs. None if there is nothing to compare."""
    if not pairs:
        return None
    differences = [pair.difference for pair in pairs]
    low, high = bootstrap_interval(differences)
    return PairedDifference(
        cases=len(pairs),
        mean_a=_mean([pair.a for pair in pairs]),
        mean_b=_mean([pair.b for pair in pairs]),
        difference=_mean(differences),
        low=low,
        high=high,
    )


def bootstrap_interval(values: Sequence[float]) -> tuple[float, float]:
    """95% interval of the mean: the middle 95% of the means of the resamples."""
    rng = random.Random(SEED)
    means = [_mean(rng.choices(values, k=len(values))) for _ in range(RESAMPLES)]
    return percentile(means, 2.5), percentile(means, 97.5)


def _value_by_case(
    runs: Sequence[CaseRun], metric: Callable[[CaseScore], float | None]
) -> dict[str, float | None]:
    """One value per case. Repeated runs are averaged first: ten runs of a case are still one case."""
    values: dict[str, list[float | None]] = defaultdict(list)
    for run in runs:
        values[run.case.id].append(metric(run.score))
    return {case_id: average(case_values)[0] for case_id, case_values in values.items()}


def _check_same_cases(runs_a: Sequence[CaseRun], runs_b: Sequence[CaseRun]) -> None:
    """A case that is missing or was edited on one side would make the comparison unfair."""
    cases_a, cases_b = ({run.case.id: run.case for run in runs} for runs in (runs_a, runs_b))
    if only_one_side := cases_a.keys() ^ cases_b.keys():
        raise ValueError(f"cases that are only in A or only in B: {sorted(only_one_side)}")
    if changed := [case_id for case_id, case in cases_a.items() if case != cases_b[case_id]]:
        raise ValueError(f"cases that are not the same in A and B: {sorted(changed)}")


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)
