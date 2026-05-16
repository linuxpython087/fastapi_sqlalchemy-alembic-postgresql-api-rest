from fastapi import FastAPI, Response, status, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from connect import connect
from app.core.logging_config import get_logger
from random import randint
from typing import Optional, List
from config import load_config
from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)
logger = get_logger(__name__)



app = FastAPI(
    description="FastAPI course for building user interaction site",
    version="0.1.0",
    title="Tchalim",
)

@app.get('/')
def root():
    logger.info("Root endpoint called")
    return {'message': "Welcome"}


@app.get('/posts/', status_code=status.HTTP_200_OK, response_model=List[schemas.Post])
def get_posts(db: Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    return posts

@app.post('/posts/', status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db)):
    # print(post)
    post = post.model_dump()
    new_post = models.Post(**post)
    # print(post)
    # post['id'] =  randint(0, 100000)
    # my_posts.append(post)

    logger.info(
        f"Creating new post with title: {post['title']}"
    )
    # print(my_posts)
    db.add(new_post)

    db.commit()
    db.refresh(new_post)

    return new_post

@app.get('/posts/{id}', response_model=schemas.Post, status_code=status.HTTP_200_OK)
def get_posts(id:int, db: Session = Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    # post = find_post(id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Post witk id: {id} not found"

        )
    return post


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db)):

    post_query = db.query(models.Post).filter(models.Post.id == id)

    post = post_query.first()

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    post_query.delete(synchronize_session=False)

    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}", status_code=status.HTTP_202_ACCEPTED)
def update_post(
    id: int,
    post: schemas.PostCreate,
    db: Session = Depends(get_db)
):

    post_query = db.query(models.Post).filter(models.Post.id == id)

    existing_post = post_query.first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    updated_post = post.model_dump()

    post_query.update(updated_post, synchronize_session=False)

    db.commit()

    return {
        "message": f"Post with id {id} updated successfully"
    }




@app.patch("/posts/{id}")
def patch_post(
    id: int,
    post: schemas.PostPatch,
    db: Session = Depends(get_db)
):

    post_query = db.query(models.Post).filter(models.Post.id == id)

    existing_post = post_query.first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    updated_data = post.model_dump(exclude_unset=True)

    logger.info(
        f"Patching post {id} with data: {updated_data}"
    )

    post_query.update(updated_data, synchronize_session=False)

    db.commit()

    updated_post = post_query.first()

    return {
        "message": f"Post with id {id} patched successfully",
        "data": updated_post
    }

