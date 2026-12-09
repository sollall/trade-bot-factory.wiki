"""5 か所 (Binance・Bybit・OKX・Hyperliquid・Lighter) × 6 銘柄の資金調達率を直近 N 日で並べる。

公開 API だけ。鍵不要・読み取りだけ。python3 -I funding_compare.py [日数=90]
- 率はすべて「買いが払う向きが正」の小数。年率は UTC の 1 日ごとに足した値 × 365。
- Binance: /fapi/v1/fundingRate を 1 回 200 件ずつ (それ以上で 403 の報告があるため)。上限は /fapi/v1/fundingInfo。
- Bybit: /v5/market/funding/history (200 件ずつ、新しい方から)。上限は instruments-info。
- OKX: /api/v5/public/funding-rate-history (100 件ずつ、realizedRate)。上限は /api/v5/public/funding-rate。
- HL: info の fundingHistory (500 件ずつ、429 に備えて間を空ける)。上限は公式文書の 0.5%/時。
- Lighter: /api/v1/fundings。`rate` は %/時、`direction` が "long" なら正 (実測結果 11 節)。上限は orderBookDetails の funding_clamp_big (%/8 時間)。
"""
import json, sys, time, urllib.request, statistics as st
from collections import defaultdict, Counter

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "HYPE"]
EX = ["Binance", "Bybit", "OKX", "HL", "Lighter"]
now = int(time.time()) // 3600 * 3600
start = now - DAYS * 86400


def get(url, data=None, tries=6):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(10 if "429" in str(e) else 2 + 2 * i)
    raise err


def binance(c):
    out, t = {}, start * 1000
    while t < now * 1000:
        rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={c}USDT&startTime={t}&endTime={now * 1000}&limit=200")
        for r in rows:
            out[r["fundingTime"] // 1000] = float(r["fundingRate"])
        if len(rows) < 200:
            break
        t = rows[-1]["fundingTime"] + 1
        time.sleep(0.5)
    return out


def bybit(c):
    out, end = {}, now * 1000
    while end > start * 1000:
        rows = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={c}USDT&startTime={start * 1000}&endTime={end}&limit=200")["result"]["list"]
        for r in rows:
            out[int(r["fundingRateTimestamp"]) // 1000] = float(r["fundingRate"])
        if len(rows) < 200:
            break
        end = int(rows[-1]["fundingRateTimestamp"]) - 1
        time.sleep(0.3)
    return out


def okx(c):
    out, after = {}, ""
    while True:
        rows = get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={c}-USDT-SWAP&limit=100" + (f"&after={after}" if after else ""))["data"]
        for r in rows:
            out[int(r["fundingTime"]) // 1000] = float(r["realizedRate"] or r["fundingRate"])
        if not rows or len(rows) < 100 or int(rows[-1]["fundingTime"]) < start * 1000:
            break
        after = rows[-1]["fundingTime"]
        time.sleep(0.3)
    return out


def hl(c):
    out, t = {}, start * 1000
    while t < now * 1000:
        rows = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": c, "startTime": t, "endTime": now * 1000})
        for r in rows:
            out[round(r["time"] / 1000 / 3600) * 3600] = float(r["fundingRate"])
        if len(rows) < 500:
            break
        t = rows[-1]["time"] + 1
        time.sleep(3)
    time.sleep(3)
    return out


LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
lt_books = {x["symbol"]: x for x in get(LT + "orderBookDetails")["order_book_details"]}


def lighter(c):
    mid = lt_books[c]["market_id"]
    out, end = {}, now
    while end > start:
        f = get(LT + f"fundings?market_id={mid}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=1000")["fundings"]
        if not f:
            break
        for r in f:
            out[r["timestamp"]] = float(r["rate"]) * (1 if r["direction"] == "long" else -1) / 100
        first = min(r["timestamp"] for r in f)
        if first >= end:
            break
        end = first - 1
        time.sleep(1.5)
    return out


FETCH = {"Binance": binance, "Bybit": bybit, "OKX": okx, "HL": hl, "Lighter": lighter}


def caps(c):
    """いまの上限 (1 回あたり、%) と間隔 (時間) を公開 API から"""
    r = {}
    try:
        info = {x["symbol"]: x for x in get("https://fapi.binance.com/fapi/v1/fundingInfo")}
        x = info.get(c + "USDT")
        r["Binance"] = (f"±{float(x['adjustedFundingRateCap']) * 100:.3g}%", x["fundingIntervalHours"]) if x else ("±2% (既定、fundingInfo に無し)", 8)
    except Exception as e:
        r["Binance"] = (f"取得失敗 {e}", None)
    try:
        x = get(f"https://api.bybit.com/v5/market/instruments-info?category=linear&symbol={c}USDT")["result"]["list"][0]
        r["Bybit"] = (f"+{float(x['upperFundingRate']) * 100:.3g}% / {float(x['lowerFundingRate']) * 100:.3g}%", int(x["fundingInterval"]) // 60)
    except Exception as e:
        r["Bybit"] = (f"取得失敗 {e}", None)
    try:
        x = get(f"https://www.okx.com/api/v5/public/funding-rate?instId={c}-USDT-SWAP")["data"][0]
        iv = (int(x["nextFundingTime"]) - int(x["fundingTime"])) // 3600000
        r["OKX"] = (f"+{float(x['maxFundingRate']) * 100:.3g}% / {float(x['minFundingRate']) * 100:.3g}%", iv)
    except Exception as e:
        r["OKX"] = (f"取得失敗 {e}", None)
    r["HL"] = ("±0.5%/時 (公式文書)", 1)
    b = lt_books.get(c, {})
    r["Lighter"] = (f"±{b.get('funding_clamp_big')}%/8時間 (= ±{float(b.get('funding_clamp_big', 0)) / 8:.3g}%/時)", 1)
    return r


def daily(h, step_h):
    d, n = defaultdict(float), defaultdict(int)
    for t, v in h.items():
        d[t // 86400] += v; n[t // 86400] += 1
    need = max(1, int(24 / step_h * 0.8))
    return {k: v for k, v in d.items() if n[k] >= need}


def interval(h):
    ts = sorted(h)
    c = Counter((b - a) // 3600 for a, b in zip(ts, ts[1:]) if b - a <= 8 * 3600 + 60)
    return dict(c.most_common())


print(f"期間 {DAYS} 日: {time.strftime('%Y-%m-%d %H:%M', time.gmtime(start))} 〜 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))}", flush=True)
data, dd, step = {}, {}, {}
for c in COINS:
    for e in EX:
        try:
            h = {t: v for t, v in FETCH[e](c).items() if start <= t < now}  # 期間の外を捨てる
        except Exception as err:
            print(f"  {c} {e}: 取得失敗 {err}", flush=True); h = {}
        data[c, e] = h
        iv = interval(h)
        step[c, e] = min(iv, key=lambda k: -iv[k]) if iv else 8
        dd[c, e] = daily(h, step[c, e])
        print(f"  {c} {e}: {len(h)} 回, 間隔(時間:回) {iv}", flush=True)

first_day, last_day = start // 86400 + 1, now // 86400 - 1  # 端の欠けた日を外す
days_all = list(range(first_day, last_day + 1))
half = len(days_all) // 2
H1, H2 = set(days_all[:half]), set(days_all[half:])

print("\n== 各取引所 (年率 %、日ごとの合計 × 365。正の割合は 1 回ごと) ==")
summary = {}
for c in COINS:
    cp = caps(c)
    for e in EX:
        h, d = data[c, e], dd[c, e]
        ds = [d[k] * 365 * 100 for k in days_all if k in d]
        if not ds:
            print(f"{c:5s} {e:8s} データ無し"); continue
        pos = sum(1 for v in h.values() if v > 0) / len(h)
        mx = max(h.values()) * 100; mn = min(h.values()) * 100
        summary[c, e] = (st.mean(ds), st.median(ds), pos)
        print(f"{c:5s} {e:8s} 日数 {len(ds):3d} 平均 {st.mean(ds):6.1f} 中央値 {st.median(ds):6.1f} 正 {pos:5.0%} "
              f"最大 {mx:+.4f}% 最小 {mn:+.4f}% 間隔(いま) {cp[e][1]}h 上限 {cp[e][0]}", flush=True)
    time.sleep(0.5)

print("\n== 取引所どうしの差 (行 − 列、年率 %、共通の日だけ。前半 / 後半) ==")
pairs = [(a, b) for i, a in enumerate(EX) for b in EX[i + 1:]]
xs, ys, rows = [], [], []
for a, b in pairs:
    line = f"{a}-{b}:"
    for c in COINS:
        A, B = dd[c, a], dd[c, b]
        com = [k for k in days_all if k in A and k in B]
        if len(com) < 20:
            line += f" {c} -"; continue
        diff = {k: (A[k] - B[k]) * 365 * 100 for k in com}
        m = st.mean(diff.values())
        h1 = [v for k, v in diff.items() if k in H1]; h2 = [v for k, v in diff.items() if k in H2]
        same = sum(1 for v in diff.values() if (v > 0) == (m > 0)) / len(diff)
        if h1 and h2:
            xs.append(st.mean(h1)); ys.append(st.mean(h2))
        rows.append((a, b, c, m, st.mean(h1) if h1 else float("nan"), st.mean(h2) if h2 else float("nan"), same))
        line += f" {c} {m:+.1f} ({st.mean(h1):+.1f}/{st.mean(h2):+.1f}, 同向 {same:.0%})"
    print(line, flush=True)
print(f"\n前半と後半の差の相関 (組×銘柄 {len(xs)} 個): {st.correlation(xs, ys):+.2f}")
for a, b in pairs:
    sub = [(r[4], r[5]) for r in rows if r[0] == a and r[1] == b]
    if len(sub) >= 3:
        print(f"  {a}-{b}: 銘柄 {len(sub)} 個の相関 {st.correlation(*zip(*sub)):+.2f}, 差の平均 (6 銘柄) {st.mean(r[3] for r in rows if r[0] == a and r[1] == b):+.1f}")
# 前半に 3% 超開いた組を同じ向きで後半も持つと
sel = [(x, y) for x, y in zip(xs, ys) if abs(x) > 3]
if sel:
    print(f"前半に差が 3% 超の {len(sel)} 個を同じ向きで後半も: 平均 {st.mean(y if x > 0 else -y for x, y in sel):+.1f}%")
# 日ごとの値の相関 (取引所どうし、銘柄ごとの平均)
print("\n== 日ごとの年率の相関 (6 銘柄の平均) ==")
for a, b in pairs:
    cs = []
    for c in COINS:
        A, B = dd[c, a], dd[c, b]
        com = [k for k in days_all if k in A and k in B]
        if len(com) > 20:
            cs.append(st.correlation([A[k] for k in com], [B[k] for k in com]))
    if cs:
        print(f"  {a}-{b}: {st.mean(cs):+.2f}")
