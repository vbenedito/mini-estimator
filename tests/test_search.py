from pathlib import Path

import pytest
from search_queries import DEV, HELD_OUT

from mini_estimator import tools
from mini_estimator.pricing_data import build_database, load_catalog
from mini_estimator.search import search, words
from mini_estimator.tools import search_catalog


@pytest.fixture(autouse=True)
def pricing_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "pricing.db"
    build_database(db_path=path)
    monkeypatch.setattr(tools, "PRICING_DB", path)


def found(query: str) -> set[str]:
    return {item.code for item in search_catalog(query).items}


def mean_recall(queries: dict[str, set[str]]) -> float:
    """Recall@5: the share of the expected items that were found, averaged over the queries.

    Queries with no expected item are skipped: there is nothing to recall.
    """
    recalls = [len(want & found(query)) / len(want) for query, want in queries.items() if want]
    return sum(recalls) / len(recalls)


# --- The search function, with tiny documents ---


def test_more_shared_words_rank_higher() -> None:
    documents = {"A": "wall paint", "B": "ceiling paint", "C": "toilet"}
    assert search("ceiling paint", documents, limit=5) == ["B", "A"]


def test_ties_are_sorted_by_key_and_limited() -> None:
    documents = {"C": "sink", "A": "sink", "B": "sink"}
    assert search("sink", documents, limit=2) == ["A", "B"]


def test_whole_words_are_compared_not_pieces() -> None:
    assert search("out", {"A": "outlet"}, limit=5) == []


@pytest.mark.parametrize("query", ["", "?!", "install the new"])
def test_query_without_useful_words_finds_nothing(query: str) -> None:
    assert search(query, {"A": "install the new sink"}, limit=5) == []


def test_word_endings_and_case_do_not_matter() -> None:
    assert words("Tiles") == words("tile") == words("TILING")


# --- The tool, with the real catalog ---


@pytest.mark.parametrize("query", [query for query, want in DEV.items() if want])
def test_dev_query_finds_every_expected_item(query: str) -> None:
    assert DEV[query] <= found(query)


def test_held_out_recall_does_not_drop() -> None:
    # 0.83 when written (15 of 18 queries). A floor against regressions, not a target to tune for.
    assert mean_recall(HELD_OUT) >= 0.83


@pytest.mark.parametrize("query", ["roof shingles", "new windows", "drywall repair", "fence"])
def test_no_match_is_an_answer_with_guidance_not_an_error(query: str) -> None:
    result = search_catalog(query)
    assert result.items == []
    assert query in result.note and "assumptions" in result.note


def test_guidance_only_appears_when_nothing_was_found() -> None:
    assert search_catalog("toilet").note is None


def test_never_returns_more_than_five_items() -> None:
    assert len(search_catalog("bathroom floor wall tile paint cabinet").items) == 5


def test_llm_sees_neither_aliases_nor_prices() -> None:
    assert set(search_catalog("toilet").items[0].model_dump()) == {"code", "name", "category", "unit"}


def test_every_expected_code_exists_in_the_catalog() -> None:
    expected = set().union(*DEV.values(), *HELD_OUT.values())
    assert expected <= {item.code for item in load_catalog()}


def test_every_item_can_be_found_by_its_own_name() -> None:
    """The search is the only way to reach an item, so no item may be unreachable."""
    for item in load_catalog():
        assert item.code in found(item.name), item.name
