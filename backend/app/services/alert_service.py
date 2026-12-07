from sqlalchemy.orm import Session
from typing import List
from app.models.alert import Alert
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.forecast import Forecast


def generate_alerts(db: Session) -> List[Alert]:
    """Scan inventory and forecasts, generate alerts."""
    # Remove old unread alerts to avoid duplicates
    db.query(Alert).filter(Alert.is_read == False).delete()

    new_alerts = []
    inv_products = db.query(Inventory, Product).join(Product, Inventory.product_id == Product.product_id).all()

    for inv, prod in inv_products:
        reorder_level = prod.reorder_level or 50

        if inv.quantity == 0:
            alert = Alert(
                product_id=prod.product_id,
                alert_type="stockout",
                severity="critical",
                message=f"{prod.name} is completely out of stock! Immediate restock required.",
            )
            new_alerts.append(alert)
        elif inv.quantity <= reorder_level * 0.5:
            alert = Alert(
                product_id=prod.product_id,
                alert_type="low_stock",
                severity="critical",
                message=f"{prod.name} stock critically low: {inv.quantity} units (reorder at {reorder_level}).",
            )
            new_alerts.append(alert)
        elif inv.quantity <= reorder_level:
            alert = Alert(
                product_id=prod.product_id,
                alert_type="low_stock",
                severity="warning",
                message=f"{prod.name} is below reorder level: {inv.quantity} units (reorder at {reorder_level}).",
            )
            new_alerts.append(alert)

        # Check for excess inventory (> 5x reorder level)
        if inv.quantity > reorder_level * 5:
            alert = Alert(
                product_id=prod.product_id,
                alert_type="excess_inventory",
                severity="info",
                message=f"{prod.name} has excess inventory: {inv.quantity} units.",
            )
            new_alerts.append(alert)

    for alert in new_alerts:
        db.add(alert)

    db.commit()
    return new_alerts


def get_alerts(db: Session, unread_only: bool = False) -> List[Alert]:
    query = db.query(Alert)
    if unread_only:
        query = query.filter(Alert.is_read == False)
    return query.order_by(Alert.created_at.desc()).all()


def mark_read(db: Session, alert_id: int) -> Alert:
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_read = True
        db.commit()
        db.refresh(alert)
    return alert
