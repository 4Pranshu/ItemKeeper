from sqlmodel import Session, select

from app.exceptions import ItemNotFoundError
from app.models.item import Item, ItemCreate, ItemResponse, ItemUpdate
from app.models.user import User


def create_item(item: ItemCreate, session: Session, current_user: User) -> ItemResponse:
    db_item = Item(
        title=item.title,
        price=item.price,
        on_sale=item.on_sale,
        added_by=current_user.username
    )
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return ItemResponse.model_validate(db_item)


def get_all_items(session: Session) -> list[ItemResponse]:
    items = session.exec(select(Item)).all()
    return [ItemResponse.model_validate(item) for item in items]


def get_item_by_id(item_id: int, session: Session) -> ItemResponse:
    item = session.get(Item, item_id)
    if not item:
        raise ItemNotFoundError(item_id)
    return ItemResponse.model_validate(item)


def delete_item(item_id: int, session: Session) -> None:
    item = session.get(Item, item_id)
    if not item:
        raise ItemNotFoundError(item_id)
    session.delete(item)
    session.commit()


def update_item(item_id: int, updated_data: ItemUpdate, session: Session) -> ItemResponse:
    curr_item = session.get(Item, item_id)
    if not curr_item:
        raise ItemNotFoundError(item_id)

    # get only the fields user sent, ignore unset fields
    updated_fields = updated_data.model_dump(exclude_unset=True)

    # apply each field to the existing item
    for key, value in updated_fields.items():
        setattr(curr_item, key, value)

    session.commit()
    session.refresh(curr_item)
    return ItemResponse.model_validate(curr_item)
