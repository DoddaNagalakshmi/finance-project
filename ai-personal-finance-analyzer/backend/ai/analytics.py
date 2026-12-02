from collections import defaultdict
from datetime import date, timedelta
from statistics import mean, pstdev


def transaction_insights(transactions):
    expenses = [t for t in transactions if t.type == "expense"]
    income = sum(float(t.amount) for t in transactions if t.type == "income")
    spend = sum(float(t.amount) for t in expenses)
    by_category = defaultdict(float)
    by_month = defaultdict(float)
    for item in expenses:
        by_category[item.category] += float(item.amount)
        by_month[item.date.strftime("%Y-%m")] += float(item.amount)
    top = sorted(by_category.items(), key=lambda pair: pair[1], reverse=True)
    return {
        "income": round(income, 2), "expenses": round(spend, 2),
        "net_savings": round(income - spend, 2),
        "savings_rate": round((income - spend) / income * 100, 1) if income else 0,
        "category_spending": [{"category": key, "amount": round(value, 2)} for key, value in top],
        "monthly_spending": [{"month": key, "amount": round(value, 2)} for key, value in sorted(by_month.items())],
        "tips": (["Your spending exceeded income in this period. Review discretionary expenses."]
                 if spend > income else ["Keep building your savings with a consistent monthly contribution."]),
    }


def detect_anomalies(transactions):
    expenses = [t for t in transactions if t.type == "expense"]
    grouped = defaultdict(list)
    for item in expenses:
        grouped[item.category].append(float(item.amount))
    anomalies = []
    for item in expenses:
        values = grouped[item.category]
        center = mean(values)
        deviation = pstdev(values)
        if len(values) >= 3 and deviation and float(item.amount) > center + 2.5 * deviation:
            anomalies.append({"transaction_id": item.id, "category": item.category,
                              "description": item.description, "amount": float(item.amount),
                              "date": item.date.isoformat(), "expected_max": round(center + 2.5 * deviation, 2)})
    return anomalies


def monthly_prediction(transactions, month=None):
    month = month or date.today().strftime("%Y-%m")
    expenses = [t for t in transactions if t.type == "expense"]
    amounts = defaultdict(float)
    for item in expenses:
        amounts[item.date.strftime("%Y-%m")] += float(item.amount)
    observed = sorted(amounts.items())[-3:]
    if len(observed) < 3:
        return {"month": month, "prediction": None, "confidence": None,
                "insufficient_data": True, "months_available": len(observed),
                "message": "At least three months with expenses are required for a monthly prediction."}
    values = [value for _, value in observed]
    return {"month": month, "prediction": round(mean(values), 2),
            "confidence": round(max(0, 1 - (pstdev(values) / mean(values) if mean(values) else 1)), 2),
            "insufficient_data": False, "based_on": [key for key, _ in observed]}
