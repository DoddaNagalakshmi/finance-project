# AI Personal Finance Analyzer

A full-stack personal finance application with JWT authentication, SQLite storage, rule/ML expense categorization, financial insights, monthly prediction, budgets, savings goals, reports, notifications, and a local intent-based finance assistant.

## Stack

- React 18, Vite, Recharts, Lucide React
- Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS
- SQLite
- Scikit-learn, Pandas, NumPy, Joblib
- ReportLab
- Pytest

## Features

- Secure registration, login, logout, profile management, and per-user data isolation
- Transaction CRUD, filtering, search, category prediction, and CSV export
- Real database-backed dashboard, charts, income/expense totals, and savings
- Category insights, anomaly detection, budget alerts, and saving suggestions
- Three-month minimum monthly-expense prediction with honest insufficient-data states
- Monthly budgets and savings goals
- Local answers for personal finance questions, plus optional OpenAI responses to general questions
- PDF and CSV reports and in-app notifications
- Responsive light/dark fintech interface

## Run locally

### Backend

```powershell
cd ai-personal-finance-analyzer\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed_data.py
python app.py
```

The API runs at `http://localhost:5000`.

Demo account:

- Email: `demo@finova.local`
- Password: `Finance123!`

### Frontend

```powershell
cd ai-personal-finance-analyzer\frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

To create a production frontend build:

```powershell
npm run build
```

Set `VITE_API_URL` in a frontend `.env` file if the backend is hosted elsewhere.

## API

Authentication: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET/PUT /api/auth/profile`

Transactions: `GET/POST /api/transactions`, `GET/PUT/DELETE /api/transactions/<id>`

Dashboard: `GET /api/dashboard/summary`, `GET /api/dashboard/charts`

AI: `POST /api/ai/categorize`, `GET /api/ai/insights`, `GET /api/ai/predictions`, `POST /api/ai/chat`

Budgets: `GET/POST /api/budgets`, `PUT/DELETE /api/budgets/<id>`

Savings: `GET/POST /api/savings`, `PUT/DELETE /api/savings/<id>`

Reports: `GET /api/reports/summary`, `GET /api/reports/export/csv`, `GET /api/reports/export/pdf`

Notifications: `GET /api/notifications`, `PUT /api/notifications/<id>/read`

Send protected requests with `Authorization: Bearer <access_token>`.

## OpenAI configuration and data privacy

The OpenAI API key is read only by Flask from `backend/.env`; it is never sent to or bundled in the React frontend. Copy `backend/.env.example` to `backend/.env`, add a newly generated API key, then restart Flask. The `.env` file is git-ignored.

```powershell
cd ai-personal-finance-analyzer\backend
Copy-Item .env.example .env
notepad .env
```

Only general questions that are not answered by the local finance intent handler are sent to OpenAI. The prompt does not include transaction records, balances, budgets, or savings goals. Personal finance calculations remain local against the authenticated user's database. Avoid entering sensitive account details in general prompts. If no key is configured, local chatbot features remain available.

The key pasted into chat should be revoked and replaced in the provider dashboard before use.

## AI implementation

Expense categorization starts with a rule baseline and then trains a TF-IDF/Logistic Regression classifier from the clearly labeled sample dataset in `backend/data/transactions.csv`. It is demonstration data, not real customer data. Predictions use a moving average over the latest three monthly totals and expose insufficient-data status when fewer than three months exist. Predictions are estimates, not guarantees.

The chatbot uses local intent handling for user-specific totals and an optional OpenAI backend call for general questions. Personal records are never included in the OpenAI request. It must not be considered a certified financial advisor.

## Tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
python -m pytest -q
```
