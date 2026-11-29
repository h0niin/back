from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.posts import PostListOut


class UserUpdate(BaseModel):
    bio: Annotated[str, Field(min_length=1, max_length=100)]

class UserCreate(UserUpdate):
    name: Annotated[str, Field(min_length=1, max_length=20)]
    email: EmailStr

class UserOut(UserCreate):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    karma: int
    posts: list[PostListOut]
