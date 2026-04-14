"""
PySpark aggregation job:
PostgreSQL raw table -> Spark aggregate -> PostgreSQL summary table.
"""
from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Aggregate sales by region into PostgreSQL.")
    parser.add_argument("--jdbc-url", default=os.environ.get("JDBC_URL"))
    parser.add_argument("--user", default=os.environ.get("POSTGRES_USER"))
    parser.add_argument("--password", default=os.environ.get("POSTGRES_PASSWORD"))
    parser.add_argument("--input-table", default=os.environ.get("RAW_TABLE", "pipeline.raw_sales"))
    parser.add_argument("--output-table", default=os.environ.get("AGG_TABLE", "pipeline.sales_by_region"))
    args = parser.parse_args()

    if not args.jdbc_url or not args.user or not args.password:
        print("Set JDBC_URL, POSTGRES_USER, and POSTGRES_PASSWORD in .env or pass via CLI.")
        sys.exit(1)
    return args


def main() -> None:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    args = parse_args()

    spark = SparkSession.builder.appName("dsc3219_aggregate").getOrCreate()
    try:
        jdbc_options = {
            "url": args.jdbc_url,
            "user": args.user,
            "password": args.password,
            "driver": "org.postgresql.Driver",
        }
        df = spark.read.format("jdbc").options(**jdbc_options, dbtable=args.input_table).load()
        agg = df.groupBy("region").agg(
            F.sum(F.col("quantity").cast("long")).alias("total_qty"),
            F.sum(F.col("quantity") * F.col("unit_price")).alias("revenue"),
        )
        agg = agg.orderBy("region")
        agg.write.format("jdbc").options(**jdbc_options, dbtable=args.output_table).mode("overwrite").save()
        print(f"Wrote aggregated rows to {args.output_table}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
