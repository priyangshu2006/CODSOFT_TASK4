# ☁️ Cloud Backup & Restore System

## 🎯 Task Objective

This project implements a simple cloud backup and restore workflow for Task 4. It stores local files in AWS S3, supports scheduled automatic backups, and provides a minimal dashboard for restoring, managing, and tracking backup activity.

## 📌 Project Overview

The application is built with Python and Flask and uses AWS S3 for cloud storage, SQLite for activity tracking, and a lightweight HTML/CSS/JavaScript dashboard for interaction. It allows users to back up files, view available backups, search and sort them, preview supported file types, restore selected files, and delete backups with confirmation.

## 🚀 Features

- Local file backup to AWS S3
- Scheduled/periodic automatic backups
- Restore files from S3
- Backup/restore activity history
- File-name search
- Functional file filtering and sorting
- File preview by clicking the file name
- Delete with confirmation
- Dashboard statistics for total backups and storage used

## 🛠️ Technology Stack

- Python
- Flask
- AWS S3
- SQLite
- HTML/CSS/JavaScript

## 📁 Project Structure

- `app.py` — main Flask application and route setup
- `backup.py` — existing local-to-S3 backup logic
- `restore.py` — existing restore workflow for downloading files from S3
- `list_backups.py` — listing and inspection of cloud backups
- `activity_log.py` — SQLite activity logging
- `backup_history.db` — SQLite database for activity history
- `backups/` — local folder containing files to be backed up
- `restored/` — local folder where restored files are saved
- `templates/` — HTML templates for the dashboard, files page, preview, and history pages
- `static/` — CSS and JavaScript files for app styling and interactions
- `requirements.txt` — project dependencies

## ⚙️ Setup & Configuration

### 1. Create or activate the existing virtual environment

From the project folder, activate the environment used for this project, for example:

```bash
.venv\Scripts\activate
```

### 2. Install requirements

```bash
pip install -r requirements.txt
```

### 3. Configure AWS credentials

Ensure AWS credentials are already available in the local environment using the standard AWS configuration methods, such as:

- `~/.aws/credentials`
- environment variables
- AWS CLI configuration

The application keeps the existing AWS S3 configuration and bucket setup intact.

## ▶️ Running the Application

From the project root, start the app with:

```bash
python app.py
```

Then open the local Flask URL shown in the terminal, usually:

```text
http://127.0.0.1:5000/
```

## 🔄 Scheduled Backup

The project includes a lightweight scheduled backup feature that reuses the existing backup logic from `backup.py`.

The schedule interval is configured using the `BACKUP_INTERVAL_SECONDS` environment variable. The current default is `300` seconds (5 minutes).

Example:

```bash
set BACKUP_INTERVAL_SECONDS=300
python app.py
```

This is a simple process-local scheduler suitable for an internship project. It runs the existing backup workflow automatically without replacing the current architecture or adding heavy scheduling dependencies.

## 📂 How to Use the Application

### Dashboard

The dashboard contains the main action areas for:

- Backup
- Restore
- Total Backups
- Storage Used
- Activity History

### Backup

Use the existing backup workflow to upload files to AWS S3 from the configured local source. The action follows the current backup backend implementation and logs the operation in the activity history database.

### Restore

Backed-up files can be restored through the existing restore workflow and saved to the local `restored/` folder.

### Files Page

The Files page is used to view available backups.

- The search bar is for searching by file name only.
- The Filter control is a dropdown menu, not another search bar.
- Supported filter options include:
  - Date: Newest → Oldest
  - Date: Oldest → Newest
  - Size: Largest → Smallest
  - Size: Smallest → Largest
  - A → Z
  - Z → A

### Preview

The file name itself is clickable. Clicking a file name opens the preview for supported file types. There is no separate Preview button in the interface.

### Delete

Each file has a Delete option with confirmation. A confirmation dialog appears before the file is removed, and the deletion outcome is handled through the existing backend flow.

### Activity History

The Activity History page shows only:

- File
- Operation
- Time

It uses the existing SQLite activity log system and does not add extra status/message columns to the displayed history.

## 🗑️ Delete

Delete actions must be confirmed before the backup is removed. The operation is handled through the current project logic and the relevant activity is recorded when supported by the existing system.

## 📜 Activity History

Activity logs track backup and restore actions for each file and store the operation time in the project’s SQLite database. The displayed history follows the current project fields: File, Operation, and Time.

## 🗜️ Compression Bonus

Compression is an optional bonus feature and is not currently implemented in this project.

## 🧪 Testing & Validation

The project was validated where applicable to confirm that:

- the Flask app loads successfully
- the dashboard renders correctly
- backup and restore operations remain compatible with the existing project flow
- the files page loads and supports filename search
- filtering/sorting works as implemented
- preview is available for supported file types by clicking the file name
- delete confirmation works as expected
- activity history records operations correctly
- the scheduled backup hook does not interfere with normal Flask startup

This validation was kept lightweight and did not perform unnecessary cloud-changing operations.
