"""
PySpark aggregation job for Databricks: raw CSV in GCS -> Parquet summary in GCS -> BigQuery load (separate script).

Databricks: attach cluster libraries (Maven), for example:
  com.google.cloud.bigdataoss:gcs-connector:hadoop3-2.2.9
  (match Hadoop 3.x on your runtime; check Databricks release notes.)

Cluster Spark config (example — prefer Secret Scope for the key):
  spark.hadoop.fs.gs.impl=com.google.cloud.hadoop.fs.gcs.GoogleHadoopFileSystem
  spark.hadoop.fs.AbstractFileSystem.gs.impl=com.google.cloud.hadoop.fs.gcs.GoogleHadoopFS
  spark.hadoop.google.cloud.auth.service.account.enable true
  spark.hadoop.google.cloud.auth.service.account.json.keyfile /dbfs/FileStore/gcp-key.json

Create notebook widgets: input_gcs_path, output_gcs_path
  e.g. gs://YOUR_BUCKET/raw/sample_sales.csv
       gs://YOUR_BUCKET/processed/sales_by_region
"""
from __future__ import annotations

import argparse


def resolve_paths() -> tuple[str, str]:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--input", default=None)
    parser.add_argument("--output", default=None)
    args, _ = parser.parse_known_args()
    if args.input and args.output:
        return args.input, args.output
    try:
        w = dbutils.widgets  # type: ignore[name-defined]  # noqa: F821
        return w.get("input_gcs_path"), w.get("output_gcs_path")
    except NameError:
        p = argparse.ArgumentParser(description="Aggregate sales by region.")
        p.add_argument("--input", required=True, help="gs://bucket/raw/*.csv")
        p.add_argument("--output", required=True, help="gs://bucket/processed/sales_by_region")
        a = p.parse_args()
        return a.input, a.output


def main() -> None:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    input_path, output_path = resolve_paths()

    spark = SparkSession.builder.appName("dsc3219_aggregate").getOrCreate()
    try:
        df = (
            spark.read.option("header", True)
            .option("inferSchema", True)
            .csv(input_path)
        )
        agg = df.groupBy("region").agg(
            F.sum(F.col("quantity").cast("long")).alias("total_qty"),
            F.sum(F.col("quantity") * F.col("unit_price")).alias("revenue"),
        )
        agg = agg.orderBy("region")
        agg.write.mode("overwrite").parquet(output_path)
        print(f"Wrote Parquet to {output_path}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
