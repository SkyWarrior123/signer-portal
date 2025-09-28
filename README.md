## Dual-PDF Agreement Signer (Local, Free Stack)

A self-hosted signing portal (like Odoo Sign) built with **FastAPI**.

It lets you upload a PDF, send signing invites via Gmail, collect two signatures (typed, drawn, or cryptographic PAdES), and deliver the final signed PDF + audit log to all parties.

---

## 🚀 Features

* **FastAPI + Uvicorn** backend
* **PostgreSQL** (task metadata)
* **Redis + Celery** (emails, background jobs, daily cleanup)
* **Alembic** migrations for schema management
* **PDF.js + signature\_pad** frontend (signers can draw/type)
* **ReportLab + PyPDF** stamping, optional **pyHanko PAdES** signing
* **Gmail App Password** SMTP integration
* **Audit JSON log** for every signing task
* Expiring one-time invite tokens

---

## 🛠️ Prerequisites

* **macOS/Linux** with **Python 3.11**
* **PostgreSQL 14+** and **Redis**
* **Gmail account** with **App Password** enabled

### Install on macOS:

```bash
brew install python@3.11 postgresql redis
brew services start postgresql@14
brew services start redis

📂 Project Structure

signer-portal/
├── alembic.ini
├── app/
│   ├── main.py
│   ├── config.py
│   ├── db/
│   │   ├── models.py
│   │   ├── session.py
│   │   └── migrations/
│   │       ├── env.py
│   │       └── versions/0001_init.py
│   ├── schemas/
│   ├── services/
│   ├── workers/
│   └── api/
├── requirements.txt
├── storage/
│   ├── uploads/
│   ├── working/
│   ├── final/
│   └── audit/
└── README.md

⚙️ Setup

1. Clone & venv

Bash

cd signer-portal
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

2. Configure .env

Bash

cp .env.example .env

Edit .env with your Gmail and App Password:
Ini, TOML

SMTP_GMAIL_ADDRESS=your_name@gmail.com
SMTP_GMAIL_APP_PASSWORD=your_16_char_app_pw
PUBLIC_URL=http://localhost:8000
TOKEN_SECRET=supersecret

3. Database

Bash

createdb signerdb
psql -d signerdb -c "CREATE USER postgres WITH PASSWORD 'postgres';"

4. Alembic migration

Ensure alembic.ini has:
Ini, TOML

[alembic]
script_location = app/db/migrations
sqlalchemy.url = postgresql://postgres:postgres@localhost:5432/signerdb

Then:
Bash

alembic upgrade head

▶️ Running the App

Option A — Manually with 3 terminals

Terminal 1 — API
Bash

export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/signerdb
export CELERY_BROKER_URL=redis://localhost:6379/0
export CELERY_RESULT_BACKEND=redis://localhost:6379/0
uvicorn app.main:app --reload --port 8000

Terminal 2 — Celery worker
Bash

export CELERY_BROKER_URL=redis://localhost:6379/0
celery -A app.workers.celery_app worker --loglevel=INFO

Terminal 3 — Celery beat
Bash

export CELERY_BROKER_URL=redis://localhost:6379/0
celery -A app.workers.celery_app beat --loglevel=INFO -s /tmp/celerybeat-schedule

Option B — One-shot script (run_local.sh)

Create a script in project root:
Bash

cat > run_local.sh <<'SH'
#!/usr/bin/env bash
set -e

if [ -f .env ]; then set -a; source .env; set +a; fi

export DATABASE_URL=${DATABASE_URL:-postgresql://postgres:postgres@localhost:5432/signerdb}
export CELERY_BROKER_URL=${CELERY_BROKER_URL:-redis://localhost:6379/0}
export CELERY_RESULT_BACKEND=${CELERY_RESULT_BACKEND:-redis://localhost:6379/0}

(uvicorn app.main:app --port 8000 --reload) & API_PID=$!
(celery -A app.workers.celery_app worker --loglevel=INFO) & WORKER_PID=$!
(celery -A app.workers.celery_app beat --loglevel=INFO -s /tmp/celerybeat-schedule) & BEAT_PID=$!

echo "API     → http://localhost:8000"
echo "Swagger → http://localhost:8000/docs"
echo "PIDs    → api=$API_PID worker=$WORKER_PID beat=$BEAT_PID"

wait
SH

Bash

chmod +x run_local.sh

Run:
Bash

./run_local.sh

🌐 Using the Web Portal

    Dashboard: http://localhost:8000

    Swagger Docs: http://localhost:8000/docs

Creating a Task

    In /docs:

        Expand POST /api/tasks → Try it out

    task_json:
    JSON

    {
      "mediation_mode": "mediated_by_gmail",
      "signature_mode": "image",
      "signers": [
        {"email": "first.signer@example.com", "order": 1},
        {"email": "second.signer@example.com", "order": 2}
      ],
      "fields": [
        {"page": 1, "x": 100, "y": 500, "width": 150, "height": 50},
        {"page": 1, "x": 100, "y": 400, "width": 150, "height": 50}
      ]
    }

    Upload a PDF (file field).

    Execute.

Flow:

    First signer gets invite → signs → second signer gets invite.

    Final signed PDF + audit JSON emailed to both.

    Files stored under storage/final/ and storage/audit/.

🧹 Cleanup

    Celery beat deletes files older than RETENTION_DAYS (default 10).

🔒 Notes

    Gmail must have 2FA enabled + App Password.

    Tokens are in-memory demo; persist in DB for production.

    PAdES signing is stubbed; integrate pyHanko with .p12 for full crypto.