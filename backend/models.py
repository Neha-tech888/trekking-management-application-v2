from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class User(db.Model):
    """
    One common user table is used for all three roles:
    admin, staff and trekker.
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    contact = db.Column(db.String(20), nullable=True)

    # Allowed values: admin, staff, trekker
    role = db.Column(db.String(20), nullable=False, default="trekker")

    is_active = db.Column(db.Boolean, nullable=False, default=True)
    is_blacklisted = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    staff_profile = db.relationship(
        "StaffProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    assigned_treks = db.relationship(
        "Trek",
        foreign_keys="Trek.assigned_staff_id",
        back_populates="assigned_staff",
    )

    bookings = db.relationship(
        "Booking",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        """Convert the plain password into a secure password hash."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check whether the entered password is correct."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Convert a User object into a JSON-friendly dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "contact": self.contact,
            "role": self.role,
            "is_active": self.is_active,
            "is_blacklisted": self.is_blacklisted,
        }


class StaffProfile(db.Model):
    """
    Extra information for a user whose role is staff.
    """

    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    experience_years = db.Column(db.Integer, nullable=False, default=0)
    specialization = db.Column(db.String(150), nullable=True)
    bio = db.Column(db.Text, nullable=True)

    user = db.relationship(
        "User",
        back_populates="staff_profile",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experience_years": self.experience_years,
            "specialization": self.specialization,
            "bio": self.bio,
        }


class Trek(db.Model):
    """
    Stores details of every trekking event.
    """

    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False)

    # Easy, Moderate or Hard
    difficulty = db.Column(db.String(20), nullable=False)

    description = db.Column(db.Text, nullable=True)
    duration_days = db.Column(db.Integer, nullable=False)

    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    # Pending, Approved, Open, Closed, Ongoing or Completed
    status = db.Column(db.String(20), nullable=False, default="Pending")

    assigned_staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True,
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    assigned_staff = db.relationship(
        "User",
        foreign_keys=[assigned_staff_id],
        back_populates="assigned_treks",
    )

    bookings = db.relationship(
        "Booking",
        back_populates="trek",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "difficulty": self.difficulty,
            "description": self.description,
            "duration_days": self.duration_days,
            "total_slots": self.total_slots,
            "available_slots": self.available_slots,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "status": self.status,
            "assigned_staff_id": self.assigned_staff_id,
        }


class Booking(db.Model):
    """
    Connects a trekker with a trek.
    """

    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False,
    )

    booking_date = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # Booked, Cancelled or Completed
    status = db.Column(db.String(20), nullable=False, default="Booked")

    # Pending, Paid or Not Required
    payment_status = db.Column(
        db.String(20),
        nullable=False,
        default="Not Required",
    )

    user = db.relationship(
        "User",
        back_populates="bookings",
    )

    trek = db.relationship(
        "Trek",
        back_populates="bookings",
    )

    # A user cannot have two separate booking records for the same trek.
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "trek_id",
            name="unique_user_trek_booking",
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "trek_id": self.trek_id,
            "booking_date": self.booking_date.isoformat(),
            "status": self.status,
            "payment_status": self.payment_status,
        }