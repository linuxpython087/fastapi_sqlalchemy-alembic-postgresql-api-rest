from fastapi import FastAPI
from app.core.logging_config import get_logger
from . import models
from .database import engine


models.Base.metadata.create_all(bind=engine)
logger = get_logger(__name__)

from .routers import post, user, auth, vote

app = FastAPI(
    description="FastAPI course for building user interaction site",
    version="0.1.0",
    title="Tchalim",
)


app.include_router(post.router)

app.include_router(user.router)

app.include_router(vote.router)

app.include_router(auth.router)
@app.get('/')
def root():
    logger.info("Root endpoint called")
    return {'message': "Welcome"}

