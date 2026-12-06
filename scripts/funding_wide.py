"""Hyperliquid の全銘柄 × Binance: 直近 30 日の資金調達率 (年率) と差の持続。"""
import json, time, urllib.request, statistics as st
from collections import defaultdict
def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers={"content-type": "application/json", "user-agent": "research"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
        except Exception as e: err = e; time.sleep(2 + 2 * i)
    raise err
DAYS = 30
now = int(time.time() * 1000); start = now - DAYS * 86400_000
meta, ctx = get("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
uni = [(u["name"], float(c["dayNtlVlm"]), float(c["openInterest"]) * float(c["markPx"] or 0)) for u, c in zip(meta["universe"], ctx) if not u.get("isDelisted")]
binsyms = {s["symbol"] for s in get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"] if s["status"] == "TRADING"}
bvol = {t["symbol"]: float(t["quoteVolume"]) for t in get("https://fapi.binance.com/fapi/v1/ticker/24hr")}
def daily(rows):
    d = defaultdict(float)
    for t, r in rows: d[t // 86400_000] += r
    return d
out = []
for name, vol, oi in sorted(uni, key=lambda x: -x[1]):
    if vol < 1e6: continue
    b = name.replace("k", "1000", 1) + "USDT" if name.startswith("k") else name + "USDT"
    if b not in binsyms: continue
    try:
        h, t = [], start
        while t < now:
            rows = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": name, "startTime": t, "endTime": now})
            if not rows: break
            h += [(r["time"], float(r["fundingRate"])) for r in rows]
            if len(rows) < 500: break
            t = rows[-1]["time"] + 1
        rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={b}&startTime={start}&limit=1000")
        bb = [(r["fundingTime"], float(r["fundingRate"])) for r in rows]
    except Exception as e:
        print("skip", name, e, flush=True); continue
    dh, db = daily(h), daily(bb)
    days = sorted(set(dh) & set(db))[1:-1]
    if len(days) < 20: continue
    diff = [(dh[d] - db[d]) * 365 * 100 for d in days]
    half = len(diff) // 2
    rec = dict(coin=name, hl_vol=vol, bin_vol=bvol.get(b, 0), hl_oi=oi, hl=st.mean(dh[d] for d in days) * 36500, bin=st.mean(db[d] for d in days) * 36500,
               diff=st.mean(diff), first=st.mean(diff[:half]), second=st.mean(diff[half:]), pos=sum(x > 0 for x in diff) / len(diff), sd=st.pstdev(diff))
    out.append(rec)
    print(json.dumps(rec), flush=True)
    time.sleep(0.3)
json.dump(out, open("funding_wide.json", "w"))
