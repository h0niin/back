from fastapi import FastAPI, HTTPException, Query, Response
from scalar_fastapi import add_scalar_reference
from sqlalchemy import select
from starlette.status import (
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_404_NOT_FOUND,
    HTTP_409_CONFLICT,
)

from database import Post, SessionDep, User
from schemas import PostCreate, PostListOut, PostOut, PostUpdate, UserCreate, UserOut, UserUpdate

app = FastAPI()
add_scalar_reference(app)

@app.post("/users", response_model=UserOut, status_code=HTTP_201_CREATED)
def create_user(user: UserCreate, db: SessionDep):
    dupli = db.scalar(select(User).where(User.email == user.email))
    if dupli:
        raise HTTPException(status_code=HTTP_409_CONFLICT, detail="Email already registered!")
    db_user = User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/", response_model=list[UserOut])
def list_users(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)):
    return db.scalars(select(User).offset(offset).limit(limit)).all()

@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, db:SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    return db_user

@app.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, user: UserUpdate, db:SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    for key, val in user.model_dump(exclude_unset=True).items():
        setattr(db_user, key, val)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.delete("/users/{user_id}", status_code=HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: SessionDep):
    db_user = db.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    db.delete(db_user)
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)

@app.post("/posts", response_model=PostListOut, status_code=HTTP_201_CREATED)
def create_post(post: PostCreate, db: SessionDep):
    db_user = db.get(User, post.user_id)
    if not db_user:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="User not Found!")
    db_post = Post(**post.model_dump())
    db.add(db_post)
    db_user.posts_count += 1
    db.commit()
    db.refresh(db_post)
    return db_post

@app.get("/posts/", response_model=list[PostListOut])
def list_posts(db: SessionDep, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), user_id: int = Query(0, ge=0), sort: str = Query("date", pattern=r"^(date|top)$")):
    query = select(Post)
    if user_id:
        db_user = db.get(User, user_id)
        if db_user:
            query = query.where(Post.user_id == user_id)
    if sort == "top":
        query = query.order_by(Post.downvotes - Post.upvotes)
    return db.scalars(query.offset(offset).limit(limit)).all()

@app.get("/posts/{post_id}", response_model=PostOut)
def get_post(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.views += 1
    db.commit()
    db.refresh(db_post)
    return db_post

@app.post("/posts/{post_id}/upvote", response_model=dict)
def upvote(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.upvotes += 1
    db_post.user.karma += 1
    db.commit()
    db.refresh(db_post)
    return {"upvotes": db_post.upvotes, "karma": db_post.user.karma}

@app.post("/posts/{post_id}/downvote", response_model=dict)
def downvote(post_id: int, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db_post.downvotes += 1
    db_post.user.karma -= 1
    db.commit()
    db.refresh(db_post)
    return {"downvotes": db_post.downvotes, "karma": db_post.user.karma}

@app.put("/posts/{post_id}", response_model=PostOut)
def update_post(post_id: int, post: PostUpdate, db:SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    for key, val in post.model_dump(exclude_unset=True).items():
        setattr(db_post, key, val)
    db.commit()
    db.refresh(db_post)
    return db_post

@app.delete("/posts/{post_id}", status_code=HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: SessionDep):
    db_post = db.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail="Post not Found!")
    db.delete(db_post)
    db_post.user.posts_count -= 1
    db.commit()
    return Response(status_code=HTTP_204_NO_CONTENT)
