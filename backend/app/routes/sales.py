from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List

from app.database import get_db
from app.schemas.sale import SaleCreate, SaleResponse, SalesAnalytics
from app.services import sales_service
from app.services.auth_service import get_current_user
from app.models.user import User

router = APIRouter(prefix="/sales", tags=["sales"])


@router.get("", response_model=List[SaleResponse])
def list_sales(
    product_id: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    limit: int = Query(500),
    db: Session = Depends(get_db),
):
    return sales_service.get_sales(db, product_id=product_id, start_date=start_date, end_date=end_date, limit=limit)


@router.post("", response_model=SaleResponse, status_code=201)
def create_sale(
    data: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return sales_service.create_sale(db, data)


@router.get("/analytics", response_model=SalesAnalytics)
def sales_analytics(db: Session = Depends(get_db)):
    return sales_service.get_sales_analytics(db)
