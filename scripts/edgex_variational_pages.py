"""edgeX と Variational (Omni) の公開 API を読んで、ページ用の数字を出す。

標準ライブラリだけ、鍵は不要、読み取りだけ。
    python3 -I edgex_variational_pages.py edgex       # 銘柄・刻み・手数料の既定値・funding の間隔・出来高・建玉
    python3 -I edgex_variational_pages.py edgex_fund  # BTC・ETH の funding の実績 (精算の回だけ、直近 30 日)
    python3 -I edgex_variational_pages.py var         # Variational の銘柄・funding の間隔・気配の幅・出来高・建玉

入口
- edgeX V2: https://edgex-prod-v2.edgex.exchange/api/v2/public/...
- Variational: https://omni-client-api.prod.ap-northeast-1.variational.io/metadata/v2/stats
  (IP ごとに 10 秒 10 回。1 回で全銘柄が返る)
"""
import collections
import json
import statistics
import sys
import time
import urllib.request

EDGEX = "https://edgex-prod-v2.edgex.exchange/api/v2/public"
VAR = "https://omni-client-api.prod.ap-northeast-1.variational.io/metadata/v2/stats"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "wiki-research/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def utc(ms):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(ms / 1000))


def edgex():
    print("取得", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    meta = get(EDGEX + "/meta/getMetaData")["data"]
    cl = meta["contractList"]
    print("contractList", len(cl))
    trade = [c for c in cl if c.get("enableTrade")]
    print("enableTrade", len(trade), "enableDisplay", sum(1 for c in cl if c.get("enableDisplay")))
    kind = collections.Counter(
        "stock" if c.get("isStock") else "fx" if c.get("isFx") else "crypto" for c in trade
    )
    print("種類 (取引中)", dict(kind))
    print("funding の間隔 (分, 取引中)", collections.Counter(c["fundingRateIntervalMin"] for c in trade))
    print("maker 既定", collections.Counter(c["defaultMakerFeeRate"] for c in trade))
    print("taker 既定", collections.Counter(c["defaultTakerFeeRate"] for c in trade))
    print("funding 上限", collections.Counter(c["fundingMaxRate"] for c in trade))
    print("金利", collections.Counter(c["fundingInterestRate"] for c in trade))
    print("清算手数料", collections.Counter(c["liquidateFeeRate"] for c in trade))
    print("最大レバレッジ (表示)", collections.Counter(c["displayMaxLeverage"] for c in trade))
    print("quote", collections.Counter(c["quoteCoinId"] for c in cl))
    coins = {c["coinId"]: c["coinName"] for c in meta["coinList"]}
    print("証拠金の通貨", coins.get(meta["global"]["collateralCoinId"]))
    for name in ("BTCUSDC", "ETHUSDC"):
        c = next((x for x in cl if x["contractName"] == name), None)
        if not c:
            continue
        keys = ["contractId", "tickSize", "stepSize", "minOrderSize", "maxOrderSize",
                "maxPositionSize", "maxMarketPositionSize", "defaultMakerFeeRate",
                "defaultTakerFeeRate", "fundingRateIntervalMin", "fundingMaxRate",
                "fundingMinRate", "fundingInterestRate", "fundingImpactMarginNotional",
                "liquidateFeeRate", "displayMaxLeverage", "maxOrderBuyPriceRatio"]
        print(name, {k: c.get(k) for k in keys})
        t1 = c["riskTierList"][0]
        print("  tier1", t1["maxLeverage"], t1["maintenanceMarginRate"], t1["positionValueUpperBound"])
    tick = get(EDGEX + "/quote/getTicker")["data"]
    byid = {c["contractId"]: c for c in cl}
    vol = sum(float(t["value"]) for t in tick)
    oi = sum(float(t["openInterest"]) * float(t["markPrice"] or 0) for t in tick)
    print("ticker 件数", len(tick), "24h 出来高 (USD)", round(vol), "建玉 (片側, USD)", round(oi))
    top = sorted(tick, key=lambda t: -float(t["value"]))[:8]
    for t in top:
        print("  ", t["contractName"], round(float(t["value"])), "OI", round(float(t["openInterest"]) * float(t["markPrice"])),
              "chg", t["priceChangePercent"], "last", t["lastPrice"])
    stock = [t for t in tick if byid.get(t["contractId"], {}).get("isStock")]
    print("株の出来高合計", round(sum(float(t["value"]) for t in stock)))
    print("出来高 0 の銘柄", sum(1 for t in tick if float(t["value"]) == 0))
    for cid, name in (("30000001", "BTC"), ("30000002", "ETH")):
        d = get(f"{EDGEX}/quote/getDepth?contractId={cid}&level=200")["data"][0]
        bids = [(float(x["price"]), float(x["size"])) for x in d["bids"]]
        asks = [(float(x["price"]), float(x["size"])) for x in d["asks"]]
        bb, ba = bids[0][0], asks[0][0]
        mid = (bb + ba) / 2
        def within(side, pct):
            return sum(p * s for p, s in side if abs(p - mid) / mid <= pct)
        print(name, "最良気配", bb, ba, "幅 %.2f bp" % ((ba - bb) / mid * 1e4), "段数", len(bids), len(asks),
              "±0.1%% 以内 買 %.0f 売 %.0f ドル" % (within(bids, 0.001), within(asks, 0.001)))


def edgex_fund(days=30):
    print("取得", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    end = int(time.time() * 1000)
    begin = end - days * 86400 * 1000
    for cid, name in (("30000001", "BTC"), ("30000002", "ETH")):
        rows, off = [], ""
        while True:
            url = (f"{EDGEX}/funding/getFundingRatePage?contractId={cid}&size=100"
                   f"&filterSettlementFundingRate=true&filterBeginTimeInclusive={begin}"
                   f"&filterEndTimeExclusive={end}")
            if off:
                url += "&offsetData=" + off
            d = get(url)["data"]
            rows += d["dataList"]
            off = d.get("nextPageOffsetData") or ""
            if not off or not d["dataList"]:
                break
            time.sleep(0.3)
        seen = {}
        for r in rows:
            seen[r["fundingTime"]] = r
        rs = [seen[k] for k in sorted(seen)]
        rates = [float(r["fundingRate"]) for r in rs]
        if not rates:
            print(name, "なし")
            continue
        iv = collections.Counter(r["fundingRateIntervalMin"] for r in rs)
        span_d = (int(rs[-1]["fundingTime"]) - int(rs[0]["fundingTime"])) / 86400000
        tot = sum(rates)
        print(name, "件数", len(rates), "間隔", dict(iv), utc(int(rs[0]["fundingTime"])), "〜", utc(int(rs[-1]["fundingTime"])))
        print("  合計 %+.4f%%  平均/回 %+.5f%%  年率 %+.2f%% (合計÷日数×365, 日数 %.2f)" % (
            tot * 100, statistics.mean(rates) * 100, tot / days * 365 * 100, span_d))
        print("  最大 %+.4f%% 最小 %+.4f%% マイナスの回 %.1f%% 金利ぶん (0.00005) ちょうど %.1f%%" % (
            max(rates) * 100, min(rates) * 100,
            100 * sum(1 for x in rates if x < 0) / len(rates),
            100 * sum(1 for x in rates if abs(x - 0.00005) < 1e-9) / len(rates)))
        print("  最初の値段", rs[0]["indexPrice"], "最後", rs[-1]["indexPrice"])


def var():
    print("取得", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    s = get(VAR)
    print("num_markets", s["num_markets"], "listings", len(s["listings"]))
    print("24h 出来高", round(float(s["total_volume_24h"])), "累計", round(float(s["cumulative_volume"])),
          "TVL", round(float(s["tvl"])), "建玉 (両側)", round(float(s["open_interest"])))
    print("loss_refund", s.get("loss_refund"))
    L = s["listings"]
    print("種類", collections.Counter(x["contract_type"] for x in L))
    per = [x for x in L if x["contract_type"] == "perpetual"]
    print("perp の funding 間隔 (時間)", collections.Counter(
        (x["funding"] or {}).get("interval_seconds", 0) // 3600 for x in per))
    print("funding が null", sum(1 for x in L if x["funding"] is None))
    vol = sorted(L, key=lambda x: -float(x["volume_24h"]))
    print("出来高 0 の銘柄", sum(1 for x in L if float(x["volume_24h"]) == 0))
    tv = float(s["total_volume_24h"])
    top = vol[:10]
    print("上位 10 の出来高の割合 %.1f%%" % (100 * sum(float(x["volume_24h"]) for x in top) / tv))
    for x in top:
        oi = x["open_interest"]
        print("  ", x["ticker"], round(float(x["volume_24h"])), "OI 買", round(float(oi["long_open_interest"])),
              "売", round(float(oi["short_open_interest"])), "幅 bp", round(float(x.get("base_spread_bps") or 0), 2))
    lo = sum(float(x["open_interest"]["long_open_interest"]) for x in L)
    sh = sum(float(x["open_interest"]["short_open_interest"]) for x in L)
    print("利用者の建玉 買い", round(lo), "売り", round(sh))
    sp = [float(x["base_spread_bps"]) for x in L if x.get("base_spread_bps")]
    print("最小サイズの気配の幅 (bp) 中央値 %.1f  件数 %d" % (statistics.median(sp), len(sp)))
    for t in ("BTC-PERP", "ETH-PERP", "SOL-PERP", "XAU-SWAP"):
        x = next((y for y in L if y["ticker"] == t), None)
        if not x:
            print(t, "なし")
            continue
        q = x.get("quotes") or {}
        mid = float(x["mark_price"])
        out = {}
        for k in ("base", "size_1k", "size_100k", "size_1m"):
            if k in q:
                b, a = float(q[k]["bid"]), float(q[k]["ask"])
                out[k] = round((a - b) / ((a + b) / 2) * 1e4, 2)
        print(t, "mark", x["mark_price"], "vol", round(float(x["volume_24h"])), "幅 bp", out,
              "updated", q.get("updated_at"))
        print("   funding", json.dumps(x["funding"]))
    iv8 = [x for x in per if (x["funding"] or {}).get("interval_seconds") == 28800]
    rates = collections.Counter((x["funding"] or {}).get("last", {}).get("interval_rate") for x in iv8)
    print("8 時間の銘柄の interval_rate の多い値", rates.most_common(5))
    cap = [x["ticker"] for x in per if x["funding"] and abs(float(x["funding"]["last"]["interval_rate"])) >= 0.02]
    print("|interval_rate| >= 2% の銘柄", cap[:20], len(cap))


def var_olp():
    """公式文書 (Mainnet Contracts) に載っている OLP の金庫と財務の USDC 残高を Arbitrum の公開 RPC で読む。"""
    print("取得", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    usdc = "0xaf88d065e77c8cC2239327C5EDb3A432268e5831"  # Arbitrum のネイティブ USDC
    for name, addr in (("OLP の金庫", "0x74bbbb0e7f0bad6938509dd4b556a39a4db1f2cd"),
                       ("財務", "0x5e91b40467fb8902c46a7b6cb90482363188d645")):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [
            {"to": usdc, "data": "0x70a08231" + addr[2:].lower().rjust(64, "0")}, "latest"]}).encode()
        req = urllib.request.Request("https://arb1.arbitrum.io/rpc", data=body,
                                     headers={"Content-Type": "application/json", "User-Agent": "wiki-research/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            print(name, round(int(json.load(r)["result"], 16) / 1e6), "USDC")


if __name__ == "__main__":
    {"edgex": edgex, "edgex_fund": edgex_fund, "var": var, "var_olp": var_olp}[sys.argv[1]]()
