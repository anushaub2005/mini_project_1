from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.database import get_db
from app.schemas.forecast import ForecastRequest, ForecastResponse, DailyForecast
from app.services import forecast_service
from app.models.forecast import Forecast

router = APIRouter(prefix="/forecast", tags=["forecast"])


def _serialize_forecast(fc: Forecast) -> ForecastResponse:
    daily = None
    if fc.daily_forecast:
        try:
            raw = json.loads(fc.daily_forecast)
            daily = [DailyForecast(**d) for d in raw]
        except Exception:
            daily = None
    return ForecastResponse(
        id=fc.id,
        product_id=fc.product_id,
        generated_at=fc.generated_at,
        forecast_7=fc.forecast_7,
        forecast_15=fc.forecast_15,
        forecast_30=fc.forecast_30,
        model_used=fc.model_used,
        daily_forecast=daily,
        horizon_days=fc.horizon_days,
    )


@router.post("/predict", response_model=ForecastResponse)
def predict(
    data: ForecastRequest,
    db: Session = Depends(get_db),
):
    fc = forecast_service.generate_and_save_forecast(
        db,
        data.product_id,
        horizon=data.horizon or 30,
        override_price=data.override_price,
        override_discount=data.override_discount,
        override_promotion=data.override_promotion,
    )
    return _serialize_forecast(fc)


@router.get("", response_model=List[ForecastResponse])
def list_forecasts(db: Session = Depends(get_db)):
    forecasts = db.query(Forecast).order_by(Forecast.generated_at.desc()).limit(100).all()
    return [_serialize_forecast(fc) for fc in forecasts]


@router.get("/{forecast_id}", response_model=ForecastResponse)
def get_forecast(forecast_id: int, db: Session = Depends(get_db)):
    fc = db.query(Forecast).filter(Forecast.id == forecast_id).first()
    if not fc:
        raise HTTPException(status_code=404, detail="Forecast not found")
    return _serialize_forecast(fc)
