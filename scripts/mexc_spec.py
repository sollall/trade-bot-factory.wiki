"""MEXC の公開 API (鍵なし・読み取りだけ) から、銘柄の数・手数料の欄・funding・
薄い銘柄の値段のずれを数える。標準ライブラリだけ。

使い方: python3 scripts/mexc_spec.py
"""
import json
import statistics
import time
import urllib.request
from collections import Counter

SPOT = "https://api.mexc.com"
FUT = "https://contract.mexc.com"
BINANCE = "https://data-api.binance.vision"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "wiki-research"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def ts(ms):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(ms / 1000))


def main():
    print("取得", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))

    # ---- 現物 ----
    ei = get(SPOT + "/api/v3/exchangeInfo")
    sym = ei["symbols"]
    now = ei["serverTime"] / 1000
    print("\n[現物] 載っているペア", len(sym), "status", Counter(s["status"] for s in sym))
    print("  取引できる (isSpotTradingAllowed)", sum(s["isSpotTradingAllowed"] for s in sym))
    print("  ST の印", sum(1 for s in sym if s.get("st")))
    print("  建て通貨", Counter(s["quoteAsset"] for s in sym).most_common(8))
    print("  (建て, maker, taker) の欄", Counter(
        (s["quoteAsset"], s["makerCommission"], s["takerCommission"]) for s in sym).most_common(8))
    fo = [(s.get("firstOpenTime") or 0) / 1000 for s in sym]
    print("  firstOpenTime が直近 7/30/90/365 日",
          [sum(1 for t in fo if t > now - d * 86400) for d in (7, 30, 90, 365)])
    for k in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT"):
        s = next(x for x in sym if x["symbol"] == k)
        print("  ", k, "価格の桁", s["quotePrecision"], "数量の刻み", s["baseSizePrecision"],
              "最小金額", s["quoteAmountPrecision"], "最大金額", s["maxQuoteAmount"],
              "maker/taker", s["makerCommission"], s["takerCommission"], s["filters"])

    tick = {t["symbol"]: t for t in get(SPOT + "/api/v3/ticker/24hr")}
    usdt = [s["symbol"] for s in sym if s["quoteAsset"] == "USDT"]
    qv = {k: float(tick[k]["quoteVolume"] or 0) for k in usdt if k in tick}
    print("  USDT 建て", len(usdt), "24h 出来高合計 %.3g USDT" % sum(qv.values()))
    for th in (1e4, 1e5, 1e6):
        print("   出来高 <", th, ":", sum(1 for v in qv.values() if v < th))
    sp = []
    for k in usdt:
        t = tick.get(k)
        if not t:
            continue
        b, a = float(t["bidPrice"] or 0), float(t["askPrice"] or 0)
        if b > 0 and a > 0:
            sp.append((a - b) / ((a + b) / 2) * 1e4)
    print("  最良気配の幅 中央値 %.1f bp、100bp 超 %d / %d" % (statistics.median(sp), sum(v > 100 for v in sp), len(sp)))

    # ---- 現物の値段を Binance と比べる ----
    bn = {t["symbol"]: t for t in get(BINANCE + "/api/v3/ticker/bookTicker")}
    rows = []
    for k in usdt:
        t, b = tick.get(k), bn.get(k)
        if not t or not b:
            continue
        mb, ma = float(t["bidPrice"] or 0), float(t["askPrice"] or 0)
        bb, ba = float(b["bidPrice"]), float(b["askPrice"])
        if min(mb, ma, bb, ba) <= 0:
            continue
        dev = ((mb + ma) / 2) / ((bb + ba) / 2) - 1
        rows.append((qv.get(k, 0), abs(dev) * 1e4, k, dev))
    print("\n[現物 MEXC と Binance の仲値のずれ] 両方にある USDT ペア", len(rows))
    for lo, hi in ((0, 1e5), (1e5, 1e6), (1e6, 1e7), (1e7, 1e20)):
        g = [r[1] for r in rows if lo <= r[0] < hi]
        if g:
            print("  MEXC 出来高 %.0e〜%.0e: %d 件、ずれ中央値 %.1f bp、最大 %.0f bp、50bp 超 %d"
                  % (lo, hi, len(g), statistics.median(g), max(g), sum(v > 50 for v in g)))
    print("  ずれ上位", [(r[2], round(r[3] * 100, 2), round(r[0])) for r in sorted(rows, key=lambda r: -r[1])[:8]])
    print("  MEXC 現物の USDT ペアのうち Binance 現物に無いもの", sum(1 for k in usdt if k not in bn))

    # ---- 先物 ----
    det = get(FUT + "/api/v1/contract/detail")["data"]
    print("\n[先物] 銘柄", len(det), "state", Counter(c["state"] for c in det),
          "証拠金通貨", Counter(c["settleCoin"] for c in det).most_common(4))
    print("  type (1=暗号資産, 2=株・指数・商品 と見える)", Counter(c["type"] for c in det))
    print("  API で注文できない (apiAllowed=false)", [c["symbol"] for c in det if not c["apiAllowed"]])
    print("  (maker, taker) の欄", Counter((c["makerFeeRate"], c["takerFeeRate"]) for c in det).most_common(6))
    print("  最大レバレッジ", Counter(c["maxLeverage"] for c in det).most_common(8))
    print("  createTime が直近 7/30/90/365 日",
          [sum(1 for c in det if c["createTime"] / 1000 > now - d * 86400) for d in (7, 30, 90, 365)])
    print("  指数の元が MEXC 自身だけ", [c["symbol"] for c in det if c["indexOrigin"] in (["MEXC"], ["MEXC_FUTURE"])])
    print("  指数の元の数", sorted(Counter(len(c["indexOrigin"]) for c in det).items()))
    for k in ("BTC_USDT", "ETH_USDT", "SOL_USDT", "XRP_USDT", "DOGE_USDT", "HYPE_USDT"):
        c = next(x for x in det if x["symbol"] == k)
        print("  ", k, "刻み", c["priceUnit"], "1 枚", c["contractSize"], "最小", c["minVol"],
              "最大倍率", c["maxLeverage"], "維持率", c["maintenanceMarginRate"],
              "maker/taker", c["makerFeeRate"], c["takerFeeRate"], "清算手数料", c["liquidationFeeRate"],
              "指数", c["indexOrigin"])

    ft = get(FUT + "/api/v1/contract/ticker")["data"]
    amt = [x["amount24"] for x in ft if x["symbol"].endswith("_USDT")]
    print("  USDT 無期限", len(amt), "24h 売買代金合計 %.3g" % sum(amt),
          "<100 万", sum(a < 1e6 for a in amt), "<10 万", sum(a < 1e5 for a in amt))

    fr = get(FUT + "/api/v1/contract/funding_rate")["data"]
    print("  funding 間隔 (時間)", Counter(x["collectCycle"] for x in fr))
    print("  上限", Counter(x["maxFundingRate"] for x in fr).most_common(6))
    r = [x["fundingRate"] for x in fr]
    print("  いまの率 中央 %.4f%%、マイナス %.0f%%、最小 %.3f%%、最大 %.3f%%"
          % (statistics.median(r) * 100, sum(v < 0 for v in r) / len(r) * 100, min(r) * 100, max(r) * 100))

    hist = []
    for p in range(1, 7):
        hist += get(FUT + "/api/v1/contract/funding_rate/history?symbol=BTC_USDT&page_num=%d&page_size=100" % p)["data"]["resultList"]
    hist.sort(key=lambda x: x["settleTime"])
    h = [x["fundingRate"] for x in hist]
    print("  BTC_USDT 実績 %d 回 %s〜%s: 平均 %.5f%%、最大 %.4f%%、最小 %.4f%%、マイナス %.1f%%"
          % (len(h), ts(hist[0]["settleTime"]), ts(hist[-1]["settleTime"]), statistics.mean(h) * 100,
             max(h) * 100, min(h) * 100, sum(v < 0 for v in h) / len(h) * 100))
    h90 = h[-90:]
    print("  直近 90 回: 平均 %.5f%%、マイナス %.1f%%" % (statistics.mean(h90) * 100, sum(v < 0 for v in h90) / len(h90) * 100))


if __name__ == "__main__":
    main()
