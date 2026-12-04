# AI Personal Finance Analyzer

A full-stack personal finance application with JWT authentication, SQLite storage, rule/ML expense categorization, financial insights, monthly prediction, budgets, savings goals, reports, notifications, and a local intent-based finance assistant.

## Stack

- React 18, Vite, Recharts, Lucide React
- Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS
- SQLite for local development and tests; PostgreSQL for production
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
python migrate_db.py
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

In local development, set `VITE_API_URL` in `frontend/.env` only if you want to use a backend other than `http://localhost:5000`. Production builds use relative `/api/...` URLs.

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

## Database migration and Neon PostgreSQL

The backend uses `DATABASE_URL`. It normalizes Neon/Render `postgres://` and regular `postgresql://` URLs to the `psycopg` driver. If no URL is set, SQLite is used for local development. On Render or when `APP_ENV=production`, the app refuses to start without `DATABASE_URL`. PostgreSQL connections use SQLAlchemy's connection pre-ping and pool recycling.

Run the schema migration explicitly before starting a new or upgraded deployment:

```powershell
cd backend
.venv\Scripts\python.exe migrate_db.py
```

`migrate_db.py` creates missing tables and adds the existing `User` columns/indexes without dropping or recreating tables. The app does not run schema creation automatically when it starts. Tests continue using an isolated in-memory SQLite database and never use the production URL.

### Copy existing SQLite records to Neon (one-time)

Back up the SQLite file first and keep the original unchanged. The copy script only copies rows, requires an empty PostgreSQL target, refuses unknown non-empty SQLite tables, preserves primary keys, and advances PostgreSQL sequences. It never deletes SQLite data.

Run this from `backend` where the source SQLite file is available. `SOURCE_DATABASE_URL` defaults to `sqlite:///instance/finance.db`; set it explicitly if your existing file is elsewhere. Set `DATABASE_URL` to the Neon URL in the environment or your ignored local `.env` first.

```powershell
cd backend
$env:SOURCE_DATABASE_URL="sqlite:///instance/finance.db"
$env:DATABASE_URL="postgresql://<NEON_USER>:<NEON_PASSWORD>@<NEON_HOST>/<NEON_DATABASE>?sslmode=require"
.venv\Scripts\python.exe migrate_db.py
.venv\Scripts\python.exe migrate_sqlite_to_postgres.py
Remove-Item Env:SOURCE_DATABASE_URL
Remove-Item Env:DATABASE_URL
```

Use the connection string shown by Neon; never commit or paste it into source code. URL-encode special characters in the database password when required. For existing SQLite data stored on a Render persistent disk, first make a backup and run the transfer where that file can be read (for example, download a backup and transfer it from a secure local machine). Only create the initial admin account after the data copy if it should be created in Neon.

Verify database connectivity using:

```powershell
curl.exe https://<YOUR-RENDER-SERVICE>.onrender.com/api/health
```

Success returns `{"status":"ok","database":"connected"}`. A database failure returns HTTP 503; check Render logs and the `DATABASE_URL` host, credentials, and Neon SSL setting.

### Render backend and Neon setup

1. In Neon, copy the PostgreSQL connection string (pooled connection is appropriate for a web service) and ensure it includes `sslmode=require`.
2. In Render, open the existing backend Web Service → **Environment** and add `DATABASE_URL` with the Neon connection string. Also set `SECRET_KEY`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, and any optional AI secrets there. Keep values out of the repository.
3. If deploying from the repository root, configure the Render service **Root Directory** as `backend`, **Build Command** as `pip install -r requirements.txt`, and **Start Command** as `gunicorn app:app --workers 2 --threads 4 --timeout 120`. If Root Directory is left at the repository root, use `pip install -r backend/requirements.txt` and `gunicorn --chdir backend app:app --workers 2 --threads 4 --timeout 120`.
4. Run `python migrate_db.py` once against the Neon database before directing traffic to the new deployment. For existing SQLite records, complete the one-time transfer above. Do not run that transfer a second time against a populated target.
5. Set the Render health check path to `/api/health`. Confirm it reports `"database":"connected"` before switching the frontend over.

### Frontend hosting and public website URL

For Vercel deployment with a single public website origin, `frontend/vercel.json` forwards `/api/*` to the Render backend and rewrites other paths to `/index.html` for React Router. In Vercel, import the existing repository, set **Root Directory** to `frontend`, **Build Command** to `npm run build`, and **Output Directory** to `dist`. Do not set `VITE_API_URL` in Vercel; production frontend requests use the same-origin `/api/...` path and the Vercel rewrite proxies them to Render.

Set Render's `CORS_ORIGINS` to your exact Vercel frontend origin (for example `https://<YOUR-VERCEL-DOMAIN>`). After deployment, open the Vercel URL; browser API traffic remains on that origin while Vercel proxies it to Render.

The same deployment arrangement works with a custom domain attached to Vercel: the custom domain becomes the public website URL. Keep the Render backend URL in `frontend/vercel.json` as the proxy destination and update Render's `CORS_ORIGINS` to the custom frontend origin.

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
