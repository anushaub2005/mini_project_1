# DemandCast 🚀

## AI-Powered Multi-Horizon Demand Forecasting & Inventory Intelligence Platform

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2.0-blue.svg)](https://reactjs.org)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

---

## 📋 Project Introduction

DemandCast is a production-grade, AI-powered demand forecasting and inventory intelligence platform built as a final-year engineering project and AI/ML internship-level application. It combines machine learning-driven sales forecasting with smart inventory management to help retail businesses make data-driven restocking and procurement decisions.

---

## 🎯 Problem Statement

Retail businesses face significant challenges in accurately predicting product demand across multiple time horizons. Overstocking leads to capital lock-up and waste, while understocking results in lost sales and customer dissatisfaction. Traditional forecasting methods based on simple averages fail to capture the complex patterns of seasonality, promotions, holidays, and product-specific trends.

---

## 🏆 Project Objectives

1. Build a genuine ML forecasting pipeline using RandomForest and XGBoost models
2. Generate multi-horizon demand predictions (7, 15, 30 days)
3. Provide automated inventory restocking recommendations
4. Develop a full-stack web application with professional UI
5. Enable data-driven decision making through interactive dashboards and reports

---

## 🏗️ System Architecture

```
                    ┌─────────────────────────────────────┐
                    │         React Frontend (Vite)        │
                    │    Port 5173 → Proxy to :8000/api   │
                    └────────────────┬────────────────────┘
                                     │ HTTP/REST (Axios)
                    ┌────────────────▼────────────────────┐
                    │      FastAPI Backend (Uvicorn)       │
                    │           Port 8000                  │
                    │  Routes → Services → Models → DB    │
                    └────────────────┬────────────────────┘
                                     │ SQLAlchemy ORM
                    ┌────────────────▼────────────────────┐
                    │         SQLite Database              │
                    │      database/demandcast.db          │
                    └────────────────────────────────────-┘
                                     ▲
                    ┌────────────────┴────────────────────┐
                    │       ML Pipeline (Python)           │
                    │  Dataset → Preprocess → Train → Save│
                    │  RandomForest + XGBoost + Joblib     │
                    └─────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

### Backend
| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Backend language |
| FastAPI | 0.115.0 | REST API framework |
| Uvicorn | 0.30.1 | ASGI server |
| SQLAlchemy | 2.0.35 | ORM |
| SQLite | Built-in | Database |
| Pydantic | 2.8.2 | Data validation |
| python-jose | 3.3.0 | JWT authentication |
| passlib | 1.7.4 | Password hashing (bcrypt) |

### Machine Learning
| Technology | Purpose |
|-----------|---------|
| scikit-learn | RandomForestRegressor + preprocessing pipeline |
| XGBoost | XGBRegressor |
| pandas | Data manipulation |
| numpy | Numerical computing |
| Joblib | Model persistence |
| matplotlib / seaborn | EDA visualizations |

### Frontend
| Technology | Version | Purpose |
|-----------|---------|---------|
| React | 18.2.0 | UI framework |
| Vite | 5.0.0 | Build tool |
| React Router | 6.14.2 | Client-side routing |
| Tailwind CSS | 3.3.2 | Utility-first CSS |
| Axios | 1.6.0 | HTTP client |
| Chart.js + react-chartjs-2 | 4.4.0 | Interactive charts |
| Lucide React | 0.299.0 | Icon library |

---

## 📁 Folder Structure

```
DemandCast/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py          # App configuration
│   │   │   └── security.py        # JWT + password hashing
│   │   ├── models/
│   │   │   ├── user.py            # User model
│   │   │   ├── product.py         # Product model
│   │   │   ├── sale.py            # Sale model
│   │   │   ├── inventory.py       # Inventory model
│   │   │   ├── forecast.py        # Forecast model
│   │   │   ├── alert.py           # Alert model
│   │   │   └── restock.py         # Restock Recommendation model
│   │   ├── routes/
│   │   │   ├── auth.py            # Authentication routes
│   │   │   ├── products.py        # Product CRUD routes
│   │   │   ├── sales.py           # Sales routes
│   │   │   ├── forecast.py        # Forecasting routes
│   │   │   ├── inventory.py       # Inventory routes
│   │   │   ├── dashboard.py       # Dashboard routes
│   │   │   ├── alerts.py          # Alerts routes
│   │   │   └── reports.py         # Reports/CSV export routes
│   │   ├── schemas/
│   │   │   ├── auth.py            # Auth Pydantic schemas
│   │   │   └── forecast.py        # Forecast Pydantic schemas
│   │   ├── services/
│   │   │   ├── auth_service.py    # Auth business logic
│   │   │   ├── product_service.py # Product business logic
│   │   │   ├── sales_service.py   # Sales analytics
│   │   │   ├── forecast_service.py# ML forecasting integration
│   │   │   ├── inventory_service.py# Inventory calculations
│   │   │   ├── alert_service.py   # Alert management
│   │   │   └── dashboard_service.py# Dashboard aggregations
│   │   ├── database.py            # DB connection + session
│   │   └── main.py               # FastAPI app + startup seeding
│   ├── requirements.txt
│   ├── .env
│   └── seed_db.py                # Standalone seeding script
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── ui/               # Reusable UI components
│   │   ├── context/
│   │   │   └── AuthContext.jsx   # JWT auth context
│   │   ├── hooks/
│   │   │   └── useApi.js         # Custom API hook
│   │   ├── layouts/
│   │   │   └── DashboardLayout.jsx # Sidebar + main layout
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── ProductsPage.jsx
│   │   │   ├── ForecastPage.jsx
│   │   │   ├── InventoryPage.jsx
│   │   │   ├── SalesPage.jsx
│   │   │   ├── ReportsPage.jsx
│   │   │   ├── AlertsPage.jsx
│   │   │   └── SettingsPage.jsx
│   │   ├── services/
│   │   │   └── api.js            # Axios instance + interceptors
│   │   ├── App.jsx               # Router + route protection
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js            # Vite + API proxy config
├── machine_learning/
│   ├── data_preprocessing.py     # Clean + engineer features
│   ├── train_model.py            # Train RF + XGBoost
│   ├── forecasting.py            # Recursive prediction pipeline
│   ├── evaluate_model.py         # Model evaluation
│   ├── feature_engineering.py    # Feature creation
│   ├── eda.py                    # EDA scripts
│   └── create_product_profiles.py# Product metadata for forecasting
├── dataset/
│   ├── raw/
│   │   ├── generate_dataset.py   # Synthetic dataset generator
│   │   └── retail_sales_raw.csv  # Raw retail sales data
│   └── processed/
│       ├── processed_data.csv    # Cleaned data
│       ├── retail_sales_featured.csv # Feature-engineered data
│       └── category_map.json     # Category encoding map
├── models/
│   └── trained/
│       ├── best_model.joblib     # Best performing model
│       ├── RandomForest.joblib   # Random Forest model
│       ├── XGBoost.joblib        # XGBoost model
│       └── model_metadata.json   # Metrics + product profiles
├── database/
│   └── demandcast.db            # SQLite database
├── reports/
│   ├── eda_sales_overview.png   # EDA chart: sales overview
│   └── eda_correlation_heatmap.png # EDA chart: correlation
├── tests/
│   └── test_api.py              # pytest automated tests
├── DEVELOPMENT_PROGRESS.md
└── README.md
```

---

## 📊 Dataset Details

**Dataset Type:** Synthetic representative retail dataset based on realistic Indian retail market patterns.

**Why Synthetic?** The original Walmart/M5 datasets require Kaggle API access which is not available in this environment. The generated dataset follows identical statistical properties and retail patterns.

**Dataset Statistics:**
- **Products:** 20 products across 5 categories (Electronics, Footwear, Beauty, Sports, Clothing)
- **Date Range:** January 1, 2022 – November 30, 2024 (1065 days)
- **Total Records:** ~21,300 rows (20 products × 1065 days)
- **Promo Periods:** 11 promotional periods with realistic demand spikes
- **Indian Holidays:** 18+ public holidays with demand uplift

**Dataset Columns:**
| Column | Type | Description |
|--------|------|-------------|
| date | Date | Transaction date |
| product_id | String | Product identifier (P001-P020) |
| product_name | String | Product name |
| category | String | Product category |
| sales_quantity | Integer | Units sold |
| unit_price | Float | Base price (₹) |
| selling_price | Float | Actual selling price (₹) |
| discount_pct | Float | Discount percentage (0-0.5) |
| inventory | Integer | Available stock |
| is_holiday | Integer | Indian holiday indicator (0/1) |
| is_promotion | Integer | Promotional period indicator (0/1) |

---

## 🔧 Data Preprocessing

The preprocessing pipeline (`machine_learning/data_preprocessing.py`) performs:

1. **Missing Value Handling** – Drops any rows with NaN values
2. **Duplicate Removal** – Deduplicates on (date, product_id)
3. **Outlier Analysis** – IQR-based outlier removal per product (5th-95th percentile)
4. **Date Conversion** – Parses dates to datetime objects
5. **EDA** – Generates charts saved to `reports/`

---

## ⚙️ Feature Engineering

The pipeline (`machine_learning/data_preprocessing.py`) creates 27 features:

**Temporal Features:**
| Feature | Description |
|---------|-------------|
| day | Day of month (1-31) |
| day_of_week | Day of week (0=Mon, 6=Sun) |
| week_of_year | ISO week number (1-53) |
| month | Month (1-12) |
| quarter | Quarter (1-4) |
| year | Year |
| is_weekend | Weekend indicator (1 if Sat/Sun) |
| month_sin, month_cos | Cyclical encoding of month |
| day_of_week_sin, day_of_week_cos | Cyclical encoding of day |

**Event Features:**
| Feature | Description |
|---------|-------------|
| is_holiday | Indian public holiday (0/1) |
| is_promotion | Promotional period (0/1) |
| discount_pct | Discount percentage |
| unit_price | Base product price |
| selling_price | Actual selling price |
| price_discount_interaction | unit_price × discount_pct |

**Lag Features (grouped by product — no data leakage):**
| Feature | Description |
|---------|-------------|
| lag_1 | Sales 1 day ago |
| lag_7 | Sales 7 days ago |
| lag_14 | Sales 14 days ago |
| lag_28 | Sales 28 days ago |

**Rolling Aggregates (shifted by 1 day — no data leakage):**
| Feature | Description |
|---------|-------------|
| rolling_mean_7 | 7-day rolling average |
| rolling_mean_14 | 14-day rolling average |
| rolling_mean_28 | 28-day rolling average |
| rolling_std_7 | 7-day rolling std deviation |
| rolling_std_14 | 14-day rolling std deviation |
| rolling_std_28 | 28-day rolling std deviation |

---

## 🤖 ML Model Training

Both models are trained using chronological train/test splitting (no data leakage):
- **Split Date:** October 1, 2023 (train = before, test = after)
- **Training:** scikit-learn Pipeline with StandardScaler + model

### RandomForestRegressor
```python
RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1,
)
```

### XGBRegressor
```python
XGBRegressor(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    random_state=42,
)
```

---

## 📈 Evaluation Metrics

Models are evaluated on:
- **MAE** – Mean Absolute Error
- **RMSE** – Root Mean Square Error  
- **R² Score** – Coefficient of determination
- **WMAPE** – Weighted Mean Absolute Percentage Error

**Selection Criterion:** Best model is selected by lowest RMSE on the test set.

---

## 🔮 Forecasting Methodology

The recursive forecasting pipeline (`machine_learning/forecasting.py`):

1. Load the trained best model
2. Load product historical data
3. For each forecast day (up to 30):
   - Compute temporal features for that date
   - Compute lag features from previous actual/predicted values
   - Compute rolling means from previous values
   - Predict demand using the ML model
   - Append prediction to history (recursive)
4. Aggregate daily predictions into 7, 15, 30-day totals

**Guarantees:**
- All predictions are clipped to ≥ 0 (non-negative)
- Rounded to nearest integer
- Uses actual trained model (no hardcoded values)
- Falls back to rolling average if model unavailable

---

## 📦 Inventory Intelligence Engine

Formulas used in `backend/app/services/inventory_service.py`:

```
Lead Time Demand   = Daily Demand × Lead Time (days)
Safety Stock       = Configurable (default: 10 units)
Reorder Point      = Lead Time Demand + Safety Stock
Target Stock       = Lead Time Demand × 2 + Safety Stock
Recommended Qty    = max(0, Target Stock - Current Stock)
Estimated Shortage = max(0, Reorder Point - Current Stock)
Excess Inventory   = max(0, Current Stock - Target Stock × 1.5)
Stockout Days      = max(0, Current Stock / Daily Demand)
```

---

## 🗄️ Database Schema

### Users
```sql
id, email, username, hashed_password, is_active, is_admin, created_at
```

### Products
```sql
id, product_id, product_name, category, unit_price, description, reorder_level, created_at, updated_at
```

### Sales
```sql
id, product_id, sale_date, quantity_sold, unit_price, selling_price, discount_pct, revenue, is_holiday, is_promotion, created_at
```

### Inventory
```sql
id, product_id, current_stock, reorder_point, safety_stock, lead_time_days, updated_at
```

### Forecasts
```sql
id, product_id, generated_at, forecast_7, forecast_15, forecast_30, model_used, daily_forecast, horizon_days, mae, rmse, r2, wmape
```

### Alerts
```sql
id, product_id, alert_type, severity, message, is_read, created_at
```

### Restock Recommendations
```sql
id, product_id, current_stock, predicted_demand, safety_stock, reorder_point, recommended_qty, estimated_shortage, excess_inventory, expected_stockout_days, generated_at, notes
```

---

## 📡 API Documentation

Full interactive Swagger docs available at: `http://localhost:8000/docs`

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/login | Login and get JWT token |
| GET | /api/auth/me | Get current user info |
| POST | /api/auth/register | Register new user |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/products | List all products |
| POST | /api/products | Create product (auth required) |
| GET | /api/products/{id} | Get product by ID |
| PUT | /api/products/{id} | Update product (auth required) |
| DELETE | /api/products/{id} | Delete product (auth required) |

### Sales
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/sales | List sales records |
| POST | /api/sales | Create sale record (auth required) |
| GET | /api/sales/analytics | Sales analytics summary |

### Forecasting
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/forecast/predict | Generate forecast for product |
| GET | /api/forecast | List all forecasts |
| GET | /api/forecast/{id} | Get forecast by ID |

### Inventory
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/inventory | List all inventory |
| GET | /api/inventory/low-stock | Get low stock items |
| GET | /api/inventory/recommendations | Get restock recommendations |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/dashboard/summary | Dashboard KPI summary |
| GET | /api/dashboard/sales-trends | Monthly sales trends |
| GET | /api/dashboard/demand-trends | Historical vs predicted demand |
| GET | /api/dashboard/category-sales | Sales by category |
| GET | /api/dashboard/top-products | Top selling products |

### Alerts
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/alerts | List all alerts |
| PUT | /api/alerts/{id}/read | Mark alert as read |

### Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/reports/forecast | Forecast report JSON |
| GET | /api/reports/forecast/csv | Forecast CSV export |
| GET | /api/reports/sales | Sales report JSON |
| GET | /api/reports/sales/csv | Sales CSV export |

---

## 🚀 Installation Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm or pnpm

### 1. Clone / Navigate to Project
```bash
cd "DemandCast"
```

### 2. Set up Python Virtual Environment
```bash
python -m venv ../venv
# Windows:
..\venv\Scripts\activate
# Linux/Mac:
source ../venv/bin/activate
```

### 3. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 4. Install ML Dependencies
```bash
pip install scikit-learn xgboost joblib pandas numpy matplotlib seaborn
```

### 5. Install Frontend Dependencies
```bash
cd ../frontend
npm install
```

---

## ▶️ Running the Application

### Step 1: Generate Dataset
```bash
# From DemandCast directory
python dataset/raw/generate_dataset.py
```

### Step 2: Preprocess Data & Engineer Features
```bash
python machine_learning/data_preprocessing.py
```

### Step 3: Train ML Models
```bash
python machine_learning/train_model.py
```

Expected output:
```
✓ RandomForest trained!
✓ XGBoost trained!
✓ Best model saved: [RandomForest/XGBoost]
```

### Step 4: Start Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Create the SQLite database
- Seed admin user and 20 products
- Load sales data from dataset

### Step 5: Start Frontend
```bash
cd frontend
npm run dev
```

The frontend runs at: **http://localhost:5173**

---

## 🧪 Testing Instructions

```bash
# From DemandCast/backend directory
cd backend
python -m pytest ../tests/test_api.py -v
```

Tests cover:
- Authentication (login, register, JWT, protected routes)
- Product CRUD (create, read, update, delete, edge cases)
- Sales API (create, analytics)
- Forecasting API (7/15/30-day, non-negative values, fallback)
- Inventory (listing, low-stock, recommendations)
- Dashboard (summary, trends)
- Alerts (listing, mark-read)
- Reports (JSON + CSV exports)

---

## 🔑 Demo Credentials

| Field | Value |
|-------|-------|
| Email | admin@demandcast.com |
| Password | admin123 |

---

## 📸 Screenshots Section

Screenshots of the application can be found in the `reports/` directory after running the application.

---

## 🔮 Future Enhancements

1. **Prophet / LSTM Models** – Add Facebook Prophet and LSTM neural network for more accurate time-series forecasting
2. **Multi-store Support** – Support for multiple store locations with consolidated dashboards
3. **Email Notifications** – Automated alerts via email for critical stock situations
4. **REST API Pagination** – Cursor-based pagination for large datasets
5. **Role-Based Access Control** – Manager, analyst, and viewer roles
6. **Data Upload UI** – CSV import for bulk product and sales data upload
7. **Supplier Integration** – Connect with supplier APIs for automated purchase orders
8. **Mobile App** – React Native mobile app for on-the-go inventory management
9. **Docker Deployment** – Containerized deployment with docker-compose
10. **Redis Caching** – Cache forecast results for improved API performance

---

## 🏗️ Built With

This project was built as a final-year engineering project demonstrating:
- Full-stack web development (React + FastAPI)
- Machine learning pipeline (feature engineering → model training → recursive forecasting)
- Database design and ORM (SQLite + SQLAlchemy)
- REST API design with authentication
- Professional UI/UX with interactive data visualizations
- Automated testing with pytest

---

*DemandCast - Turning data into demand intelligence.*
