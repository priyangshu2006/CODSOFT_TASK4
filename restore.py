import logging
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError




BUCKET_NAME = "codsoft-task4-cloud-backup-2026"
AWS_REGION = "ap-south-1"

BACKUP_PREFIX = "backups/"
RESTORE_DIR = Path("restored")




logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)




s3 = boto3.client(
    "s3",
    region_name=AWS_REGION
)




def restore_file(filename):
    s3_key = f"{BACKUP_PREFIX}{filename}"
    local_path = RESTORE_DIR / filename

    RESTORE_DIR.mkdir(parents=True, exist_ok=True)

    try:
        logger.info(f"Starting restore: {filename}")

        s3.download_file(
            BUCKET_NAME,
            s3_key,
            str(local_path)
        )

        logger.info(f"Restore successful: {filename}")
        logger.info(f"Restored to: {local_path}")

        return True

    except (BotoCoreError, ClientError) as error:
        logger.error(f"Restore failed: {filename}")
        logger.error(f"Reason: {error}")

        return False




def main():
    print("=== Cloud Backup Restore ===")

    filename = "sample.txt"

    success = restore_file(filename)

    if success:
        print("Restore completed successfully.")
    else:
        print("Restore operation failed.")


if __name__ == "__main__":
    main()