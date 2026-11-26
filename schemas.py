from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserUpdate(BaseModel):
    bio: Annotated[str, Field(min_length=1, max_length=100)]

class UserCreate(UserUpdate):
    name: Annotated[str, Field(min_length=1, max_length=20)]
    email: EmailStr

class PostUpdate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=50)]
    body: Annotated[str, Field(min_length=1, max_length=1000)]

class PostCreate(PostUpdate):
    user_id: int

class PostOut(PostCreate):
    model_config = ConfigDict(from_attributes=True)

    post_id: int
    upvotes: int
    downvotes: int
    views: int

class PostListOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: Annotated[str, Field(min_length=1, max_length=50)]
    len_body: int
    user_id: int
    post_id: int
    upvotes: int
    downvotes: int
    views: int

class UserOut(UserCreate):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    karma: int
    posts_count: int
    posts: list[PostListOut]
