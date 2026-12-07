from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional


class ProductCreate(BaseModel):
    product_id: str
    product_name: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = "General"
    unit_price: Optional[float] = 0.0
    description: Optional[str] = ""
    reorder_level: Optional[int] = 20
    initial_stock: Optional[int] = 0

    @model_validator(mode="before")
    def unify_name(cls, values):
        if isinstance(values, dict):
            if "name" in values and "product_name" not in values:
                values["product_name"] = values["name"]
            elif "product_name" in values and "name" not in values:
                values["name"] = values["product_name"]
        return values


class ProductUpdate(BaseModel):
    product_name: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    description: Optional[str] = None
    reorder_level: Optional[int] = None

    @model_validator(mode="before")
    def unify_name(cls, values):
        if isinstance(values, dict):
            if "name" in values and "product_name" not in values:
                values["product_name"] = values["name"]
            elif "product_name" in values and "name" not in values:
                values["name"] = values["product_name"]
        return values


class ProductResponse(BaseModel):
    id: int
    product_id: str
    product_name: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    description: Optional[str] = None
    reorder_level: int = 20
    current_stock: Optional[int] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @model_validator(mode="after")
    def sync_name(self):
        if not self.product_name and self.name:
            self.product_name = self.name
        elif not self.name and self.product_name:
            self.name = self.product_name
        return self

    class Config:
        from_attributes = True
