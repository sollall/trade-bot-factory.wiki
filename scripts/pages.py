"""手数料の比較・USDC・USDT・AVAX のページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

python3 -I scripts/pages.py            # 全部
python3 -I scripts/pages.py avax       # AVAX だけ (stable_history も指定できる)
"""
import json
import urllib.request

UA = {"User-Agent": "research"}


def get(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def safe(name, fn):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] 取得失敗: {e}")


def binance():
    info = get("https://data-api.binance.vision/api/v3/exchangeInfo?symbols=%5B%22BTCUSDT%22,%22USDCUSDT%22,%22AVAXUSDT%22%5D")
    print("Binance spot rateLimits:", info["rateLimits"])
    for s in info["symbols"]:
        f = {x["filterType"]: x for x in s["filters"]}
        print(s["symbol"], s["status"], "tick", f["PRICE_FILTER"]["tickSize"], "step", f["LOT_SIZE"]["stepSize"],
              "minNotional", f.get("NOTIONAL", {}).get("minNotional"))
    for sym in ("USDCUSDT", "AVAXUSDT", "FDUSDUSDT"):
        t = get(f"https://data-api.binance.vision/api/v3/ticker/24hr?symbol={sym}")
        print(sym, "last", t["lastPrice"], "high", t["highPrice"], "low", t["lowPrice"], "quoteVol", t["quoteVolume"])
        b = get(f"https://data-api.binance.vision/api/v3/ticker/bookTicker?symbol={sym}")
        print(sym, "bid", b["bidPrice"], b["bidQty"], "ask", b["askPrice"], b["askQty"])


def binance_futures():
    fi = get("https://fapi.binance.com/fapi/v1/fundingInfo")
    from collections import Counter
    print("Binance fundingInfo 件数", len(fi), Counter(x.get("fundingIntervalHours") for x in fi))
    for x in fi:
        if x["symbol"] in ("BTCUSDT", "AVAXUSDT", "ETHUSDT"):
            print(x)
    ex = get("https://fapi.binance.com/fapi/v1/exchangeInfo")
    print("Binance fapi rateLimits:", ex["rateLimits"])
    for s in ex["symbols"]:
        if s["symbol"] in ("BTCUSDT", "AVAXUSDT"):
            f = {x["filterType"]: x for x in s["filters"]}
            print(s["symbol"], "tick", f["PRICE_FILTER"]["tickSize"], "step", f["LOT_SIZE"]["stepSize"], "minNotional", f["MIN_NOTIONAL"]["notional"])


def coinbase():
    for p in ("BTC-USD", "USDT-USD", "AVAX-USD", "USDT-USDC"):
        try:
            d = get(f"https://api.exchange.coinbase.com/products/{p}")
            s = get(f"https://api.exchange.coinbase.com/products/{p}/stats")
            print(p, "quote_inc", d["quote_increment"], "base_inc", d["base_increment"], "min_funds", d["min_market_funds"], "status", d["status"],
                  "stats", {k: s[k] for k in ("last", "high", "low", "volume")})
        except Exception as e:  # noqa: BLE001
            print(p, "失敗", e)


def gmo():
    d = get("https://api.coin.z.com/public/v1/symbols")
    for s in d["data"]:
        if s["symbol"] in ("BTC", "ETH", "AVAX", "SOL", "BTC_JPY", "USDT", "USDC"):
            print("GMO", s)
    print("GMO 銘柄", [s["symbol"] for s in d["data"]])


def bitbank():
    d = get("https://api.bitbank.cc/v1/spot/pairs")
    for p in d["data"]["pairs"]:
        if p["name"] in ("btc_jpy", "eth_jpy", "avax_jpy", "usdt_jpy", "usdc_jpy"):
            print("bitbank", {k: p[k] for k in ("name", "maker_fee_rate_quote", "taker_fee_rate_quote", "unit_amount", "price_digits", "amount_digits", "is_enabled")})
    print("bitbank 銘柄", [p["name"] for p in d["data"]["pairs"]])


def hyperliquid():
    meta, ctx = get("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
    for a, c in zip(meta["universe"], ctx):
        if a["name"] in ("BTC", "AVAX"):
            print("HL", a, {k: c.get(k) for k in ("funding", "markPx", "oraclePx", "openInterest", "dayNtlVlm")})


import sys as _sys

ONLY = _sys.argv[1:]  # 例: python3 -I scripts/pages.py avax
for n, f in (("binance", binance), ("binance_futures", binance_futures), ("coinbase", coinbase), ("gmo", gmo), ("bitbank", bitbank), ("hyperliquid", hyperliquid)):
    if not ONLY:
        safe(n, f)


# ---- ステーブルコインと AVAX の実測 ----
import datetime as _dt
import math as _m
import time as _t


def _ts(ms):
    return _dt.datetime.fromtimestamp(ms / 1000, _dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def klines(sym, interval, start_ms=None, limit=1000):
    q = f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={interval}&limit={limit}"
    if start_ms:
        q += f"&startTime={start_ms}"
    return get(q)


def stable_history():
    # 過去のペッグ外れ: Binance USDCUSDT (2023-03 の SVB、2022-05 の UST 崩壊)、Coinbase USDT-USD (2022-05)
    for label, start in (("2023-03 SVB", 1678406400000), ("2022-05 UST", 1652054400000)):
        d = klines("USDCUSDT", "1h", start, 168)
        lo = min(d, key=lambda r: float(r[3]))
        hi = max(d, key=lambda r: float(r[2]))
        print(f"Binance USDCUSDT {label}: 1h 安値 {lo[3]} ({_ts(lo[0])} UTC の足) / 1h 高値 {hi[2]} ({_ts(hi[0])} UTC の足)")
    c = get("https://api.exchange.coinbase.com/products/USDT-USD/candles?granularity=3600&start=2022-05-11T00:00:00Z&end=2022-05-13T12:00:00Z")
    lo = min(c, key=lambda r: r[1])
    print("Coinbase USDT-USD 2022-05: 1h 安値", lo[1], _dt.datetime.fromtimestamp(lo[0], _dt.timezone.utc), "UTC の足")
    # 直近 90 日の幅 (日足)
    d = klines("USDCUSDT", "1d", limit=90)
    closes = [float(r[4]) for r in d]
    print("Binance USDCUSDT 直近90日 日足終値 min/max/平均", min(closes), max(closes), round(sum(closes) / len(closes), 5),
          "安値の最小", min(float(r[3]) for r in d), "高値の最大", max(float(r[2]) for r in d), "期間", _ts(d[0][0]), "-", _ts(d[-1][0]))
    vols = [float(r[7]) for r in d[-30:]]
    print("Binance USDCUSDT 直近30日の平均日次代金 (USDT)", round(sum(vols) / len(vols)))
    s = get("https://api.exchange.coinbase.com/products/USDT-USD/candles?granularity=86400")
    s = sorted(s)[-90:]
    print("Coinbase USDT-USD 直近90日 日足終値 min/max", min(r[4] for r in s), max(r[4] for r in s), "安値の最小", min(r[1] for r in s),
          "平均出来高(USDT)", round(sum(r[5] for r in s[-30:]) / 30))
    for p in ("USDC-USD",):
        try:
            print(p, get(f"https://api.exchange.coinbase.com/products/{p}"))
        except Exception as e:  # noqa: BLE001
            print(p, "取得失敗", e)


def avax():
    d = klines("AVAXUSDT", "1d", limit=366)
    b = klines("BTCUSDT", "1d", limit=366)
    assert [r[0] for r in d] == [r[0] for r in b]
    d, b = d[:-1], b[:-1]  # 確定した足だけ
    ca = [float(r[4]) for r in d]
    cb = [float(r[4]) for r in b]
    ra = [ca[i] / ca[i - 1] - 1 for i in range(1, len(ca))]
    rb = [cb[i] / cb[i - 1] - 1 for i in range(1, len(cb))]
    la = [_m.log(ca[i] / ca[i - 1]) for i in range(1, len(ca))]
    print("AVAX 期間", _ts(d[0][0]), "-", _ts(d[-1][0]))
    for n in (30, 90, 365):
        x = la[-n:]
        mu = sum(x) / len(x)
        sd = (sum((v - mu) ** 2 for v in x) / (len(x) - 1)) ** 0.5
        big = sum(1 for v in ra[-n:] if abs(v) > 0.05)
        ya, yb = ra[-n:], rb[-n:]
        ma, mb = sum(ya) / n, sum(yb) / n
        cov = sum((p - ma) * (q - mb) for p, q in zip(ya, yb))
        corr = cov / (sum((p - ma) ** 2 for p in ya) ** 0.5 * sum((q - mb) ** 2 for q in yb) ** 0.5)
        beta = cov / sum((q - mb) ** 2 for q in yb)
        print(f"AVAX 直近{n}日: 年率ボラ {sd * 365 ** 0.5:.1%}, 5%超の日 {big}, BTC との相関 {corr:.2f}, ベータ {beta:.2f}")
    hi = max(d, key=lambda r: float(r[2]))
    lo = min(d, key=lambda r: float(r[3]))
    print("AVAX 365日 高値", hi[2], _ts(hi[0]), "安値", lo[3], _ts(lo[0]))
    worst = sorted(range(len(ra)), key=lambda i: ra[i])[:3]
    best = sorted(range(len(ra)), key=lambda i: -ra[i])[:3]
    for i in worst + best:
        print("  大きな日", _ts(d[i + 1][0])[:10], f"{ra[i]:+.1%}", "BTC", f"{rb[i]:+.1%}")
    vol30 = sum(float(r[7]) for r in d[-30:]) / 30
    print("AVAXUSDT 直近30日の平均日次代金 (USDT)", round(vol30))
    # Hyperliquid の funding 90 日
    end = int(_t.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows = []
    while start < end:
        _t.sleep(3)
        r = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": "AVAX", "startTime": start})
        if not r:
            break
        rows += r
        start = r[-1]["time"] + 1
        if len(r) < 500:
            break
        _t.sleep(0.5)
    fr = [float(x["fundingRate"]) for x in rows]
    print("HL AVAX funding", len(fr), "回", _ts(rows[0]["time"]), "-", _ts(rows[-1]["time"]))
    for n in (len(fr), 30 * 24, 7 * 24):
        x = fr[-n:]
        print(f"  直近{n}時間: 平均 {sum(x) / len(x):.6%}/時 年率 {sum(x) / len(x) * 24 * 365:.1%} マイナス {sum(1 for v in x if v < 0) / len(x):.0%}"
              f" 最大 {max(x):.5%} 最小 {min(x):.5%} 金利分ちょうど {sum(1 for v in x if abs(v - 0.0000125) < 1e-12) / len(x):.0%}")
    l2 = get("https://api.hyperliquid.xyz/info", {"type": "l2Book", "coin": "AVAX"})
    bids, asks = l2["levels"]
    print("HL AVAX 板 最良", bids[0]["px"], asks[0]["px"], "上位20段 買い USD", round(sum(float(x["px"]) * float(x["sz"]) for x in bids)),
          "売り USD", round(sum(float(x["px"]) * float(x["sz"]) for x in asks)))


if not ONLY:
    _t.sleep(10)  # Hyperliquid のレート制限 (重み 1,200/分) を空ける
for n, f in (("stable_history", stable_history), ("avax", avax)):
    if not ONLY or n in ONLY:
        safe(n, f)
