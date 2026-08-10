import csv
import html
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from celery import shared_task
from flask import current_app

from email_utils import send_html_email
from extensions import db
from models import Booking, ExportJob, Notification, Trek, User
from reporting import build_monthly_summary, monthly_report_html


def _previous_month(today=None):
    today = today or date.today()
    first_this_month = today.replace(day=1)
    previous_day = first_this_month - timedelta(days=1)
    return previous_day.year, previous_day.month


@shared_task(name="tasks.export_booking_history")
def export_booking_history(user_id, export_job_id):
    """Generate a Trekker's booking-history CSV asynchronously."""
    job = db.session.get(ExportJob, export_job_id)
    user = db.session.get(User, user_id)

    if not job or not user:
        return {"status": "Failed", "message": "User or export job not found."}

    try:
        job.status = "Processing"
        db.session.commit()

        export_dir = Path(current_app.config["EXPORT_DIR"])
        export_dir.mkdir(parents=True, exist_ok=True)
        filename = f"booking_history_user_{user.id}_job_{job.id}.csv"
        path = export_dir / filename

        bookings = (
            Booking.query
            .filter_by(user_id=user.id)
            .order_by(Booking.booking_date.desc())
            .all()
        )

        with path.open("w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(
                [
                    "User ID",
                    "Trek Name",
                    "Location",
                    "Booking Status",
                    "Booking Date",
                    "Start Date",
                    "End Date",
                ]
            )
            for booking in bookings:
                writer.writerow(
                    [
                        user.id,
                        booking.trek.name,
                        booking.trek.location,
                        booking.status,
                        booking.booking_date.isoformat(),
                        booking.trek.start_date.isoformat(),
                        booking.trek.end_date.isoformat(),
                    ]
                )

        job.status = "Completed"
        job.filename = filename
        job.completed_at = datetime.now(timezone.utc)
        db.session.add(
            Notification(
                user_id=user.id,
                message=(
                    "Your booking-history CSV export is ready. "
                    "Open My Bookings to download it."
                ),
            )
        )
        db.session.commit()

        return {"status": "Completed", "filename": filename}
    except Exception as exc:
        db.session.rollback()
        job = db.session.get(ExportJob, export_job_id)
        if job:
            job.status = "Failed"
            job.error_message = str(exc)[:255]
            job.completed_at = datetime.now(timezone.utc)
            db.session.commit()
        raise


@shared_task(name="tasks.daily_trek_reminders")
def daily_trek_reminders():
    """Send daily reminders for Booked treks starting within the next day."""
    today = date.today()
    reminder_until = today + timedelta(days=1)

    bookings = (
        Booking.query
        .join(Trek, Booking.trek_id == Trek.id)
        .filter(
            Booking.status == "Booked",
            Trek.start_date >= today,
            Trek.start_date <= reminder_until,
        )
        .all()
    )

    created = 0
    emails_sent = 0

    for booking in bookings:
        user = booking.user
        trek = booking.trek
        message = (
            f"Reminder: {trek.name} starts on {trek.start_date.isoformat()} "
            f"at {trek.location}. Please prepare your equipment and instructions."
        )

        db.session.add(Notification(user_id=user.id, message=message[:255]))
        created += 1

        html_body = (
            f"<h2>Upcoming Trek Reminder</h2>"
            f"<p>Hello {html.escape(user.name)},</p>"
            f"<p>Your trek <strong>{html.escape(trek.name)}</strong> starts on "
            f"<strong>{trek.start_date.isoformat()}</strong> at "
            f"{html.escape(trek.location)}.</p>"
            "<p>Please prepare your equipment and follow the trek instructions.</p>"
        )
        sent, _ = send_html_email(
            user.email,
            f"TMA Reminder - {trek.name}",
            html_body,
            message,
        )
        if sent:
            emails_sent += 1

    db.session.commit()
    return {"notifications_created": created, "emails_sent": emails_sent}


@shared_task(name="tasks.generate_monthly_report")
def generate_monthly_report(year, month):
    """Generate an HTML monthly report and email it to the Admin when configured."""
    summary = build_monthly_summary(int(year), int(month))
    report_html = monthly_report_html(summary)

    report_dir = Path(current_app.config["REPORT_DIR"])
    report_dir.mkdir(parents=True, exist_ok=True)
    filename = f"monthly_report_{summary['year']}_{summary['month']:02d}.html"
    path = report_dir / filename
    path.write_text(report_html, encoding="utf-8")

    admin = User.query.filter_by(role="admin").first()
    email_sent = False
    email_message = "Admin account not found."

    if admin:
        email_sent, email_message = send_html_email(
            admin.email,
            f"TMA Monthly Report - {summary['month_name']} {summary['year']}",
            report_html,
            (
                f"TMA monthly report for {summary['month_name']} "
                f"{summary['year']} has been generated."
            ),
        )
        db.session.add(
            Notification(
                user_id=admin.id,
                message=(
                    f"Monthly report for {summary['month_name']} "
                    f"{summary['year']} generated: {filename}"
                )[:255],
            )
        )
        db.session.commit()

    return {
        "status": "Completed",
        "filename": filename,
        "email_sent": email_sent,
        "email_message": email_message,
        "summary": summary,
    }


@shared_task(name="tasks.scheduled_monthly_report")
def scheduled_monthly_report():
    """Celery Beat entry: on day 1, generate the report for the previous month."""
    year, month = _previous_month()
    return generate_monthly_report(year, month)
