from __future__ import annotations

from fastapi import APIRouter, Depends, FastAPI

from app.models import ItemOut
from app.security import require_user
from app.services import ItemService

router = APIRouter(prefix="/items", tags=["items"])
app = FastAPI()
service = ItemService()


@router.post("/", response_model=ItemOut, operation_id="create_item", dependencies=[Depends(require_user)])
async def create_item(payload: object) -> ItemOut:
    return service.create(payload)


@router.get("/{item_id}", response_model=ItemOut)
def read_item(item_id: int) -> ItemOut:
    return service.read(item_id)


app.include_router(router, prefix="/api/v1")
