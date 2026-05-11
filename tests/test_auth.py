from httpx import AsyncClient

from app.security import hash_password, verify_password


def test_password_hash_round_trip() -> None:
    plain = "secret-password"
    wrong_password = "wrong-password"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password(wrong_password, hashed) is False


async def test_signup_login_me_refresh_flow(client: AsyncClient) -> None:
    signup_response = await client.post(
        "/auth/signup",
        json={"email": "auth@example.com", "password": "secret-password"},
    )
    assert signup_response.status_code == 201
    login_response = await client.post(
        "/auth/login",
        json={"email": "auth@example.com", "password": "secret-password"},
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert tokens["token_type"] == "bearer"
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    access_headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    me_response = await client.get("/auth/me", headers=access_headers)
    me_data = me_response.json()
    assert me_data["email"] == "auth@example.com"
    assert me_response.status_code == 200
    refresh_response = await client.post(
        "/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refresh_response.status_code == 200
    new_tokens = refresh_response.json()
    assert new_tokens["token_type"] == "bearer"
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens
    new_access_headers = {"Authorization": f"Bearer {new_tokens['access_token']}"}
    new_me_response = await client.get("/auth/me", headers=new_access_headers)
    assert new_me_response.status_code == 200