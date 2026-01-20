from pydantic import BaseModel
from typing import Optional

class UserModel(BaseModel):
    id: int
    username: Optional[str] = None
    books_count: Optional[int] = None
    followers_count: Optional[int] = None
    followed_users_count: Optional[int] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet
