# SecureNotes - Threat Model & Security Audit

This document records my manual security review of the initial SecureNotes baseline (Step 3). The goal is to identify current vulnerabilities and design flaws before writing automated security tests and adding protections in the hardening phase.

---

## 1. Application Overview & Assets

### Key Assets to Protect
1. **User Credentials:** Usernames and passwords stored in the database.
2. **User Notes:** Private notes associated with specific user accounts.
3. **User Sessions:** Active session cookies in the browser.

### Threat Actors
- **External Unauthenticated Attacker:** Tries to gain unauthorized access to accounts, brute-force logins, or execute attacks via malicious links.
- **Authenticated Malicious User:** Tries to read, edit, or delete notes belonging to other registered users (Insecure Direct Object Reference / IDOR).

---

## 2. Findings & Identified Vulnerabilities

### Finding 1: Plaintext Password Storage
- **OWASP Category:** A07:2021 – Identification and Authentication Failures
- **Location:** `app.py` (`register()` and `login()` functions)
- **Observation:** Passwords submitted via the registration form are stored directly into the `users` table without hashing or salting:
  ```python
  db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
  ```
- **Impact:** If `notes.db` is compromised (e.g., backup leak or server read access), all user passwords are immediately exposed.
- **Remediation Plan:** Replace plaintext storage with a salted, slow hashing function (`werkzeug.security.generate_password_hash` with pbkdf2 or scrypt).

---

### Finding 2: Lack of CSRF Protection
- **OWASP Category:** A01:2021 – Broken Access Control
- **Location:** `templates/notes.html` (note creation and deletion forms)
- **Observation:** State-changing `POST` requests do not include an anti-CSRF token:
  ```html
  <form method="POST" action="{{ url_for('delete_note', note_id=note['id']) }}">
  ```
- **Impact:** If a logged-in user visits a malicious website, that site can send a cross-site request to delete or add notes using the user's active session cookie.
- **Remediation Plan:** Implement CSRF token validation on all state-changing endpoints (using `Flask-WTF` or a custom synchronized token check).

---

### Finding 3: Missing Rate Limiting on Authentication Endpoints
- **OWASP Category:** A04:2021 – Insecure Design
- **Location:** `app.py` (`/login` route)
- **Observation:** The login endpoint accepts unlimited repeated requests without throttling failed attempts or locking out IPs.
- **Impact:** Attackers can perform automated credential stuffing or dictionary attacks against user accounts.
- **Remediation Plan:** Add IP-based and username-based rate limiting (using `Flask-Limiter`).

---

### Finding 4: Insecure Session Configuration & Missing Security Headers
- **OWASP Category:** A05:2021 – Security Misconfiguration
- **Location:** `config.py` and response headers
- **Observation:** 
  1. Default Flask session cookies do not explicitly enforce `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE`, or `SESSION_COOKIE_SECURE`.
  2. The application does not return basic security headers (`Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`).
- **Impact:** Increases susceptibility to clickjacking and cross-site cookie leaks.
- **Remediation Plan:** Configure explicit cookie attributes in `config.py` and attach standard defensive headers to all outgoing responses.

---

## 3. Existing Protections (What is Already Safe)

- **SQL Injection Prevention:** All database queries in `app.py` use parameterized placeholders (`?`) rather than string concatenation or f-strings. This prevents SQL injection on the input fields.
- **Basic Access Control on Deletion:** The delete query requires matching both the note ID and the logged-in user ID (`WHERE id = ? AND user_id = ?`), preventing direct deletion of other users' notes.
- **Template Auto-Escaping:** Jinja2 templates auto-escape HTML variables by default (`{{ note['content'] }}`), preventing basic reflected or stored script injection.

---

## 4. Hardening Roadmap
1. [x] Set up automated test suite (`pytest`) and security linter (`bandit`) in CI.
2. [x] Implement password hashing with salt (scrypt via werkzeug.security).
3. [x] Add CSRF token generation and validation (Synchronizer Token Pattern).
4. [ ] Implement rate limiting on `/login` and `/register`.
5. [x] Configure secure cookies and defensive HTTP headers (CSP, X-Frame-Options, HttpOnly, SameSite).
6. [x] Add input validation (length limits and character sanitization).
