import pandas as pd
import numpy as np
import joblib
import json
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / 'models' / 'trained'
DATA_PATH = BASE_DIR / 'dataset' / 'processed' / 'retail_sales_processed.csv'

with open(MODELS_DIR / 'feature_list.json') as f:
    FEATURES = json.load(f)

INDIAN_HOLIDAYS_2025_2026 = {
    '2025-01-26','2025-03-14','2025-04-14','2025-04-18',
    '2025-08-15','2025-10-02','2025-10-20','2025-12-25',
    '2026-01-26','2026-03-14','2026-04-14','2026-08-15',
    '2026-10-02','2026-12-25',
}

def forecast_product(product_id, horizon=30, override_price=None, override_discount=None, override_promotion=None, model_name='best'):
    model_file = MODELS_DIR / ('best_model.joblib' if model_name == 'best' else f'{model_name}.joblib')
    if not model_file.exists():
        model_file = MODELS_DIR / 'rf_model.joblib'
    model = joblib.load(model_file)
    
    with open(MODELS_DIR / 'model_metadata.json') as f:
        meta = json.load(f)
    
    df = pd.read_csv(DATA_PATH)
    df['date'] = pd.to_datetime(df['date'])
    prod_hist = df[df['product_id'] == product_id].sort_values('date')
    if len(prod_hist) == 0:
        raise ValueError(f"Product {product_id} not found in historical data")
    
    profile = {
        'unit_price': float(prod_hist['unit_price'].iloc[-1]),
        'discount_pct': float(prod_hist['discount_pct'].mean()),
    }
    unit_price = override_price if override_price is not None else profile['unit_price']
    discount_pct = override_discount if override_discount is not None else profile['discount_pct']
    is_promotion = override_promotion if override_promotion is not None else 0
    
    history = list(prod_hist['sales_quantity'].values)
    if len(history) < 28:
        raise ValueError(f"Insufficient history for {product_id}")
    
    start_date = date.today() + timedelta(days=1)
    daily_preds = []
    recent = list(history[-60:])
    
    for i in range(horizon):
        d = start_date + timedelta(days=i)
        is_holiday = int(str(d) in INDIAN_HOLIDAYS_2025_2026)
        is_weekend = int(d.weekday() >= 5)
        week_of_year = d.isocalendar()[1]
        
        lag_1 = recent[-1]
        lag_7 = recent[-7] if len(recent) >= 7 else np.mean(recent)
        lag_14 = recent[-14] if len(recent) >= 14 else np.mean(recent)
        lag_28 = recent[-28] if len(recent) >= 28 else np.mean(recent)
        
        rolling_mean_7 = float(np.mean(recent[-7:]))
        rolling_mean_14 = float(np.mean(recent[-14:]))
        rolling_mean_28 = float(np.mean(recent[-28:]))
        rolling_std_7 = float(np.std(recent[-7:])) if len(recent[-7:]) > 1 else 0.0
        
        row = {
            'day': d.day,
            'day_of_week': d.weekday(),
            'week_of_year': week_of_year,
            'month': d.month,
            'quarter': (d.month - 1) // 3 + 1,
            'year': d.year,
            'is_weekend': is_weekend,
            'is_holiday': is_holiday,
            'is_promotion': is_promotion,
            'discount_pct': discount_pct,
            'unit_price': unit_price,
            'lag_1': lag_1,
            'lag_7': lag_7,
            'lag_14': lag_14,
            'lag_28': lag_28,
            'rolling_mean_7': rolling_mean_7,
            'rolling_mean_14': rolling_mean_14,
            'rolling_mean_28': rolling_mean_28,
            'rolling_std_7': rolling_std_7,
            'price_discount_interaction': unit_price * discount_pct,
            'month_sin': np.sin(2 * np.pi * d.month / 12),
            'month_cos': np.cos(2 * np.pi * d.month / 12),
            'day_of_week_sin': np.sin(2 * np.pi * d.weekday() / 7),
            'day_of_week_cos': np.cos(2 * np.pi * d.weekday() / 7),
        }
        
        X = pd.DataFrame([row])[FEATURES]
        pred = max(0, round(float(model.predict(X)[0])))
        daily_preds.append({'date': str(d), 'predicted_demand': pred})
        recent.append(pred)
    
    return {
        'product_id': product_id,
        'model_used': meta.get('best_model', 'XGBoost'),
        'daily_forecasts': daily_preds,
        'demand_7_days': sum(p['predicted_demand'] for p in daily_preds[:7]),
        'demand_15_days': sum(p['predicted_demand'] for p in daily_preds[:15]),
        'demand_30_days': sum(p['predicted_demand'] for p in daily_preds[:30]),
        'metrics': meta.get('metrics', {}).get(meta.get('best_model', 'XGBoost'), {}),
    }

if __name__ == '__main__':
    result = forecast_product('P001', horizon=30)
    print(f"P001: 7d={result['demand_7_days']}, 15d={result['demand_15_days']}, 30d={result['demand_30_days']}")
    print(f"Model: {result['model_used']}")
