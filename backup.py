import logging
import os
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

BUCKET_NAME = "codsoft-task4-cloud-backup-2026"
S3_PREFIX = "backups/"
BACKUP_FOLDER = Path("backups")
BACKUP_INTERVAL_SECONDS = int(os.getenv("BACKUP_INTERVAL_SECONDS", "300"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

s3_client = boto3.client("s3")


def _log_scheduled_backup_result(status: str, message: str) -> None:
    try:
        import activity_log

        activity_log.initialize_database()
        activity_log.log_activity("scheduled_backup", "BACKUP", status, message)
    except Exception:
        logger.exception("Failed to write scheduled backup activity log.")


def run_scheduled_backup():
    try:
        backup_files()
        _log_scheduled_backup_result("SUCCESS", "Scheduled backup completed.")
    except Exception as error:
        logger.exception("Scheduled backup failed: %s", error)
        _log_scheduled_backup_result("FAILED", f"Scheduled backup failed: {error}")


def backup_files():
    if not BACKUP_FOLDER.exists():
        logger.error("Backup folder does not exist: %s", BACKUP_FOLDER)
        return

    files = [file for file in BACKUP_FOLDER.iterdir() if file.is_file()]

    if not files:
        logger.warning("No files found in the backup folder.")
        return

    logger.info("Starting backup of %d file(s)...", len(files))

    successful = 0
    failed = 0

    for file_path in files:
        s3_key = f"{S3_PREFIX}{file_path.name}"

        try:
            s3_client.upload_file(
                str(file_path),
                BUCKET_NAME,
                s3_key,
            )

            logger.info(
                "Backup successful: %s",
                file_path.name,
            )

            successful += 1

        except (ClientError, BotoCoreError) as error:
            logger.error(
                "Backup failed for %s: %s",
                file_path.name,
                error,
            )

            failed += 1

    logger.info(
        "Backup completed | Successful: %d | Failed: %d",
        successful,
        failed,
    )


if __name__ == "__main__":
    backup_files()