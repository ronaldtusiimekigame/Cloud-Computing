"""
Create BigQuery dataset/table and load Parquet or CSV from GCS (post-Spark or direct load).
For CSV direct load of raw/sample_sales.csv, use table with autodetect schema.
"""
from __future__ import annotations

import os
import sys

from dotenv import load_dotenv

try:
    from google.cloud import bigquery
except ImportError:
    print("Install dependencies: pip install -r requirements.txt")
    sys.exit(1)


def main() -> None:
    load_dotenv()
    project = os.environ.get("GCP_PROJECT_ID")
    dataset_id = os.environ.get("BQ_DATASET", "dsc3219_pipeline")
    table_id = os.environ.get("BQ_TABLE_AGGREGATES", "sales_by_region")
    bucket = os.environ.get("GCS_BUCKET_PROCESSED") or os.environ.get("GCS_BUCKET_RAW")
    # Default GCS URI: processed output from Spark (Parquet folder)
    gcs_uri = os.environ.get("BQ_LOAD_URI", f"gs://{bucket}/processed/sales_by_region/*.parquet")

    if not project or not bucket:
        print("Set GCP_PROJECT_ID and GCS bucket env vars in .env")
        sys.exit(1)

    client = bigquery.Client(project=project)
    ds_ref = bigquery.Dataset(f"{project}.{dataset_id}")
    ds_ref.location = "US"
    try:
        client.create_dataset(ds_ref, exists_ok=True)
        print(f"Dataset ready: {dataset_id}")
    except Exception as e:
        print(e)

    table_ref = f"{project}.{dataset_id}.{table_id}"
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    # If loading CSV from raw/ instead (no Spark yet), override:
    if os.environ.get("BQ_LOAD_FORMAT", "").upper() == "CSV":
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            autodetect=True,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        gcs_uri = os.environ.get("BQ_LOAD_URI", f"gs://{bucket}/raw/sample_sales.csv")

    load_job = client.load_table_from_uri(gcs_uri, table_ref, job_config=job_config)
    load_job.result()
    table = client.get_table(table_ref)
    print(f"Loaded {table.num_rows} rows into {table_ref}")


if __name__ == "__main__":
    main()
