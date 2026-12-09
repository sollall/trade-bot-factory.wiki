"""CBRS: Lighter (market_id 175) と Hyperliquid xyz:CBRS の資金調達率の差を、上場以来の全期間で見る。

公開 API だけ。鍵不要・読み取りだけ。python3 -I cbrs_long.py
- Lighter: /api/v1/fundings (`rate` は %/時、`direction` "long" = 買いが払う)、/api/v1/candles (1 時間足)、
  /api/v1/orderBookDetails (建玉・出来高)、/api/v1/orderBookOrders (板)
- HL: info の fundingHistory・candleSnapshot・metaAndAssetCtxs (dex xyz)・l2Book
- 年率は「買いが払う向きが正」。差は Lighter − HL。日は UTC。
"""
import json, time, urllib.request, statistics as st
from collections import defaultdict

LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
HL = "https://api.hyperliquid.xyz/info"
MID, COIN = 175, "xyz:CBRS"


def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    raise err


now = int(time.time())
det = [x for x in get(LT + "orderBookDetails")["order_book_details"] if x["market_id"] == MID][0]
start = int(det["created_at"]) // 1000 - 86400


def lighter_funding():
    out, end = {}, now
    while end > start:
        f = get(LT + f"fundings?market_id={MID}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=1000")["fundings"]
        if not f:
            break
        for r in f:
            out[r["timestamp"]] = float(r["rate"]) * (1 if r["direction"] == "long" else -1) / 100
        first = min(r["timestamp"] for r in f)
        if first >= end:
            break
        end = first - 1; time.sleep(0.5)
    return out


def hl_funding():
    out, t = {}, start * 1000
    while t < now * 1000:
        r = get(HL, {"type": "fundingHistory", "coin": COIN, "startTime": t, "endTime": now * 1000})
        if not r:
            break
        for x in r:
            out[x["time"] // 1000 // 3600 * 3600] = float(x["fundingRate"])
        if len(r) < 500:
            break
        t = r[-1]["time"] + 1; time.sleep(0.2)
    return out


def lighter_candles():
    out, end = {}, now
    while end > start:
        c = get(LT + f"candles?market_id={MID}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=500")["c"]
        if not c:
            break
        for x in c:
            out[x["t"] // 1000] = (x["c"], x["V"])
        first = min(x["t"] for x in c) // 1000
        if first >= end:
            break
        end = first - 1; time.sleep(0.5)
    return out


def hl_candles():
    out, t = {}, start * 1000
    while t < now * 1000:
        c = get(HL, {"type": "candleSnapshot", "req": {"coin": COIN, "interval": "1h", "startTime": t, "endTime": now * 1000}})
        if not c:
            break
        for x in c:
            out[x["t"] // 1000] = (float(x["c"]), float(x["v"]) * float(x["c"]))
        if len(c) < 5000:
            break
        t = c[-1]["t"] + 1; time.sleep(0.2)
    return out


la, hb = lighter_funding(), hl_funding()
lc, hc = lighter_candles(), hl_candles()


def daily(h):
    d = defaultdict(float); n = defaultdict(int)
    for t, r in h.items():
        d[t // 86400] += r; n[t // 86400] += 1
    return {k: v for k, v in d.items() if n[k] >= 20}


a, b = daily(la), daily(hb)
days = sorted(set(a) & set(b))[1:-1]
day = lambda d: time.strftime("%Y-%m-%d", time.gmtime(d * 86400))
diff = {d: (a[d] - b[d]) * 36500 for d in days}
m_all = st.mean(diff.values())
print(f"Lighter 上場 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(int(det['created_at']) // 1000))}  "
      f"使えた日 {len(days)} ({day(days[0])}〜{day(days[-1])})  取得 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))}")
print(f"全期間: Lighter {st.mean(a[d] for d in days) * 36500:+.1f}%  HL {st.mean(b[d] for d in days) * 36500:+.1f}%  "
      f"差 {m_all:+.1f}%  差が正の日 {sum(diff[d] > 0 for d in days) / len(days):.0%}")
hrs = sorted(set(la) & set(hb))
print(f"時間ごとの相関 {st.correlation([la[t] for t in hrs], [hb[t] for t in hrs]):+.2f} ({len(hrs)} 時間)")


def block(name, key):
    g = defaultdict(list)
    for d in days:
        g[key(d)].append(d)
    print(f"\n{name}: 期間 / 日数 / Lighter / HL / 差 (年率%) / 差が正の日")
    for k in sorted(g):
        ds = g[k]
        print(f"  {k}  {len(ds):3d}  {st.mean(a[d] for d in ds) * 36500:+6.1f}  {st.mean(b[d] for d in ds) * 36500:+6.1f}  "
              f"{st.mean(diff[d] for d in ds):+6.1f}  {sum(diff[d] > 0 for d in ds) / len(ds):4.0%}")


block("月ごと", lambda d: day(d)[:7])
block("15 日ごと (使えた最初の日から)", lambda d: day(days[0] + (d - days[0]) // 15 * 15))
f30 = [d for d in days if d < days[0] + 30]
rest = [d for d in days if d >= days[0] + 30]
print(f"\n最初の 30 日: 差 {st.mean(diff[d] for d in f30):+.1f}%  正の日 {sum(diff[d] > 0 for d in f30) / len(f30):.0%} ({len(f30)} 日)")
print(f"その後: 差 {st.mean(diff[d] for d in rest):+.1f}%  正の日 {sum(diff[d] > 0 for d in rest) / len(rest):.0%} ({len(rest)} 日)")
srt = sorted((abs(diff[d]) for d in days), reverse=True)
print(f"日ごとの差の絶対値の上位 5% の日が、差の合計の絶対値に占める割合: {sum(srt[:max(1, len(srt) // 20)]) / sum(srt):.0%}")

# 値段のずれ (1 時間足の終値、Lighter ÷ HL − 1)
ts = sorted(set(lc) & set(hc))
gap = {t: lc[t][0] / hc[t][0] - 1 for t in ts}
g = sorted(gap.values())
q = lambda p: g[min(len(g) - 1, int(p * len(g)))] * 100
print(f"\n値段のずれ (1 時間足 {len(ts)} 本): 平均 {st.mean(g) * 100:+.2f}%  1%点 {q(.01):+.2f}  5%点 {q(.05):+.2f}  "
      f"95%点 {q(.95):+.2f}  99%点 {q(.99):+.2f}  最小 {g[0] * 100:+.2f}  最大 {g[-1] * 100:+.2f}")
print(f"終値の時間ごとの騰落率の相関 {st.correlation([lc[t][0] / lc[t - 3600][0] - 1 for t in ts if t - 3600 in lc and t - 3600 in hc], [hc[t][0] / hc[t - 3600][0] - 1 for t in ts if t - 3600 in lc and t - 3600 in hc]):+.3f}")
gm = defaultdict(list)
for t in ts:
    gm[time.strftime("%Y-%m", time.gmtime(t))].append(gap[t] * 100)
for k in sorted(gm):
    v = gm[k]
    print(f"  {k}: 平均 {st.mean(v):+.2f}%  幅 {min(v):+.2f}〜{max(v):+.2f}  |ずれ|>1% の時間 {sum(abs(x) > 1 for x in v) / len(v):.1%}")
print("  最初と最後の終値 Lighter / HL:", ts and (lc[ts[0]][0], hc[ts[0]][0], lc[ts[-1]][0], hc[ts[-1]][0]))
lv = defaultdict(float); hv = defaultdict(float)
for t, (_, v) in lc.items():
    lv[time.strftime("%Y-%m", time.gmtime(t))] += v
for t, (_, v) in hc.items():
    hv[time.strftime("%Y-%m", time.gmtime(t))] += v
print("月ごとの出来高 (百万ドル/日の平均、Lighter / HL):")
for k in sorted(set(lv) | set(hv)):
    nd = len({t // 86400 for t in lc if time.strftime("%Y-%m", time.gmtime(t)) == k}) or 1
    print(f"  {k}: {lv[k] / nd / 1e6:.2f} / {hv[k] / nd / 1e6:.2f}")

# いまの建玉・出来高・板
m, c = get(HL, {"type": "metaAndAssetCtxs", "dex": "xyz"})
hx = [x for u, x in zip(m["universe"], c) if u["name"] == COIN][0]
print(f"\nいま: Lighter 建玉 {float(det['open_interest_usd']) / 1e6:.2f} 百万ドル (上限 {float(det['open_interest_limit']) * float(det['mark_price']) / 1e6:.0f} 百万ドル相当?)  "
      f"24h 出来高 {det['daily_quote_token_volume'] / 1e6:.2f}  値段 {det['mark_price']}")
print(f"     HL 建玉 {float(hx['openInterest']) * float(hx['markPx']) / 1e6:.2f} 百万ドル  24h 出来高 {float(hx['dayNtlVlm']) / 1e6:.2f}  値段 {hx['markPx']}  oracle {hx['oraclePx']}")


def walk(levels, usd):
    """levels: [(px, sz)] 良い順。usd ぶん取ったときの平均値段 (足りなければ None)"""
    left, cost, qty = usd, 0.0, 0.0
    for px, sz in levels:
        take = min(sz, left / px)
        cost += take * px; qty += take; left -= take * px
        if left <= 1e-9:
            return cost / qty
    return None


ob = get(LT + f"orderBookOrders?market_id={MID}&limit=250")
L = {"asks": sorted((float(o["price"]), float(o["remaining_base_amount"])) for o in ob["asks"]),
     "bids": sorted(((float(o["price"]), float(o["remaining_base_amount"])) for o in ob["bids"]), reverse=True)}
H = {}
for nsig in (None, 5, 4):
    req = {"type": "l2Book", "coin": COIN}
    if nsig:
        req["nSigFigs"] = nsig
    bk = get(HL, req)["levels"]
    H[nsig] = {"bids": [(float(x["px"]), float(x["sz"])) for x in bk[0]], "asks": [(float(x["px"]), float(x["sz"])) for x in bk[1]]}
print("\n板の滑り (中値からの片道、%。買い / 売り)。HL は細かい板で足りなければ nSigFigs 5・4 のまとめた板で")
for name, book in [("Lighter", L), ("HL", H[None]), ("HL nSig5", H[5]), ("HL nSig4", H[4])]:
    mid = (book["asks"][0][0] + book["bids"][0][0]) / 2
    out = []
    for usd in (10_000, 50_000):
        pa, pb = walk(book["asks"], usd), walk(book["bids"], usd)
        out.append(f"{usd // 1000}k: " + " / ".join("足りない" if p is None else f"{abs(p / mid - 1) * 100:.3f}" for p in (pa, pb)))
    depth = sum(p * s for p, s in book["asks"]), sum(p * s for p, s in book["bids"])
    print(f"  {name}: 中値 {mid:.3f}  幅 {(book['asks'][0][0] / book['bids'][0][0] - 1) * 100:.3f}%  "
          f"見えている厚さ 売り {depth[0] / 1e3:.0f}k 買い {depth[1] / 1e3:.0f}k ドル  " + "  ".join(out))
