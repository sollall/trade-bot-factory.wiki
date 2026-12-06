"""取引所間の資金調達率の差 (直近 ~90 日)。Hyperliquid(1h) / Binance / OKX / Bybit(8h or 4h)。年率に直して比べる。"""
import json, time, urllib.request, statistics as st, sys
from collections import defaultdict

def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(1 + i)
    raise err

DAYS = 90
now = int(time.time() * 1000)
start = now - DAYS * 86400_000

def hl(coin):
    out, t = [], start
    while t < now:
        rows = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": now})
        if not rows: break
        out += [(r["time"], float(r["fundingRate"])) for r in rows]
        if len(rows) < 500: break
        t = rows[-1]["time"] + 1
    return out

def binance(coin):
    out, t = [], start
    while t < now:
        rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={coin}USDT&startTime={t}&limit=1000")
        if not rows: break
        out += [(r["fundingTime"], float(r["fundingRate"])) for r in rows]
        if len(rows) < 1000: break
        t = rows[-1]["fundingTime"] + 1
    return out

def bybit(coin):
    out, end = [], now
    while end > start:
        rows = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={coin}USDT&endTime={end}&limit=200")["result"]["list"]
        if not rows: break
        out += [(int(r["fundingRateTimestamp"]), float(r["fundingRate"])) for r in rows]
        end = int(rows[-1]["fundingRateTimestamp"]) - 1
        if len(rows) < 200: break
    return [x for x in out if x[0] >= start]

def okx(coin):
    out, after = [], ""
    while True:
        rows = get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={coin}-USDT-SWAP&limit=100" + (f"&after={after}" if after else ""))["data"]
        if not rows: break
        out += [(int(r["fundingTime"]), float(r["realizedRate"] or r["fundingRate"])) for r in rows]
        after = rows[-1]["fundingTime"]
        if int(after) < start or len(rows) < 100: break
    return [x for x in out if x[0] >= start]

def daily(rows):
    """日ごとの合計 (その日に払われた資金調達率の合計)"""
    d = defaultdict(float)
    for t, r in rows: d[t // 86400_000] += r
    return d

coins = sys.argv[1:] or ["BTC", "ETH", "SOL", "XRP", "DOGE", "HYPE", "SUI", "AVAX", "LINK", "BNB", "ADA", "LTC", "AAVE", "ENA", "WLD", "TRX", "TON", "NEAR", "ARB", "OP"]
res = {}
for c in coins:
    row = {}
    for name, f in (("hl", hl), ("bin", binance), ("byb", bybit), ("okx", okx)):
        try:
            row[name] = daily(f(c))
        except Exception as e:
            row[name] = {}
    res[c] = row
    days = sorted(set.intersection(*[set(v) for v in row.values() if v]))[1:-1] if any(row.values()) else []
    def ann(name):
        v = row[name]
        return st.mean(v[d] for d in days) * 365 * 100 if v and days else float("nan")
    line = f"{c:5s} n={len(days):3d} " + " ".join(f"{n}={ann(n):7.1f}%" for n in ("hl", "bin", "byb", "okx"))
    # HL - Binance の差: 平均・符号の持続 (日次差の自己相関、週ごとの符号)
    if row["hl"] and row["bin"] and days:
        diff = [(row["hl"][d] - row["bin"][d]) * 365 * 100 for d in days]
        m, s = st.mean(diff), st.pstdev(diff)
        ac = st.correlation(diff[:-1], diff[1:]) if len(diff) > 3 and s > 0 else float("nan")
        pos = sum(1 for x in diff if x > 0) / len(diff)
        line += f" | hl-bin mean={m:6.1f}% sd={s:6.1f} ac1={ac:5.2f} pos={pos:4.0%}"
    print(line, flush=True)
json.dump({c: {n: {str(k): v for k, v in d.items()} for n, d in r.items()} for c, r in res.items()}, open("funding.json", "w"))
