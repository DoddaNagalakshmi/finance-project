import csv
from datetime import date
from io import BytesIO, StringIO

from flask import Blueprint, jsonify, make_response, request, send_file
from flask_jwt_extended import jwt_required

from models import Transaction
from routes.common import current_user
from utils.validation import parse_date

bp = Blueprint("reports", __name__, url_prefix="/api/reports")


def report_transactions():
    query = Transaction.query.filter_by(user_id=current_user().id)
    try:
        if request.args.get("start_date"):
            query = query.filter(Transaction.date >= parse_date(request.args["start_date"], "start_date"))
        if request.args.get("end_date"):
            query = query.filter(Transaction.date <= parse_date(request.args["end_date"], "end_date"))
    except ValueError as exc:
        return None, (jsonify(error=str(exc)), 400)
    return query.order_by(Transaction.date.asc()).all(), None


@bp.get("")
@bp.get("/summary")
@jwt_required()
def summary():
    transactions, failure = report_transactions()
    if failure:
        return failure
    income = sum(float(t.amount) for t in transactions if t.type == "income")
    expenses = sum(float(t.amount) for t in transactions if t.type == "expense")
    return jsonify(from_date=request.args.get("start_date"), to_date=request.args.get("end_date"),
                   transaction_count=len(transactions), total_income=round(income, 2),
                   income=round(income, 2), total_expenses=round(expenses, 2),
                   expenses=round(expenses, 2), balance=round(income - expenses, 2),
                   net=round(income - expenses, 2),
                   insights=["No financial data was invented; totals come from your recorded transactions."]
                   if transactions else ["No transactions found for this reporting period."])


@bp.get("/csv")
@bp.get("/download/csv")
@bp.get("/export/csv")
@jwt_required()
def download_csv():
    transactions, failure = report_transactions()
    if failure:
        return failure
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "type", "category", "description", "amount"])
    for item in transactions:
        writer.writerow([item.date.isoformat(), item.type, item.category, item.description, f"{float(item.amount):.2f}"])
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = 'attachment; filename="finance-report.csv"'
    return response


@bp.get("/pdf")
@bp.get("/download/pdf")
@bp.get("/export/pdf")
@jwt_required()
def download_pdf():
    transactions, failure = report_transactions()
    if failure:
        return failure
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
    except ImportError:
        return jsonify(error="PDF export requires reportlab"), 503
    stream = BytesIO()
    doc = canvas.Canvas(stream, pagesize=letter)
    doc.setTitle("Personal Finance Report")
    doc.drawString(48, 750, "Personal Finance Report")
    y = 720
    doc.drawString(48, y, "Date             Type       Category        Description                         Amount")
    for item in transactions:
        y -= 18
        if y < 48:
            doc.showPage()
            y = 750
        line = f"{item.date.isoformat()}  {item.type:<8} {item.category[:14]:<14} {item.description[:36]:<36} {float(item.amount):.2f}"
        doc.drawString(48, y, line)
    doc.save()
    stream.seek(0)
    return send_file(stream, mimetype="application/pdf", as_attachment=True,
                     download_name="finance-report.pdf")
