"""
Data Preprocessing Script for DemandCast
Run from: DemandCast directory
"""

import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
INPUT_PATH = BASE_DIR / "dataset" / "raw" / "retail_sales_data.csv"
OUTPUT_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_processed.csv"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("DemandCast - Data Preprocessing")
print("=" * 60)

# 1. Load raw CSV
print(f"\n[1] Loading raw data from: {INPUT_PATH}")
df = pd.read_csv(INPUT_PATH)
print(f"    Shape: {df.shape}")
print(f"    Columns: {list(df.columns)}")

# 2. Check for missing values
print("\n[2] Missing Values Report:")
missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
missing_report = pd.DataFrame({"count": missing, "pct": missing_pct})
missing_with_data = missing_report[missing_report["count"] > 0]
if len(missing_with_data) == 0:
    print("    ✓ No missing values found!")
else:
    print(missing_with_data)

# 3. Remove duplicates
print("\n[3] Removing Duplicates:")
before = len(df)
df = df.drop_duplicates()
after = len(df)
print(f"    Removed {before - after} duplicate rows. Remaining: {after:,}")

# 4. Convert date to datetime
print("\n[4] Converting date column to datetime:")
df["date"] = pd.to_datetime(df["date"])
print(f"    ✓ Date range: {df['date'].min().date()} to {df['date'].max().date()}")

# 5. Validate data types
print("\n[5] Validating Data Types:")
expected_types = {
    "product_id": "object",
    "product_name": "object",
    "category": "object",
    "sales_quantity": "int64",
    "unit_price": "float64",
    "discount_pct": "float64",
    "inventory_level": "int64",
    "is_holiday": "int64",
    "is_promotion": "int64",
    "temperature": "float64",
}

for col, expected in expected_types.items():
    if col in df.columns:
        actual = str(df[col].dtype)
        # Try to cast if mismatch
        if "int" in expected and "float" in actual:
            df[col] = df[col].astype(int)
            actual = str(df[col].dtype)
        status = "✓" if expected.replace("64", "") in actual else "⚠"
        print(f"    {status} {col}: {actual}")

# Ensure non-negative values
print("\n    Ensuring non-negative values:")
for col in ["sales_quantity", "unit_price", "inventory_level"]:
    neg_count = (df[col] < 0).sum()
    if neg_count > 0:
        df[col] = df[col].clip(lower=0)
        print(f"    ⚠ Fixed {neg_count} negative values in {col}")
    else:
        print(f"    ✓ {col}: all values non-negative")

# Ensure discount_pct in [0, 0.5]
df["discount_pct"] = df["discount_pct"].clip(0.0, 0.5)
print("    ✓ discount_pct clipped to [0.0, 0.5]")

# Ensure binary flags are 0/1
for col in ["is_holiday", "is_promotion"]:
    df[col] = df[col].clip(0, 1).astype(int)
print("    ✓ Binary flags validated (is_holiday, is_promotion)")

# 6. Handle outliers (IQR method, cap at 1.5 IQR)
print("\n[6] Handling Outliers (IQR method):")
numeric_cols = ["sales_quantity", "unit_price", "inventory_level", "temperature"]

for col in numeric_cols:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR

    outliers_below = (df[col] < lower_bound).sum()
    outliers_above = (df[col] > upper_bound).sum()

    df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)

    total_outliers = outliers_below + outliers_above
    if total_outliers > 0:
        print(f"    ⚠ {col}: {total_outliers} outliers capped (below: {outliers_below}, above: {outliers_above})")
        print(f"        Bounds: [{lower_bound:.2f}, {upper_bound:.2f}]")
    else:
        print(f"    ✓ {col}: no outliers found")

# 7. Save processed data
print(f"\n[7] Saving processed data to: {OUTPUT_PATH}")
df.to_csv(OUTPUT_PATH, index=False)
print(f"    ✓ Saved {len(df):,} records")

# 8. Summary report
print("\n" + "=" * 60)
print("PREPROCESSING SUMMARY REPORT")
print("=" * 60)
print(f"  Raw records:        {before:>10,}")
print(f"  After dedup:        {after:>10,}")
print(f"  Final records:      {len(df):>10,}")
print(f"  Products:           {df['product_id'].nunique():>10}")
print(f"  Categories:         {df['category'].nunique():>10}")
print(f"  Date range:         {df['date'].min().date()} to {df['date'].max().date()}")
print(f"\n  Sales Quantity:")
print(f"    Min: {df['sales_quantity'].min():.0f}")
print(f"    Max: {df['sales_quantity'].max():.0f}")
print(f"    Mean: {df['sales_quantity'].mean():.2f}")
print(f"    Std: {df['sales_quantity'].std():.2f}")
print(f"\n  Unit Price:")
print(f"    Min: {df['unit_price'].min():.2f}")
print(f"    Max: {df['unit_price'].max():.2f}")
print(f"    Mean: {df['unit_price'].mean():.2f}")
print(f"\n  Holiday records: {df['is_holiday'].sum():,} ({df['is_holiday'].mean()*100:.1f}%)")
print(f"  Promotion records: {df['is_promotion'].sum():,} ({df['is_promotion'].mean()*100:.1f}%)")
print("\n✓ Preprocessing complete!")
print("=" * 60)
