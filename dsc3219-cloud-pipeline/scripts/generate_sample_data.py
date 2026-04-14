"""
Generate a small CSV for the pipeline demo (fits GCS/BigQuery free tiers).
Run: python scripts/generate_sample_data.py
"""
from __future__ import annotations

import csv
import os
import random

REGIONS = ["Central", "Eastern", "Northern", "Western"]
PRODUCTS = ["A", "B", "C"]


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "data", "raw")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "sample_sales.csv")
    random.seed(42)
    rows = 5000
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "region", "product", "quantity", "unit_price"])
        for i in range(1, rows + 1):
            region = random.choice(REGIONS)
            product = random.choice(PRODUCTS)
            qty = random.randint(1, 20)
            price = round(random.uniform(5.0, 120.0), 2)
            w.writerow([i, region, product, qty, price])
    print(f"Wrote {rows} rows to {path}")


if __name__ == "__main__":
    main()
