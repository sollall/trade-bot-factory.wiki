"""CRV と USDe (sUSDe) の通貨ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

python3 -I scripts/pages9.py              # CRV と USDe の両方
python3 -I scripts/pages9.py CRV          # CRV だけ
python3 -I scripts/pages9.py USDE         # USDe だけ

CRV の測り方は pages4.py・pages5.py・pages7.py と同じ (関数もそのまま写した)。
日足は Binance 現物 (無ければ Binance USDⓈ-M 先物) の UTC 0 時区切り。最新の未確定の足は捨てる。
ボラは対数収益率の標準偏差 × √365、相関とベータは普通の騰落率で BTCUSDT (同じ場) と比べる。
funding は Hyperliquid `fundingHistory` (1 時間ごと) と Binance `GET /fapi/v1/fundingRate` の直近 90 日。
年率 = 期間の率の合計 ÷ 日数 × 365。

pages7.py から変えたもの:
- `EVENTS` を CRV の出来事の日に差し替え (2023-07 の Vyper の事故、2024-06 の創業者の清算、2025-10-10 など)。
- `side()` を差し替え: CRV のコントラクト (発行の速さ `rate()`・次に減る日)、veCRV のコントラクト (ロックされた CRV)、
  Curve の公開 API (週ごとの手数料の配分、crvUSD の発行量、流通量)、DefiLlama (預かり額・手数料)、CoinGecko (流通量)。
- `year_by_year()`: 出来事のあった年のボラを見るための、暦年ごとの同じ計算 (Binance 現物の日足を 1,000 本ずつ取る)。
- PUMP・ALGO・STRK・BCH・XAUT 用の関数 (`rally`・`pump_supply`・`stats_bybit`・`vs_paxg`・`--addon`) は外した。
- `usde()` を足した: USDe はドル連動なので、ボラや BTC との連動ではなく「1 ドル (USDT) からのずれ」を測る。
  測り方は stablecoin_compare.py と同じ (ずれ = 値段 ÷ 基準 − 1、基準は建ての通貨、過去のずれは 1 分足で
  「最も離れた値・1% を超えた最初の足・終値が 1% 内に戻った最初の足」)。ほかに、発行量 (DefiLlama と Ethena の公開 API)、
  裏付けの内訳と準備の積み立て (Ethena の公開 API)、sUSDe の利回り (Ethena の公開 API、DefiLlama、コントラクトの
  `convertToAssets()` の増え方)、Curve のプールの残高 (Curve の公開 API)、perp の有無、裏付けの側 (BTC・ETH・SOL) の
  Binance の funding。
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
    年率 = 窓の中の率の合計 ÷ 日数 × 365 (間隔が途中で変わっても合う。pages4.py・coin_compare.py と同じ)。"""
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
        if cat == "linear":
            sym = BYBIT_PERP.get(coin, sym)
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


BYBIT_PERP = {}


def oi(coin):
    """Binance 先物の建玉 (枚数と、その時点の最終値で換算したドル)。"""
    sym = coin + "USDT"
    o = get(f"https://fapi.binance.com/fapi/v1/openInterest?symbol={sym}")
    px = float(get(f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={sym}")["price"])
    print(f"  Binance 先物 {sym} 建玉 {float(o['openInterest']):,.0f} 枚 = 約 {float(o['openInterest']) * px:,.0f} USDT ({ts(o['time'])} UTC)")


EVENTS = {}  # 下で差し替える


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
            have = {{"BCC": "BCH"}.get(n.upper(), n.upper()) for n in pick(get(url, tries=2))}  # bitbank は BCH を BCC と書く
            print(f"  {ex}: " + ", ".join(f"{c} {'あり' if c in have else 'なし'}" for c in coins))
        except Exception as e:  # noqa: BLE001
            print(f"  {ex}: 取得失敗 ({type(e).__name__}: {str(e)[:60]})")




# ==== ここから下は pages9.py で足した分 ====
import statistics as st

EVENTS = {  # ページの本文で触れた日。日足終値どうしの騰落率と、その日の安値 (前日終値比) を出す
    "CRV": ["2023-07-30", "2023-07-31", "2023-08-01", "2024-04-13", "2024-06-12", "2024-06-13", "2024-06-14",
            "2024-12-19", "2024-12-20", "2025-10-10", "2025-10-11", "2026-11-10", "2026-12-03", "2026-12-04"],
}

# ---------- keccak-256 (関数セレクタ用。wrapped_compare.py と同じ。標準ライブラリの sha3 は別物) ----------
_RC = [0x1, 0x8082, 0x800000000000808A, 0x8000000080008000, 0x808B, 0x80000001, 0x8000000080008081,
       0x8000000000008009, 0x8A, 0x88, 0x80008009, 0x8000000A, 0x8000808B, 0x800000000000008B,
       0x8000000000008089, 0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x800A,
       0x800000008000000A, 0x8000000080008081, 0x8000000000008080, 0x80000001, 0x8000000080008008]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1


def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & _M if n else x


def keccak(b):
    b = bytearray(b) + b"\x01"
    while len(b) % 136:
        b += b"\x00"
    b[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for off in range(0, len(b), 136):
        for i in range(17):
            A[i % 5][i // 5] ^= int.from_bytes(b[off + 8 * i:off + 8 * i + 8], "little")
        for rc in _RC:
            C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
            D = [C[(x - 1) % 5] ^ _rol(C[(x + 1) % 5], 1) for x in range(5)]
            A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
            B = [[0] * 5 for _ in range(5)]
            for x in range(5):
                for y in range(5):
                    B[y][(2 * x + 3 * y) % 5] = _rol(A[x][y], _ROT[x][y])
            A = [[B[x][y] ^ ((~B[(x + 1) % 5][y]) & B[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
            A[0][0] ^= rc
    return b"".join(A[i % 5][i // 5].to_bytes(8, "little") for i in range(4))


assert keccak(b"totalSupply()")[:4].hex() == "18160ddd"
ETH_RPC = "https://gateway.tenderly.co/public/mainnet"  # 公開のゲートウェイ (鍵なし)


def call(to, sig, arg="", block="latest"):
    r = get(ETH_RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                      "params": [{"to": to, "data": "0x" + keccak(sig.encode())[:4].hex() + arg}, block]})
    if "result" not in r or r["result"] in ("0x", None):
        raise RuntimeError(str(r)[:160])
    return int(r["result"], 16)


def day(sec):
    return dt.datetime.fromtimestamp(sec, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


# ---------- CRV ----------
CRV = "0xD533a949740bb3306d119CC777fa900bA034cd52"
VECRV = "0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2"


def side(coins):
    """CRV の本文の補助の数字。どれも鍵なし。"""
    # 発行の速さ (コントラクトを直接読む)。rate() は 1 秒あたりの枚数 (1e18 倍)。1 年ごとに 2^(1/4) で割る
    rate = call(CRV, "rate()") / 1e18
    start = call(CRV, "start_epoch_time()")
    total = call(CRV, "totalSupply()") / 1e18
    print(f"  CRV rate(): {rate:.6f} 枚/秒 = 1 日 {rate * 86400:,.0f} 枚 = 1 年 {rate * 86400 * 365:,.0f} 枚")
    print(f"  いまの発行の年の開始 {day(start)} UTC、次に減る日 {day(start + 365 * 86400)} UTC、"
          f"次の年の発行 {rate * 86400 * 365 / 2 ** 0.25:,.0f} 枚 (÷ 2^(1/4) = {1 - 1 / 2 ** 0.25:.2%} 減)")
    print(f"  CRV totalSupply(): {total:,.0f} (上限 3,030,300,000 の {total / 3.0303e9:.1%})、"
          f"1 年の発行 ÷ totalSupply = {rate * 86400 * 365 / total:.2%}")
    locked = call(VECRV, "supply()") / 1e18
    ve = call(VECRV, "totalSupply()") / 1e18
    print(f"  veCRV supply() (ロックされた CRV): {locked:,.0f} = totalSupply の {locked / total:.1%}、"
          f"veCRV の合計 {ve:,.0f} (平均の残りロック {ve / locked * 4:.2f} 年)")
    for path, key in (("getCrvCircSupply", "crvCirculatingSupply"), ("getCrvusdTotalSupply", "crvusdTotalSupply")):
        r = get(f"https://api.curve.finance/v1/{path}")["data"]
        print(f"  Curve API {path}: {float(r[key]):,.0f}")
    w = get("https://api.curve.finance/v1/getWeeklyFees")["data"]["weeklyFeesTable"]
    print("  Curve API getWeeklyFees (veCRV への週ごとの配分、ドル。新しい順):",
          [(x["date"][4:], round(x["rawFees"])) for x in w[:16]])
    done = [x["rawFees"] for x in w[1:]]  # 先頭は進行中の週
    print(f"    直近 4 週 (進行中を除く) の合計 {sum(done[:4]):,.0f}、13 週 {sum(done[:13]):,.0f}、52 週 {sum(done[:52]):,.0f}"
          f"、全期間 {sum(done):,.0f} ({len(done)} 週)")
    print(f"    52 週の配分 ÷ ロックされた CRV = 1 枚あたり {sum(done[:52]) / locked:.5f} ドル/年")
    for slug in ("curve-dex", "crvusd", "curve-llamalend"):
        try:
            print(f"  DefiLlama tvl {slug}: {get('https://api.llama.fi/tvl/' + slug):,.0f} USD")
        except Exception as e:  # noqa: BLE001
            print(f"  DefiLlama tvl {slug}: 取得失敗 {e}")
    for dtp in ("dailyFees", "dailyRevenue", "dailyHoldersRevenue"):
        try:
            r = get(f"https://api.llama.fi/summary/fees/curve-finance?dataType={dtp}")
            print(f"  DefiLlama curve-finance {dtp}: 24h {r.get('total24h')} 7d {r.get('total7d')} 30d {r.get('total30d')}"
                  f" 累計 {r.get('totalAllTime')}")
        except Exception as e:  # noqa: BLE001
            print(f"  DefiLlama curve-finance {dtp}: 取得失敗 {e}")
    j = get("https://stablecoins.llama.fi/stablecoin/110")
    pts = [(int(x["date"]), (x.get("circulating") or x.get("totalCirculating") or {}).get("peggedUSD", 0)) for x in j["tokens"]]
    hi = max(pts, key=lambda x: x[1])
    print(f"  DefiLlama crvUSD の発行量: いま {pts[-1][1]:,.0f} ({day(pts[-1][0])[:10]})、最大 {hi[1]:,.0f} ({day(hi[0])[:10]})")
    r = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=curve-dao-token,crvusd")
    for x in r:
        print(f"  CoinGecko {x['symbol'].upper()}: 価格 {x['current_price']} 流通 {x['circulating_supply']:,.0f} 総量 {x['total_supply'] or 0:,.0f}"
              f" 上限 {x['max_supply']} 時価総額 {x['market_cap']:,.0f} USD ATH {x.get('ath')} ({x.get('ath_date')})")


def klines_all(sym, start_ms):
    out, t = [], start_ms
    while True:
        k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={t}&limit=1000")
        out += k
        if len(k) < 1000:
            return out[:-1]  # 最新の未確定の足は捨てる
        t = k[-1][0] + 86400000
        time.sleep(1)


def year_by_year(coin):
    """暦年ごとに、同じ計算 (ボラ = 対数収益率の標準偏差 × √365、相関とベータは普通の騰落率)。"""
    s0 = int(dt.datetime(2020, 8, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    d, b = klines_all(coin + "USDT", s0), klines_all("BTCUSDT", s0)
    bm = {r[0]: float(r[4]) for r in b}
    d = [r for r in d if r[0] in bm]
    print(f"  {coin}USDT の日足 {ts(d[0][0])[:10]} - {ts(d[-1][0])[:10]} ({len(d)} 本)")
    hi = max(d, key=lambda r: float(r[2]))
    lo = min(d, key=lambda r: float(r[3]))
    print(f"  全期間の高値 {hi[2]} ({ts(hi[0])[:10]})、安値 {lo[3]} ({ts(lo[0])[:10]})")
    years = sorted({ts(r[0])[:4] for r in d})
    for y in years:
        idx = [i for i in range(1, len(d)) if ts(d[i][0])[:4] == y]
        c = [(float(d[i][4]), float(d[i - 1][4]), bm[d[i][0]], bm[d[i - 1][0]]) for i in idx]
        la = [math.log(p / q) for p, q, _, _ in c]
        ra = [p / q - 1 for p, q, _, _ in c]
        rb = [p / q - 1 for _, _, p, q in c]
        n = len(la)
        mu = sum(la) / n
        sd = (sum((v - mu) ** 2 for v in la) / (n - 1)) ** 0.5
        ma, mb = sum(ra) / n, sum(rb) / n
        cov = sum((p - ma) * (q - mb) for p, q in zip(ra, rb))
        corr = cov / (sum((p - ma) ** 2 for p in ra) ** 0.5 * sum((q - mb) ** 2 for q in rb) ** 0.5)
        beta = cov / sum((q - mb) ** 2 for q in rb)
        print(f"  {y}: {n} 日 年率ボラ {sd * 365 ** 0.5:.1%} 5%超の日 {sum(1 for v in ra if abs(v) > 0.05)} 相関 {corr:.2f} ベータ {beta:.2f}"
              f" 年の騰落率 {c[-1][0] / c[0][1] - 1:+.1%} (BTC {c[-1][2] / c[0][3] - 1:+.1%})")


def window(coin, d0, d1):
    """出来事の前後の終値の騰落率 (d0 の前日の終値 → d1 の終値) と、その間の最安値。"""
    s = int(dt.datetime.strptime(d0, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000) - 86400000
    e = int(dt.datetime.strptime(d1, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
    out = []
    for sym in (coin + "USDT", "BTCUSDT"):
        k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={s}&endTime={e}&limit=60")
        pc = float(k[0][4])
        lo = min(k[1:], key=lambda r: float(r[3]))
        out.append(f"{sym} {pc} → {k[-1][4]} ({float(k[-1][4]) / pc - 1:+.1%}) 最安値 {lo[3]} ({ts(lo[0])[:10]}, {float(lo[3]) / pc - 1:+.1%})")
    print(f"  期間 {d0}〜{d1} (前日の終値から):", " / ".join(out))


# ---------- USDe ----------
USDE = "0x4c9EDD5852cd905f086C759E8383e09bff1E68B3"
SUSDE = "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497"


def bn(sym, start, end, interval="1h"):
    """stablecoin_compare.py の binance() と同じ。(開始時刻 秒, 高値, 安値, 終値, 代金)"""
    out, t = [], start * 1000
    step = {"1m": 60, "1h": 3600, "1d": 86400}[interval]
    while t < end * 1000:
        k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={interval}&startTime={t}&endTime={end * 1000 - 1}&limit=1000")
        if not k:
            break
        out += [(r[0] // 1000, float(r[2]), float(r[3]), float(r[4]), float(r[7])) for r in k]
        t = k[-1][0] + step * 1000
    return out


def bybit_k(sym, start, end, interval="1"):
    """Bybit 現物の足 (新しい順に 1,000 本ずつ返る)。"""
    out, e = [], end * 1000
    while e > start * 1000:
        r = get(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={sym}&interval={interval}&start={start * 1000}&end={e}&limit=1000")
        lst = r.get("result", {}).get("list", [])
        if not lst:
            break
        out += [(int(x[0]) // 1000, float(x[2]), float(x[3]), float(x[4]), float(x[6])) for x in lst]
        e = int(lst[-1][0]) - 1
        if len(lst) < 1000:
            break
    return sorted(set(out))


def peg_summary(label, rows, step="1h"):
    """stablecoin_compare.py の summary() と同じ。ずれ = 値段 ÷ 1 − 1 (建ての通貨に対して)。"""
    if not rows:
        print(f"  {label}: データ無し")
        return
    c = [r[3] - 1 for r in rows]
    lo = min(rows, key=lambda r: r[2])
    hi = max(rows, key=lambda r: r[1])
    vol = sum(r[4] for r in rows) / max(1, (rows[-1][0] - rows[0][0]) / 86400)
    print(f"  {label} {len(rows)} 本({step}) {day(rows[0][0])}〜{day(rows[-1][0])} 終値 平均 {st.mean(c) * 100:+.3f}% 中央 {st.median(c) * 100:+.3f}% "
          f"範囲 {min(c) * 100:+.3f}〜{max(c) * 100:+.3f}% | 安値 {lo[2]:.4f} ({day(lo[0])}) 高値 {hi[1]:.4f} ({day(hi[0])}) | "
          f"安値<0.995 の足 {sum(1 for r in rows if r[2] < 0.995)} | |終値ずれ|>0.5% の足 {sum(1 for x in c if abs(x) > 0.005)}"
          f" | |終値ずれ|>0.1% の足 {sum(1 for x in c if abs(x) > 0.001)} | 1 日平均の代金 {vol / 1e6:,.1f}M")


def peg_event(label, rows, band=0.01):
    """stablecoin_compare.py の event() と同じ。"""
    if not rows:
        print(f"  {label}: データ無し")
        return
    lo = min(rows, key=lambda r: r[2])
    back = next((r for r in rows if r[0] > lo[0] and abs(r[3] - 1) <= band), None)
    first = next((r for r in rows if abs(r[2] - 1) > band), None)
    under = [r for r in rows if r[2] < 1 - band]
    print(f"  {label} 最も離れた値 {lo[2]:.4f} ({day(lo[0])}) | {band:.0%} を超えた最初の足 {day(first[0]) if first else '—'} | "
          f"終値が {band:.0%} 内に戻った最初の足 {day(back[0]) if back else '期間内に戻らず'} | 安値が {band:.0%} を超えた足 {len(under)} 本"
          f" | 期間の代金 {sum(r[4] for r in rows) / 1e6:,.1f}M")


def D(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp())


def usde_supply():
    print("== 発行量 ==")
    j = get("https://stablecoins.llama.fi/stablecoin/146")
    pts = [(int(x["date"]), (x.get("circulating") or x.get("totalCirculating") or {}).get("peggedUSD", 0)) for x in j["tokens"]]
    hi = max(pts, key=lambda x: x[1])
    print(f"  DefiLlama USDe: いま {pts[-1][1] / 1e8:,.2f} 億ドル ({day(pts[-1][0])[:10]})、最大 {hi[1] / 1e8:,.2f} 億ドル ({day(hi[0])[:10]})")
    mon = {}
    for t, v in pts:
        mon[day(t)[:7]] = v  # 月の最後の点
    print("  月末 (億ドル):", [(m, round(v / 1e8, 1)) for m, v in sorted(mon.items())[-16:]])
    for back in (7, 30, 90):
        print(f"  {back} 日前 {pts[-1 - back][1] / 1e8:,.2f} 億ドル → いま ({pts[-1][1] / pts[-1 - back][1] - 1:+.1%})")
    a = next(x for x in get("https://stablecoins.llama.fi/stablecoins?includePrices=true")["peggedAssets"] if int(x["id"]) == 146)
    ch = sorted(((sum(y for y in v.get("current", {}).values() if isinstance(y, (int, float))), c)
                 for c, v in a.get("chainCirculating", {}).items()), reverse=True)
    print("  チェーン別 (億ドル):", [(c, round(x / 1e8, 2)) for x, c in ch[:8]], "price", a.get("price"))
    s = get("https://app.ethena.fi/api/solvency/token-supply?symbol=USDe")
    print(f"  Ethena API token-supply USDe: {int(s['supply']) / 1e18:,.0f} ({s['timestamp']})")
    print(f"  コントラクト (Ethereum) USDe totalSupply {call(USDE, 'totalSupply()') / 1e18:,.0f}")


def usde_backing():
    print("== 裏付けの内訳 (Ethena の公開 API) ==")
    d = get("https://app.ethena.fi/api/positions/current/collateral")
    tot = d["totalBackingAssetsInUsd"]
    by_a, by_e = {}, {}
    for c in d["collateral"]:
        by_a[c["asset"]] = by_a.get(c["asset"], 0) + c["usdAmount"]
        by_e[c["exchange"]] = by_e.get(c["exchange"], 0) + c["usdAmount"]
    t = max(c["timestamp"] for c in d["collateral"])
    print(f"  時点 {day(t)} UTC、totalBackingAssetsInUsd {tot:,.0f}")
    print("  資産別:", [(k, round(v), f"{v / tot:.2%}") for k, v in sorted(by_a.items(), key=lambda x: -x[1]) if v > 0])
    print("  置き場別:", [(k, round(v), f"{v / tot:.2%}") for k, v in sorted(by_e.items(), key=lambda x: -x[1]) if v > 0])
    big = sorted((c for c in d["collateral"] if c["usdAmount"] > tot * 0.001), key=lambda c: -c["usdAmount"])
    print("  0.1% 以上の行:", [(c["asset"], c["exchange"], round(c["usdAmount"])) for c in big])
    b = get("https://app.ethena.fi/api/collateral-breakdown")["breakdown"]
    print("  collateral-breakdown (公式の分類):")
    for x in sorted(b, key=lambda x: -x["usdAmount"]):
        print(f"    {x['category']}: {x['usdAmount']:,.0f} ({x['percentage']:.1%}) [{x['assets']}]")
    s = get("https://app.ethena.fi/api/collateralization/status")
    print(f"  collateralization/status: {s['timestamp']} 裏付け {s['totalBackingAssetsInUsd']:,.0f} + 積み立て {s['totalReserveFundInUsd']:,.0f}"
          f" / 発行 {s['totalTokenSupplyInUsd']:,.0f} = {(s['totalBackingAssetsInUsd'] + s['totalReserveFundInUsd']) / s['totalTokenSupplyInUsd']:.4f}"
          f" (積み立てを除くと {s['totalBackingAssetsInUsd'] / s['totalTokenSupplyInUsd']:.4f})")
    h = get(f"https://app.ethena.fi/api/collateral-breakdown/historical?startTimestamp={int(time.time()) - 800 * 86400}")["breakdown"]
    first = min(v[0]["timestamp"] for v in h.values() if v)
    print(f"  collateral-breakdown/historical: {day(first)} から。分類ごとの割合 (各時点にいちばん近い点):")
    marks = [first + 3600] + [D(m + " 00:00") for m in ("2026-05-01", "2026-06-01", "2026-07-01", "2026-08-01", "2026-09-01",
                                                          "2026-10-01", "2026-11-01", "2026-12-01", "2026-12-03", "2026-12-06")]
    marks.append(int(time.time()))
    for m in marks:
        row = {k: min(v, key=lambda r: abs(r["timestamp"] - m))["value"] for k, v in h.items() if v}
        tot2 = sum(row.values())
        print(f"    {day(m)[:10]} 合計 {tot2 / 1e8:,.1f} 億:", ", ".join(f"{k} {v / tot2:.1%}" for k, v in row.items()))
    r = get("https://app.ethena.fi/api/por")
    print("  por (週ごとの証明) 直近:", [(x["date"][:10], [a["name"] for a in x["auditors"] if a["is_confirmed"]], x["deltaNeutral"], x["overCollateralized"]) for x in r["reports"][:3]],
          "件数", len(r["reports"]), "古い", r["reports"][-1]["date"][:10])
    y = get("https://app.ethena.fi/api/solvency/reserve-fund")["queryIndex"][0]["yields"]
    hi = max(y, key=lambda r: r["value"])
    print(f"  Reserve Fund: いま {y[-1]['value']:,.0f} ({y[-1]['timestamp'][:16]})、最大 {hi['value']:,.0f} ({hi['timestamp'][:10]})、"
          f"裏付けに対して {y[-1]['value'] / tot:.2%}")
    m = {}
    for r in y:
        m[r["timestamp"][:7]] = r["value"]
    print("  Reserve Fund 月末 (百万ドル):", [(k, round(v / 1e6, 1)) for k, v in sorted(m.items())[-16:]])


def usde_yield():
    print("== sUSDe の利回り ==")
    print("  Ethena API protocol-and-staking-yield:", get("https://app.ethena.fi/api/yields/protocol-and-staking-yield"))
    now = call(SUSDE, "convertToAssets(uint256)", f"{10 ** 18:064x}") / 1e18
    print(f"  sUSDe convertToAssets(1e18) = {now:.6f} USDe、cooldownDuration() = {call(SUSDE, 'cooldownDuration()')} 秒")
    ta, tsup = call(SUSDE, "totalAssets()") / 1e18, call(SUSDE, "totalSupply()") / 1e18
    print(f"  sUSDe totalAssets {ta:,.0f} USDe、totalSupply {tsup:,.0f} sUSDe")
    head = int(get(ETH_RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []})["result"], 16)
    for days in (7, 30, 90, 365):
        try:
            blk = head - days * 7200  # 1 ブロック 12 秒。日数はおおよそ
            b = get(ETH_RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByNumber", "params": [hex(blk), False]})["result"]
            hn = get(ETH_RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByNumber", "params": [hex(head), False]})["result"]
            el = (int(hn["timestamp"], 16) - int(b["timestamp"], 16)) / 86400
            old = call(SUSDE, "convertToAssets(uint256)", f"{10 ** 18:064x}", hex(blk)) / 1e18
            print(f"  {el:.2f} 日前 ({day(int(b['timestamp'], 16))}) の比率 {old:.6f} → いま {now:.6f}: {now / old - 1:+.3%}、"
                  f"年率 (単純) {(now / old - 1) / el * 365:.2%}")
        except Exception as e:  # noqa: BLE001
            print(f"  {days} 日前の比率: 取得失敗 {str(e)[:100]}")
    try:
        ch = get("https://yields.llama.fi/chart/66985a81-9c51-46ca-9977-42b4fe7bc6df")["data"]
        print(f"  DefiLlama yields (sUSDe の pool) {ch[0]['timestamp'][:10]}〜{ch[-1]['timestamp'][:10]} {len(ch)} 点、最新 apy {ch[-1]['apy']:.2f}% tvl {ch[-1]['tvlUsd']:,.0f}")
        for n in (7, 30, 90, 365):
            x = [r["apy"] for r in ch[-n:] if r["apy"] is not None]
            print(f"    直近 {n} 点: 平均 {st.mean(x):.2f}% 最小 {min(x):.2f}% 最大 {max(x):.2f}%")
        mon = {}
        for r in ch:
            if r["apy"] is not None:
                mon.setdefault(r["timestamp"][:7], []).append(r["apy"])
        print("    月の平均 apy:", [(m, round(st.mean(v), 1)) for m, v in sorted(mon.items())])
        low = [r for r in ch if r["apy"] is not None and r["apy"] < 2]
        print(f"    apy が 2% 未満の日 {len(low)}、0 以下の日 {sum(1 for r in low if r['apy'] <= 0)}:",
              sorted({r["timestamp"][:7] for r in low}))
    except Exception as e:  # noqa: BLE001
        print(f"  DefiLlama yields: 取得失敗 {e}")


def usde_market():
    now = int(time.time()) // 3600 * 3600
    print("== 取引の場 ==")
    for sym in ("USDEUSDT", "USDEUSDC"):
        try:
            t = get(f"https://data-api.binance.vision/api/v3/ticker/24hr?symbol={sym}")
            bk = get(f"https://data-api.binance.vision/api/v3/ticker/bookTicker?symbol={sym}")
            print(f"  Binance 現物 {sym}: last {t['lastPrice']} 24h 高 {t['highPrice']} 安 {t['lowPrice']} 代金 {float(t['quoteVolume']):,.0f}"
                  f" bid {bk['bidPrice']} ({float(bk['bidQty']):,.0f}) ask {bk['askPrice']} ({float(bk['askQty']):,.0f})")
            for s in get(f"https://data-api.binance.vision/api/v3/exchangeInfo?symbol={sym}")["symbols"]:
                f = {x["filterType"]: x for x in s["filters"]}
                mn = f.get("NOTIONAL", f.get("MIN_NOTIONAL", {}))
                print(f"    status {s['status']} tick {f['PRICE_FILTER']['tickSize']} step {f['LOT_SIZE']['stepSize']} minNotional {mn.get('minNotional')}")
            dp = get(f"https://data-api.binance.vision/api/v3/depth?symbol={sym}&limit=1000")
            for lim in (0.999, 0.998, 0.995, 0.99):
                print(f"    板: {lim} 以上の買い {sum(float(p) * float(q) for p, q in dp['bids'] if float(p) >= lim):,.0f}"
                      f" / {2 - lim:.3f} 以下の売り {sum(float(p) * float(q) for p, q in dp['asks'] if float(p) <= 2 - lim):,.0f} (建ての通貨)")
        except urllib.error.HTTPError as e:
            print(f"  Binance 現物 {sym}: 無し ({e.code})")
    for cat in ("spot", "linear"):
        for sym in ("USDEUSDT", "USDEUSDC"):
            r = get(f"https://api.bybit.com/v5/market/tickers?category={cat}&symbol={sym}")
            lst = r.get("result", {}).get("list", [])
            if lst:
                x = lst[0]
                print(f"  Bybit {cat} {sym}: last {x['lastPrice']} 24h 安 {x.get('lowPrice24h')} turnover {float(x['turnover24h']):,.0f} bid {x.get('bid1Price')} ask {x.get('ask1Price')}")
            else:
                print(f"  Bybit {cat} {sym}: 無し ({r.get('retMsg')})")
    for inst in ("USDE-USDT", "USDE-USDC", "USDE-USDT-SWAP"):
        r = get(f"https://www.okx.com/api/v5/market/ticker?instId={inst}")
        if r.get("data"):
            x = r["data"][0]
            print(f"  OKX {inst}: last {x['last']} vol24h {x['vol24h']} volCcy24h {x['volCcy24h']} bid {x['bidPx']} ask {x['askPx']}")
        else:
            print(f"  OKX {inst}: 無し ({r.get('msg')})")
    for p in ("USDE-USD", "USDE-USDC"):
        try:
            j = get(f"https://api.exchange.coinbase.com/products/{p}", tries=1)
            print(f"  Coinbase {p}: status {j.get('status')}")
        except Exception as e:  # noqa: BLE001
            print(f"  Coinbase {p}: 無し ({e})")
    try:
        v = get("https://api.kraken.com/0/public/Ticker?pair=USDEUSD")["result"]
        for k, x in v.items():
            print(f"  Kraken {k}: 終値 {x['c'][0]} 24h 代金 {float(x['v'][1]) * float(x['p'][1]):,.0f}")
    except Exception as e:  # noqa: BLE001
        print(f"  Kraken USDEUSD: 取得失敗 {e}")
    # perp の有無
    ex = get("https://fapi.binance.com/fapi/v1/exchangeInfo")
    print("  Binance 先物で USDE を含む銘柄:", [s["symbol"] + ":" + s["status"] for s in ex["symbols"] if "USDE" in s["symbol"]] or "無し")
    meta, _ = get(HL, {"type": "metaAndAssetCtxs"})
    print("  Hyperliquid perp で USDE を含む銘柄:", [a["name"] for a in meta["universe"] if "USDE" in a["name"].upper()] or "無し")
    sm, sc = get(HL, {"type": "spotMetaAndAssetCtxs"})
    names = {t["index"]: t["name"] for t in sm["tokens"]}
    for u in sm["universe"]:
        if names.get(u["tokens"][0]) in ("USDE", "SUSDE", "USDe", "sUSDe"):
            c = next(x for x in sc if x.get("coin") == u["name"])
            print("  Hyperliquid spot", names[u["tokens"][0]], "/", names[u["tokens"][1]], u["name"], {k: c.get(k) for k in ("markPx", "midPx", "dayNtlVlm")})
    print("== 直近 90 日のずれ (Binance の 1 時間足、建ての通貨に対して) ==")
    for sym in ("USDEUSDT", "USDEUSDC", "USDCUSDT"):
        r = bn(sym, now - 90 * 86400, now)
        peg_summary("Binance " + sym, r)
        peg_summary("  うち直近 30 日", [x for x in r if x[0] >= now - 30 * 86400])
        worst = sorted(r, key=lambda x: x[2])[:5]
        print("    安値の低い足:", [(day(x[0]), x[2]) for x in worst])
    r = bn("USDEUSDT", D("2024-09-01 00:00"), now, "1d")
    print(f"  Binance USDEUSDT 日足 {day(r[0][0])[:10]}〜 {len(r)} 本。安値が 0.99 未満の日:", [(day(x[0])[:10], x[2], x[3]) for x in r if x[2] < 0.99])
    c = [x[3] - 1 for x in r]
    print(f"    日足終値 平均 {st.mean(c):+.3%} 範囲 {min(c):+.3%}〜{max(c):+.3%}、終値のずれが 0.3% を超えた日 {sum(1 for x in c if abs(x) > 0.003)}")
    print("== 過去の大きなずれ (1 分足) ==")
    for lab, fn in (
        ("2025-10-10 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2025-10-10 20:00"), D("2025-10-11 04:00"), "1m")),
        ("2025-10-10 Binance USDEUSDC", lambda: bn("USDEUSDC", D("2025-10-10 20:00"), D("2025-10-11 04:00"), "1m")),
        ("2025-10-10 Bybit 現物 USDEUSDT", lambda: bybit_k("USDEUSDT", D("2025-10-10 20:00"), D("2025-10-11 04:00"))),
        ("2026-07-11 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2026-07-11 00:00"), D("2026-07-12 00:00"), "1m")),
        ("2026-08-19 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2026-08-19 00:00"), D("2026-08-20 00:00"), "1m")),
        ("2026-10-30 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2026-10-29 12:00"), D("2026-10-30 12:00"), "1m")),
        ("2026-09-22 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2026-09-22 04:00"), D("2026-09-22 08:00"), "1m")),
        ("2026-09-22 Bybit 現物 USDEUSDT", lambda: bybit_k("USDEUSDT", D("2026-09-22 04:00"), D("2026-09-22 08:00"))),
        ("2026-12-03〜04 Binance USDEUSDT", lambda: bn("USDEUSDT", D("2026-12-03 00:00"), D("2026-12-05 00:00"), "1m")),
    ):
        try:
            rows = fn()
            peg_event(lab, rows)
            peg_event(lab + " (帯 5%)", rows, 0.05)
        except Exception as e:  # noqa: BLE001
            print(f"  {lab}: 取得失敗 {e}")
    print("== Curve のプール (Curve の公開 API、Ethereum) ==")
    for reg in ("factory-stable-ng", "main", "factory-crvusd"):
        try:
            for p in get(f"https://api.curve.finance/v1/getPools/ethereum/{reg}")["data"]["poolData"]:
                sy = [c["symbol"] for c in p["coins"]]
                if ("USDe" in sy or "sUSDe" in sy) and p["usdTotal"] > 2e5:
                    print(f"  {reg} {p['address']} {p['name']}: 合計 {p['usdTotal']:,.0f} USD |",
                          [(c["symbol"], round(float(c["poolBalance"]) / 10 ** int(c["decimals"]))) for c in p["coins"]])
        except Exception as e:  # noqa: BLE001
            print(f"  {reg}: 取得失敗 {e}")
    try:
        r = get("https://coins.llama.fi/prices/current/ethereum:" + USDE + ",ethereum:" + SUSDE)["coins"]
        print("  DefiLlama の現在値:", {k[-6:]: (v["price"], v.get("confidence")) for k, v in r.items()})
    except Exception as e:  # noqa: BLE001
        print(f"  DefiLlama coins: 取得失敗 {e}")


def backing_funding():
    """裏付けの売り持ちが受け取る側の funding (Binance USDⓈ-M)。年率 = 期間の率の合計 ÷ 日数 × 365。"""
    print("== 裏付けの側の funding (Binance 先物、直近 90 日) ==")
    end = int(time.time() * 1000)
    for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        b, s = [], end - 90 * 86400 * 1000
        while True:
            r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={s}&limit=200")
            b += r
            if len(r) < 200:
                break
            s = r[-1]["fundingTime"] + 1
            time.sleep(1)
        print(f"  {sym} {ts(b[0]['fundingTime'])} - {ts(b[-1]['fundingTime'])} UTC")
        summarize(f"Binance {sym}", [(x["fundingTime"], float(x["fundingRate"])) for x in b], end)
        neg, run, best = 0, 0, 0
        for x in b:
            run = run + 1 if float(x["fundingRate"]) < 0 else 0
            best = max(best, run)
        print(f"    マイナスが続いた最長 {best} 回")


def usde_perp():
    """USDe そのものの perp (Bybit にだけある)。funding の年率 = 期間の率の合計 ÷ 日数 × 365。"""
    print("== USDe の perp (Bybit USDEUSDT) ==")
    i = get("https://api.bybit.com/v5/market/instruments-info?category=linear&symbol=USDEUSDT")["result"]["list"][0]
    print("  ", {k: i.get(k) for k in ("status", "launchTime", "leverageFilter", "priceFilter", "lotSizeFilter", "fundingInterval",
                                       "upperFundingRate", "lowerFundingRate")})
    x = get("https://api.bybit.com/v5/market/tickers?category=linear&symbol=USDEUSDT")["result"]["list"][0]
    print("  ", {k: x.get(k) for k in ("lastPrice", "markPrice", "indexPrice", "openInterest", "openInterestValue", "turnover24h",
                                       "fundingRate", "bid1Price", "ask1Price")})
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows, e = [], end
    while True:
        r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol=USDEUSDT&startTime={start}&endTime={e}&limit=200")
        lst = r.get("result", {}).get("list", [])
        if not lst:
            break
        rows += lst
        e = int(lst[-1]["fundingRateTimestamp"]) - 1
        if len(lst) < 200:
            break
        time.sleep(1)
    rows.sort(key=lambda r: int(r["fundingRateTimestamp"]))
    print(f"  funding {ts(int(rows[0]['fundingRateTimestamp']))} - {ts(int(rows[-1]['fundingRateTimestamp']))} UTC")
    summarize("Bybit USDEUSDT (8 時間ごと)", [(int(r["fundingRateTimestamp"]), float(r["fundingRate"])) for r in rows], end)


def usde():
    for name, fn in (("supply", usde_supply), ("backing", usde_backing), ("yield", usde_yield), ("market", usde_market),
                     ("perp", usde_perp), ("funding", backing_funding)):
        safe("USDe " + name, fn)
    print("== 国内 ==")
    safe("japan", japan, ["USDE", "CRV"])


COINS = [c.upper() for c in sys.argv[1:]] or ["CRV", "USDE"]
print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
if "CRV" in COINS:
    coin = "CRV"
    HL_SPOT_NAMES.update(("CRV", "UCRV"))
    safe("hl_ctx", hl_ctx, [coin])
    print(f"\n######## {coin}")
    safe(coin + " stats", stats, coin)
    safe(coin + " ticker", ticker, coin)
    time.sleep(2)
    if coin in HL_PERPS:
        safe(coin + " book", hl_book, coin)
    safe(coin + " funding", funding, coin)
    safe(coin + " extra", extra, coin)
    safe(coin + " oi", oi, coin)
    safe(coin + " events", events, coin)
    for d0, d1 in (("2023-07-30", "2023-08-01"), ("2023-07-30", "2023-08-31"), ("2024-06-12", "2024-06-13"),
                   ("2024-06-12", "2024-06-30"), ("2025-10-10", "2025-10-11")):
        safe("window", window, coin, d0, d1)
    safe(coin + " years", year_by_year, coin)
    print("\n######## CRV の補助の数字")
    safe("side", side, [coin])
    print("\n######## 国内 (円建ての組)")
    safe("japan", japan, [coin])
if "USDE" in COINS:
    print("\n######## USDe / sUSDe")
    usde()
