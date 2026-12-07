from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class AlertResponse(BaseModel):
    id: int
    product_id: str
    alert_type: str
    severity: str
    message: str
    is_read: bool
    created_at: Optional[datetime] = None
    product_name: Optional[str] = None

    class Config:
        from_attributes = True
