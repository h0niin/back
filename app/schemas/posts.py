from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class PostUpdate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=50)] | None = None
    body: Annotated[str, Field(min_length=1, max_length=1000)] | None = None

class PostCreate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=50)]
    body: Annotated[str, Field(min_length=1, max_length=1000)]

class PostBodyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    post_id: int
    title: Annotated[str, Field(min_length=1, max_length=50)]
    body: Annotated[str, Field(min_length=1, max_length=1000)]
    user_id: int
    views: int
    upvotes: int
    downvotes: int

class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    post_id: int
    title: Annotated[str, Field(min_length=1, max_length=50)]
    len_body: int
    user_id: int
    views: int
    upvotes: int
    downvotes: int
