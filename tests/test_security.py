import sqlite3
from werkzeug.security import check_password_hash

def test_passwords_are_cryptographically_hashed(app, auth):
    auth.register("charlie", "SuperSecretPass123!")

    with app.app_context():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.row_factory = sqlite3.Row
        user = conn.execute("SELECT * FROM users WHERE username = 'charlie'").fetchone()
        conn.close()

    assert user is not None
    stored_password = user["password"]

    # Security assertion 1: Plaintext password must NOT be stored
    assert stored_password != "SuperSecretPass123!"

    # Security assertion 2: Stored password must be a valid hash
    assert check_password_hash(stored_password, "SuperSecretPass123!")
    assert not check_password_hash(stored_password, "WrongPassword!")

def test_csrf_blocks_missing_token(client):
    # Attempting to register without a CSRF token
    response = client.post("/register", data={"username": "attacker", "password": "pass"})
    assert response.status_code == 400
    assert b"CSRF validation failed" in response.data

def test_csrf_blocks_forged_invalid_token(client):
    # Initialize valid session first
    client.get("/login")
    # Submit with forged/mismatched token
    response = client.post(
        "/register",
        data={"username": "attacker", "password": "pass", "csrf_token": "forged_malicious_token"}
    )
    assert response.status_code == 400
    assert b"CSRF validation failed" in response.data
