from extensions import db
from models import User


def create_default_admin():
    """
    Create one Admin programmatically.

    The function first checks whether an Admin already exists.
    Therefore, restarting the application will not create duplicate Admins.
    """

    existing_admin = User.query.filter_by(role="admin").first()

    if existing_admin:
        print("Default Admin already exists.")
        return

    admin = User(
        name="System Admin",
        email="admin@tma.com",
        contact="0000000000",
        role="admin",
        is_active=True,
        is_blacklisted=False,
    )

    admin.set_password("admin123")

    db.session.add(admin)
    db.session.commit()

    print("Default Admin created successfully.")
    print("Admin email: admin@tma.com")
    print("Admin password: admin123")