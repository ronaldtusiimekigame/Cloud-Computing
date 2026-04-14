"""
Load local CSV into PostgreSQL raw table.
Run after docker compose starts the postgres service.
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

try:
    import psycopg
except ImportError:
    print("Install dependencies: pip install -r requirements.txt")
    sys.exit(1)


def env_or_default(name: str, default: str) -> str:
    value = os.environ.get(name, default).strip()
    return value or default


def main() -> None:
    load_dotenv()

    root = Path(__file__).resolve().parents[1]
    csv_path = root / env_or_default("RAW_CSV_PATH", "data/raw/sample_sales.csv")
    table_name = env_or_default("RAW_TABLE", "pipeline.raw_sales")

    if not csv_path.exists():
        print(f"Missing CSV file: {csv_path}")
        sys.exit(1)

    conn = psycopg.connect(
        host=env_or_default("POSTGRES_HOST", "localhost"),
        port=env_or_default("POSTGRES_PORT", "5432"),
        dbname=env_or_default("POSTGRES_DB", "dsc3219_pipeline"),
        user=env_or_default("POSTGRES_USER", "dsc3219"),
        password=env_or_default("POSTGRES_PASSWORD", "dsc3219pass"),
    )

    with conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE SCHEMA IF NOT EXISTS pipeline;
                CREATE TABLE IF NOT EXISTS pipeline.raw_sales (
                    order_id BIGINT,
                    region TEXT,
                    product TEXT,
                    quantity INTEGER,
                    unit_price NUMERIC(12, 2)
                );
                """
            )
            cur.execute(f"TRUNCATE TABLE {table_name};")

            with csv_path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                rows = [
                    (
                        int(row["order_id"]),
                        row["region"],
                        row["product"],
                        int(row["quantity"]),
                        float(row["unit_price"]),
                    )
                    for row in reader
                ]

            cur.executemany(
                f"INSERT INTO {table_name} (order_id, region, product, quantity, unit_price) VALUES (%s, %s, %s, %s, %s)",
                rows,
            )
            print(f"Loaded {len(rows)} rows into {table_name}")


if __name__ == "__main__":
    main()
