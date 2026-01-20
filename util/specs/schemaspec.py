from pydantic import BaseModel
from .entityspec import EntitySpec
from .rootspec import RootSpec

class SchemaSpec(BaseModel):
    version: str
    entities: dict[str, EntitySpec]
    roots: dict[str, RootSpec]