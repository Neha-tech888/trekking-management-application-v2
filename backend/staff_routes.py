from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity

from cache_utils import clear_trek_cache
from decorators import role_required
from extensions import db
from models import Booking, Trek, User


staff_bp = Blueprint(
    "staff",
    __name__,
    url_prefix="/api/staff",
)


STAFF_ALLOWED_STATUSES = {
    "Open",
    "Closed",
    "Ongoing",
    "Completed",
}


def get_current_staff():
    """
    Get the logged-in Trek Staff user from the JWT token.
    """

    try:
        staff_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None

    staff = db.session.get(User, staff_id)

    if not staff:
        return None

    if staff.role != "staff":
        return None

    if not staff.is_active:
        return None

    if staff.is_blacklisted:
        return None

    return staff


def count_registered_trekkers(trek_id):
    """
    Count active or completed participants for a trek.
    Cancelled bookings are not counted.
    """

    return (
        Booking.query
        .filter(
            Booking.trek_id == trek_id,
            Booking.status.in_(
                ["Booked", "Completed"]
            ),
        )
        .count()
    )


def serialize_staff_trek(trek):
    """
    Convert a Trek object into JSON data for Staff.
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
        "registered_count": (
            count_registered_trekkers(trek.id)
        ),
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat(),
        "status": trek.status,
    }


@staff_bp.get("/dashboard")
@role_required("staff")
def get_staff_dashboard():
    """
    Return statistics and assigned treks for the
    logged-in Trek Staff member.
    """

    staff = get_current_staff()

    if not staff:
        return jsonify(
            {
                "message": (
                    "This Staff account cannot access "
                    "the system."
                )
            }
        ), 403

    assigned_treks = (
        Trek.query
        .filter_by(assigned_staff_id=staff.id)
        .order_by(Trek.start_date.asc())
        .all()
    )

    total_registered = sum(
        count_registered_trekkers(trek.id)
        for trek in assigned_treks
    )

    open_treks = sum(
        1
        for trek in assigned_treks
        if trek.status == "Open"
    )

    completed_treks = sum(
        1
        for trek in assigned_treks
        if trek.status == "Completed"
    )

    return jsonify(
        {
            "staff": staff.to_dict(),
            "statistics": {
                "assigned_treks": len(assigned_treks),
                "open_treks": open_treks,
                "completed_treks": completed_treks,
                "registered_trekkers": total_registered,
            },
            "treks": [
                serialize_staff_trek(trek)
                for trek in assigned_treks
            ],
        }
    ), 200


@staff_bp.get("/treks")
@role_required("staff")
def get_assigned_treks():
    """
    Return only the treks assigned to the
    currently logged-in Staff member.
    """

    staff = get_current_staff()

    if not staff:
        return jsonify(
            {
                "message": "Invalid Staff account."
            }
        ), 403

    assigned_treks = (
        Trek.query
        .filter_by(assigned_staff_id=staff.id)
        .order_by(Trek.start_date.asc())
        .all()
    )

    return jsonify(
        {
            "treks": [
                serialize_staff_trek(trek)
                for trek in assigned_treks
            ]
        }
    ), 200


@staff_bp.put("/treks/<int:trek_id>")
@role_required("staff")
def update_assigned_trek(trek_id):
    """
    Allow Staff to update available slots and
    trek status only for their assigned trek.
    """

    staff = get_current_staff()

    if not staff:
        return jsonify(
            {
                "message": "Invalid Staff account."
            }
        ), 403

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify(
            {
                "message": "Trek not found."
            }
        ), 404

    if trek.assigned_staff_id != staff.id:
        return jsonify(
            {
                "message": (
                    "You can manage only the treks "
                    "assigned to you."
                )
            }
        ), 403

    data = request.get_json(silent=True) or {}

    active_booking_count = (
        Booking.query
        .filter_by(
            trek_id=trek.id,
            status="Booked",
        )
        .count()
    )

    maximum_available_slots = (
        trek.total_slots - active_booking_count
    )

    if "available_slots" in data:
        try:
            available_slots = int(
                data.get("available_slots")
            )
        except (TypeError, ValueError):
            return jsonify(
                {
                    "message": (
                        "Available slots must be "
                        "a whole number."
                    )
                }
            ), 400

        if available_slots < 0:
            return jsonify(
                {
                    "message": (
                        "Available slots cannot "
                        "be negative."
                    )
                }
            ), 400

        if available_slots > maximum_available_slots:
            return jsonify(
                {
                    "message": (
                        "Available slots cannot exceed "
                        "the remaining capacity."
                    )
                }
            ), 400

        trek.available_slots = available_slots

    if "status" in data:
        new_status = str(
            data.get("status", "")
        ).strip()

        if new_status not in STAFF_ALLOWED_STATUSES:
            return jsonify(
                {
                    "message": (
                        "Staff can use only Open, Closed, "
                        "Ongoing or Completed status."
                    )
                }
            ), 400

        trek.status = new_status

        if new_status == "Completed":
            active_bookings = (
                Booking.query
                .filter_by(
                    trek_id=trek.id,
                    status="Booked",
                )
                .all()
            )

            for booking in active_bookings:
                booking.status = "Completed"

            trek.available_slots = 0

    db.session.commit()
    clear_trek_cache()

    return jsonify(
        {
            "message": (
                "Trek information updated successfully."
            ),
            "trek": serialize_staff_trek(trek),
        }
    ), 200


@staff_bp.get("/treks/<int:trek_id>/participants")
@role_required("staff")
def get_trek_participants(trek_id):
    """
    Return participants only when the trek is
    assigned to the logged-in Staff member.
    """

    staff = get_current_staff()

    if not staff:
        return jsonify(
            {
                "message": "Invalid Staff account."
            }
        ), 403

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify(
            {
                "message": "Trek not found."
            }
        ), 404

    if trek.assigned_staff_id != staff.id:
        return jsonify(
            {
                "message": (
                    "You cannot view participants "
                    "of another Staff member's trek."
                )
            }
        ), 403

    bookings = (
        Booking.query
        .filter_by(trek_id=trek.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )

    participants = []

    for booking in bookings:
        participants.append(
            {
                "booking_id": booking.id,
                "user_id": booking.user.id,
                "name": booking.user.name,
                "email": booking.user.email,
                "contact": booking.user.contact,
                "booking_date": (
                    booking.booking_date.isoformat()
                ),
                "booking_status": booking.status,
                "payment_status": (
                    booking.payment_status
                ),
            }
        )

    return jsonify(
        {
            "trek": serialize_staff_trek(trek),
            "participants": participants,
        }
    ), 200