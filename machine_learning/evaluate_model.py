"""
Model Evaluation Script for DemandCast
Run from: DemandCast directory
"""

import pandas as pd
import numpy as np
import json
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / "models" / "trained"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

FEATURED_PATH = BASE_DIR / "dataset" / "processed" / "retail_sales_featured.csv"
BEST_MODEL_PATH = MODELS_DIR / "best_model.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"
FEATURE_LIST_PATH = MODELS_DIR / "feature_list.json"

print("=" * 70)
print("DemandCast - Model Evaluation")
print("=" * 70)

# 1. Load model and metadata
print(f"\n[1] Loading best model from: {BEST_MODEL_PATH}")
model = joblib.load(BEST_MODEL_PATH)
with open(METADATA_PATH) as f:
    metadata = json.load(f)
with open(FEATURE_LIST_PATH) as f:
    FEATURES = json.load(f)

print(f"    Model: {metadata['model_name']}")
print(f"    Trained: {metadata['train_date']}")

# 2. Load test data
print(f"\n[2] Loading featured dataset from: {FEATURED_PATH}")
df = pd.read_csv(FEATURED_PATH)
df["date"] = pd.to_datetime(df["date"])

split_date = pd.Timestamp(metadata.get("split_date", "2023-10-01"))
test_mask = df["date"] >= split_date
test_df = df[test_mask].copy()
print(f"    Test records: {len(test_df):,}")

X_test = test_df[FEATURES]
y_test = test_df["sales_quantity"]

# 3. Generate predictions
print("\n[3] Generating predictions...")
y_pred = model.predict(X_test)
y_pred = np.clip(y_pred, 0, None)
test_df["predicted"] = y_pred
test_df["residual"] = y_test.values - y_pred

# 4. Calculate metrics
def wmape(y_true, y_pred):
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    mask = y_true > 0
    return np.sum(np.abs(y_true[mask] - y_pred[mask])) / np.sum(y_true[mask])

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)
wm = wmape(y_test, y_pred)

print(f"\n[4] Test Set Metrics:")
print(f"    MAE:   {mae:.4f}")
print(f"    RMSE:  {rmse:.4f}")
print(f"    R²:    {r2:.4f}")
print(f"    WMAPE: {wm:.4f} ({wm*100:.2f}%)")

# 5. Create plots
print("\n[5] Creating evaluation plots...")

# --- Plot 1: Actual vs Predicted ---
fig, ax = plt.subplots(figsize=(12, 6))
# Sample for readability
sample = test_df.sample(min(500, len(test_df)), random_state=42).sort_values("date")
ax.scatter(sample["sales_quantity"], sample["predicted"], alpha=0.5, s=15, color="#4C9BE8")
max_val = max(sample["sales_quantity"].max(), sample["predicted"].max())
ax.plot([0, max_val], [0, max_val], "r--", linewidth=2, label="Perfect prediction")
ax.set_xlabel("Actual Sales Quantity", fontsize=12)
ax.set_ylabel("Predicted Sales Quantity", fontsize=12)
ax.set_title(f"Actual vs Predicted Sales - {metadata['model_name']}\n"
             f"MAE={mae:.2f}, RMSE={rmse:.2f}, R²={r2:.3f}", fontsize=13)
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plot_path = REPORTS_DIR / "actual_vs_predicted.png"
plt.savefig(plot_path, dpi=150, bbox_inches="tight")
plt.close()
print(f"    ✓ Saved: {plot_path}")

# --- Plot 2: Feature Importance ---
try:
    # Get feature importances from the pipeline
    model_step = model.named_steps.get("model")
    if hasattr(model_step, "feature_importances_"):
        importances = model_step.feature_importances_
        feat_imp_df = pd.DataFrame({
            "Feature": FEATURES,
            "Importance": importances
        }).sort_values("Importance", ascending=True).tail(20)

        fig, ax = plt.subplots(figsize=(10, 8))
        bars = ax.barh(feat_imp_df["Feature"], feat_imp_df["Importance"], color="#4C9BE8")
        ax.set_xlabel("Feature Importance", fontsize=12)
        ax.set_title(f"Top Feature Importances - {metadata['model_name']}", fontsize=13)
        ax.grid(True, axis="x", alpha=0.3)
        plt.tight_layout()
        fi_path = REPORTS_DIR / "feature_importance.png"
        plt.savefig(fi_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"    ✓ Saved: {fi_path}")
    else:
        print("    ⚠ Feature importances not available for this model type")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.text(0.5, 0.5, "Feature importances\nnot available", ha="center", va="center",
                fontsize=14, transform=ax.transAxes)
        plt.savefig(REPORTS_DIR / "feature_importance.png", dpi=100)
        plt.close()
except Exception as e:
    print(f"    ⚠ Could not plot feature importance: {e}")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.text(0.5, 0.5, f"Error: {e}", ha="center", va="center", fontsize=10, transform=ax.transAxes)
    plt.savefig(REPORTS_DIR / "feature_importance.png", dpi=100)
    plt.close()

# --- Plot 3: Residuals ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Residuals vs predicted
axes[0].scatter(y_pred[:500], test_df["residual"].values[:500], alpha=0.4, s=15, color="#4C9BE8")
axes[0].axhline(y=0, color="r", linestyle="--", linewidth=2)
axes[0].set_xlabel("Predicted Values", fontsize=12)
axes[0].set_ylabel("Residuals", fontsize=12)
axes[0].set_title("Residuals vs Predicted", fontsize=13)
axes[0].grid(True, alpha=0.3)

# Residuals distribution
axes[1].hist(test_df["residual"], bins=50, color="#4C9BE8", edgecolor="white", alpha=0.8)
axes[1].axvline(x=0, color="r", linestyle="--", linewidth=2)
axes[1].set_xlabel("Residual", fontsize=12)
axes[1].set_ylabel("Count", fontsize=12)
axes[1].set_title("Residuals Distribution", fontsize=13)
axes[1].grid(True, alpha=0.3, axis="y")

plt.suptitle(f"Residual Analysis - {metadata['model_name']}", fontsize=14, y=1.02)
plt.tight_layout()
residuals_path = REPORTS_DIR / "residuals.png"
plt.savefig(residuals_path, dpi=150, bbox_inches="tight")
plt.close()
print(f"    ✓ Saved: {residuals_path}")

# 6. Performance summary
print("\n" + "=" * 70)
print("PERFORMANCE SUMMARY")
print("=" * 70)
print(f"  Model:              {metadata['model_name']}")
print(f"  Test Period:        {split_date.date()} to {test_df['date'].max().date()}")
print(f"  Test Samples:       {len(test_df):,}")
print(f"")
print(f"  MAE:                {mae:.4f}  (avg absolute error)")
print(f"  RMSE:               {rmse:.4f}  (penalizes large errors)")
print(f"  R²:                 {r2:.4f}  (variance explained)")
print(f"  WMAPE:              {wm*100:.2f}%  (weighted % error)")
print(f"")
print(f"  Mean actual sales:  {y_test.mean():.2f}")
print(f"  Mean pred sales:    {y_pred.mean():.2f}")
print(f"  Residual std:       {test_df['residual'].std():.4f}")
print(f"")
print(f"  By category performance:")
for cat in test_df["category"].unique():
    cat_mask = test_df["category"] == cat
    cat_mae = mean_absolute_error(y_test[cat_mask], y_pred[cat_mask])
    cat_r2 = r2_score(y_test[cat_mask], y_pred[cat_mask])
    print(f"    {cat:<20}: MAE={cat_mae:.2f}, R²={cat_r2:.3f}")

print("\n✓ Evaluation complete! Plots saved to reports/")
print("=" * 70)
