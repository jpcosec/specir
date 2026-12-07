from __future__ import annotations

from pydantic import BaseModel


class ItemIn(BaseModel):
    name: str = ""
    qty: int = 1


class ItemOut(BaseModel):
    id: int = 0
    name: str = ""
    qty: int = 1
