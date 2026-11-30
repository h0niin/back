from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import select
from starlette.status import (
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
)

from app.auth import CurrUserDep
from app.database import SessionDep
from app.models import Post, User, Vote
from app.schemas.posts import PostBodyOut, PostCreate, PostOut, PostUpdate

router = APIRouter()

# PRIVATE
@router.post("", response_model=PostOut, status_code=HTTP_201_CREATED)
def create_post(post: PostCreate, db: SessionDep, curr_user: CurrUserDep):
    db_post = Post(
        title=post.title,
        body=post.body,
        user_id=curr_user.user_id
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

# PUBLIC
@router.get("/", response_model=list[PostOut])
def list_posts(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), user_id: int = Query(0, ge=0), sort: str = Query("date", pattern=r"^(date|top)$")):
    query = select(Post)
    if user_id:
        db_user = db.get(User, user_id)
        if db_user:
            query = query.where(Post.user_id == user_id)
    if sort == "top":
        query = query.order_by(Post.downvotes - Post.upvotes)
    return db.scalars(query.offset(offset).limit(limit)).all()

# PUBLIC
@router.get("/{post_id}", response_model=PostBodyOut)
def get_post(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.views += 1
    db.commit()
    db.refresh(db_post)
    return db_post

# PRIVATE
@router.post("/{post_id}/upvote", response_model=dict)
def upvote(post_id: int, db:SessionDep, curr_user: CurrUserDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")

    prev_vote = db.get(Vote, (curr_user.user_id, post_id))
    prev_value = prev_vote.value if prev_vote else 0
    if prev_value == 1:
        return {"detail": "user had already upvoted!"}

    if not prev_vote:
        db.add(Vote(user_id=curr_user.user_id, post_id=post_id, value=1))
    else:
        prev_vote.value = 1

    db_post.upvotes += 1
    if prev_value == -1:
        db_post.downvotes -= 1
    db_post.user.karma += 1 - prev_value

    db.commit()
    db.refresh(db_post)
    return {"upvotes": db_post.upvotes, "karma": db_post.user.karma}

# PRIVATE
@router.post("/{post_id}/downvote", response_model=dict)
def downvote(post_id: int, db:SessionDep, curr_user: CurrUserDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")

    prev_vote = db.get(Vote, (curr_user.user_id, post_id))
    prev_value = prev_vote.value if prev_vote else 0
    if prev_value == -1:
        return {"detail": "user had already downvoted!"}

    if not prev_vote:
        db.add(Vote(user_id=curr_user.user_id, post_id=post_id, value=-1))
    else:
        prev_vote.value = -1

    db_post.downvotes += 1
    if prev_value == 1:
        db_post.upvotes -= 1
    db_post.user.karma += 1 - prev_value

    db.commit()
    db.refresh(db_post)
    return {"downvotes": db_post.downvotes, "karma": db_post.user.karma}

# PRIVATE
@router.put("/{post_id}", response_model=PostBodyOut)
def update_post(post_id: int, post: PostUpdate, db:SessionDep, curr_user: CurrUserDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    if db_post.user_id != curr_user.user_id:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="YOU cant edit other's POST!")
    for key, val in post.model_dump(exclude_unset=True).items():
        setattr(db_post, key, val)
    db.commit()
    db.refresh(db_post)
    return db_post

# PRIVATE
@router.delete("/{post_id}", status_code=HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: SessionDep, curr_user: CurrUserDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    if db_post.user_id != curr_user.user_id:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="YOU cant dletee other's POST!")
    db.delete(db_post)
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)

# ADMIN-ONLY (later)
@router.post("/{post_id}/ban", response_model=PostOut)
def ban_user(post_id: int, db: SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.banned = True
    db.commit()
    db.refresh(db_post)
    return db_post
