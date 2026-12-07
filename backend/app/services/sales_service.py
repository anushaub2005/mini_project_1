from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import date, timedelta
from typing import List, Optional
from app.models.sale import Sale
from app.models.product import Product
from app.schemas.sale import SaleCreate, SalesAnalytics, TopProduct


def create_sale(db: Session, data: SaleCreate) -> Sale:
    if hasattr(data, "model_dump"):
        sale_data = data.model_dump()
    elif hasattr(data, "dict"):
        sale_data = data.dict()
    else:
        sale_data = dict(data)

    if not sale_data.get("selling_price") and sale_data.get("unit_price"):
        disc = float(sale_data.get("discount_pct", 0.0) or 0.0)
        sale_data["selling_price"] = round(sale_data["unit_price"] * (1 - disc), 2)

    if not sale_data.get("revenue") and sale_data.get("selling_price") and sale_data.get("quantity_sold"):
        sale_data["revenue"] = round(sale_data["selling_price"] * sale_data["quantity_sold"], 2)

    sale = Sale(**sale_data)
    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale


def get_sales(db: Session, product_id: str = None, start_date: date = None, end_date: date = None, limit: int = 500) -> List[Sale]:
    query = db.query(Sale)
    if product_id:
        query = query.filter(Sale.product_id == product_id)
    if start_date:
        query = query.filter(Sale.sale_date >= start_date)
    if end_date:
        query = query.filter(Sale.sale_date <= end_date)
    return query.order_by(Sale.sale_date.desc()).limit(limit).all()


def get_sales_analytics(db: Session) -> SalesAnalytics:
    total_revenue = round(float(db.query(func.sum(Sale.revenue)).scalar() or 0.0), 2)
    total_quantity = int(db.query(func.sum(Sale.quantity_sold)).scalar() or 0)
    total_orders = int(db.query(func.count(Sale.id)).scalar() or 0)

    # 30-day cutoff
    max_d = db.query(func.max(Sale.sale_date)).scalar() or date.today()
    cutoff_30 = max_d - timedelta(days=30)
    recent_30d_revenue = round(float(
        db.query(func.sum(Sale.revenue)).filter(Sale.sale_date >= cutoff_30).scalar() or 0.0
    ), 2)

    min_date = db.query(func.min(Sale.sale_date)).scalar()
    if min_date and max_d and min_date != max_d:
        days = (max_d - min_date).days + 1
        avg_daily_revenue = round(total_revenue / days, 2) if days > 0 else 0.0
    else:
        avg_daily_revenue = total_revenue

    # Top products by quantity
    top_raw = (
        db.query(
            Sale.product_id,
            func.sum(Sale.quantity_sold).label("total_quantity"),
            func.sum(Sale.revenue).label("total_revenue"),
        )
        .group_by(Sale.product_id)
        .order_by(func.sum(Sale.quantity_sold).desc())
        .limit(10)
        .all()
    )
    top_products = []
    for row in top_raw:
        product = db.query(Product).filter(Product.product_id == row.product_id).first()
        top_products.append(TopProduct(
            product_id=row.product_id,
            name=product.product_name if product else row.product_id,
            total_quantity=int(row.total_quantity or 0),
            total_revenue=round(float(row.total_revenue or 0.0), 2),
        ))

    # By category
    cat_raw = (
        db.query(
            Product.category,
            func.sum(Sale.quantity_sold).label("qty"),
            func.sum(Sale.revenue).label("rev"),
        )
        .join(Product, Sale.product_id == Product.product_id)
        .group_by(Product.category)
        .all()
    )
    by_category = [
        {"category": r.category, "qty": int(r.qty or 0), "revenue": round(float(r.rev or 0.0), 2)}
        for r in cat_raw
    ]

    # Daily trend (last 30 days)
    daily_raw = (
        db.query(
            Sale.sale_date,
            func.sum(Sale.quantity_sold).label("qty"),
            func.sum(Sale.revenue).label("rev"),
        )
        .filter(Sale.sale_date >= cutoff_30)
        .group_by(Sale.sale_date)
        .order_by(Sale.sale_date)
        .all()
    )
    daily_trend = [
        {"date": str(r.sale_date), "qty": int(r.qty or 0), "revenue": round(float(r.rev or 0.0), 2)}
        for r in daily_raw
    ]

    # Monthly sales aggregation
    monthly_raw = (
        db.query(
            extract("year", Sale.sale_date).label("year"),
            extract("month", Sale.sale_date).label("month"),
            func.sum(Sale.revenue).label("revenue"),
            func.sum(Sale.quantity_sold).label("quantity"),
        )
        .group_by("year", "month")
        .order_by("year", "month")
        .all()
    )
    monthly_sales = [
        {"year": int(r.year), "month": int(r.month), "revenue": round(float(r.revenue or 0), 2), "quantity": int(r.quantity or 0)}
        for r in monthly_raw
    ]

    return SalesAnalytics(
        total_revenue=total_revenue,
        total_quantity=total_quantity,
        total_orders=total_orders,
        recent_30d_revenue=recent_30d_revenue,
        avg_daily_revenue=avg_daily_revenue,
        top_products=top_products,
        by_category=by_category,
        daily_trend=daily_trend,
        daily_sales=daily_trend,
        monthly_sales=monthly_sales,
    )
