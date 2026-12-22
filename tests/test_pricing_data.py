import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from mini_estimator.pricing_data import build_database, load_catalog
from mini_estimator.regions import load_regions


@pytest.fixture
def db(tmp_path: Path) -> sqlite3.Connection:
    path = tmp_path / "pricing.db"
    build_database(db_path=path)
    return sqlite3.connect(path)


def count(conn: sqlite3.Connection, table: str) -> int:
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_every_item_has_a_price_in_every_region(db: sqlite3.Connection) -> None:
    items, regions = len(load_catalog()), len(load_regions())
    assert count(db, "catalog_items") == items
    assert count(db, "regions") == regions
    assert count(db, "unit_costs") == items * regions


def test_regional_price_is_base_times_index(db: sqlite3.Connection) -> None:
    # FLR-TILE-CER base 12.00, Denver index 1.05 -> 12.60
    cents = db.execute(
        "SELECT unit_cost_cents FROM unit_costs WHERE item_code = ? AND region_key = ?",
        ("FLR-TILE-CER", "denver_co"),
    ).fetchone()[0]
    assert Decimal(cents) / 100 == Decimal("12.60")


def test_build_is_reproducible(tmp_path: Path) -> None:
    dumps = []
    for name in ("a.db", "b.db"):
        path = tmp_path / name
        build_database(db_path=path)
        conn = sqlite3.connect(path)
        dumps.append(list(conn.iterdump()))
        conn.close()
    assert dumps[0] == dumps[1]


def test_rebuild_replaces_old_database(tmp_path: Path) -> None:
    path = tmp_path / "pricing.db"
    build_database(db_path=path)
    build_database(db_path=path)  # would fail on duplicate keys if it appended
    conn = sqlite3.connect(path)
    assert count(conn, "unit_costs") == len(load_catalog()) * len(load_regions())
    conn.close()


def test_catalog_codes_are_unique() -> None:
    codes = [item.code for item in load_catalog()]
    assert len(codes) == len(set(codes))


def test_bad_catalog_row_fails_the_build(tmp_path: Path) -> None:
    bad = tmp_path / "catalog.csv"
    bad.write_text("code,name,category,unit,base_cost\nFLR-X,Tile,flooring,m2,10\n")
    with pytest.raises(ValidationError):
        build_database(db_path=tmp_path / "p.db", catalog_path=bad)
