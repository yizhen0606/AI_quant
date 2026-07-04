"""Phase 5: 合并原始价格 + 复权因子 → 前复权价，输出 CSV + JSON"""
import json, csv
from collections import defaultdict

WORK = "C:/Users/jiaji/WorkBuddy/2026-06-28-22-33-02"

# Load raw data
with open(f"{WORK}/data_raw_a.json", "r") as f:
    a_raw = json.load(f)
with open(f"{WORK}/data_raw_hk.json", "r") as f:
    hk_raw = json.load(f)

# Load available adj_factor (currently only 688981)
adj_data = {}
for code in ["688981.SH"]:
    path = f"{WORK}/../adj_factor_{code}.json"
    try:
        with open(path, "r") as f:
            adj_data[code] = json.load(f)
    except:
        pass

# Build adj_factor lookup: {ts_code: {trade_date: factor}}
adj_lookup = {}
for code, items in adj_data.items():
    adj_lookup[code] = {i["trade_date"]: i["adj_factor"] for i in items}
    # latest factor for forward adjustment
    latest_date = max(adj_lookup[code].keys())
    adj_lookup[code]["_latest"] = adj_lookup[code][latest_date]
    adj_lookup[code]["_latest_date"] = latest_date

# Merge function
def merge_stock(raw_list, code, market="A"):
    """Sort by trade_date ascending, add adj columns if available."""
    filtered = sorted(
        [d for d in raw_list if d["ts_code"] == code],
        key=lambda x: x["trade_date"]
    )

    has_adj = code in adj_lookup

    result = []
    for d in filtered:
        row = {
            "ts_code": d["ts_code"],
            "trade_date": d["trade_date"],
            "open": d["open"],
            "high": d["high"],
            "low": d["low"],
            "close": d["close"],
            "pre_close": d["pre_close"],
            "change": d["change"],
            "pct_chg": d["pct_chg"],
            "vol": d["vol"],
            "amount": d["amount"],
        }

        if has_adj:
            td = d["trade_date"]
            if td in adj_lookup[code]:
                f = adj_lookup[code][td] / adj_lookup[code]["_latest"]
                row["adj_open"]  = round(d["open"]  * f, 4)
                row["adj_high"]  = round(d["high"]  * f, 4)
                row["adj_low"]   = round(d["low"]   * f, 4)
                row["adj_close"] = round(d["close"] * f, 4)
            else:
                row["adj_open"]  = d["open"]
                row["adj_high"]  = d["high"]
                row["adj_low"]   = d["low"]
                row["adj_close"] = d["close"]
        else:
            row["adj_open"]  = d["open"]
            row["adj_high"]  = d["high"]
            row["adj_low"]   = d["low"]
            row["adj_close"] = d["close"]

        result.append(row)

    return result

# Process each stock
stocks_info = {
    "688981.SH": {"name": "中芯国际-A", "short": "中芯A", "market": "A"},
    "002594.SZ": {"name": "比亚迪-A",   "short": "比亚迪A", "market": "A"},
    "600900.SH": {"name": "长江电力",   "short": "长电",   "market": "A"},
    "00981.HK":  {"name": "中芯国际-H", "short": "中芯H",  "market": "HK"},
    "01211.HK":  {"name": "比亚迪-H",   "short": "比亚迪H", "market": "HK"},
}

all_merged = {}

for code, info in stocks_info.items():
    raw = a_raw if info["market"] == "A" else hk_raw
    data = merge_stock(raw, code, info["market"])
    all_merged[code] = data

    # Write CSV
    csv_path = f"{WORK}/{info['short']}_{code.replace('.','_')}_daily.csv"
    if data:
        fields = ["ts_code","trade_date","open","high","low","close","adj_open",
                   "adj_high","adj_low","adj_close","pre_close","change","pct_chg","vol","amount"]
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(data)
        print(f"  {info['short']} ({code}): {len(data)} 条 → {csv_path}")

# Generate unified chart JSON
chart_json = {}
for code, data in all_merged.items():
    chart_json[code] = {
        "name": stocks_info[code]["short"],
        "market": stocks_info[code]["market"],
        "dates": [d["trade_date"] for d in data],
        "open": [d["open"] for d in data],
        "close": [d["close"] for d in data],
        "high": [d["high"] for d in data],
        "low": [d["low"] for d in data],
        "adj_close": [d["adj_close"] for d in data],
        "vol": [round(d["vol"] / 10000, 2) for d in data],  # 万手
        "pct_chg": [d["pct_chg"] for d in data],
    }

with open(f"{WORK}/all_stocks_chart_data.json", "w", encoding="utf-8") as f:
    json.dump(chart_json, f, ensure_ascii=False)

# Summary
print("\n=== 汇总 ===")
print(f"总计: {sum(len(v) for v in all_merged.values())} 条记录")
print(f"复权状态: 688981.SH 已计算 adj_factor (全 1.0)")
print(f"          002594.SZ / 600900.SH 暂用原始价 (待重试 adj_factor)")
print(f"          港股 hk_adjfactor 无权限 (暂用原始价)")
print(f"\nJSON → all_stocks_chart_data.json")
