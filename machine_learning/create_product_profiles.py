"""Create product profiles metadata for forecasting."""
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_featured.csv"
MODELS_DIR = BASE_DIR / "models" / "trained"
META_PATH = MODELS_DIR / "model_metadata.json"

df = pd.read_csv(DATA_PATH)

# Encode category if not already encoded
if "category_encoded" not in df.columns:
    cat_map = {c: i for i, c in enumerate(df["category"].unique())}
    df["category_encoded"] = df["category"].map(cat_map)
else:
    cat_map = {}

# Build product profiles
profiles = []
for pid, grp in df.groupby("product_id"):
    profiles.append({
        "product_id": pid,
        "product_name": str(grp["product_name"].iloc[0]),
        "category": str(grp["category"].iloc[0]),
        "category_encoded": int(grp["category_encoded"].iloc[0]),
        "unit_price": float(grp["unit_price"].mean()),
        "selling_price": float(grp["unit_price"].mean() * (1 - grp["discount_pct"].mean())),
        "discount_pct": float(grp["discount_pct"].mean()),
        "avg_sales": float(grp["sales_quantity"].mean()),
        "total_records": int(len(grp)),
    })

if META_PATH.exists():
    with open(META_PATH, "r") as f:
        meta = json.load(f)
else:
    meta = {}

meta["product_profiles"] = profiles
with open(META_PATH, "w") as f:
    json.dump(meta, f, indent=2)

print(f"Updated metadata with {len(profiles)} product profiles.")
