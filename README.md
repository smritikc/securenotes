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
\n## Quick Start\nRun \python -m venv venv\ and env\\Scripts\\activate then python app.py to start the server.
