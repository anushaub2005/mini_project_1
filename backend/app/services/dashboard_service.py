from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta, date
from typing import List, Dict, Any

from app.models.sale import Sale
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.alert import Alert
from app.models.forecast import Forecast
from app.schemas.dashboard import DashboardSummary, SalesTrend


def get_summary(db: Session) -> DashboardSummary:
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_sales = db.query(func.sum(Sale.quantity_sold)).scalar() or 0
    total_revenue = db.query(func.sum(Sale.revenue)).scalar() or 0.0
    total_inventory = db.query(func.sum(Inventory.current_stock)).scalar() or 0
    unread_alerts = db.query(func.count(Alert.id)).filter(Alert.is_read == False).scalar() or 0

    # Low stock count
    low_stock_count = 0
    inv_products = db.query(Inventory, Product).join(Product, Inventory.product_id == Product.product_id).all()
    for inv, prod in inv_products:
        r_point = inv.reorder_point or prod.reorder_level or 50
        if inv.current_stock <= r_point:
            low_stock_count += 1

    # Predicted demand from latest forecasts
    forecast_sum = db.query(func.sum(Forecast.forecast_30)).scalar() or 0.0
    if forecast_sum == 0.0:
        forecast_sum = round(total_sales * 0.15, 2)

    return DashboardSummary(
        total_products=int(total_products),
        total_sales=int(total_sales),
        total_revenue=round(float(total_revenue), 2),
        total_inventory=int(total_inventory),
        low_stock_count=low_stock_count,
        low_stock_products=low_stock_count,
        predicted_demand=round(float(forecast_sum), 2),
        unread_alerts=int(unread_alerts),
    )


def get_sales_trends(db: Session) -> List[SalesTrend]:
    twelve_months_ago = datetime.utcnow() - timedelta(days=730)
    rows = (
        db.query(
            extract("year", Sale.sale_date).label("year"),
            extract("month", Sale.sale_date).label("month"),
            func.sum(Sale.revenue).label("revenue"),
            func.sum(Sale.quantity_sold).label("quantity"),
            func.count(Sale.id).label("count"),
        )
        .group_by("year", "month")
        .order_by("year", "month")
        .all()
    )

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    trends = []
    for row in rows[-12:]:
        m_idx = int(row.month) - 1
        m_name = f"{month_names[m_idx]} {str(int(row.year))[2:]}"
        trends.append(SalesTrend(
            month=m_name,
            year=int(row.year),
            total_revenue=round(float(row.revenue or 0), 2),
            total_quantity=int(row.quantity or 0),
            order_count=int(row.count or 0),
        ))
    return trends


def get_demand_trends(db: Session) -> Dict[str, Any]:
    max_d = db.query(func.max(Sale.sale_date)).scalar() or date.today()
    thirty_days_ago = max_d - timedelta(days=30)
    actual_rows = (
        db.query(
            Sale.sale_date,
            func.sum(Sale.quantity_sold).label("demand"),
        )
        .filter(Sale.sale_date >= thirty_days_ago)
        .group_by(Sale.sale_date)
        .order_by(Sale.sale_date)
        .all()
    )
    historical = [{"date": str(r.sale_date), "qty": int(r.demand), "actual_demand": float(r.demand)} for r in actual_rows]

    forecasts = (
        db.query(Forecast)
        .order_by(Forecast.generated_at.desc())
        .limit(20)
        .all()
    )
    predicted = []
    import json as _json
    for fc in forecasts:
        if fc.daily_forecast:
            try:
                daily = _json.loads(fc.daily_forecast)
                for entry in daily:
                    predicted.append({"date": entry.get("date"), "predicted_demand": entry.get("predicted_demand")})
            except Exception:
                pass

    return {
        "historical": historical,
        "predicted": predicted,
    }


def get_category_sales(db: Session) -> list:
    rows = (
        db.query(
            Product.category,
            func.sum(Sale.quantity_sold).label("total"),
        )
        .join(Product, Sale.product_id == Product.product_id)
        .group_by(Product.category)
        .all()
    )
    return [{"category": r.category, "total": int(r.total or 0)} for r in rows]


def get_top_products(db: Session, limit: int = 10) -> list:
    rows = (
        db.query(
            Sale.product_id,
            func.sum(Sale.quantity_sold).label("total_qty"),
            func.sum(Sale.revenue).label("total_revenue"),
        )
        .group_by(Sale.product_id)
        .order_by(func.sum(Sale.quantity_sold).desc())
        .limit(limit)
        .all()
    )
    result = []
    for r in rows:
        product = db.query(Product).filter(Product.product_id == r.product_id).first()
        result.append({
            "product_id": r.product_id,
            "product_name": product.product_name if product else r.product_id,
            "total_qty": int(r.total_qty or 0),
            "total_revenue": round(float(r.total_revenue or 0.0), 2),
        })
    return result
