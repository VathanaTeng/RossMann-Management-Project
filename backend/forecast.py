"""予測ロジック（モデル + features.py + DBの店舗情報）"""
import sqlite3
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from features import build_features

BASE = Path(__file__).parent
MODEL_DIR = BASE / 'model'

model = XGBRegressor()
model.load_model(str(MODEL_DIR / 'rossmann_xgb.json'))
scaler = joblib.load(MODEL_DIR / 'scaler.pkl')
cols = joblib.load(MODEL_DIR / 'columns.pkl')
acc = pd.read_csv(MODEL_DIR / 'accuracy_per_store_val.csv').set_index('Store').iloc[:, 0]


def store_table():
    with sqlite3.connect(BASE / 'stores.db') as c:
        return pd.read_sql("SELECT * FROM stores", c)


def forecast(store, start_date, days=7, promo="none"):
    days = max(1, min(int(days), 3000))
    si = store_table()
    if int(store) not in set(si['Store']):
        return {"error": f"店舗{store}は見つかりません"}
    dates = pd.date_range(pd.Timestamp(start_date), periods=days)
    df = pd.DataFrame({'Store': int(store), 'Date': dates})
    dow = dates.dayofweek.values                      # 月曜 = 0
    df['Promo'] = (dow < 5).astype(int) if promo == "weekdays" else 0
    df['SchoolHoliday'] = 0
    df['StateHoliday'] = '0'
    X = build_features(df, si, scaler, cols)
    pred = np.clip(model.predict(X), 0, None)
    pred[dow == 6] = 0                                # 日曜は休業
    s = pd.Series(pred.round(0), index=dates)
    open_days = s[s > 0]
    weekly = s.resample('W').sum()
    res = {
        "store": int(store), "start_date": str(dates[0].date()), "days": days,
        "promo_assumption": "月〜金プロモあり" if promo == "weekdays" else "プロモなし",
        "total_sales": float(s.sum()),
        "avg_per_open_day": float(open_days.mean()) if len(open_days) else 0.0,
        "validation_accuracy_pct": round(float(acc.loc[int(store)]), 1) if int(store) in acc.index else None,
        "weekly_totals": [{"week_ending": str(d.date()), "sales": float(v)} for d, v in weekly.items()],
    }
    if days <= 14:
        res["daily"] = [{"date": str(d.date()), "sales": float(v)} for d, v in s.items()]
    return res
