import base64
import hashlib
import json
import logging

from pathlib import Path
from google.cloud import storage


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CLOUD_CONFIG = PROJECT_ROOT / "config" / "cloud_settings.json"
SOURCE_CONFIG = PROJECT_ROOT / "config" / "data_sources.json"

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def load_config(path):

    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def calculate_md5(file_path):

    with file_path.open("rb") as file:
        return hashlib.file_digest(file, "md5")


def upload_file(bucket, local_path, object_name, expected_md5=None):

    if not local_path.is_file():
        raise FileNotFoundError(local_path)

    local_hash = calculate_md5(local_path)

    if expected_md5 is not None:

        if local_hash.hexdigest().lower() != expected_md5.lower():
            raise ValueError(
                f"Source checksum mismatch: {local_path.name}"
            )

    local_md5_base64 = base64.b64encode(
        local_hash.digest()
    ).decode("ascii")

    existing_blob = bucket.get_blob(object_name)

    if existing_blob is not None:

        if existing_blob.md5_hash == local_md5_base64:

            logger.info(
                "Existing cloud object verified: %s",
                object_name,
            )

            return "reused"

        generation_match = existing_blob.generation

    else:
        generation_match = 0

    blob = bucket.blob(object_name)

    logger.info("Uploading: %s", object_name)

    blob.upload_from_filename(
        str(local_path),
        checksum="md5",
        if_generation_match=generation_match,
        timeout=120,
    )

    blob.reload()

    if blob.md5_hash != local_md5_base64:
        raise ValueError(
            f"Cloud checksum mismatch: {object_name}"
        )

    logger.info(
        "Uploaded and verified: %s",
        object_name,
    )

    return "uploaded"


def run_upload():

    cloud = load_config(CLOUD_CONFIG)
    sources = load_config(SOURCE_CONFIG)

    client = storage.Client(
        project=cloud["project_id"]
    )

    bucket = client.get_bucket(
        cloud["gcs"]["bucket_name"]
    )

    if bucket.location.lower() != cloud["location"].lower():
        raise ValueError("Storage location mismatch")

    bronze_prefix = cloud["gcs"]["bronze_prefix"]
    silver_prefix = cloud["gcs"]["silver_prefix"]

    bronze_files = 0
    silver_files = 0
    uploaded_files = 0
    reused_files = 0

    logger.info("Starting cloud upload pipeline")

    # Upload original Bronze source files.
    for dataset in sources["datasets"]:

        dataset_name = dataset["name"]

        for source_file in dataset["files"]:

            filename = source_file["filename"]

            local_path = (
                RAW_DIR / dataset_name / filename
            )

            object_name = (
                f"{bronze_prefix}/{dataset_name}/{filename}"
            )

            status = upload_file(
                bucket,
                local_path,
                object_name,
                expected_md5=source_file["md5"],
            )

            bronze_files += 1

            if status == "uploaded":
                uploaded_files += 1
            else:
                reused_files += 1

    # Upload validated Silver Parquet files.
    parquet_files = sorted(
        PROCESSED_DIR.rglob("*.parquet")
    )

    for local_path in parquet_files:

        relative_path = local_path.relative_to(
            PROCESSED_DIR
        ).as_posix()

        object_name = (
            f"{silver_prefix}/{relative_path}"
        )

        status = upload_file(
            bucket,
            local_path,
            object_name,
        )

        silver_files += 1

        if status == "uploaded":
            uploaded_files += 1
        else:
            reused_files += 1

    print("\nCLOUD UPLOAD SUMMARY")
    print("=" * 70)

    print(f"Bucket: {bucket.name}")
    print(f"Location: {bucket.location}")
    print(f"Bronze files verified: {bronze_files}")
    print(f"Silver files verified: {silver_files}")
    print(f"New or updated uploads: {uploaded_files}")
    print(f"Existing cloud objects reused: {reused_files}")
    print(f"Total files verified: {bronze_files + silver_files}")

    logger.info("Cloud upload completed successfully")


if __name__ == "__main__":
    run_upload()