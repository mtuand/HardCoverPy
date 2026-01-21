from pydantic import BaseModel, ConfigDict
from typing import Optional, List, TYPE_CHECKING
if TYPE_CHECKING:
    from .contributions import ContributionModel

class BookModel(BaseModel):
    id: Optional[int] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    rating: Optional[float] = None
    description: Optional[str] = None
    alternative_titles: Optional[List[str]] = None
    activities_count: Optional[int] = None
    release_date: Optional[str] = None
    pages: Optional[int] = None
    contributions: Optional["ContributionModel"] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )