"""ステーブルコイン (ドルなどに値段を合わせたトークン) を横に並べて測る。[[ステーブルコインの比較]] の数字の元。

公開 API だけ。鍵不要・読み取りだけ・標準ライブラリだけ。python3 -I stablecoin_compare.py [日数=90]

測るもの
 1. 発行量の合計とチェーンごとの内訳 (DefiLlama の stablecoins 一覧)
 2. DefiLlama の日次価格 (1 日 1 回のスナップショット) で、直近 N 日の 1 からのずれ
 3. 取引所の 1 時間足 (Binance・Coinbase・Hyperliquid) と日足 (Kraken) で、直近 N 日の終値の平均・安値・高値。
    ユーロ建ては Kraken の EURC/EUR・EURCV/EUR、円建ては DefiLlama の価格 ÷ ECB の USD/JPY (frankfurter.app)
 4. 取引所の 24 時間の出来高
 5. 過去の大きなずれを取引所の足で確かめる (日時・深さ・1% 内に戻るまで)

ずれ = 値段 ÷ 基準 − 1。基準は「建て」の通貨 (USDT 建てなら USDT。USDT 自体のずれは別の行で見る)。時刻はすべて UTC。
"""
import json, sys, time, urllib.request, statistics as st
from datetime import datetime, timezone

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
NOW = int(time.time())
END = NOW // 3600 * 3600            # 最後に閉じた 1 時間足の終わり
START = END - DAYS * 86400


def get(url, data=None, tries=5):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(8 if "429" in str(e) else 1.5 + 1.5 * i)
    raise err


def ts(t, fmt="%Y-%m-%d %H:%M"):
    return datetime.fromtimestamp(t, timezone.utc).strftime(fmt)


def safe(label, fn):
    try:
        return fn()
    except Exception as e:
        print(f"  {label}: 取れず ({e})")
        return None


# ---------- 対象 (DefiLlama の id と gecko_id) ----------
COINS = [  # (表示名, DefiLlama id, 基準の通貨)
    ("USDT", 1, "USD"), ("USDC", 2, "USD"), ("USDe", 146, "USD"), ("USDS", 209, "USD"), ("DAI", 5, "USD"),
    ("RLUSD", 250, "USD"), ("USDG", 286, "USD"), ("PYUSD", 120, "USD"), ("USD1", 262, "USD"),
    ("U", 336, "USD"), ("USDtb", 221, "USD"), ("GHO", 118, "USD"), ("FDUSD", 119, "USD"),
    ("crvUSD", 110, "USD"), ("USDH", 321, "USD"), ("EURC", 50, "EUR"), ("EURCV", 254, "EUR"),
    ("JPYC", 355, "JPY"), ("JPYSC", 427, "JPY"),
]


def supply():
    print("\n== 1. 発行量 (DefiLlama、ドル換算) ==")
    j = get("https://stablecoins.llama.fi/stablecoins?includePrices=true")["peggedAssets"]
    by = {int(a["id"]): a for a in j}

    def amt(a):
        return sum(v for v in a.get("circulating", {}).values() if isinstance(v, (int, float)))

    rank = sorted(j, key=amt, reverse=True)
    print("  上位 25 (参考): " + ", ".join(f"{a['symbol']} {amt(a) / 1e9:.2f}" for a in rank[:25]) + " (億ドルではなく 10 億ドル単位)")
    gecko = {}
    for name, i, peg in COINS:
        a = by[i]
        gecko[name] = a.get("gecko_id")
        tot = amt(a)
        ch = []
        for c, v in a.get("chainCirculating", {}).items():
            x = sum(y for y in v.get("current", {}).values() if isinstance(y, (int, float)))
            ch.append((x, c))
        ch.sort(reverse=True)
        unit = {"USD": "ドル", "EUR": "ユーロ", "JPY": "円"}[peg]
        top = " / ".join(f"{c} {x / 1e8:,.2f}" for x, c in ch[:6] if x > 0)
        print(f"  {name:7s} 合計 {tot / 1e8:,.2f} 億{unit} (チェーン {sum(1 for x, _ in ch if x > 1e5)} 本) | {top} 億 | price {a.get('price')} | {a.get('pegMechanism')}")
    return gecko


def fx():
    """ECB の参考レート (営業日のみ)。USD 1 あたりの JPY・EUR。"""
    d0, d1 = ts(START - 7 * 86400, "%Y-%m-%d"), ts(END, "%Y-%m-%d")
    r = get(f"https://api.frankfurter.app/{d0}..{d1}?from=USD&to=JPY,EUR")["rates"]
    return {k: v for k, v in r.items()}


def llama_prices(gecko):
    print(f"\n== 2. DefiLlama の日次価格 (直近 {DAYS} 日、1 日 1 点。ずれ = 価格 ÷ 基準 − 1) ==")
    p = get("https://stablecoins.llama.fi/stablecoinprices")
    rates = safe("frankfurter", fx) or {}
    days = sorted(rates)

    def rate(t, cur):
        d = ts(t, "%Y-%m-%d")
        prev = [x for x in days if x <= d]
        return rates[prev[-1]][cur] if prev else None

    rows = [x for x in p if START <= x["date"] <= END]
    for name, _, peg in COINS:
        g = gecko.get(name)
        dev = []
        for x in rows:
            v = x["prices"].get(g)
            if v is None:
                continue
            if peg == "USD":
                base = 1.0
            else:
                r = rate(x["date"], peg)
                if not r:
                    continue
                base = 1 / r            # 1 EUR / 1 JPY のドル値
            dev.append((v / base - 1, x["date"]))
        if not dev:
            print(f"  {name:7s} データ無し")
            continue
        lo, hi = min(dev), max(dev)
        big = sum(1 for d, _ in dev if abs(d) > 0.005)
        print(f"  {name:7s} {len(dev)} 点 平均 {st.mean(d for d, _ in dev) * 100:+.3f}% 最小 {lo[0] * 100:+.3f}% ({ts(lo[1], '%m-%d')}) "
              f"最大 {hi[0] * 100:+.3f}% ({ts(hi[1], '%m-%d')}) |ずれ|>0.5% の日 {big}")
    return p


# ---------- 取引所の足 ----------
def binance(sym, start, end, interval="1h"):
    out, t = [], start * 1000
    step = {"1m": 60, "1h": 3600, "1d": 86400}[interval]
    while t < end * 1000:
        k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={interval}&startTime={t}&endTime={end * 1000 - 1}&limit=1000")
        if not k:
            break
        out += [(r[0] // 1000, float(r[2]), float(r[3]), float(r[4]), float(r[7])) for r in k]
        t = k[-1][0] + step * 1000
    return out  # (開始時刻, 高値, 安値, 終値, 代金)


def coinbase(prod, start, end, gran=3600):
    out, t = [], start
    while t < end:
        t2 = min(end, t + 300 * gran)
        k = get(f"https://api.exchange.coinbase.com/products/{prod}/candles?granularity={gran}&start={ts(t, '%Y-%m-%dT%H:%M:%SZ')}&end={ts(t2, '%Y-%m-%dT%H:%M:%SZ')}")
        out += [(r[0], r[2], r[1], r[4], r[5] * r[4]) for r in k]  # [time, low, high, open, close, volume]
        t = t2
        time.sleep(0.4)
    return sorted(set(out))


def kraken(pair, start, interval=1440):
    j = get(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval={interval}&since={start}")
    if j.get("error"):
        raise RuntimeError(j["error"])
    k = next(v for kk, v in j["result"].items() if kk != "last")
    return [(int(r[0]), float(r[2]), float(r[3]), float(r[4]), float(r[6]) * float(r[5])) for r in k if int(r[0]) < END]


def hl(coin, start, end, interval="1h"):
    k = get("https://api.hyperliquid.xyz/info", {"type": "candleSnapshot", "req": {"coin": coin, "interval": interval,
                                                                                    "startTime": start * 1000, "endTime": end * 1000}})
    return [(r["t"] // 1000, float(r["h"]), float(r["l"]), float(r["c"]), float(r["v"]) * float(r["c"])) for r in k]


def summary(label, rows, peg=1.0, step="1h"):
    if not rows:
        print(f"  {label}: データ無し")
        return
    c = [r[3] / peg - 1 for r in rows]
    lo = min(rows, key=lambda r: r[2])
    hi = max(rows, key=lambda r: r[1])
    n_lo = sum(1 for r in rows if r[2] / peg < 0.995)
    n_c = sum(1 for x in c if abs(x) > 0.005)
    vol = sum(r[4] for r in rows) / max(1, (rows[-1][0] - rows[0][0]) / 86400)
    print(f"  {label:34s} {len(rows):5d} 本({step}) 終値 平均 {st.mean(c) * 100:+.3f}% 中央 {st.median(c) * 100:+.3f}% "
          f"範囲 {min(c) * 100:+.3f}〜{max(c) * 100:+.3f}% | 安値 {lo[2]:.4f} ({ts(lo[0])}) 高値 {hi[1]:.4f} ({ts(hi[0])}) | "
          f"安値<0.995 の足 {n_lo} | |終値ずれ|>0.5% の足 {n_c} | 1 日平均の代金 {vol / 1e6:,.1f}M")


def recent():
    print(f"\n== 3. 取引所の足 (直近 {DAYS} 日: {ts(START)} 〜 {ts(END)} UTC) ==")
    for s in ["USDCUSDT", "FDUSDUSDT", "FDUSDUSDC", "USDEUSDT", "USDEUSDC", "USD1USDT", "USD1USDC", "RLUSDUSDT",
              "USDSUSDT", "UUSDT", "XUSDUSDT"]:
        r = safe("Binance " + s, lambda: binance(s, START, END))
        if r is not None:
            summary(f"Binance {s} (建ての通貨に対して)", r)
    # Coinbase の PYUSD-USD・DAI-USD・EURC-USD は status が delisted (口座の中で 1:1 に換える扱い。足は 1.0 のまま)
    for p in ["PYUSD-USD", "DAI-USD", "EURC-USD", "USDS-USD", "USD1-USD"]:
        j = safe("Coinbase " + p, lambda: get(f"https://api.exchange.coinbase.com/products/{p}"))
        if j:
            print(f"  Coinbase {p} status={j.get('status')} trading_disabled={j.get('trading_disabled')}")
    for p in ["USDT-USD", "USD1-USD", "USDS-USD"]:
        r = safe("Coinbase " + p, lambda: coinbase(p, START, END))
        if r is not None:
            summary(f"Coinbase {p}", r)
    for p in ["USDCUSD", "USDTZUSD", "RLUSDUSD", "USDGUSD", "PYUSDUSD", "USDEUSD", "USD1USD", "USDSUSD", "DAIUSD",
              "EURCEUR", "EURCVEUR"]:
        r = safe("Kraken " + p, lambda: kraken(p, START))
        if r is not None:
            summary(f"Kraken {p}", r, step="1d")
        time.sleep(1.2)
    for coin, name in [("@230", "USDH/USDC"), ("@150", "USDE/USDC"), ("@166", "USDT0/USDC")]:
        r = safe("HL " + name, lambda: hl(coin, START, END))
        if r is not None:
            summary(f"Hyperliquid {name}", r)


def volume():
    print("\n== 4. 24 時間の出来高 (取得時点) ==")
    syms = ["USDCUSDT", "FDUSDUSDT", "FDUSDUSDC", "USDEUSDT", "USDEUSDC", "USD1USDT", "USD1USDC", "RLUSDUSDT",
            "USDSUSDT", "UUSDT", "UUSDC", "XUSDUSDT", "BFUSDUSDT"]
    t = get("https://data-api.binance.vision/api/v3/ticker/24hr?symbols=" + json.dumps(syms, separators=(",", ":")))
    for x in sorted(t, key=lambda x: -float(x["quoteVolume"])):
        print(f"  Binance {x['symbol']:10s} 終値 {x['lastPrice']} 代金 {float(x['quoteVolume']) / 1e6:,.1f}M (建ての通貨)")
    for p in ["USDT-USD", "USD1-USD", "USDS-USD", "EURC-USDC", "USDT-USDC"]:
        s = safe(p, lambda: get(f"https://api.exchange.coinbase.com/products/{p}/stats"))
        if s:
            print(f"  Coinbase {p:10s} 終値 {s['last']} 代金 {float(s['volume']) * float(s['last']) / 1e6:,.2f}M")
    pairs = ["USDCUSD", "USDTZUSD", "RLUSDUSD", "RLUSDUSDT", "USDGUSD", "PYUSDUSD", "USDEUSD", "USD1USD", "USDSUSD",
             "DAIUSD", "EURCEUR", "EURCUSD", "EURCVEUR", "USDQUSD", "EURREUR"]
    j = get("https://api.kraken.com/0/public/Ticker?pair=" + ",".join(pairs))["result"]
    for k, v in j.items():
        print(f"  Kraken {k:10s} 終値 {v['c'][0]} 24h 代金 {float(v['v'][1]) * float(v['p'][1]) / 1e6:,.2f}M")
    ctx = get("https://api.hyperliquid.xyz/info", {"type": "spotMetaAndAssetCtxs"})
    names = {u["name"]: u for u in ctx[0]["universe"]}
    for coin, n in [("@230", "USDH/USDC"), ("@150", "USDE/USDC"), ("@166", "USDT0/USDC")]:
        a = ctx[1][names[coin]["index"]]
        print(f"  Hyperliquid {n:10s} 中値 {a.get('midPx')} 24h 代金 {float(a['dayNtlVlm']) / 1e6:,.2f}M")


# ---------- 過去の大きなずれ ----------
def event(label, rows, peg=1.0, band=0.01):
    if not rows:
        print(f"  {label}: データ無し")
        return
    lo = min(rows, key=lambda r: r[2])
    hi = max(rows, key=lambda r: r[1])
    side_lo = abs(lo[2] / peg - 1) >= abs(hi[1] / peg - 1)
    ext = lo if side_lo else hi
    val = ext[2] if side_lo else ext[1]
    back = next((r for r in rows if r[0] > ext[0] and abs(r[3] / peg - 1) <= band), None)
    first = next((r for r in rows if abs((r[2] if side_lo else r[1]) / peg - 1) > band), None)
    print(f"  {label:44s} 最も離れた値 {val:.4f} ({ts(ext[0])}) | {band * 100:.0f}% を超えた最初の足 {ts(first[0]) if first else '—'} | "
          f"終値が {band * 100:.0f}% 内に戻った最初の足 {ts(back[0]) if back else '期間内に戻らず'}")


def D(s):
    return int(datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())


def past(prices, gecko):
    print("\n== 5. 過去の大きなずれ (取引所の足で確認) ==")
    E = [
        ("FDUSD 2025-04-02 Binance FDUSDUSDT 1m", lambda: binance("FDUSDUSDT", D("2025-04-02 00:00"), D("2025-04-04 00:00"), "1m")),
        ("FDUSD 2025-04-02 Binance FDUSDUSDT 1h", lambda: binance("FDUSDUSDT", D("2025-04-01 00:00"), D("2025-04-10 00:00"))),
        ("USD1 2026-02-23 Binance USD1USDT 1m", lambda: binance("USD1USDT", D("2026-02-22 12:00"), D("2026-02-24 12:00"), "1m")),
        ("USD1 2026-11 Binance USD1USDT 1h", lambda: binance("USD1USDT", D("2026-11-20 00:00"), D("2026-12-05 00:00"))),
        ("USD1 2026-11 Binance USD1USDT 1m", lambda: binance("USD1USDT", D("2026-11-27 00:00"), D("2026-11-30 00:00"), "1m")),
        ("USD1 2026-11 Coinbase USD1-USD 1h", lambda: coinbase("USD1-USD", D("2026-11-20 00:00"), D("2026-12-05 00:00"))),
        ("USD1 2026-11 Kraken USD1USD 1h(直近 720 本)", lambda: [r for r in kraken("USD1USD", D("2026-11-20 00:00"), 60) if r[0] < D("2026-12-05 00:00")]),
        ("USDe 2026-09 Binance USDEUSDT 1h", lambda: binance("USDEUSDT", D("2026-09-01 00:00"), D("2026-10-01 00:00"))),
        ("USDe 2026-09-22 Binance USDEUSDT 1m", lambda: binance("USDEUSDT", D("2026-09-22 04:00"), D("2026-09-22 08:00"), "1m")),
        ("USDe 2025-10-10 Binance USDEUSDT 1m", lambda: binance("USDEUSDT", D("2025-10-10 20:00"), D("2025-10-11 04:00"), "1m")),
        ("DAI 2023-03 Coinbase DAI-USD 1h", lambda: coinbase("DAI-USD", D("2023-03-09 00:00"), D("2023-03-16 00:00"))),
        ("DAI 2020-03 Coinbase DAI-USDC 1h", lambda: coinbase("DAI-USDC", D("2020-03-10 00:00"), D("2020-05-31 00:00"))),
        ("USDS 2026-11 Coinbase USDS-USD 1h", lambda: coinbase("USDS-USD", D("2026-11-15 00:00"), D("2026-12-01 00:00"))),
    ]
    for label, fn in E:
        r = safe(label, fn)
        if r is not None:
            event(label, r)
    # 取引所に板の無い時期・銘柄は DefiLlama の日次 (1 日 1 点。底は取れない)
    print("  -- DefiLlama の日次価格 (1 日 1 点) --")
    for name, d0, d1 in [("GHO", "2023-07-15", "2024-03-31"), ("crvUSD", "2023-05-15", "2024-07-31"),
                         ("RLUSD", "2024-12-15", "2025-02-28"), ("USDH", "2025-09-20", "2026-12-11"),
                         ("USDS", "2026-11-01", "2026-12-11"), ("USDtb", "2026-09-01", "2026-12-11"),
                         ("PYUSD", "2024-11-15", "2025-01-15"), ("PYUSD", "2026-03-20", "2026-04-15"),
                         ("FDUSD", "2025-03-25", "2025-04-20"), ("DAI", "2023-03-08", "2023-03-20"),
                         ("USDC", "2023-03-08", "2023-03-20"), ("EURC", "2023-03-08", "2023-03-20")]:
        g = gecko.get(name)
        t0, t1 = D(d0 + " 00:00"), D(d1 + " 00:00")
        v = [(x["prices"][g], x["date"]) for x in prices if t0 <= x["date"] <= t1 and g in x["prices"]]
        if not v:
            print(f"  {name} ({g}) データ無し")
            continue
        lo, hi = min(v), max(v)
        under = sum(1 for p, _ in v if p < 0.99)
        print(f"  {name:7s} {d0}〜{d1} {len(v)} 点 最小 {lo[0]:.4f} ({ts(lo[1], '%Y-%m-%d')}) 最大 {hi[0]:.4f} ({ts(hi[1], '%Y-%m-%d')}) 0.99 未満の日 {under}")


if __name__ == "__main__":
    print(f"取得 {ts(NOW)} UTC、期間 {ts(START)} 〜 {ts(END)} UTC")
    g = supply()
    p = llama_prices(g)
    recent()
    volume()
    past(p, g)
