from typing import Optional
from pydantic import BaseModel
from datetime import date

class AuthorModel(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    users_count: Optional[int] = None
    books_count: Optional[int] = None
    location: Optional[str] = None
    born_date: Optional[date] = None
    death_date: Optional[date] = None
    is_lgbtq: Optional[bool] = None
    is_bipoc: Optional[bool] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet