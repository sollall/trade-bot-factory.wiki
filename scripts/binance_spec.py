"""Binance の仕様を公開 API から数える (鍵不要、読み取りだけ、標準ライブラリだけ)。

- 現物 / USDⓈ-M 先物の銘柄数 (状態・建て通貨・契約の種類ごと)
- 主要銘柄の刻み・最小数量・最小金額
- funding の間隔と上限下限の分布 (fundingInfo と premiumIndex)、BTCUSDT の直近の実績
- 期限 (deliveryDate) が入っている無期限 = 決済予定 (上場廃止の予定) の一覧
- リクエストの重みを応答ヘッダ X-MBX-USED-WEIGHT-1M の増え方で実測
- 保険基金の残高、指数の構成、維持証拠金の段 (binance.com のサイトの公開の口) と funding の上限の関係
- 上場廃止の告知 (binance.com の告知一覧の公開エンドポイント)
使い方: python3 binance_spec.py   (結果は標準出力)
"""
import collections as C
import datetime as dt
import json
import re
import statistics as st
import time
import urllib.request

SPOT = "https://api.binance.com"
FAPI = "https://fapi.binance.com"
UA = {"User-Agent": "Mozilla/5.0"}
MAJORS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT"]
NEVER = 4133404800000  # 無期限の deliveryDate の既定値 (2100-12-25)


def get(url, with_headers=False):
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)
            body = json.load(r)
            return (body, dict(r.headers)) if with_headers else body
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (i + 1))
    raise err


def ts(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def filt(sym):
    f = {x["filterType"]: x for x in sym["filters"]}
    lot = f.get("LOT_SIZE", {})
    notional = f.get("NOTIONAL") or f.get("MIN_NOTIONAL") or {}
    return f["PRICE_FILTER"]["tickSize"].rstrip("0"), lot.get("stepSize", "").rstrip("0"), lot.get("minQty", "").rstrip("0"), notional.get("minNotional") or notional.get("notional")


def spot():
    print("== 現物 exchangeInfo ==")
    ei = get(SPOT + "/api/v3/exchangeInfo")
    syms = ei["symbols"]
    print("全件", len(syms), "状態", C.Counter(s["status"] for s in syms))
    tr = [s for s in syms if s["status"] == "TRADING"]
    print("TRADING の建て通貨 上位", C.Counter(s["quoteAsset"] for s in tr).most_common(10))
    print("rateLimits", ei["rateLimits"])
    by = {s["symbol"]: s for s in syms}
    for m in MAJORS:
        print(" ", m, "tick/step/minQty/minNotional", filt(by[m]))


def futures():
    print("== USDⓈ-M 先物 exchangeInfo ==")
    ei = get(FAPI + "/fapi/v1/exchangeInfo")
    syms = ei["symbols"]
    print("全件", len(syms), "状態", C.Counter(s["status"] for s in syms))
    tr = [s for s in syms if s["status"] == "TRADING"]
    print("TRADING の契約", C.Counter(s["contractType"] for s in tr), "建て", C.Counter(s["quoteAsset"] for s in tr))
    print("rateLimits", ei["rateLimits"])
    perp = [s for s in tr if s["contractType"] in ("PERPETUAL", "TRADIFI_PERPETUAL")]
    print("SETTLING (止まった契約) の種類", C.Counter(s["contractType"] for s in syms if s["status"] == "SETTLING"))
    print("TRADIFI_PERPETUAL の例", [s["symbol"] for s in tr if s["contractType"] == "TRADIFI_PERPETUAL"][:15])
    sched = sorted((s["deliveryDate"], s["symbol"]) for s in perp if s["deliveryDate"] != NEVER)
    print("期限が入った無期限 (決済予定)", len(sched), [(ts(d), n) for d, n in sched])
    onb = sorted(perp, key=lambda s: -s["onboardDate"])
    now = time.time() * 1000
    for days in (30, 90, 365):
        print(f"  直近 {days} 日に onboard した無期限", sum(1 for s in perp if now - s["onboardDate"] < days * 86400_000))
    print("  いちばん新しい 5 件", [(s["symbol"], ts(s["onboardDate"])) for s in onb[:5]])
    by = {s["symbol"]: s for s in syms}
    for m in MAJORS:
        s = by[m]
        f = {x["filterType"]: x for x in s["filters"]}
        print(" ", m, "tick", f["PRICE_FILTER"]["tickSize"], "step", f["LOT_SIZE"]["stepSize"], "minQty", f["LOT_SIZE"]["minQty"],
              "minNotional", f["MIN_NOTIONAL"]["notional"], "mktMaxQty", f["MARKET_LOT_SIZE"]["maxQty"],
              "PERCENT_PRICE", f["PERCENT_PRICE"]["multiplierUp"], f["PERCENT_PRICE"]["multiplierDown"],
              "liqFee", s.get("liquidationFee"), "mktTakeBound", s.get("marketTakeBound"),
              "maint/req%", s.get("maintMarginPercent"), s.get("requiredMarginPercent"))
    return {s["symbol"]: s["contractType"] for s in perp}


def funding(perp):
    print("== funding ==")
    fi = get(FAPI + "/fapi/v1/fundingInfo")
    print("fundingInfo 件数", len(fi), "うち取引中の無期限", sum(1 for x in fi if x["symbol"] in perp))
    print("  間隔 (fundingInfo 全件)", C.Counter(x["fundingIntervalHours"] for x in fi))
    for kind in ("PERPETUAL", "TRADIFI_PERPETUAL"):
        sub = [x for x in fi if perp.get(x["symbol"]) == kind]
        print(f"  取引中の {kind} {len(sub)} 件: 間隔", C.Counter(x["fundingIntervalHours"] for x in sub),
              "上限", C.Counter(x["adjustedFundingRateCap"] for x in sub).most_common(6))
    for x in fi:
        if x["symbol"] in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT"):
            print("   ", x["symbol"], x["fundingIntervalHours"], "h", x["adjustedFundingRateCap"], x["adjustedFundingRateFloor"])
    print("  上限下限 (fundingInfo 全件)", C.Counter((x["adjustedFundingRateCap"], x["adjustedFundingRateFloor"]) for x in fi).most_common(8))
    listed = {x["symbol"] for x in fi}
    print("  取引中の無期限で fundingInfo に無い (= 既定 8 時間・既定の上限)", len(set(perp) - listed))
    pi = get(FAPI + "/fapi/v1/premiumIndex")
    pi = [x for x in pi if x["symbol"] in perp]
    nxt = C.Counter(ts(x["nextFundingTime"]) for x in pi)
    print("  premiumIndex 取引中の無期限", len(pi), "次の授受の時刻", nxt.most_common(6))
    rates = sorted(float(x["lastFundingRate"]) for x in pi)
    print("  いまの率 (取引中の無期限 全部): 中央", st.median(rates), "最小", rates[:3], "最大", rates[-3:], "マイナスの割合", sum(r < 0 for r in rates) / len(rates))
    for m in ("BTCUSDT", "ETHUSDT"):
        x = next(y for y in pi if y["symbol"] == m)
        print(" ", m, "mark", x["markPrice"], "index", x["indexPrice"], "rate", x["lastFundingRate"], "next", ts(x["nextFundingTime"]), "interest", x["interestRate"])
    h = get(FAPI + "/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1000")
    r = [float(x["fundingRate"]) for x in h]
    print("  BTCUSDT 実績", len(r), ts(h[0]["fundingTime"]), "〜", ts(h[-1]["fundingTime"]), "平均", st.mean(r), "最大", max(r), "最小", min(r),
          "マイナス割合", sum(v < 0 for v in r) / len(r), "0.0001 ちょうど", sum(abs(v - 0.0001) < 1e-12 for v in r) / len(r))
    r2 = r[-90:]
    print("  BTCUSDT 直近 90 回 (30 日)", ts(h[-90]["fundingTime"]), "平均", st.mean(r2), "最大", max(r2), "最小", min(r2), "マイナス割合", sum(v < 0 for v in r2) / len(r2))


def brackets():
    """維持証拠金の段。binance.com のサイトが使う公開の口 (公式 API 文書には無い)。上限下限 = 1 段目の維持証拠金率 × 0.75 か数える。"""
    print("== 維持証拠金の段 (サイトの公開の口) ==")
    b = {x["symbol"]: x for x in get("https://www.binance.com/bapi/futures/v1/friendly/future/common/brackets")["data"]["brackets"]}
    fi = {x["symbol"]: x for x in get(FAPI + "/fapi/v1/fundingInfo")}
    for m in MAJORS:
        r = b[m]["riskBrackets"]
        print(" ", m, "段数", len(r), [(x["bracketNotionalCap"], x["bracketMaintenanceMarginRate"], x["maxOpenPosLeverage"]) for x in r[:4]],
              "funding 上限", fi[m]["adjustedFundingRateCap"])
    both = [s for s in fi if s in b]
    ok = [s for s in both if abs(float(fi[s]["adjustedFundingRateCap"]) - 0.75 * b[s]["riskBrackets"][0]["bracketMaintenanceMarginRate"]) < 1e-9]
    print("  上限 == 1 段目の維持証拠金率 × 0.75:", len(ok), "/", len(both), "上限の内訳", C.Counter(fi[s]["adjustedFundingRateCap"] for s in ok))


def weights():
    print("== 重みの実測 (X-MBX-USED-WEIGHT-1M の増え方) ==")
    cases = [
        (SPOT, "/api/v3/ping"), (SPOT, "/api/v3/time"), (SPOT, "/api/v3/exchangeInfo?symbol=BTCUSDT"), (SPOT, "/api/v3/exchangeInfo"),
        (SPOT, "/api/v3/depth?symbol=BTCUSDT&limit=100"), (SPOT, "/api/v3/depth?symbol=BTCUSDT&limit=500"),
        (SPOT, "/api/v3/depth?symbol=BTCUSDT&limit=1000"), (SPOT, "/api/v3/depth?symbol=BTCUSDT&limit=5000"),
        (SPOT, "/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=1000"), (SPOT, "/api/v3/ticker/24hr?symbol=BTCUSDT"),
        (SPOT, "/api/v3/ticker/24hr"), (SPOT, "/api/v3/ticker/price"), (SPOT, "/api/v3/ticker/bookTicker"),
        (SPOT, "/api/v3/trades?symbol=BTCUSDT&limit=1000"), (SPOT, "/api/v3/aggTrades?symbol=BTCUSDT&limit=1000"),
        (FAPI, "/fapi/v1/ping"), (FAPI, "/fapi/v1/exchangeInfo"), (FAPI, "/fapi/v1/depth?symbol=BTCUSDT&limit=100"),
        (FAPI, "/fapi/v1/depth?symbol=BTCUSDT&limit=1000"), (FAPI, "/fapi/v1/klines?symbol=BTCUSDT&interval=1h&limit=1000"),
        (FAPI, "/fapi/v1/klines?symbol=BTCUSDT&interval=1h&limit=1500"), (FAPI, "/fapi/v1/premiumIndex"),
        (FAPI, "/fapi/v1/premiumIndex?symbol=BTCUSDT"), (FAPI, "/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1000"),
        (FAPI, "/fapi/v1/fundingInfo"), (FAPI, "/fapi/v1/ticker/24hr"), (FAPI, "/fapi/v1/ticker/24hr?symbol=BTCUSDT"),
        (FAPI, "/fapi/v1/openInterest?symbol=BTCUSDT"),
    ]
    for base, path in cases:
        _, h0 = get(base + "/api/v3/time" if base == SPOT else base + "/fapi/v1/time", True)
        _, h1 = get(base + path, True)
        w0 = h0.get("X-MBX-USED-WEIGHT-1M") or h0.get("x-mbx-used-weight-1m")
        w1 = h1.get("X-MBX-USED-WEIGHT-1M") or h1.get("x-mbx-used-weight-1m")
        if w1 is None:
            print(f"  {path:55s} 重みのヘッダなし (別枠の制限)")
        else:
            print(f"  {path:55s} 重み {int(w1) - int(w0)}  (この分の累計 {w1}。分の境目をまたぐとずれる)")
        time.sleep(0.3)


def misc():
    print("== その他 ==")
    print("system/status", get(SPOT + "/sapi/v1/system/status"))
    ib = get(FAPI + "/fapi/v1/insuranceBalance?symbol=BTCUSDT")
    print("保険基金 (BTCUSDT の属する組)", ib["symbols"], [(a["asset"], a["marginBalance"], ts(a["updateTime"])) for a in ib["assets"]])
    allib = get(FAPI + "/fapi/v1/insuranceBalance")
    if isinstance(allib, list):
        tot = C.Counter()
        for g in allib:
            for a in g["assets"]:
                tot[a["asset"]] += float(a["marginBalance"])
        print("保険基金 全グループ数", len(allib), "資産ごとの合計", {k: round(v) for k, v in tot.most_common(4)})
    c = get(FAPI + "/fapi/v1/constituents?symbol=BTCUSDT")
    print("BTCUSDT の指数の構成", ts(c["time"]), [(x["exchange"], round(float(x["weight"]) * 100, 1)) for x in c["constituents"]])


def delist():
    print("== 上場廃止の告知 (catalogId=161 Delisting) ==")
    arts = []
    for page in range(1, 6):
        d = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo={page}&pageSize=50")
        cat = d["data"]["catalogs"][0]
        if page == 1:
            print("告知の総数", cat["total"])
        arts += cat["articles"]
        time.sleep(0.5)
    now = time.time() * 1000
    for days in (30, 90, 365):
        print(f"  直近 {days} 日の告知", sum(1 for a in arts if now - a["releaseDate"] < days * 86400_000))
    year = [a for a in arts if now - a["releaseDate"] < 365 * 86400_000]
    kinds = C.Counter()
    leads = C.defaultdict(list)
    for a in year:
        t = a["title"]
        k = ("先物" if "Futures" in t else "Alpha" if "Alpha" in t else "マージン" if "Margin" in t
             else "ペアの削除" if "Removal of Spot Trading Pairs" in t else "トークンの廃止" if "Will Delist" in t else "その他")
        if "Postpone" in t or "postpone" in t:
            k = "延期"
        kinds[k] += 1
        m = re.search(r"(\d{4}-\d{2}-\d{2})\)?\s*$", t)
        if m and k in ("先物", "トークンの廃止", "ペアの削除"):
            d = dt.datetime.strptime(m.group(1), "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000
            leads[k].append(round((d - a["releaseDate"]) / 86400_000, 1))
    print("  直近 365 日の種類", dict(kinds))
    for k, v in leads.items():
        print(f"  {k}: 告知から題の日付 (0:00 UTC) まで 日数 中央 {st.median(v)} 最小 {min(v)} 最大 {max(v)} 件数 {len(v)}")
    for a in arts[:25]:
        print("  ", ts(a["releaseDate"]), a["title"])
    for a in year:
        if "Futures" in a["title"]:
            print("   先物", ts(a["releaseDate"]), a["title"])


if __name__ == "__main__":
    print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    spot()
    perp = futures()
    funding(perp)
    misc()
    brackets()
    weights()
    delist()
