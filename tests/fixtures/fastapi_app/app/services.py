from __future__ import annotations

from typing import Any


class ItemService:
    def create(self, item: Any) -> Any:
        return item

    def read(self, item_id: int) -> Any:
        return {"id": item_id}
