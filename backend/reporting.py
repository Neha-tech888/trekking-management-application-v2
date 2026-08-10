import html
from calendar import month_name
from datetime import date, datetime

from sqlalchemy import func

from extensions import db
from models import Booking, Trek


def month_bounds(year, month):
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)
    return start, end


def build_monthly_summary(year, month):
    start_date, end_date = month_bounds(year, month)

    conducted_treks = (
        Trek.query
        .filter(
            Trek.status == "Completed",
            Trek.end_date >= start_date,
            Trek.end_date < end_date,
        )
        .count()
    )

    participated_users = (
        db.session.query(func.count(func.distinct(Booking.user_id)))
        .join(Trek, Booking.trek_id == Trek.id)
        .filter(
            Booking.status == "Completed",
            Trek.end_date >= start_date,
            Trek.end_date < end_date,
        )
        .scalar()
        or 0
    )

    booking_start = datetime(year, month, 1)
    if month == 12:
        booking_end = datetime(year + 1, 1, 1)
    else:
        booking_end = datetime(year, month + 1, 1)

    total_bookings = (
        Booking.query
        .filter(
            Booking.booking_date >= booking_start,
            Booking.booking_date < booking_end,
        )
        .count()
    )

    popular_rows = (
        db.session.query(
            Trek.id,
            Trek.name,
            func.count(Booking.id).label("booking_count"),
        )
        .join(Booking, Booking.trek_id == Trek.id)
        .filter(
            Booking.booking_date >= booking_start,
            Booking.booking_date < booking_end,
        )
        .group_by(Trek.id, Trek.name)
        .order_by(func.count(Booking.id).desc(), Trek.name.asc())
        .limit(5)
        .all()
    )

    return {
        "year": year,
        "month": month,
        "month_name": month_name[month],
        "conducted_treks": conducted_treks,
        "participated_users": participated_users,
        "total_bookings": total_bookings,
        "popular_treks": [
            {
                "trek_id": row.id,
                "trek_name": row.name,
                "booking_count": row.booking_count,
            }
            for row in popular_rows
        ],
    }


def monthly_report_html(summary):
    rows = "".join(
        "<tr>"
        f"<td>{html.escape(item['trek_name'])}</td>"
        f"<td>{item['booking_count']}</td>"
        "</tr>"
        for item in summary["popular_treks"]
    )

    if not rows:
        rows = '<tr><td colspan="2">No bookings recorded for this month.</td></tr>'

    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>TMA Monthly Activity Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 32px; color: #1f2937; }}
h1 {{ color: #198754; }}
.summary {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 20px 0; }}
.card {{ border: 1px solid #d1d5db; padding: 16px; min-width: 180px; border-radius: 8px; }}
table {{ border-collapse: collapse; width: 100%; max-width: 700px; }}
th, td {{ border: 1px solid #d1d5db; padding: 10px; text-align: left; }}
th {{ background: #f3f4f6; }}
</style>
</head>
<body>
<h1>Trekking Management Application - Monthly Activity Report</h1>
<p><strong>Reporting period:</strong> {summary['month_name']} {summary['year']}</p>
<div class="summary">
  <div class="card"><strong>Treks conducted</strong><br>{summary['conducted_treks']}</div>
  <div class="card"><strong>Users participated</strong><br>{summary['participated_users']}</div>
  <div class="card"><strong>Bookings created</strong><br>{summary['total_bookings']}</div>
</div>
<h2>Popular Treks</h2>
<table>
<thead><tr><th>Trek</th><th>Bookings</th></tr></thead>
<tbody>{rows}</tbody>
</table>
</body>
</html>"""
