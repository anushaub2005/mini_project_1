from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.inventory import InventoryResponse, LowStockResponse, RestockRecommendation
from app.services import inventory_service
from app.models.restock import RestockRecommendation as RestockModel

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("", response_model=List[InventoryResponse])
def list_inventory(db: Session = Depends(get_db)):
    return inventory_service.get_inventory(db)


@router.get("/low-stock", response_model=List[LowStockResponse])
def low_stock(db: Session = Depends(get_db)):
    return inventory_service.get_low_stock(db)


@router.get("/recommendations", response_model=List[RestockRecommendation])
def recommendations(db: Session = Depends(get_db)):
    recs = db.query(RestockModel).order_by(RestockModel.generated_at.desc()).all()
    if not recs:
        recs = inventory_service.generate_restock_recommendations(db)
    return recs
