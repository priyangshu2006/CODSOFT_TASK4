from __future__ import annotations

import mimetypes
import os
import threading
from datetime import datetime
from pathlib import Path

import boto3
from flask import (
    Flask,
    Response,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

import activity_log
import backup
import list_backups
import restore


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "backup_history.db"

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "cloud-backup-restore-dashboard"

_BACKUP_TIMER = None


def start_backup_scheduler() -> None:
    global _BACKUP_TIMER

    if app.debug and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return

    if _BACKUP_TIMER is not None and _BACKUP_TIMER.is_alive():
        return

    interval_seconds = max(1, int(getattr(backup, "BACKUP_INTERVAL_SECONDS", 300)))

    def _run_scheduled_backup() -> None:
        try:
            backup.run_scheduled_backup()
        except Exception:
            app.logger.exception("Scheduled backup task failed.")
        finally:
            start_backup_scheduler()

    _BACKUP_TIMER = threading.Timer(interval_seconds, _run_scheduled_backup)
    _BACKUP_TIMER.daemon = True
    _BACKUP_TIMER.start()


def _s3_client():
    return boto3.client("s3", region_name=getattr(list_backups, "AWS_REGION", "ap-south-1"))


def _format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    if size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def _flash(message: str, kind: str = "success") -> None:
    session["flash_message"] = message
    session["flash_kind"] = kind


def _load_cloud_backups() -> list[dict[str, str]]:
    try:
        files = list_backups.get_backup_objects()
    except Exception:
        return []

    backups = []
    for file_data in files:
        size_bytes = int(file_data.get("size", 0))
        backups.append(
            {
                "filename": file_data["filename"],
                "size": _format_size(size_bytes),
                "size_bytes": size_bytes,
                "last_modified": file_data["last_modified"],
                "status": "AVAILABLE",
            }
        )
    return backups


def _load_activity_history() -> list[dict[str, str]]:
    activity_log.initialize_database()
    records = activity_log.get_activity_history()
    return [
        {
            "filename": filename,
            "operation": operation,
            "timestamp": timestamp,
        }
        for _, filename, operation, _, _, timestamp in records
    ]


def _build_stats(backups: list[dict[str, str]]) -> list[dict[str, str]]:
    storage_used = sum(int(item.get("size_bytes", 0)) for item in backups)
    return [
        {"label": "TOTAL BACKUPS", "value": str(len(backups))},
        {"label": "STORAGE USED", "value": _format_size(storage_used)},
    ]


def _sort_backups(backups: list[dict[str, str]], sort_key: str) -> list[dict[str, str]]:
    if sort_key == "date_newest":
        return sorted(backups, key=lambda item: datetime.strptime(item["last_modified"], "%Y-%m-%d %H:%M:%S"), reverse=True)
    if sort_key == "date_oldest":
        return sorted(backups, key=lambda item: datetime.strptime(item["last_modified"], "%Y-%m-%d %H:%M:%S"))
    if sort_key == "size_largest":
        return sorted(backups, key=lambda item: int(item.get("size_bytes", 0)), reverse=True)
    if sort_key == "size_smallest":
        return sorted(backups, key=lambda item: int(item.get("size_bytes", 0)))
    if sort_key == "name_za":
        return sorted(backups, key=lambda item: item["filename"].lower(), reverse=True)
    return sorted(backups, key=lambda item: item["filename"].lower())


def _filter_backups(backups: list[dict[str, str]], query: str) -> list[dict[str, str]]:
    search_term = query.strip().lower()
    if not search_term:
        return backups
    return [item for item in backups if search_term in item["filename"].lower()]


@app.route("/")
def dashboard():
    backups = _load_cloud_backups()
    stats = _build_stats(backups)
    flash_message = session.pop("flash_message", None)
    flash_kind = session.pop("flash_kind", "success")
    return render_template(
        "index.html",
        stats=stats,
        flash_message=flash_message,
        flash_kind=flash_kind,
    )


@app.route("/files")
def files_page():
    backups = _load_cloud_backups()
    search_term = request.args.get("q", "").strip()
    sort_key = request.args.get("sort", "name_az")
    filtered_backups = _filter_backups(backups, search_term)
    sorted_backups = _sort_backups(filtered_backups, sort_key)
    flash_message = session.pop("flash_message", None)
    flash_kind = session.pop("flash_kind", "success")
    return render_template(
        "files.html",
        backups=sorted_backups,
        search=search_term,
        sort=sort_key,
        flash_message=flash_message,
        flash_kind=flash_kind,
    )


@app.route("/activity")
def activity_page():
    history = _load_activity_history()
    flash_message = session.pop("flash_message", None)
    flash_kind = session.pop("flash_kind", "success")
    return render_template(
        "activity.html",
        history=history,
        flash_message=flash_message,
        flash_kind=flash_kind,
    )


@app.route("/upload-backup", methods=["POST"])
def upload_backup():
    uploaded_file = request.files.get("backup_file")
    if not uploaded_file or not uploaded_file.filename:
        _flash("Please select a valid file to upload.", "error")
        return redirect(url_for("dashboard"))

    filename = secure_filename(uploaded_file.filename)
    if not filename:
        _flash("The selected file name is invalid.", "error")
        return redirect(url_for("dashboard"))

    s3_key = f"{list_backups.BACKUP_PREFIX}{filename}"

    try:
        uploaded_file.seek(0)
        _s3_client().upload_fileobj(uploaded_file, list_backups.BUCKET_NAME, s3_key)
        activity_log.initialize_database()
        activity_log.log_activity(filename, "BACKUP", "SUCCESS", "Backup uploaded to S3.")
        _flash("Backup successful.", "success")
    except Exception:
        activity_log.initialize_database()
        activity_log.log_activity(filename, "BACKUP", "FAILED", "Upload failed.")
        _flash("Backup failed. Please try again.", "error")

    return redirect(url_for("dashboard"))


@app.route("/restore-file/<path:filename>", methods=["POST"])
def restore_file_route(filename: str):
    safe_name = Path(filename).name
    try:
        success = restore.restore_file(safe_name)
        if success:
            activity_log.initialize_database()
            activity_log.log_activity(safe_name, "RESTORE", "SUCCESS", "File restored to local storage.")
            _flash(f"{safe_name} restored successfully.", "success")
        else:
            activity_log.initialize_database()
            activity_log.log_activity(safe_name, "RESTORE", "FAILED", "Restore failed.")
            _flash(f"Unable to restore {safe_name}.", "error")
    except Exception:
        activity_log.initialize_database()
        activity_log.log_activity(safe_name, "RESTORE", "FAILED", "Restore failed.")
        _flash("Restore failed. Please try again.", "error")
    return redirect(url_for("files_page"))


@app.route("/delete-file/<path:filename>", methods=["POST"])
def delete_file_route(filename: str):
    safe_name = Path(filename).name
    s3_key = f"{list_backups.BACKUP_PREFIX}{safe_name}"

    try:
        _s3_client().delete_object(Bucket=list_backups.BUCKET_NAME, Key=s3_key)
        activity_log.initialize_database()
        activity_log.log_activity(safe_name, "DELETE", "SUCCESS", "Deleted from S3.")
        _flash(f"{safe_name} deleted successfully.", "success")
    except Exception:
        activity_log.initialize_database()
        activity_log.log_activity(safe_name, "DELETE", "FAILED", "Delete failed.")
        _flash(f"Unable to delete {safe_name}.", "error")
    return redirect(url_for("files_page"))


@app.route("/preview/<path:filename>")
def preview_file(filename: str):
    safe_name = Path(filename).name
    backups = _load_cloud_backups()
    file_record = next((item for item in backups if item["filename"] == safe_name), None)
    if file_record is None:
        abort(404)

    s3_key = f"{list_backups.BACKUP_PREFIX}{safe_name}"
    try:
        response = _s3_client().get_object(Bucket=list_backups.BUCKET_NAME, Key=s3_key)
        body = response["Body"].read()
    except Exception:
        abort(404)

    preview_text = ""
    try:
        preview_text = body.decode("utf-8", errors="replace")[:4000]
    except Exception:
        preview_text = ""

    lower_name = safe_name.lower()
    content_type = mimetypes.guess_type(safe_name)[0] or "application/octet-stream"
    return render_template(
        "preview.html",
        file=file_record,
        preview_text=preview_text,
        preview_url=url_for("serve_backup_file", filename=safe_name),
        preview_type=content_type,
        lower_name=lower_name,
    )


@app.route("/serve/<path:filename>")
def serve_backup_file(filename: str):
    safe_name = Path(filename).name
    s3_key = f"{list_backups.BACKUP_PREFIX}{safe_name}"
    try:
        response = _s3_client().get_object(Bucket=list_backups.BUCKET_NAME, Key=s3_key)
        content = response["Body"].read()
    except Exception:
        abort(404)

    content_type = mimetypes.guess_type(safe_name)[0] or "application/octet-stream"
    return Response(content, mimetype=content_type)


@app.route("/api/dashboard-data")
def dashboard_data():
    backups = _load_cloud_backups()
    return jsonify({"stats": _build_stats(backups), "backups": backups})


if __name__ == "__main__":
    start_backup_scheduler()
    app.run(debug=True)