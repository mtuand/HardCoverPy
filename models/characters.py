from typing import List, Optional
from pydantic import BaseModel


class CharacterModel(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    biography: Optional[str] = None
    books_count: Optional[int] = None
    canonical: Optional[List["CharacterModel"]] = None
    canonical_id: Optional[int] = None
    has_disability: Optional[bool] = None
    is_lgbtq: Optional[bool] = None
    is_poc: Optional[bool] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet

CharacterModel.model_rebuild()