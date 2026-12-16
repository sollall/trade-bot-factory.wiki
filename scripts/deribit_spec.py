"""Deribit の仕様と実績を公開 API (鍵なし・読み取りだけ) で集める。

使い方: python3 -I scripts/deribit_spec.py
- 銘柄の数 (通貨・種類ごと)、主要銘柄の刻み・最小・料率の欄
- BTC-PERPETUAL の funding の履歴 (1 時間ごとの行、直近 180 日)
- DVOL 指数 (BTC・ETH、日足、直近 365 日)
- オプションの建玉と出来高のプット・コール比 (BTC・ETH)
- 板の厚さ (BTC-PERPETUAL と BTC オプションの数本)
標準ライブラリだけ。
"""

import json
import statistics
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

BASE = "https://www.deribit.com/api/v2/public/"


def get(method, **params):
    url = BASE + method + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "wiki-research"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    # ticker と get_order_book は鍵なしだと IP ごとに 1 秒 1 回 (瞬間 5 回) の別枠がある
    time.sleep(1.1 if method in ("ticker", "get_order_book") else 0.15)
    if "error" in body:
        raise RuntimeError(f"{method}: {body['error']}")
    return body["result"]


def ts(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def pct(x):
    return f"{x * 100:+.4f}%"


def instruments():
    print("## 銘柄の数 (取引中)")
    for cur in ("BTC", "ETH", "USDC", "USDT", "EURR"):
        try:
            rows = get("get_instruments", currency=cur, expired="false")
        except Exception as e:  # noqa: BLE001
            print(cur, "error", e)
            continue
        c = Counter()
        for r in rows:
            k = r["kind"]
            if k == "future" and r.get("settlement_period") == "perpetual":
                k = "perpetual"
            c[k] += 1
        print(cur, len(rows), dict(c))
    print()


def show_instrument(name):
    r = get("get_instrument", instrument_name=name)
    keys = ("kind", "instrument_type", "contract_size", "tick_size", "tick_size_steps",
            "min_trade_amount", "maker_commission", "taker_commission", "block_trade_commission",
            "max_leverage", "max_liquidation_commission", "settlement_currency", "settlement_period")
    print(name, {k: r.get(k) for k in keys if k in r})


def specs():
    print("## 主要銘柄の欄")
    for n in ("BTC-PERPETUAL", "ETH-PERPETUAL", "BTC_USDC-PERPETUAL", "ETH_USDC-PERPETUAL",
              "SOL_USDC-PERPETUAL"):
        try:
            show_instrument(n)
        except Exception as e:  # noqa: BLE001
            print(n, "error", e)
    for cur in ("BTC", "ETH"):
        fut = [r for r in get("get_instruments", currency=cur, kind="future", expired="false")
               if r.get("settlement_period") != "perpetual"]
        fut.sort(key=lambda r: r["expiration_timestamp"])
        print(cur, "期限付き先物:", [r["instrument_name"] for r in fut])
        if fut:
            show_instrument(fut[-1]["instrument_name"])
        opts = get("get_instruments", currency=cur, kind="option", expired="false")
        exps = sorted({r["expiration_timestamp"] for r in opts})
        print(cur, "オプションの満期の数", len(exps), "最初", ts(exps[0]), "最後", ts(exps[-1]),
              "settlement_period", dict(Counter(r["settlement_period"] for r in opts)))
        show_instrument(opts[0]["instrument_name"])
    print()


def funding(days=180):
    print(f"## BTC-PERPETUAL の funding (直近 {days} 日、1 時間ごとの行)")
    end = int(time.time() * 1000)
    start = end - days * 86400_000
    rows = {}
    t = start
    while t < end:
        e = min(t + 30 * 86400_000, end)
        for r in get("get_funding_rate_history", instrument_name="BTC-PERPETUAL",
                     start_timestamp=t, end_timestamp=e):
            rows[r["timestamp"]] = r
        t = e
    rs = [rows[k] for k in sorted(rows)]
    h1 = [r["interest_1h"] for r in rs]
    print("行数", len(rs), ts(rs[0]["timestamp"]), "〜", ts(rs[-1]["timestamp"]))
    print("1 時間あたり: 平均", pct(statistics.mean(h1)), "最大", pct(max(h1)), "最小", pct(min(h1)),
          "マイナスの割合", f"{sum(x < 0 for x in h1) / len(h1):.1%}",
          "0 ちょうど", f"{sum(x == 0 for x in h1) / len(h1):.1%}")
    h8 = [r["interest_8h"] for r in rs]
    print("interest_8h: 平均", pct(statistics.mean(h8)), "最大", pct(max(h8)), "最小", pct(min(h8)),
          "0 ちょうど", f"{sum(x == 0 for x in h8) / len(h8):.1%}",
          "|x|<=0.025%", f"{sum(abs(x) <= 0.00025 for x in h8) / len(h8):.1%}")
    m = statistics.mean(h1)
    print("8 時間換算の平均", pct(m * 8), "年率換算 (単純)", f"{m * 24 * 365 * 100:+.2f}%")
    # 日ごとの合計
    days_sum = {}
    for r in rs:
        d = ts(r["timestamp"])[:10]
        days_sum[d] = days_sum.get(d, 0) + r["interest_1h"]
    ds = list(days_sum.values())
    print("1 日の合計: 最大", pct(max(ds)), "最小", pct(min(ds)),
          "マイナスの日の割合", f"{sum(x < 0 for x in ds) / len(ds):.1%}")
    # 月ごと
    mon = {}
    for r in rs:
        mon.setdefault(ts(r["timestamp"])[:7], []).append(r["interest_1h"])
    for k, v in mon.items():
        print(" ", k, "1 時間平均", pct(statistics.mean(v)), "年率", f"{statistics.mean(v) * 8760 * 100:+.2f}%")
    tk = get("ticker", instrument_name="BTC-PERPETUAL")
    print("いま: current_funding", pct(tk["current_funding"]), "funding_8h", pct(tk["funding_8h"]),
          "mark", tk["mark_price"], "index", tk["index_price"], "OI(USD)", tk["open_interest"],
          "24h 変化", tk["stats"]["price_change"], "%", "高値", tk["stats"]["high"], "安値", tk["stats"]["low"])
    print()


def dvol(days=365):
    print(f"## DVOL (日足、直近 {days} 日)")
    end = int(time.time() * 1000)
    for cur in ("BTC", "ETH"):
        res = get("get_volatility_index_data", currency=cur, start_timestamp=end - days * 86400_000,
                  end_timestamp=end, resolution="1D")
        data = res["data"]
        closes = [d[4] for d in data]
        hi = max(data, key=lambda d: d[2])
        lo = min(data, key=lambda d: d[3])
        print(cur, "本数", len(data), ts(data[0][0]), "〜", ts(data[-1][0]),
              "いま", closes[-1], "平均(終値)", round(statistics.mean(closes), 1),
              "中央値", round(statistics.median(closes), 1),
              "最高", hi[2], ts(hi[0])[:10], "最低", lo[3], ts(lo[0])[:10],
              "continuation", res.get("continuation"))
        hv = get("get_historical_volatility", currency=cur)
        print(cur, "実現ボラ (Deribit の get_historical_volatility の最後)", hv[-1][1], ts(hv[-1][0]))
    print()


def putcall():
    print("## オプションのプット・コール (いまの建玉と 24 時間の出来高、単位は原資産の枚数)")
    for cur in ("BTC", "ETH"):
        rows = get("get_book_summary_by_currency", currency=cur, kind="option")
        oi = {"C": 0.0, "P": 0.0}
        vol = {"C": 0.0, "P": 0.0}
        for r in rows:
            side = r["instrument_name"][-1]
            oi[side] += r.get("open_interest") or 0
            vol[side] += r.get("volume") or 0
        print(cur, "銘柄", len(rows), "建玉 call", round(oi["C"]), "put", round(oi["P"]),
              "P/C", round(oi["P"] / oi["C"], 3),
              "出来高 call", round(vol["C"]), "put", round(vol["P"]),
              "P/C", round(vol["P"] / vol["C"], 3) if vol["C"] else None)
        # 満期ごとの建玉
        byexp = {}
        for r in rows:
            exp = r["instrument_name"].split("-")[1]
            byexp[exp] = byexp.get(exp, 0) + (r.get("open_interest") or 0)
        top = sorted(byexp.items(), key=lambda kv: -kv[1])[:4]
        print(cur, "建玉の多い満期", [(k, round(v)) for k, v in top])
        # 板に気配がある銘柄の割合
        both = sum(1 for r in rows if r.get("bid_price") and r.get("ask_price"))
        none_ = sum(1 for r in rows if not r.get("bid_price") and not r.get("ask_price"))
        print(cur, "買い売り両方の気配あり", both, "どちらも無し", none_)
    print()


def depth_usd(book, mid, band):
    bid = sum(p * a for p, a in book["bids"] if p >= mid * (1 - band))
    ask = sum(p * a for p, a in book["asks"] if p <= mid * (1 + band))
    return bid, ask


def books():
    print("## 板の厚さ")
    b = get("get_order_book", instrument_name="BTC-PERPETUAL", depth=1000)
    mid = (b["best_bid_price"] + b["best_ask_price"]) / 2
    for band in (0.0005, 0.001, 0.005):
        # BTC-PERPETUAL の amount は USD 建て (1 枚 10 USD、amount は USD の額)
        bid = sum(a for p, a in b["bids"] if p >= mid * (1 - band))
        ask = sum(a for p, a in b["asks"] if p <= mid * (1 + band))
        print(f"BTC-PERPETUAL ±{band:.2%} 以内: 買い {bid:,.0f} USD / 売り {ask:,.0f} USD")
    print("BTC-PERPETUAL 最良気配の幅", b["best_ask_price"] - b["best_bid_price"], "mid", mid, ts(b["timestamp"]))
    # オプション: 満期を近い順に、ATM 付近のコールとプット
    opts = get("get_instruments", currency="BTC", kind="option", expired="false")
    idx = get("get_index_price", index_name="btc_usd")["index_price"]
    exps = sorted({r["expiration_timestamp"] for r in opts})
    picks = []
    for e in (exps[0], exps[min(2, len(exps) - 1)], exps[min(len(exps) // 2, len(exps) - 1)], exps[-1]):
        same = [r for r in opts if r["expiration_timestamp"] == e]
        atm = min(same, key=lambda r: abs(r["strike"] - idx))
        far = min(same, key=lambda r: abs(r["strike"] - idx * 0.8))
        picks.append(atm["instrument_name"])
        picks.append(atm["instrument_name"][:-1] + "P")
        picks.append(far["instrument_name"][:-1] + "P")
    print("指数", idx)
    for n in dict.fromkeys(picks):
        try:
            ob = get("get_order_book", instrument_name=n, depth=20)
        except Exception as e:  # noqa: BLE001
            print(n, "error", e)
            continue
        bb, ba = ob.get("best_bid_price"), ob.get("best_ask_price")
        mk = ob.get("mark_price")
        spread = (ba - bb) if bb and ba else None
        rel = (spread / mk) if spread and mk else None
        bid_amt = sum(a for _, a in ob["bids"])
        ask_amt = sum(a for _, a in ob["asks"])
        print(n, "mark", mk, "(BTC)", "bid", bb, "ask", ba, "幅/mark", f"{rel:.1%}" if rel else None,
              "最良の枚数", ob.get("best_bid_amount"), "/", ob.get("best_ask_amount"),
              "20 本の合計枚数", round(bid_amt, 1), "/", round(ask_amt, 1),
              "IV(mark)", ob.get("mark_iv"), "建玉", ob.get("open_interest"))
    print()


def main():
    print("取得", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    instruments()
    specs()
    funding()
    dvol()
    putcall()
    books()


if __name__ == "__main__":
    main()
