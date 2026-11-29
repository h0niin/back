from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import select
from starlette.status import (
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_404_NOT_FOUND,
)

from app.database import SessionDep
from app.models import Post, User
from app.schemas.posts import PostCreate, PostListOut, PostOut, PostUpdate

router = APIRouter()

@router.post("", response_model=PostListOut, status_code=HTTP_201_CREATED)
def create_post(post: PostCreate, db: SessionDep):
    db_user = db.get(User, post.user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    db_post = Post(**post.model_dump())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

@router.get("/", response_model=list[PostListOut])
def list_posts(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), user_id: int = Query(0, ge=0), sort: str = Query("date", pattern=r"^(date|top)$")):
    query = select(Post)
    if user_id:
        db_user = db.get(User, user_id)
        if db_user:
            query = query.where(Post.user_id == user_id)
    if sort == "top":
        query = query.order_by(Post.downvotes - Post.upvotes)
    return db.scalars(query.offset(offset).limit(limit)).all()

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.views += 1
    db.commit()
    db.refresh(db_post)
    return db_post

@router.post("/{post_id}/upvote", response_model=dict)
def upvote(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.upvotes += 1
    db_post.user.karma += 1
    db.commit()
    db.refresh(db_post)
    return {"upvotes": db_post.upvotes, "karma": db_post.user.karma}

@router.post("/{post_id}/downvote", response_model=dict)
def downvote(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.downvotes += 1
    db_post.user.karma -= 1
    db.commit()
    db.refresh(db_post)
    return {"downvotes": db_post.downvotes, "karma": db_post.user.karma}

@router.put("/{post_id}", response_model=PostOut)
def update_post(post_id: int, post: PostUpdate, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    for key, val in post.model_dump(exclude_unset=True).items():
        setattr(db_post, key, val)
    db.commit()
    db.refresh(db_post)
    return db_post

@router.delete("/{post_id}", status_code=HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db.delete(db_post)
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)
