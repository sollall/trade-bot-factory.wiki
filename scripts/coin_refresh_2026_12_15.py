"""通貨のページ (ETH・SOL・LINK) の 2026-12-15 追記用の読み取り。公開 API、鍵なし、標準ライブラリだけ、読み取りだけ。

python3 -I scripts/coin_refresh_2026_12_15.py ETH SOL LINK > out.txt
python3 -I scripts/coin_refresh_2026_12_15.py ETH --json out.json

測るもの (銘柄ごと):
- 場ごとの 24 時間の代金・建玉・最良気配・刻み (Binance 現物/先物、OKX、Bybit、Hyperliquid、Coinbase、Kraken、
  bitbank、GMO コイン、bitFlyer)。取得した瞬間の 1 回だけの値。
- 中値から ±0.1% の中にある指値の合計 (Binance 先物/現物、OKX 先物、Bybit 先物、Coinbase、Hyperliquid)。
  Hyperliquid の l2Book は片側 20 段までしか返さないので、20 段の中での値。
- funding: Hyperliquid (1 時間ごと)、Binance・Bybit・OKX (8 時間ごと)。直近 90/30/7 日。
  年率 = 期間の率の合計 ÷ 日数 × 365。マイナスの割合 = 率 < 0 の回の割合。
- 日足: Binance 現物の上場からの全部 (UTC 0 時区切り、未確定の今日の足は捨てる)。最高値と今の下げ幅、年ごとの騰落率、
  下げた日・上げた日の上位、直近 30/90/365 日のボラ (対数収益率の標準偏差 × √365)・相関・ベータ (普通の騰落率)。
- 1 時間足: Binance 現物の直近 90 日。UTC の時間ごとの |騰落率| の平均と出来高の割合。
"""
import datetime as dt
import json
import math
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "research", "Content-Type": "application/json"}
SPOT = "https://data-api.binance.vision/api/v3"
FUT = "https://fapi.binance.com/fapi/v1"
HL = "https://api.hyperliquid.xyz/info"
OKX = "https://www.okx.com/api/v5"
BYBIT = "https://api.bybit.com/v5"
CB = "https://api.exchange.coinbase.com"
DAY_MS = 86400 * 1000

# 名前: Kraken の組、bitbank の組、GMO 現物、GMO レバレッジ、bitFlyer
LOCAL = {
    "ETH": ("ETHUSD", "eth_jpy", "ETH", "ETH_JPY", "ETH_JPY"),
    "SOL": ("SOLUSD", "sol_jpy", "SOL", "SOL_JPY", None),
    "LINK": ("LINKUSD", "link_jpy", "LINK", "LINK_JPY", None),
    "BTC": ("XBTUSD", "btc_jpy", "BTC", "BTC_JPY", "BTC_JPY"),
}


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 418, 503, 502) and i < tries - 1:
                time.sleep(2 + 3 * i)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if i < tries - 1:
                time.sleep(2 + 3 * i)
                continue
            raise


def safe(fn):
    try:
        return fn()
    except Exception as e:  # 場ごとに落ちても残りは出す
        return {"error": repr(e)[:200]}


def depth_band(bids, asks, band=0.001):
    """bids/asks は (価格, 数量) の列。中値 ±band の中の代金 (数量 × 価格) の合計。"""
    if not bids or not asks:
        return None
    mid = (bids[0][0] + asks[0][0]) / 2
    b = sum(p * q for p, q in bids if p >= mid * (1 - band))
    a = sum(p * q for p, q in asks if p <= mid * (1 + band))
    return {"mid": mid, "bid_usd": b, "ask_usd": a, "spread_bp": (asks[0][0] - bids[0][0]) / mid * 1e4,
            "levels": [len(bids), len(asks)], "deepest_bid_bp": (mid - bids[-1][0]) / mid * 1e4,
            "deepest_ask_bp": (asks[-1][0] - mid) / mid * 1e4}


def venues(c):
    out = {}
    sym = c + "USDT"
    kr, bb, gmo_s, gmo_l, bf = LOCAL[c]

    def bin_fut():
        t = get(f"{FUT}/ticker/24hr?symbol={sym}")
        oi = get(f"{FUT}/openInterest?symbol={sym}")
        bt = get(f"{FUT}/ticker/bookTicker?symbol={sym}")
        d = get(f"{FUT}/depth?symbol={sym}&limit=1000")
        info = [s for s in get(f"{FUT}/exchangeInfo")["symbols"] if s["symbol"] == sym][0]
        filt = {f["filterType"]: f for f in info["filters"]}
        px = float(t["lastPrice"])
        return {"quote_vol": float(t["quoteVolume"]), "base_vol": float(t["volume"]), "last": px,
                "oi_base": float(oi["openInterest"]), "oi_usd": float(oi["openInterest"]) * px,
                "bid": bt["bidPrice"], "ask": bt["askPrice"],
                "tick": filt["PRICE_FILTER"]["tickSize"], "step": filt["LOT_SIZE"]["stepSize"],
                "min_notional": filt.get("MIN_NOTIONAL", {}).get("notional"),
                "depth": depth_band([(float(p), float(q)) for p, q in d["bids"]],
                                    [(float(p), float(q)) for p, q in d["asks"]])}

    def bin_spot():
        t = get(f"{SPOT}/ticker/24hr?symbol={sym}")
        d = get(f"{SPOT}/depth?symbol={sym}&limit=5000")
        return {"quote_vol": float(t["quoteVolume"]), "base_vol": float(t["volume"]), "last": float(t["lastPrice"]),
                "high": float(t["highPrice"]), "low": float(t["lowPrice"]), "chg": float(t["priceChangePercent"]),
                "depth": depth_band([(float(p), float(q)) for p, q in d["bids"]],
                                    [(float(p), float(q)) for p, q in d["asks"]])}

    def okx_swap():
        inst = f"{c}-USDT-SWAP"
        t = get(f"{OKX}/market/ticker?instId={inst}")["data"][0]
        oi = get(f"{OKX}/public/open-interest?instType=SWAP&instId={inst}")["data"][0]
        ins = get(f"{OKX}/public/instruments?instType=SWAP&instId={inst}")["data"][0]
        ct = float(ins["ctVal"])
        b = get(f"{OKX}/market/books?instId={inst}&sz=400")["data"][0]
        bids = [(float(x[0]), float(x[1]) * ct) for x in b["bids"]]
        asks = [(float(x[0]), float(x[1]) * ct) for x in b["asks"]]
        px = float(t["last"])
        return {"base_vol": float(t["volCcy24h"]), "quote_vol_est": float(t["volCcy24h"]) * px,
                "oi_usd": float(oi["oiUsd"]), "oi_base": float(oi["oiCcy"]), "bid": t["bidPx"], "ask": t["askPx"],
                "tick": ins["tickSz"], "ctVal": ins["ctVal"], "lot": ins["lotSz"], "min": ins["minSz"], "lever": ins["lever"],
                "depth": depth_band(bids, asks)}

    def okx_spot():
        t = get(f"{OKX}/market/ticker?instId={c}-USDT")["data"][0]
        return {"base_vol": float(t["vol24h"]), "quote_vol": float(t["volCcy24h"]), "bid": t["bidPx"], "ask": t["askPx"]}

    def bybit_lin():
        t = get(f"{BYBIT}/market/tickers?category=linear&symbol={sym}")["result"]["list"][0]
        ins = get(f"{BYBIT}/market/instruments-info?category=linear&symbol={sym}")["result"]["list"][0]
        ob = get(f"{BYBIT}/market/orderbook?category=linear&symbol={sym}&limit=500")["result"]
        return {"quote_vol": float(t["turnover24h"]), "oi_usd": float(t["openInterestValue"]),
                "bid": t["bid1Price"], "ask": t["ask1Price"], "tick": ins["priceFilter"]["tickSize"],
                "qty_step": ins["lotSizeFilter"]["qtyStep"], "min_notional": ins["lotSizeFilter"].get("minNotionalValue"),
                "max_lev": ins["leverageFilter"]["maxLeverage"],
                "depth": depth_band([(float(p), float(q)) for p, q in ob["b"]], [(float(p), float(q)) for p, q in ob["a"]])}

    def bybit_spot():
        t = get(f"{BYBIT}/market/tickers?category=spot&symbol={sym}")["result"]["list"][0]
        return {"quote_vol": float(t["turnover24h"]), "bid": t["bid1Price"], "ask": t["ask1Price"]}

    def hl():
        meta, ctxs = get(HL, {"type": "metaAndAssetCtxs"})
        i = [k for k, u in enumerate(meta["universe"]) if u["name"] == c][0]
        u, x = meta["universe"][i], ctxs[i]
        rank = sorted(range(len(ctxs)), key=lambda k: -float(ctxs[k]["dayNtlVlm"])).index(i) + 1
        b = get(HL, {"type": "l2Book", "coin": c})["levels"]
        bids = [(float(l["px"]), float(l["sz"])) for l in b[0]]
        asks = [(float(l["px"]), float(l["sz"])) for l in b[1]]
        mark = float(x["markPx"])
        return {"quote_vol": float(x["dayNtlVlm"]), "oi_base": float(x["openInterest"]),
                "oi_usd": float(x["openInterest"]) * mark, "mark": mark, "oracle": float(x["oraclePx"]),
                "funding_now": float(x["funding"]), "premium": x.get("premium"), "szDecimals": u["szDecimals"],
                "maxLeverage": u["maxLeverage"], "marginTableId": u.get("marginTableId"),
                "vol_rank": rank, "n_assets": len(ctxs), "depth": depth_band(bids, asks)}

    def coinbase():
        p = f"{c}-USD"
        s = get(f"{CB}/products/{p}/stats")
        t = get(f"{CB}/products/{p}/ticker")
        pr = get(f"{CB}/products/{p}")
        b = get(f"{CB}/products/{p}/book?level=2")
        return {"base_vol": float(s["volume"]), "last": float(s["last"]), "bid": t["bid"], "ask": t["ask"],
                "tick": pr["quote_increment"], "base_inc": pr["base_increment"], "min_funds": pr.get("min_market_funds"),
                "depth": depth_band([(float(x[0]), float(x[1])) for x in b["bids"]],
                                    [(float(x[0]), float(x[1])) for x in b["asks"]])}

    def kraken():
        r = get(f"https://api.kraken.com/0/public/Ticker?pair={kr}")["result"]
        v = list(r.values())[0]
        return {"base_vol": float(v["v"][1]), "vwap": float(v["p"][1]), "bid": v["b"][0], "ask": v["a"][0]}

    def bitbank():
        d = get(f"https://public.bitbank.cc/{bb}/ticker")["data"]
        return {"base_vol": float(d["vol"]), "bid": d["buy"], "ask": d["sell"], "last": d["last"]}

    def gmo():
        out2 = {}
        for name, s in (("spot", gmo_s), ("lev", gmo_l)):
            d = get(f"https://api.coin.z.com/public/v1/ticker?symbol={s}")["data"]
            if d:
                out2[name] = {"base_vol": float(d[0]["volume"]), "bid": d[0]["bid"], "ask": d[0]["ask"], "last": d[0]["last"]}
        return out2

    def bitflyer():
        d = get(f"https://api.bitflyer.com/v1/ticker?product_code={bf}")
        return {"base_vol": d["volume_by_product"], "bid": d["best_bid"], "ask": d["best_ask"]}

    out["binance_fut"] = safe(bin_fut)
    out["binance_spot"] = safe(bin_spot)
    out["okx_swap"] = safe(okx_swap)
    out["okx_spot"] = safe(okx_spot)
    out["bybit_linear"] = safe(bybit_lin)
    out["bybit_spot"] = safe(bybit_spot)
    out["hyperliquid"] = safe(hl)
    out["coinbase"] = safe(coinbase)
    out["kraken"] = safe(kraken)
    out["bitbank"] = safe(bitbank)
    out["gmo"] = safe(gmo)
    if bf:
        out["bitflyer"] = safe(bitflyer)
    return out


def summarize(rates, days, now_ms):
    xs = [r for t, r in rates if t >= now_ms - days * DAY_MS]
    if not xs:
        return None
    return {"n": len(xs), "annual_pct": sum(xs) / days * 365 * 100, "neg_share": sum(1 for r in xs if r < 0) / len(xs),
            "max": max(xs), "min": min(xs)}


def funding(c, now_ms):
    start = now_ms - 90 * DAY_MS
    out = {}

    def hl():
        rows, t = [], start
        while t < now_ms:
            d = get(HL, {"type": "fundingHistory", "coin": c, "startTime": t})
            if not d:
                break
            rows += [(int(x["time"]), float(x["fundingRate"])) for x in d]
            nt = int(d[-1]["time"]) + 1
            if nt <= t or len(d) < 2:
                break
            t = nt
        rows = sorted(set(rows))
        pinned = sum(1 for _, r in rows if abs(r - 0.0000125) < 1e-10) / len(rows)
        return {"rows": rows, "pinned_share": pinned}

    def binance():
        d = get(f"{FUT}/fundingRate?symbol={c}USDT&startTime={start}&limit=1000")
        info = [x for x in get(f"{FUT}/fundingInfo") if x["symbol"] == c + "USDT"]
        return {"rows": [(int(x["fundingTime"]), float(x["fundingRate"])) for x in d], "info": info}

    def bybit():
        rows, end = [], now_ms
        while True:
            d = get(f"{BYBIT}/market/funding/history?category=linear&symbol={c}USDT&startTime={start}&endTime={end}&limit=200")
            lst = d["result"]["list"]
            if not lst:
                break
            rows += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in lst]
            end = min(int(x["fundingRateTimestamp"]) for x in lst) - 1
            if len(lst) < 200 or end < start:
                break
        return {"rows": sorted(set(rows))}

    def okx():
        rows, after = [], None
        for _ in range(20):
            q = f"{OKX}/public/funding-rate-history?instId={c}-USDT-SWAP&limit=100" + (f"&after={after}" if after else "")
            lst = get(q)["data"]
            if not lst:
                break
            rows += [(int(x["fundingTime"]), float(x["realizedRate"] or x["fundingRate"])) for x in lst]
            after = min(int(x["fundingTime"]) for x in lst)
            if after < start:
                break
        rows = [r for r in sorted(set(rows)) if r[0] >= start]
        cur = get(f"{OKX}/public/funding-rate?instId={c}-USDT-SWAP")["data"][0]
        return {"rows": rows, "now": {k: cur.get(k) for k in ("fundingRate", "maxFundingRate", "minFundingRate", "fundingTime", "nextFundingTime")}}

    for name, fn in (("hyperliquid", hl), ("binance", binance), ("bybit", bybit), ("okx", okx)):
        r = safe(fn)
        if "rows" in r:
            rows = r.pop("rows")
            r["first"] = dt.datetime.utcfromtimestamp(rows[0][0] / 1000).isoformat() if rows else None
            r["last"] = dt.datetime.utcfromtimestamp(rows[-1][0] / 1000).isoformat() if rows else None
            for days in (90, 30, 7):
                r[f"d{days}"] = summarize(rows, days, now_ms)
        out[name] = r
    return out


def daily(sym):
    rows, start = [], 0
    while True:
        d = get(f"{SPOT}/klines?symbol={sym}&interval=1d&startTime={start}&limit=1000")
        if not d:
            break
        rows += d
        start = d[-1][0] + DAY_MS
        if len(d) < 1000:
            break
    today = int(time.time() * 1000) // DAY_MS * DAY_MS
    rows = [r for r in rows if r[0] < today]
    return [(dt.datetime.utcfromtimestamp(r[0] / 1000).date(), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]))
            for r in rows]


def corr_beta(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) - 1)
    va, vb = statistics.variance(a), statistics.variance(b)
    return cov / math.sqrt(va * vb), cov / vb


def price_stats(c, refs):
    k = daily(c + "USDT")
    d = {"first": str(k[0][0]), "last": str(k[-1][0]), "n": len(k)}
    ath = max(k, key=lambda r: r[2])
    d["ath"] = (str(ath[0]), ath[2])
    d["last_close"] = k[-1][4]
    d["from_ath_pct"] = (k[-1][4] / ath[2] - 1) * 100
    years = {}
    for r in k:
        years.setdefault(r[0].year, []).append(r)
    d["years"] = {y: (v[-1][4] / v[0][1] - 1) * 100 for y, v in years.items()}  # 年の始値 → 年の終値
    ch = []
    for i in range(1, len(k)):
        prev = k[i - 1][4]
        ch.append((str(k[i][0]), (k[i][4] / prev - 1) * 100, (k[i][3] / prev - 1) * 100, (k[i][2] / prev - 1) * 100))
    d["worst"] = sorted(ch, key=lambda x: x[1])[:10]
    d["best"] = sorted(ch, key=lambda x: -x[1])[:5]
    d["worst_intraday"] = sorted(ch, key=lambda x: x[2])[:5]
    # 直近の窓
    ref_series = {r: {row[0]: row[4] for row in daily(r + "USDT")} for r in refs}
    closes = {row[0]: row[4] for row in k}
    dates = sorted(closes)
    win = {}
    for w in (30, 90, 365):
        ds = dates[-(w + 1):]
        rs = [closes[ds[i]] / closes[ds[i - 1]] - 1 for i in range(1, len(ds))]
        lr = [math.log(closes[ds[i]] / closes[ds[i - 1]]) for i in range(1, len(ds))]
        e = {"vol": statistics.stdev(lr) * math.sqrt(365) * 100, "ret": (closes[ds[-1]] / closes[ds[0]] - 1) * 100,
             "gt5": sum(1 for x in rs if abs(x) > 0.05), "gt10": sum(1 for x in rs if abs(x) > 0.10),
             "hi": max(closes[x] for x in ds[1:]), "lo": min(closes[x] for x in ds[1:])}
        for r, ser in ref_series.items():
            if all(x in ser for x in ds):
                rb = [ser[ds[i]] / ser[ds[i - 1]] - 1 for i in range(1, len(ds))]
                lb = [math.log(ser[ds[i]] / ser[ds[i - 1]]) for i in range(1, len(ds))]
                cb = corr_beta(rs, rb)
                e[r] = {"corr": cb[0], "beta": cb[1], "vol": statistics.stdev(lb) * math.sqrt(365) * 100,
                        "ret": (ser[ds[-1]] / ser[ds[0]] - 1) * 100}
        win[w] = e
    d["windows"] = win
    # 直近 90 日の平日と土日の代金
    last90 = k[-90:]
    wd = [r[5] for r in last90 if r[0].weekday() < 5]
    we = [r[5] for r in last90 if r[0].weekday() >= 5]
    d["quote_vol_90"] = {"weekday": statistics.mean(wd), "weekend": statistics.mean(we),
                         "avg30": statistics.mean(r[5] for r in k[-30:])}
    return d


def hourly(c):
    end = int(time.time() * 1000) // 3600000 * 3600000
    start = end - 90 * DAY_MS
    rows, t = [], start
    while t < end:
        d = get(f"{SPOT}/klines?symbol={c}USDT&interval=1h&startTime={t}&limit=1000")
        if not d:
            break
        rows += [r for r in d if r[0] < end]
        t = d[-1][0] + 3600000
    by = {h: [] for h in range(24)}
    vol = {h: 0.0 for h in range(24)}
    for i in range(1, len(rows)):
        h = dt.datetime.utcfromtimestamp(rows[i][0] / 1000).hour
        by[h].append(abs(float(rows[i][4]) / float(rows[i - 1][4]) - 1) * 100)
        vol[h] += float(rows[i][7])
    tot = sum(vol.values())
    return {"n": len(rows), "abs_ret": {h: statistics.mean(v) for h, v in by.items()},
            "vol_share": {h: vol[h] / tot for h in range(24)}}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    jpath = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if jpath in args:
        args.remove(jpath)
    coins = args or ["ETH", "SOL", "LINK"]
    now_ms = int(time.time() * 1000)
    out = {"fetched_utc": dt.datetime.utcnow().isoformat(timespec="seconds")}
    out["fx_usdjpy"] = safe(lambda: get("https://api.frankfurter.app/latest?from=USD&to=JPY"))
    for c in coins:
        refs = ["BTC"] + (["ETH"] if c not in ("ETH", "BTC") else [])
        out[c] = {"venues": venues(c), "funding": funding(c, now_ms), "price": safe(lambda: price_stats(c, refs)),
                  "hourly": safe(lambda: hourly(c))}
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=str)
    if jpath:
        with open(jpath, "w") as f:
            f.write(txt)
    print(txt)


if __name__ == "__main__":
    main()
