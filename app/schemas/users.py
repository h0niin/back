from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.posts import PostOut


class UserUpdate(BaseModel):
    bio: Annotated[str, Field(min_length=1, max_length=100)]

class UserCreate(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=20)]
    email: EmailStr
    # add more secure requiremnts to password
    password: Annotated[str, Field(min_length=8)]
    bio: Annotated[str, Field(min_length=1, max_length=100)]

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    name: Annotated[str, Field(min_length=1, max_length=20)]
    email: EmailStr
    bio: Annotated[str, Field(min_length=1, max_length=100)]
    karma: int
    posts: list[PostOut]
