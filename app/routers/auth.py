

from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from connect import connect
from app.core.logging_config import get_logger
from random import randint
from typing import Optional, List
from config import load_config
from .. import models, schemas, utils, oauth2
from ..database import  get_db


logger = get_logger(__name__)

from fastapi import APIRouter, status, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import models, schemas, utils, oauth2
from ..database import get_db

router = APIRouter(
    tags=["Authentication"],
    prefix="/login"
)


@router.post("/", response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()


    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=f"Invalid credentials"

        )
    
    if not utils.verify(user_credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=f"Invalid credentials"

        )
    
    access_token = oauth2.create_access_toekn(data = {"user_id": user.id})
    
    return {"access_token": access_token, "token_type": "bearer"}


