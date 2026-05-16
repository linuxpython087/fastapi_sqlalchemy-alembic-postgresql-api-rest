from pydantic import BaseModel, Field, EmailStr, condecimal, Field, ConfigDict
from typing import Optional
from datetime import datetime
from pydantic.types import conint

class UserBase(BaseModel):
    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=72
    )


class UserCreate(UserBase):
    pass

class UserOut(BaseModel):
    id: int
    email: str
    model_config = ConfigDict(from_attributes=True)




class PostBase(BaseModel):
    title: str = Field(
        title="Title of the post that you create"
    )
    content: str = Field(
        title="Content of the post"
    )
    published: bool = True
    rating: Optional[int] = 0


class PostCreate(PostBase):
    pass
    
class Post(BaseModel):
    id: int
    title: str
    content: str
    rating: int
    published: bool
    created_at: datetime
    owner_id: int
    owner: UserOut

    model_config = ConfigDict(from_attributes=True)


class PostPatch(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    published: Optional[bool] = None
    rating: Optional[int] = None






class UserLogin(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    model_config = ConfigDict(from_attributes=True)

class TokenData(BaseModel):
    id: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)




class Vote(BaseModel):
    post_id: int
    dir: conint(le=1)
    model_config = ConfigDict(from_attributes=True)


class PostWithVotes(BaseModel):
    post: Post
    votes: int