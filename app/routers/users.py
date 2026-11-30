from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import select
from starlette.status import (
    HTTP_204_NO_CONTENT,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
)

from app.auth import CurrUserDep
from app.database import SessionDep
from app.models import User
from app.schemas.users import UserOut, UserUpdate

router = APIRouter()

# PUBLIC
@router.get("/", response_model=list[UserOut])
def list_users(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    return db.scalars(select(User).offset(offset).limit(limit)).all()

# PUBLIC
@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db:SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    return db_user

# PRIVATE
@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, user: UserUpdate, db:SessionDep, curr_user: CurrUserDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    if (db_user.user_id != curr_user.user_id):
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="YOU cant update other USERS!")
    for key, val in user.model_dump(exclude_unset=True).items():
        setattr(db_user, key, val)
    db.commit()
    db.refresh(db_user)
    return db_user

# PRIVATE
@router.delete("/{user_id}", status_code=HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: SessionDep, curr_user: CurrUserDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    if (db_user.user_id != curr_user.user_id):
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="YOU cant dlelete other USERS!")
    db.delete(db_user)
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)

# ADMIN-ONLY (later)
@router.post("/{user_id}/ban", response_model=UserOut)
def ban_user(user_id: int, db: SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    db_user.banned = True
    db.commit()
    db.refresh(db_user)
    return db_user
