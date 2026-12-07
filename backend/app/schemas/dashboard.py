from pydantic import BaseModel, model_validator
from typing import Optional, List


class DashboardSummary(BaseModel):
    total_products: int = 0
    total_sales: int = 0
    total_revenue: float = 0.0
    total_inventory: int = 0
    low_stock_count: int = 0
    low_stock_products: int = 0
    predicted_demand: float = 0.0
    unread_alerts: int = 0

    @model_validator(mode="before")
    def sync_low_stock(cls, values):
        if isinstance(values, dict):
            if "low_stock_count" in values and "low_stock_products" not in values:
                values["low_stock_products"] = values["low_stock_count"]
            elif "low_stock_products" in values and "low_stock_count" not in values:
                values["low_stock_count"] = values["low_stock_products"]
        return values

    class Config:
        from_attributes = True


class SalesTrend(BaseModel):
    month: str
    year: Optional[int] = 2023
    total_revenue: float = 0.0
    total_quantity: int = 0
    order_count: Optional[int] = 0


class DemandTrend(BaseModel):
    date: str
    actual_demand: Optional[float] = None
    predicted_demand: Optional[float] = None
