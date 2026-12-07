from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class RestockRecommendation(Base):
    __tablename__ = "restock_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String, index=True, nullable=False)
    current_stock = Column(Integer, default=0)
    predicted_demand = Column(Float, default=0)
    safety_stock = Column(Integer, default=10)
    reorder_point = Column(Float, default=0)
    recommended_qty = Column(Integer, default=0)
    estimated_shortage = Column(Float, default=0)
    excess_inventory = Column(Float, default=0)
    expected_stockout_days = Column(Integer, nullable=True)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text, nullable=True)

    @property
    def created_at(self):
        return self.generated_at

    @property
    def forecasted_demand(self):
        return self.predicted_demand

    @property
    def recommended_quantity(self):
        return self.recommended_qty
