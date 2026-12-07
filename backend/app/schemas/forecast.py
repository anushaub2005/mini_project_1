from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ForecastRequest(BaseModel):
    product_id: str
    horizon: Optional[int] = 30
    override_price: Optional[float] = None
    override_discount: Optional[float] = None
    override_promotion: Optional[int] = None


class DailyForecast(BaseModel):
    date: str
    predicted_demand: float


class ForecastResponse(BaseModel):
    id: int
    product_id: str
    generated_at: Optional[datetime] = None
    forecast_7: float
    forecast_15: float
    forecast_30: float
    model_used: str
    daily_forecast: Optional[List[DailyForecast]] = None
    horizon_days: int

    class Config:
        from_attributes = True
