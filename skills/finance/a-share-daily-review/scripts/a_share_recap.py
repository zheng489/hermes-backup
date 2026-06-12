#!/usr/bin/env python3
"""
A股每日收盘数据采集脚本 v2
抓取：五大指数、涨跌家数、行业板块、概念板块、北向资金
"""
import json, urllib.request, ssl
ssl._create_default_https_context = ssl._create_unverified_context

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode("utf-8"))

result = {}

# 1. 五大指数
index_ids = "1.000001,0.399001,0.399006,1.000688,1.000300"
idx_data = fetch(f"http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&fields=f2,f3,f4,f8,f9,f10,f12,f14,f15,f16,f17,f18,f20,f21,f104,f105&secids={index_ids}")
indices = []
for item in idx_data.get("data",{}).get("diff",[]):
    indices.append({
        "name": item.get("f14",""), "code": item.get("f12",""),
        "price": item.get("f2",0), "change_pct": item.get("f3",0),
        "change_amount": item.get("f4",0), "high": item.get("f15",0),
        "low": item.get("f16",0), "volume": item.get("f18",0),
    })
result["indices"] = indices

# 2. 涨跌家数
sh = fetch("http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&fields=f2,f3,f4,f12,f14,f104,f105&secids=1.000001")
sz = fetch("http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&fields=f2,f3,f4,f12,f14,f104,f105&secids=0.399001")
sh_up = sh.get("data",{}).get("diff",[{}])[0].get("f104",0)
sh_down = sh.get("data",{}).get("diff",[{}])[0].get("f105",0)
sz_up = sz.get("data",{}).get("diff",[{}])[0].get("f104",0)
sz_down = sz.get("data",{}).get("diff",[{}])[0].get("f105",0)
result["market_stats"] = {
    "sh_up": int(sh_up), "sh_down": int(sh_down),
    "sz_up": int(sz_up), "sz_down": int(sz_down),
    "total_up": int(sh_up)+int(sz_up), "total_down": int(sh_down)+int(sz_down),
}

# 3. 行业板块（Python排序）
all_sec = fetch("http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=80&np=1&fltt=2&invt=2&fs=m:90+t:2&fields=f12,f14,f2,f3,f4")
items = all_sec.get("data",{}).get("diff",[])
items.sort(key=lambda x: x.get("f3", 0), reverse=True)
result["top_sectors"] = [{"name": i["f14"], "change_pct": i.get("f3",0)} for i in items[:10]]
result["bottom_sectors"] = [{"name": i["f14"], "change_pct": i.get("f3",0)} for i in items[-10:]]

# 4. 概念板块TOP10
all_con = fetch("http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=80&np=1&fltt=2&invt=2&fs=m:90+t:3&fields=f12,f14,f2,f3,f4,f104,f105")
con_items = all_con.get("data",{}).get("diff",[])
con_items.sort(key=lambda x: x.get("f3", 0), reverse=True)
result["hot_concepts"] = [{
    "name": i["f14"], "change_pct": i.get("f3",0),
    "up_count": int(i.get("f104",0)), "down_count": int(i.get("f105",0)),
} for i in con_items[:10]]

# 5. 北向资金
nw = fetch("http://push2.eastmoney.com/api/qt/stock/fflow/kline/get?secid=1.000001&fields1=f1,f2,f3,f7&fields2=f51,f52,f53,f54,f55,f56,f57&klt=1&lmt=1")
klines = nw.get("data",{}).get("klines",[])
if klines:
    parts = klines[-1].split(",")
    result["north_flow"] = {
        "date": parts[0],
        "sh_buy": round(float(parts[1])/1e8, 1),
        "sh_sell": round(float(parts[2])/1e8, 1),
        "sz_buy": round(float(parts[3])/1e8, 1),
        "sz_sell": round(float(parts[4])/1e8, 1),
        "net_flow": round((float(parts[1])-float(parts[2])+float(parts[3])-float(parts[4]))/1e8, 1),
    }

from datetime import datetime
result["date"] = datetime.now().strftime("%Y-%m-%d")
print(json.dumps(result, ensure_ascii=False, indent=2))
