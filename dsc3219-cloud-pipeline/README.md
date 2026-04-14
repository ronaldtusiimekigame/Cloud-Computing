# DSC3219 — Distributed data pipeline (GCP + Databricks)

Scaffold for **UGC DSC3219**: distributed storage (GCS) → **Apache Spark** (Databricks Community or paid) → **warehouse** (BigQuery), with scripts you can reference in your SRS, design, and report.

## Architecture (for your diagram)

```text
[ Local / CI ] --upload--> [ Google Cloud Storage: raw/ ]
                                |
                                v
                    [ Databricks: PySpark aggregate ]
                                |
                                v
[ Google Cloud Storage: processed/ (Parquet) ] --load--> [ BigQuery: summary table ]
```

Optional for Milestone 3: a tiny web UI with **Firebase Authentication** or **Identity Platform** calling a **Cloud Run** or **Cloud Function** that only allows signed URLs / IAM-backed access — add only if your scope allows time.

## Prerequisites

- GCP account (BigQuery + GCS free tiers; keep data small).
- [Databricks](https://www.databricks.com/) account (Community Edition has limits; Spark is available).
- Python 3.10+ locally for scripts.
- `gcloud` CLI (optional; you can create buckets in the console).

## One-time GCP setup

1. Create a project; enable **Cloud Storage** and **BigQuery** APIs.
2. Create two buckets (names must be globally unique), e.g. `dsc3219-yourname-raw` and `dsc3219-yourname-processed`, region **US** (or another region aligned with BigQuery dataset location).
3. Create a **service account** for automation (e.g. `dsc3219-pipeline`) with roles:
   - `Storage Object Admin` (or narrower: custom role with `storage.objects.*` on your buckets)
   - `BigQuery Data Editor` and `BigQuery Job User` on the project or dataset
4. Download a JSON key for local scripts (`GOOGLE_APPLICATION_CREDENTIALS`). **Do not commit** the key; `.gitignore` excludes `*.json` keys.

## IAM (report screenshots)

- **Principle of least privilege**: the SA used by Spark/Databricks should only read `raw/` and write `processed/` on the buckets you use.
- Document **bucket-level IAM** or **uniform bucket-level access** and which principals can read/write.
- For BigQuery, document dataset/table permissions and separation between **raw load** and **analytics** roles.

## Databricks: GCS access

1. Spark on Databricks needs the **Hadoop GCS connector**. In **Cluster → Libraries → Maven**, add coordinates such as:
   - `com.google.cloud.bigdataoss:gcs-connector:hadoop3-2.2.9`  
   Match the **Hadoop 3** line to your **Databricks Runtime** (adjust version if the UI suggests a newer one).
2. **Spark config** (cluster or job): set `fs.gs.impl`, `google.cloud.auth.service.account`, and point to a JSON key uploaded to **DBFS** (e.g. `/FileStore/gcp-key.json`) or use a **secret** and write the key at cluster init. Never commit keys to Git.
3. Import this repo with **Databricks Repos** or upload `spark/aggregate_job.py` and `notebooks/dsc3219_aggregate.ipynb` to your workspace.

## Local workflow (Windows PowerShell)

```powershell
cd dsc3219-cloud-pipeline
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env: GCP_PROJECT_ID, GCS_BUCKET_RAW, GCS_BUCKET_PROCESSED, BQ_*, path to GOOGLE_APPLICATION_CREDENTIALS

python scripts/generate_sample_data.py
python scripts/upload_to_gcs.py
```

Run the notebook on Databricks (widgets → `%run`), then load Parquet into BigQuery:

```powershell
# Default: load Parquet from gs://GCS_BUCKET_PROCESSED/processed/sales_by_region/
python scripts/bq_load_from_gcs.py
```

To load **CSV** from `raw/` without Spark (quick test), set in `.env`:

```text
BQ_LOAD_FORMAT=CSV
BQ_LOAD_URI=gs://YOUR_BUCKET/raw/sample_sales.csv
BQ_TABLE_AGGREGATES=raw_sales_sample
```

Then run `python scripts/bq_load_from_gcs.py`.

## Milestone mapping

| Milestone | What to submit |
|-----------|----------------|
| 1 — SRS | Goals, functional/non-functional requirements, constraints; reference this pipeline. |
| 2 — Design | Architecture diagram, middleware (GCS, Spark, BigQuery, Databricks), data flow. |
| 3 — Implementation | Working upload + Spark job + BQ table; IAM and secure handling of keys; optional auth UI. |
| 4 — Presentation | Record 2–3 min walkthrough: buckets, cluster, job output, BQ row counts. |
| 5 — Report | IEEE style, Trebuchet MS 12pt; replace any “3D asset” wording with **data assets** (datasets, tables, buckets). |

## Single-cloud, no Databricks (alternative)

If you must avoid Databricks: keep **GCS + BigQuery**, run **SQL transforms in BigQuery** (scheduled query or script) instead of Spark, and state clearly in the report that **parallel execution is provided by BigQuery’s distributed engine** rather than Spark — confirm with your lecturer that this satisfies “processing stage.”

## Fault tolerance & scalability (report bullets)

- **GCS**: regional redundancy; document **lifecycle** and **versioning** if you enable them.
- **BigQuery**: automatic scaling; document **partitioning** if you add partition columns later.
- **Databricks**: cluster restarts; **idempotent** `write.mode("overwrite")` for Parquet output.
- **Failure handling**: if Spark fails, raw data remains in `raw/`; re-run job; document **retry** in design.

## References

- [Google Cloud Storage](https://cloud.google.com/storage/docs)
- [BigQuery pricing / free tier](https://cloud.google.com/bigquery/pricing)
- [Databricks](https://docs.databricks.com/)
