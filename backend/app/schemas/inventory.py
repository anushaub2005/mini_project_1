from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional


class InventoryResponse(BaseModel):
    id: int
    product_id: str
    current_stock: int = 0
    quantity: int = 0
    safety_stock: Optional[int] = 10
    reorder_point: Optional[int] = 20
    lead_time_days: Optional[int] = 7
    last_updated: Optional[datetime] = None
    incoming_stock: int = 0
    product_name: Optional[str] = None
    category: Optional[str] = None
    reorder_level: Optional[int] = 20
    status: Optional[str] = "normal"

    @model_validator(mode="before")
    def sync_quantities(cls, values):
        if isinstance(values, dict):
            if "current_stock" in values and "quantity" not in values:
                values["quantity"] = values["current_stock"]
            elif "quantity" in values and "current_stock" not in values:
                values["current_stock"] = values["quantity"]
        return values

    class Config:
        from_attributes = True


class LowStockResponse(BaseModel):
    product_id: str
    product_name: Optional[str] = None
    current_stock: int = 0
    quantity: int = 0
    reorder_level: int = 20
    reorder_point: Optional[int] = 20
    safety_stock: Optional[int] = 10
    status: Optional[str] = "warning"
    shortage: int = 0

    @model_validator(mode="before")
    def sync_quantities(cls, values):
        if isinstance(values, dict):
            if "current_stock" in values and "quantity" not in values:
                values["quantity"] = values["current_stock"]
            elif "quantity" in values and "current_stock" not in values:
                values["current_stock"] = values["quantity"]
        return values

    class Config:
        from_attributes = True


class RestockRecommendation(BaseModel):
    id: Optional[int] = None
    product_id: str
    current_stock: int = 0
    forecasted_demand: float = 0.0
    predicted_demand: float = 0.0
    safety_stock: int = 10
    reorder_point: float = 0.0
    recommended_quantity: int = 0
    recommended_qty: int = 0
    estimated_shortage: float = 0.0
    excess_inventory: Optional[float] = 0.0
    expected_stockout_days: Optional[int] = 30
    created_at: Optional[datetime] = None
    generated_at: Optional[datetime] = None

    @model_validator(mode="before")
    def sync_fields(cls, values):
        if isinstance(values, dict):
            if "forecasted_demand" in values and "predicted_demand" not in values:
                values["predicted_demand"] = values["forecasted_demand"]
            elif "predicted_demand" in values and "forecasted_demand" not in values:
                values["forecasted_demand"] = values["predicted_demand"]
            if "recommended_quantity" in values and "recommended_qty" not in values:
                values["recommended_qty"] = values["recommended_quantity"]
            elif "recommended_qty" in values and "recommended_quantity" not in values:
                values["recommended_quantity"] = values["recommended_qty"]
        return values

    class Config:
        from_attributes = True
