from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from starlette.status import (
    HTTP_201_CREATED,
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_409_CONFLICT,
)

from app.auth import (
    CurrUserDep,
    create_access_token,
    get_pwd_hash,
    verify_pwd_hash,
)
from app.config import settings
from app.database import SessionDep
from app.models import User
from app.schemas.token import Token
from app.schemas.users import UserCreate, UserOut

router = APIRouter()

@router.post("/register", response_model=UserOut, status_code=HTTP_201_CREATED)
def register(user: UserCreate, db: SessionDep):
    dupli = db.scalar(select(User).where(func.lower(User.email) == user.email.lower()))
    if dupli:
        raise HTTPException(status_code=HTTP_409_CONFLICT, detail="Email alredy regsitered!")
    hashed_password=get_pwd_hash(user.password)
    db_user = User(
        name=user.name,
        email=user.email.lower(),
        bio=user.bio,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: SessionDep):
    db_user = db.scalar(select(User).where(func.lower(User.email) == form_data.username.lower()))
    if not db_user or not verify_pwd_hash(form_data.password, db_user.hashed_password):
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="incorect email or paswd!")
    if db_user.banned:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="user was BANED!")

    access_token = create_access_token(
        data={"sub": str(db_user.user_id)},
        expires_delta=timedelta(minutes=settings.access_token_expire_mins)
    )
    return Token(access_token=access_token, token_type="bearer")

@router.get("/me", response_model=UserOut)
def get_me(curr_user: CurrUserDep, db: SessionDep):
    return curr_user
