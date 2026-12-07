from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, index=True, nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    forecast_7 = Column(Float, default=0)
    forecast_15 = Column(Float, default=0)
    forecast_30 = Column(Float, default=0)
    model_used = Column(String, default="ml_model")
    daily_forecast = Column(Text, nullable=True)
    horizon_days = Column(Integer, default=30)
    mae = Column(Float, nullable=True)
    rmse = Column(Float, nullable=True)
    r2 = Column(Float, nullable=True)
    wmape = Column(Float, nullable=True)
