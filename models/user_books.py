from typing import Optional
from pydantic import BaseModel
from books import BookModel
from editions import EditionsModel

class UserBookStatusModel(BaseModel):
    status: str

class UserBooksModel(BaseModel):
    user_id: Optional[str] = None
    book: Optional[BookModel] = None
    book_id: Optional[int] = None
    rating: Optional[float] = None
    read_count: Optional[int] = None
    review: Optional[str] = None
    user_book_status: Optional[UserBookStatusModel] = None
    edition: Optional[EditionsModel] = None
    edition_id: Optional[int] = None
    likes_count: Optional[int] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet