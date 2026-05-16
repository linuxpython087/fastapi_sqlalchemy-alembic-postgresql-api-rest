

from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session

from app.core.logging_config import get_logger
from typing import Optional, List

from .. import models, schemas, utils, oauth2
from ..database import  get_db


logger = get_logger(__name__)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

from typing import Optional

@router.get(
    "/",
    response_model=List[schemas.UserOut],
    status_code=status.HTTP_200_OK,
 
)
def get_users(
    db: Session = Depends(get_db),
    current_user = Depends(oauth2.get_current_user),
    limit: int = 10,
    skip: int = 0
):
    return db.query(models.User).offset(skip).limit(limit).all()
def get_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_users(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # print(post)
    
    
    hashed_password = utils.hash(user.password)
    user.password = hashed_password
    user = user.model_dump()
    new_user = models.User(**user)
    

    logger.info(
        f"Creating new user  with email: {user['email']}"
    )
    # print(my_posts)
    db.add(new_user)

    db.commit()
    db.refresh(new_user)

    return new_user





@router.get('/{id}', response_model=schemas.UserOut, status_code=status.HTTP_200_OK)
def get_user(id:int, db: Session = Depends(get_db), current_user = Depends(oauth2.get_current_user)):
    user = db.query(models.User).filter(models.User.id == id).first()
    # post = find_post(id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"user with id: {id} not found"

        )
    return user





@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_user(id:int, db: Session = Depends(get_db), current_user = Depends(oauth2.get_current_user)):
    user_query = db.query(models.User).filter(models.User.id == id)

    user = user_query.first()

    # post = find_post(id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"user with id: {id} not found"

        )
    if user.id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=f"You can't perform this request"

        )

    user_query.delete()
    db.commit()
    db.refresh
    return user







