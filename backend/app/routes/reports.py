from fastapi import APIRouter, Depends
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
import csv
import io
from datetime import datetime
from typing import List

from app.database import get_db
from app.models.sale import Sale
from app.models.forecast import Forecast
from app.models.product import Product

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/forecast")
def forecast_report_json(db: Session = Depends(get_db)):
    forecasts = db.query(Forecast).order_by(Forecast.generated_at.desc()).limit(100).all()
    results = []
    for f in forecasts:
        prod = db.query(Product).filter(Product.product_id == f.product_id).first()
        results.append({
            "id": f.id,
            "product_id": f.product_id,
            "product_name": prod.product_name if prod else f.product_id,
            "generated_at": str(f.generated_at) if f.generated_at else None,
            "forecast_7": f.forecast_7 or 0.0,
            "forecast_15": f.forecast_15 or 0.0,
            "forecast_30": f.forecast_30 or 0.0,
            "model_used": f.model_used or "XGBoost",
        })
    return results


@router.get("/forecast/csv")
def forecast_csv(db: Session = Depends(get_db)):
    forecasts = db.query(Forecast).order_by(Forecast.generated_at.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Product ID", "Product Name", "Generated At", "Forecast 7d", "Forecast 15d", "Forecast 30d", "Model Used"])
    for f in forecasts:
        prod = db.query(Product).filter(Product.product_id == f.product_id).first()
        writer.writerow([
            f.id,
            f.product_id,
            prod.product_name if prod else f.product_id,
            str(f.generated_at),
            f.forecast_7,
            f.forecast_15,
            f.forecast_30,
            f.model_used,
        ])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=forecasts_report.csv"},
    )


@router.get("/sales")
def sales_report_json(db: Session = Depends(get_db)):
    sales = db.query(Sale).order_by(Sale.sale_date.desc()).limit(200).all()
    return [
        {
            "id": s.id,
            "product_id": s.product_id,
            "sale_date": str(s.sale_date),
            "quantity_sold": s.quantity_sold,
            "unit_price": s.unit_price,
            "revenue": s.revenue,
        }
        for s in sales
    ]


@router.get("/sales/csv")
def sales_csv(db: Session = Depends(get_db)):
    sales = db.query(Sale).order_by(Sale.sale_date.desc()).limit(15000).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Product ID", "Sale Date", "Quantity Sold", "Unit Price", "Selling Price", "Discount %", "Revenue", "Holiday", "Promotion"])
    for s in sales:
        writer.writerow([
            s.id,
            s.product_id,
            str(s.sale_date),
            s.quantity_sold,
            s.unit_price,
            s.selling_price,
            s.discount_pct,
            s.revenue,
            s.is_holiday,
            s.is_promotion,
        ])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales_report.csv"},
    )
