import pytest

@pytest.mark.asyncio
async def test_user_can_create_task_author_cannot(client):
    r = await client.post("/api/v1/users", json={"password": "pass1234", "role": "user"})
    assert r.status_code == 201
    user_id = r.json()["id"]

    r = await client.post("/api/v1/users", json={"password": "pass1234", "role": "author"})
    assert r.status_code == 201
    author_id = r.json()["id"]

    r = await client.post("/api/v1/auth/login", json={"user_id": user_id, "password": "pass1234"})
    assert r.status_code == 200
    user_access = r.json()["access_token"]

    r = await client.post("/api/v1/auth/login", json={"user_id": author_id, "password": "pass1234"})
    assert r.status_code == 200
    author_access = r.json()["access_token"]

    r = await client.post("/api/v1/tasks", json={"description": "My first task"}, headers={"Authorization": f"Bearer {user_access}"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    r = await client.post("/api/v1/tasks", json={"description": "Should fail"}, headers={"Authorization": f"Bearer {author_access}"})
    assert r.status_code == 403

    r = await client.get("/api/v1/tasks", headers={"Authorization": f"Bearer {user_access}"})
    assert r.status_code == 200
    assert len(r.json()) >= 1

@pytest.mark.asyncio
async def test_author_can_create_comment_and_user_cannot(client):
    user = (await client.post("/api/v1/users", json={"password": "pass1234", "role": "user"})).json()
    author = (await client.post("/api/v1/users", json={"password": "pass1234", "role": "author"})).json()

    user_access = (await client.post("/api/v1/auth/login", json={"user_id": user["id"], "password": "pass1234"})).json()["access_token"]
    author_access = (await client.post("/api/v1/auth/login", json={"user_id": author["id"], "password": "pass1234"})).json()["access_token"]

    task = (await client.post("/api/v1/tasks", json={"description": "Task for comments"}, headers={"Authorization": f"Bearer {user_access}"})).json()

    r = await client.post("/api/v1/comments", json={"task_id": task["id"], "text": "I am user, should fail"}, headers={"Authorization": f"Bearer {user_access}"})
    assert r.status_code == 403

    r = await client.post("/api/v1/comments", json={"task_id": task["id"], "text": "Author comment"}, headers={"Authorization": f"Bearer {author_access}"})
    assert r.status_code == 201

@pytest.mark.asyncio
async def test_comment_ownership_enforced(client):
    a1 = (await client.post("/api/v1/users", json={"password": "pass1234", "role": "author"})).json()
    a2 = (await client.post("/api/v1/users", json={"password": "pass1234", "role": "author"})).json()
    u = (await client.post("/api/v1/users", json={"password": "pass1234", "role": "user"})).json()

    a1_access = (await client.post("/api/v1/auth/login", json={"user_id": a1["id"], "password": "pass1234"})).json()["access_token"]
    a2_access = (await client.post("/api/v1/auth/login", json={"user_id": a2["id"], "password": "pass1234"})).json()["access_token"]
    u_access = (await client.post("/api/v1/auth/login", json={"user_id": u["id"], "password": "pass1234"})).json()["access_token"]

    task = (await client.post("/api/v1/tasks", json={"description": "Task"}, headers={"Authorization": f"Bearer {u_access}"})).json()

    c = (await client.post("/api/v1/comments", json={"task_id": task["id"], "text": "c1"}, headers={"Authorization": f"Bearer {a1_access}"})).json()

    r = await client.delete(f"/api/v1/comments/{c['id']}", headers={"Authorization": f"Bearer {a2_access}"})
    assert r.status_code == 403

    r = await client.delete(f"/api/v1/comments/{c['id']}", headers={"Authorization": f"Bearer {a1_access}"})
    assert r.status_code == 204
