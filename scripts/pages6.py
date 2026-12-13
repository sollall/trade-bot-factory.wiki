"""UNI・ARB・PEPE・WLD・TRUMP の通貨ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

python3 -I scripts/pages6.py              # 5 通貨すべて
python3 -I scripts/pages6.py PEPE TRUMP   # 指定した通貨だけ

測り方は pages4.py と同じ (関数もそのまま写した。japan() は pages5.py から)。
日足は Binance 現物 (無ければ Binance USDⓈ-M 先物) の UTC 0 時区切り。最新の未確定の足は捨てる。
ボラは対数収益率の標準偏差 × √365、相関とベータは普通の騰落率で BTCUSDT (同じ場) と比べる。
funding は Hyperliquid `fundingHistory` (1 時間ごと) と Binance `GET /fapi/v1/fundingRate` の直近 90 日。
年率は「期間の合計 ÷ 日数 × 365」。期間は取得時刻から数えた時刻で切る (2026-12-12 の検証で改めた。値は変わらない)。

pages4.py から変えたもの:
- 場ごとに銘柄名と単位が違うものを `FUT` と `HLN` で引く。PEPE は Binance 先物・Bybit 先物が
  `1000PEPEUSDT` (1,000 枚で 1 単位)、Hyperliquid が `kPEPE` (1,000 枚で 1 単位)、現物は `PEPEUSDT` (1 枚単位)。
- Binance 先物の建玉 (`/fapi/v1/openInterest`) を足した。OKX の perp は 1 枚の大きさ (`ctVal`) も出す。
- XAUT 用の stats_bybit・vs_paxg は外した。
- `side()` を差し替え: CoinGecko (流通量・総量)、DefiLlama (Uniswap の手数料と保有者への還元、Arbitrum の預かり額)。
- `japan()`: 国内 5 社の公開 API に円建ての組があるか (pages5.py と同じ)。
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
FUT = {"PEPE": "1000PEPE"}  # Binance 先物・Bybit 先物の銘柄名 (1,000 枚単位)
HLN = {"PEPE": "kPEPE"}     # Hyperliquid perp の名前 (1,000 枚単位)


def fut(coin):
    return FUT.get(coin, coin) + "USDT"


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
        big10 = sum(1 for v in ra[-n:] if abs(v) > 0.10)
        ya, yb = ra[-n:], rb[-n:]
        ma, mb = sum(ya) / n, sum(yb) / n
        cov = sum((p - ma) * (q - mb) for p, q in zip(ya, yb))
        corr = cov / (sum((p - ma) ** 2 for p in ya) ** 0.5 * sum((q - mb) ** 2 for q in yb) ** 0.5)
        beta = cov / sum((q - mb) ** 2 for q in yb)
        print(f"  直近{n}日: 年率ボラ {sd * 365 ** 0.5:.1%}, 5%超の日 {big} (10%超 {big10}), BTC との相関 {corr:.2f}, ベータ {beta:.2f}")
    hi = max(d, key=lambda r: float(r[2]))
    lo = min(d, key=lambda r: float(r[3]))
    print("  期間の高値", hi[2], ts(hi[0])[:10], "安値", lo[3], ts(lo[0])[:10], "最新終値", d[-1][4],
          f"期間の騰落率 {c[-1] / c[0] - 1:+.1%}")
    peak, mdd = c[0], 0.0
    for v in c:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    print(f"  期間の最大下落 (終値、それまでの最高値から) {mdd:.1%}")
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
    for base, lab, sym in (("https://data-api.binance.vision/api/v3", "Binance 現物", coin + "USDT"),
                           ("https://fapi.binance.com/fapi/v1", "Binance 先物", fut(coin))):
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
            if "fapi" in base:
                oi = get(f"{base}/openInterest?symbol={sym}")
                print(f"    建玉 {oi['openInterest']} ({sym} の単位) 約 {float(oi['openInterest']) * float(t['lastPrice']):,.0f} USDT")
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
    """rows = [(時刻 ms, 率)]。期間は時刻で切る (間隔が途中で変わっても窓がずれない)。
    年率 = 期間の合計 ÷ 日数 × 365 (この wiki の決まり)。"""
    print(f"  {lab}: {len(rows)} 回")
    for days in (90, 30, 7):
        x = [r for t, r in rows if t > end - days * 86400000]
        if not x:
            continue
        m = sum(x) / len(x)
        print(f"    直近{days}日: 平均 {m:.6%}/回 年率 {sum(x) / days * 365:.1%} マイナス {sum(1 for v in x if v < 0) / len(x):.0%}"
              f" 最大 {max(x):.5%} 最小 {min(x):.5%}")


def funding(coin):
    bsym = fut(coin)
    coin = HLN.get(coin, coin)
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
        sym = bsym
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
    for cat in ("spot", "linear"):
        sym = coin + "USDT" if cat == "spot" else fut(coin)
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
            if inst.endswith("SWAP"):
                i = get(f"https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={inst}")["data"][0]
                print("    ", {k: i.get(k) for k in ("ctVal", "ctValCcy", "tickSz", "lotSz", "minSz")})
        else:
            print(f"  OKX {inst}: 無し ({r.get('msg')})")
    # Bybit perp の funding 直近 90 日 (新しい順に 200 件ずつ返る)
    sym = fut(coin)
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
        summarize(f"Bybit ({gaps[-1] if len(gaps) == 1 else gaps} 時間ごと)",
                  [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in rows], end)


EVENTS = {  # ページの本文で触れた日。日足終値どうしの騰落率と、その日の安値 (前日終値比) を出す
    "UNI": ["2025-10-10", "2025-11-10", "2025-11-11", "2025-12-26", "2025-12-28", "2026-07-27", "2026-09-23", "2026-12-04"],
    "ARB": ["2025-10-10", "2026-09-05", "2026-09-23", "2026-09-24", "2026-11-16", "2026-12-04"],
    "PEPE": ["2025-10-10", "2026-11-11", "2026-12-04"],
    "WLD": ["2025-10-10", "2026-06-03", "2026-06-15", "2026-07-24", "2026-12-04"],
    "TRUMP": ["2025-01-20", "2025-04-23", "2025-10-10", "2026-01-18", "2026-11-04", "2026-11-23", "2026-12-04"],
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
    """本文の補助の数字。どれも鍵なし。"""
    if "UNI" in coins:
        for dtype in ("dailyFees", "dailyRevenue", "dailyHoldersRevenue"):
            try:
                r = get(f"https://api.llama.fi/summary/fees/uniswap?dataType={dtype}")
                print(f"  DefiLlama Uniswap {dtype} (24h / 7d / 30d, USD):", r.get("total24h"), r.get("total7d"), r.get("total30d"))
            except Exception as e:  # noqa: BLE001
                print(f"  DefiLlama Uniswap {dtype}: 取得失敗 {e}")
    if "ARB" in coins:
        print("  DefiLlama チェーンの預かり額:", [(c["name"], round(c["tvl"])) for c in get("https://api.llama.fi/v2/chains")
                                              if c["name"] in ("Arbitrum", "Base", "Unichain", "Ethereum")])
    ids = {"UNI": "uniswap", "ARB": "arbitrum", "PEPE": "pepe", "WLD": "worldcoin-wld", "TRUMP": "official-trump"}
    want = [c for c in coins if c in ids]
    r = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(ids[c] for c in want))
    for x in r:
        print(f"  CoinGecko {x['symbol'].upper()}: 流通 {x['circulating_supply']:,.0f} 総量 {x['total_supply'] or 0:,.0f}"
              f" 上限 {x['max_supply']} 時価総額 {x['market_cap']:,.0f} USD 価格 {x['current_price']}"
              f" 最高値 {x['ath']} ({x['ath_date'][:10]})")


def rpc(url, method, params):
    return get(url, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})["result"]


ERC20 = {  # (RPC, コントラクト, 小数の桁)。totalSupply と 0x…dEaD の残高 (burn 済み) を読む
    "UNI": ("https://ethereum-rpc.publicnode.com", "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984", 18),
    "ARB": ("https://arb1.arbitrum.io/rpc", "0x912CE59144191C1204E64559FE8253a0e49E6548", 18),
    "PEPE": ("https://ethereum-rpc.publicnode.com", "0x6982508145454Ce325dDbE47a25d4ec3d2311933", 18),
    "WLD": ("https://ethereum-rpc.publicnode.com", "0x163f8C2467924be0ae7B5347228CABF260318753", 18),
}
SPL = {"TRUMP": "6p6xgHyF7AeE6TZkSmFsko444wqoP15icUSqi2jfGiPN"}  # Solana のトークン (mint)


def onchain(coins):
    """チェーン上の発行量 (公開 RPC、鍵なし)。"""
    dead = "000000000000000000000000000000000000000000000000000000000000dead"
    for c in coins:
        if c in ERC20:
            url, addr, dec = ERC20[c]
            tot = int(rpc(url, "eth_call", [{"to": addr, "data": "0x18160ddd"}, "latest"]), 16) / 10 ** dec
            bd = int(rpc(url, "eth_call", [{"to": addr, "data": "0x70a08231" + dead}, "latest"]), 16) / 10 ** dec
            print(f"  {c} totalSupply {tot:,.0f} / 0x…dEaD の残高 {bd:,.0f} ({url.split('/')[2]})")
        if c in SPL:
            url = "https://api.mainnet-beta.solana.com"
            sup = rpc(url, "getTokenSupply", [SPL[c]])["value"]
            tot = float(sup["uiAmountString"])
            print(f"  {c} Solana getTokenSupply {tot:,.0f}")
            time.sleep(2)
            try:  # 公開 RPC ではこの呼び出しが 429 になることが多い (2026-12-12 に確認)
                top = get(url, {"jsonrpc": "2.0", "id": 1, "method": "getTokenLargestAccounts", "params": [SPL[c]]}, tries=1)["result"]["value"]
            except Exception as e:  # noqa: BLE001
                print(f"    大口の口座: 取得失敗 ({e})")
                continue
            amt = [float(x["uiAmountString"]) for x in top]
            print(f"    上位 {len(amt)} 口座の合計 {sum(amt):,.0f} ({sum(amt) / tot:.1%})、上位 5:",
                  [f"{x['address'][:6]}… {float(x['uiAmountString']) / tot:.1%}" for x in top[:5]])


def japan(coins):
    """国内の取引所の公開 API に、その銘柄の円建ての組 (取引所形式) があるか (coin_compare.py と同じ)。"""
    src = (
        ("bitFlyer", "https://api.bitflyer.com/v1/markets",
         lambda r: [m["product_code"].split("_")[0] for m in r if m["product_code"].endswith("_JPY")]),
        ("bitbank", "https://api.bitbank.cc/v1/spot/pairs",
         lambda r: [p["base_asset"] for p in r["data"]["pairs"] if p["quote_asset"] == "jpy"]),
        ("GMOコイン", "https://api.coin.z.com/public/v1/symbols",  # 土曜の朝 (日本時間) は定期メンテナンスで取れない
         lambda r: [s["symbol"].split("_")[0] for s in r["data"]]),
        ("Coincheck", "https://coincheck.com/api/exchange_status",
         lambda r: [s["pair"].split("_")[0] for s in r["exchange_status"] if s["pair"].endswith("_jpy")]),
        ("BitTrade", "https://api-cloud.bittrade.co.jp/v1/common/symbols",
         lambda r: [s["base-currency"] for s in r["data"] if s["quote-currency"] == "jpy" and s.get("state") == "online"]),
    )
    for ex, url, pick in src:
        try:
            have = {n.upper() for n in pick(get(url, tries=2))}
            print(f"  {ex}: " + ", ".join(f"{c} {'あり' if c in have else 'なし'}" for c in coins))
        except Exception as e:  # noqa: BLE001
            print(f"  {ex}: 取得失敗 ({type(e).__name__}: {str(e)[:60]})")




COINS = [c.upper() for c in sys.argv[1:]] or ["UNI", "ARB", "PEPE", "WLD", "TRUMP"]
HL_SPOT_NAMES.update(COINS)
HL_SPOT_NAMES.update("U" + c for c in COINS)
print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
safe("hl_ctx", hl_ctx, [HLN.get(c, c) for c in COINS])
for coin in COINS:
    print(f"\n######## {coin}")
    safe(coin + " stats", stats, coin)
    safe(coin + " ticker", ticker, coin)
    time.sleep(2)
    if HLN.get(coin, coin) in HL_PERPS:
        safe(coin + " book", hl_book, HLN.get(coin, coin))
    safe(coin + " funding", funding, coin)
    safe(coin + " extra", extra, coin)
    safe(coin + " events", events, coin)
print("\n######## 補助の数字")
safe("side", side, COINS)
print("\n######## チェーン上の発行量")
safe("onchain", onchain, COINS)
print("\n######## 国内 (円建ての組)")
safe("japan", japan, COINS)
