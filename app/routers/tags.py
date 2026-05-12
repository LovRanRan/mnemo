from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache import cache_delete_pattern, cache_get_json, cache_set_json
from app.db import get_session
from app.models.tag import Tag
from app.models.user import User
from app.routers.auth import get_current_user
from app.schemas import TagCreate, TagRead

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
async def create_tag(
    payload: TagCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> Tag:
    tag = Tag(**payload.model_dump(), user_id=current_user.id)
    db.add(tag)
    try:
        await db.commit()
    except IntegrityError as err:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tag with this name already exists for this user",
        ) from err
    await db.refresh(tag)
    await cache_delete_pattern(f"tags:list:user:{current_user.id}:*")
    return tag


@router.get("", response_model=list[TagRead])
async def list_tags(
    skip: int = 0,
    limit: int = Query(default=20, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> list[Tag] | list[TagRead]:
    cache_key = f"tags:list:user:{current_user.id}:skip:{skip}:limit:{limit}"
    cached = await cache_get_json(cache_key)
    if cached is not None:
        return [TagRead.model_validate(item) for item in cached]
    stmt = (
        select(Tag)
        .where(Tag.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Tag.created_at.desc())
    )
    result = await db.execute(stmt)
    tags = list(result.scalars().all())
    payload = [TagRead.model_validate(tag).model_dump(mode="json") for tag in tags]
    await cache_set_json(cache_key, payload)
    return tags


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
) -> None:
    tag = await db.get(Tag, tag_id)
    if tag is None or tag.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found",
        )
    await db.delete(tag)
    await db.commit()
    await cache_delete_pattern(f"tags:list:user:{current_user.id}:*")
    return None