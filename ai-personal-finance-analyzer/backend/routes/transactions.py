from datetime import date, datetime
from decimal import Decimal
import csv
from io import TextIOWrapper

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from ai.categorizer import categorize
from database import db
from models import Transaction
from routes.common import current_user
from utils.validation import parse_date, positive_amount, required_text
from utils.activity import log_activity

bp = Blueprint("transactions", __name__, url_prefix="/api/transactions")


def serialize(item):
    return item.to_dict()


def apply_data(item, data, partial=False):
    if "amount" in data:
        item.amount = positive_amount(data["amount"])
    elif not partial:
        raise ValueError("amount is required")
    if "type" in data or "transaction_type" in data:
        value = str(data.get("type", data.get("transaction_type"))).lower()
        if value not in ("income", "expense"):
            raise ValueError("type must be income or expense")
        item.type = value
        item.transaction_type = value
    elif not partial:
        item.type = "expense"
    if "description" in data:
        item.description = str(data["description"]).strip()[:255]
    elif not partial:
        raise ValueError("description is required")
    date_value = data.get("transaction_date", data.get("date"))
    if date_value:
        item.date = parse_date(date_value)
    elif not partial:
        item.date = date.today()
    if "category" in data and data["category"]:
        item.category = required_text(data["category"], "category", 60)
    elif not partial or "description" in data:
        item.category = categorize(item.description)[0]
    if "title" in data:
        item.title = str(data["title"]).strip()[:100]
    elif not partial and not item.title:
        item.title = item.description or item.category
    if "payment_method" in data:
        item.payment_method = str(data["payment_method"]).strip()[:50]


@bp.get("")
@jwt_required()
def list_transactions():
    user = current_user()
    query = Transaction.query.filter_by(user_id=user.id)
    kind = request.args.get("type")
    category = request.args.get("category")
    start = request.args.get("start_date")
    end = request.args.get("end_date")
    search = request.args.get("search", "").strip()
    try:
        if kind:
            if kind not in ("income", "expense"):
                return jsonify(error="type must be income or expense"), 400
            query = query.filter_by(type=kind)
        if category:
            query = query.filter_by(category=category)
        if start:
            query = query.filter(Transaction.date >= parse_date(start, "start_date"))
        if end:
            query = query.filter(Transaction.date <= parse_date(end, "end_date"))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    if search:
        query = query.filter(Transaction.description.ilike(f"%{search}%"))
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = min(max(request.args.get("per_page", 50, type=int), 1), 100)
    pagination = query.order_by(Transaction.date.desc(), Transaction.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False)
    return jsonify(transactions=[serialize(t) for t in pagination.items],
                   page=page, per_page=per_page, total=pagination.total,
                   pages=pagination.pages)


@bp.post("")
@jwt_required()
def create_transaction():
    data = request.get_json(silent=True) or {}
    item = Transaction(user_id=current_user().id, amount=Decimal("0.01"),
                       type="expense", category="Other", description="pending",
                       date=date.today())
    try:
        apply_data(item, data)
        db.session.add(item)
        log_activity("transaction_created", item.user_id,
                     {"type": item.type, "category": item.category})
        db.session.commit()
        return jsonify(transaction=serialize(item)), 201
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.get("/<int:transaction_id>")
@jwt_required()
def get_transaction(transaction_id):
    item = Transaction.query.filter_by(id=transaction_id, user_id=current_user().id).first()
    if not item:
        return jsonify(error="transaction not found"), 404
    return jsonify(transaction=serialize(item))


@bp.put("/<int:transaction_id>")
@bp.patch("/<int:transaction_id>")
@jwt_required()
def update_transaction(transaction_id):
    item = Transaction.query.filter_by(id=transaction_id, user_id=current_user().id).first()
    if not item:
        return jsonify(error="transaction not found"), 404
    try:
        apply_data(item, request.get_json(silent=True) or {}, partial=True)
        db.session.commit()
        return jsonify(transaction=serialize(item))
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.delete("/<int:transaction_id>")
@jwt_required()
def delete_transaction(transaction_id):
    item = Transaction.query.filter_by(id=transaction_id, user_id=current_user().id).first()
    if not item:
        return jsonify(error="transaction not found"), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify(message="transaction deleted")


@bp.post("/import")
@jwt_required()
def import_transactions():
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify(error="CSV file is required"), 400
    if not uploaded.filename.lower().endswith(".csv"):
        return jsonify(error="only CSV files are permitted"), 400
    uploaded.seek(0, 2)
    size = uploaded.tell()
    uploaded.seek(0)
    if size > 5 * 1024 * 1024:
        return jsonify(error="CSV file must be 5 MB or smaller"), 400
    user = current_user()
    try:
        stream = TextIOWrapper(uploaded.stream, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(stream)
        required = {"amount", "type", "category", "date"}
        if not reader.fieldnames or not required.issubset({name.strip() for name in reader.fieldnames}):
            return jsonify(error="CSV requires amount, type, category, and date columns"), 400
        created = 0
        for row in reader:
            amount = positive_amount(row.get("amount"))
            kind = str(row.get("type", "")).strip().lower()
            if kind not in ("income", "expense"):
                raise ValueError("transaction type must be income or expense")
            category = required_text(row.get("category"), "category", 60)
            item_date = parse_date(row.get("date"), "date")
            db.session.add(Transaction(
                user_id=user.id,
                amount=amount,
                type=kind,
                transaction_type=kind,
                title=str(row.get("title") or row.get("description") or category)[:100],
                description=str(row.get("description") or "")[:255],
                category=category,
                payment_method=str(row.get("payment_method") or "UPI")[:50],
                date=item_date,
            ))
            created += 1
        log_activity("expense_upload", user.id, {"source": "csv", "record_count": created})
        db.session.commit()
        return jsonify(imported=created), 201
    except (ValueError, csv.Error):
        db.session.rollback()
        return jsonify(error="invalid CSV data"), 400
