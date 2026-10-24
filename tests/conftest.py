import os
import tempfile
import pytest
from app import app as flask_app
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

    yield flask_app

    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()

class AuthActions:
    def __init__(self, client):
        self._client = client

    def register(self, username="alice", password="password123"):
        return self._client.post(
            "/register",
            data={"username": username, "password": password},
            follow_redirects=True,
        )

    def login(self, username="alice", password="password123"):
        return self._client.post(
            "/login",
            data={"username": username, "password": password},
            follow_redirects=True,
        )

    def logout(self):
        return self._client.get("/logout", follow_redirects=True)

@pytest.fixture
def auth(client):
    return AuthActions(client)
