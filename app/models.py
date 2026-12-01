from __future__ import annotations

from typing import Annotated

from sqlalchemy import Boolean, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.database import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(index=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str] = mapped_column(String(200))
    bio: Mapped[str] = mapped_column(Text, default="")
    karma: Mapped[int] = mapped_column(default=0)
    banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Should deleting a user delete all their posts or should they remain under <deleted-account>?
    posts: Mapped[list[Post]] = relationship(back_populates="user", cascade="all, delete-orphan")

# support media attachment uploads
class Post(Base):
    __tablename__ = "posts"

    post_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(index=True)
    body: Mapped[str] = mapped_column(Text, default="")
    upvotes: Mapped[int] = mapped_column(default=0)
    downvotes: Mapped[int] = mapped_column(default=0)
    views: Mapped[int] = mapped_column(default=0)
    user_id: Mapped[int] =  mapped_column(ForeignKey("users.user_id"), index=True)
    banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped[User] = relationship(back_populates="posts")

    @property
    def len_body(self) -> int:
        return len(self.body or "")

class Vote(Base):
    __tablename__ = "votes"

    user_id: Annotated[Mapped[int], mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True)]
    post_id: Annotated[Mapped[int], mapped_column(ForeignKey("posts.post_id", ondelete="CASCADE"), primary_key=True)]
    value: Annotated[Mapped[int], mapped_column(SmallInteger, nullable=False)]  # 1=upvote;-1=downvote
