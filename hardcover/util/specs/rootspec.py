from typing import List, Literal, Tuple, Optional
from pydantic import BaseModel

class RootSpec(BaseModel):
    name: str                  # "me", "users", "user_books"
    entity: str                # "user", "book"
    cardinality: Literal["single", "list"]

    # Capabilities
    supports_where: bool = False
    supports_limit: bool = False
    supports_offset: bool = False
    supports_order_by: bool = False
    supports_distinct_on: bool = False

    # Optional constraints
    max_limit: Optional[int] = None
