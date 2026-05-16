from pydantic import BaseModel, Field, EmailStr, condecimal, Field, ConfigDict
from typing import Optional
from datetime import datetime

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
    model_config = ConfigDict(from_attributes=True)
    
class Post(BaseModel):
    id: int
    title: str
    content: str
    rating: int
    published: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PostPatch(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    published: Optional[bool] = None
    rating: Optional[int] = None


