"""Binance 上場廃止の告知後に perp で売った場合の損益 (公開 API だけ、鍵不要、読み取りだけ)。

1. Binance USDⓈ-M perp: 告知本文から強制決済の時刻を取り、告知を含む 1 時間足の終値で売り、
   強制決済の 1 時間前に始まる足の終値で買い戻す。BTC 対比、資金調達率込み、手数料と滑り 0.2% 引き。
2. OKX・Bybit の perp が告知後も残っていたか (告知後の 1 時間足があるか)。残っていれば、
   告知を含む足の終値で売り、現物の停止日 (03:00 UTC) の直前の足 (無ければ最後の足) で閉じた場合も。
使い方: python3 -I delisting_short.py [出力.json]
"""
import json, re, statistics, sys, time, urllib.request, urllib.error, datetime as dt

UA = {"User-Agent": "research"}
H = 3600_000
COST = 0.002


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 418, 429):
                time.sleep(10 * (i + 1)); continue
            try:
                return json.load(e)
            except Exception:
                return None
        except Exception:
            time.sleep(2)
    return None


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={**UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def announcements():
    arts = []
    for page in range(1, 6):
        d = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo={page}&pageSize=50")
        cat = (d or {}).get("data", {}).get("catalogs") or []
        a = cat[0]["articles"] if cat else []
        if not a:
            break
        arts += a
        time.sleep(0.5)
    out = []
    for a in arts:
        m = re.match(r"Binance Will Delist (.+) on (\d{4}-\d{2}-\d{2})$", a["title"].strip())
        if not m:
            continue
        syms = [s.strip() for s in re.split(r",|\band\b", m.group(1)) if s.strip()]
        d = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode={a['code']}")
        body = json.dumps((d or {}).get("data", {}).get("body", ""))
        txt = re.sub(r'\\"|"', " ", " ".join(re.findall(r'\\"text\\":\\"(.*?)\\"', body)))
        st = re.search(r"Futures will close all positions[^.]*?at\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \(UTC\)", txt)
        named = re.search(r"settlement on the ([A-Z0-9 ,and]+?) USD.-M Perpetual Contract", txt)
        out.append({"t": a["releaseDate"], "title": a["title"], "syms": syms, "delist": m.group(2),
                    "settle": st.group(1) if st else None,
                    "named": re.findall(r"([A-Z0-9]+)USDT", named.group(1)) if named else None})
        time.sleep(0.5)
    return out


def ms(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def bn_close(sym, open_ms):
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1h&startTime={open_ms}&limit=1")
    if isinstance(k, list) and k and k[0][0] == open_ms:
        return float(k[0][4])
    return None


def bn_funding(sym, a, b):
    r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={a}&endTime={b}&limit=200")
    return sum(float(x["fundingRate"]) for x in r) if isinstance(r, list) else None


def okx_bars(base, a, b):
    """a..b の 1 時間足 [(open_ms, close)]。history-candles は after より前を返す。"""
    out, after = [], b + H
    for _ in range(10):
        d = get(f"https://www.okx.com/api/v5/market/history-candles?instId={base}-USDT-SWAP&bar=1H&after={after}&limit=100")
        rows = (d or {}).get("data") or []
        if not rows:
            break
        for r in rows:
            if int(r[0]) >= a:
                out.append((int(r[0]), float(r[4])))
        after = int(rows[-1][0])
        if after <= a:
            break
        time.sleep(0.15)
    return sorted(set(out))


def okx_funding(base, a, b):
    tot, after = 0.0, b + 1
    for _ in range(10):
        d = get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={base}-USDT-SWAP&after={after}&limit=100")
        rows = (d or {}).get("data") or []
        if not rows:
            return tot if after <= b else None
        for r in rows:
            if a < int(r["fundingTime"]) <= b:
                tot += float(r["realizedRate"] or r["fundingRate"])
        after = int(rows[-1]["fundingTime"])
        if after <= a:
            break
        time.sleep(0.2)
    return tot


def bybit_bars(base, a, b):
    out, end = [], b
    for _ in range(10):
        d = get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={base}USDT&interval=60&start={a}&end={end}&limit=1000")
        rows = ((d or {}).get("result") or {}).get("list") or []
        if not rows:
            break
        out += [(int(r[0]), float(r[4])) for r in rows]
        end = int(rows[-1][0]) - 1
        if end <= a:
            break
        time.sleep(0.2)
    return sorted(set(out))


def bybit_funding(base, a, b):
    tot, end = 0.0, b
    for _ in range(10):
        d = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={base}USDT&startTime={a}&endTime={end}&limit=200")
        rows = ((d or {}).get("result") or {}).get("list") or []
        if not rows:
            break
        tot += sum(float(r["fundingRate"]) for r in rows)
        end = int(rows[-1]["fundingRateTimestamp"]) - 1
        if len(rows) < 200:
            break
        time.sleep(0.2)
    return tot


def btc_ret(a_open, b_open):
    x, y = bn_close("BTCUSDT", a_open), bn_close("BTCUSDT", b_open)
    return y / x - 1 if x and y else None


def summ(v):
    v = [x for x in v if x is not None]
    if not v:
        return {"n": 0}
    return {"n": len(v), "mean": statistics.mean(v), "median": statistics.median(v), "worst": min(v),
            "win": sum(x > 0 for x in v) / len(v)}


def main():
    anns = announcements()
    rows = []
    for a in anns:
        t0 = a["t"] // H * H  # 告知を含む 1 時間足の始まり
        delist_ms = ms(a["delist"] + " 03:00")
        btc_cache = {}
        for s in a["syms"]:
            r = {"sym": s, "ann": a["t"], "delist": a["delist"], "settle": a["settle"]}
            # 1. Binance perp
            if a["settle"] and (a["named"] is None or s in a["named"]):
                sym, se = s + "USDT", ms(a["settle"])
                p0, p1 = bn_close(sym, t0), bn_close(sym, se - H)
                if p0 and p1:
                    f = bn_funding(sym, t0 + H, se)
                    if se not in btc_cache:
                        btc_cache[se] = btc_ret(t0, se - H)
                    ret, b = p1 / p0 - 1, btc_cache[se]
                    r["bn"] = {"ret": ret, "btc": b, "funding": f, "hours": (se - t0) / H - 1,
                               "pnl": -ret + (f or 0) - COST, "pnl_vs_btc": -(ret - b) + (f or 0) - COST if b is not None else None}
                time.sleep(0.2)
            # 2. OKX / Bybit
            for ex, bars_f, fund_f in (("okx", okx_bars, okx_funding), ("bybit", bybit_bars, bybit_funding)):
                end = min(delist_ms, int(time.time() * 1000))
                bars = bars_f(s, t0, end)
                if not bars or bars[0][0] != t0:
                    r[ex] = {"had": bool(bars), "after": False}
                    continue
                after = [x for x in bars if x[0] > t0]
                last = max(x for x in bars if x[0] <= delist_ms - H)
                rec = {"had": True, "after": bool(after), "last_bar": last[0],
                       "to_delist": last[0] >= delist_ms - 2 * H}
                if after:
                    ret = last[1] / bars[0][1] - 1
                    f = fund_f(s, t0 + H, last[0] + H)
                    b = btc_ret(t0, last[0])
                    rec.update(ret=ret, funding=f, btc=b, hours=(last[0] - t0) / H,
                               pnl=-ret + (f or 0) - COST,
                               pnl_vs_btc=-(ret - b) + (f or 0) - COST if b is not None else None)
                r[ex] = rec
            rows.append(r)
            print(s, {k: r[k] for k in ("bn", "okx", "bybit") if k in r}, file=sys.stderr)
    res = {"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "anns": anns, "rows": rows,
           "summary": {
               "binance_pnl_vs_btc": summ([r["bn"]["pnl_vs_btc"] for r in rows if "bn" in r]),
               "binance_pnl": summ([r["bn"]["pnl"] for r in rows if "bn" in r]),
               "binance_funding": summ([r["bn"]["funding"] for r in rows if "bn" in r]),
           }}
    for ex in ("okx", "bybit"):
        res["summary"][ex + "_pnl_vs_btc"] = summ([r[ex].get("pnl_vs_btc") for r in rows if r.get(ex, {}).get("after")])
        res["summary"][ex + "_funding"] = summ([r[ex].get("funding") for r in rows if r.get(ex, {}).get("after")])
        res["summary"][ex + "_count"] = {"perp_at_ann": sum(r[ex]["had"] for r in rows),
                                         "to_delist": sum(r[ex].get("to_delist", False) for r in rows)}
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "delisting_short.json", "w"), indent=1)
    print(json.dumps(res["summary"], indent=1))


if __name__ == "__main__":
    main()
