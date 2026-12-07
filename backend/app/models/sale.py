from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, index=True, nullable=False)
    sale_date = Column(Date, nullable=False, index=True)
    quantity_sold = Column(Integer, nullable=False, default=0)
    unit_price = Column(Float, nullable=False, default=0.0)
    selling_price = Column(Float, nullable=False, default=0.0)
    discount_pct = Column(Float, default=0.0)
    revenue = Column(Float, nullable=False, default=0.0)
    is_holiday = Column(Integer, default=0)
    is_promotion = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
