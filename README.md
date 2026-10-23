# SecureNotes

A secure, educational note-taking web application built with Python and Flask. This project tracks the iterative development of a web application while learning OWASP Top 10 vulnerabilities, defensive engineering, and automated security testing.

## Tech Stack
- **Backend:** Python 3, Flask
- **Database:** SQLite
- **Testing & Security (Upcoming):** Pytest, Bandit, Semgrep, pip-audit

## Quick Start

### 1. Prerequisites
- Python 3.11+
- Git

### 2. Setup Virtual Environment
```powershell
# Clone the repository
git clone https://github.com/smritikc/securenotes.git
cd securenotes

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Application
```powershell
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.
