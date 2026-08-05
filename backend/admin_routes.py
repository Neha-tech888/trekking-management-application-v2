from datetime import date

from flask import Blueprint, jsonify, request

from decorators import role_required
from extensions import db
from models import Booking, StaffProfile, Trek, User


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/api/admin",
)


ALLOWED_DIFFICULTIES = {
    "Easy",
    "Moderate",
    "Hard",
}


ALLOWED_TREK_STATUSES = {
    "Pending",
    "Approved",
    "Open",
    "Closed",
    "Ongoing",
    "Completed",
}


def serialize_staff(user):
    """
    Convert a staff User object into JSON-friendly data.
    """

    profile = user.staff_profile

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "contact": user.contact,
        "is_active": user.is_active,
        "is_blacklisted": user.is_blacklisted,
        "experience_years": (
            profile.experience_years
            if profile
            else 0
        ),
        "specialization": (
            profile.specialization
            if profile
            else ""
        ),
        "bio": (
            profile.bio
            if profile
            else ""
        ),
        "assigned_trek_count": len(user.assigned_treks),
    }


def serialize_trek(trek):
    """
    Convert a Trek object into JSON-friendly data.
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
        "start_date": (
            trek.start_date.isoformat()
            if trek.start_date
            else None
        ),
        "end_date": (
            trek.end_date.isoformat()
            if trek.end_date
            else None
        ),
        "status": trek.status,
        "assigned_staff_id": trek.assigned_staff_id,
        "assigned_staff_name": (
            trek.assigned_staff.name
            if trek.assigned_staff
            else None
        ),
    }


def parse_date(date_value, field_name):
    """
    Convert YYYY-MM-DD text into a Python date.
    """

    try:
        return date.fromisoformat(date_value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format."
        )


def get_valid_staff(staff_id):
    """
    Return a valid active staff member or None.
    """

    if staff_id in (None, ""):
        return None

    try:
        staff_id = int(staff_id)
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


@admin_bp.get("/dashboard")
@role_required("admin")
def get_admin_dashboard():
    """
    Return Admin dashboard statistics.
    """

    total_trekkers = User.query.filter_by(
        role="trekker"
    ).count()

    total_staff = User.query.filter_by(
        role="staff"
    ).count()

    total_treks = Trek.query.count()
    total_bookings = Booking.query.count()

    recent_bookings = (
        Booking.query
        .order_by(Booking.booking_date.desc())
        .limit(5)
        .all()
    )

    recent_booking_data = []

    for booking in recent_bookings:
        recent_booking_data.append(
            {
                "id": booking.id,
                "trekker_name": booking.user.name,
                "trek_name": booking.trek.name,
                "booking_date": (
                    booking.booking_date.isoformat()
                ),
                "status": booking.status,
            }
        )

    return jsonify(
        {
            "statistics": {
                "total_trekkers": total_trekkers,
                "total_staff": total_staff,
                "total_treks": total_treks,
                "total_bookings": total_bookings,
            },
            "recent_bookings": recent_booking_data,
        }
    ), 200


@admin_bp.get("/staff")
@role_required("admin")
def get_all_staff():
    """
    Return all Trek Staff accounts.
    """

    staff_members = (
        User.query
        .filter_by(role="staff")
        .order_by(User.id.desc())
        .all()
    )

    return jsonify(
        {
            "staff": [
                serialize_staff(staff)
                for staff in staff_members
            ]
        }
    ), 200


@admin_bp.post("/staff")
@role_required("admin")
def create_staff():
    """
    Create a new Trek Staff account.
    Staff cannot register themselves.
    """

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    contact = str(data.get("contact", "")).strip()
    password = str(data.get("password", ""))
    specialization = str(
        data.get("specialization", "")
    ).strip()

    bio = str(data.get("bio", "")).strip()

    if not name or not email or not contact or not password:
        return jsonify(
            {
                "message": (
                    "Name, email, contact and password "
                    "are required."
                )
            }
        ), 400

    if "@" not in email:
        return jsonify(
            {
                "message": "Please enter a valid email."
            }
        ), 400

    if len(password) < 4:
        return jsonify(
            {
                "message": (
                    "Password must contain at least "
                    "4 characters."
                )
            }
        ), 400

    existing_user = User.query.filter_by(
        email=email
    ).first()

    if existing_user:
        return jsonify(
            {
                "message": (
                    "A user with this email already exists."
                )
            }
        ), 409

    try:
        experience_years = int(
            data.get("experience_years", 0)
        )
    except (TypeError, ValueError):
        return jsonify(
            {
                "message": (
                    "Experience must be a whole number."
                )
            }
        ), 400

    if experience_years < 0:
        return jsonify(
            {
                "message": (
                    "Experience cannot be negative."
                )
            }
        ), 400

    staff_user = User(
        name=name,
        email=email,
        contact=contact,
        role="staff",
        is_active=True,
        is_blacklisted=False,
    )

    staff_user.set_password(password)

    staff_profile = StaffProfile(
        user=staff_user,
        experience_years=experience_years,
        specialization=specialization,
        bio=bio,
    )

    db.session.add(staff_user)
    db.session.add(staff_profile)
    db.session.commit()

    return jsonify(
        {
            "message": (
                "Trek Staff created successfully."
            ),
            "staff": serialize_staff(staff_user),
        }
    ), 201


@admin_bp.get("/treks")
@role_required("admin")
def get_all_treks():
    """
    Return all trekking routes.
    """

    treks = (
        Trek.query
        .order_by(Trek.start_date.asc())
        .all()
    )

    return jsonify(
        {
            "treks": [
                serialize_trek(trek)
                for trek in treks
            ]
        }
    ), 200


@admin_bp.post("/treks")
@role_required("admin")
def create_trek():
    """
    Create a new trek.
    """

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    location = str(
        data.get("location", "")
    ).strip()

    difficulty = str(
        data.get("difficulty", "")
    ).strip()

    description = str(
        data.get("description", "")
    ).strip()

    status = str(
        data.get("status", "Pending")
    ).strip()

    if not name or not location or not difficulty:
        return jsonify(
            {
                "message": (
                    "Trek name, location and difficulty "
                    "are required."
                )
            }
        ), 400

    if difficulty not in ALLOWED_DIFFICULTIES:
        return jsonify(
            {
                "message": (
                    "Difficulty must be Easy, "
                    "Moderate or Hard."
                )
            }
        ), 400

    if status not in ALLOWED_TREK_STATUSES:
        return jsonify(
            {
                "message": "Invalid trek status."
            }
        ), 400

    try:
        duration_days = int(
            data.get("duration_days")
        )

        total_slots = int(
            data.get("total_slots")
        )
    except (TypeError, ValueError):
        return jsonify(
            {
                "message": (
                    "Duration and total slots must "
                    "be whole numbers."
                )
            }
        ), 400

    if duration_days <= 0 or total_slots <= 0:
        return jsonify(
            {
                "message": (
                    "Duration and total slots must "
                    "be greater than zero."
                )
            }
        ), 400

    try:
        start_date = parse_date(
            data.get("start_date"),
            "Start date",
        )

        end_date = parse_date(
            data.get("end_date"),
            "End date",
        )
    except ValueError as error:
        return jsonify(
            {
                "message": str(error)
            }
        ), 400

    if end_date < start_date:
        return jsonify(
            {
                "message": (
                    "End date cannot be before start date."
                )
            }
        ), 400

    assigned_staff_id = data.get(
        "assigned_staff_id"
    )

    assigned_staff = None

    if assigned_staff_id not in (None, ""):
        assigned_staff = get_valid_staff(
            assigned_staff_id
        )

        if not assigned_staff:
            return jsonify(
                {
                    "message": (
                        "The selected Trek Staff "
                        "is not valid."
                    )
                }
            ), 400

    trek = Trek(
        name=name,
        location=location,
        difficulty=difficulty,
        description=description,
        duration_days=duration_days,
        total_slots=total_slots,
        available_slots=total_slots,
        start_date=start_date,
        end_date=end_date,
        status=status,
        assigned_staff_id=(
            assigned_staff.id
            if assigned_staff
            else None
        ),
    )

    db.session.add(trek)
    db.session.commit()

    return jsonify(
        {
            "message": "Trek created successfully.",
            "trek": serialize_trek(trek),
        }
    ), 201


@admin_bp.put("/treks/<int:trek_id>")
@role_required("admin")
def update_trek(trek_id):
    """
    Update an existing trek.
    """

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify(
            {
                "message": "Trek not found."
            }
        ), 404

    data = request.get_json(silent=True) or {}

    name = str(
        data.get("name", trek.name)
    ).strip()

    location = str(
        data.get("location", trek.location)
    ).strip()

    difficulty = str(
        data.get(
            "difficulty",
            trek.difficulty,
        )
    ).strip()

    description = str(
        data.get(
            "description",
            trek.description or "",
        )
    ).strip()

    status = str(
        data.get("status", trek.status)
    ).strip()

    if not name or not location:
        return jsonify(
            {
                "message": (
                    "Trek name and location are required."
                )
            }
        ), 400

    if difficulty not in ALLOWED_DIFFICULTIES:
        return jsonify(
            {
                "message": "Invalid difficulty."
            }
        ), 400

    if status not in ALLOWED_TREK_STATUSES:
        return jsonify(
            {
                "message": "Invalid trek status."
            }
        ), 400

    try:
        duration_days = int(
            data.get(
                "duration_days",
                trek.duration_days,
            )
        )

        total_slots = int(
            data.get(
                "total_slots",
                trek.total_slots,
            )
        )
    except (TypeError, ValueError):
        return jsonify(
            {
                "message": (
                    "Duration and total slots must "
                    "be whole numbers."
                )
            }
        ), 400

    if duration_days <= 0 or total_slots <= 0:
        return jsonify(
            {
                "message": (
                    "Duration and total slots must "
                    "be greater than zero."
                )
            }
        ), 400

    active_booking_count = (
        Booking.query
        .filter_by(
            trek_id=trek.id,
            status="Booked",
        )
        .count()
    )

    if total_slots < active_booking_count:
        return jsonify(
            {
                "message": (
                    "Total slots cannot be lower than "
                    "the existing number of bookings."
                )
            }
        ), 400

    try:
        start_date = parse_date(
            data.get(
                "start_date",
                trek.start_date.isoformat(),
            ),
            "Start date",
        )

        end_date = parse_date(
            data.get(
                "end_date",
                trek.end_date.isoformat(),
            ),
            "End date",
        )
    except ValueError as error:
        return jsonify(
            {
                "message": str(error)
            }
        ), 400

    if end_date < start_date:
        return jsonify(
            {
                "message": (
                    "End date cannot be before start date."
                )
            }
        ), 400

    if "assigned_staff_id" in data:
        assigned_staff_id = data.get(
            "assigned_staff_id"
        )

        if assigned_staff_id in (None, ""):
            trek.assigned_staff_id = None
        else:
            assigned_staff = get_valid_staff(
                assigned_staff_id
            )

            if not assigned_staff:
                return jsonify(
                    {
                        "message": (
                            "The selected Trek Staff "
                            "is not valid."
                        )
                    }
                ), 400

            trek.assigned_staff_id = (
                assigned_staff.id
            )

    trek.name = name
    trek.location = location
    trek.difficulty = difficulty
    trek.description = description
    trek.duration_days = duration_days
    trek.total_slots = total_slots

    trek.available_slots = (
        total_slots - active_booking_count
    )

    trek.start_date = start_date
    trek.end_date = end_date
    trek.status = status

    db.session.commit()

    return jsonify(
        {
            "message": "Trek updated successfully.",
            "trek": serialize_trek(trek),
        }
    ), 200


@admin_bp.delete("/treks/<int:trek_id>")
@role_required("admin")
def delete_trek(trek_id):
    """
    Delete a trek only when it has no booking history.
    """

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify(
            {
                "message": "Trek not found."
            }
        ), 404

    existing_booking = Booking.query.filter_by(
        trek_id=trek.id
    ).first()

    if existing_booking:
        return jsonify(
            {
                "message": (
                    "This trek cannot be deleted because "
                    "booking history already exists."
                )
            }
        ), 409

    db.session.delete(trek)
    db.session.commit()

    return jsonify(
        {
            "message": "Trek deleted successfully."
        }
    ), 200