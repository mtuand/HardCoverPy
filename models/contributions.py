from typing import Optional
from pydantic import BaseModel
from books import BookModel
from authors import AuthorModel

class ContributionModel(BaseModel):
    id: Optional[int] = None
    author: Optional[AuthorModel] = None
    author_id: Optional[int] = None
    book: Optional[BookModel] = None
    contributable_type: Optional[str] = None
    contribution: Optional[str] = None
    compilation: Optional[bool] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet

ContributionModel.model_rebuild()