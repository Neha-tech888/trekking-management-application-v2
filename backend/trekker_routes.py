from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from decorators import role_required
from extensions import db
from models import Booking, Trek, User


trekker_bp = Blueprint(
    "trekker",
    __name__,
    url_prefix="/api/trekker",
)


def get_current_trekker():
    """
    Get the logged-in Trekker from the JWT token.
    """

    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None

    trekker = db.session.get(User, user_id)

    if not trekker:
        return None

    if trekker.role != "trekker":
        return None

    if not trekker.is_active:
        return None

    if trekker.is_blacklisted:
        return None

    return trekker


def serialize_open_trek(trek):
    """
    Convert an open Trek into JSON data.
    """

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
            trek.assigned_staff.name
            if trek.assigned_staff
            else "Not Assigned"
        ),
    }


def serialize_booking(booking):
    """
    Convert a Booking into JSON data with trek details.
    """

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
        "booking_date": (
            booking.booking_date.isoformat()
        ),
        "booking_status": booking.status,
        "payment_status": booking.payment_status,
    }


@trekker_bp.get("/dashboard")
@role_required("trekker")
def get_trekker_dashboard():
    """
    Return the Trekker profile and summary counts.
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": (
                    "This Trekker account cannot "
                    "access the system."
                )
            }
        ), 403

    available_treks = (
        Trek.query
        .filter_by(status="Open")
        .filter(Trek.available_slots > 0)
        .count()
    )

    booked_treks = (
        Booking.query
        .filter_by(
            user_id=trekker.id,
            status="Booked",
        )
        .count()
    )

    completed_treks = (
        Booking.query
        .filter_by(
            user_id=trekker.id,
            status="Completed",
        )
        .count()
    )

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
    """
    Search and filter only Open treks.

    Query examples:
    /api/trekker/treks?location=Nepal
    /api/trekker/treks?difficulty=Hard
    /api/trekker/treks?max_duration=10
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": "Invalid Trekker account."
            }
        ), 403

    location = str(
        request.args.get("location", "")
    ).strip()

    difficulty = str(
        request.args.get("difficulty", "")
    ).strip()

    max_duration = str(
        request.args.get("max_duration", "")
    ).strip()

    query = Trek.query.filter_by(status="Open")

    if location:
        query = query.filter(
            Trek.location.ilike(
                f"%{location}%"
            )
        )

    if difficulty:
        query = query.filter_by(
            difficulty=difficulty
        )

    if max_duration:
        try:
            max_duration_value = int(max_duration)
        except ValueError:
            return jsonify(
                {
                    "message": (
                        "Maximum duration must be "
                        "a whole number."
                    )
                }
            ), 400

        if max_duration_value <= 0:
            return jsonify(
                {
                    "message": (
                        "Maximum duration must be "
                        "greater than zero."
                    )
                }
            ), 400

        query = query.filter(
            Trek.duration_days <= max_duration_value
        )

    treks = (
        query
        .order_by(Trek.start_date.asc())
        .all()
    )

    return jsonify(
        {
            "treks": [
                serialize_open_trek(trek)
                for trek in treks
            ]
        }
    ), 200


@trekker_bp.post("/bookings/<int:trek_id>")
@role_required("trekker")
def book_trek(trek_id):
    """
    Book a trek only when it is Open and has
    available slots.
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": "Invalid Trekker account."
            }
        ), 403

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify(
            {
                "message": "Trek not found."
            }
        ), 404

    if trek.status != "Open":
        return jsonify(
            {
                "message": (
                    "Only Open treks can be booked."
                )
            }
        ), 400

    if trek.available_slots <= 0:
        return jsonify(
            {
                "message": (
                    "No slot is available for this trek."
                )
            }
        ), 409

    existing_booking = Booking.query.filter_by(
        user_id=trekker.id,
        trek_id=trek.id,
    ).first()

    if existing_booking:
        if existing_booking.status == "Booked":
            return jsonify(
                {
                    "message": (
                        "You have already booked "
                        "this trek."
                    )
                }
            ), 409

        if existing_booking.status == "Completed":
            return jsonify(
                {
                    "message": (
                        "You have already completed "
                        "this trek."
                    )
                }
            ), 409

        if existing_booking.status == "Cancelled":
            existing_booking.status = "Booked"

            existing_booking.booking_date = (
                datetime.now(timezone.utc)
            )

            existing_booking.payment_status = (
                "Not Required"
            )

            trek.available_slots -= 1

            db.session.commit()

            return jsonify(
                {
                    "message": (
                        "Trek booked again successfully."
                    ),
                    "booking": serialize_booking(
                        existing_booking
                    ),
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

    return jsonify(
        {
            "message": "Trek booked successfully.",
            "booking": serialize_booking(booking),
        }
    ), 201


@trekker_bp.get("/bookings")
@role_required("trekker")
def get_booking_history():
    """
    Return only the logged-in Trekker's
    complete booking history.
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": "Invalid Trekker account."
            }
        ), 403

    bookings = (
        Booking.query
        .filter_by(user_id=trekker.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )

    return jsonify(
        {
            "bookings": [
                serialize_booking(booking)
                for booking in bookings
            ]
        }
    ), 200


@trekker_bp.put("/bookings/<int:booking_id>/cancel")
@role_required("trekker")
def cancel_booking(booking_id):
    """
    Cancel only the logged-in Trekker's
    active booking.
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": "Invalid Trekker account."
            }
        ), 403

    booking = db.session.get(Booking, booking_id)

    if not booking:
        return jsonify(
            {
                "message": "Booking not found."
            }
        ), 404

    if booking.user_id != trekker.id:
        return jsonify(
            {
                "message": (
                    "You cannot cancel another "
                    "Trekker's booking."
                )
            }
        ), 403

    if booking.status != "Booked":
        return jsonify(
            {
                "message": (
                    "Only a Booked trek can be cancelled."
                )
            }
        ), 400

    if booking.trek.status in {
        "Ongoing",
        "Completed",
    }:
        return jsonify(
            {
                "message": (
                    "An ongoing or completed trek "
                    "cannot be cancelled."
                )
            }
        ), 400

    booking.status = "Cancelled"

    if (
        booking.trek.available_slots
        < booking.trek.total_slots
    ):
        booking.trek.available_slots += 1

    db.session.commit()

    return jsonify(
        {
            "message": (
                "Booking cancelled successfully."
            ),
            "booking": serialize_booking(booking),
        }
    ), 200


@trekker_bp.put("/profile")
@role_required("trekker")
def update_profile():
    """
    Update the Trekker's name and contact number.
    """

    trekker = get_current_trekker()

    if not trekker:
        return jsonify(
            {
                "message": "Invalid Trekker account."
            }
        ), 403

    data = request.get_json(silent=True) or {}

    name = str(
        data.get("name", "")
    ).strip()

    contact = str(
        data.get("contact", "")
    ).strip()

    if not name or not contact:
        return jsonify(
            {
                "message": (
                    "Name and contact are required."
                )
            }
        ), 400

    trekker.name = name
    trekker.contact = contact

    db.session.commit()

    return jsonify(
        {
            "message": (
                "Profile updated successfully."
            ),
            "user": trekker.to_dict(),
        }
    ), 200