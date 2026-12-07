from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List


class SaleCreate(BaseModel):
    product_id: str
    sale_date: date
    quantity_sold: int
    unit_price: Optional[float] = None
    selling_price: Optional[float] = None
    discount_pct: Optional[float] = 0.0
    revenue: Optional[float] = None
    is_holiday: Optional[int] = 0
    is_promotion: Optional[int] = 0


class SaleResponse(BaseModel):
    id: int
    product_id: str
    sale_date: date
    quantity_sold: int
    unit_price: Optional[float] = None
    selling_price: Optional[float] = None
    discount_pct: Optional[float] = 0.0
    revenue: Optional[float] = None
    is_holiday: Optional[int] = 0
    is_promotion: Optional[int] = 0
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TopProduct(BaseModel):
    product_id: str
    name: Optional[str] = None
    total_quantity: int
    total_revenue: float


class SalesAnalytics(BaseModel):
    total_revenue: float = 0.0
    total_quantity: int = 0
    total_orders: int = 0
    recent_30d_revenue: Optional[float] = 0.0
    avg_daily_revenue: Optional[float] = 0.0
    top_products: List[TopProduct] = []
    by_category: List[dict] = []
    daily_trend: List[dict] = []
    daily_sales: List[dict] = []
    monthly_sales: List[dict] = []
