from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Tag, User


async def test_create_tag(
    client: AsyncClient,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    response = await client.post("/tags", json={"name": "ML"}, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "ML"
    assert data["user_id"] == current_user.id
    assert "id" in data

async def test_list_tags_only_returns_current_user_tags(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    user = User(id=2, email="other@example.com", password_hash="hash")
    tag1 = Tag(user_id=current_user.id, name="ML")
    tag2 = Tag(user_id=2, name="Private")
    db.add_all([user, tag1, tag2])
    await db.commit()
    response = await client.get("/tags", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "ML"
    assert data[0]["user_id"] == 1

    
async def test_create_duplicate_tag_returns_409(
    client: AsyncClient,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    first = await client.post("/tags", json={"name": "ML"}, headers=auth_headers)
    assert first.status_code == 201
    second = await client.post("/tags", json={"name": "ML"}, headers=auth_headers)
    assert second.status_code == 409
    assert second.json()["detail"] == "Tag with this name already exists for this user"


async def test_delete_tag(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    tag = Tag(user_id=current_user.id, name="ML")
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    response = await client.delete(f"/tags/{tag.id}", headers=auth_headers)
    assert response.status_code == 204
    deleted = await db.get(Tag, tag.id)
    assert deleted is None



    

