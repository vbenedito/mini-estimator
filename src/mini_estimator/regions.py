"""Regions we can price, and how to turn free-text region names into one canonical key.

Users and LLMs write the same place many ways: "Denver", "Denver, CO", "denver co", "Denver, Colorado".
The pricing data is keyed by one canonical id ("denver_co"). normalize_region() maps the first to the second.

Rule: never guess. An unknown region raises UnknownRegionError listing the known regions,
so the caller (later, the agent) can correct itself instead of getting a wrong price.

Cost indexes in data/regions.csv are SYNTHETIC, not real market data.
"""

import csv
import re
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
REGIONS_CSV = DATA_DIR / "regions.csv"


class Region(BaseModel):
    key: str
    city: str
    state: str
    state_name: str
    cost_index: Decimal
    aliases: list[str] = []


class UnknownRegionError(ValueError):
    def __init__(self, text: str, known: list[str]) -> None:
        super().__init__(f"Unknown region {text!r}. Known regions: {', '.join(known)}.")
        self.text = text
        self.known = known


def load_regions(path: Path = REGIONS_CSV) -> list[Region]:
    with path.open(newline="") as f:
        return [
            Region(
                key=row["key"],
                city=row["city"],
                state=row["state"],
                state_name=row["state_name"],
                cost_index=Decimal(row["cost_index"]),
                aliases=[a for a in row["aliases"].split("|") if a],
            )
            for row in csv.DictReader(f)
        ]


def _clean(text: str) -> str:
    """Lowercase, turn punctuation into spaces, collapse spaces: 'Denver,  CO.' -> 'denver co'."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def _spellings(region: Region) -> set[str]:
    """Every accepted way to write a region, already cleaned."""
    city = region.city
    names = {
        region.key,
        city,
        f"{city} {region.state}",
        f"{city} {region.state_name}",
        *region.aliases,
    }
    return {_clean(name) for name in names}


def normalize_region(text: str, regions: list[Region] | None = None) -> str:
    """Return the canonical region key for a free-text region, or raise UnknownRegionError."""
    regions = regions if regions is not None else load_regions()
    cleaned = _clean(text)
    for region in regions:
        if cleaned in _spellings(region):
            return region.key
    raise UnknownRegionError(text, [r.key for r in regions])
