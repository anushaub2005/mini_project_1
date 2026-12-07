from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List
import math

from app.models.inventory import Inventory
from app.models.product import Product
from app.models.sale import Sale
from app.models.restock import RestockRecommendation
from app.models.forecast import Forecast


def _calculate_status(current_stock: int, reorder_point: int, safety_stock: int) -> str:
    if current_stock <= 0:
        return "out_of_stock"
    elif current_stock <= safety_stock:
        return "critical"
    elif current_stock <= reorder_point:
        return "warning"
    return "normal"


def get_inventory(db: Session) -> List[dict]:
    results = db.query(Inventory, Product).join(Product, Inventory.product_id == Product.product_id).all()
    inventory_list = []
    for inv, prod in results:
        stock = inv.current_stock
        r_point = inv.reorder_point or prod.reorder_level or 50
        s_stock = inv.safety_stock or 25
        status = _calculate_status(stock, r_point, s_stock)
        
        inventory_list.append({
            "id": inv.id,
            "product_id": inv.product_id,
            "current_stock": stock,
            "quantity": stock,
            "safety_stock": s_stock,
            "reorder_point": r_point,
            "lead_time_days": inv.lead_time_days or 7,
            "last_updated": inv.updated_at,
            "incoming_stock": 0,
            "product_name": prod.product_name,
            "category": prod.category,
            "reorder_level": prod.reorder_level,
            "status": status,
        })
    return inventory_list


def get_low_stock(db: Session) -> List[dict]:
    results = db.query(Inventory, Product).join(Product, Inventory.product_id == Product.product_id).all()
    low_stock = []
    for inv, prod in results:
        stock = inv.current_stock
        r_point = inv.reorder_point or prod.reorder_level or 50
        s_stock = inv.safety_stock or 25
        
        if stock <= r_point:
            status = _calculate_status(stock, r_point, s_stock)
            low_stock.append({
                "product_id": inv.product_id,
                "product_name": prod.product_name,
                "current_stock": stock,
                "quantity": stock,
                "reorder_level": prod.reorder_level,
                "reorder_point": r_point,
                "safety_stock": s_stock,
                "status": status,
                "shortage": max(0, r_point - stock),
            })
    return low_stock


def generate_restock_recommendations(db: Session) -> List[RestockRecommendation]:
    LEAD_TIME = 7
    results = db.query(Inventory, Product).join(Product, Inventory.product_id == Product.product_id).all()
    recommendations = []

    for inv, prod in results:
        # Check if there is a forecast
        fc = db.query(Forecast).filter(Forecast.product_id == prod.product_id).order_by(Forecast.generated_at.desc()).first()
        if fc and fc.forecast_30:
            forecasted_demand = float(fc.forecast_30)
            avg_daily_demand = forecasted_demand / 30.0
        else:
            thirty_days_ago = datetime.utcnow().date() - timedelta(days=30)
            sales = (
                db.query(Sale)
                .filter(Sale.product_id == prod.product_id, Sale.sale_date >= thirty_days_ago)
                .all()
            )
            quantities = [s.quantity_sold for s in sales]
            if quantities:
                avg_daily_demand = sum(quantities) / len(quantities)
            else:
                avg_daily_demand = 15.0
            forecasted_demand = avg_daily_demand * 30.0

        lead_time = inv.lead_time_days or LEAD_TIME
        safety_stock = inv.safety_stock or max(10, int(avg_daily_demand * 2))
        lead_time_demand = avg_daily_demand * lead_time
        reorder_point = lead_time_demand + safety_stock
        target_stock = int(lead_time_demand * 2 + safety_stock)
        
        recommended_qty = max(0, target_stock - inv.current_stock)
        estimated_shortage = max(0.0, float(reorder_point - inv.current_stock))
        excess_inventory = max(0.0, float(inv.current_stock - target_stock * 1.5))
        stockout_days = max(1, int(inv.current_stock / avg_daily_demand)) if avg_daily_demand > 0 else 99

        db.query(RestockRecommendation).filter(RestockRecommendation.product_id == prod.product_id).delete()

        rec = RestockRecommendation(
            product_id=prod.product_id,
            current_stock=inv.current_stock,
            predicted_demand=round(forecasted_demand, 2),
            safety_stock=safety_stock,
            reorder_point=round(reorder_point, 2),
            recommended_qty=recommended_qty,
            estimated_shortage=round(estimated_shortage, 2),
            excess_inventory=round(excess_inventory, 2),
            expected_stockout_days=stockout_days,
        )
        db.add(rec)
        recommendations.append(rec)

    db.commit()
    return recommendations
