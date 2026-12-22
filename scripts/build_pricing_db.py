"""Rebuild data/pricing.db from data/catalog.csv and data/regions.csv.

Usage: uv run python scripts/build_pricing_db.py
"""

import sqlite3

from mini_estimator.pricing_data import PRICING_DB, build_database


def main() -> None:
    build_database()
    with sqlite3.connect(PRICING_DB) as conn:
        for table in ("regions", "catalog_items", "unit_costs"):
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows")
    conn.close()
    print(f"Built {PRICING_DB}")


if __name__ == "__main__":
    main()
