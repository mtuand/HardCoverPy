from dataclasses import dataclass
from typing import List, Tuple, Optional

@dataclass
class QuerySpec:
    name: str
    root: str
    entity: str
    fields: List[str]
    filters: List[Tuple]
    order_by: Optional[List[Tuple]] = None
    distinct_on: Optional[List] = None
    limit: Optional[int] = None
    offset: Optional[int] = None