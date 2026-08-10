from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    get_jwt_identity,
    jwt_required,
)

from extensions import db
from models import User, normalize_contact


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth",
)


@auth_bp.post("/register")
def register_trekker():
    """Register a new Trekker account."""

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    contact = normalize_contact(data.get("contact"))
    password = str(data.get("password", ""))

    if not name or not email or not data.get("contact") or not password:
        return jsonify(
            {
                "message": (
                    "Name, email, contact and password are required."
                )
            }
        ), 400

    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify(
            {
                "message": "Please enter a valid email address."
            }
        ), 400

    if contact is None:
        return jsonify(
            {
                "message": (
                    "Please enter a valid phone number containing "
                    "7 to 15 digits."
                )
            }
        ), 400

    if len(password) < 4:
        return jsonify(
            {
                "message": (
                    "Password must contain at least 4 characters."
                )
            }
        ), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify(
            {
                "message": "A user with this email already exists."
            }
        ), 409

    trekker = User(
        name=name,
        email=email,
        contact=contact,
        role="trekker",
        is_active=True,
        is_blacklisted=False,
    )

    # Password hashing is performed here through User.set_password().
    trekker.set_password(password)

    db.session.add(trekker)
    db.session.commit()

    return jsonify(
        {
            "message": "Trekker registration successful.",
            "user": trekker.to_dict(),
        }
    ), 201


@auth_bp.post("/login")
def login():
    """Login endpoint for Admin, Trek Staff and Trekker."""

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify(
            {
                "message": "Email and password are required."
            }
        ), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify(
            {
                "message": "Incorrect email or password."
            }
        ), 401

    if not user.is_active:
        return jsonify(
            {
                "message": "Your account is inactive."
            }
        ), 403

    if user.is_blacklisted:
        return jsonify(
            {
                "message": "Your account has been blacklisted."
            }
        ), 403

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
        },
    )

    return jsonify(
        {
            "message": "Login successful.",
            "access_token": access_token,
            "user": user.to_dict(),
        }
    ), 200


@auth_bp.get("/me")
@jwt_required()
def get_current_user():
    """Return the currently logged-in user."""

    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return jsonify(
            {
                "message": "Invalid user identity."
            }
        ), 401

    user = db.session.get(User, user_id)

    if not user:
        return jsonify(
            {
                "message": "User not found."
            }
        ), 404

    if not user.is_active or user.is_blacklisted:
        return jsonify(
            {
                "message": "This account cannot access the system."
            }
        ), 403

    return jsonify(
        {
            "user": user.to_dict(),
        }
    ), 200
