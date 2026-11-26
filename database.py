from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy import ForeignKey, Text, create_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
    sessionmaker,
)

engine = create_engine("sqlite:///reddit.db", connect_args={"check_same_thread": False})
sessionLocal = sessionmaker(bind=engine, autoflush=False)

def get_db():
    with sessionLocal() as db:
        yield db

SessionDep = Annotated[Session, Depends(get_db)]

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(index=True)
    email: Mapped[str] = mapped_column(unique=True)
    bio: Mapped[str] = mapped_column(Text, default="")
    karma: Mapped[int] = mapped_column(default=0)

    posts: Mapped[list[Post]] = relationship(back_populates="user", cascade="all, delete-orphan")

    @property
    def posts_count(self) -> int:
        return len(self.posts)


class Post(Base):
    __tablename__ = "posts"

    post_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(index=True)
    body: Mapped[str] = mapped_column(Text, default="")
    upvotes: Mapped[int] = mapped_column(default=0)
    downvotes: Mapped[int] = mapped_column(default=0)
    views: Mapped[int] = mapped_column(default=0)
    user_id: Mapped[int] =  mapped_column(ForeignKey("users.user_id"), index=True)

    user: Mapped[User] = relationship(back_populates="posts")

    @property
    def len_body(self) -> int:
        return len(self.body or "")

Base.metadata.create_all(bind=engine)
