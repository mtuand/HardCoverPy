
from typing import Optional
from pydantic import BaseModel
from books import BookModel
from datetime import date

class EditionsModel(BaseModel):
    id: Optional[int] = None
    book: Optional[BookModel] = None
    book_id: Optional[int] = None
    edition_format: Optional[str] = None
    edition_information: Optional[str] = None
    isbn_10: Optional[str] = None
    isbn_13: Optional[str] = None
    release_date: Optional[date] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    users_count: Optional[int] = None
    users_read_count: Optional[int] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet