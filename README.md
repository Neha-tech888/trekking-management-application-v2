# Trekking Management Application - V2 (TMA-V2)

TMA-V2 is a role-based trekking management web application built for Modern Application Development II. It replaces spreadsheet/manual coordination with a Vue frontend, Flask REST API, SQLite database, Redis caching, and Celery background jobs.

## Core roles

### Admin
- Pre-created programmatically; there is no Admin registration.
- Dashboard with total treks, Trekkers, staff and bookings.
- Create, update and remove treks.
- Create Trek Staff and assign staff to treks.
- Search users, staff and treks by ID/name and relevant text fields.
- Block/unblock and blacklist/unblacklist non-Admin accounts.
- View all bookings and historical records.
- View charts, monthly analytics and background-job status.
- Generate/download Admin CSV files.

### Trek Staff
- Login only after Admin creates the account.
- View only assigned treks.
- View registered Trekker count and participant details.
- Update available slots and trek status (Open, Closed, Ongoing, Completed).
- Only assigned staff can manage a trek.
- Completing a trek marks active participant bookings as Completed.

### Trekker
- Self-register and login.
- Update profile with frontend and backend validation.
- View/search/filter future Open treks by location, difficulty and duration.
- Book only Open treks with free slots.
- Duplicate booking and overbooking checks.
- Cancel eligible bookings and view full booking history.
- Receive in-app notifications.
- Trigger booking-history CSV export asynchronously through Celery and Redis.

## Core background jobs and Redis

### Redis caching
`GET /api/trekker/treks` stores frequently requested trek-list responses in Redis database 1 with a default 60-second expiry. Cache keys are invalidated when trek availability/status changes.

### Celery + Redis jobs
Redis database 0 is the Celery broker and Redis database 2 is the Celery result backend.

Celery Beat schedules:
- Daily upcoming-trek reminders at 09:00.
- Monthly Admin activity report at 08:00 on the first day of each month.

The monthly report includes treks conducted, unique participating users, total bookings and popular treks. It is generated as HTML and can be emailed to the Admin when SMTP credentials are configured.

The Trekker booking-history export is user-triggered, runs in the Celery worker, creates a CSV, updates an export-job record, and creates an in-app notification when complete.

## Technology stack

- Backend: Flask REST API, Flask-SQLAlchemy, Flask-JWT-Extended
- Frontend: Vue 3, Vue Router, Axios, Bootstrap 5
- Database: SQLite
- Background jobs: Celery
- Cache / broker / result backend: Redis
- Charts: Chart.js

## Project structure

```text
TMA-V2/
├── backend/
│   ├── app.py
│   ├── models.py
│   ├── auth_routes.py
│   ├── admin_routes.py
│   ├── staff_routes.py
│   ├── trekker_routes.py
│   ├── report_routes.py
│   ├── export_routes.py
│   ├── tasks.py
│   ├── celery_app.py
│   ├── celery_worker.py
│   ├── cache_utils.py
│   ├── reporting.py
│   ├── email_utils.py
│   ├── seed.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── views/
│       ├── components/
│       ├── router/
│       └── services/
├── api.yaml
└── README.md
```

## First-time setup

### 1. Backend packages

Open PowerShell inside `TMA-V2`:

```powershell
cd backend
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If your included `venv` already works, you do not need to recreate it.

### 2. Frontend packages

Open another terminal:

```powershell
cd frontend
npm install
```

### 3. Redis

Full core mode requires a Redis server at `127.0.0.1:6379`.

If Docker Desktop is already installed, the easiest command is:

```powershell
docker run --name tma-redis -p 6379:6379 -d redis:7-alpine
```

On later runs:

```powershell
docker start tma-redis
```

If you already use Redis through WSL, start that Redis service instead. The Flask app can still open without Redis, but caching and Celery jobs cannot be demonstrated until Redis is running.

## Run the complete project in full core mode

Use separate terminals.

### Terminal 1 - Flask API

```powershell
cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
python app.py
```

### Terminal 2 - Celery worker

```powershell
cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
celery -A celery_worker.celery worker --loglevel=info --pool=solo
```

`--pool=solo` is important on Windows.

### Terminal 3 - Celery Beat scheduler

```powershell
cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
celery -A celery_worker.celery beat --loglevel=info
```

### Terminal 4 - Vue frontend

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`.

## Verify full core mode before recording

1. Open `http://127.0.0.1:5000/api/health`.
2. `redis_cache` should say `connected`.
3. Login as Admin and open **Reports & Jobs**.
4. Redis Cache and Redis Broker should both show **Connected / Ready**.
5. Click **Generate HTML Report** and confirm the Celery worker receives a task.
6. Login as a Trekker, open **My Bookings**, click **Export Booking History CSV**, wait for `Completed`, then download it.
7. Open **Notifications** and confirm the export-ready alert appears.

## Programmatic Admin

The Admin is created by `seed.py` only when no Admin exists:

- Email: `admin@tma.com`
- Password: `admin123`

Change demo credentials after evaluation if the application is ever deployed beyond local coursework.

## Optional real email delivery

The jobs always create in-app notifications. To also send real email, set SMTP environment variables before starting Flask/worker/beat. Example for Gmail:

```powershell
$env:MAIL_SUPPRESS_SEND="0"
$env:MAIL_USERNAME="your-email@gmail.com"
$env:MAIL_PASSWORD="your-app-password"
$env:MAIL_DEFAULT_SENDER="your-email@gmail.com"
```

Use an app password, never your normal email password, and never commit credentials to Git.

## API definition

`api.yaml` documents the main REST endpoints and JWT bearer authentication.

STEP 1 - START REDIS
--------------------
If Docker Desktop is already installed:

docker start tma-redis

STEP 2 - BACKEND TERMINAL
-------------------------
Open a VS Code terminal in the TMA-V2 folder:

cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
python app.py

Leave this terminal open.

STEP 3 - CELERY WORKER TERMINAL
-------------------------------
Open a second VS Code terminal:

cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
celery -A celery_worker.celery worker --loglevel=info --pool=solo

Leave it open. On Windows, keep --pool=solo.

STEP 4 - CELERY BEAT TERMINAL
-----------------------------
Open a third VS Code terminal:

cd backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
celery -A celery_worker.celery beat --loglevel=info

Leave it open.

STEP 5 - FRONTEND TERMINAL
--------------------------
Open a fourth VS Code terminal:

cd frontend
npm run dev

Open the Local URL shown by Vite, normally:
http://localhost:5173

STEP 6 - QUICK CORE CHECK
-------------------------
Open this in Chrome:
http://127.0.0.1:5000/api/health

You want to see:
redis_cache: connected
celery: configured