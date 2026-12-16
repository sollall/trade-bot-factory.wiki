"""KuCoin (現物と KuCoin Futures) の公開 API から仕様と実績を読む。

標準ライブラリだけ、鍵なし、読み取りだけ。
    python3 -I scripts/kucoin_spec.py
"""
import json
import statistics
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone

SPOT = "https://api.kucoin.com"
FUT = "https://api-futures.kucoin.com"


def get(url, headers=False):
    req = urllib.request.Request(url, headers={"User-Agent": "wiki-research"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
        h = {k.lower(): v for k, v in r.headers.items() if "ratelimit" in k.lower()}
    if body.get("code") != "200000":
        raise RuntimeError(f"{url}: {body}")
    return (body["data"], h) if headers else body["data"]


def ts(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def pct(x):
    return f"{x * 100:+.4f}%"


def main():
    print("取得:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))

    # --- 現物 ---
    syms, h = get(SPOT + "/api/v2/symbols", headers=True)
    print("\n[現物] レート制限ヘッダ:", h)
    trading = [s for s in syms if s["enableTrading"]]
    print("現物 一覧", len(syms), "取引中", len(trading))
    print("建て通貨 (取引中):", Counter(s["quoteCurrency"] for s in trading).most_common(8))
    print("market:", Counter(s["market"] for s in trading).most_common(8))
    print("ST の印:", sum(1 for s in trading if s.get("st")))
    print("feeCategory:", Counter(s["feeCategory"] for s in trading))
    print("callauction 有効:", sum(1 for s in syms if s.get("callauctionIsEnabled")))
    for name in ("BTC-USDT", "ETH-USDT"):
        s = next(x for x in syms if x["symbol"] == name)
        print(name, {k: s[k] for k in ("priceIncrement", "baseIncrement", "baseMinSize",
                                       "quoteIncrement", "quoteMinSize", "minFunds",
                                       "priceLimitRate", "feeCategory")})

    tick = get(SPOT + "/api/v1/market/allTickers")
    vol = {t["symbol"]: float(t["volValue"] or 0) for t in tick["ticker"]}
    usdt = [s["symbol"] for s in trading if s["quoteCurrency"] == "USDT"]
    v = sorted(vol.get(s, 0.0) for s in usdt)
    print("USDT 建て", len(usdt), "1日の出来高(USDT) <1万:", sum(1 for x in v if x < 1e4),
          "<10万:", sum(1 for x in v if x < 1e5), "中央値:", round(statistics.median(v)))
    for name in ("BTC-USDT", "ETH-USDT"):
        t = next(x for x in tick["ticker"] if x["symbol"] == name)
        print(name, "last", t["last"], "24h", t["changeRate"], "volValue", round(float(t["volValue"])),
              "taker/maker係数", t.get("takerCoefficient"), t.get("makerCoefficient"))
    for name in ("BTC-USDT", "ETH-USDT"):
        ob = get(SPOT + f"/api/v1/market/orderbook/level2_20?symbol={name}")
        bid, ask = float(ob["bids"][0][0]), float(ob["asks"][0][0])
        print(name, "最良気配", bid, ask, "幅 bp", round((ask - bid) / bid * 1e4, 3))

    # --- 先物 ---
    cons, h = get(FUT + "/api/v1/contracts/active", headers=True)
    print("\n[先物] レート制限ヘッダ:", h)
    print("先物 有効な契約", len(cons))
    print("type:", Counter(c["type"] for c in cons), "決済通貨:", Counter(c["settleCurrency"] for c in cons))
    print("status:", Counter(c["status"] for c in cons))
    print("marketType:", Counter(c.get("marketType") for c in cons))
    perp = [c for c in cons if c["type"] == "FFWCSX"]
    print("funding 間隔(h):", Counter((c["currentFundingRateGranularity"] or 0) // 3600000 for c in perp))
    print("funding 間隔 (既定, h):", Counter((c["fundingRateGranularity"] or 0) // 3600000 for c in perp))
    print("株の無期限 funding 間隔(h):", Counter((c["currentFundingRateGranularity"] or 0) // 3600000 for c in perp if c.get("marketType") != "CRYPTO"))
    print("FFICSX:", [c["symbol"] for c in cons if c["type"] != "FFWCSX"], "inverse:", [c["symbol"] for c in cons if c["isInverse"]])
    print("funding 上限:", Counter(round(c["fundingRateCap"], 5) for c in perp if c["fundingRateCap"]).most_common(10))
    print("最大レバレッジ:", Counter(c["maxLeverage"] for c in perp).most_common(8))
    print("taker 料率:", Counter(c["takerFeeRate"] for c in perp).most_common(5),
          "maker:", Counter(c["makerFeeRate"] for c in perp).most_common(5))
    print("inverse:", sum(1 for c in perp if c["isInverse"]))
    now = time.time() * 1000
    print("直近30日の新規:", sum(1 for c in perp if c["firstOpenDate"] and now - c["firstOpenDate"] < 30 * 864e5),
          "90日:", sum(1 for c in perp if c["firstOpenDate"] and now - c["firstOpenDate"] < 90 * 864e5))
    keys = ("tickSize", "lotSize", "multiplier", "maxOrderQty", "marketMaxOrderQty", "maxLeverage",
            "initialMargin", "maintainMargin", "makerFeeRate", "takerFeeRate", "fundingRateCap",
            "fundingRateFloor", "currentFundingRateGranularity", "orderPriceRange", "sourceExchanges",
            "markPrice", "indexPrice", "openInterest", "turnoverOf24h", "priceChgPct", "isInverse")
    for name in ("XBTUSDTM", "ETHUSDTM", "XBTUSDM"):
        c = get(FUT + f"/api/v1/contracts/{name}")
        print(name, {k: c.get(k) for k in keys})

    for idx in (".KXBTUSDT", ".KETHUSDT"):
        d = get(FUT + f"/api/v1/index/query?symbol={idx}&maxCount=1&reverse=true")["dataList"][0]
        print(idx, ts(d["timePoint"]), [(x["exchangeName"], x["weight"]) for x in d["decomposionList"]])

    for name in ("XBTUSDTM", "ETHUSDTM"):
        rl = get(FUT + f"/api/v1/contracts/risk-limit/{name}")
        print(name, "段", len(rl), [(r["level"], r["maxRiskLimit"], r["maxLeverage"], r["maintainMargin"]) for r in rl[:4]])

    # funding の実績 (180 日、30 日ずつ)
    for name in ("XBTUSDTM", "ETHUSDTM"):
        rows = {}
        end = int(now)
        for _ in range(6):
            start = end - 30 * 86400000
            for r in get(FUT + f"/api/v1/contract/funding-rates?symbol={name}&from={start}&to={end}"):
                rows[r["timepoint"]] = r["fundingRate"]
            end = start
            time.sleep(0.3)
        tps = sorted(rows)
        vals = [rows[t] for t in tps]
        print(name, "funding", len(vals), "回", ts(tps[0]), "〜", ts(tps[-1]),
              "平均", pct(statistics.mean(vals)), "中央値", pct(statistics.median(vals)),
              "最大", pct(max(vals)), "最小", pct(min(vals)),
              "マイナス比率", f"{sum(1 for x in vals if x < 0) / len(vals):.1%}",
              "+0.01%ちょうど", f"{sum(1 for x in vals if abs(x - 1e-4) < 1e-9) / len(vals):.1%}")
        gaps = Counter((b - a) // 3600000 for a, b in zip(tps, tps[1:]))
        print("  間隔(h):", gaps)

    # 上場廃止の告知
    ann = get(SPOT + "/api/v3/announcements?annType=delistings&pageSize=50&lang=en_US")
    print("\n上場廃止の告知 (API が返した分)", ann["totalNum"])
    for a in ann["items"]:
        print(" ", ts(a["cTime"]), a["annTitle"])


if __name__ == "__main__":
    main()
