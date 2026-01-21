from typing import Optional
from pydantic import BaseModel, ConfigDict
from .books import BookModel
from .authors import AuthorModel

class ContributionModel(BaseModel):
    id: Optional[int] = None
    author: Optional["AuthorModel"] = None
    author_id: Optional[int] = None
    book: Optional["BookModel"] = None
    contributable_type: Optional[str] = None
    contribution: Optional[str] = None
    compilation: Optional[bool] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )