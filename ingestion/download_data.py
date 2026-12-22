import hashlib
import json
import logging
import shutil
import zipfile

from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "config" / "data_sources.json"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def load_config():
    with CONFIG_PATH.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def calculate_md5(file_path):
    with file_path.open("rb") as file:
        return hashlib.file_digest(file, "md5").hexdigest()


def verify_checksum(file_path, expected_md5):
    if not file_path.is_file():
        return False

    actual_md5 = calculate_md5(file_path)

    return actual_md5.lower() == expected_md5.lower()


def download_file(url, destination, expected_md5):
    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = destination.with_suffix(
        destination.suffix + ".part"
    )

    logger.info("Downloading: %s", destination.name)

    request = Request(
        url,
        headers={
            "User-Agent": "food-manufacturing-data-engineering/1.0"
        },
    )

    try:
        with urlopen(request, timeout=120) as response:
            with temporary_path.open("wb") as file:
                shutil.copyfileobj(response, file)

        if not verify_checksum(temporary_path, expected_md5):
            raise ValueError(
                f"Checksum mismatch: {destination.name}"
            )

        temporary_path.replace(destination)

        logger.info("Downloaded and verified: %s", destination.name)

    finally:
        temporary_path.unlink(missing_ok=True)


def extract_archive(archive_path, destination):
    destination.mkdir(parents=True, exist_ok=True)

    destination_root = destination.resolve()

    with zipfile.ZipFile(archive_path, "r") as archive:

        for member in archive.infolist():
            member_path = (
                destination / member.filename
            ).resolve()

            if not member_path.is_relative_to(destination_root):
                raise ValueError(
                    f"Unsafe archive path: {member.filename}"
                )

        archive.extractall(destination)

    logger.info("Archive extracted: %s", archive_path.name)


def run_ingestion():
    config = load_config()

    base_url = config["base_url"]
    raw_directory = PROJECT_ROOT / config["raw_data_directory"]

    total_files = 0
    downloaded_files = 0
    existing_files = 0
    extracted_archives = 0

    logger.info("Starting food manufacturing data ingestion")

    for dataset in config["datasets"]:

        dataset_name = dataset["name"]
        record_id = dataset["record_id"]

        dataset_directory = raw_directory / dataset_name

        dataset_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        logger.info("Processing dataset: %s", dataset_name)

        for file in dataset["files"]:

            filename = file["filename"]
            expected_md5 = file["md5"]

            destination = dataset_directory / filename

            url = (
                f"{base_url}/{record_id}/files/"
                f"{quote(filename)}?download=1"
            )

            total_files += 1

            if verify_checksum(destination, expected_md5):
                existing_files += 1

                logger.info(
                    "Existing file verified: %s",
                    filename,
                )

            else:
                download_file(url, destination, expected_md5)
                downloaded_files += 1

            if file.get("extract", False):

                extract_archive(
                    destination,
                    dataset_directory / "extracted",
                )

                extracted_archives += 1

    print("\n" + "=" * 70)
    print("INGESTION SUMMARY")
    print("=" * 70)

    print(f"Datasets processed: {len(config['datasets'])}")
    print(f"Total source files verified: {total_files}")
    print(f"New files downloaded: {downloaded_files}")
    print(f"Existing files reused: {existing_files}")
    print(f"Archives extracted: {extracted_archives}")

    logger.info("Data ingestion completed successfully")


if __name__ == "__main__":
    run_ingestion()