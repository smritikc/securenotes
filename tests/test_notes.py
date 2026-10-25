def test_notes_requires_login(client):
    response = client.get("/notes", follow_redirects=True)
    assert b"Please log in to access this page" in response.data

def test_create_and_view_note(client, auth):
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")

    response = client.post(
        "/notes",
        data={"title": "Shopping List", "content": "Milk, eggs, coffee", "csrf_token": auth.get_csrf_token()},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Note saved successfully" in response.data
    assert b"Shopping List" in response.data
    assert b"Milk, eggs, coffee" in response.data

def test_create_note_empty_title(client, auth):
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")

    response = client.post(
        "/notes",
        data={"title": "", "content": "Content without title", "csrf_token": auth.get_csrf_token()},
        follow_redirects=True,
    )
    assert b"Title is required" in response.data

def test_delete_own_note(client, auth):
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")
    token = auth.get_csrf_token()
    client.post("/notes", data={"title": "To Delete", "content": "Delete me", "csrf_token": token}, follow_redirects=True)

    response = client.post("/notes/1/delete", data={"csrf_token": token}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Note deleted" in response.data
    assert b"To Delete" not in response.data

def test_cannot_delete_other_user_note(client, auth):
    # Alice creates a note
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")
    token_alice = auth.get_csrf_token()
    client.post("/notes", data={"title": "Alice Secret", "content": "Top secret", "csrf_token": token_alice}, follow_redirects=True)
    auth.logout()

    # Bob logs in and attempts to delete Alice's note (note ID 1)
    auth.register("bob", "pass5678")
    auth.login("bob", "pass5678")
    token_bob = auth.get_csrf_token()
    client.post("/notes/1/delete", data={"csrf_token": token_bob}, follow_redirects=True)
    auth.logout()

    # Alice logs back in to check if her note still exists
    auth.login("alice", "pass1234")
    response = client.get("/notes", follow_redirects=True)
    assert b"Alice Secret" in response.data

def test_search_notes(client, auth):
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")
    token = auth.get_csrf_token()

    client.post("/notes", data={"title": "Python Tricks", "content": "Flask tips", "csrf_token": token}, follow_redirects=True)
    client.post("/notes", data={"title": "Daily Journal", "content": "Went for a run", "csrf_token": token}, follow_redirects=True)

    # Search for Python
    res = client.get("/notes?q=Python", follow_redirects=True)
    assert b"Python Tricks" in res.data
    assert b"Daily Journal" not in res.data

def test_notes_pagination(client, auth):
    auth.register("alice", "pass1234")
    auth.login("alice", "pass1234")
    token = auth.get_csrf_token()

    for i in range(1, 9):
        client.post("/notes", data={"title": f"Note {i}", "content": f"Content {i}", "csrf_token": token}, follow_redirects=True)

    # Page 1 should have Note 8 down to Note 3 (per_page=6), and show Page 1 of 2
    res_p1 = client.get("/notes?page=1", follow_redirects=True)
    assert b"Page 1 of 2" in res_p1.data
    assert b"Note 8" in res_p1.data

    # Page 2 should have Note 2 and Note 1
    res_p2 = client.get("/notes?page=2", follow_redirects=True)
    assert b"Page 2 of 2" in res_p2.data
    assert b"Note 1" in res_p2.data

