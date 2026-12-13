"""BTC の基準価格を、取引所・DEX・オンチェーンのオラクルで同じ時刻に並べて比べる。

標準ライブラリだけ、鍵不要、読み取りだけ (公開 API と公開 RPC の eth_call)。

使い方:
  python3 -I oracle_compare.py sample [秒数] [間隔秒] > samples.csv   # 同じ時刻の値をためる
  python3 -I oracle_compare.py summary samples.csv                     # 差と更新間隔をまとめる
  python3 -I oracle_compare.py rounds [時間]                           # Chainlink の過去のラウンドを遡る

取るもの:
  - Binance USDⓈ-M BTCUSDT の indexPrice / markPrice (/fapi/v1/premiumIndex)
  - Bybit BTCUSDT の indexPrice / markPrice (/v5/market/tickers)
  - OKX BTC-USDT の指数 (/api/v5/market/index-tickers) と BTC-USDT-SWAP のマーク価格
  - Hyperliquid BTC の oraclePx / markPx (metaAndAssetCtxs)
  - Chainlink BTC/USD (Ethereum・Arbitrum) と USDT/USD (Ethereum) の latestRoundData
Pyth の Hermes は 2026-08-26 から鍵が要るので取らない。
"""

import csv
import json
import statistics
import sys
import time
import urllib.request

UA = {"User-Agent": "oracle-compare/0.1", "Content-Type": "application/json"}

RPC = {
    "eth": "https://ethereum-rpc.publicnode.com",
    "arb": "https://arbitrum-one-rpc.publicnode.com",
}
# Chainlink の proxy (https://docs.chain.link/data-feeds/price-feeds/addresses)
FEEDS = {
    "cl_eth_btc": ("eth", "0xF4030086522a5bEEa4988F8cA5B36dbC97BeE88c"),
    "cl_arb_btc": ("arb", "0x6ce185860a4963106506C203335A2910413708e9"),
    "cl_eth_usdt": ("eth", "0x3E7d1eAB13ad0104d2750B8863b489D65364e32D"),
}
SEL_LATEST = "0xfeaf968c"  # latestRoundData()
SEL_GETROUND = "0x9a6fc8f5"  # getRoundData(uint80)

COLS = [
    "t", "bn_index", "bn_mark", "bn_t", "by_index", "by_mark", "okx_index", "okx_mark",
    "hl_oracle", "hl_mark",
    "cl_eth_btc", "cl_eth_btc_upd", "cl_arb_btc", "cl_arb_btc_upd", "cl_eth_usdt", "cl_eth_usdt_upd",
]


def get(url, body=None, timeout=10):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def eth_call(chain, to, data):
    res = get(RPC[chain], {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                           "params": [{"to": to, "data": data}, "latest"]})
    return res["result"]


def decode_round(hexstr):
    h = hexstr[2:]
    words = [int(h[i:i + 64], 16) for i in range(0, 320, 64)]
    round_id, answer, _started, updated, _answered = words
    if answer >= 2 ** 255:
        answer -= 2 ** 256
    return round_id, answer / 1e8, updated


def latest(feed):
    chain, addr = FEEDS[feed]
    return decode_round(eth_call(chain, addr, SEL_LATEST))


def snap():
    row = {"t": time.time()}

    def safe(fn):
        try:
            fn()
        except Exception as e:  # 1 つ落ちても他は取る
            print(f"warn: {fn.__name__}: {e}", file=sys.stderr)

    def binance():
        d = get("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT")
        row.update(bn_index=float(d["indexPrice"]), bn_mark=float(d["markPrice"]), bn_t=d["time"] / 1000)

    def bybit():
        d = get("https://api.bybit.com/v5/market/tickers?category=linear&symbol=BTCUSDT")["result"]["list"][0]
        row.update(by_index=float(d["indexPrice"]), by_mark=float(d["markPrice"]))

    def okx():
        i = get("https://www.okx.com/api/v5/market/index-tickers?instId=BTC-USDT")["data"][0]
        m = get("https://www.okx.com/api/v5/public/mark-price?instType=SWAP&instId=BTC-USDT-SWAP")["data"][0]
        row.update(okx_index=float(i["idxPx"]), okx_mark=float(m["markPx"]))

    def hyperliquid():
        d = get("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
        names = [u["name"] for u in d[0]["universe"]]
        c = d[1][names.index("BTC")]
        row.update(hl_oracle=float(c["oraclePx"]), hl_mark=float(c["markPx"]))

    def chainlink():
        for f in FEEDS:
            _, px, upd = latest(f)
            row[f] = px
            row[f + "_upd"] = upd

    for fn in (binance, bybit, okx, hyperliquid, chainlink):
        safe(fn)
    return row


def cmd_sample(seconds=10800, interval=15):
    w = csv.DictWriter(sys.stdout, COLS)
    w.writeheader()
    end = time.time() + seconds
    while time.time() < end:
        t0 = time.time()
        w.writerow(snap())
        sys.stdout.flush()
        time.sleep(max(0, interval - (time.time() - t0)))


def bp(a, b):
    return (a / b - 1) * 1e4


def describe(xs):
    xs = sorted(xs)
    if not xs:
        return "n=0"
    q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return (f"n={len(xs)} 平均 {statistics.mean(xs):+.2f} 中央 {statistics.median(xs):+.2f} "
            f"5% {q(0.05):+.2f} 95% {q(0.95):+.2f} 最小 {xs[0]:+.2f} 最大 {xs[-1]:+.2f}")


def cmd_summary(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            rows.append({k: (float(v) if v not in ("", None) else None) for k, v in r.items()})
    t0, t1 = rows[0]["t"], rows[-1]["t"]
    fmt = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t))
    print(f"期間 {fmt(t0)} 〜 {fmt(t1)} UTC、{len(rows)} 回")

    def pair(name, a, b, usdt=False):
        xs = []
        for r in rows:
            if r.get(a) is None or r.get(b) is None:
                continue
            va, vb = r[a], r[b]
            if usdt:  # Chainlink BTC/USD を USDT 建てに直す (÷ USDT/USD)
                if r.get("cl_eth_usdt") is None:
                    continue
                vb = vb / r["cl_eth_usdt"]
            xs.append(bp(va, vb))
        print(f"{name} (bp): {describe(xs)}")

    print("-- 差 (bp = 0.01%) --")
    pair("Binance 指数 − OKX 指数", "bn_index", "okx_index")
    pair("Binance 指数 − Bybit 指数", "bn_index", "by_index")
    pair("HL オラクル − Binance 指数", "hl_oracle", "bn_index")
    pair("Binance 指数 − Chainlink ETH (USD のまま)", "bn_index", "cl_eth_btc")
    pair("Binance 指数 − Chainlink ETH (USDT 建てに直す)", "bn_index", "cl_eth_btc", usdt=True)
    pair("Binance 指数 − Chainlink Arbitrum (USD のまま)", "bn_index", "cl_arb_btc")
    pair("Binance 指数 − Chainlink Arbitrum (USDT 建てに直す)", "bn_index", "cl_arb_btc", usdt=True)
    pair("HL オラクル − Chainlink Arbitrum (USDT 建てに直す)", "hl_oracle", "cl_arb_btc", usdt=True)
    pair("Binance マーク − Binance 指数", "bn_mark", "bn_index")
    pair("HL マーク − HL オラクル", "hl_mark", "hl_oracle")
    usdt = [r["cl_eth_usdt"] for r in rows if r.get("cl_eth_usdt")]
    if usdt:
        print(f"Chainlink USDT/USD: 最小 {min(usdt):.5f} 最大 {max(usdt):.5f}")

    print("-- 更新間隔 --")
    for f in FEEDS:
        ups = sorted({r[f + "_upd"] for r in rows if r.get(f + "_upd")})
        gaps = [b - a for a, b in zip(ups, ups[1:])]
        if gaps:
            print(f"{f}: 期間中の更新 {len(ups) - 1} 回、間隔 秒 中央 {statistics.median(gaps):.0f} "
                  f"最小 {min(gaps):.0f} 最大 {max(gaps):.0f}")
        else:
            print(f"{f}: 期間中の更新 {max(0, len(ups) - 1)} 回")
        ages = [r["t"] - r[f + "_upd"] for r in rows if r.get(f + "_upd")]
        if ages:
            print(f"  取得時点の古さ 秒: 中央 {statistics.median(ages):.0f} 最大 {max(ages):.0f}")
    # HL のオラクルが値を変えた間隔 (取得の間隔より細かくは見えない)
    ch = [r["t"] for a, r in zip(rows, rows[1:]) if a.get("hl_oracle") != r.get("hl_oracle")]
    print(f"HL オラクル: 値が変わっていた回の割合 {len(ch) / max(1, len(rows) - 1):.0%} (取得間隔ごと)")
    ch = [1 for a, r in zip(rows, rows[1:]) if a.get("bn_index") != r.get("bn_index")]
    print(f"Binance 指数: 値が変わっていた回の割合 {len(ch) / max(1, len(rows) - 1):.0%} (取得間隔ごと)")


def cmd_rounds(hours=24.0):
    """Chainlink のラウンドを latest から遡り、更新間隔と 1 回の動きを出す。"""
    for feed in ("cl_eth_btc", "cl_arb_btc"):
        chain, addr = FEEDS[feed]
        rid, px, upd = latest(feed)
        phase, agg = rid >> 64, rid & ((1 << 64) - 1)
        stop = upd - hours * 3600
        pts = [(upd, px)]
        while agg > 1:
            agg -= 1
            r = eth_call(chain, addr, SEL_GETROUND + format((phase << 64) | agg, "064x"))
            _, p, u = decode_round(r)
            if u == 0:
                break
            pts.append((u, p))
            if u < stop:
                break
            time.sleep(0.15)
        pts.sort()
        gaps = [b[0] - a[0] for a, b in zip(pts, pts[1:])]
        moves = [abs(b[1] / a[1] - 1) * 100 for a, b in zip(pts, pts[1:])]
        fmt = lambda t: time.strftime("%Y-%m-%d %H:%M", time.gmtime(t))
        print(f"{feed}: {fmt(pts[0][0])} 〜 {fmt(pts[-1][0])} UTC、更新 {len(gaps)} 回")
        if gaps:
            print(f"  間隔 秒: 中央 {statistics.median(gaps):.0f} 最小 {min(gaps)} 最大 {max(gaps)}")
            print(f"  1 回の動き %: 中央 {statistics.median(moves):.3f} 最大 {max(moves):.3f}")
            hb = sum(1 for g in gaps if g >= 0.95 * max(gaps))
            print(f"  最大間隔の 95% 以上で来た更新 (心拍で来たと見られる) {hb} 回")


if __name__ == "__main__":
    a = sys.argv[1:] or ["summary"]
    if a[0] == "sample":
        cmd_sample(*(int(x) for x in a[1:3]))
    elif a[0] == "summary":
        cmd_summary(a[1])
    elif a[0] == "rounds":
        cmd_rounds(float(a[1]) if len(a) > 1 else 24.0)
    else:
        print(__doc__)
