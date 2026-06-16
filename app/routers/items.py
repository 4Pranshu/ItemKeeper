from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.database import get_session
from app.dependencies import get_current_user
from app.models.item import ItemCreate, ItemResponse, ItemUpdate
from app.models.user import User
from app.services import item_service

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemCreate,
                      session: Session = Depends(get_session),
                      current_user: User = Depends(get_current_user)):
    return item_service.create_item(item, session, current_user)


@router.get("/", response_model=list[ItemResponse])
async def get_items(session: Session = Depends(get_session)):
    return item_service.get_all_items(session)


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, session: Session = Depends(get_session)):
    return item_service.get_item_by_id(item_id, session)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int, session: Session = Depends(get_session),
                      current_user: User = Depends(get_current_user)):
    item_service.delete_item(item_id, session)


@router.patch("/{item_id}", status_code=status.HTTP_202_ACCEPTED, response_model=ItemResponse)
async def update_item(item_id: int, item: ItemUpdate, session: Session = Depends(get_session),
                      current_user: User = Depends(get_current_user)):
    return item_service.update_item(item_id, item, session)
