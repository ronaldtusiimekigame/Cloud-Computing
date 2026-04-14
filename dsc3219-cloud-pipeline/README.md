# DSC3219 - Distributed data pipeline (Docker + PostgreSQL + Apache Spark)

This project now runs fully locally with Docker:

1. Generate a sample dataset.
2. Load raw rows into PostgreSQL.
3. Run a Spark aggregation job.
4. Store the summarized output back in PostgreSQL.

## Architecture

```text
[ Local CSV ]
     |
     v
[ Python loader ] ---> [ PostgreSQL: pipeline.raw_sales ] <--- JDBC ---> [ Spark Master/Worker ]
                                                           |
                                                           v
                                          [ PostgreSQL: pipeline.sales_by_region ]
```

## Prerequisites

- Docker Desktop (with Compose support)
- Python 3.10+
- PowerShell terminal

## One-time setup

```powershell
cd dsc3219-cloud-pipeline
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

`.env` defaults are already suitable for local Docker usage. Keep secrets in `.env` only.

## Run pipeline

### 1) Start PostgreSQL + Spark containers

```powershell
docker compose up -d
```

Services started:
- PostgreSQL on `localhost:5432`
- Spark master UI on `http://localhost:8080`

### 2) Generate demo input

```powershell
python scripts/generate_sample_data.py
```

### 3) Load CSV into PostgreSQL raw table

```powershell
python scripts/load_raw_to_postgres.py
```

This populates `pipeline.raw_sales`.

### 4) Run Spark aggregation and write results to PostgreSQL

```powershell
docker compose exec -e POSTGRES_PASSWORD=dsc3219pass spark-master spark-submit `
  --master spark://spark-master:7077 `
  --packages org.postgresql:postgresql:42.7.3 `
  /opt/project/spark/aggregate_job.py `
  --jdbc-url jdbc:postgresql://postgres:5432/dsc3219_pipeline `
  --user dsc3219 `
  --password dsc3219pass `
  --input-table pipeline.raw_sales `
  --output-table pipeline.sales_by_region
```

If you change credentials in `.env`, update the command values to match.

### 5) Verify output table

```powershell
docker compose exec postgres psql -U dsc3219 -d dsc3219_pipeline -c "SELECT * FROM pipeline.sales_by_region ORDER BY region;"
```

Expected output: 4 region rows with `total_qty` and `revenue`.

## Useful files

- `docker-compose.yml` - local Spark + PostgreSQL stack
- `scripts/generate_sample_data.py` - sample CSV generator
- `scripts/load_raw_to_postgres.py` - raw ingestion script
- `spark/aggregate_job.py` - Spark aggregation job (JDBC in/out)
- `sql/init.sql` - schema/bootstrap for PostgreSQL
- `sql/check_results.sql` - quick validation query

## Stop services

```powershell
docker compose down
```

To also remove database volume:

```powershell
docker compose down -v
```
