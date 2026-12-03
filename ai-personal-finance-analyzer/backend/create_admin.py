import os
from app import create_app
from database import db
from models import User


def create_initial_admin():
    email = os.getenv("INITIAL_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("INITIAL_ADMIN_PASSWORD", "")
    name = os.getenv("INITIAL_ADMIN_NAME", "System Administrator").strip()
    if not email or not password:
        raise RuntimeError(
            "Set INITIAL_ADMIN_EMAIL and INITIAL_ADMIN_PASSWORD before running this command."
        )
    if len(password) < 12:
        raise RuntimeError("INITIAL_ADMIN_PASSWORD must be at least 12 characters.")
    app = create_app()
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(email=email).first()
        if admin:
            admin.role = "admin"
            admin.account_status = "active"
            admin.set_password(password)
        else:
            admin = User(
                name=name,
                email=email,
                role="admin",
                account_status="active",
                currency="USD",
            )
            admin.set_password(password)
            db.session.add(admin)
        db.session.commit()
        print("Initial administrator account is ready. The password was not printed.")


if __name__ == "__main__":
    create_initial_admin()
