from typing import Optional

from pydantic import field_validator, model_validator
from sqlmodel import SQLModel, Field


# ── Database Table Model ──────────────────────────────────
class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    on_sale: bool = False
    added_by: Optional[str] = Field(default=None, max_length=50)
    updated_by: Optional[str] = Field(default=None, max_length=50)


# ── Request Schema (Create) ───────────────────────────────
class ItemCreate(SQLModel):
    title: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)
    on_sale: bool = False

    @field_validator("title", mode="before")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Field cannot be blank or whitespace")
        return v.strip()


# ── Request Schema (Update) ───────────────────────────────
class ItemUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    price: Optional[float] = Field(default=None, gt=0)
    on_sale: Optional[bool] = None  # ← was defaulting to False, wrong for partial update
    updated_by: str = Field(min_length=1, max_length=50)  # always required on update

    @field_validator("title", "updated_by", mode="before")
    @classmethod
    def not_blank(cls, v: str) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("Field cannot be blank or whitespace")
        return v.strip() if v else v

    @model_validator(mode="after")
    def at_least_one_field_updated(self):
        if all(v is None for v in [self.title, self.price, self.on_sale]):
            raise ValueError("At least one field (title, price, on_sale) must be provided for update")
        return self


# ── Response Schema ───────────────────────────────────────
class ItemResponse(SQLModel):
    id: int
    title: str
    price: float
    on_sale: bool
    added_by: Optional[str] = None
    updated_by: Optional[str] = None
