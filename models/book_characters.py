from typing import Optional
from pydantic import BaseModel
from books import BookModel
from characters import CharacterModel

class BookCharactersModel(BaseModel):
    book: Optional[BookModel] = None
    book_id: Optional[int] = None
    character: Optional[CharacterModel] = None
    character_id: Optional[int] = None
    only_mentioned: Optional[bool] = None
    spoiler: Optional[bool] = None

    class Config:
        extra = "ignore"  # ignore fields we don’t know about yet
BookCharactersModel.model_rebuild()