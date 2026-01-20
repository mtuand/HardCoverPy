from typing import List, Tuple, Optional
from pydantic import BaseModel

class FieldSpec(BaseModel):
    name: str
    type: str                 # "int", "str", "object"

class EntitySpec(BaseModel):
    name: str                 # "user"
    fields: dict[str, FieldSpec]

    # Filter rules
    allowed_operators: dict[str, list[str]]  # by type