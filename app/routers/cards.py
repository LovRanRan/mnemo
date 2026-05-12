from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.cache import cache_delete_pattern, cache_get_json, cache_set_json
from app.db import get_session
from app.models.card import Card
from app.models.tag import Tag
from app.models.user import User
from app.routers.auth import get_current_user
from app.schemas import CardCreate, CardRead
from app.schemas.card import CardUpdate

router = APIRouter(prefix="/cards", tags=["cards"])

@router.post("", response_model=CardRead, status_code=status.HTTP_201_CREATED)
async def create_card(
    payload: CardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session)
) -> Card:
    tag_ids = payload.tag_ids
    data = payload.model_dump(exclude={"tag_ids"})
    card = Card(**data, user_id=current_user.id)
    if tag_ids:
        stmt = select(Tag).where(
            Tag.id.in_(tag_ids),
            Tag.user_id == current_user.id
        )
        result = await db.execute(stmt)
        tags = list(result.scalars().all())
        if len(tags) != len(tag_ids):
            raise HTTPException(400, "One or more tag_ids invalid")
        card.tags = tags
    db.add(card)
    await db.commit()
    await db.refresh(card, ["tags"])
    await cache_delete_pattern(f"cards:list:user:{current_user.id}:*")
    return card

@router.get("", response_model=list[CardRead])
async def list_cards(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session)
) -> list[Card] | list[CardRead]:
    cache_key = f"cards:list:user:{current_user.id}:skip:{skip}:limit:{limit}"
    cached = await cache_get_json(cache_key)
    if cached is not None:
        return [CardRead.model_validate(item) for item in cached]
    stmt = (select(Card)
            .options(selectinload(Card.tags))
            .where(Card.user_id == current_user.id)
            .offset(skip).limit(limit)
            .order_by(Card.created_at.desc()))
    result = await db.execute(stmt)
    cards = list(result.scalars().all())
    payload = [CardRead.model_validate(card).model_dump(mode="json") for card in cards]
    await cache_set_json(cache_key, payload)
    return cards

@router.get("/search", response_model=list[CardRead])
async def search_cards(
    q: str = Query(min_length=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> list[Card]:
    pattern = f"%{q}%"
    stmt = (
        select(Card)
        .options(selectinload(Card.tags))
        .where(Card.user_id == current_user.id)
        .where(or_(Card.title.ilike(pattern), Card.body.ilike(pattern)))
        .order_by(Card.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())

@router.get("/by-tag/{tag_id}", response_model=list[CardRead])
async def list_cards_by_tag(
    tag_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> list[Card]:
    tag = await db.get(Tag, tag_id)
    if tag is None or tag.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Tag not found")
    stmt = (select(Card)
            .options(selectinload(Card.tags))
            .where(Card.user_id == current_user.id)
            .where(Card.tags.any(Tag.id == tag_id))
            .order_by(Card.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
    result = await db.execute(stmt)
    return list(result.scalars().all())

@router.get("/{card_id}", response_model=CardRead)
async def get_card(
    card_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
    ) -> Card:
    stmt = (select(Card)
            .where(Card.user_id == current_user.id)
            .where(Card.id == card_id)
            .options(selectinload(Card.tags))
            )
    result = await db.execute(stmt)
    card = result.scalar_one_or_none()
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return card

@router.patch("/{card_id}", response_model=CardRead)
async def update_card(
    card_id: int,
    payload: CardUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> Card:
    stmt = (select(Card)
            .where(Card.id == card_id)
            .where(Card.user_id == current_user.id)
            .options(selectinload(Card.tags))
            )
    result = await db.execute(stmt)
    card = result.scalar_one_or_none()
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    data = payload.model_dump(exclude_unset=True, exclude={"tag_ids"})
    for field, value in data.items():
        setattr(card, field, value)
    if payload.tag_ids is not None:
        if payload.tag_ids == []:
            card.tags = []
        else:
            tag_stmt = (select(Tag).where(
                Tag.id.in_(payload.tag_ids),
                Tag.user_id == current_user.id,
            ))
            tag_result = await db.execute(tag_stmt)
            new_tags = list(tag_result.scalars().all())
            if len(new_tags) != len(payload.tag_ids):
                raise HTTPException(status_code=400, detail="One or more tag_ids invalid")
            card.tags = new_tags
    await db.commit()
    await db.refresh(card)
    await db.refresh(card, ["tags"])
    await cache_delete_pattern(f"cards:list:user:{current_user.id}:*")
    return card

@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_card(
    card_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> None:
    stmt = (select(Card)
            .where(Card.id == card_id)
            .where(Card.user_id == current_user.id))
    result = await db.execute(stmt)
    card = result.scalar_one_or_none()
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")
    await db.delete(card)
    await db.commit()
    await cache_delete_pattern(f"cards:list:user:{current_user.id}:*")
    return None