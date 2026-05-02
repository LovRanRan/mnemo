import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Card, Tag, User


async def test_create_user_round_trip(db: AsyncSession) -> None:
    user = User(email="example@gmail.com", password_hash="123456")
    db.add(user)
    await db.commit()
    result = await db.execute(
    select(User).where(User.email == "example@gmail.com")
    )
    fetched = result.scalar_one()
    assert fetched.id is not None
    assert fetched.email == "example@gmail.com"
    assert fetched.password_hash == "123456"
    assert fetched.created_at is not None

async def test_create_card_with_user(db: AsyncSession) -> None:
    user = User(email="example@gmail.com", password_hash="123456")
    db.add(user)
    await db.flush()
    card = Card(user_id=user.id, title="test_title", body="test_body")
    db.add(card)
    await db.commit()
    await db.refresh(user, attribute_names=["cards"])
    assert len(user.cards) == 1
    assert user.cards[0].title == "test_title"
    assert user.cards[0].chunked is False

async def test_card_tag_many_to_many(db: AsyncSession) -> None:
    user = User(email="example2@gmail.com", password_hash="123456")
    db.add(user)
    await db.flush()
    tag1 = Tag(user_id=user.id, name="first_test_tag")
    tag2 = Tag(user_id=user.id, name="second_test_tag")
    card = Card(user_id=user.id, title="test_title2", body="test_body",tags=[tag1, tag2])
    db.add_all([card, tag1, tag2])
    await db.flush()
    await db.commit()
    await db.refresh(card, attribute_names=["tags"])
    await db.refresh(tag1, attribute_names=["cards"])
    assert len(card.tags) == 2 
    assert len(tag1.cards) == 1
    assert tag1.cards[0].title =="test_title2"

async def test_unique_tag_name_per_user(db: AsyncSession) -> None:
    user = User(email="example3@gmail.com", password_hash="222333")
    db.add(user)
    await db.flush()
    tag1 = Tag(user_id=user.id, name="ML")
    db.add(tag1)
    await db.commit()
    tag2 = Tag(user_id=user.id, name="ML")
    db.add(tag2)
    with pytest.raises(IntegrityError):
        await db.commit()
    await db.rollback() 
    


