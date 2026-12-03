from datetime import datetime, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required
from sqlalchemy.exc import IntegrityError

from database import db
from models import User
from utils.activity import log_activity
from utils.validation import required_text, validate_email

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    try:
        name = required_text(data.get("name"), "name", 100)
        email = required_text(data.get("email"), "email", 255).lower()
        password = required_text(data.get("password"), "password", 128)
        if not validate_email(email):
            return jsonify(error="email must be valid"), 400
        if len(password) < 8:
            return jsonify(error="password must be at least 8 characters"), 400
        user = User(name=name, email=email, currency=(data.get("currency") or "USD").upper())
        if len(user.currency) != 3 or not user.currency.isalpha():
            return jsonify(error="currency must be a three-letter code"), 400
        user.set_password(password)
        user.role = "user"
        user.account_status = "active"
        db.session.add(user)
        db.session.flush()
        log_activity("registration", user.id)
        db.session.commit()
        return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.to_dict()), 201
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="email is already registered"), 409


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    user = User.query.filter_by(email=email).first()
    if not user or not isinstance(password, str) or not user.check_password(password):
        return jsonify(error="invalid email or password"), 401
    if user.account_status != "active":
        return jsonify(error="your account is inactive"), 403
    user.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
    user.last_active_at = user.last_login_at
    db.session.commit()
    log_activity("login", user.id)
    db.session.commit()
    return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.to_dict())


@bp.get("/profile")
@jwt_required()
def profile():
    from routes.common import current_user
    return jsonify(user=current_user().to_dict())


@bp.put("/profile")
@bp.patch("/profile")
@jwt_required()
def update_profile():
    from routes.common import current_user
    from utils.validation import required_text
    user = current_user()
    data = request.get_json(silent=True) or {}
    if "name" in data:
        try:
            user.name = required_text(data["name"], "name", 100)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
    db.session.commit()
    return jsonify(user=user.to_dict())


@bp.post("/logout")
@jwt_required()
def logout():
    return jsonify(message="logged out")
