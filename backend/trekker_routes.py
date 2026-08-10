from datetime import date, datetime, timezone
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from flask_jwt_extended import get_jwt_identity

from cache_utils import TREK_CACHE_PREFIX, clear_trek_cache, get_json, set_json
from decorators import role_required
from extensions import db
from models import Booking, ExportJob, Notification, Trek, User, normalize_contact


trekker_bp = Blueprint("trekker", __name__, url_prefix="/api/trekker")


def get_current_trekker():
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None

    trekker = db.session.get(User, user_id)
    if not trekker or trekker.role != "trekker":
        return None
    if not trekker.is_active or trekker.is_blacklisted:
        return None
    return trekker


def serialize_open_trek(trek):
    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "description": trek.description,
        "duration_days": trek.duration_days,
        "total_slots": trek.total_slots,
        "available_slots": trek.available_slots,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat(),
        "status": trek.status,
        "assigned_staff_name": (
            trek.assigned_staff.name if trek.assigned_staff else "Not Assigned"
        ),
    }


def serialize_booking(booking):
    trek = booking.trek
    return {
        "id": booking.id,
        "trek_id": trek.id,
        "trek_name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat(),
        "trek_status": trek.status,
        "booking_date": booking.booking_date.isoformat(),
        "booking_status": booking.status,
        "payment_status": booking.payment_status,
    }


def _queue_task(task_name, *args):
    celery_app = current_app.extensions["celery"]
    task = celery_app.tasks.get(task_name)
    if task is None:
        raise RuntimeError(f"Celery task {task_name} is not registered.")
    return task.delay(*args)


@trekker_bp.get("/dashboard")
@role_required("trekker")
def get_trekker_dashboard():
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "This Trekker account cannot access the system."}), 403

    today = date.today()
    available_treks = (
        Trek.query
        .filter(
            Trek.status == "Open",
            Trek.available_slots > 0,
            Trek.start_date >= today,
        )
        .count()
    )
    booked_treks = Booking.query.filter_by(user_id=trekker.id, status="Booked").count()
    completed_treks = Booking.query.filter_by(user_id=trekker.id, status="Completed").count()

    return jsonify(
        {
            "user": trekker.to_dict(),
            "statistics": {
                "available_treks": available_treks,
                "booked_treks": booked_treks,
                "completed_treks": completed_treks,
            },
        }
    ), 200


@trekker_bp.get("/treks")
@role_required("trekker")
def search_open_treks():
    """Search bookable treks and cache the result in Redis with expiry."""
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    location = str(request.args.get("location", "")).strip()
    difficulty = str(request.args.get("difficulty", "")).strip()
    max_duration = str(request.args.get("max_duration", "")).strip()

    max_duration_value = None
    if max_duration:
        try:
            max_duration_value = int(max_duration)
        except ValueError:
            return jsonify({"message": "Maximum duration must be a whole number."}), 400
        if max_duration_value <= 0:
            return jsonify({"message": "Maximum duration must be greater than zero."}), 400

    cache_key = (
        f"{TREK_CACHE_PREFIX}{date.today().isoformat()}:"
        f"{location.lower()}:{difficulty.lower()}:{max_duration_value or 'all'}"
    )
    cached = get_json(cache_key)
    if cached is not None:
        cached["cache"] = "hit"
        return jsonify(cached), 200

    query = Trek.query.filter(
        Trek.status == "Open",
        Trek.available_slots > 0,
        Trek.start_date >= date.today(),
    )

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if max_duration_value is not None:
        query = query.filter(Trek.duration_days <= max_duration_value)

    payload = {
        "treks": [
            serialize_open_trek(trek)
            for trek in query.order_by(Trek.start_date.asc()).all()
        ]
    }
    cached_ok = set_json(cache_key, payload)
    payload["cache"] = "miss" if cached_ok else "redis unavailable"
    return jsonify(payload), 200


@trekker_bp.get("/treks/<int:trek_id>")
@role_required("trekker")
def get_trek_details(trek_id):
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({"message": "Trek not found."}), 404

    return jsonify({"trek": serialize_open_trek(trek)}), 200


@trekker_bp.post("/bookings/<int:trek_id>")
@role_required("trekker")
def book_trek(trek_id):
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    trek = db.session.get(Trek, trek_id)
    if not trek:
        return jsonify({"message": "Trek not found."}), 404
    if trek.status != "Open":
        return jsonify({"message": "Only Open treks can be booked."}), 400
    if trek.start_date < date.today():
        return jsonify({"message": "This trek has already started."}), 400
    if trek.available_slots <= 0:
        return jsonify({"message": "No slot is available for this trek."}), 409

    existing_booking = Booking.query.filter_by(user_id=trekker.id, trek_id=trek.id).first()
    if existing_booking:
        if existing_booking.status == "Booked":
            return jsonify({"message": "You have already booked this trek."}), 409
        if existing_booking.status == "Completed":
            return jsonify({"message": "You have already completed this trek."}), 409
        if existing_booking.status == "Cancelled":
            existing_booking.status = "Booked"
            existing_booking.booking_date = datetime.now(timezone.utc)
            existing_booking.payment_status = "Not Required"
            trek.available_slots -= 1
            db.session.commit()
            clear_trek_cache()
            return jsonify(
                {
                    "message": "Trek booked again successfully.",
                    "booking": serialize_booking(existing_booking),
                }
            ), 200

    booking = Booking(
        user_id=trekker.id,
        trek_id=trek.id,
        status="Booked",
        payment_status="Not Required",
    )
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    clear_trek_cache()

    return jsonify(
        {
            "message": "Trek booked successfully.",
            "booking": serialize_booking(booking),
        }
    ), 201


@trekker_bp.get("/bookings")
@role_required("trekker")
def get_booking_history():
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    bookings = (
        Booking.query
        .filter_by(user_id=trekker.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )
    return jsonify({"bookings": [serialize_booking(item) for item in bookings]}), 200


@trekker_bp.put("/bookings/<int:booking_id>/cancel")
@role_required("trekker")
def cancel_booking(booking_id):
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    booking = db.session.get(Booking, booking_id)
    if not booking:
        return jsonify({"message": "Booking not found."}), 404
    if booking.user_id != trekker.id:
        return jsonify({"message": "You cannot cancel another Trekker's booking."}), 403
    if booking.status != "Booked":
        return jsonify({"message": "Only a Booked trek can be cancelled."}), 400
    if booking.trek.status in {"Ongoing", "Completed"}:
        return jsonify({"message": "An ongoing or completed trek cannot be cancelled."}), 400

    booking.status = "Cancelled"
    if booking.trek.available_slots < booking.trek.total_slots:
        booking.trek.available_slots += 1
    db.session.commit()
    clear_trek_cache()

    return jsonify(
        {
            "message": "Booking cancelled successfully.",
            "booking": serialize_booking(booking),
        }
    ), 200


@trekker_bp.put("/profile")
@role_required("trekker")
def update_profile():
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    data = request.get_json(silent=True) or {}
    name = str(data.get("name", trekker.name)).strip()
    contact = normalize_contact(data.get("contact", trekker.contact))

    if not name:
        return jsonify({"message": "Name is required."}), 400
    if contact is None:
        return jsonify(
            {"message": "Please enter a valid phone number containing 7 to 15 digits."}
        ), 400

    trekker.name = name
    trekker.contact = contact
    db.session.commit()
    return jsonify({"message": "Profile updated successfully.", "user": trekker.to_dict()}), 200


@trekker_bp.get("/notifications")
@role_required("trekker")
def get_notifications():
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    notifications = (
        Notification.query
        .filter_by(user_id=trekker.id)
        .order_by(Notification.id.desc())
        .limit(50)
        .all()
    )
    return jsonify({"notifications": [item.to_dict() for item in notifications]}), 200


@trekker_bp.put("/notifications/<int:notification_id>/read")
@role_required("trekker")
def mark_notification_read(notification_id):
    trekker = get_current_trekker()
    notification = db.session.get(Notification, notification_id)

    if not trekker or not notification or notification.user_id != trekker.id:
        return jsonify({"message": "Notification not found."}), 404

    notification.is_read = True
    db.session.commit()
    return jsonify({"message": "Notification marked as read."}), 200


@trekker_bp.post("/exports/bookings")
@role_required("trekker")
def request_booking_export():
    """User-triggered asynchronous CSV export using Celery + Redis."""
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    job = ExportJob(user_id=trekker.id, status="Queued")
    db.session.add(job)
    db.session.commit()

    try:
        result = _queue_task("tasks.export_booking_history", trekker.id, job.id)
        job.celery_task_id = result.id
        db.session.commit()
    except Exception as exc:
        job.status = "Failed"
        job.error_message = "Redis/Celery is not available."
        job.completed_at = datetime.now(timezone.utc)
        db.session.commit()
        return jsonify(
            {
                "message": (
                    "Unable to queue the export. Start Redis and the Celery worker, "
                    "then try again."
                ),
                "details": str(exc),
                "job": job.to_dict(),
            }
        ), 503

    return jsonify(
        {
            "message": "Booking-history export queued. You will be notified when it is ready.",
            "job": job.to_dict(),
        }
    ), 202


@trekker_bp.get("/exports")
@role_required("trekker")
def get_export_jobs():
    trekker = get_current_trekker()
    if not trekker:
        return jsonify({"message": "Invalid Trekker account."}), 403

    jobs = (
        ExportJob.query
        .filter_by(user_id=trekker.id)
        .order_by(ExportJob.id.desc())
        .limit(20)
        .all()
    )
    return jsonify({"jobs": [job.to_dict() for job in jobs]}), 200


@trekker_bp.get("/exports/<int:job_id>/download")
@role_required("trekker")
def download_export(job_id):
    trekker = get_current_trekker()
    job = db.session.get(ExportJob, job_id)

    if not trekker or not job or job.user_id != trekker.id:
        return jsonify({"message": "Export job not found."}), 404
    if job.status != "Completed" or not job.filename:
        return jsonify({"message": "This export is not ready yet."}), 409

    safe_name = Path(job.filename).name
    if safe_name != job.filename:
        return jsonify({"message": "Invalid export filename."}), 400

    export_dir = Path(current_app.config["EXPORT_DIR"])
    path = export_dir / safe_name
    if not path.exists():
        return jsonify({"message": "Export file not found."}), 404

    return send_from_directory(export_dir, safe_name, as_attachment=True)
