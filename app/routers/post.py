from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from app.core.logging_config import get_logger
from typing import Optional, List
from .. import models, schemas,  oauth2
from ..database import  get_db
from sqlalchemy import or_, func

logger = get_logger(__name__)

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
    
)



@router.get(
    '/',
    status_code=status.HTTP_200_OK,
    response_model=List[schemas.PostWithVotes]
)
def get_posts(
    db: Session = Depends(get_db),
    limit: int = 10,
    skip: int = 0,
    search: Optional[str] = ""
):

    query = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote,
        models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id)

    if search:
        query = query.filter(
            or_(
                models.Post.title.ilike(f"%{search}%"),
                models.Post.content.ilike(f"%{search}%")
            )
        )

    results = query.offset(skip).limit(limit).all()


    formatted = [
        {
            "post": post,
            "votes": votes
        }
        for post, votes in results
    ]

    return formatted

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db), current_user = Depends(oauth2.get_current_user)):
    # print(post)
    
    post = post.model_dump()
    owner_id = current_user.id
    
    new_post = models.Post(**post)
    new_post.owner_id = owner_id

    logger.info(
        f"Creating new post with title: {post['title']}"
    )

    db.add(new_post)

    db.commit()
    db.refresh(new_post)

    return new_post


@router.get('/me', status_code=status.HTTP_200_OK, response_model=List[schemas.PostWithVotes])
def get_posts_for_user(db: Session = Depends(get_db), current_user = Depends(oauth2.get_current_user),
                       limit: int = 10,
    skip: int = 0,
    search: Optional[str] = ""
    ):
    query = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(
        models.Vote,
        models.Vote.post_id == models.Post.id, isouter=True
    ).group_by(models.Post.id).filter(models.Post.owner_id == current_user.id)
    if search:
        query = query.filter(
            or_(
                models.Post.title.ilike(f"%{search}%"),
                models.Post.content.ilike(f"%{search}%")
            )
        )

    query = query.order_by(models.Post.created_at.desc())
    
    posts = query.offset(skip).limit(limit).all()
    formated = [
        {
            "post": post,
            "votes": vote
        } for post, vote in posts

    ]
    return formated

@router.get(
    '/{id}',
    response_model=schemas.PostWithVotes,
    status_code=status.HTTP_200_OK
)
def get_post(
    id: int,
    db: Session = Depends(get_db),
    current_user = Depends(oauth2.get_current_user)
):

    result = db.query(
        models.Post,
        func.count(models.Vote.post_id).label("votes")
    ).join(
        models.Vote,
        models.Vote.post_id == models.Post.id,
        isouter=True
    ).filter(
        models.Post.id == id
    ).group_by(models.Post.id).first()

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    post, votes = result

    return {
        "post": post,
        "votes": votes
    }




@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db), current_user = Depends(oauth2.get_current_user)):

    post_query = db.query(models.Post).filter(models.Post.id == id)

    post = post_query.first()
    owner_id = current_user.id

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )
    
    if owner_id != post.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")
    

    post_query.delete(synchronize_session=False)

    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}", status_code=status.HTTP_202_ACCEPTED)
def update_post(
    id: int,
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user = Depends(oauth2.get_current_user)
):

    post_query = db.query(models.Post).filter(models.Post.id == id)
    owner_id = current_user.id

    existing_post = post_query.first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )
    if owner_id != existing_post.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")
    

    updated_post = post.model_dump()

    post_query.update(updated_post, synchronize_session=False)

    db.commit()

    return {
        "message": f"Post with id {id} updated successfully"
    }




@router.patch("/{id}")
def patch_post(
    id: int,
    post: schemas.PostPatch,
    db: Session = Depends(get_db),
    current_user = Depends(oauth2.get_current_user)
):

    post_query = db.query(models.Post).filter(models.Post.id == id)
    owner_id = current_user.id

    existing_post = post_query.first()

    if existing_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )
    if owner_id != existing_post.owner_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this post")
    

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

