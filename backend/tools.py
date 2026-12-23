"""チャットボットが呼べる関数（読み取り専用）"""
import sqlite3
from pathlib import Path

import forecast as fc

DB_URI = f"{(Path(__file__).parent / 'stores.db').as_uri()}?mode=ro"   # 読み取り専用で開く

TOOLS = [
    {"name": "get_forecast",
     "description": "店舗の将来の売上を予測する。保存はしない。",
     "input_schema": {"type": "object", "properties": {
         "store": {"type": "integer", "description": "店舗番号"},
         "start_date": {"type": "string", "description": "開始日 YYYY-MM-DD"},
         "days": {"type": "integer", "description": "日数（1〜3000）"},
         "promo": {"type": "string", "enum": ["none", "weekdays"],
                   "description": "none=プロモなし, weekdays=月〜金プロモ"}},
         "required": ["store", "start_date", "days"]}},
    {"name": "get_store_info",
     "description": "店舗の情報（タイプ、品揃え、競合、Promo2、メモ）を取得する。",
     "input_schema": {"type": "object", "properties": {"store": {"type": "integer"}},
                      "required": ["store"]}},
    {"name": "get_accuracy",
     "description": "店舗の、検証データでの予測精度（%）を取得する。",
     "input_schema": {"type": "object", "properties": {"store": {"type": "integer"}},
                      "required": ["store"]}},
    {"name": "list_weak_stores",
     "description": "検証精度が指定の値より低い店舗を、低い順に返す。",
     "input_schema": {"type": "object", "properties": {
         "threshold": {"type": "number", "description": "精度の基準（%）。例 80"},
         "limit": {"type": "integer", "description": "最大件数"}}, "required": []}},
    
]


def get_store_info(store):
    c = sqlite3.connect(DB_URI, uri=True)
    c.row_factory = sqlite3.Row
    r = c.execute("SELECT * FROM stores WHERE Store=?", (int(store),)).fetchone()
    c.close()
    return dict(r) if r else {"error": f"店舗{store}は見つかりません"}


def get_accuracy(store):    
    s = int(store)
    if s not in fc.acc.index:
        return {"error": f"店舗{store}の精度データがありません"}
    return {"store": s, "validation_accuracy_pct": round(float(fc.acc.loc[s]), 1)}


def list_weak_stores(threshold=80, limit=10):
    w = fc.acc[fc.acc < threshold].sort_values().head(int(limit))
    return {"threshold": threshold,
            "stores": [{"store": int(i), "accuracy_pct": round(float(v), 1)} for i, v in w.items()]}




def run_tool(name, args):
    try:
        if name == "get_forecast":
            return fc.forecast(args["store"], args["start_date"], args["days"], args.get("promo", "none"))
        if name == "get_store_info":
            return get_store_info(args["store"])
        if name == "get_accuracy":
            return get_accuracy(args["store"])
        if name == "list_weak_stores":
            return list_weak_stores(args.get("threshold", 80), args.get("limit", 10))
        return {"error": f"未知のツール: {name}"}
        
    except Exception as e:
        return {"error": f"ツールの実行に失敗しました: {e}"}
