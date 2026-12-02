import csv
import os
import re


DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "transactions.csv")

RULES = {
    "groceries": "Groceries", "supermarket": "Groceries", "whole foods": "Groceries",
    "rent": "Housing", "mortgage": "Housing", "electric": "Utilities",
    "water": "Utilities", "internet": "Utilities", "phone": "Utilities",
    "uber": "Transport", "lyft": "Transport", "fuel": "Transport", "gas station": "Transport",
    "restaurant": "Dining", "coffee": "Dining", "cafe": "Dining", "pizza": "Dining",
    "salary": "Income", "payroll": "Income", "paycheck": "Income", "freelance": "Income",
    "pharmacy": "Health", "doctor": "Health", "clinic": "Health",
    "netflix": "Entertainment", "spotify": "Entertainment", "cinema": "Entertainment",
    "amazon": "Shopping", "clothing": "Shopping", "bookstore": "Shopping",
    "insurance": "Insurance", "tuition": "Education", "school": "Education",
}


def _training_data():
    texts, labels = [], []
    try:
        with open(DATA_PATH, newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                texts.append(row["description"])
                labels.append(row["category"])
    except (OSError, KeyError):
        pass
    return texts, labels


def categorize(description):
    text = re.sub(r"\s+", " ", str(description or "").strip().lower())
    if not text:
        return "Other", 0.0
    for token, category in RULES.items():
        if token in text:
            return category, 0.96
    texts, labels = _training_data()
    if len(set(labels)) > 1:
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            from sklearn.pipeline import make_pipeline

            model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=500))
            model.fit(texts, labels)
            probabilities = model.predict_proba([text])[0]
            index = probabilities.argmax()
            return str(model.classes_[index]), float(probabilities[index])
        except (ImportError, ValueError):
            pass
    return "Other", 0.25
