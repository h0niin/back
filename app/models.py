from __future__ import annotations

from sqlalchemy import ForeignKey, Text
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
    bio: Mapped[str] = mapped_column(Text, default="")
    karma: Mapped[int] = mapped_column(default=0)

    posts: Mapped[list[Post]] = relationship(back_populates="user", cascade="all, delete-orphan")

# support media attachment uploads
class Post(Base):
    __tablename__ = "posts"

    post_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(index=True)
    body: Mapped[str] = mapped_column(Text, default="")
    # move upvotes and downvotes to diff table (pair w unique user_id) once u can authenticate each /upvote call
    upvotes: Mapped[int] = mapped_column(default=0)
    downvotes: Mapped[int] = mapped_column(default=0)
    views: Mapped[int] = mapped_column(default=0)
    user_id: Mapped[int] =  mapped_column(ForeignKey("users.user_id"), index=True)

    user: Mapped[User] = relationship(back_populates="posts")

    @property
    def len_body(self) -> int:
        return len(self.body or "")
