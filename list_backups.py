import logging

import boto3
from botocore.exceptions import BotoCoreError, ClientError



BUCKET_NAME = "codsoft-task4-cloud-backup-2026"
AWS_REGION = "ap-south-1"
BACKUP_PREFIX = "backups/"




logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)



s3 = boto3.client(
    "s3",
    region_name=AWS_REGION
)



def get_backup_objects():
    response = s3.list_objects_v2(
        Bucket=BUCKET_NAME,
        Prefix=BACKUP_PREFIX
    )

    files = response.get("Contents", [])
    backup_objects = []

    for file in files:
        key = file["Key"]

        if key == BACKUP_PREFIX:
            continue

        backup_objects.append(
            {
                "filename": key.replace(BACKUP_PREFIX, "", 1),
                "size": file["Size"],
                "last_modified": file["LastModified"].strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    return backup_objects


def list_backups():
    try:
        logger.info("Fetching cloud backups...")
        files = get_backup_objects()

        if not files:
            logger.info("No backups found.")
            return

        print("\n=== Cloud Backups ===")
        for file in files:
            print(f"File: {file['filename']}")
            print(f"Size: {file['size']} bytes")
            print(f"Last Modified: {file['last_modified']}")
            print("-" * 40)

        logger.info("Backup listing completed.")

    except (BotoCoreError, ClientError) as error:
        logger.error("Error fetching backups: %s", error)