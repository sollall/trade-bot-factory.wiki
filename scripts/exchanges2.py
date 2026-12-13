"""取引所ページ (Upbit / Kraken / Gate / Bitget) 用: 公開 API から
上場銘柄数・24h 出来高の上位・BTC の最良気配の幅・刻み・先物の funding の間隔を読む。
標準ライブラリだけ・鍵不要・読み取りだけ。使い方: python3 -I exchanges2.py [upbit|kraken|gate|bitget]
"""
import collections
import json
import sys
import time
import urllib.request

UA = {"User-Agent": "research"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def now():
    return time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())


def spread(name, bid, ask):
    mid = (bid + ask) / 2
    print(f"{name}: bid={bid} ask={ask} 幅={ask - bid:.6g} ({(ask - bid) / mid * 1e4:.2f} bp)")


def top(rows, n=10):
    for i, (k, v) in enumerate(sorted(rows, key=lambda x: -x[1])[:n], 1):
        print(f"  {i:2d}. {k}: {v:,.0f}")


def upbit():
    print("== Upbit", now())
    ms = get("https://api.upbit.com/v1/market/all?is_details=true")
    by_q = collections.Counter(m["market"].split("-")[0] for m in ms)
    print("市場数:", dict(by_q), "合計", len(ms))
    warn = [m["market"] for m in ms if m.get("market_event", {}).get("warning")]
    caut = [m["market"] for m in ms if any(m.get("market_event", {}).get("caution", {}).values())]
    print(f"投資注意 (warning) {len(warn)}: {warn}")
    print(f"注意 (caution のどれか) {len(caut)}: {caut[:30]}")
    for q in ("KRW", "BTC", "USDT"):
        t = get(f"https://api.upbit.com/v1/ticker/all?quote_currencies={q}")
        tot = sum(x["acc_trade_price_24h"] for x in t)
        print(f"{q} 市場 24h 取引額合計 {tot:,.0f} {q} (銘柄 {len(t)})")
        top([(x["market"], x["acc_trade_price_24h"]) for x in t], 10 if q == "KRW" else 5)
        time.sleep(0.3)
    for mk in ("KRW-BTC", "USDT-BTC"):
        ob = get(f"https://api.upbit.com/v1/orderbook?markets={mk}")[0]["orderbook_units"][0]
        spread(mk, ob["bid_price"], ob["ask_price"])
        time.sleep(0.3)


def kraken():
    print("== Kraken", now())
    ap = get("https://api.kraken.com/0/public/AssetPairs")["result"]
    st = collections.Counter(v.get("status", "?") for v in ap.values())
    print("現物ペア数:", len(ap), dict(st))
    # トークン化株 (xStocks など) は既定の一覧に出ない。aclass_base を指定して別に読む
    ta = get("https://api.kraken.com/0/public/AssetPairs?aclass_base=tokenized_asset")["result"]
    print("トークン化資産のペア数:", len(ta), dict(collections.Counter(v.get("status") for v in ta.values())),
          "うち名前が xUSD で終わる:", sum(1 for v in ta.values() if v["altname"].endswith("xUSD")))
    b = ap.get("XXBTZUSD", {})
    print("XBTUSD: tick", b.get("tick_size"), "ordermin", b.get("ordermin"), "costmin", b.get("costmin"),
          "lot_decimals", b.get("lot_decimals"), "fees(taker)", b.get("fees", [])[:1],
          "fees_maker", b.get("fees_maker", [])[:1])
    tk = get("https://api.kraken.com/0/public/Ticker")["result"]
    rows = []
    for k, v in tk.items():
        if k.endswith("USD") or k.endswith("ZUSD"):
            rows.append((k, float(v["v"][1]) * float(v["p"][1])))  # 24h 出来高 × 24h VWAP
    print("USD 建てペアの 24h 出来高 (USD 換算) 上位")
    top(rows)
    d = get("https://api.kraken.com/0/public/Depth?pair=XBTUSD&count=1")["result"]
    d = next(iter(d.values()))
    spread("現物 XBT/USD", float(d["bids"][0][0]), float(d["asks"][0][0]))
    ft = get("https://futures.kraken.com/derivatives/api/v3/tickers")["tickers"]
    tags = collections.Counter(t.get("tag") for t in ft)
    print("Futures の銘柄:", len(ft), dict(tags))
    perp = [t for t in ft if t.get("tag") == "perpetual"]
    print("perp の 24h 出来高 (volumeQuote) 上位")
    top([(t["symbol"], float(t.get("volumeQuote") or 0)) for t in perp])
    x = next(t for t in ft if t["symbol"] == "PF_XBTUSD")
    spread("PF_XBTUSD", x["bid"], x["ask"])
    print("PF_XBTUSD fundingRate", x.get("fundingRate"), "relativeFundingRate", x.get("relativeFundingRate"))
    h = get("https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD")["rates"]
    ts = [r["timestamp"] for r in h[-6:]]
    print("funding 履歴の最後の時刻:", ts)
    rel = [float(r["relativeFundingRate"]) for r in h[-24 * 90:]]
    if rel:
        avg = sum(rel) / len(rel)
        print(f"PF_XBTUSD 直近 {len(rel)} 回 (1 時間ごと): 平均 {avg*100:+.5f}%/回 年率 {avg*24*365*100:+.2f}% "
              f"負の割合 {sum(r < 0 for r in rel)/len(rel)*100:.1f}% ({h[-len(rel)]['timestamp']} 〜)")
    ins = get("https://futures.kraken.com/derivatives/api/v3/instruments")["instruments"]
    xi = next(i for i in ins if i["symbol"] == "PF_XBTUSD")
    print("PF_XBTUSD instruments:", {k: xi.get(k) for k in
          ("tickSize", "contractSize", "contractValueTradePrecision", "maxPositionSize", "retailMarginLevels")
          if k in xi and k != "retailMarginLevels"}, "marginLevels[0]", (xi.get("marginLevels") or [None])[0])


def gate():
    print("== Gate", now())
    ps = get("https://api.gateio.ws/api/v4/spot/currency_pairs")
    st = collections.Counter(p.get("trade_status") for p in ps)
    q = collections.Counter(p["quote"] for p in ps if p.get("trade_status") == "tradable")
    print("現物ペア数:", len(ps), dict(st), "取引できるペアの建て通貨:", q.most_common(5))
    b = next(p for p in ps if p["id"] == "BTC_USDT")
    print("BTC_USDT:", {k: b.get(k) for k in ("fee", "min_base_amount", "min_quote_amount", "amount_precision", "precision")})
    tk = get("https://api.gateio.ws/api/v4/spot/tickers")
    usdt = [(t["currency_pair"], float(t.get("quote_volume") or 0)) for t in tk if t["currency_pair"].endswith("_USDT")]
    print(f"USDT 建て 24h 出来高合計 {sum(v for _, v in usdt):,.0f} USDT")
    top(usdt)
    small = sum(1 for _, v in usdt if v < 10000)
    print(f"USDT 建てで 24h 出来高 1 万 USDT 未満: {small} / {len(usdt)}")
    ob = get("https://api.gateio.ws/api/v4/spot/order_book?currency_pair=BTC_USDT&limit=1")
    spread("現物 BTC_USDT", float(ob["bids"][0][0]), float(ob["asks"][0][0]))
    cs = get("https://api.gateio.ws/api/v4/futures/usdt/contracts")
    iv = collections.Counter(c.get("funding_interval") for c in cs)
    print("USDT 先物の銘柄:", len(cs), "funding 間隔 (秒) の分布:", dict(iv),
          "in_delisting:", sum(1 for c in cs if c.get("in_delisting")))
    c = next(c for c in cs if c["name"] == "BTC_USDT")
    print("BTC_USDT 先物:", {k: c.get(k) for k in ("funding_interval", "funding_rate", "funding_cap_ratio",
          "order_price_round", "quanto_multiplier", "order_size_min", "leverage_max", "maker_fee_rate",
          "taker_fee_rate", "maintenance_rate", "interest_rate")})
    ft = get("https://api.gateio.ws/api/v4/futures/usdt/tickers")
    print("USDT 先物 24h 出来高 (volume_24h_quote) 上位")
    top([(t["contract"], float(t.get("volume_24h_quote") or 0)) for t in ft])
    ob = get("https://api.gateio.ws/api/v4/futures/usdt/order_book?contract=BTC_USDT&limit=1")
    spread("先物 BTC_USDT", float(ob["bids"][0]["p"]), float(ob["asks"][0]["p"]))
    h = get("https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract=BTC_USDT&limit=1000")
    r = [float(x["r"]) for x in h]
    if r:
        avg = sum(r) / len(r)
        print(f"BTC_USDT funding 直近 {len(r)} 回: 平均 {avg*100:+.5f}%/回 年率 {avg*3*365*100:+.2f}% "
              f"負の割合 {sum(x < 0 for x in r)/len(r)*100:.1f}% "
              f"({time.strftime('%Y-%m-%d', time.gmtime(h[-1]['t']))}〜{time.strftime('%Y-%m-%d', time.gmtime(h[0]['t']))})")


def bitget():
    print("== Bitget", now())
    ss = get("https://api.bitget.com/api/v2/spot/public/symbols")["data"]
    st = collections.Counter(s.get("status") for s in ss)
    print("現物ペア数:", len(ss), dict(st))
    b = next(s for s in ss if s["symbol"] == "BTCUSDT")
    print("BTCUSDT 現物:", {k: b.get(k) for k in ("minTradeAmount", "minTradeUSDT", "pricePrecision",
          "quantityPrecision", "makerFeeRate", "takerFeeRate")})
    # rSPY・rNVDA のような r + 大文字の銘柄はトークン化株 (rToken)。出来高の値が桁違いに大きいので分けて見る
    rtok = {s["symbol"] for s in ss if len(s["baseCoin"]) > 1 and s["baseCoin"][0] == "r" and s["baseCoin"][1].isupper()}
    print("うち rToken:", len(rtok), "それ以外:", len(ss) - len(rtok))
    tk = get("https://api.bitget.com/api/v2/spot/market/tickers")["data"]
    usdt = [(t["symbol"], float(t.get("usdtVolume") or 0)) for t in tk if t["symbol"].endswith("USDT")]
    print(f"rToken の 24h usdtVolume 合計 {sum(v for k, v in usdt if k in rtok):,.0f} (API の値のまま)")
    usdt = [x for x in usdt if x[0] not in rtok]
    print(f"rToken を除く現物 USDT 建て 24h 出来高合計 {sum(v for _, v in usdt):,.0f} USDT")
    top(usdt)
    ob = get("https://api.bitget.com/api/v2/spot/market/orderbook?symbol=BTCUSDT&limit=1")["data"]
    spread("現物 BTCUSDT", float(ob["bids"][0][0]), float(ob["asks"][0][0]))
    cs = get("https://api.bitget.com/api/v2/mix/market/contracts?productType=USDT-FUTURES")["data"]
    iv = collections.Counter(c.get("fundInterval") for c in cs)
    print("USDT 先物の銘柄:", len(cs), "funding 間隔 (時間) の分布:", dict(iv),
          "status:", dict(collections.Counter(c.get("symbolStatus") for c in cs)),
          "isRwa=YES:", sum(1 for c in cs if c.get("isRwa") == "YES"))
    ft = get("https://api.bitget.com/api/v2/mix/market/tickers?productType=USDT-FUTURES")["data"]
    print("USDT 先物 24h 出来高 (usdtVolume) 上位")
    top([(t["symbol"], float(t.get("usdtVolume") or 0)) for t in ft])
    x = next(t for t in ft if t["symbol"] == "BTCUSDT")
    spread("先物 BTCUSDT", float(x["bidPr"]), float(x["askPr"]))
    fr = get("https://api.bitget.com/api/v2/mix/market/current-fund-rate?symbol=BTCUSDT&productType=USDT-FUTURES")["data"]
    print("BTCUSDT current-fund-rate:", fr)
    rows = []
    for page in range(1, 4):
        d = get("https://api.bitget.com/api/v2/mix/market/history-fund-rate?symbol=BTCUSDT"
                f"&productType=USDT-FUTURES&pageSize=100&pageNo={page}")["data"]
        if not d:
            break
        rows += d
        time.sleep(0.3)
    r = [float(x["fundingRate"]) for x in rows]
    if r:
        avg = sum(r) / len(r)
        t0 = time.strftime("%Y-%m-%d", time.gmtime(int(rows[-1]["fundingTime"]) / 1000))
        t1 = time.strftime("%Y-%m-%d", time.gmtime(int(rows[0]["fundingTime"]) / 1000))
        print(f"BTCUSDT funding 直近 {len(r)} 回: 平均 {avg*100:+.5f}%/回 年率 {avg*3*365*100:+.2f}% "
              f"負の割合 {sum(v < 0 for v in r)/len(r)*100:.1f}% ({t0}〜{t1})")


if __name__ == "__main__":
    names = sys.argv[1:] or ["upbit", "kraken", "gate", "bitget"]
    for n in names:
        try:
            globals()[n]()
        except Exception as e:  # 1 つ落ちても残りは測る
            print(n, "error:", repr(e))
        print()
