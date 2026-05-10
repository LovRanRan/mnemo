from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_current_user_id
from app.models.tag import Tag
from app.schemas import TagCreate, TagRead

router = APIRouter(prefix="/tags", tags=["tags"])

@router.post("", response_model=TagRead, status_code=status.HTTP_201_CREATED)
async def create_tag(
    payload: TagCreate, 
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_session)
    ) -> Tag:
    tag = Tag(**payload.model_dump(), user_id=current_user_id)
    db.add(tag)
    try:
        await db.commit()
    except IntegrityError as err:
        await db.rollback()
        raise HTTPException(
            status_code=409, 
            detail="Tag with this name already exists for this user") from err
    await db.refresh(tag)
    return tag

@router.get("", response_model=list[TagRead])
async def list_tags(
    skip: int = 0,
    limit: int = Query(default=20, le=100),
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_session),
) ->list[Tag]:
    stmt = (select(Tag)
            .where(Tag.user_id == current_user_id)
            .offset(skip).limit(limit)
            .order_by(Tag.created_at.desc()))
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int,
    current_user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_session)
) -> None:
    tag = await db.get(Tag, tag_id)
    if tag is None or tag.user_id != current_user_id:
        raise HTTPException(404, "Tag not found")
    await db.delete(tag)
    await db.commit()
    return None