from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Card, Tag, User


async def test_create_card_without_tags(
    client: AsyncClient,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    response = await client.post(
    "/cards",
    json={
        "title": "First card",
        "body": "Body text",
        "source_url": "https://example.com",
        "source_type": "article",
    },
    headers=auth_headers,
)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "First card"
    assert data["body"] == "Body text"
    assert data["user_id"] == current_user.id
    assert data["tags"] == []
    assert data["chunked"] is False

async def test_create_card_with_tags(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    tag1 = Tag(user_id=current_user.id, name="ML")
    tag2 = Tag(user_id=current_user.id, name="Backend")
    db.add_all([tag1, tag2])
    await db.commit()
    await db.refresh(tag1)
    await db.refresh(tag2)
    response = await client.post(
        "/cards",
        json={
            "title": "Tagged card",
            "body": "Body text",
            "tag_ids": [tag1.id, tag2.id],
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Tagged card"
    assert {tag["name"] for tag in data["tags"]} == {"ML", "Backend"}

async def test_create_card_rejects_other_users_tag(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    other_user = User(id=2, email="other@example.com", password_hash="hash")
    other_tag = Tag(user_id=2, name="Private")
    db.add_all([other_user, other_tag])
    await db.commit()
    await db.refresh(other_tag)
    response = await client.post(
        "/cards",
        json={
            "title": "Bad card",
            "body": "Body text",
            "tag_ids": [other_tag.id],
        },
        headers=auth_headers,
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "One or more tag_ids invalid"

async def test_list_cards_only_returns_current_user_cards(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str]
) -> None:
    other_user = User(id=2, email="other@example.com", password_hash="hash")
    own_card = Card(user_id=current_user.id, title="Mine", body="My body")
    other_card = Card(user_id=2, title="Private", body="Other body")
    db.add_all([other_user, own_card, other_card])
    await db.commit()
    response = await client.get("/cards", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Mine"
    assert data[0]["user_id"] == current_user.id

async def test_get_card_returns_card_with_tags(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str]
) -> None:
    tag = Tag(user_id=current_user.id, name="ML")
    card = Card(
        user_id=current_user.id,
        title="Readable",
        body="Body text",
        tags=[tag],
    )
    db.add(card)
    await db.commit()
    await db.refresh(card)
    response = await client.get(f"/cards/{card.id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Readable"
    assert data["tags"][0]["name"] == "ML"

async def test_get_card_returns_404_for_other_users_card(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    other_user = User(id=2, email="other@example.com", password_hash="hash")
    other_card = Card(user_id=2, title="Private", body="Other body")
    db.add_all([other_user, other_card])
    await db.commit()
    await db.refresh(other_card)
    response = await client.get(f"/cards/{other_card.id}", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Card not found"    

async def test_update_card_updates_fields_and_tags(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    old_tag = Tag(user_id=current_user.id, name="Old")
    new_tag = Tag(user_id=current_user.id, name="New")
    card = Card(
        user_id=current_user.id,
        title="Old title",
        body="Old body",
        tags=[old_tag],
    )
    db.add_all([card, new_tag])
    await db.commit()
    await db.refresh(card)
    await db.refresh(new_tag)
    response = await client.patch(
        f"/cards/{card.id}",
        json={
            "title": "New title",
            "tag_ids": [new_tag.id],
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["body"] == "Old body"
    assert {tag["name"] for tag in data["tags"]} == {"New"}

async def test_update_card_clears_tags(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    tag = Tag(user_id=current_user.id, name="ML")
    card = Card(user_id=current_user.id, title="Tagged", body="Body", tags=[tag])
    db.add(card)
    await db.commit()
    await db.refresh(card)
    response = await client.patch(
        f"/cards/{card.id}",
        json={"tag_ids": []},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tags"] == []
    assert data["title"] == "Tagged"

async def test_delete_card_removes_card(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    card = Card(user_id=current_user.id, title="Delete me", body="Body")
    db.add(card)
    await db.commit()
    await db.refresh(card)
    response = await client.delete(f"/cards/{card.id}", headers=auth_headers)
    assert response.status_code == 204
    deleted = await db.get(Card, card.id)
    assert deleted is None

async def test_search_cards_matches_title_or_body(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    other_user = User(id=2, email="other@example.com", password_hash="hash")
    title_match = Card(user_id=current_user.id, title="Vector search notes", body="Body")
    body_match = Card(user_id=current_user.id, title="Other", body="RAG search body")
    no_match = Card(user_id=current_user.id, title="Unrelated", body="Nothing")
    other_match = Card(user_id=2, title="Vector private", body="search")
    db.add_all([other_user, title_match, body_match, no_match, other_match])
    await db.commit()
    response = await client.get("/cards/search", params={"q": "search"}, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    titles = {item["title"] for item in data}
    assert titles == {"Vector search notes", "Other"}

async def test_list_cards_by_tag_only_returns_matching_cards(
    client: AsyncClient,
    db: AsyncSession,
    current_user: User,
    auth_headers: dict[str, str],
) -> None:
    target_tag = Tag(user_id=current_user.id, name="Target")
    other_tag = Tag(user_id=current_user.id, name="Other")
    matching = Card(user_id=current_user.id,
                    title="Matching", body="Body",
                    tags=[target_tag])
    non_matching = Card(user_id=current_user.id,
                        title="Non matching",
                        body="Body",
                        tags=[other_tag])
    db.add_all([matching, non_matching])
    await db.commit()
    await db.refresh(target_tag)
    response = await client.get(f"/cards/by-tag/{target_tag.id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Matching"
    assert data[0]["tags"][0]["name"] == "Target"



