def test_register_success(client, auth):
    response = auth.register("bob", "secret123")
    assert response.status_code == 200
    assert b"Account created" in response.data

def test_register_duplicate(client, auth):
    auth.register("bob", "secret123")
    response = auth.register("bob", "differentpassword")
    assert b"already registered" in response.data

def test_register_empty_fields(client, auth):
    response = auth.register("", "secret123")
    assert b"Username is required" in response.data

    response = auth.register("bob", "")
    assert b"Password is required" in response.data

def test_login_success(client, auth):
    auth.register("bob", "secret123")
    response = auth.login("bob", "secret123")
    assert response.status_code == 200
    assert b"Welcome back!" in response.data

def test_login_invalid_password(client, auth):
    auth.register("bob", "secret123")
    response = auth.login("bob", "wrongpass")
    assert b"Invalid username or password" in response.data

def test_logout(client, auth):
    auth.register("bob", "secret123")
    auth.login("bob", "secret123")
    response = auth.logout()
    assert b"You have been logged out" in response.data
