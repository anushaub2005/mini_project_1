"""
Generate synthetic retail sales dataset with realistic patterns.
Run from: DemandCast directory
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

# Set seed for reproducibility
np.random.seed(42)

# Base path
BASE_DIR = Path(__file__).parent.parent.parent
DEMANDCAST_DIR = Path(__file__).parent.parent
OUTPUT_DIR = DEMANDCAST_DIR / "dataset" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_PATH = OUTPUT_DIR / "retail_sales_data.csv"

# Date range: 2 years
start_date = pd.Timestamp("2022-01-01")
end_date = pd.Timestamp("2023-12-31")
dates = pd.date_range(start_date, end_date, freq="D")

# Products with categories
PRODUCTS = [
    ("P001", "Samsung 4K TV", "Electronics"),
    ("P002", "iPhone Case", "Electronics"),
    ("P003", "Laptop Stand", "Electronics"),
    ("P004", "Wireless Mouse", "Electronics"),
    ("P005", "Basmati Rice 5kg", "Groceries"),
    ("P006", "Olive Oil 1L", "Groceries"),
    ("P007", "Whole Wheat Bread", "Groceries"),
    ("P008", "Almond Milk 1L", "Groceries"),
    ("P009", "Men's Jeans", "Clothing"),
    ("P010", "Women's Kurta", "Clothing"),
    ("P011", "Winter Jacket", "Clothing"),
    ("P012", "Sports Shoes", "Clothing"),
    ("P013", "Indoor Plant Pot", "Home & Garden"),
    ("P014", "Garden Hose 15m", "Home & Garden"),
    ("P015", "Throw Pillow Set", "Home & Garden"),
    ("P016", "Scented Candles", "Home & Garden"),
    ("P017", "Yoga Mat", "Sports"),
    ("P018", "Dumbbell Set", "Sports"),
    ("P019", "Cricket Bat", "Sports"),
    ("P020", "Running Shorts", "Sports"),
]

# Base prices per product (realistic Indian market prices in INR equivalent scale)
BASE_PRICES = {
    "P001": 45000, "P002": 599, "P003": 1299, "P004": 899,
    "P005": 350, "P006": 450, "P007": 65, "P008": 120,
    "P009": 1499, "P010": 799, "P011": 2999, "P012": 2499,
    "P013": 299, "P014": 799, "P015": 1099, "P016": 349,
    "P017": 999, "P018": 3499, "P019": 2199, "P020": 599,
}

# Base daily sales volumes per product (units/day)
BASE_SALES = {
    "P001": 8, "P002": 45, "P003": 20, "P004": 35,
    "P005": 80, "P006": 55, "P007": 120, "P008": 70,
    "P009": 30, "P010": 40, "P011": 15, "P012": 25,
    "P013": 18, "P014": 10, "P015": 12, "P016": 22,
    "P017": 20, "P018": 12, "P019": 18, "P020": 28,
}

# Indian major holidays (date -> name)
INDIAN_HOLIDAYS = {
    # 2022
    "2022-01-26": "Republic Day",
    "2022-03-18": "Holi",
    "2022-04-14": "Baisakhi",
    "2022-04-15": "Ram Navami",
    "2022-08-15": "Independence Day",
    "2022-10-02": "Gandhi Jayanti",
    "2022-10-02": "Dussehra",
    "2022-10-24": "Diwali",
    "2022-10-25": "Diwali",
    "2022-10-26": "Diwali",
    "2022-11-08": "Guru Nanak Jayanti",
    "2022-12-25": "Christmas",
    "2022-12-31": "New Year Eve",
    # 2023
    "2023-01-01": "New Year",
    "2023-01-26": "Republic Day",
    "2023-03-07": "Holi",
    "2023-03-30": "Ram Navami",
    "2023-04-14": "Baisakhi",
    "2023-08-15": "Independence Day",
    "2023-10-02": "Gandhi Jayanti",
    "2023-10-24": "Dussehra",
    "2023-11-12": "Diwali",
    "2023-11-13": "Diwali",
    "2023-11-14": "Diwali",
    "2023-11-27": "Guru Nanak Jayanti",
    "2023-12-25": "Christmas",
    "2023-12-31": "New Year Eve",
}

HOLIDAY_SET = set(INDIAN_HOLIDAYS.keys())


def get_seasonality(date, category):
    """Return seasonality multiplier based on month and category."""
    month = date.month
    day_of_week = date.dayofweek  # 0=Mon, 6=Sun

    # Festive season Oct-Dec: big boost for all
    festive_months = {10: 1.4, 11: 1.6, 12: 1.3}
    base_seasonal = festive_months.get(month, 1.0)

    # Summer months boost for some categories
    if month in [4, 5, 6]:
        if category == "Sports":
            base_seasonal *= 1.2
        elif category == "Home & Garden":
            base_seasonal *= 1.15

    # Winter boost for Clothing
    if month in [11, 12, 1, 2]:
        if category == "Clothing":
            base_seasonal *= 1.3

    # Groceries slightly higher in festival months
    if month in [10, 11]:
        if category == "Groceries":
            base_seasonal *= 1.1

    # Weekend effect (Sat=5, Sun=6)
    weekend_boost = 1.0
    if day_of_week >= 5:
        if category in ["Clothing", "Sports", "Home & Garden"]:
            weekend_boost = 1.25
        elif category == "Electronics":
            weekend_boost = 1.15
        elif category == "Groceries":
            weekend_boost = 1.3

    return base_seasonal * weekend_boost


def get_promotion_flag(date, product_id):
    """Return 1 if there's a promotion on this day."""
    # Promotions around holidays and weekends
    is_promo = 0
    date_str = date.strftime("%Y-%m-%d")
    month = date.month
    day = date.day
    day_of_week = date.dayofweek

    # Big sales events
    if month == 10 and day in range(5, 15):  # Big Billion Days
        is_promo = 1
    elif month == 7 and day in range(1, 8):  # Prime Day analog
        is_promo = 1
    elif month == 11 and day in range(10, 20):  # Pre-Diwali sale
        is_promo = 1
    elif month == 1 and day in range(1, 8):  # New Year sale
        is_promo = 1
    elif month == 8 and day in range(10, 20):  # Independence Day sale
        is_promo = 1
    elif month == 3 and day in range(1, 8):  # Holi sale
        is_promo = 1
    elif day_of_week == 4 and np.random.random() < 0.3:  # Random Friday promos
        is_promo = 1

    return is_promo


def get_temperature(date):
    """Return approximate temperature (Celsius) for Indian climate."""
    month = date.month
    # Approximate monthly mean temps for central India
    monthly_temps = {
        1: 15, 2: 18, 3: 25, 4: 32, 5: 38,
        6: 35, 7: 30, 8: 29, 9: 28, 10: 25,
        11: 20, 12: 16
    }
    base_temp = monthly_temps[month]
    noise = np.random.normal(0, 2)
    return round(base_temp + noise, 1)


def generate_sales(date, product_id, category, is_holiday, is_promotion):
    """Generate realistic sales quantity."""
    base = BASE_SALES[product_id]
    seasonal = get_seasonality(date, category)

    # Holiday spike: depends on category
    holiday_boost = 1.0
    if is_holiday:
        if category in ["Electronics", "Clothing", "Sports"]:
            holiday_boost = 1.8
        elif category == "Groceries":
            holiday_boost = 1.4
        else:
            holiday_boost = 1.5

    # Promotion boost
    promo_boost = 1.5 if is_promotion else 1.0

    # Long-term trend (slight growth over 2 years)
    days_from_start = (date - start_date).days
    trend = 1.0 + 0.0002 * days_from_start  # ~15% growth over 2 years

    # Product-specific trend
    product_trends = {
        "P001": 0.9,  # TVs slightly declining
        "P002": 1.1,  # Phone cases growing
        "P017": 1.2,  # Yoga mats growing (health trend)
        "P018": 1.15,  # Dumbbells growing
        "P005": 0.95,  # Commodity stable
    }
    prod_trend = product_trends.get(product_id, 1.0)

    # Combine all effects
    expected = base * seasonal * holiday_boost * promo_boost * trend * prod_trend

    # Add random noise (Poisson-like)
    noise_std = max(1, expected * 0.15)
    sales = max(0, int(np.random.normal(expected, noise_std)))
    return sales


def generate_inventory(sales, product_id, date):
    """Generate inventory level (stock on hand)."""
    # Inventory roughly = 7-30 days of stock minus daily sales
    base = BASE_SALES[product_id]
    target_days = np.random.randint(7, 31)
    base_inventory = int(base * target_days)
    # Random variation
    inventory = max(0, base_inventory + np.random.randint(-base_inventory // 4, base_inventory // 4))
    return inventory


# Generate all records
print("Generating synthetic retail dataset...")
records = []

for product_id, product_name, category in PRODUCTS:
    print(f"  Generating data for {product_id} - {product_name}...")
    base_price = BASE_PRICES[product_id]

    for date in dates:
        date_str = date.strftime("%Y-%m-%d")

        is_holiday = 1 if date_str in HOLIDAY_SET else 0
        is_promotion = get_promotion_flag(date, product_id)

        # Price: varies slightly (restocking, competition)
        price_variation = np.random.uniform(0.95, 1.05)
        unit_price = round(base_price * price_variation, 2)

        # Discount on promotion days
        if is_promotion:
            discount_pct = round(np.random.uniform(0.05, 0.40), 2)
        elif is_holiday:
            discount_pct = round(np.random.uniform(0.03, 0.20), 2)
        else:
            discount_pct = round(np.random.uniform(0.0, 0.10), 2)

        sales = generate_sales(date, product_id, category, is_holiday, is_promotion)
        inventory = generate_inventory(sales, product_id, date)
        temperature = get_temperature(date)

        records.append({
            "date": date_str,
            "product_id": product_id,
            "product_name": product_name,
            "category": category,
            "sales_quantity": sales,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "inventory_level": inventory,
            "is_holiday": is_holiday,
            "is_promotion": is_promotion,
            "temperature": temperature,
        })

df = pd.DataFrame(records)

print(f"\nDataset generated:")
print(f"  Total records: {len(df):,}")
print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
print(f"  Products: {df['product_id'].nunique()}")
print(f"  Categories: {df['category'].nunique()}")
print(f"\nSales quantity stats:")
print(df["sales_quantity"].describe())

df.to_csv(OUTPUT_PATH, index=False)
print(f"\nDataset saved to: {OUTPUT_PATH}")
