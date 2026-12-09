"""Lighter の RWA・Pre-IPO 銘柄 × Hyperliquid (HIP-3 の xyz / io / para など) の同じ対象: 資金調達率 (年率) の差が続くか。

公開 API だけ。鍵不要・読み取りだけ。python3 -I lighter_funding.py [日数=90]
- Lighter: /api/v1/orderBookDetails (銘柄・倍率) と /api/v1/fundings (1 時間ごと)。
  `rate` は %/時 (value = rate/100 × 値段 で確かめた)、`direction` が "long" なら買いが払う向きとして符号を付ける。
- HL: info の fundingHistory (1 時間ごと、小数)。
- 年率はすべて「買いが払う向きが正」。差は Lighter − HL。
"""
import json, sys, time, urllib.request, statistics as st
from collections import defaultdict

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
HL = "https://api.hyperliquid.xyz/info"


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


# Lighter の名前 → HL の名前 (名前が違うもの)。値段が ±5% で合うかは下で確かめる
MANUAL = {"US100": ["xyz:XYZ100"], "US500": ["xyz:SP500"], "XAU": ["xyz:GOLD"], "XAG": ["xyz:SILVER"],
          "WTI": ["xyz:CL"], "XCU": ["xyz:COPPER"], "XPT": ["xyz:PLATINUM"], "XPD": ["xyz:PALLADIUM"],
          "EURUSD": ["xyz:EUR"], "GBPUSD": ["xyz:GBP"], "USDJPY": ["xyz:JPY"], "SKHYNIXUSD": ["xyz:SKHX", "io:SKHX"],
          "SAMSUNGUSD": ["xyz:SMSN"], "HYUNDAIUSD": ["xyz:HYUNDAI"], "OPENAI": ["io:OAI"], "ANT": ["xyz:ANT", "io:ANTH", "para:ANTH"],
          "TENCENT": ["io:TCNT"], "PAXG": ["PAXG"], "VARIATIONAL": ["para:VAR"]}

now = int(time.time()); start = now - DAYS * 86400
lt = [x for x in get(LT + "orderBookDetails")["order_book_details"] if x["status"] == "active"]
hlpx = {}
for dex in ["", "xyz", "io", "para", "flx", "vntl", "km", "cash", "hyna", "abcd", "mkts"]:
    try:
        m, c = get(HL, {"type": "metaAndAssetCtxs", "dex": dex})
    except Exception:
        continue
    for u, x in zip(m["universe"], c):
        if not u.get("isDelisted") and x.get("markPx"):
            hlpx[u["name"]] = (float(x["markPx"]), float(x["dayNtlVlm"]))

pairs = []
for x in lt:
    mult = x["funding_premium_multiplier"]
    if mult == 100 and x["symbol"] != "PAXG":  # 暗号資産 (倍率 1) は実測結果 1 節で済み
        continue
    s = x["symbol"]
    cands = MANUAL.get(s, []) + [p + s for p in ("xyz:", "io:", "para:", "flx:", "vntl:", "km:", "cash:")] + ([s] if mult == 1 else [])
    lpx = float(x["mark_price"])
    for h in dict.fromkeys(cands):  # 重複を除く
        if h in hlpx and lpx > 0 and abs(hlpx[h][0] / lpx - 1) < 0.05:
            pairs.append((s, x["market_id"], mult, x["base_interest_rate"], x["daily_quote_token_volume"], h, hlpx[h][1]))

print(f"組 {len(pairs)}  期間 {DAYS} 日 (終わり {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))})", flush=True)


def lighter_hist(mid):
    out, end = {}, now
    while end > start:
        f = get(LT + f"fundings?market_id={mid}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=1000")["fundings"]
        if not f:
            break
        for r in f:
            out[r["timestamp"]] = float(r["rate"]) * (1 if r["direction"] == "long" else -1) / 100  # 小数/時
        first = min(r["timestamp"] for r in f)
        if first >= end:
            break
        end = first - 1
        time.sleep(0.5)
    return out


def hl_hist(coin):
    out, t = {}, start * 1000
    while t < now * 1000:
        r = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": now * 1000})
        if not r:
            break
        for x in r:
            out[x["time"] // 1000] = float(x["fundingRate"])
        if len(r) < 500:
            break
        t = r[-1]["time"] + 1
        time.sleep(0.2)
    return out


def daily(h):
    d = defaultdict(float); n = defaultdict(int)
    for t, r in h.items():
        d[t // 86400] += r; n[t // 86400] += 1
    return {k: v for k, v in d.items() if n[k] >= 20}  # 欠けの多い日は捨てる


def corr(x, y):
    try:
        return round(st.correlation(x, y), 2)
    except st.StatisticsError:  # どちらかが一定 (ずっと 0 など)
        return None


res = []
for s, mid, mult, ir, lvol, h, hvol in pairs:
    try:
        a, b = daily(lighter_hist(mid)), daily(hl_hist(h))
    except Exception as e:
        print("skip", s, h, e, flush=True); continue
    days = sorted(set(a) & set(b))[1:-1]
    if len(days) < 14:
        print("短い", s, h, len(days), flush=True); continue
    diff = [(a[d] - b[d]) * 36500 for d in days]
    half = len(diff) // 2
    m = st.mean(diff)
    wk = [(a[d] - b[d]) * 36500 for d in days if (d + 3) % 7 >= 5]  # 1970-01-01 は木曜 → (d+3)%7: 月=0
    rec = dict(lighter=s, hl=h, mult=mult, ir=ir, days=len(days), lvol=round(lvol / 1e6, 1), hvol=round(hvol / 1e6, 1),
               lt=round(st.mean(a[d] for d in days) * 36500, 1), hlr=round(st.mean(b[d] for d in days) * 36500, 1),
               diff=round(m, 1), sd=round(st.pstdev(diff), 1), same=round(sum((x > 0) == (m > 0) for x in diff) / len(diff), 2),
               first=round(st.mean(diff[:half]), 1), second=round(st.mean(diff[half:]), 1),
               weekend=round(st.mean(wk), 1) if wk else None,
               corr_daily=corr([a[d] for d in days], [b[d] for d in days]))
    res.append(rec)
    print(json.dumps(rec, ensure_ascii=False), flush=True)

if len(res) > 3:
    print("前半の差と後半の差の相関 (組をまたいで):", round(st.correlation([r["first"] for r in res], [r["second"] for r in res]), 2))
    big = [r for r in res if abs(r["first"]) > 5]
    if big:
        got = st.mean(r["second"] * (1 if r["first"] > 0 else -1) for r in big)
        print(f"前半に差が年率 5% 超だった {len(big)} 組を同じ向きで後半も持つと: 年率 {got:+.1f}%")
json.dump(res, open("lighter_funding.json", "w"), ensure_ascii=False, indent=1)
