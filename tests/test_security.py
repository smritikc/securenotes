import sqlite3
from werkzeug.security import check_password_hash

def test_passwords_are_cryptographically_hashed(app, auth):
    # Register user
    auth.register("charlie", "SuperSecretPass123!")

    # Directly inspect database contents
    with app.app_context():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.row_factory = sqlite3.Row
        user = conn.execute("SELECT * FROM users WHERE username = 'charlie'").fetchone()
        conn.close()

    assert user is not None
    stored_password = user["password"]

    # Security assertion 1: Plaintext password must NOT be stored
    assert stored_password != "SuperSecretPass123!"

    # Security assertion 2: Stored password must be a valid scrypt/pbkdf2 hash
    assert check_password_hash(stored_password, "SuperSecretPass123!")
    assert not check_password_hash(stored_password, "WrongPassword!")
