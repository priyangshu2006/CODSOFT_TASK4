import sqlite3
from datetime import datetime


DATABASE = "backup_history.db"




def initialize_database():
    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            operation TEXT NOT NULL,
            status TEXT NOT NULL,
            message TEXT,
            timestamp TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()



def log_activity(filename, operation, status, message=""):
    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO activity_log
        (filename, operation, status, message, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        filename,
        operation,
        status,
        message,
        timestamp
    ))

    connection.commit()
    connection.close()



def get_activity_history():
    connection = sqlite3.connect(DATABASE)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            filename,
            operation,
            status,
            message,
            timestamp
        FROM activity_log
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records



def display_history():

    records = get_activity_history()

    print("\n=== Backup Activity History ===")

    if not records:
        print("No activity recorded yet.")
        return

    for record in records:

        record_id, filename, operation, status, message, timestamp = record

        print(f"ID: {record_id}")
        print(f"File: {filename}")
        print(f"Operation: {operation}")
        print(f"Status: {status}")
        print(f"Message: {message}")
        print(f"Time: {timestamp}")
        print("-" * 45)




if __name__ == "__main__":

    initialize_database()

    # Test activity
    log_activity(
        "sample.txt",
        "BACKUP",
        "SUCCESS",
        "File backed up to S3 successfully."
    )

    log_activity(
        "sample.txt",
        "RESTORE",
        "SUCCESS",
        "File restored from S3 successfully."
    )

    display_history()