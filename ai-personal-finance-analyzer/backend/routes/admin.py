from datetime import date, datetime, timedelta, timezone
import csv
import json
from io import StringIO
import os
import platform
from functools import wraps

from flask import Blueprint, jsonify, request, make_response, current_app
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from sqlalchemy import func, or_, text

from database import db
from models import (
    AdminAuditLog, ActivityEvent, SystemSetting, Transaction, User
)
from utils.activity import log_activity
from utils.validation import required_text, validate_email

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def current_admin():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user or user.role != "admin" or user.account_status != "active":
        return None
    return user


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def protected(*args, **kwargs):
        admin = current_admin()
        if not admin:
            return jsonify(error="administrator authorization required"), 403
        return fn(*args, **kwargs)
    return protected


def audit(admin, action, target_type=None, target_id=None, details=None):
    db.session.add(AdminAuditLog(
        admin_id=admin.id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=json.dumps(details, separators=(",", ":")) if details is not None else None,
    ))


@bp.post("/auth/login")
def admin_login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    user = User.query.filter_by(email=email).first()
    if not user or user.role != "admin" or not user.check_password(password):
        return jsonify(error="invalid administrator credentials"), 401
    if user.account_status != "active":
        return jsonify(error="administrator account is inactive"), 403
    user.last_login_at = utcnow()
    user.last_active_at = utcnow()
    db.session.commit()
    log_activity("admin_login", user.id)
    audit(user, "admin_login")
    db.session.commit()
    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": "admin", "token_type": "admin"},
    )
    return jsonify(access_token=token, user=user.to_dict())


@bp.post("/auth/logout")
@admin_required
def admin_logout():
    admin = current_admin()
    log_activity("admin_logout", admin.id)
    audit(admin, "admin_logout")
    db.session.commit()
    return jsonify(message="logged out")


@bp.get("/dashboard")
@admin_required
def dashboard():
    now = utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    total_users = User.query.filter_by(role="user").count()
    active_today = User.query.filter(User.last_active_at >= today).count()
    active_7 = User.query.filter(User.last_active_at >= today - timedelta(days=7)).count()
    active_30 = User.query.filter(User.last_active_at >= today - timedelta(days=30)).count()
    ai_requests = ActivityEvent.query.filter_by(event_type="ai_analysis_request").count()
    uploaded_files = ActivityEvent.query.filter(
        ActivityEvent.event_type.in_(["expense_upload", "file_upload"])
    ).count()
    return jsonify(
        cards={
            "total_registered_users": total_users,
            "active_users_today": active_today,
            "active_users_7_days": active_7,
            "active_users_30_days": active_30,
            "new_registrations_today": User.query.filter(User.created_at >= today).count(),
            "new_registrations_week": User.query.filter(User.created_at >= week_start).count(),
            "new_registrations_month": User.query.filter(User.created_at >= month_start).count(),
            "total_expense_transactions": Transaction.query.filter_by(type="expense").count(),
            "total_ai_analysis_requests": ai_requests,
            "total_uploaded_files": uploaded_files,
        },
        recent_admin_actions=[
            {
                "id": row.id,
                "action": row.action,
                "target_type": row.target_type,
                "target_id": row.target_id,
                "created_at": row.created_at.isoformat(),
            }
            for row in AdminAuditLog.query.order_by(AdminAuditLog.created_at.desc()).limit(8).all()
        ],
    )


@bp.get("/users")
@admin_required
def list_users():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    role = request.args.get("role", "").strip()
    start = request.args.get("start_date", "").strip()
    end = request.args.get("end_date", "").strip()
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 20, type=int), 1), 100)
    query = User.query.filter_by(role="user")
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(User.name.ilike(pattern), User.email.ilike(pattern)))
    if status in ("active", "inactive", "deactivated"):
        query = query.filter_by(account_status=status)
    if role in ("user", "admin"):
        query = query.filter_by(role=role)
    try:
        if start:
            query = query.filter(User.created_at >= datetime.strptime(start, "%Y-%m-%d"))
        if end:
            query = query.filter(User.created_at < datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1))
    except ValueError:
        return jsonify(error="date filters must use YYYY-MM-DD"), 400
    pagination = query.order_by(User.created_at.desc(), User.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return jsonify(
        users=[{
            "id": u.id, "name": u.name, "email": u.email, "role": u.role,
            "account_status": u.account_status, "created_at": u.created_at.isoformat(),
            "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
            "last_active_at": u.last_active_at.isoformat() if u.last_active_at else None,
        } for u in pagination.items],
        page=page, per_page=per_page, total=pagination.total, pages=pagination.pages,
    )


@bp.get("/users/<int:user_id>")
@admin_required
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify(error="user not found"), 404
    today = utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    events = ActivityEvent.query.filter_by(user_id=user.id)
    return jsonify(
        user={
            "id": user.id, "name": user.name, "email": user.email, "role": user.role,
            "account_status": user.account_status, "created_at": user.created_at.isoformat(),
            "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
            "last_active_at": user.last_active_at.isoformat() if user.last_active_at else None,
        },
        activity={
            "total_events": events.count(),
            "login_count": events.filter_by(event_type="login").count(),
            "ai_requests": events.filter_by(event_type="ai_analysis_request").count(),
            "active_today": bool(user.last_active_at and user.last_active_at >= today),
            "recent": [
                {"id": e.id, "event_type": e.event_type, "created_at": e.created_at.isoformat()}
                for e in events.order_by(ActivityEvent.created_at.desc()).limit(20).all()
            ],
        },
        transaction_count=Transaction.query.filter_by(user_id=user.id).count(),
    )


@bp.patch("/users/<int:user_id>/status")
@admin_required
def update_user_status(user_id):
    admin = current_admin()
    user = db.session.get(User, user_id)
    if not user:
        return jsonify(error="user not found"), 404
    data = request.get_json(silent=True) or {}
    status = data.get("account_status")
    role = data.get("role")
    if status not in (None, "active", "inactive", "deactivated"):
        return jsonify(error="invalid account status"), 400
    if role not in (None, "user", "admin"):
        return jsonify(error="invalid role"), 400
    if user.id == admin.id and role == "user":
        return jsonify(error="cannot remove your own administrator role"), 400
    if status:
        old_status = user.account_status
        user.account_status = status
        action = "account_activation" if status == "active" else "account_deactivation"
        audit(admin, action, "user", user.id, {"from": old_status, "to": status})
    if role:
        old_role = user.role
        user.role = role
        audit(admin, "user_role_change", "user", user.id, {"from": old_role, "to": role})
    db.session.commit()
    return jsonify(user={
        "id": user.id, "name": user.name, "email": user.email, "role": user.role,
        "account_status": user.account_status,
    })


def daily_counts(event_types, days=30):
    cutoff = utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
    rows = db.session.query(
        func.substr(ActivityEvent.created_at, 1, 10).label("day"),
        func.count(ActivityEvent.id)
    ).filter(
        ActivityEvent.event_type.in_(event_types),
        ActivityEvent.created_at >= cutoff,
    ).group_by(func.substr(ActivityEvent.created_at, 1, 10)).all()
    counts = {str(row.day): row[1] for row in rows}
    result = []
    for index in range(days):
        day = (cutoff + timedelta(days=index)).date()
        key = day.isoformat()
        result.append({"date": key, "count": counts.get(key, 0)})
    return result


@bp.get("/analytics/visitors")
@admin_required
def visitor_analytics():
    today = utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    site_events = ActivityEvent.query.filter_by(event_type="website_visit")
    return jsonify(
        total_visits=site_events.count(),
        registered_visitors=site_events.filter(ActivityEvent.user_id.isnot(None)).count(),
        anonymous_visitors=site_events.filter(ActivityEvent.user_id.is_(None)).count(),
        unique_sessions=site_events.with_entities(func.count(func.distinct(ActivityEvent.session_id))).scalar() or 0,
        active_sessions=ActivityEvent.query.filter(
            ActivityEvent.created_at >= today - timedelta(minutes=30),
            ActivityEvent.session_id.isnot(None),
        ).with_entities(func.count(func.distinct(ActivityEvent.session_id))).scalar() or 0,
        daily=daily_counts(["website_visit"], 30),
    )


@bp.get("/analytics/registrations")
@admin_required
def registration_analytics():
    now = utcnow()
    week = now - timedelta(days=7)
    month = now - timedelta(days=30)
    return jsonify(
        daily=daily_counts(["registration"], 30),
        weekly=User.query.filter(User.created_at >= week).count(),
        monthly=User.query.filter(User.created_at >= month).count(),
    )


@bp.get("/analytics/activity")
@admin_required
def activity_analytics():
    now = utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return jsonify(
        login_trend=daily_counts(["login", "admin_login"], 30),
        daily_active_users=[
            {"date": row.day, "users": row.users}
            for row in db.session.query(
                func.substr(ActivityEvent.created_at, 1, 10).label("day"),
                func.count(func.distinct(ActivityEvent.user_id)).label("users"),
            ).filter(
                ActivityEvent.created_at >= today - timedelta(days=29),
                ActivityEvent.user_id.isnot(None),
            ).group_by(func.substr(ActivityEvent.created_at, 1, 10)).all()
        ],
        active_users_today=User.query.filter(User.last_active_at >= today).count(),
    )


@bp.get("/analytics/features")
@admin_required
def feature_analytics():
    events = [
        ("dashboard_visit", "Dashboard"),
        ("ai_analysis_request", "AI Analysis"),
        ("expense_upload", "Expense Upload"),
        ("login", "Login"),
        ("registration", "Registration"),
        ("transaction_created", "Transaction Creation"),
    ]
    return jsonify(features=[
        {"name": label, "count": ActivityEvent.query.filter_by(event_type=event_type).count()}
        for event_type, label in events
    ])


@bp.get("/analytics/ai-usage")
@admin_required
def ai_usage():
    now = utcnow()
    return jsonify(
        total=ActivityEvent.query.filter_by(event_type="ai_analysis_request").count(),
        last_30_days=ActivityEvent.query.filter(
            ActivityEvent.event_type == "ai_analysis_request",
            ActivityEvent.created_at >= now - timedelta(days=30),
        ).count(),
        daily=daily_counts(["ai_analysis_request"], 30),
    )


@bp.get("/system/health")
@admin_required
def system_health():
    try:
        db.session.execute(text("SELECT 1"))
        database_status = "healthy"
    except Exception:
        current_app.logger.exception("Database health check failed")
        database_status = "unhealthy"
    return jsonify(
        status="healthy" if database_status == "healthy" else "degraded",
        database={"status": database_status},
        application={
            "service": "finance-backend",
            "python": platform.python_version(),
            "platform": platform.system(),
        },
        timestamp=utcnow().isoformat(),
    )


@bp.get("/export/users")
@admin_required
def export_users():
    admin = current_admin()
    users = User.query.filter_by(role="user").order_by(User.id.asc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "name", "email", "role", "account_status", "created_at", "last_login_at", "last_active_at"])
    for user in users:
        writer.writerow([
            user.id, user.name, user.email, user.role, user.account_status,
            user.created_at.isoformat(),
            user.last_login_at.isoformat() if user.last_login_at else "",
            user.last_active_at.isoformat() if user.last_active_at else "",
        ])
    audit(admin, "data_export", "users", None, {"format": "csv", "record_count": len(users)})
    db.session.commit()
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=permitted-user-accounts.csv"
    return response


@bp.get("/settings")
@admin_required
def get_settings():
    return jsonify(settings=[
        {"key": item.key, "value": item.value, "updated_at": item.updated_at.isoformat()}
        for item in SystemSetting.query.order_by(SystemSetting.key).all()
    ])


@bp.put("/settings")
@admin_required
def update_settings():
    admin = current_admin()
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or not data:
        return jsonify(error="settings object is required"), 400
    changed = {}
    for key, value in data.items():
        if not isinstance(key, str) or len(key) > 100:
            return jsonify(error="invalid setting key"), 400
        text = str(value)
        item = db.session.get(SystemSetting, key)
        if item:
            item.value = text
            item.updated_at = utcnow()
        else:
            db.session.add(SystemSetting(key=key, value=text, updated_at=utcnow()))
        changed[key] = text
    audit(admin, "admin_settings_change", "settings", None, {"keys": sorted(changed)})
    db.session.commit()
    return jsonify(message="settings updated")
