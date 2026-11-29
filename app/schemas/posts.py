from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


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
