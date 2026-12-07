"""
Model Training Script for DemandCast
Run from: DemandCast directory
"""

import pandas as pd
import numpy as np
import json
import joblib
from pathlib import Path
from datetime import datetime
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

BASE_DIR = Path(__file__).parent.parent
INPUT_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_featured.csv"
MODELS_DIR = BASE_DIR / "models" / "trained"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("DemandCast - Model Training")
print("=" * 70)

# 1. Load featured dataset
print(f"\n[1] Loading featured dataset from: {INPUT_PATH}")
df = pd.read_csv(INPUT_PATH)
df["date"] = pd.to_datetime(df["date"])
print(f"    Shape: {df.shape}")
print(f"    Date range: {df['date'].min().date()} to {df['date'].max().date()}")

# 2. Define features (X) and target (y)
FEATURES = [
    "day", "day_of_week", "week_of_year", "month", "quarter", "year",
    "is_weekend", "is_holiday", "is_promotion", "discount_pct", "unit_price",
    "lag_1", "lag_7", "lag_14", "lag_28",
    "rolling_mean_7", "rolling_mean_14", "rolling_mean_28", "rolling_std_7",
    "price_discount_interaction",
    "month_sin", "month_cos", "day_of_week_sin", "day_of_week_cos",
]

TARGET = "sales_quantity"

# Verify all features exist
missing_features = [f for f in FEATURES if f not in df.columns]
if missing_features:
    print(f"    ⚠ Missing features: {missing_features}")
    FEATURES = [f for f in FEATURES if f in df.columns]

print(f"\n[2] Features selected: {len(FEATURES)}")
print(f"    Target: {TARGET}")

X = df[FEATURES]
y = df[TARGET]

# 3. Time-based train/test split
print("\n[3] Time-based train/test split:")
split_date = pd.Timestamp("2023-10-01")
train_mask = df["date"] < split_date
test_mask = df["date"] >= split_date

X_train, y_train = X[train_mask], y[train_mask]
X_test, y_test = X[test_mask], y[test_mask]

print(f"    Train: {X_train.shape[0]:,} records (before {split_date.date()})")
print(f"    Test:  {X_test.shape[0]:,} records ({split_date.date()} onwards)")

# 4. Metric functions
def wmape(y_true, y_pred):
    """Weighted Mean Absolute Percentage Error."""
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    mask = y_true > 0
    if mask.sum() == 0:
        return float('inf')
    return np.sum(np.abs(y_true[mask] - y_pred[mask])) / np.sum(y_true[mask])

def evaluate_model(name, y_true, y_pred):
    """Compute and print all metrics."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    wm = wmape(y_true, y_pred)

    print(f"\n  {name} Metrics:")
    print(f"    MAE:   {mae:.4f}")
    print(f"    RMSE:  {rmse:.4f}")
    print(f"    R²:    {r2:.4f}")
    print(f"    WMAPE: {wm:.4f} ({wm*100:.2f}%)")

    return {"MAE": round(mae, 4), "RMSE": round(rmse, 4), "R2": round(r2, 4), "WMAPE": round(wm, 4)}

# 5. Create preprocessing pipeline
print("\n[4] Training RandomForestRegressor...")
rf_pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1,
    ))
])
rf_pipeline.fit(X_train, y_train)
print("    ✓ RandomForest trained!")

y_pred_rf = rf_pipeline.predict(X_test)
y_pred_rf = np.clip(y_pred_rf, 0, None)
rf_metrics = evaluate_model("RandomForest", y_test, y_pred_rf)

# 6. Train XGBRegressor
print("\n[5] Training XGBRegressor...")
xgb_pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("model", XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        random_state=42,
        verbosity=0,
    ))
])
xgb_pipeline.fit(X_train, y_train)
print("    ✓ XGBoost trained!")

y_pred_xgb = xgb_pipeline.predict(X_test)
y_pred_xgb = np.clip(y_pred_xgb, 0, None)
xgb_metrics = evaluate_model("XGBoost", y_test, y_pred_xgb)

# 7. Select best model by RMSE
print("\n[6] Model Comparison:")
print(f"    RandomForest RMSE: {rf_metrics['RMSE']:.4f}")
print(f"    XGBoost RMSE:      {xgb_metrics['RMSE']:.4f}")

if rf_metrics["RMSE"] <= xgb_metrics["RMSE"]:
    best_model_name = "RandomForest"
    best_pipeline = rf_pipeline
    other_model_name = "XGBoost"
    other_pipeline = xgb_pipeline
    best_metrics = rf_metrics
    other_metrics = xgb_metrics
else:
    best_model_name = "XGBoost"
    best_pipeline = xgb_pipeline
    other_model_name = "RandomForest"
    other_pipeline = rf_pipeline
    best_metrics = xgb_metrics
    other_metrics = rf_metrics

print(f"\n    ★ Best model: {best_model_name} (RMSE: {best_metrics['RMSE']:.4f})")

# 8. Save best model
best_model_path = MODELS_DIR / "best_model.joblib"
joblib.dump(best_pipeline, best_model_path)
print(f"\n[7] Saved best model to: {best_model_path}")

# Save other model
if other_model_name == "RandomForest":
    other_path = MODELS_DIR / "rf_model.joblib"
else:
    other_path = MODELS_DIR / "xgb_model.joblib"
joblib.dump(other_pipeline, other_path)
print(f"    Saved {other_model_name} model to: {other_path}")

# 9. Save feature list
feature_list_path = MODELS_DIR / "feature_list.json"
with open(feature_list_path, "w") as f:
    json.dump(FEATURES, f, indent=2)
print(f"    Saved feature list to: {feature_list_path}")

# 10. Save model metadata
metadata = {
    "model_name": best_model_name,
    "train_date": datetime.now().isoformat(),
    "metrics": best_metrics,
    "feature_count": len(FEATURES),
    "train_size": int(X_train.shape[0]),
    "test_size": int(X_test.shape[0]),
    "split_date": str(split_date.date()),
    "other_model": {
        "name": other_model_name,
        "metrics": other_metrics,
    }
}

metadata_path = MODELS_DIR / "model_metadata.json"
with open(metadata_path, "w") as f:
    json.dump(metadata, f, indent=2)
print(f"    Saved model metadata to: {metadata_path}")

# Also save test predictions for evaluate_model.py
test_df = df[test_mask].copy()
test_df["rf_predictions"] = y_pred_rf
test_df["xgb_predictions"] = y_pred_xgb
test_df["best_predictions"] = y_pred_rf if best_model_name == "RandomForest" else y_pred_xgb
predictions_path = MODELS_DIR / "test_predictions.csv"
test_df.to_csv(predictions_path, index=False)
print(f"    Saved test predictions to: {predictions_path}")

print("\n" + "=" * 70)
print("TRAINING SUMMARY")
print("=" * 70)
print(f"  Best Model:    {best_model_name}")
print(f"  MAE:           {best_metrics['MAE']:.4f}")
print(f"  RMSE:          {best_metrics['RMSE']:.4f}")
print(f"  R²:            {best_metrics['R2']:.4f}")
print(f"  WMAPE:         {best_metrics['WMAPE']*100:.2f}%")
print(f"  Train records: {X_train.shape[0]:,}")
print(f"  Test records:  {X_test.shape[0]:,}")
print(f"  Features used: {len(FEATURES)}")
print("\n✓ Model training complete!")
print("=" * 70)
