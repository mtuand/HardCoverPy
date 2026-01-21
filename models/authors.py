from typing import Optional
from pydantic import BaseModel, ConfigDict

class AuthorModel(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    users_count: Optional[int] = None
    books_count: Optional[int] = None
    location: Optional[str] = None
    born_date: Optional[str] = None
    death_date: Optional[str] = None
    is_lgbtq: Optional[bool] = None
    is_bipoc: Optional[bool] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )