"""Every eval case must be consistent with the catalog and the regions."""

import pytest
from case_format import EvalCase, reference_problems
from cases import CASES


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.id)
def test_case_matches_catalog_and_regions(case: EvalCase) -> None:
    assert reference_problems(case) == []


def test_ids_are_unique() -> None:
    ids = [case.id for case in CASES]
    assert len(ids) == len(set(ids))
