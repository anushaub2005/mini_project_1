"""
Feature Engineering Script for DemandCast
Run from: DemandCast directory
"""

import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
INPUT_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_processed.csv"
OUTPUT_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_featured.csv"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("DemandCast - Feature Engineering")
print("=" * 60)

# 1. Load processed data
print(f"\n[1] Loading processed data from: {INPUT_PATH}")
df = pd.read_csv(INPUT_PATH)
df["date"] = pd.to_datetime(df["date"])
print(f"    Shape: {df.shape}")

# 2. Sort by product_id and date
print("\n[2] Sorting by product_id and date...")
df = df.sort_values(["product_id", "date"]).reset_index(drop=True)

# 3. Create features
print("\n[3] Creating features...")

# --- Calendar features ---
df["day"] = df["date"].dt.day
df["day_of_week"] = df["date"].dt.dayofweek  # 0=Mon, 6=Sun
df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)
df["month"] = df["date"].dt.month
df["quarter"] = df["date"].dt.quarter
df["year"] = df["date"].dt.year
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
print("    ✓ Calendar features: day, day_of_week, week_of_year, month, quarter, year, is_weekend")

# --- Lag features (per product, no data leakage) ---
print("    Creating lag features...")
for lag in [1, 7, 14, 28]:
    df[f"lag_{lag}"] = df.groupby("product_id")["sales_quantity"].shift(lag)
    print(f"    ✓ lag_{lag} created")

# --- Rolling features (per product, shifted by 1 to avoid leakage) ---
print("    Creating rolling features...")
for window in [7, 14, 28]:
    df[f"rolling_mean_{window}"] = (
        df.groupby("product_id")["sales_quantity"]
        .transform(lambda x: x.shift(1).rolling(window=window, min_periods=1).mean())
    )
    print(f"    ✓ rolling_mean_{window} created")

df["rolling_std_7"] = (
    df.groupby("product_id")["sales_quantity"]
    .transform(lambda x: x.shift(1).rolling(window=7, min_periods=2).std())
)
print("    ✓ rolling_std_7 created")

# --- Price-discount interaction ---
df["price_discount_interaction"] = df["unit_price"] * (1 - df["discount_pct"])
print("    ✓ price_discount_interaction created")

# --- Cyclical encoding ---
df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12)
df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12)
df["day_of_week_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
df["day_of_week_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)
print("    ✓ Cyclical encodings: month_sin, month_cos, day_of_week_sin, day_of_week_cos")

# 4. Drop rows with NaN (from lag creation)
print("\n[4] Dropping rows with NaN from lag features...")
before = len(df)
df = df.dropna().reset_index(drop=True)
after = len(df)
print(f"    Dropped {before - after:,} rows. Remaining: {after:,}")

# 5. Save featured dataset
print(f"\n[5] Saving featured dataset to: {OUTPUT_PATH}")
df.to_csv(OUTPUT_PATH, index=False)
print(f"    ✓ Saved {len(df):,} records")

# 6. Print feature statistics
print("\n" + "=" * 60)
print("FEATURE STATISTICS")
print("=" * 60)
feature_cols = [
    "day", "day_of_week", "week_of_year", "month", "quarter", "year",
    "is_weekend", "lag_1", "lag_7", "lag_14", "lag_28",
    "rolling_mean_7", "rolling_mean_14", "rolling_mean_28", "rolling_std_7",
    "price_discount_interaction", "month_sin", "month_cos",
    "day_of_week_sin", "day_of_week_cos",
]

print(f"\n{'Feature':<30} {'Mean':>10} {'Std':>10} {'Min':>10} {'Max':>10}")
print("-" * 70)
for col in feature_cols:
    if col in df.columns:
        print(f"  {col:<28} {df[col].mean():>10.2f} {df[col].std():>10.2f} "
              f"{df[col].min():>10.2f} {df[col].max():>10.2f}")

print(f"\n  Total features created: {len([c for c in feature_cols if c in df.columns])}")
print(f"  Final dataset shape: {df.shape}")
print("\n✓ Feature engineering complete!")
print("=" * 60)
