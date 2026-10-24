import os
import tempfile
import pytest
from app import app as flask_app, limiter
from db import init_db

@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()
    flask_app.config.update({
        "TESTING": True,
        "DATABASE": db_path,
        "SECRET_KEY": "test-secret-key",
    })

    with flask_app.app_context():
        init_db(db_path)

    limiter.enabled = False
    yield flask_app
    limiter.enabled = True

    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def csrf_token(client):
    client.get("/login")
    with client.session_transaction() as sess:
        return sess.get("csrf_token")

class AuthActions:
    def __init__(self, client):
        self._client = client

    def get_csrf_token(self):
        self._client.get("/login")
        with self._client.session_transaction() as sess:
            return sess.get("csrf_token")

    def register(self, username="alice", password="password123"):
        token = self.get_csrf_token()
        return self._client.post(
            "/register",
            data={"username": username, "password": password, "csrf_token": token},
            follow_redirects=True,
        )

    def login(self, username="alice", password="password123"):
        token = self.get_csrf_token()
        return self._client.post(
            "/login",
            data={"username": username, "password": password, "csrf_token": token},
            follow_redirects=True,
        )

    def logout(self):
        return self._client.get("/logout", follow_redirects=True)

@pytest.fixture
def auth(client):
    return AuthActions(client)
