"""GMO コインと bitbank のページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

測るもの:
- 銘柄ごとの最小注文・数量の刻み・価格の刻み・手数料 (maker / taker)。表は Markdown で出す
- 24 時間の出来高 (円換算 = 出来高 × 最終価格) と、最良気配の幅 (bp)
- 主な銘柄の板の厚さ (仲値 ±0.1% / ±0.5% の中の数量)
- bitbank の状態 (status の min_amount、circuit_break_info の mode)・GMO の status

python3 -I scripts/jp_exchange_specs.py
"""
import datetime
import json
import time
import urllib.request

UA = {"User-Agent": "research"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def pct(x):
    return f"{float(x) * 100:+.2f}%".replace("+0.00%", "0%")


def bp(bid, ask):
    mid = (bid + ask) / 2
    return (ask - bid) / mid * 1e4 if mid else float("nan")


def depth(bids, asks, w):
    """bids / asks: [(価格, 数量)]。仲値から ±w の中の数量 (買い, 売り)。"""
    mid = (bids[0][0] + asks[0][0]) / 2
    b = sum(q for p, q in bids if p >= mid * (1 - w))
    a = sum(q for p, q in asks if p <= mid * (1 + w))
    return b, a


def gmo():
    print("## GMO コイン")
    print("status:", get("https://api.coin.z.com/public/v1/status")["data"])
    sym = get("https://api.coin.z.com/public/v1/symbols")["data"]
    tick = {t["symbol"]: t for t in get("https://api.coin.z.com/public/v1/ticker")["data"]}
    spot = [s for s in sym if "_" not in s["symbol"]]
    lev = [s for s in sym if "_" in s["symbol"]]
    print(f"現物 {len(spot)} 銘柄、レバレッジ {len(lev)} 銘柄")
    for title, rows in (("現物", spot), ("レバレッジ", lev)):
        print(f"\n{title}\n")
        print("| 銘柄 | 最小数量 | 数量の刻み | 1 回の最大 | 価格の刻み (円) | maker | taker | 24h 出来高 (億円) | 気配の幅 (bp) |")
        print("|---|---|---|---|---|---|---|---|---|")
        out = []
        for s in rows:
            t = tick.get(s["symbol"], {})
            try:
                last = float(t["last"])
                jpy = float(t["volume"]) * last
                w = bp(float(t["bid"]), float(t["ask"]))
            except (KeyError, ValueError, TypeError):
                jpy, w = 0.0, float("nan")
            out.append((jpy, s, w))
        out.sort(key=lambda x: -x[0])
        for jpy, s, w in out:
            print(f"| {s['symbol']} | {s['minOrderSize']} | {s['sizeStep']} | {s['maxOrderSize']} | {s['tickSize']} |"
                  f" {pct(s['makerFee'])} | {pct(s['takerFee'])} | {jpy / 1e8:.2f} | {w:.1f} |")
        print(f"\n{title}の 24h 出来高の合計: {sum(x[0] for x in out) / 1e8:.1f} 億円")
    print()
    for sym_ in ("BTC", "ETH", "XRP", "BTC_JPY"):
        ob = get(f"https://api.coin.z.com/public/v1/orderbooks?symbol={sym_}")["data"]
        bids = [(float(x["price"]), float(x["size"])) for x in ob["bids"]]
        asks = [(float(x["price"]), float(x["size"])) for x in ob["asks"]]
        b1, a1 = depth(bids, asks, 0.001)
        b5, a5 = depth(bids, asks, 0.005)
        print(f"板 {sym_}: 最良 {bids[0][0]:,} / {asks[0][0]:,} 幅 {bp(bids[0][0], asks[0][0]):.1f}bp,"
              f" ±0.1% 買 {b1:.4g} 売 {a1:.4g}, ±0.5% 買 {b5:.4g} 売 {a5:.4g} (板の件数 {len(bids)}/{len(asks)})")
        time.sleep(0.5)


def bitbank():
    print("\n## bitbank")
    pairs = get("https://api.bitbank.cc/v1/spot/pairs")["data"]["pairs"]
    status = {s["pair"]: s for s in get("https://api.bitbank.cc/v1/spot/status")["data"]["statuses"]}
    tick = {t["pair"]: t for t in get("https://public.bitbank.cc/tickers")["data"]}
    print(f"ペア {len(pairs)} (有効 {sum(1 for p in pairs if p['is_enabled'])})、"
          f"status が NORMAL 以外: {[(k, v['status']) for k, v in status.items() if v['status'] != 'NORMAL']}")
    stops = [p["name"] for p in pairs if any(v is True for k, v in p.items() if k.startswith("stop_"))]
    print("停止フラグが立っているペア:", stops)
    fees = {}
    for p in pairs:
        fees.setdefault((p["maker_fee_rate_quote"], p["taker_fee_rate_quote"]), []).append(p["name"])
    for k, v in fees.items():
        print(f"手数料 maker {pct(k[0])} / taker {pct(k[1])}: {len(v)} ペア {v[:8]}{' ...' if len(v) > 8 else ''}")
    interest = {(p["margin_long_interest"], p["margin_short_interest"]) for p in pairs if p.get("margin_long_interest")}
    margin = [p["name"] for p in pairs if p.get("margin_long_interest")]
    print(f"信用の利息 (買い, 売り): {interest} / 信用のあるペア {len(margin)}: {margin}")
    print("\n| ペア | 最小数量 (status の min_amount) | 数量の桁 | 価格の桁 | 指値の最大 | 成行の最大 | maker | taker | 24h 出来高 (億円) | 気配の幅 (bp) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    out = []
    for p in pairs:
        t = tick.get(p["name"], {})
        try:
            jpy = float(t["vol"]) * float(t["last"])
            w = bp(float(t["buy"]), float(t["sell"]))
        except (KeyError, ValueError, TypeError):
            jpy, w = 0.0, float("nan")
        out.append((jpy, p, w))
    out.sort(key=lambda x: -x[0])
    for jpy, p, w in out:
        st = status.get(p["name"], {})
        print(f"| {p['name']} | {p['unit_amount']} ({st.get('min_amount', '-')}) | {p['amount_digits']} | {p['price_digits']} |"
              f" {p['limit_max_amount']} | {p['market_max_amount']} | {pct(p['maker_fee_rate_quote'])} |"
              f" {pct(p['taker_fee_rate_quote'])} | {jpy / 1e8:.2f} | {w:.1f} |")
    jpy_pairs = [x for x in out if x[1]["quote_asset"] == "jpy"]
    print(f"\n円建て {len(jpy_pairs)} ペアの 24h 出来高の合計: {sum(x[0] for x in jpy_pairs) / 1e8:.1f} 億円"
          f" (円建て以外 {len(out) - len(jpy_pairs)} ペアは円換算せず除外)")
    print()
    for pair in ("btc_jpy", "eth_jpy", "xrp_jpy"):
        d = get(f"https://public.bitbank.cc/{pair}/depth")["data"]
        bids = [(float(p), float(q)) for p, q in d["bids"]]
        asks = [(float(p), float(q)) for p, q in d["asks"]]
        b1, a1 = depth(bids, asks, 0.001)
        b5, a5 = depth(bids, asks, 0.005)
        cb = get(f"https://public.bitbank.cc/{pair}/circuit_break_info")["data"]
        print(f"板 {pair}: 最良 {bids[0][0]:,} / {asks[0][0]:,} 幅 {bp(bids[0][0], asks[0][0]):.1f}bp,"
              f" ±0.1% 買 {b1:.4g} 売 {a1:.4g}, ±0.5% 買 {b5:.4g} 売 {a5:.4g} / CB mode {cb.get('mode')}"
              f" 上限 {cb.get('upper_trigger_price')} 下限 {cb.get('lower_trigger_price')}")
        time.sleep(0.5)


if __name__ == "__main__":
    print("取得:", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    gmo()
    bitbank()
