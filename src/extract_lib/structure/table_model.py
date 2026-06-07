from dataclasses import dataclass
from typing import Optional


@dataclass
class Cell:
    row_header: str
    col_header: str
    value: str
    page: Optional[int] = None
    table_number: Optional[int] = None
