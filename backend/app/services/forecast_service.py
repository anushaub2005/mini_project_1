from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date
import json
import sys
import os

from app.models.sale import Sale
from app.models.forecast import Forecast
from app.models.alert import Alert


def generate_and_save_forecast(
    db: Session,
    product_id: str,
    horizon: int = 30,
    override_price: float = None,
    override_discount: float = None,
    override_promotion: int = None,
) -> Forecast:
    """Generate a forecast for a product using trained ML model with fallback."""
    model_used = "XGBoost"
    daily_preds = []
    forecast_7 = 0.0
    forecast_15 = 0.0
    forecast_30 = 0.0

    try:
        ml_base = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "machine_learning")
        )
        if ml_base not in sys.path:
            sys.path.insert(0, ml_base)
        from forecasting import forecast_product

        result = forecast_product(
            product_id,
            horizon=horizon,
            override_price=override_price,
            override_discount=override_discount,
            override_promotion=override_promotion,
        )
        daily_preds = result["daily_forecasts"]
        forecast_7 = float(result["demand_7_days"])
        forecast_15 = float(result["demand_15_days"])
        forecast_30 = float(result["demand_30_days"])
        model_used = result.get("model_used", "XGBoost")

    except Exception as e:
        print(f"ML forecast error: {e}, falling back to rolling average")
        sales = (
            db.query(Sale)
            .filter(Sale.product_id == product_id)
            .order_by(Sale.sale_date)
            .all()
        )
        if len(sales) >= 7:
            quantities = [s.quantity_sold for s in sales[-28:]]
            avg = sum(quantities) / len(quantities)
        else:
            avg = 25.0
        
        daily_preds = [
            {"date": str(date.today() + timedelta(days=i + 1)), "predicted_demand": round(avg, 2)}
            for i in range(horizon)
        ]
        forecast_7 = round(avg * 7, 2)
        forecast_15 = round(avg * 15, 2)
        forecast_30 = round(avg * 30, 2)
        model_used = "rolling_average_fallback"

    # Save to DB
    forecast = Forecast(
        product_id=product_id,
        forecast_7=round(forecast_7, 2),
        forecast_15=round(forecast_15, 2),
        forecast_30=round(forecast_30, 2),
        model_used=model_used,
        daily_forecast=json.dumps(daily_preds),
        horizon_days=horizon,
    )
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast
