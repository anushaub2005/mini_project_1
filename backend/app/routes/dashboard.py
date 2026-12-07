from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database import get_db
from app.schemas.dashboard import DashboardSummary, SalesTrend
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(db: Session = Depends(get_db)):
    return dashboard_service.get_summary(db)


@router.get("/sales-trends", response_model=List[SalesTrend])
def sales_trends(db: Session = Depends(get_db)):
    return dashboard_service.get_sales_trends(db)


@router.get("/demand-trends")
def demand_trends(db: Session = Depends(get_db)):
    return dashboard_service.get_demand_trends(db)


@router.get("/category-sales")
def category_sales(db: Session = Depends(get_db)):
    return dashboard_service.get_category_sales(db)


@router.get("/top-products")
def top_products(limit: int = 10, db: Session = Depends(get_db)):
    return dashboard_service.get_top_products(db, limit=limit)
