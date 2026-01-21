
from typing import Optional
from pydantic import BaseModel, ConfigDict
from .books import BookModel

class EditionsModel(BaseModel):
    id: Optional[int] = None
    book: Optional["BookModel"] = None
    book_id: Optional[int] = None
    edition_format: Optional[str] = None
    edition_information: Optional[str] = None
    isbn_10: Optional[str] = None
    isbn_13: Optional[str] = None
    release_date: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    users_count: Optional[int] = None
    users_read_count: Optional[int] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )