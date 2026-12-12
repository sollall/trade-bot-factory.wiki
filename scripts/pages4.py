"""BNB・SUI・ENA・AAVE・XAUT の通貨ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

python3 -I scripts/pages4.py              # 5 通貨すべて
python3 -I scripts/pages4.py BNB XAUT     # 指定した通貨だけ

測り方は pages3.py と同じ (関数もそのまま写した)。
日足は Binance 現物 (無ければ Binance USDⓈ-M 先物) の UTC 0 時区切り。最新の未確定の足は捨てる。
ボラは対数収益率の標準偏差 × √365、相関とベータは普通の騰落率で BTCUSDT (同じ場) と比べる。
funding は Hyperliquid `fundingHistory` (1 時間ごと) と Binance `GET /fapi/v1/fundingRate` の直近 90 日。
年率 = 期間の率の合計 ÷ 日数 × 365 (2026-12-12 の検証で、回数 × 間隔から出す式をこれに改めた。間隔が一定なら値は同じ)。

pages3.py から足したもの:
- Hyperliquid に perp が無い銘柄 (XAUT) は板と funding を飛ばし、その旨を出す。
- `extra()`: Bybit と OKX の現物・perp の 24h 出来高と最良気配、Bybit perp の funding (直近 90 日)。
  XAUT のように Hyperliquid に perp が無い銘柄の比較用。
- Hyperliquid 現物は、Unit 経由の名前 (UBNB など) と XAUT0 も拾う。
- PAXG との日次の相関 (XAUT 用)。
- `events()`: 本文で触れた出来事の日の騰落率 (Binance 現物の日足、UTC 0 時区切り)。
- `side()`: 本文の補助の数字 (DefiLlama・Tether の公開値・Snapshot・CoinGecko)。
- `stats_bybit()`: Binance の日足が 1 年に足りない銘柄 (XAUT) を、Bybit の日足で同じ計算にかける。
"""
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
HL = "https://api.hyperliquid.xyz/info"


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                time.sleep(10 * (i + 1))  # 他の担当も叩いているので長めに待つ
                continue
            raise


def ts(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def safe(name, fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] 取得失敗: {e}")


def daily(sym):
    # 現物と先物の長い方を使う (HYPE は Binance 現物の上場が新しく、先物の方が長い)
    best = (None, None)
    for base, src in (("https://data-api.binance.vision/api/v3/klines", "Binance 現物"),
                      ("https://fapi.binance.com/fapi/v1/klines", "Binance USDⓈ-M 先物")):
        try:
            d = get(f"{base}?symbol={sym}&interval=1d&limit=367")
            if d and (best[0] is None or len(d) > len(best[0]) + 30):
                best = (d[:-1], src)
        except urllib.error.HTTPError:
            continue
    return best


def stats(coin):
    sym = coin + "USDT"
    d, src = daily(sym)
    if not d:
        print(coin, "日足が取れない")
        return
    b = get("https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=367")[:-1]
    if src.endswith("先物"):
        b = get("https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1d&limit=367")[:-1]
    calc(coin, sym, d, b, src)


def calc(coin, sym, d, b, src):
    bm = {r[0]: float(r[4]) for r in b}
    d = [r for r in d if r[0] in bm]
    c = [float(r[4]) for r in d]
    cb = [bm[r[0]] for r in d]
    ra = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    rb = [cb[i] / cb[i - 1] - 1 for i in range(1, len(cb))]
    la = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
    print(f"== {coin} 日足 ({src} {sym}) {ts(d[0][0])[:10]} - {ts(d[-1][0])[:10]} ({len(d)} 本)")
    for n in (30, 90, 365):
        if len(la) < n:
            continue
        x = la[-n:]
        mu = sum(x) / n
        sd = (sum((v - mu) ** 2 for v in x) / (n - 1)) ** 0.5
        big = sum(1 for v in ra[-n:] if abs(v) > 0.05)
        ya, yb = ra[-n:], rb[-n:]
        ma, mb = sum(ya) / n, sum(yb) / n
        cov = sum((p - ma) * (q - mb) for p, q in zip(ya, yb))
        corr = cov / (sum((p - ma) ** 2 for p in ya) ** 0.5 * sum((q - mb) ** 2 for q in yb) ** 0.5)
        beta = cov / sum((q - mb) ** 2 for q in yb)
        print(f"  直近{n}日: 年率ボラ {sd * 365 ** 0.5:.1%}, 5%超の日 {big}, BTC との相関 {corr:.2f}, ベータ {beta:.2f}")
    hi = max(d, key=lambda r: float(r[2]))
    lo = min(d, key=lambda r: float(r[3]))
    print("  期間の高値", hi[2], ts(hi[0])[:10], "安値", lo[3], ts(lo[0])[:10], "最新終値", d[-1][4],
          f"期間の騰落率 {c[-1] / c[0] - 1:+.1%}")
    order = sorted(range(len(ra)), key=lambda i: ra[i])
    for i in order[:3] + order[::-1][:3]:
        print("  大きな日", ts(d[i + 1][0])[:10], f"{ra[i]:+.1%}", "BTC", f"{rb[i]:+.1%}")
    print("  直近30日の平均日次代金 (USDT)", round(sum(float(r[7]) for r in d[-30:]) / 30))
    # 曜日 (直近 90 日、平日と土日の出来高と絶対騰落率)
    wk, we = [], []
    for i in range(len(d) - 90, len(d)):
        wd = dt.datetime.fromtimestamp(d[i][0] / 1000, dt.timezone.utc).weekday()
        (we if wd >= 5 else wk).append((float(d[i][7]), abs(c[i] / c[i - 1] - 1)))
    for lab, g in (("平日", wk), ("土日", we)):
        print(f"  直近90日 {lab}: 平均代金 {sum(v for v, _ in g) / len(g):,.0f} 平均の絶対騰落 {sum(a for _, a in g) / len(g):.2%}")


def ticker(coin):
    sym = coin + "USDT"
    for base, lab in (("https://data-api.binance.vision/api/v3", "Binance 現物"), ("https://fapi.binance.com/fapi/v1", "Binance 先物")):
        try:
            t = get(f"{base}/ticker/24hr?symbol={sym}")
            bk = get(f"{base}/ticker/bookTicker?symbol={sym}")
            print(f"  {lab} {sym}: last {t['lastPrice']} vol {t['volume']} quoteVol {float(t['quoteVolume']):,.0f}"
                  f" bid {bk['bidPrice']} ask {bk['askPrice']}")
            ex = get(f"{base}/exchangeInfo" + (f"?symbol={sym}" if "api/v3" in base else ""))
            for s in ex["symbols"]:
                if s["symbol"] == sym:
                    f = {x["filterType"]: x for x in s["filters"]}
                    mn = f.get("NOTIONAL", f.get("MIN_NOTIONAL", {}))
                    print(f"    tick {f['PRICE_FILTER']['tickSize']} step {f['LOT_SIZE']['stepSize']}"
                          f" minNotional {mn.get('minNotional', mn.get('notional'))}")
        except urllib.error.HTTPError as e:
            print(f"  {lab} {sym}: 無し ({e.code})")
    try:
        p = get(f"https://api.exchange.coinbase.com/products/{coin}-USD")
        s = get(f"https://api.exchange.coinbase.com/products/{coin}-USD/stats")
        tk = get(f"https://api.exchange.coinbase.com/products/{coin}-USD/ticker")
        print(f"  Coinbase {coin}-USD: status {p['status']} quote_inc {p['quote_increment']} base_inc {p['base_increment']}"
              f" vol {s['volume']} last {s['last']} bid {tk['bid']} ask {tk['ask']}")
    except urllib.error.HTTPError as e:
        print(f"  Coinbase {coin}-USD: 無し ({e.code})")


def hl_ctx(coins):
    meta, ctx = get(HL, {"type": "metaAndAssetCtxs"})
    for a, c in zip(meta["universe"], ctx):
        if a["name"] in coins:
            HL_PERPS.add(a["name"])
            print("  HL perp", a, {k: c.get(k) for k in ("funding", "markPx", "oraclePx", "openInterest", "dayNtlVlm", "dayBaseVlm")})
    time.sleep(2)
    sm, sc = get(HL, {"type": "spotMetaAndAssetCtxs"})
    names = {t["index"]: t["name"] for t in sm["tokens"]}
    for u in sm["universe"]:
        base = names.get(u["tokens"][0])
        if base in HL_SPOT_NAMES and names.get(u["tokens"][1]) in ("USDC", "USDT0", "USDH"):
            c = sc[u["index"]]
            print("  HL spot", base, "/", names[u["tokens"][1]], u["name"], {k: c.get(k) for k in ("markPx", "dayNtlVlm")})


def hl_book(coin):
    l2 = get(HL, {"type": "l2Book", "coin": coin})
    bids, asks = l2["levels"]
    mid = (float(bids[0]["px"]) + float(asks[0]["px"])) / 2
    print(f"  HL {coin} 板 最良 {bids[0]['px']} / {asks[0]['px']} (幅 {(float(asks[0]['px']) - float(bids[0]['px'])) / mid * 1e4:.2f}bp)"
          f" 上位20段 買い {sum(float(x['px']) * float(x['sz']) for x in bids):,.0f} 売り {sum(float(x['px']) * float(x['sz']) for x in asks):,.0f} USD")


def summarize(lab, rows, end):
    """rows: [(時刻 ms, 率)]。窓は取得時刻 end から数えた日数で切る。
    年率 = 窓の中の率の合計 ÷ 日数 × 365 (間隔が途中で変わっても合う。coin_compare.py と同じ)。"""
    print(f"  {lab}: {len(rows)} 回")
    for days in (90, 30, 7):
        x = [r for t, r in rows if t >= end - days * 86400 * 1000]
        if not x:
            continue
        m = sum(x) / len(x)
        print(f"    直近{days}日: 平均 {m:.6%}/回 年率 {sum(x) / days * 365:.1%} マイナス {sum(1 for v in x if v < 0) / len(x):.0%}"
              f" 最大 {max(x):.5%} 最小 {min(x):.5%}")


def funding(coin):
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows = []
    s = start
    if coin not in HL_PERPS:
        print(f"  HL {coin} perp: 無し (metaAndAssetCtxs の universe に無い)")
        s = end
    while s < end:
        time.sleep(3)
        r = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": s})
        if not r:
            break
        rows += r
        s = r[-1]["time"] + 1
        if len(r) < 500:
            break
    if rows:
        fr = [float(x["fundingRate"]) for x in rows]
        print(f"  HL {coin} funding {ts(rows[0]['time'])} - {ts(rows[-1]['time'])} UTC")
        summarize("HL (1 時間ごと)", [(x["time"], float(x["fundingRate"])) for x in rows], end)
        print(f"    金利分ちょうど (0.00125%/時) の割合 {sum(1 for v in fr if abs(v - 0.0000125) < 1e-12) / len(fr):.0%}")
    try:
        sym = coin + "USDT"
        info = get("https://fapi.binance.com/fapi/v1/fundingInfo")
        iv = next((x for x in info if x["symbol"] == sym), None)
        print("  Binance fundingInfo", iv or "(既定: 8 時間ごと、上下限は既定)")
        # limit を 200 より大きくすると 403 が返る (この環境で確認) ので 200 件ずつ取る
        b, s = [], start
        while True:
            r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={s}&limit=200")
            b += r
            if len(r) < 200:
                break
            s = r[-1]["fundingTime"] + 1
            time.sleep(1)
        if b:
            times = [x["fundingTime"] for x in b]
            gaps = sorted({round((times[i] - times[i - 1]) / 3600000) for i in range(1, len(times))})
            step = 8 if not iv else iv["fundingIntervalHours"]
            print(f"  Binance {sym} funding {ts(b[0]['fundingTime'])} - {ts(b[-1]['fundingTime'])} UTC, 間隔 {gaps} 時間")
            summarize(f"Binance ({step} 時間ごと)", [(x["fundingTime"], float(x["fundingRate"])) for x in b], end)
    except urllib.error.HTTPError as e:
        print("  Binance funding 取得失敗", e.code)



HL_PERPS = set()
HL_SPOT_NAMES = set()


def extra(coin):
    """Bybit と OKX の現物・perp、Bybit perp の funding。"""
    sym = coin + "USDT"
    for cat in ("spot", "linear"):
        r = get(f"https://api.bybit.com/v5/market/tickers?category={cat}&symbol={sym}")
        for x in r.get("result", {}).get("list", []):
            print(f"  Bybit {cat} {sym}: last {x['lastPrice']} vol {x['volume24h']} turnover {float(x['turnover24h']):,.0f}"
                  f" bid {x.get('bid1Price')} ask {x.get('ask1Price')} OI {x.get('openInterest')} OI額 {x.get('openInterestValue')}")
        if not r.get("result", {}).get("list"):
            print(f"  Bybit {cat} {sym}: 無し ({r.get('retMsg')})")
        else:
            i = get(f"https://api.bybit.com/v5/market/instruments-info?category={cat}&symbol={sym}")["result"]["list"][0]
            print("    ", {k: i.get(k) for k in ("priceFilter", "lotSizeFilter", "fundingInterval", "upperFundingRate", "lowerFundingRate", "launchTime")})
    for inst in (f"{coin}-USDT", f"{coin}-USDT-SWAP"):
        r = get(f"https://www.okx.com/api/v5/market/ticker?instId={inst}")
        if r.get("data"):
            x = r["data"][0]
            print(f"  OKX {inst}: last {x['last']} vol24h {x['vol24h']} volCcy24h {x['volCcy24h']} bid {x['bidPx']} ask {x['askPx']}")
        else:
            print(f"  OKX {inst}: 無し ({r.get('msg')})")
    # Bybit perp の funding 直近 90 日 (新しい順に 200 件ずつ返る)
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows, e = [], end
    while True:
        r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={start}&endTime={e}&limit=200")
        lst = r.get("result", {}).get("list", [])
        if not lst:
            break
        rows += lst
        e = int(lst[-1]["fundingRateTimestamp"]) - 1
        if len(lst) < 200:
            break
        time.sleep(1)
    if rows:
        rows.sort(key=lambda x: int(x["fundingRateTimestamp"]))
        t = [int(x["fundingRateTimestamp"]) for x in rows]
        gaps = sorted({round((t[i] - t[i - 1]) / 3600000) for i in range(1, len(t))})
        print(f"  Bybit {sym} funding {ts(t[0])} - {ts(t[-1])} UTC, 間隔 {gaps} 時間")
        summarize(f"Bybit ({gaps[-1] if len(gaps) == 1 else gaps} 時間ごと)", [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in rows], end)


def stats_bybit(coin, cat="linear"):
    """Binance の日足が 1 年に足りない銘柄 (XAUT) 用。Bybit の日足 (UTC 0 時区切り) で同じ計算をする。
    Bybit は新しい順に [開始, 始値, 高値, 安値, 終値, 数量, 代金] を返すので、Binance と同じ並びに直す。"""
    def k(sym):
        r = get(f"https://api.bybit.com/v5/market/kline?category={cat}&symbol={sym}&interval=D&limit=367")["result"]["list"]
        r = sorted(r, key=lambda x: int(x[0]))[:-1]
        return [[int(x[0]), x[1], x[2], x[3], x[4], x[5], 0, x[6]] for x in r]
    calc(coin, coin + "USDT", k(coin + "USDT"), k("BTCUSDT"), f"Bybit {cat}")


def vs_paxg(coin):
    """同じ場 (Binance 現物) の PAXGUSDT との日次の騰落率の相関と、終値の比。"""
    a, src = daily(coin + "USDT")
    p = get("https://data-api.binance.vision/api/v3/klines?symbol=PAXGUSDT&interval=1d&limit=367")[:-1]
    if src.endswith("先物"):
        p = get("https://fapi.binance.com/fapi/v1/klines?symbol=PAXGUSDT&interval=1d&limit=367")[:-1]
    pm = {r[0]: float(r[4]) for r in p}
    a = [r for r in a if r[0] in pm]
    ca, cp = [float(r[4]) for r in a], [pm[r[0]] for r in a]
    ra = [ca[i] / ca[i - 1] - 1 for i in range(1, len(ca))]
    rp = [cp[i] / cp[i - 1] - 1 for i in range(1, len(cp))]
    for n in (30, 90, 365):
        if len(ra) < n:
            continue
        x, y = ra[-n:], rp[-n:]
        mx, my = sum(x) / n, sum(y) / n
        cov = sum((u - mx) * (v - my) for u, v in zip(x, y))
        corr = cov / (sum((u - mx) ** 2 for u in x) ** 0.5 * sum((v - my) ** 2 for v in y) ** 0.5)
        ratio = [u / v - 1 for u, v in zip(ca[-n:], cp[-n:])]
        print(f"  {coin} と PAXG ({src}) 直近{n}日: 騰落率の相関 {corr:.3f}, 終値の比 ({coin}/PAXG - 1) 平均 {sum(ratio) / n:+.2%}"
              f" 最小 {min(ratio):+.2%} 最大 {max(ratio):+.2%}")


EVENTS = {  # ページの本文で触れた日。日足終値どうしの騰落率と、その日の安値 (前日終値比) を出す
    "BNB": ["2023-06-05", "2023-11-21", "2025-05-29", "2025-10-10", "2026-10-29", "2026-10-30", "2026-05-30"],
    "SUI": ["2025-10-10", "2026-01-14", "2026-05-28", "2026-05-29", "2026-05-10", "2026-09-25"],
    "ENA": ["2025-10-10", "2025-10-11", "2026-08-27", "2026-12-08", "2026-10-29"],
    "AAVE": ["2025-10-10", "2026-04-18", "2026-04-19", "2026-06-26", "2026-06-27"],
}


def events(coin):
    for day in EVENTS.get(coin, []):
        st = int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000) - 86400000
        out = []
        for sym in (coin + "USDT", "BTCUSDT"):
            r = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={st}&limit=2")
            if len(r) == 2 and ts(r[1][0])[:10] == day:
                pc = float(r[0][4])
                out.append(f"{sym} 終値 {r[1][4]} ({float(r[1][4]) / pc - 1:+.1%}) 安値 {float(r[1][3]) / pc - 1:+.1%}")
        print("  出来事の日", day, " / ".join(out))


def side(coins):
    """本文の補助の数字: DefiLlama (チェーンの預かり額・DEX の出来高・USDe の流通・Aave の収益)、
    Tether の公開値 (XAUt の発行量)、Snapshot (Ethena の投票結果)、CoinGecko (流通量)。どれも鍵なし。"""
    if "SUI" in coins:
        p = get("https://api.llama.fi/protocols")
        sui = sorted(((x.get("chainTvls", {}).get("Sui", 0), x["name"], x.get("category")) for x in p
                      if "Sui" in (x.get("chains") or [])), reverse=True)
        print("  DefiLlama Sui の預かり額 上位:", [(n, c, round(t)) for t, n, c in sui[:12]])
        print("  DefiLlama チェーンの預かり額:", [(c["name"], round(c["tvl"])) for c in get("https://api.llama.fi/v2/chains")
                                              if c["name"] in ("Sui", "BSC", "Ethereum", "Solana")])
        r = get("https://api.llama.fi/overview/dexs/Sui?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true")
        top = sorted(r["protocols"], key=lambda x: -(x.get("total30d") or 0))[:6]
        print("  DefiLlama Sui の DEX 出来高 30 日:", round(r.get("total30d") or 0), [(x["name"], round(x.get("total30d") or 0)) for x in top])
    if "ENA" in coins:
        r = get("https://stablecoins.llama.fi/stablecoins?includePrices=true")
        print("  DefiLlama USDe の流通:", [a["circulating"] for a in r["peggedAssets"] if a["symbol"] == "USDe"])
        q = {"query": '{proposal(id:"0xcb6b9ed95bf0c64b6101ff7d3a770af86e07701d8419b541cf91a6894022f2a3")'
                      "{title state start end choices scores votes quorum}}"}
        pr = get("https://hub.snapshot.org/graphql", q)["data"]["proposal"]
        print("  Snapshot ENA Fee Switch:", pr, "開始", ts(pr["start"] * 1000), "終了", ts(pr["end"] * 1000))
    if "AAVE" in coins:
        r = get("https://api.llama.fi/summary/fees/aave?dataType=dailyRevenue")
        print("  DefiLlama Aave の収益 (24h / 7d / 30d, USD):", r.get("total24h"), r.get("total7d"), r.get("total30d"))
    if "XAUT" in coins:
        x = get("https://app.tether.to/transparency.json")
        x = x.get("data", x)["xaut"]
        print("  Tether 公開値 XAUt:", {k: v for k, v in x.items() if k.startswith("totaltokens") and float(v or 0) > 0},
              "total_assets", x.get("total_assets"), "時刻", ts(x["id"] * 1000))
    ids = {"BNB": "binancecoin", "SUI": "sui", "ENA": "ethena", "AAVE": "aave", "XAUT": "tether-gold", "PAXG": "pax-gold"}
    want = [c for c in list(coins) + ["PAXG"] if c in ids]
    r = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(ids[c] for c in want))
    for x in r:
        print(f"  CoinGecko {x['symbol'].upper()}: 流通 {x['circulating_supply']:,.0f} 総量 {x['total_supply']:,.0f}"
              f" 上限 {x['max_supply']} 時価総額 {x['market_cap']:,.0f} USD")




COINS = [c.upper() for c in sys.argv[1:]] or ["BNB", "SUI", "ENA", "AAVE", "XAUT"]
HL_SPOT_NAMES.update(COINS)
HL_SPOT_NAMES.update("U" + c for c in COINS)
HL_SPOT_NAMES.add("XAUT0")
print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
safe("hl_ctx", hl_ctx, COINS)
for coin in COINS:
    print(f"\n######## {coin}")
    safe(coin + " stats", stats, coin)
    safe(coin + " ticker", ticker, coin)
    time.sleep(2)
    if coin in HL_PERPS:
        safe(coin + " book", hl_book, coin)
    safe(coin + " funding", funding, coin)
    safe(coin + " extra", extra, coin)
    safe(coin + " events", events, coin)
    if coin == "XAUT":
        safe(coin + " stats (Bybit perp)", stats_bybit, coin, "linear")
        safe(coin + " stats (Bybit 現物)", stats_bybit, coin, "spot")
        safe(coin + " vs PAXG", vs_paxg, coin)
print("\n######## 補助の数字")
safe("side", side, COINS)
