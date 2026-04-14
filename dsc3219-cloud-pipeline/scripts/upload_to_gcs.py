"""
Upload local files under data/raw to GCS (prefix: raw/).
Requires: pip install -r requirements.txt, GOOGLE_APPLICATION_CREDENTIALS or gcloud auth application-default login
"""
from __future__ import annotations

import os
import sys

from dotenv import load_dotenv

try:
    from google.cloud import storage
except ImportError:
    print("Install dependencies: pip install -r requirements.txt")
    sys.exit(1)


def main() -> None:
    load_dotenv()
    bucket_name = os.environ.get("GCS_BUCKET_RAW")
    project = os.environ.get("GCP_PROJECT_ID")
    if not bucket_name:
        print("Set GCS_BUCKET_RAW in .env")
        sys.exit(1)

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(root, "data", "raw")
    if not os.path.isdir(raw_dir):
        print(f"Missing folder: {raw_dir}")
        sys.exit(1)

    client = storage.Client(project=project)
    bucket = client.bucket(bucket_name)
    uploaded = 0
    for name in os.listdir(raw_dir):
        if name.startswith(".") or name == ".gitkeep":
            continue
        path = os.path.join(raw_dir, name)
        if not os.path.isfile(path):
            continue
        blob_name = f"raw/{name}"
        bucket.blob(blob_name).upload_from_filename(path)
        print(f"gs://{bucket_name}/{blob_name}")
        uploaded += 1
    if uploaded == 0:
        print("No files to upload. Add CSV files to data/raw/ or run generate_sample_data.py")
        sys.exit(1)


if __name__ == "__main__":
    main()
