from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from authors import AuthorModel
from contributions import ContributionModel

class BookModel(BaseModel):
    id: Optional[int] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    rating: Optional[float] = None
    description: Optional[str] = None
    alternative_titles: Optional[List[str]] = None
    activities_count: Optional[int] = None
    release_date: Optional[date] = None
    pages: Optional[int] = None
    contributions: Optional[ContributionModel] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet
    
BookModel.model_rebuild()