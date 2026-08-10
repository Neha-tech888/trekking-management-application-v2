from datetime import date
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from redis import Redis
from redis.exceptions import RedisError

from cache_utils import redis_available
from decorators import role_required
from reporting import build_monthly_summary


report_bp = Blueprint("report", __name__, url_prefix="/api/admin")


def _broker_available():
    try:
        client = Redis.from_url(
            current_app.config["REDIS_BROKER_URL"],
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        return bool(client.ping())
    except RedisError:
        return False


def _requested_period():
    today = date.today()
    try:
        year = int(request.args.get("year", today.year))
        month = int(request.args.get("month", today.month))
    except (TypeError, ValueError):
        raise ValueError("Year and month must be whole numbers.")

    if year < 2000 or year > 2100 or month < 1 or month > 12:
        raise ValueError("Please provide a valid year and month.")

    return year, month


@report_bp.get("/report")
@role_required("admin")
def monthly_report_preview():
    """Return monthly analytics used by the Admin report screen."""
    try:
        year, month = _requested_period()
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify({"report": build_monthly_summary(year, month)}), 200


@report_bp.post("/report/generate")
@role_required("admin")
def queue_monthly_report():
    """Queue the monthly HTML report as a Celery task."""
    try:
        year, month = _requested_period()
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    try:
        task = current_app.extensions["celery"].tasks.get("tasks.generate_monthly_report")
        if task is None:
            raise RuntimeError("Monthly report Celery task is not registered.")
        result = task.delay(year, month)
    except Exception as exc:
        return jsonify(
            {
                "message": (
                    "Unable to queue the report. Make sure Redis is running "
                    "and then try again."
                ),
                "details": str(exc),
            }
        ), 503

    return jsonify(
        {
            "message": "Monthly report job queued successfully.",
            "task_id": result.id,
        }
    ), 202


@report_bp.post("/jobs/reminders/run")
@role_required("admin")
def queue_reminder_job():
    """Manual trigger for demonstration/testing; Beat still runs it daily."""
    try:
        task = current_app.extensions["celery"].tasks.get("tasks.daily_trek_reminders")
        if task is None:
            raise RuntimeError("Daily reminder Celery task is not registered.")
        result = task.delay()
    except Exception as exc:
        return jsonify(
            {
                "message": (
                    "Unable to queue reminders. Make sure Redis is running."
                ),
                "details": str(exc),
            }
        ), 503

    return jsonify(
        {
            "message": "Daily reminder job queued successfully.",
            "task_id": result.id,
        }
    ), 202


@report_bp.get("/report/files")
@role_required("admin")
def list_report_files():
    report_dir = Path(current_app.config["REPORT_DIR"])
    report_dir.mkdir(parents=True, exist_ok=True)

    files = [
        {
            "filename": path.name,
            "modified_at": path.stat().st_mtime,
        }
        for path in report_dir.glob("monthly_report_*.html")
        if path.is_file()
    ]
    files.sort(key=lambda item: item["modified_at"], reverse=True)
    return jsonify({"files": files}), 200


@report_bp.get("/report/files/<path:filename>")
@role_required("admin")
def download_report_file(filename):
    safe_name = Path(filename).name
    if safe_name != filename or not safe_name.startswith("monthly_report_"):
        return jsonify({"message": "Invalid report filename."}), 400

    report_dir = Path(current_app.config["REPORT_DIR"])
    path = report_dir / safe_name
    if not path.exists():
        return jsonify({"message": "Report file not found."}), 404

    return send_from_directory(report_dir, safe_name, as_attachment=True)


@report_bp.get("/system-status")
@role_required("admin")
def system_status():
    return jsonify(
        {
            "redis_cache": redis_available(),
            "redis_broker": _broker_available(),
            "celery_configured": "celery" in current_app.extensions,
            "email_sending_enabled": not current_app.config["MAIL_SUPPRESS_SEND"],
            "daily_reminder_schedule": "09:00 every day",
            "monthly_report_schedule": "08:00 on day 1 of every month",
            "cache_expiry_seconds": current_app.config["CACHE_DEFAULT_TIMEOUT"],
        }
    ), 200
