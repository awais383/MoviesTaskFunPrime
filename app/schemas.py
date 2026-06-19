from typing import List, Optional

from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MovieRead(BaseModel):
    id: int
    mdl_id: str
    title: str
    thumbnail_url: Optional[str] = None
    genres: List[str] = []
    release_year: Optional[int] = None
    source_url: str

    class Config:
        from_attributes = True


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    genres: Optional[List[str]] = None