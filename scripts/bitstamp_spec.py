"""Bitstamp のページ用: 公開 API (www.bitstamp.net/api/v2) から
銘柄数 (現物・無期限先物)、建て通貨、最小注文額、成行の可否、24h 出来高の上位、
BTC の最良気配の幅、無期限先物の証拠金の段と funding の履歴、足をどこまで遡れるかを読む。
標準ライブラリだけ・鍵不要・読み取りだけ。使い方: python3 -I bitstamp_spec.py
"""
import collections
import datetime as dt
import json
import time
import urllib.request

BASE = "https://www.bitstamp.net/api/v2"
UA = {"User-Agent": "research"}


def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ts(t):
    return dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def main():
    print("取得:", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
    markets = get("/markets/")
    c = collections.Counter((m["market_type"], m["counter_currency"]) for m in markets)
    print("市場の数:", len(markets), dict(c))
    st = collections.Counter(
        (m["trading"], m["matching"], m["instant_and_market_orders"]) for m in markets
    )
    print("状態 (trading, matching, 成行):", dict(st))
    mins = collections.Counter(float(m["minimum_order_value"]) for m in markets if m["counter_currency"] in ("USD", "EUR", "GBP"))
    print("最小注文額 (USD/EUR/GBP 建て):", dict(mins))
    for m in markets:
        if m["market_symbol"] in ("btcusd", "btceur", "btcgbp", "ethusd", "btcusd-perp"):
            print(" ", {k: m.get(k) for k in ("market_symbol", "base_decimals", "counter_decimals", "minimum_order_value",
                                               "minimum_order_amount", "maximum_order_amount", "max_leverage")})
    print("無期限先物:")
    for m in markets:
        if m["market_type"] == "PERPETUAL":
            print("  %-16s %-11s 最大 %sx  価格の小数 %s  市場時間あり=%s" % (
                m["market_symbol"], m.get("asset_class"), m.get("max_leverage"), m["counter_decimals"], m.get("has_market_hours")))

    tick = get("/ticker/")
    px = {t["market"].split("/")[0]: float(t["last"] or 0) for t in tick if t["market"].endswith("/USD")}
    px.update(USD=1.0, RLUSD=1.0)
    px.setdefault("EURC", px.get("EUR", 1.0))
    px.setdefault("EURCV", px.get("EUR", 1.0))
    rows = []
    for t in tick:
        b, q = t["market"].replace("-PERP", "").split("/")
        v = float(t["volume"] or 0) * float(t["vwap"] or t["last"] or 0) * px.get(q, 0)
        rows.append((v, t["market"], t["market_type"]))
    rows.sort(reverse=True)
    for kind in ("SPOT", "PERPETUAL"):
        tot = sum(r[0] for r in rows if r[2] == kind)
        print(f"{kind} 24h 出来高 合計 {tot / 1e6:.1f}M USD")
    for v, name, _ in rows[:12]:
        print(f"  {name:16s} {v / 1e6:8.2f}M")

    for sym in ("btcusd", "btcusd-perp"):
        ob = get(f"/order_book/{sym}/")
        bid, ask = float(ob["bids"][0][0]), float(ob["asks"][0][0])
        print(f"{sym}: {bid} / {ask} 幅 {ask - bid:.4g} ({(ask - bid) / ((ask + bid) / 2) * 1e4:.2f} bp)")

    tiers = get("/margin_tiers/")
    for x in tiers:
        if x["market"] == "BTC/USD-PERP":
            for t in x["tiers"]:
                print("  段", t["tier"], t["size_limit_low"], t["size_limit_high"], t["max_leverage"],
                      t["initial_margin_rate"], t["maintenance_margin_rate"], t["close_out_margin_rate"])

    for sym in ("btcusd-perp", "ethusd-perp", "solusd-perp"):
        h = get(f"/funding_rate_history/{sym}/")["funding_rate_history"]
        fr = [float(r["funding_rate"]) for r in h]
        gaps = collections.Counter(int(b["timestamp"]) - int(a["timestamp"]) for a, b in zip(h, h[1:]))
        print(f"{sym}: {len(fr)} 回 {ts(h[0]['timestamp'])}〜{ts(h[-1]['timestamp'])} 間隔 {gaps.most_common(1)}"
              f" 平均 {sum(fr) / len(fr) * 100:.5f}% マイナス {sum(f < 0 for f in fr) / len(fr):.0%}"
              f" ゼロ {sum(f == 0 for f in fr) / len(fr):.0%}")
        print("   現在:", get(f"/funding_rate/{sym}/"))

    # 足: start から limit 本ぶんの窓の中にある足が返る。古い start で最初の足を探す。
    for sym, step, start in (("btcusd", 86400, 1293840000), ("btcusd", 60, 1314000000),
                             ("btceur", 86400, 1420070400), ("btcgbp", 86400, 1577836800),
                             ("btcusd-perp", 86400, 1704067200), ("btcusd", 60, None)):
        q = f"/ohlc/{sym}/?step={step}&limit=1000" + (f"&start={start}" if start else "")
        o = get(q)["data"]["ohlc"]
        print(f"足 {sym} step={step} start={start}: {len(o)} 本",
              (ts(o[0]["timestamp"]) + "〜" + ts(o[-1]["timestamp"])) if o else "")


if __name__ == "__main__":
    main()
