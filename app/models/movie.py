from datetime import datetime
from typing import Optional

from sqlalchemy import ARRAY, Column, String
from sqlmodel import Field, SQLModel


class Movie(SQLModel, table=True):
    __tablename__ = "movies"

    id: Optional[int] = Field(default=None, primary_key=True)
    mdl_id: str = Field(index=True, unique=True)          # mydramalist's own numeric id, e.g. "11314"
    title: str
    thumbnail_url: Optional[str] = None
    genres: list[str] = Field(default_factory=list, sa_column=Column(ARRAY(String)))
    release_year: Optional[int] = None
    source_url: str = Field(unique=True, index=True)       # dedup key — re-running scrape.py checks this
    scraped_at: datetime = Field(default_factory=datetime.utcnow)