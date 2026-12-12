"""銘柄の特徴の比較ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

python3 -I scripts/coin_compare.py                 # 全銘柄
python3 -I scripts/coin_compare.py BTC ETH SOL     # 指定した銘柄だけ (BTC は基準として必ず入る)
python3 -I scripts/coin_compare.py --json out.json # 結果を JSON でも書き出す
python3 -I scripts/coin_compare.py --ticks         # 価格の刻み (値段の何 bp か) と銘柄の状態だけ
python3 -I scripts/coin_compare.py --japan         # 国内の取引所の円建ての組だけ取り直す

やり方は scripts/pages3.py と同じ:
- 日足は Binance 現物 (data-api.binance.vision) の UTC 0 時区切り。現物が無いか先物より 30 本以上短ければ
  Binance USDⓈ-M 先物。最新の未確定の足は捨てる。BTC も同じ場の BTCUSDT と比べる。
- ボラは対数収益率の標準偏差 × √365。相関とベータは普通の騰落率 (終値 ÷ 前の終値 − 1)。
- 最大下落は直近 365 日の終値で、それまでの最高の終値からの下げ幅のうち最大のもの。
- funding は直近 90 日。年率 = 期間の率の合計 ÷ 日数 × 365 (間隔が途中で変わっても合う)。
  マイナスの割合 = 率が 0 より小さい回の割合。
- 週末は UTC の土日。直近 90 日の「土日の平均 ÷ 平日の平均」(代金と、騰落率の絶対値)。
- 気配の幅と 24 時間の出来高・建玉は取得した瞬間の 1 回だけの値。
"""
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
SPOT = "https://data-api.binance.vision/api/v3"
FUT = "https://fapi.binance.com/fapi/v1"
HL = "https://api.hyperliquid.xyz/info"
DAY = 86400 * 1000

# 名前: (Binance 現物, Binance 先物, 先物の 1 枚あたりの倍率, Hyperliquid perp)
COINS = {
    "BTC": ("BTCUSDT", "BTCUSDT", 1, "BTC"),
    "ETH": ("ETHUSDT", "ETHUSDT", 1, "ETH"),
    "XRP": ("XRPUSDT", "XRPUSDT", 1, "XRP"),
    "BNB": ("BNBUSDT", "BNBUSDT", 1, "BNB"),
    "SOL": ("SOLUSDT", "SOLUSDT", 1, "SOL"),
    "TRX": ("TRXUSDT", "TRXUSDT", 1, "TRX"),
    "DOGE": ("DOGEUSDT", "DOGEUSDT", 1, "DOGE"),
    "ADA": ("ADAUSDT", "ADAUSDT", 1, "ADA"),
    "HYPE": ("HYPEUSDT", "HYPEUSDT", 1, "HYPE"),
    "LINK": ("LINKUSDT", "LINKUSDT", 1, "LINK"),
    "BCH": ("BCHUSDT", "BCHUSDT", 1, "BCH"),
    "AVAX": ("AVAXUSDT", "AVAXUSDT", 1, "AVAX"),
    "SUI": ("SUIUSDT", "SUIUSDT", 1, "SUI"),
    "LTC": ("LTCUSDT", "LTCUSDT", 1, "LTC"),
    # 旧 TON。2026 年に GRAM へ名前が変わり、Binance の TONUSDT は止まった (現物 BREAK、先物 SETTLING)。
    # GRAMUSDT の日足は 365 本に足りないので、365 日の欄は出ない。
    "GRAM": ("GRAMUSDT", "GRAMUSDT", 1, "GRAM"),
    "ZEC": ("ZECUSDT", "ZECUSDT", 1, "ZEC"),
    "NEAR": ("NEARUSDT", "NEARUSDT", 1, "NEAR"),
    "UNI": ("UNIUSDT", "UNIUSDT", 1, "UNI"),
    "AAVE": ("AAVEUSDT", "AAVEUSDT", 1, "AAVE"),
    "PEPE": ("PEPEUSDT", "1000PEPEUSDT", 1000, "kPEPE"),
    "ENA": ("ENAUSDT", "ENAUSDT", 1, "ENA"),
    "WLD": ("WLDUSDT", "WLDUSDT", 1, "WLD"),
    "TRUMP": ("TRUMPUSDT", "TRUMPUSDT", 1, "TRUMP"),
    "ARB": ("ARBUSDT", "ARBUSDT", 1, "ARB"),
    "FIL": ("FILUSDT", "FILUSDT", 1, "FIL"),
    "ALGO": ("ALGOUSDT", "ALGOUSDT", 1, "ALGO"),
    "STRK": ("STRKUSDT", "STRKUSDT", 1, "STRK"),
    "PUMP": ("PUMPUSDT", "PUMPUSDT", 1, "PUMP"),
}


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                time.sleep(10 * (i + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if i < tries - 1:
                time.sleep(3)
                continue
            raise


def try_get(url, body=None):
    try:
        return get(url, body)
    except Exception as e:  # noqa: BLE001
        return {"_err": str(e)}


def ok(x):
    return not (isinstance(x, dict) and "_err" in x)


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def klines(base, sym):
    d = try_get(f"{base}/klines?symbol={sym}&interval=1d&limit=400")
    if not ok(d) or not d:
        return []
    now = int(time.time() * 1000)
    d = [r for r in d if r[6] < now]  # 確定した足だけ
    if not d or now - d[-1][6] > 2 * DAY:
        return []  # 取引が止まっている組は使わない
    return d


def sd(x):
    m = sum(x) / len(x)
    return (sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** 0.5


def corr_beta(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    va, vb = sum((p - ma) ** 2 for p in a), sum((q - mb) ** 2 for q in b)
    return cov / (va * vb) ** 0.5, cov / vb


def price_stats(name, btc_by_src):
    spot, fut, mult, _ = COINS[name]
    ds, df = klines(SPOT, spot), klines(FUT, fut)
    if ds and len(ds) + 30 >= len(df):
        d, src = ds, "現物"
    elif df:
        d, src = df, "先物"
    else:
        return None
    bm = btc_by_src[src]
    d = [r for r in d if r[0] in bm]
    c = [float(r[4]) for r in d]
    cb = [bm[r[0]] for r in d]
    ra = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    rb = [cb[i] / cb[i - 1] - 1 for i in range(1, len(cb))]
    la = [math.log(1 + v) for v in ra]
    o = {"src": src, "sym": spot if src == "現物" else fut, "n": len(d), "from": day(d[0][0]), "to": day(d[-1][0]),
         "last": c[-1], "ret_by_day": {d[i + 1][0]: ra[i] for i in range(len(ra))}}
    for n in (30, 90, 365):
        if len(la) >= n:
            o[f"vol{n}"] = sd(la[-n:]) * 365 ** 0.5
    for n in (90, 365):
        if len(ra) >= n:
            o[f"corr{n}"], o[f"beta{n}"] = corr_beta(ra[-n:], rb[-n:])
    w = min(365, len(ra))
    o["win"] = w
    o["big10"] = sum(1 for v in ra[-w:] if abs(v) > 0.10)
    o["big5"] = sum(1 for v in ra[-w:] if abs(v) > 0.05)
    peak, mdd = 0.0, 0.0
    for v in c[-(w + 1):]:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    o["mdd"] = mdd
    o["ret_win"] = c[-1] / c[-(w + 1)] - 1
    wk, we = [], []
    for i in range(max(1, len(d) - 90), len(d)):
        wd = dt.datetime.fromtimestamp(d[i][0] / 1000, dt.timezone.utc).weekday()
        (we if wd >= 5 else wk).append((float(d[i][7]), abs(c[i] / c[i - 1] - 1)))
    if wk and we:
        o["we_vol"] = (sum(v for v, _ in we) / len(we)) / (sum(v for v, _ in wk) / len(wk))
        o["we_move"] = (sum(a for _, a in we) / len(we)) / (sum(a for _, a in wk) / len(wk))
    o["avg30_quote"] = sum(float(r[7]) for r in d[-30:]) / min(30, len(d))
    return o


def tickers(name):
    spot, fut, mult, _ = COINS[name]
    o = {}
    for lab, base, sym in (("spot", SPOT, spot), ("fut", FUT, fut)):
        t = try_get(f"{base}/ticker/24hr?symbol={sym}")
        bk = try_get(f"{base}/ticker/bookTicker?symbol={sym}")
        if ok(t) and "quoteVolume" in t:
            o[lab + "_qv"] = float(t["quoteVolume"])
        if ok(bk) and "bidPrice" in bk and float(bk["bidPrice"]) > 0:
            b, a = float(bk["bidPrice"]), float(bk["askPrice"])
            o[lab + "_bp"] = (a - b) / ((a + b) / 2) * 1e4
    oi = try_get(f"{FUT}/openInterest?symbol={fut}")
    px = try_get(f"{FUT}/premiumIndex?symbol={fut}")
    if ok(oi) and ok(px) and "openInterest" in oi:
        o["bn_oi_usd"] = float(oi["openInterest"]) * float(px["markPrice"])
    return o


def fund_summary(rows, start, end):
    """rows: [(time_ms, rate)]。年率は合計 ÷ 日数 × 365。"""
    rows = [(t, r) for t, r in rows if start <= t <= end]
    if not rows:
        return None
    days = (end - start) / DAY
    return {"n": len(rows), "ann": sum(r for _, r in rows) / days * 365,
            "neg": sum(1 for _, r in rows if r < 0) / len(rows),
            "from": rows[0][0], "to": rows[-1][0],
            "gaps_h": sorted({round((rows[i][0] - rows[i - 1][0]) / 3600000) for i in range(1, len(rows))})}


def bn_funding(sym, start, end):
    rows, s = [], start
    while True:
        # limit を 200 より大きくすると 403 が返ることがあるので 200 件ずつ (pages3.py と同じ)
        r = try_get(f"{FUT}/fundingRate?symbol={sym}&startTime={s}&limit=200")
        if not ok(r) or not r:
            break
        rows += [(x["fundingTime"], float(x["fundingRate"])) for x in r]
        if len(r) < 200:
            break
        s = r[-1]["fundingTime"] + 1
        time.sleep(0.5)
    return fund_summary(rows, start, end)


def hl_funding(coin, start, end):
    rows, s = [], start
    while s < end:
        time.sleep(2.5)  # 429 を避ける
        r = try_get(HL, {"type": "fundingHistory", "coin": coin, "startTime": s})
        if not ok(r) or not r:
            break
        rows += [(x["time"], float(x["fundingRate"])) for x in r]
        s = r[-1]["time"] + 1
        if len(r) < 500:
            break
    return fund_summary(rows, start, end)


def japan():
    """国内の取引所の公開 API に、その銘柄の円建ての組 (取引所形式) があるか。販売所だけの銘柄は入らない。"""
    out = {}
    src = (
        ("bitFlyer", "https://api.bitflyer.com/v1/markets",
         lambda r: [m["product_code"].split("_")[0] for m in r if m["product_code"].endswith("_JPY")]),
        ("bitbank", "https://api.bitbank.cc/v1/spot/pairs",
         lambda r: [p["base_asset"] for p in r["data"]["pairs"] if p["quote_asset"] == "jpy"]),
        ("GMOコイン", "https://api.coin.z.com/public/v1/symbols",  # 土曜の朝 (日本時間) は定期メンテナンスで取れない
         lambda r: [s["symbol"].split("_")[0] for s in r["data"]]),
        ("Coincheck", "https://coincheck.com/api/exchange_status",
         lambda r: [s["pair"].split("_")[0] for s in r["exchange_status"] if s["pair"].endswith("_jpy")]),
        ("BitTrade", "https://api-cloud.bittrade.co.jp/v1/common/symbols",
         lambda r: [s["base-currency"] for s in r["data"] if s["quote-currency"] == "jpy" and s.get("state") == "online"]),
    )
    for ex, url, pick in src:
        try:
            # bitbank は BCH を BCC と書く
            out[ex] = sorted({{"BCC": "BCH"}.get(n.upper(), n.upper()) for n in pick(get(url, tries=2))})
        except Exception as e:  # noqa: BLE001
            print(f"  {ex}: 取得失敗 ({type(e).__name__}: {str(e)[:60]})")
    return out


def ticks():
    """価格の刻みが値段の何 bp にあたるか (Binance 現物・先物) と、先物の状態、Hyperliquid の最大レバレッジ。"""
    sp = {x["symbol"]: x for x in get(f"{SPOT}/exchangeInfo")["symbols"]}
    fu = {x["symbol"]: x for x in get(f"{FUT}/exchangeInfo")["symbols"]}
    px_s = {x["symbol"]: float(x["price"]) for x in get(f"{SPOT}/ticker/price")}
    px_f = {x["symbol"]: float(x["price"]) for x in get(f"{FUT}/ticker/price")}
    lev = {a["name"]: a.get("maxLeverage") for a in get(HL, {"type": "meta"})["universe"]}
    for n, (spot, fut, _, hl) in COINS.items():
        row = [f"{n:5s}"]
        for lab, ex, px, sym in (("現物", sp, px_s, spot), ("先物", fu, px_f, fut)):
            x = ex.get(sym)
            if not x or not px.get(sym):
                row.append(f"{lab} 無し")
                continue
            t = float(next(f for f in x["filters"] if f["filterType"] == "PRICE_FILTER")["tickSize"])
            row.append(f"{lab} {sym} {x['status']} 刻み {t:g} = {t / px[sym] * 1e4:.2f}bp")
        row.append(f"HL 最大レバレッジ {lev.get(hl)}")
        print("  " + " | ".join(row))
    for sym in ("TONUSDT",):
        print(f"  (参考) {sym}: 現物 {sp.get(sym, {}).get('status')} 先物 {fu.get(sym, {}).get('status')}")


def cluster(names, cm, k):
    """平均連結で k 個になるまでまとめる (距離 = 1 − 相関)。"""
    groups = [[n] for n in names]
    while len(groups) > k:
        best = None
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                v = [cm[a][b] for a in groups[i] for b in groups[j] if cm[a].get(b) is not None]
                if not v:
                    continue
                m = sum(v) / len(v)
                if best is None or m > best[0]:
                    best = (m, i, j)
        if best is None:
            break
        _, i, j = best
        groups[i] += groups.pop(j)
    return groups


def pct(v, nd=0):
    return "-" if v is None else f"{v * 100:.{nd}f}%"


def money(v):
    if v is None:
        return "-"
    return f"{v / 1e8:.1f}億" if v >= 1e8 else f"{v / 1e4:,.0f}万"


def main():
    args = sys.argv[1:]
    jpath = None
    if "--json" in args:
        i = args.index("--json")
        jpath = args[i + 1]
        del args[i:i + 2]
    if "--ticks" in args:  # 刻みと状態だけ
        print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
        ticks()
        return
    if "--japan" in args:  # 国内の取引所の一覧だけ取り直す
        print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
        for ex, lst in japan().items():
            print(f"  {ex}: {' '.join(n for n in COINS if n in lst or (n == 'GRAM' and 'TON' in lst)) or '(対象なし)'}")
            print(f"    (全部: {' '.join(lst)})")
        return
    names = [a.upper() for a in args] or list(COINS)
    if "BTC" not in names:
        names.insert(0, "BTC")
    t0 = dt.datetime.now(dt.timezone.utc)
    print("取得開始", t0.strftime("%Y-%m-%d %H:%M UTC"))
    end = int(time.time() * 1000)
    start = end - 90 * DAY
    btc = {"現物": {r[0]: float(r[4]) for r in klines(SPOT, "BTCUSDT")},
           "先物": {r[0]: float(r[4]) for r in klines(FUT, "BTCUSDT")}}
    hl = try_get(HL, {"type": "metaAndAssetCtxs"})
    hl_ctx = {}
    if ok(hl):
        for a, c in zip(hl[0]["universe"], hl[1]):
            if not a.get("isDelisted"):
                hl_ctx[a["name"]] = c
    res = {}
    for n in names:
        if n not in COINS:
            print(n, "は表に無い")
            continue
        p = price_stats(n, btc)
        if not p:
            print(n, "日足が取れない (Binance に無い)")
            continue
        o = {"price": p, **tickers(n)}
        o["bn_f"] = bn_funding(COINS[n][1], start, end)
        hc = hl_ctx.get(COINS[n][3])
        if hc:
            o["hl_oi_usd"] = float(hc["openInterest"]) * float(hc["markPx"])
            o["hl_qv"] = float(hc["dayNtlVlm"])
            o["hl_f"] = hl_funding(COINS[n][3], start, end)
        res[n] = o
        f, h = o.get("bn_f"), o.get("hl_f")
        print(f"{n:5s} {p['src']} {p['from']}〜{p['to']} ({p['n']}本)"
              f" ボラ {pct(p.get('vol30'))}/{pct(p.get('vol90'))}/{pct(p.get('vol365'))}"
              f" 相関 {p.get('corr90', float('nan')):.2f}/{p.get('corr365', float('nan')):.2f}"
              f" ベータ {p.get('beta90', float('nan')):.2f}/{p.get('beta365', float('nan')):.2f}"
              f" 10%超 {p['big10']}日 (5%超 {p['big5']}日, 窓 {p['win']}日) 最大下落 {pct(p['mdd'])} 期間騰落 {pct(p['ret_win'])}"
              f" | 24h 現物 {money(o.get('spot_qv'))} 先物 {money(o.get('fut_qv'))} HL {money(o.get('hl_qv'))}"
              f" 幅 現物 {o.get('spot_bp', float('nan')):.3f}bp 先物 {o.get('fut_bp', float('nan')):.3f}bp"
              f" | funding Binance {pct(f['ann'], 1) if f else '-'} (負 {pct(f['neg']) if f else '-'}, {f['n'] if f else 0}回, 間隔 {f['gaps_h'] if f else '-'}h)"
              f" HL {pct(h['ann'], 1) if h else '-'} (負 {pct(h['neg']) if h else '-'}, {h['n'] if h else 0}回)"
              f" | 建玉 Binance {money(o.get('bn_oi_usd'))} HL {money(o.get('hl_oi_usd'))}"
              f" | 土日/平日 代金 {p.get('we_vol', float('nan')):.2f} 値動き {p.get('we_move', float('nan')):.2f}",
              flush=True)

    # 相関の行列 (直近 365 日と 90 日の、共通の日だけ。現物と先物の日足を混ぜる)
    got = list(res)
    mats = {}
    for win in (365, 90):
        lo = max(max(res[n]["price"]["ret_by_day"]) for n in got) - (win - 1) * DAY
        cm = {a: {} for a in got}
        for a in got:
            for b in got:
                ra, rb = res[a]["price"]["ret_by_day"], res[b]["price"]["ret_by_day"]
                ks = [k for k in ra if k in rb and k >= lo]
                cm[a][b] = corr_beta([ra[k] for k in ks], [rb[k] for k in ks])[0] if len(ks) >= 60 else None
        mats[win] = cm
        print(f"\n== 相関の行列 (直近 {win} 日、日々の騰落率)")
        print("      " + " ".join(f"{b[:5]:>5s}" for b in got))
        for a in got:
            print(f"{a:5s} " + " ".join("    -" if cm[a][b] is None else f"{cm[a][b]:5.2f}" for b in got))
        for a in got:
            others = sorted(((cm[a][b], b) for b in got if b != a and cm[a][b] is not None), reverse=True)
            if others:
                print(f"  {a:5s} ほかとの平均 {sum(v for v, _ in others) / len(others):.2f}"
                      f" 近い: {', '.join(f'{b} {v:.2f}' for v, b in others[:3])}")
        for k in (4, 6, 8):
            print(f"  まとめ ({k} 組):", " | ".join(" ".join(g) for g in cluster(got, cm, k)))
        # BTC の動きを引いた残り (騰落率 − ベータ × BTC) どうしの相関
        if "BTC" in got:
            rbt = res["BTC"]["price"]["ret_by_day"]
            resid = {}
            for a in got:
                if a == "BTC":
                    continue
                ra = res[a]["price"]["ret_by_day"]
                ks = [k for k in ra if k in rbt and k >= lo]
                if len(ks) < 60:
                    continue
                _, be = corr_beta([ra[k] for k in ks], [rbt[k] for k in ks])
                resid[a] = {k: ra[k] - be * rbt[k] for k in ks}
            rn = list(resid)
            rm = {a: {} for a in rn}
            for a in rn:
                for b in rn:
                    ks = [k for k in resid[a] if k in resid[b]]
                    rm[a][b] = corr_beta([resid[a][k] for k in ks], [resid[b][k] for k in ks])[0] if len(ks) >= 60 else None
            mats[f"resid{win}"] = rm
            print(f"== BTC の動きを引いた残りどうしの相関 (直近 {win} 日)")
            print("      " + " ".join(f"{b[:5]:>5s}" for b in rn))
            for a in rn:
                print(f"{a:5s} " + " ".join("    -" if rm[a][b] is None else f"{rm[a][b]:5.2f}" for b in rn))
            for k in (4, 6, 8):
                print(f"  まとめ ({k} 組):", " | ".join(" ".join(g) for g in cluster(rn, rm, k)))

    jp = japan()
    print("\n== 国内の取引所 (公開 API に円建ての組があるか)")
    for ex, lst in jp.items():
        print(f"  {ex}: {' '.join(n for n in got if n in lst) or '(対象なし)'}")
    for n in got:
        print(f"  {n:5s}", " ".join(ex for ex, lst in jp.items() if n in lst) or "-")
    t1 = dt.datetime.now(dt.timezone.utc)
    print("\n取得終了", t1.strftime("%Y-%m-%d %H:%M UTC"))
    if jpath:
        for n in res:
            res[n]["price"].pop("ret_by_day")
        with open(jpath, "w") as fh:
            json.dump({"start": t0.isoformat(), "end": t1.isoformat(), "coins": res, "corr": mats, "japan": jp},
                      fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
