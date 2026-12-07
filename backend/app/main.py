from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import sys

from app.routes import (
    alerts,
    auth,
    dashboard,
    forecast,
    inventory,
    products,
    reports,
    sales,
)
from app.database import engine, Base
from app.models.user import User
from app.models.product import Product
from app.models.inventory import Inventory
from app.core.security import hash_password

# Ensure tables exist
Base.metadata.create_all(bind=engine)

def _seed_database(db):
    """Seed test database with admin and products."""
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

    if db.query(Product).count() == 0:
        for i in range(1, 6):
            pid = f"P00{i}"
            prod = Product(
                product_id=pid,
                product_name=f"Product {i}",
                category="Electronics" if i <= 3 else "Footwear",
                unit_price=100.0 * i,
                description=f"Description for product {i}",
                reorder_level=20,
            )
            db.add(prod)
            db.flush()
            inv = Inventory(
                product_id=pid,
                current_stock=50,
                reorder_point=20,
                safety_stock=10,
                lead_time_days=7,
            )
            db.add(inv)
        db.commit()

app = FastAPI(
    title="DemandCast API",
    description="AI-Powered Multi-Horizon Demand Forecasting & Inventory Intelligence Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(auth.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(sales.router, prefix="/api")
app.include_router(inventory.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(reports.router, prefix="/api")

# Direct routes without /api
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(products.router)
app.include_router(sales.router)
app.include_router(inventory.router)
app.include_router(forecast.router)
app.include_router(alerts.router)
app.include_router(reports.router)

@app.get("/health")
def health():
    return {"status": "healthy"}

# Serve frontend build directly on port 8000 for single combined URL
FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
ASSETS_DIR = FRONTEND_DIST / "assets"

if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

@app.get("/")
def serve_root():
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {
        "message": "DemandCast API is running",
        "docs": "/docs",
        "frontend": "Run 'npm run build' in frontend/ to generate dist",
    }

@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    # Don't intercept API or docs routes
    if full_path.startswith(("api/", "docs", "redoc", "openapi.json", "health")):
        return None
    file_path = FRONTEND_DIST / full_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    index_file = FRONTEND_DIST / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"error": "Page not found"}
