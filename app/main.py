from fastapi import FastAPI
from scalar_fastapi import add_scalar_reference

from app.database import Base, engine
from app.routers import auth, posts, users

Base.metadata.create_all(bind=engine)

app = FastAPI()
add_scalar_reference(app)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
