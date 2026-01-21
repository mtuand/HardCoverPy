from typing import Optional
from pydantic import BaseModel, ConfigDict
from .books import BookModel
from .characters import CharacterModel

class BookCharactersModel(BaseModel):
    book: Optional[BookModel] = None
    book_id: Optional[int] = None
    character: Optional["CharacterModel"] = None
    character_id: Optional[int] = None
    only_mentioned: Optional[bool] = None
    spoiler: Optional[bool] = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore"
    )