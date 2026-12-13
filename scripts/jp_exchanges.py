"""国内取引所 (Coincheck・BitTrade) のページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

測るもの:
- 板 (取引所形式) で売買できる銘柄の一覧と状態
- BTC/JPY・ETH/JPY の最良気配の幅、仲値 ±0.1% / ±0.5% の中の厚さ、24 時間の出来高
- 海外の価格 (Binance の USDT 建て × USD/JPY) との差

USD/JPY は ECB の参照レート (frankfurter.app、1 日 1 回の値)。週末や夜は古い値になるので、
海外との差は目安でしかない。USDT と USD のずれも混ざる。

SBI VC トレードは公開 API が無い (公式 FAQ「今後、公開を予定」) ので、ここでは測らない。

python3 -I scripts/jp_exchanges.py              # 1 回
python3 -I scripts/jp_exchanges.py 3 60         # 60 秒おきに 3 回
"""
import datetime
import json
import sys
import time
import urllib.request

UA = {"User-Agent": "research"}
JST = datetime.timezone(datetime.timedelta(hours=9))


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def safe(name, fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] 取得失敗: {e}")
        return None


def now():
    t = datetime.datetime.now(datetime.timezone.utc)
    return f"{t:%Y-%m-%d %H:%M:%S} UTC / {t.astimezone(JST):%Y-%m-%d %H:%M:%S} JST"


def book_stats(bids, asks):
    """bids / asks は [(価格, 数量)] (良い順)。"""
    bb, ba = bids[0][0], asks[0][0]
    mid = (bb + ba) / 2
    out = {"bid": bb, "ask": ba, "spread_jpy": ba - bb, "spread_bps": (ba - bb) / mid * 1e4, "mid": mid}
    for w in (0.001, 0.005):
        bq = sum(q for p, q in bids if p >= mid * (1 - w))
        aq = sum(q for p, q in asks if p <= mid * (1 + w))
        out[f"bid_qty_{w}"] = bq
        out[f"ask_qty_{w}"] = aq
        out[f"bid_jpy_{w}"] = sum(p * q for p, q in bids if p >= mid * (1 - w))
        out[f"ask_jpy_{w}"] = sum(p * q for p, q in asks if p <= mid * (1 + w))
    out["levels"] = (len(bids), len(asks))
    out["deepest"] = (bids[-1][0] / mid - 1, asks[-1][0] / mid - 1)
    return out


def show(name, s, vol, ref):
    print(f"  {name}: bid {s['bid']:,.0f} / ask {s['ask']:,.0f}  幅 {s['spread_jpy']:,.0f} 円 ({s['spread_bps']:.1f} bps)")
    for w in (0.001, 0.005):
        print(f"    仲値 ±{w*100:.1f}% の中: 買い {s[f'bid_qty_{w}']:.4f} ({s[f'bid_jpy_{w}']/1e4:,.0f} 万円)"
              f" / 売り {s[f'ask_qty_{w}']:.4f} ({s[f'ask_jpy_{w}']/1e4:,.0f} 万円)")
    print(f"    返ってきた板の段数 買い {s['levels'][0]} / 売り {s['levels'][1]}、"
          f"いちばん遠い段 {s['deepest'][0]*100:+.2f}% / {s['deepest'][1]*100:+.2f}%")
    if vol is not None:
        print(f"    24h 出来高 {vol:,.4f} (約 {vol*s['mid']/1e8:,.2f} 億円)")
    if ref:
        print(f"    海外 (Binance × USD/JPY) {ref:,.0f} 円との差: 仲値 {(s['mid']/ref-1)*100:+.2f}%")


# ---- Coincheck ----

def coincheck_pairs():
    st = get("https://coincheck.com/api/exchange_status")["exchange_status"]
    av = [x["pair"] for x in st if x["status"] == "available"]
    other = [(x["pair"], x["status"]) for x in st if x["status"] != "available"]
    print(f"Coincheck 取引所の銘柄 {len(st)} 件 (available {len(av)}): {', '.join(av)}")
    print(f"  available 以外: {other}")


def coincheck(pair):
    ob = get(f"https://coincheck.com/api/order_books?pair={pair}")
    bids = [(float(p), float(q)) for p, q in ob["bids"]]
    asks = [(float(p), float(q)) for p, q in ob["asks"]]
    tk = get(f"https://coincheck.com/api/ticker?pair={pair}")
    return book_stats(bids, asks), float(tk["volume"])


# ---- BitTrade ----

def bittrade_pairs():
    d = get("https://api-cloud.bittrade.co.jp/v1/common/symbols")["data"]
    on = sorted(x["symbol"] for x in d if x["state"] == "online")
    print(f"BitTrade 取引所の銘柄 {len(d)} 件 (online {len(on)}): {', '.join(on)}")
    print(f"  online 以外: {sorted((x['symbol'], x['state']) for x in d if x['state'] != 'online')}")
    print(f"  tags=zerofee: {sorted(x['symbol'] for x in d if x['state'] == 'online' and x.get('tags') == 'zerofee')}")
    for x in d:
        if x["symbol"] in ("btcjpy", "ethjpy"):
            keys = ("price-precision", "amount-precision", "min-order-amt", "max-order-amt", "min-order-value",
                    "sell-market-max-order-amt", "buy-market-max-order-value", "buy-limit-must-less-than",
                    "sell-limit-must-greater-than", "api-trading", "tags")
            print(f"  {x['symbol']}: " + ", ".join(f"{k}={x.get(k)}" for k in keys))


def bittrade(sym):
    ob = get(f"https://api-cloud.bittrade.co.jp/market/depth?symbol={sym}&type=step0")["tick"]
    bids = [(float(p), float(q)) for p, q in ob["bids"]]
    asks = [(float(p), float(q)) for p, q in ob["asks"]]
    tk = get(f"https://api-cloud.bittrade.co.jp/market/detail/merged?symbol={sym}")["tick"]
    # amount = 基軸通貨 (BTC) の数量、vol = 円の金額 (Huobi 系の API の決まり。比で確かめる)
    print(f"    (BitTrade {sym} merged: amount {tk['amount']}, vol {tk['vol']}, count {tk['count']})")
    return book_stats(bids, asks), float(tk["amount"])


# ---- 海外の参照 ----

def reference():
    fx = get("https://api.frankfurter.app/latest?from=USD&to=JPY")
    usdjpy = fx["rates"]["JPY"]
    out = {"usdjpy": usdjpy, "fx_date": fx["date"]}
    for s in ("BTCUSDT", "ETHUSDT"):
        b = get(f"https://data-api.binance.vision/api/v3/ticker/bookTicker?symbol={s}")
        out[s] = (float(b["bidPrice"]) + float(b["askPrice"])) / 2
    return out


def once():
    print("取得:", now())
    ref = safe("reference", reference) or {}
    if ref:
        print(f"USD/JPY {ref['usdjpy']} (ECB 参照レート {ref['fx_date']})、Binance 仲値 BTCUSDT {ref['BTCUSDT']:,.2f}"
              f" / ETHUSDT {ref['ETHUSDT']:,.2f}")
    r_btc = ref["BTCUSDT"] * ref["usdjpy"] if ref else None
    r_eth = ref["ETHUSDT"] * ref["usdjpy"] if ref else None
    safe("coincheck_pairs", coincheck_pairs)
    for pair, r in (("btc_jpy", r_btc), ("eth_jpy", r_eth)):
        res = safe(f"coincheck {pair}", coincheck, pair)
        if res:
            show(f"Coincheck {pair}", res[0], res[1], r)
    safe("bittrade_pairs", bittrade_pairs)
    for sym, r in (("btcjpy", r_btc), ("ethjpy", r_eth)):
        res = safe(f"bittrade {sym}", bittrade, sym)
        if res:
            show(f"BitTrade {sym}", res[0], res[1], r)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    gap = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    for i in range(n):
        if i:
            time.sleep(gap)
            print()
        once()


if __name__ == "__main__":
    main()
