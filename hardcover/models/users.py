from pydantic import BaseModel, ConfigDict
from typing import Optional

class UserModel(BaseModel):
    id: int
    username: Optional[str] = None
    books_count: Optional[int] = None
    followers_count: Optional[int] = None
    followed_users_count: Optional[int] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )