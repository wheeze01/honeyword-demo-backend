def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
    }


def test_login_with_genuine_password(client):
    response = client.post(
        "/login",
        json={
            "user_id": "user1",
            "password": "Pass100",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == 200
    assert data["success"] is True

    assert data["message"] == (
        "로그인을 성공했습니다."
    )

    assert data["accessToken"].startswith(
        "REAL_"
    )

    assert data["tokenType"] == "Bearer"
    assert data["hasCookie"] is True
    assert data["sessionId"]

    assert response.cookies.get(
        "sessionId"
    ) == data["sessionId"]


def test_login_with_honeyword(client):
    response = client.post(
        "/login",
        json={
            "user_id": "user1",
            "password": "Pass101",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == 200
    assert data["success"] is True

    assert data["message"] == (
        "로그인을 성공했습니다. (honey)"
    )

    assert data["accessToken"].startswith(
        "FAKE_"
    )


def test_login_with_invalid_password(client):
    response = client.post(
        "/login",
        json={
            "user_id": "user1",
            "password": "WrongPassword",
        },
    )

    assert response.status_code == 401

    assert response.json() == {
        "status": 401,
        "success": False,
        "message": "로그인을 실패했습니다.",
    }


def test_login_with_unknown_user(client):
    response = client.post(
        "/login",
        json={
            "user_id": "unknown-user",
            "password": "Pass100",
        },
    )

    assert response.status_code == 401
    assert response.json()["success"] is False


def test_login_without_password(client):
    response = client.post(
        "/login",
        json={
            "user_id": "user1",
        },
    )

    assert response.status_code == 422