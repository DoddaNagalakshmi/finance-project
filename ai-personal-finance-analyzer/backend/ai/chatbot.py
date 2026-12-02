from datetime import date
import re


def is_general_education_question(message):
    text = str(message or "").strip().lower()
    education_cues = ("explain ", "define ", "what is ", "what are ",
                      "how does ", "how do ", "meaning of ")
    asks_about_user = re.search(r"\b(my|mine|our|i|me)\b", text)
    return any(cue in text for cue in education_cues) and not asks_about_user


def answer_intent(message, transactions, budgets, goals):
    text = str(message or "").strip().lower()
    if not text:
        return "Ask me about your spending, budgets, savings, or transactions."
    expenses = [t for t in transactions if t.type == "expense"]
    income = sum(float(t.amount) for t in transactions if t.type == "income")
    spend = sum(float(t.amount) for t in expenses)
    if any(word in text for word in ("spent", "spending", "expense")):
        category = next((b.category for b in budgets if b.category.lower() in text), None)
        chosen = [t for t in expenses if not category or t.category.lower() == category.lower()]
        total = sum(float(t.amount) for t in chosen)
        label = f" on {category}" if category else ""
        return f"You spent {total:.2f}{label} across {len(chosen)} transactions in your recorded data."
    if any(word in text for word in ("income", "earn", "salary")):
        return f"Your recorded income is {income:.2f}; recorded expenses are {spend:.2f}."
    if any(word in text for word in ("budget", "left", "remaining")):
        if not budgets:
            return "You have no budgets set up yet."
        summaries = []
        month = date.today().strftime("%Y-%m")
        for budget in budgets:
            if budget.month == month:
                used = sum(float(t.amount) for t in expenses if t.category == budget.category and t.date.strftime("%Y-%m") == month)
                summaries.append(f"{budget.category}: {max(0, float(budget.amount) - used):.2f} remaining")
        return "; ".join(summaries) if summaries else "No budgets are set for the current month."
    if any(word in text for word in ("goal", "saving", "save")):
        return ("; ".join(f"{g.name}: {float(g.current_amount):.2f} of {float(g.target_amount):.2f}"
                          for g in goals) or "You have no savings goals yet.")
    if "transaction" in text or "recent" in text:
        recent = sorted(transactions, key=lambda t: (t.date, t.id), reverse=True)[:5]
        return "; ".join(f"{t.date.isoformat()} {t.description}: {float(t.amount):.2f}" for t in recent) or "No transactions recorded yet."
    return None
