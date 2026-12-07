"""
Database seeding script for DemandCast
"""
import sys
import os
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.database import engine, Base, SessionLocal
from app.models import User, Product, Inventory, Sale, Forecast, Alert, RestockRecommendation
from app.core.security import hash_password

def seed():
    # Ensure database folder exists
    db_file = Path(__file__).resolve().parent / "database" / "demandcast.db"
    db_file.parent.mkdir(parents=True, exist_ok=True)
    
    print("Creating all tables in database...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 1. Seed Admin User
        admin = db.query(User).filter(User.email == "admin@demandcast.com").first()
        if not admin:
            admin = User(
                email="admin@demandcast.com",
                username="Administrator",
                hashed_password=hash_password("admin123"),
                is_admin=True,
                is_active=True,
            )
            db.add(admin)
            db.commit()
            print("✓ Admin user created: admin@demandcast.com / admin123")
        else:
            print("✓ Admin user already exists")

        # 2. Seed Products & Inventory from dataset
        processed_csv = Path(__file__).resolve().parent.parent / "dataset" / "processed" / "retail_sales_processed.csv"
        if not processed_csv.exists():
            processed_csv = Path(__file__).resolve().parent.parent / "dataset" / "raw" / "retail_sales_data.csv"
        
        if processed_csv.exists():
            df = pd.read_csv(processed_csv)
            unique_prods = df.groupby("product_id").first().reset_index()
            
            for _, row in unique_prods.iterrows():
                pid = str(row["product_id"])
                p = db.query(Product).filter(Product.product_id == pid).first()
                if not p:
                    p = Product(
                        product_id=pid,
                        product_name=str(row["product_name"]),
                        category=str(row["category"]),
                        unit_price=float(row["unit_price"]),
                        description=f"High-quality {row['category']} product: {row['product_name']}",
                        reorder_level=50,
                    )
                    db.add(p)
                    db.flush()
                
                inv = db.query(Inventory).filter(Inventory.product_id == pid).first()
                if not inv:
                    curr_stock = int(row.get("inventory_level", 120))
                    inv = Inventory(
                        product_id=pid,
                        current_stock=curr_stock,
                        reorder_point=50,
                        safety_stock=25,
                        lead_time_days=7,
                    )
                    db.add(inv)
            
            db.commit()
            print(f"✓ Seeded {len(unique_prods)} products and inventory records")
            
            # 3. Seed Sales
            if db.query(Sale).count() == 0:
                print("Seeding sales records...")
                sales_list = []
                for _, row in df.iterrows():
                    qty = int(row["sales_quantity"])
                    price = float(row["unit_price"])
                    disc = float(row.get("discount_pct", 0.0))
                    selling_price = round(price * (1.0 - disc), 2)
                    revenue = round(qty * selling_price, 2)
                    
                    sale = Sale(
                        product_id=str(row["product_id"]),
                        sale_date=pd.to_datetime(row["date"]).date(),
                        quantity_sold=qty,
                        unit_price=price,
                        selling_price=selling_price,
                        discount_pct=disc,
                        revenue=revenue,
                        is_holiday=int(row.get("is_holiday", 0)),
                        is_promotion=int(row.get("is_promotion", 0)),
                    )
                    sales_list.append(sale)
                    if len(sales_list) >= 1000:
                        db.bulk_save_objects(sales_list)
                        db.commit()
                        sales_list = []
                if sales_list:
                    db.bulk_save_objects(sales_list)
                    db.commit()
                print(f"✓ Seeded {len(df)} historical sales records")
            else:
                print("✓ Sales records already exist")
                
            # 4. Generate initial alerts for low stock
            low_inv = db.query(Inventory).filter(Inventory.current_stock <= Inventory.reorder_point).all()
            for item in low_inv:
                alert = db.query(Alert).filter(Alert.product_id == item.product_id, Alert.alert_type == "low_stock").first()
                if not alert:
                    p = db.query(Product).filter(Product.product_id == item.product_id).first()
                    pname = p.product_name if p else item.product_id
                    alert = Alert(
                        product_id=item.product_id,
                        alert_type="low_stock",
                        severity="warning" if item.current_stock > 10 else "critical",
                        message=f"Stock alert: {pname} inventory is at {item.current_stock} units (below reorder point {item.reorder_point}).",
                        is_read=False,
                    )
                    db.add(alert)
            db.commit()
            print("✓ Generated initial inventory alerts")

    finally:
        db.close()

if __name__ == "__main__":
    seed()
