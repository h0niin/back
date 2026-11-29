from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import select
from starlette.status import (
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
)

from app.database import SessionDep
from app.models import User
from app.schemas.users import UserCreate, UserOut, UserUpdate

router = APIRouter()


@router.post("", response_model=UserOut, status_code=HTTP_201_CREATED)
def create_user(user: UserCreate, db: SessionDep):
    dupli = db.scalar(select(User).where(User.email == user.email))
    if dupli:
        raise HTTPException(status_code=HTTP_409_CONFLICT, detail="Email already registered!")
    db_user = User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/", response_model=list[UserOut])
def list_users(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    return db.scalars(select(User).offset(offset).limit(limit)).all()

@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db:SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    return db_user

@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, user: UserUpdate, db:SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    for key, val in user.model_dump(exclude_unset=True).items():
        setattr(db_user, key, val)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}", status_code=HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    db.delete(db_user)
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)
