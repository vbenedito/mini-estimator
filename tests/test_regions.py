import pytest

from mini_estimator.regions import UnknownRegionError, load_regions, normalize_region


@pytest.mark.parametrize(
    "text",
    ["Denver", "denver", "Denver, CO", "denver co", "  DENVER,  CO. ", "Denver, Colorado", "denver_co"],
)
def test_denver_spellings(text: str) -> None:
    assert normalize_region(text) == "denver_co"


@pytest.mark.parametrize(
    ("text", "key"),
    [
        ("NYC", "new_york_ny"),
        ("New York, NY", "new_york_ny"),
        ("San Francisco, California", "san_francisco_ca"),
        ("SF", "san_francisco_ca"),
    ],
)
def test_multi_word_cities_and_aliases(text: str, key: str) -> None:
    assert normalize_region(text) == key


@pytest.mark.parametrize("text", ["Boston", "Denver, TX", "Colorado", ""])
def test_unknown_region_raises_with_known_list(text: str) -> None:
    with pytest.raises(UnknownRegionError) as error:
        normalize_region(text)
    assert "denver_co" in str(error.value)


def test_region_csv_is_consistent() -> None:
    regions = load_regions()
    keys = [r.key for r in regions]
    assert len(keys) == len(set(keys)), "duplicate region keys"
    for region in regions:
        assert region.cost_index > 0


def test_no_spelling_maps_to_two_regions() -> None:
    """If an alias were shared, the first match would win silently. Fail loudly instead."""
    from mini_estimator.regions import _spellings

    seen: dict[str, str] = {}
    for region in load_regions():
        for spelling in _spellings(region):
            assert spelling not in seen, f"{spelling!r} is in {seen.get(spelling)} and {region.key}"
            seen[spelling] = region.key
