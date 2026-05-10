from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.tag import TagRead


class CardCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)
    source_url: str | None = Field(default=None, max_length=2000)
    source_type: str | None = Field(default=None, max_length=50)
    tag_ids: list[int] = Field(default_factory=list)

class CardRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    title: str
    body: str
    source_url: str | None
    source_type: str | None
    chunked: bool
    created_at: datetime
    updated_at: datetime
    tags: list[TagRead] = []

class CardUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    body: str | None = Field(default=None, min_length=1)
    source_url: str | None = Field(default=None, max_length=2000)
    source_type: str | None = Field(default=None, max_length=50)
    tag_ids: list[int] | None = Field(default=None)