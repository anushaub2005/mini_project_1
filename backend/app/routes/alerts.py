from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.schemas.alert import AlertResponse
from app.services import alert_service
from app.models.alert import Alert
from app.models.product import Product

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=List[AlertResponse])
def list_alerts(
    unread_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    alerts = alert_service.get_alerts(db, unread_only=unread_only)
    if not alerts:
        # Try generating alerts if none exist
        alerts = alert_service.generate_alerts(db)
        if unread_only:
            alerts = [a for a in alerts if not a.is_read]

    result = []
    for a in alerts:
        prod = db.query(Product).filter(Product.product_id == a.product_id).first()
        result.append(AlertResponse(
            id=a.id,
            product_id=a.product_id,
            alert_type=a.alert_type,
            severity=a.severity,
            message=a.message,
            is_read=a.is_read,
            created_at=a.created_at,
            product_name=prod.product_name if prod else None,
        ))
    return result


@router.put("/{alert_id}/read", response_model=AlertResponse)
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    alert = alert_service.mark_read(db, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    prod = db.query(Product).filter(Product.product_id == alert.product_id).first()
    return AlertResponse(
        id=alert.id,
        product_id=alert.product_id,
        alert_type=alert.alert_type,
        severity=alert.severity,
        message=alert.message,
        is_read=alert.is_read,
        created_at=alert.created_at,
        product_name=prod.product_name if prod else None,
    )
