"""トークンのアンロック前後の値動き (BTC 対比) を公開データで測る。

標準ライブラリだけ・鍵不要・読み取りだけ。python3 -I で動く。
  python3 -I unlocks.py [キャッシュの置き場 (既定 /tmp/unlocks_cache)]

データ:
- アンロック日程: DefiLlama の公開データセット
  https://defillama-datasets.llama.fi/emissionsProtocolsList と
  https://defillama-datasets.llama.fi/emissions/<protocol>
  (api.llama.fi/emission(s) は 2026-12 時点で有料 (402) だった)
- 銘柄記号: https://coins.llama.fi/prices/current/<token>
- 値段・資金調達率: Binance USDT 無期限 (fapi/v1/klines 1d、fapi/v1/fundingRate)

イベントの選び方:
- metadata.events のうち unlockType == "cliff" (一度に出るもの)。線形の垂れ流しは除く
- 「チーム・投資家」= category が insiders / privateSale。全カテゴリ版も別に数える
- 同じトークン・同じ UTC 日の cliff は合算して 1 件
- 大きさ = 合算量 / 前日の流通量 (noncirculating に分類された枠を除いた unlocked の合計)。1% 超
- 期間: 2024-12-01〜2026-11-25 (+14 日まで値が要るため)
"""
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

UA = {"User-Agent": "research"}
CACHE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/unlocks_cache"
START = int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp())
END = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp())
DAY = 86400
MARKS = [-30, -7, -1, 0, 1, 7, 14]
TEAM_CATS = {"insiders", "privateSale"}


def get(url, cache_name=None, pause=0.0):
    path = os.path.join(CACHE, cache_name) if cache_name else None
    if path and os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 418, 503):
                time.sleep(30 * (attempt + 1))
                continue
            if e.code in (400, 403, 404):
                data = None
                break
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (attempt + 1))
    else:
        raise RuntimeError("giving up: " + url)
    if path:
        with open(path, "w") as f:
            json.dump(data, f)
    time.sleep(pause)
    return data


def day_of(ts):
    return ts // DAY * DAY


def collect_events():
    names = get("https://defillama-datasets.llama.fi/emissionsProtocolsList", "list.json")
    out = []  # (protocol, token_key, day, team_frac, all_frac)
    for i, name in enumerate(names):
        d = get("https://defillama-datasets.llama.fi/emissions/" + name, "em_" + name.replace("/", "_") + ".json", 0.1)
        if not d or "metadata" not in d:
            continue
        md = d["metadata"]
        token = md.get("token") or (("coingecko:" + d["gecko_id"]) if d.get("gecko_id") else None)
        if not token:
            continue
        noncirc = set((d.get("categories") or {}).get("noncirculating", []))
        series = (d.get("documentedData") or {}).get("data") or []
        # 日ごとの流通量 (noncirculating 枠を除く)
        circ = {}
        for s in series:
            if s["label"] in noncirc:
                continue
            for p in s.get("data") or []:
                try:
                    k = day_of(int(float(p["timestamp"])))
                    circ[k] = circ.get(k, 0) + float(p.get("unlocked") or 0)
                except (TypeError, ValueError, KeyError):
                    continue
        if not circ:
            continue
        days = {}
        for e in md.get("events") or []:
            if e.get("unlockType") != "cliff":
                continue
            try:
                ts = int(float(e.get("timestamp") or 0))
            except (TypeError, ValueError):
                continue
            if not (START <= ts <= END):
                continue
            if e.get("category") == "noncirculating":
                continue
            try:
                amt = float((e.get("noOfTokens") or [0])[0] or 0)
            except (TypeError, ValueError):
                continue
            k = day_of(ts)
            t, a = days.get(k, (0, 0))
            days[k] = (t + (amt if e.get("category") in TEAM_CATS else 0), a + amt)
        for k, (team, allc) in days.items():
            base = circ.get(k - DAY) or circ.get(k - 2 * DAY)
            if not base or base <= 0:
                continue
            out.append((name, token, k, team / base, allc / base))
    return out


def symbols_for(tokens):
    res = {}
    toks = sorted(set(tokens))
    for i in range(0, len(toks), 40):
        chunk = toks[i:i + 40]
        d = get("https://coins.llama.fi/prices/current/" + ",".join(chunk), "coins_%d.json" % i, 0.5) or {}
        for k, v in (d.get("coins") or {}).items():
            res[k] = v.get("symbol", "").upper()
    return res


def klines(sym):
    rows = []
    start = START - 40 * DAY
    while True:
        url = "https://fapi.binance.com/fapi/v1/klines?symbol=%s&interval=1d&startTime=%d&limit=1000" % (sym, start * 1000)
        d = get(url, "k_%s_%d.json" % (sym, start), 0.3)
        if not d:
            break
        rows += d
        if len(d) < 1000:
            break
        start = d[-1][0] // 1000 + DAY
    return {r[0] // 1000: float(r[4]) for r in rows}  # 日の始まり -> 終値


def funding(sym, day):
    """イベント窓 (-31〜+15 日) の資金調達率。limit=500 以上は 403 が返ったので 200 で刻む。"""
    out = []
    start, end = day - 31 * DAY, day + 16 * DAY
    while start < end:
        url = "https://fapi.binance.com/fapi/v1/fundingRate?symbol=%s&startTime=%d&endTime=%d&limit=200" % (
            sym, start * 1000, end * 1000)
        d = get(url, "f_%s_%d_%d.json" % (sym, start, end), 0.7)
        if not d:
            break
        out += [(int(x["fundingTime"]) // 1000, float(x["fundingRate"])) for x in d]
        if len(d) < 200:
            break
        start = int(d[-1]["fundingTime"]) // 1000 + 1
    return out


def stats(xs):
    if not xs:
        return "n=0"
    xs = sorted(xs)
    trim = xs[int(len(xs) * 0.05): len(xs) - int(len(xs) * 0.05)] or xs
    return "n=%d 平均 %+.2f%% 中央値 %+.2f%% 上下5%%除き平均 %+.2f%% 下げた割合 %.0f%%" % (
        len(xs), 100 * statistics.mean(xs), 100 * statistics.median(xs), 100 * statistics.mean(trim),
        100 * sum(1 for x in xs if x < 0) / len(xs))


def main():
    os.makedirs(CACHE, exist_ok=True)
    ev = collect_events()
    syms = symbols_for([e[1] for e in ev])
    info = get("https://fapi.binance.com/fapi/v1/exchangeInfo", "exinfo.json")
    perps = {s["symbol"] for s in info["symbols"] if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT"}
    perps |= {s["symbol"] for s in info["symbols"] if s.get("contractType") == "PERPETUAL"}

    def perp_of(tsym):
        for cand in (tsym + "USDT", "1000" + tsym + "USDT", "1000000" + tsym + "USDT"):
            if cand in perps:
                return cand
        return None

    btc = klines("BTCUSDT")
    rows = []
    kcache, fcache = {}, {}
    nomap = set()
    for name, token, day, team, allc in ev:
        if allc <= 0.01:
            continue
        tsym = syms.get(token)
        p = perp_of(tsym) if tsym else None
        if not p:
            nomap.add((name, tsym))
            continue
        if p not in kcache:
            kcache[p] = klines(p)
        k = kcache[p]
        px = {m: k.get(day + m * DAY) for m in MARKS}
        bx = {m: btc.get(day + m * DAY) for m in MARKS}
        if any(v is None for v in px.values()) or any(v is None for v in bx.values()):
            nomap.add((name, p + " (足りない日)"))
            continue
        fs = funding(p, day) if team > 0.01 else []
        rows.append(dict(name=name, sym=p, day=day, team=team, all=allc, px=px, bx=bx, fund=fs))

    def ex(r, a, b):
        return (r["px"][b] / r["px"][a]) / (r["bx"][b] / r["bx"][a]) - 1

    def fsum(r, a, b):  # 売りが受け取る資金調達 (正なら受け取り)。終値基準なので a,b の日の終わり
        t0, t1 = r["day"] + a * DAY + DAY, r["day"] + b * DAY + DAY
        return sum(x for t, x in r["fund"] if t0 < t <= t1)

    def base(sym, a, b):
        """同じ銘柄・同じ長さの窓を期間中の全ての日で取った BTC 対比 (イベントかどうか問わず)。"""
        k = kcache[sym]
        xs = []
        for t in range(START, END + 1, DAY):
            ta, tb = t + a * DAY, t + b * DAY
            if ta in k and tb in k and ta in btc and tb in btc:
                xs.append((k[tb] / k[ta]) / (btc[tb] / btc[ta]) - 1)
        return xs

    bcache = {}

    def bmean(sym, a, b):
        key = (sym, a, b)
        if key not in bcache:
            xs = base(sym, a, b)
            bcache[key] = (statistics.mean(xs), statistics.median(xs)) if xs else (0.0, 0.0)
        return bcache[key]

    segs = [(-30, -7), (-7, -1), (-1, 1), (1, 7), (7, 14), (-30, -1), (-7, 1), (-1, 14), (-30, 14)]
    for label, sel in (("チーム・投資家 1%超", lambda r: r["team"] > 0.01),
                       ("全カテゴリ 1%超 (チーム・投資家を含まないもの)", lambda r: r["team"] <= 0.01),
                       ("チーム・投資家 5%超", lambda r: r["team"] > 0.05)):
        rs = [r for r in rows if sel(r)]
        print("\n== %s: %d 件 / %d 銘柄 / 日付 %d 種類" % (label, len(rs), len({r["sym"] for r in rs}), len({r["day"] for r in rs})))
        for a, b in segs:
            print("  [%+d→%+d] BTC 対比 %s" % (a, b, stats([ex(r, a, b) for r in rs])))
        for a, b in segs:
            print("  [%+d→%+d] 同じ銘柄のふだん (全日の同じ長さの窓) の BTC 対比 %s" % (
                a, b, stats([bmean(r["sym"], a, b)[0] for r in rs])))
            print("  [%+d→%+d] イベント − ふだんの平均 %s" % (
                a, b, stats([ex(r, a, b) - bmean(r["sym"], a, b)[0] for r in rs])))
            print("  [%+d→%+d] イベント − ふだんの中央値 %s" % (
                a, b, stats([ex(r, a, b) - bmean(r["sym"], a, b)[1] for r in rs])))
        for a, b in ((-30, -1), (-7, 1), (-1, 14)):
            print("  [%+d→%+d] 売りが受け取る資金調達の合計 %s" % (a, b, stats([fsum(r, a, b) for r in rs])))
        for y in (2024, 2025, 2026):
            ry = [r for r in rs if datetime.fromtimestamp(r["day"], timezone.utc).year == y]
            print("  %d年: [-30→-1] %s | [-1→+14] %s" % (y, stats([ex(r, -30, -1) for r in ry]), stats([ex(r, -1, 14) for r in ry])))
        # 同じトークンは 1 件にまとめ (平均) た版
        by = {}
        for r in rs:
            by.setdefault(r["sym"], []).append(r)
        print("  銘柄ごとに平均してから: [-30→-1] %s | [-7→+1] %s" % (
            stats([statistics.mean(ex(r, -30, -1) for r in v) for v in by.values()]),
            stats([statistics.mean(ex(r, -7, 1) for r in v) for v in by.values()])))
        # 同じ日の重なり
        cnt = {}
        for r in rs:
            cnt[r["day"]] = cnt.get(r["day"], 0) + 1
        print("  同じ日に 2 件以上重なる件数: %d" % sum(v for v in cnt.values() if v > 1))
    print("\n== 一覧 (チーム・投資家 1%超)")
    for r in sorted(rows, key=lambda r: r["day"]):
        if r["team"] > 0.01:
            print("  %s %-14s %-12s 流通の %5.1f%%  [-30→-1] %+6.1f%%  [-7→+1] %+6.1f%%  [-1→+14] %+6.1f%%" % (
                datetime.fromtimestamp(r["day"], timezone.utc).date(), r["sym"], r["name"][:12], 100 * r["team"],
                100 * ex(r, -30, -1), 100 * ex(r, -7, 1), 100 * ex(r, -1, 14)))
    print("\nBinance に無い・足りない (1%%超のイベントがあったが測れなかった): %d 件" % len(nomap))
    print("  " + ", ".join(sorted("%s/%s" % (a, b) for a, b in nomap))[:3000])
    print("\n総イベント (1%%超, 全カテゴリ, 測れた): %d 件" % len(rows))


if __name__ == "__main__":
    main()
