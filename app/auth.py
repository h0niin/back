from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN

from app.config import settings
from app.database import SessionDep
from app.models import User
from app.schemas.token import TokenData

# PASSWORD HASHING

pwd_hash = PasswordHash.recommended()

def get_pwd_hash(password: str) -> str:
    return pwd_hash.hash(password)

def verify_pwd_hash(plain_password: str, hashed_password: str) -> bool:
    return pwd_hash.verify(plain_password, hashed_password)

# JWT ACCESS TOKEN

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(UTC) + (expires_delta if expires_delta is not None else timedelta(minutes=settings.access_token_expire_mins))
    payload = data.copy() # copy to prevent mutating org dict
    payload.update({"iat":datetime.now(UTC), "exp":expire})
    encoded_jwt = jwt.encode(payload=payload, key=settings.secret_key.get_secret_value(), algorithm=settings.algorithm)
    return encoded_jwt

def verify_access_token(token: str) -> TokenData:
    # return user_id ("sub") if valid else return None
    try:
        payload = jwt.decode(jwt=token, key=settings.secret_key.get_secret_value(), algorithms=[settings.algorithm])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="inva1id token", headers={"WWW-Authenticate":"Bearer"})
        # valid integer?
        try:
            user_id_int = int(user_id)
        except (TypeError, ValueError):
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="inva2id token", headers={"WWW-Authenticate":"Bearer"})
        return TokenData(user_id=user_id_int)
    except jwt.PyJWTError:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="inva3id token", headers={"WWW-Authenticate":"Bearer"})

# AUTH DEPENDENCIES

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")
TokenDep = Annotated[str, Depends(oauth2_schema)]

def get_current_user(db: SessionDep, token: TokenDep) -> User:
    token_data = verify_access_token(token) # user_id
    user = db.get(User, token_data.user_id)
    if not user:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not foudn!")
    if user.banned:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="User was BANNED!")

    return user

CurrUserDep = Annotated[User, Depends(get_current_user)]
