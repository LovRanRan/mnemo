from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.models.card import Card
    from app.models.tag import Tag


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    password_hash: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    cards: Mapped[list["Card"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
        )
    tags: Mapped[list["Tag"]] = relationship(
        back_populates="user", 
        cascade="all, delete-orphan"
        )