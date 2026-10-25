# SecureNotes

[![CI & Security Checks](https://github.com/smritikc/securenotes/actions/workflows/ci.yml/badge.svg)](https://github.com/smritikc/securenotes/actions/workflows/ci.yml)

A secure note-taking web application built with Python and Flask. This project tracks the iterative development of a web application while learning OWASP Top 10 vulnerabilities, defensive engineering, and automated security testing.

## Tech Stack
- **Backend:** Python 3, Flask, Werkzeug
- **Database:** SQLite
- **Security & Testing:** Pytest, Bandit, Flask-Limiter

## Security Features
- **Salted Password Hashing:** Uses `werkzeug.security` with `scrypt` algorithm.
- **CSRF Defense:** Synchronizer token validation on all state-changing endpoints.
- **Rate Limiting:** IP-based throttling on `/login` and `/register` via `Flask-Limiter`.
- **Defensive HTTP Headers:** Content-Security-Policy (CSP), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`.
- **Hardened Cookies:** `HttpOnly`, `SameSite=Lax`, and session lifetime limits.
- **Input Validation:** Strict character whitelist and boundary limits on usernames, passwords, and note contents.

## Quick Start

### 1. Setup Virtual Environment
```powershell
# Clone the repository
git clone https://github.com/smritikc/securenotes.git
cd securenotes

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements-dev.txt
```

### 2. Run the Application
```powershell
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Running Tests & Security Scans

### Run Unit & Security Tests
```powershell
pytest -v
```

### Run Static Security Analysis (Bandit)
```powershell
bandit -r . -x ./venv,./tests
```

## Deploying to the Web

### Option 1 — Render (free, easiest)
1. Go to [render.com](https://render.com) → New → Web Service → connect your repo.
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `flask init-db && python app.py`
4. Add env var `SECRET_KEY` with a long random value.
5. Hit Deploy — live in ~2 minutes.

### Option 2 — Railway
1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub.
2. Add env var `SECRET_KEY`. Railway auto-detects Python. Done.

### Option 3 — Fly.io
```bash
fly launch
fly secrets set SECRET_KEY=your-long-random-secret
fly deploy
```

> **Note:** SQLite works fine for learning. For production use PostgreSQL.

## Project Structure
```
securenotes/
├── app.py            # routes and config
├── db.py             # DB helpers
├── config.py         # dev/test/prod configs
├── schema.sql        # table definitions
├── static/style.css
├── templates/        # login, register, notes, edit
└── tests/            # pytest test suite
```
