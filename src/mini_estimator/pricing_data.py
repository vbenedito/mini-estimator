"""Build the SQLite pricing database from the readable CSV sources in data/.

Sources (edited by hand, reviewed in git):
    data/catalog.csv  -> items with a national base cost per unit
    data/regions.csv  -> regions with a cost index

Derived (never edited, git-ignored, rebuilt any time):
    data/pricing.db   -> unit_cost(item, region) = base_cost * cost_index, rounded to cents

All prices are SYNTHETIC. They look plausible but are not real market data.
Money is stored as integer cents: SQLite has no decimal type, and floats would lose cents.
"""

import csv
import sqlite3
from decimal import Decimal
from pathlib import Path

from mini_estimator.models import CatalogItem, to_cents
from mini_estimator.regions import DATA_DIR, REGIONS_CSV, Region, load_regions

CATALOG_CSV = DATA_DIR / "catalog.csv"
PRICING_DB = DATA_DIR / "pricing.db"

SCHEMA = """
CREATE TABLE regions (
    key        TEXT PRIMARY KEY,
    city       TEXT NOT NULL,
    state      TEXT NOT NULL,
    cost_index TEXT NOT NULL
);
CREATE TABLE catalog_items (
    code            TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    category        TEXT NOT NULL,
    unit            TEXT NOT NULL,
    base_cost_cents INTEGER NOT NULL CHECK (base_cost_cents > 0),
    aliases         TEXT NOT NULL
);
CREATE TABLE unit_costs (
    item_code       TEXT NOT NULL REFERENCES catalog_items(code),
    region_key      TEXT NOT NULL REFERENCES regions(key),
    unit_cost_cents INTEGER NOT NULL CHECK (unit_cost_cents > 0),
    PRIMARY KEY (item_code, region_key)
);
"""


class PricedItem(CatalogItem):
    """A catalog item plus what the LLM never sees: its national base cost and its search aliases."""

    base_cost: Decimal
    aliases: str = ""  # other names people use, separated by ";"


def load_catalog(path: Path = CATALOG_CSV) -> list[PricedItem]:
    """Read and validate every catalog row. A bad row (unknown unit, bad code) fails the build."""
    with path.open(newline="") as f:
        return [PricedItem.model_validate(row) for row in csv.DictReader(f)]


def to_int_cents(value: Decimal) -> int:
    return int(to_cents(value) * 100)


def regional_cost(item: PricedItem, region: Region) -> Decimal:
    return to_cents(item.base_cost * region.cost_index)


def build_database(
    db_path: Path = PRICING_DB,
    catalog_path: Path = CATALOG_CSV,
    regions_path: Path = REGIONS_CSV,
) -> None:
    """(Re)create the pricing database from scratch. Same CSVs in -> same database out."""
    items = load_catalog(catalog_path)
    regions = load_regions(regions_path)

    db_path.unlink(missing_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT INTO regions VALUES (?, ?, ?, ?)",
            [(r.key, r.city, r.state, str(r.cost_index)) for r in regions],
        )
        conn.executemany(
            "INSERT INTO catalog_items VALUES (?, ?, ?, ?, ?, ?)",
            [
                (i.code, i.name, i.category, i.unit, to_int_cents(i.base_cost), i.aliases)
                for i in items
            ],
        )
        conn.executemany(
            "INSERT INTO unit_costs VALUES (?, ?, ?)",
            [
                (item.code, region.key, to_int_cents(regional_cost(item, region)))
                for item in items
                for region in regions
            ],
        )
    conn.close()
