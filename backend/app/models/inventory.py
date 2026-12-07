from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, unique=True, index=True, nullable=False)
    current_stock = Column(Integer, default=0)
    reorder_point = Column(Integer, default=20)
    safety_stock = Column(Integer, default=10)
    lead_time_days = Column(Integer, default=7)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    @property
    def quantity(self):
        return self.current_stock

    @quantity.setter
    def quantity(self, value):
        self.current_stock = value

    @property
    def incoming_stock(self):
        return 0
