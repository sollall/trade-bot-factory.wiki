"""トークン化商品 (金トークン・商品 perp) の実測。[[トークン化商品の比較]] の数字のもと。

公開 API だけ。鍵不要・読み取りだけ・標準ライブラリだけ。
  python3 -I tokenized_commodities.py [日数=365] [キャッシュ用のディレクトリ]
キャッシュのディレクトリを渡すと、取ったデータを raw.json に置き、2 回目からはそれを読む。

測るもの
 1. 金トークンの現物 (Binance PAXGUSDT・XAUTUSDT、Bybit XAUTUSDT) の 1 時間足の終値を、
    基準 = Binance 先物 XAUUSDT の「指数価格」(indexPriceKlines) と比べる。
    指数の中身は /fapi/v1/constituents (dxFeed・Kaiko・Pyth の XAU/USD を USDT 建てに直したものが約 9 割)。
    確かめ用に Yahoo の COMEX 金先物 GC=F (先物なので現物より金利ぶん高い) も並べる。
    閉まっている間の指数は、2026-05-08 21:00 UTC まで金曜の値で固定、その後は板の EWMA で動く (Binance の 2026-05-05 の告知)。
 2. 金の市場が開いている時間と閉まっている時間を分ける (時刻は足の終わりの UTC)。
    開: 月 01:00〜金 20:00 のうち 21〜23 時を除く (毎日の休みと夏時間のずれを避ける)
    閉: 土 00:00〜日 21:00
    祝日は分けていない。
 3. 週末: 金曜 20:00 → 日曜 21:00 のトークンの動きと、金曜 20:00 → 月曜 01:00 の基準の動きの関係。
 4. PAXG ÷ XAUT の比率。
 5. perp の値段と基準のずれ (Binance XAUUSDT、Hyperliquid xyz:GOLD、Binance PAXGUSDT perp)。
 6. 資金調達率 (直近 90 日と 30 日): Binance・Bybit・OKX・Hyperliquid・Lighter の金・銀・原油など。
 7. いまの出来高・建玉・最大レバレッジ、金トークンの発行量 (totalSupply を eth_call で)。
騰落率は普通の騰落率 (終値 ÷ 前の終値 − 1)。年率は 1 回あたりの平均 × 1 年の回数。
"""
import datetime as dt
import json
import os
import statistics as st
import sys
import time
import urllib.request

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 365
CACHE = sys.argv[2] if len(sys.argv) > 2 else None
NOW = int(time.time()) // 3600 * 3600
START = NOW - DAYS * 86400
FDAYS = 90
HL = "https://api.hyperliquid.xyz/info"
LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
RPC = "https://ethereum-rpc.publicnode.com"


def get(url, data=None, tries=5):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "Mozilla/5.0"})
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 3 * i)
    raise err


def utc(t, fmt="%Y-%m-%d %H:%M"):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime(fmt)


# ---------- 取得 (どれも {足の終わりの時刻(秒): 終値}) ----------

def binance_klines(path, key, sym, start=START):
    out, t = {}, start * 1000
    while t < NOW * 1000:
        rows = get(f"{path}?{key}={sym}&interval=1h&startTime={t}&limit=1000")
        if not rows:
            break
        for r in rows:
            out[r[0] // 1000 + 3600] = float(r[4])
        if len(rows) < 1000:
            break
        t = rows[-1][0] + 1
        time.sleep(0.3)
    return {k: v for k, v in out.items() if k <= NOW}


def bybit_klines(cat, sym):
    out, end = {}, NOW * 1000
    while end > START * 1000:
        rows = get(f"https://api.bybit.com/v5/market/kline?category={cat}&symbol={sym}&interval=60&end={end}&limit=1000")["result"]["list"]
        if not rows:
            break
        for r in rows:
            out[int(r[0]) // 1000 + 3600] = float(r[4])
        first = int(rows[-1][0])
        if first >= end or len(rows) < 1000:
            break
        end = first - 1
        time.sleep(0.3)
    return {k: v for k, v in out.items() if START < k <= NOW}


def hl_candles(coin):
    out = {}
    rows = get(HL, {"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": START * 1000, "endTime": NOW * 1000}})
    for r in rows:
        out[r["t"] // 1000 + 3600] = float(r["c"])
    return {k: v for k, v in out.items() if k <= NOW}


def yahoo(sym):
    """1 時間足。{足の終わり: (始値, 終値)}。最大 730 日。"""
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1h&range=730d")["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    return {t // 3600 * 3600 + 3600: (o, c) for t, o, c in zip(r["timestamp"], q["open"], q["close"]) if o and c and START < t < NOW}


def f_binance(sym, start):
    out, t = {}, start * 1000
    while True:
        rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={t}&endTime={NOW * 1000}&limit=200")
        for r in rows:
            out[r["fundingTime"] // 1000] = float(r["fundingRate"])
        if len(rows) < 200:
            return out
        t = rows[-1]["fundingTime"] + 1
        time.sleep(0.5)


def f_bybit(sym, start):
    out, end = {}, NOW * 1000
    while True:
        rows = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={start * 1000}&endTime={end}&limit=200")["result"]["list"]
        for r in rows:
            out[int(r["fundingRateTimestamp"]) // 1000] = float(r["fundingRate"])
        if len(rows) < 200:
            return out
        end = int(rows[-1]["fundingRateTimestamp"]) - 1
        time.sleep(0.3)


def f_okx(inst, start):
    out, after = {}, None
    while True:
        rows = get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={inst}&limit=100" + (f"&after={after}" if after else ""))["data"]
        for r in rows:
            out[int(r["fundingTime"]) // 1000] = float(r["realizedRate"] or r["fundingRate"])
        if not rows or int(rows[-1]["fundingTime"]) // 1000 < start:
            return {k: v for k, v in out.items() if k >= start}
        after = rows[-1]["fundingTime"]
        time.sleep(0.3)


def f_hl(coin, start):
    out, t = {}, start * 1000
    while t < NOW * 1000:
        rows = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": NOW * 1000})
        for x in rows:
            out[x["time"] // 1000] = float(x["fundingRate"])
        if len(rows) < 500:
            break
        t = rows[-1]["time"] + 1
        time.sleep(1.0)
    return out


def f_lighter(mid, start):
    out, end = {}, NOW
    while end > start:
        f = get(LT + f"fundings?market_id={mid}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=1000")["fundings"]
        if not f:
            break
        for r in f:  # rate は %/時、direction が long なら買いが払う (実測結果 11 節)
            out[r["timestamp"]] = float(r["rate"]) * (1 if r["direction"] == "long" else -1) / 100
        first = min(r["timestamp"] for r in f)
        if first >= end:
            break
        end = first - 1
        time.sleep(0.5)
    return out


def eth_call(to, data):
    return get(RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": data}, "latest"]})["result"]


BN_F = ["XAUUSDT", "XAGUSDT", "XPTUSDT", "XPDUSDT", "COPPERUSDT", "CLUSDT", "BZUSDT", "NATGASUSDT", "PAXGUSDT", "XAUTUSDT"]
BY_F = ["XAUUSDT", "XAGUSDT", "PAXGUSDT", "XAUTUSDT"]
OK_F = ["XAU-USDT-SWAP", "XAG-USDT-SWAP", "XPT-USDT-SWAP", "XPD-USDT-SWAP", "CL-USDT-SWAP"]
HL_F = ["PAXG", "xyz:GOLD", "xyz:SILVER", "xyz:PLATINUM", "xyz:PALLADIUM", "xyz:COPPER", "xyz:CL", "xyz:BRENTOIL", "xyz:NATGAS"]
LT_F = ["XAU", "XAG", "XPT", "XPD", "WTI", "BRENTOIL", "NATGAS", "PAXG"]
TOKENS = {  # Ethereum 上のコントラクト (PAXG は Paxos の README、XAUT は CoinGecko の platforms で照合)
    "PAXG": "0x45804880De22913dAFE09f4980848ECE6EcbAf78",
    "XAUT": "0x68749665FF8D2d112Fa859AA293F07A622782F38",
}


def fetch():
    d = {"now": NOW, "px": {}, "fund": {}, "snap": {}}
    px = d["px"]
    fb, sb = "https://fapi.binance.com/fapi/v1/", "https://data-api.binance.vision/api/v3/klines"
    px["ref"] = binance_klines(fb + "indexPriceKlines", "pair", "XAUUSDT")
    px["ref_ag"] = binance_klines(fb + "indexPriceKlines", "pair", "XAGUSDT")
    px["bn_xau_perp"] = binance_klines(fb + "klines", "symbol", "XAUUSDT")
    px["bn_paxg"] = binance_klines(sb, "symbol", "PAXGUSDT")
    px["bn_xaut"] = binance_klines(sb, "symbol", "XAUTUSDT")
    px["bn_paxg_perp"] = binance_klines(fb + "klines", "symbol", "PAXGUSDT")
    px["by_xaut"] = bybit_klines("spot", "XAUTUSDT")
    px["hl_gold"] = hl_candles("xyz:GOLD")
    px["hl_silver"] = hl_candles("xyz:SILVER")
    px["hl_paxg"] = hl_candles("PAXG")
    px["gc"] = yahoo("GC=F")
    print("価格の足:", {k: len(v) for k, v in px.items()}, flush=True)

    fs = NOW - FDAYS * 86400
    fu = d["fund"]
    for s in BN_F:
        fu["Binance " + s] = f_binance(s, fs)
    for s in BY_F:
        fu["Bybit " + s] = f_bybit(s, fs)
    for s in OK_F:
        fu["OKX " + s] = f_okx(s, fs)
    for s in HL_F:
        fu["Hyperliquid " + s] = f_hl(s, fs)
    lt = {x["symbol"]: x for x in get(LT + "orderBookDetails")["order_book_details"] if x["status"] == "active"}
    for s in LT_F:
        if s in lt:
            fu["Lighter " + s] = f_lighter(lt[s]["market_id"], fs)
    print("資金調達率:", {k: len(v) for k, v in fu.items()}, flush=True)

    sn = d["snap"]
    sn["binance_const"] = {s: get(fb + f"constituents?symbol={s}")["constituents"] for s in ("XAUUSDT", "XAGUSDT", "CLUSDT")}
    info = {s["symbol"]: s for s in get(fb + "exchangeInfo")["symbols"]}
    t24 = {s["symbol"]: s for s in get(fb + "ticker/24hr")}
    finfo = {s["symbol"]: s for s in get(fb + "fundingInfo")}
    sn["binance"] = {}
    for s in BN_F:
        oi = get(fb + f"openInterest?symbol={s}")
        sn["binance"][s] = {"type": info[s]["contractType"], "onboard": info[s]["onboardDate"] // 1000, "vol_usd": float(t24[s]["quoteVolume"]),
                            "last": float(t24[s]["lastPrice"]), "oi": float(oi["openInterest"]), "init_margin_pct": info[s]["requiredMarginPercent"],
                            "cap": finfo.get(s, {}).get("adjustedFundingRateCap"), "interval_h": finfo.get(s, {}).get("fundingIntervalHours", 8)}
    st24 = {s["symbol"]: s for s in get("https://data-api.binance.vision/api/v3/ticker/24hr") if s["symbol"] in ("PAXGUSDT", "XAUTUSDT")}
    sn["binance_spot"] = {k: {"vol_usd": float(v["quoteVolume"]), "last": float(v["lastPrice"])} for k, v in st24.items()}
    by = {s["symbol"]: s for s in get("https://api.bybit.com/v5/market/tickers?category=linear")["result"]["list"]}
    sn["bybit"] = {}
    for s in BY_F:
        ins = get(f"https://api.bybit.com/v5/market/instruments-info?category=linear&symbol={s}")["result"]["list"][0]
        sn["bybit"][s] = {"vol_usd": float(by[s]["turnover24h"]), "oi_usd": float(by[s]["openInterestValue"]), "last": float(by[s]["lastPrice"]),
                          "max_lev": ins["leverageFilter"]["maxLeverage"], "launch": int(ins["launchTime"]) // 1000,
                          "interval_min": ins["fundingInterval"], "cap": ins.get("upperFundingRate")}
    sn["okx"] = {}
    for s in OK_F:
        ins = get(f"https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={s}")["data"][0]
        tk = get(f"https://www.okx.com/api/v5/market/ticker?instId={s}")["data"][0]
        oi = get(f"https://www.okx.com/api/v5/public/open-interest?instType=SWAP&instId={s}")["data"][0]
        fr = get(f"https://www.okx.com/api/v5/public/funding-rate?instId={s}")["data"][0]
        sn["okx"][s] = {"max_lev": ins["lever"], "list": int(ins["listTime"]) // 1000, "last": float(tk["last"]),
                        "vol_usd": float(tk["volCcy24h"]) * float(tk["last"]), "oi_usd": float(oi.get("oiUsd") or 0),
                        "cap": fr.get("maxFundingRate"), "interval_h": (int(fr["nextFundingTime"]) - int(fr["fundingTime"])) / 3600000}
    try:
        sn["okx_index"] = get("https://www.okx.com/api/v5/market/index-components?index=XAU-USDT")["data"]["components"]
    except Exception as e:  # noqa: BLE001
        sn["okx_index"] = str(e)
    sn["hl"] = {}
    for dex in ("", "xyz"):
        m, c = get(HL, {"type": "metaAndAssetCtxs", "dex": dex})
        for u, x in zip(m["universe"], c):
            if u["name"] in HL_F:
                sn["hl"][u["name"]] = {"max_lev": u["maxLeverage"], "mark": float(x["markPx"]), "oracle": float(x["oraclePx"]),
                                       "vol_usd": float(x["dayNtlVlm"]), "oi_usd": float(x["openInterest"]) * float(x["markPx"])}
    sn["lighter"] = {s: {"last": float(lt[s]["last_trade_price"]), "vol_usd": float(lt[s]["daily_quote_token_volume"]),
                         "oi_usd": float(lt[s]["open_interest"]) * float(lt[s]["last_trade_price"]),
                         "min_imf": lt[s]["min_initial_margin_fraction"], "mult": lt[s]["funding_premium_multiplier"],
                         "ir": lt[s]["base_interest_rate"]} for s in LT_F if s in lt}
    sn["supply"] = {}
    for name, addr in TOKENS.items():
        dec = int(eth_call(addr, "0x313ce567"), 16)
        sn["supply"][name] = int(eth_call(addr, "0x18160ddd"), 16) / 10 ** dec
    try:
        cg = []
        for cat in ("tokenized-gold", "tokenized-silver"):
            cg += [(cat, x["symbol"].upper(), x["name"], x["market_cap"], x["total_volume"], x["current_price"]) for x in
                   get(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&category={cat}&order=market_cap_desc&per_page=15")]
            time.sleep(3)
        sn["coingecko"] = cg
        sn["cg_xaut_platforms"] = get("https://api.coingecko.com/api/v3/coins/tether-gold?localization=false&tickers=false&market_data=false&community_data=false&developer_data=false")["platforms"]
    except Exception as e:  # noqa: BLE001
        sn["coingecko"] = str(e)
    return d


def load():
    path = os.path.join(CACHE, "raw.json") if CACHE else None
    if path and os.path.exists(path):
        d = json.load(open(path))
        for grp in ("px", "fund"):
            for k, v in d[grp].items():
                d[grp][k] = {int(t): (tuple(x) if isinstance(x, list) else x) for t, x in v.items()}
        return d
    d = fetch()
    if path:
        json.dump(d, open(path, "w"))
    return d


# ---------- 集計 ----------

def state(t):
    """足の終わりの時刻 → 'open' / 'closed' / None (どちらにも入れない)"""
    w = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    wd, h = w.weekday(), w.hour
    if wd == 5 or (wd == 6 and h <= 21):
        return "closed"
    if h >= 21 or wd == 6:
        return None
    if (wd == 0 and h == 0) or (wd == 4 and h > 20):
        return None
    return "open"


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, round(p / 100 * (len(xs) - 1))))]


def desc(label, pairs):
    """pairs: [(時刻, 値(小数))]"""
    if len(pairs) < 10:
        print(f"  {label}: データ不足 n={len(pairs)}")
        return
    xs = [v for _, v in pairs]
    lo, hi = min(pairs, key=lambda x: x[1]), max(pairs, key=lambda x: x[1])
    print(f"  {label}: n={len(xs)} 平均 {st.mean(xs) * 100:+.3f}% 中央 {st.median(xs) * 100:+.3f}% 標準偏差 {st.pstdev(xs) * 100:.3f}% "
          f"|平均| {st.mean(abs(x) for x in xs) * 100:.3f}% 1%点 {pct(xs, 1) * 100:+.2f}% 5%点 {pct(xs, 5) * 100:+.2f}% 95%点 {pct(xs, 95) * 100:+.2f}% 99%点 {pct(xs, 99) * 100:+.2f}% "
          f"最小 {lo[1] * 100:+.2f}% ({utc(lo[0])}) 最大 {hi[1] * 100:+.2f}% ({utc(hi[0])}) "
          f"|x|>0.5% {sum(abs(x) > 0.005 for x in xs) / len(xs):.1%} |x|>1% {sum(abs(x) > 0.01 for x in xs) / len(xs):.1%}")


def gap(a, b, since=None):
    return [(t, a[t] / b[t] - 1) for t in sorted(a) if t in b and (since is None or t >= since)]


def split(label, a, b, since=None):
    g = gap(a, b, since)
    if not g:
        print(f"[{label}] データなし")
        return
    print(f"[{label}] {utc(g[0][0])} 〜 {utc(g[-1][0])}")
    desc("開いている時間", [x for x in g if state(x[0]) == "open"])
    desc("閉まっている時間", [x for x in g if state(x[0]) == "closed"])


def monthly(label, a, b):
    g = [x for x in gap(a, b) if state(x[0]) == "open"]
    m = {}
    for t, v in g:
        m.setdefault(utc(t, "%Y-%m"), []).append(v)
    print(f"[{label}] 月ごとの平均 (開いている時間):", "  ".join(f"{k} {st.mean(v) * 100:+.2f}%" for k, v in sorted(m.items())))


def tracking(label, tok, ref):
    """平日 20:00 UTC の値で日々の騰落率を作り、差の標準偏差と相関を見る"""
    ts = [t for t in sorted(tok) if t in ref and utc(t, "%H") == "20" and dt.datetime.fromtimestamp(t, dt.timezone.utc).weekday() < 5]
    ra = [tok[b] / tok[a] - 1 for a, b in zip(ts, ts[1:])]
    rb = [ref[b] / ref[a] - 1 for a, b in zip(ts, ts[1:])]
    df = [x - y for x, y in zip(ra, rb)]
    print(f"[{label}] 平日 20:00 UTC どうしの日々の騰落率: n={len(df)} 相関 {st.correlation(ra, rb):.3f} 差の標準偏差 {st.pstdev(df) * 100:.3f}% 差の最大 {max(df, key=abs) * 100:+.2f}% "
          f"基準の騰落率の標準偏差 {st.pstdev(rb) * 100:.2f}%")


def weekends(label, tok, ref, gc):
    rows = []
    t = (START // 86400 + 1) * 86400
    while t < NOW:
        if dt.datetime.fromtimestamp(t, dt.timezone.utc).weekday() == 4:
            fri, sun, mon = t + 20 * 3600, t + 2 * 86400 + 21 * 3600, t + 3 * 86400 + 3600
            if all(x in tok for x in (fri, sun, mon)) and fri in ref and mon in ref:
                wk = [tok[h] / tok[fri] - 1 for h in range(fri + 3600, sun + 1, 3600) if h in tok]
                g_fri = [gc[h][1] for h in range(fri - 3 * 3600, fri + 3 * 3600, 3600) if h in gc]
                g_sun = [gc[h][0] for h in range(sun, mon + 1, 3600) if h in gc]
                rows.append({"d": utc(t, "%Y-%m-%d"), "w": tok[sun] / tok[fri] - 1, "g": ref[mon] / ref[fri] - 1,
                             "p0": tok[fri] / ref[fri] - 1, "p1": tok[mon] / ref[mon] - 1, "wmax": max(wk, key=abs),
                             "ref_sun": ref[sun] / ref[fri] - 1 if sun in ref else None,
                             "gy": g_sun[0] / g_fri[-1] - 1 if g_fri and g_sun else None})
        t += 86400
    if len(rows) < 8:
        print(f"[週末 {label}] 週末が少ない n={len(rows)}")
        return
    w, g = [r["w"] for r in rows], [r["g"] for r in rows]
    slope = st.covariance(w, g) / st.variance(w)
    print(f"[週末 {label}] n={len(rows)} ({rows[0]['d']}〜{rows[-1]['d']} の金曜)")
    print(f"  トークンの週末の動き (金 20:00→日 21:00): |平均| {st.mean(map(abs, w)) * 100:.2f}% 最大 {max(w, key=abs) * 100:+.2f}%  週末の途中の最大の離れ: |平均| {st.mean(abs(r['wmax']) for r in rows) * 100:.2f}%")
    print(f"  基準の動き (金 20:00→月 01:00): |平均| {st.mean(map(abs, g)) * 100:.2f}% 最大 {max(g, key=abs) * 100:+.2f}%")
    print(f"  相関 {st.correlation(w, g):+.2f} 傾き (基準 ÷ トークン) {slope:.2f} 向きが同じ {sum((a > 0) == (b > 0) for a, b in zip(w, g))}/{len(rows)}")
    big = [r for r in rows if abs(r["w"]) > 0.005]
    if len(big) >= 3:
        print(f"  トークンが 0.5% 超動いた週末 n={len(big)}: 向きが同じ {sum((r['w'] > 0) == (r['g'] > 0) for r in big)}/{len(big)} "
              f"相関 {st.correlation([r['w'] for r in big], [r['g'] for r in big]):+.2f}")
    gy = [(r["w"], r["gy"]) for r in rows if r["gy"] is not None]
    if len(gy) >= 8:
        print(f"  確かめ: COMEX 先物 GC=F の窓 (金曜の最後の終値→日曜の最初の始値) n={len(gy)} |平均| {st.mean(abs(b) for _, b in gy) * 100:.2f}% "
              f"相関 {st.correlation([a for a, _ in gy], [b for _, b in gy]):+.2f} 向きが同じ {sum((a > 0) == (b > 0) for a, b in gy)}/{len(gy)}")
    rs = [r["ref_sun"] for r in rows if r["ref_sun"] is not None]
    print(f"  基準 (Binance 指数) 自身の週末の動き (金 20:00→日 21:00): |平均| {st.mean(map(abs, rs)) * 100:.2f}% (閉まっている間も指数は動く)")
    print(f"  ずれ (トークン÷基準−1) の変化 月 01:00 − 金 20:00: 平均 {st.mean(r['p1'] - r['p0'] for r in rows) * 100:+.3f}% |平均| {st.mean(abs(r['p1'] - r['p0']) for r in rows) * 100:.3f}%")
    print("  大きかった週末:", "  ".join(f"{r['d']} トークン {r['w'] * 100:+.2f}% (途中 {r['wmax'] * 100:+.2f}%) 基準 {r['g'] * 100:+.2f}%" for r in sorted(rows, key=lambda r: -abs(r['w']))[:6]))


def funding(d):
    print(f"\n== 資金調達率 (買いが払う向きが正、年率 = 1 回の平均 × 1 年の回数)  終わり {utc(NOW)} UTC ==")
    for name, h in d["fund"].items():
        if len(h) < 10:
            print(f"  {name}: データ不足 n={len(h)}")
            continue
        ts = sorted(h)
        step = st.median(b - a for a, b in zip(ts, ts[1:])) / 3600
        per_year = 365 * 24 / step
        out = []
        for days in (90, 30):
            xs = [h[t] for t in ts if t > NOW - days * 86400]
            wk = [h[t] for t in ts if t > NOW - days * 86400 and state(t) == "closed"]
            out.append(f"{days}日 n={len(xs)} 平均 {st.mean(xs) * per_year * 100:+.1f}% 中央 {st.median(xs) * per_year * 100:+.1f}% 正 {sum(x > 0 for x in xs) / len(xs):.0%} 負 {sum(x < 0 for x in xs) / len(xs):.0%}"
                       + (f" 週末だけ {st.mean(wk) * per_year * 100:+.1f}%" if wk else ""))
        xs = [h[t] for t in ts]
        print(f"  {name} ({step:g} 時間ごと, {utc(ts[0], '%m-%d')}〜): " + " | ".join(out) + f" | 1 回の最小 {min(xs) * 100:+.4f}% 最大 {max(xs) * 100:+.4f}%")


def snapshot(d):
    sn = d["snap"]
    print(f"\n== いまの様子 ({utc(d['now'])} UTC ごろ) ==")
    for s, c in sn["binance_const"].items():
        print(f"  Binance {s} の指数の中身:", ", ".join(f"{x['exchange']} {x['symbol']} {float(x['weight']):.1%}" for x in c))
    print("  OKX XAU-USDT の指数の中身:", sn["okx_index"] if isinstance(sn["okx_index"], str) else ", ".join(f"{x['exch']} {x['symbol']} {x['wgt']}" for x in sn["okx_index"]))
    for s, x in sn["binance"].items():
        print(f"  Binance 先物 {s}: {x['type']} 開始 {utc(x['onboard'], '%Y-%m-%d')} 値段 {x['last']} 24h {x['vol_usd'] / 1e6:.1f}M 建玉 {x['oi'] * x['last'] / 1e6:.1f}M "
              f"初期証拠金 {x['init_margin_pct']}% (API の値) 間隔 {x['interval_h']}h 上限 {x['cap']}")
    for s, x in sn["binance_spot"].items():
        print(f"  Binance 現物 {s}: 値段 {x['last']} 24h {x['vol_usd'] / 1e6:.1f}M")
    for s, x in sn["bybit"].items():
        print(f"  Bybit {s}: 開始 {utc(x['launch'], '%Y-%m-%d')} 値段 {x['last']} 24h {x['vol_usd'] / 1e6:.1f}M 建玉 {x['oi_usd'] / 1e6:.1f}M 最大 {x['max_lev']} 倍 間隔 {x['interval_min']} 分 上限 {x['cap']}")
    for s, x in sn["okx"].items():
        print(f"  OKX {s}: 開始 {utc(x['list'], '%Y-%m-%d')} 値段 {x['last']} 24h {x['vol_usd'] / 1e6:.1f}M 建玉 {x['oi_usd'] / 1e6:.1f}M 最大 {x['max_lev']} 倍 間隔 {x['interval_h']:g}h 上限 {x['cap']}")
    for s, x in sn["hl"].items():
        print(f"  Hyperliquid {s}: mark {x['mark']} oracle {x['oracle']} 24h {x['vol_usd'] / 1e6:.1f}M 建玉 {x['oi_usd'] / 1e6:.1f}M 最大 {x['max_lev']} 倍")
    for s, x in sn["lighter"].items():
        print(f"  Lighter {s}: 値段 {x['last']} 24h {x['vol_usd'] / 1e6:.1f}M 建玉 (片側) {x['oi_usd'] / 1e6:.1f}M 最小の初期証拠金率 {x['min_imf']} 倍率 {x['mult']} 金利 {x['ir']}")
    for s, v in sn["supply"].items():
        print(f"  {s} の Ethereum 上の totalSupply: {v:,.2f} 枚 ({TOKENS[s]})")
    if isinstance(sn.get("coingecko"), list):
        for cat, sym, name, mc, vol, p in sn["coingecko"]:
            print(f"  CoinGecko {cat}: {sym} ({name}) 時価総額 {(mc or 0) / 1e6:,.1f}M 24h {(vol or 0) / 1e6:,.1f}M 値段 {p}")
        print("  CoinGecko の XAUT のコントラクト:", sn.get("cg_xaut_platforms"))
    else:
        print("  CoinGecko:", sn.get("coingecko"))


def main():
    d = load()
    global NOW, START
    NOW = d["now"]
    START = NOW - DAYS * 86400
    px = d["px"]
    ref = px["ref"]
    gc = px["gc"]
    gcc = {t: v[1] for t, v in gc.items()}
    print(f"\n== 期間 {utc(START)} 〜 {utc(NOW)} UTC。基準 = Binance XAUUSDT の指数価格 (1 時間足の終値 {len(ref)} 本、最初 {utc(min(ref))}) ==")
    print(f"基準: 最初 {ref[min(ref)]:.1f} 最後 {ref[max(ref)]:.1f} 最高 {max(ref.values()):.1f} ({utc(max(ref, key=ref.get))}) 最低 {min(ref.values()):.1f} ({utc(min(ref, key=ref.get))})")
    print("\n-- 金トークンの現物 ÷ 基準 − 1 --")
    split("Binance PAXGUSDT 現物", px["bn_paxg"], ref)
    split("Binance PAXGUSDT 現物、直近 90 日", px["bn_paxg"], ref, NOW - 90 * 86400)
    split("Binance PAXGUSDT 現物、直近 30 日", px["bn_paxg"], ref, NOW - 30 * 86400)
    split("Bybit XAUTUSDT 現物", px["by_xaut"], ref)
    split("Bybit XAUTUSDT 現物、直近 90 日", px["by_xaut"], ref, NOW - 90 * 86400)
    split("Bybit XAUTUSDT 現物、直近 30 日", px["by_xaut"], ref, NOW - 30 * 86400)
    split("Binance XAUTUSDT 現物", px["bn_xaut"], ref)
    monthly("PAXG (Binance)", px["bn_paxg"], ref)
    monthly("XAUT (Bybit)", px["by_xaut"], ref)
    tracking("PAXG (Binance)", px["bn_paxg"], ref)
    tracking("XAUT (Bybit)", px["by_xaut"], ref)
    print("\n-- 確かめ: 基準と COMEX 先物 --")
    split("Yahoo GC=F ÷ 基準 − 1 (先物は金利ぶん高いのが普通)", gcc, ref)
    split("Binance PAXGUSDT 現物 ÷ GC=F − 1", px["bn_paxg"], gcc)
    monthly("GC=F ÷ 基準", gcc, ref)
    print("\n-- PAXG ÷ XAUT − 1 --")
    split("Binance PAXG ÷ Bybit XAUT", px["bn_paxg"], px["by_xaut"])
    split("Binance PAXG ÷ Bybit XAUT、直近 90 日", px["bn_paxg"], px["by_xaut"], NOW - 90 * 86400)
    split("Binance PAXG ÷ Binance XAUT", px["bn_paxg"], px["bn_xaut"])
    monthly("PAXG ÷ XAUT (Bybit)", px["bn_paxg"], px["by_xaut"])
    print("\n-- 週末 --")
    weekends("PAXG (Binance 現物)", px["bn_paxg"], ref, gc)
    weekends("XAUT (Bybit 現物)", px["by_xaut"], ref, gc)
    weekends("Hyperliquid xyz:GOLD", px["hl_gold"], ref, gc)
    print("\n-- perp ÷ 基準 − 1 --")
    split("Binance XAUUSDT perp ÷ 指数", px["bn_xau_perp"], ref)
    split("Hyperliquid xyz:GOLD ÷ Binance 指数", px["hl_gold"], ref)
    split("Hyperliquid xyz:SILVER ÷ Binance XAGUSDT 指数", px["hl_silver"], px["ref_ag"])
    split("Binance PAXGUSDT perp ÷ PAXG 現物", px["bn_paxg_perp"], px["bn_paxg"])
    split("Hyperliquid PAXG perp ÷ Binance PAXG 現物", px["hl_paxg"], px["bn_paxg"])
    funding(d)
    snapshot(d)


if __name__ == "__main__":
    main()
