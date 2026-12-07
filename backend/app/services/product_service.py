from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.inventory import Inventory


def get_all_products(db: Session, search: str = None, category: str = None) -> list:
    query = db.query(Product)
    if search:
        s = f"%{search.lower()}%"
        query = query.filter(
            (Product.product_name.ilike(s)) | (Product.product_id.ilike(s))
        )
    if category and category != "All":
        query = query.filter(Product.category == category)
    products = query.all()
    
    # Enrich with current stock
    for p in products:
        inv = db.query(Inventory).filter(Inventory.product_id == p.product_id).first()
        p.current_stock = inv.current_stock if inv else 0
    return products


def get_product(db: Session, product_id: str):
    p = db.query(Product).filter(Product.product_id == product_id).first()
    if p:
        inv = db.query(Inventory).filter(Inventory.product_id == p.product_id).first()
        p.current_stock = inv.current_stock if inv else 0
    return p


def create_product(db: Session, data) -> Product:
    if hasattr(data, "dict"):
        d = data.dict()
    elif hasattr(data, "model_dump"):
        d = data.model_dump()
    else:
        d = dict(data)

    pname = d.get("product_name") or d.get("name", "Product")
    product = Product(
        product_id=d["product_id"],
        product_name=pname,
        category=d.get("category", "General"),
        unit_price=float(d.get("unit_price", 0.0)),
        description=d.get("description", ""),
        reorder_level=int(d.get("reorder_level", 20)),
    )
    db.add(product)
    db.flush()

    inv = Inventory(
        product_id=product.product_id,
        current_stock=int(d.get("initial_stock", 0)),
        reorder_point=product.reorder_level,
        safety_stock=max(10, product.reorder_level // 2),
    )
    db.add(inv)
    db.commit()
    db.refresh(product)
    product.current_stock = inv.current_stock
    return product


def update_product(db: Session, product_id: str, data) -> Product:
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        return None

    if hasattr(data, "dict"):
        d = {k: v for k, v in data.dict().items() if v is not None}
    elif hasattr(data, "model_dump"):
        d = {k: v for k, v in data.model_dump().items() if v is not None}
    else:
        d = {k: v for k, v in dict(data).items() if v is not None}

    if "name" in d and "product_name" not in d:
        d["product_name"] = d["name"]

    for k, v in d.items():
        if hasattr(product, k):
            setattr(product, k, v)

    db.commit()
    db.refresh(product)
    inv = db.query(Inventory).filter(Inventory.product_id == product.product_id).first()
    product.current_stock = inv.current_stock if inv else 0
    return product


def delete_product(db: Session, product_id: str) -> bool:
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        return False
    inv = db.query(Inventory).filter(Inventory.product_id == product_id).first()
    if inv:
        db.delete(inv)
    db.delete(product)
    db.commit()
    return True
