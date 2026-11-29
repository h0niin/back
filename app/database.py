from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Session,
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
