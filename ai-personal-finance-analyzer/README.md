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

## Admin panel

Open `http://localhost:5173/admin/login`. Create the initial administrator securely with environment variables:

```powershell
cd backend
$env:INITIAL_ADMIN_EMAIL="admin@example.com"
$env:INITIAL_ADMIN_NAME="System Administrator"
$env:INITIAL_ADMIN_PASSWORD="use-a-long-random-password"
.venv\Scripts\python.exe migrate_db.py
.venv\Scripts\python.exe create_admin.py
Remove-Item Env:INITIAL_ADMIN_PASSWORD
```

The password and secret values must not be committed. Administrator API routes under `/api/admin/*` require a valid JWT and the `admin` database role. Separate public and private analytics events are stored in the `activity_event` table; events contain only event metadata, never passwords or private transaction descriptions.

The admin panel includes overview, user management, website analytics, user activity, transaction and AI usage statistics, system health, and settings/audit controls.

## Database migration

Run the migration before starting the application after upgrading:

```powershell
cd backend
.venv\Scripts\python.exe migrate_db.py
```

For PostgreSQL, set `DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE` and configure SSL according to your provider. The migration script creates the new tables and adds missing existing-user columns. Review the database backup before migration.

## Backup and recovery

- SQLite: copy `backend/instance/finance.db` while the application is stopped, and retain dated copies off-host.
- PostgreSQL: use `pg_dump` for logical backups and restore with `pg_restore` or `psql`.
- Test restores periodically into a separate environment.

Example PostgreSQL backup:

```powershell
pg_dump "$env:DATABASE_URL" --format=custom --file=finance-backup.dump
pg_restore --clean --if-exists --dbname="$env:DATABASE_URL" finance-backup.dump
```

## Production deployment

Set all secrets through the hosting environment, not source files:

```text
SECRET_KEY=<long-random-secret>
JWT_SECRET_KEY=<different-long-random-secret>
JWT_ACCESS_TOKEN_EXPIRES_SECONDS=28800
DATABASE_URL=<postgresql-connection-string>
CORS_ORIGINS=https://your-frontend.example
OPENAI_API_KEY=<new-provider-secret>
INITIAL_ADMIN_EMAIL=<administrator-email>
INITIAL_ADMIN_PASSWORD=<long-random-password>
VITE_API_URL=https://api.your-domain.example
```

Run migrations and the initial administrator setup once, then build and serve the frontend:

```powershell
cd backend
.venv\Scripts\python.exe migrate_db.py
.venv\Scripts\python.exe create_admin.py

cd ..\frontend
npm run build
npm run preview -- --host 0.0.0.0
```

Use a production WSGI server such as Waitress or Gunicorn behind HTTPS. The existing Flask application is production-compatible after external PostgreSQL, CORS, secret, proxy, rate-limit, TLS, and backup configuration is applied. Gunicorn is commonly used on Linux:

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:8000 --workers 4 app:app
```

## Tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
python -m pytest -q
```
