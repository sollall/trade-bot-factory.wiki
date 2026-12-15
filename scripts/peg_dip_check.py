"""実測結果 31 (peg_dip.py) を別の目で確かめるスクリプト。標準ライブラリだけ・鍵不要・読むだけ (注文しない)。

  python3 -I peg_dip_check.py fetch <dir>     # 1 時間足を Binance・Bybit・OKX から取って <dir> に置く
  python3 -I peg_dip_check.py repro <dir>     # 31 と同じ決まりを書き直して Binance で再現 + 決まりの感度
  python3 -I peg_dip_check.py venues <dir>    # 同じ決まりを Bybit・OKX の板で
  python3 -I peg_dip_check.py cross <dir>     # Binance で刺さった瞬間に、Bybit・OKX の同じ組はいくらだったか (1 分足)
  python3 -I peg_dip_check.py events <dir>    # UST 2022-05・USDC 2023-03・USDe 2025-10 を、場ごとの 1 分足で並べる

決まり (31 と同じ。先読みなし):
  基準 = 手前 24 本の 1 時間足の終値の中央値。基準が手前 30 日の中央値から ±0.5% を超えて離れていたら置かない
  指値 = 基準 × (1 − d)。その 1 時間の安値が指値を割ったら指値で買えたとする。約定から 7 日 (168 本) は同じ深さを置かない
  出口 = +1h・+24h・+7 日の 1 時間足の終値。往復の手数料 0.2% を引く
"""
import json, os, statistics, sys, time, urllib.parse, urllib.request

H = 3600000
M = 60000
DEPTHS = [0.01, 0.02, 0.03, 0.05, 0.10]
FEE = 0.002

BN = ["USDCUSDT", "TUSDUSDT", "BUSDUSDT", "DAIUSDT", "SUSDUSDT", "USDPUSDT", "PAXUSDT", "USDSBUSDT", "USTUSDT",
      "FDUSDUSDT", "XUSDUSDT", "USD1USDT", "BFUSDUSDT", "USDEUSDT", "RLUSDUSDT", "USDSUSDT",
      "WBTCBTC", "BTCBBTC", "BETHETH", "WBETHETH", "BNSOLSOL"]
BN_WRAPS = {"WBTCBTC", "BTCBBTC", "BETHETH", "WBETHETH", "BNSOLSOL"}
# Bybit の USTCUSDT は 2022-05 の改名前 (UST) の足も持っている
BY = ["USDCUSDT", "BUSDUSDT", "DAIUSDT", "USTCUSDT", "USDEUSDT", "USDEUSDC", "PYUSDUSDT", "USDTBUSDT", "USD1USDT",
      "RLUSDUSDT", "USDSUSDT", "USDGUSDT", "USDCUSD1", "WBTCBTC", "METHETH", "BBSOLSOL"]
OK = ["USDC-USDT", "PYUSD-USDT", "RLUSD-USDT", "USDG-USDT", "USD1-USDT", "USDS-USDT", "STETH-ETH", "OKSOL-SOL"]
WRAPS = BN_WRAPS | {"METHETH", "BBSOLSOL", "STETH-ETH", "OKSOL-SOL"}
UST_END = 1652400000000  # 2022-05-13 00:00 UTC。Binance の USTUSDT の最後の足
# Binance の組 → 他の場の同じ組
SAME = {"USDCUSDT": [("bybit", "USDCUSDT"), ("okx", "USDC-USDT")], "BUSDUSDT": [("bybit", "BUSDUSDT")],
        "DAIUSDT": [("bybit", "DAIUSDT")], "USTUSDT": [("bybit", "USTCUSDT")], "USDEUSDT": [("bybit", "USDEUSDT")],
        "USD1USDT": [("bybit", "USD1USDT"), ("okx", "USD1-USDT")], "RLUSDUSDT": [("bybit", "RLUSDUSDT"), ("okx", "RLUSD-USDT")],
        "USDSUSDT": [("bybit", "USDSUSDT"), ("okx", "USDS-USDT")], "WBTCBTC": [("bybit", "WBTCBTC")]}


def get(url, tries=5):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 4 * i)
    raise RuntimeError(f"{url}: {err}")


# ---- 足の取得。どれも [t, o, h, l, c, 代金] の古い順で返す ----

def bn_klines(sym, interval, start, end):
    step = {"1h": H, "1m": M}[interval]
    out = []
    while start < end:
        q = urllib.parse.urlencode(dict(symbol=sym, interval=interval, startTime=start, endTime=end - 1, limit=1000))
        rows = get("https://data-api.binance.vision/api/v3/klines?" + q)
        if not rows:
            break
        out += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in rows]
        start = rows[-1][0] + step
        time.sleep(0.1)
    return out


def by_klines(sym, interval, start, end):
    iv = {"1h": "60", "1m": "1"}[interval]
    out, e = [], end - 1
    while e >= start:
        q = urllib.parse.urlencode(dict(category="spot", symbol=sym, interval=iv, start=start, end=e, limit=1000))
        d = get("https://api.bybit.com/v5/market/kline?" + q)
        rows = d.get("result", {}).get("list") or []
        if not rows:
            break
        out += [[int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[6])] for r in rows]
        e = int(rows[-1][0]) - 1
        time.sleep(0.12)
    return sorted({b[0]: b for b in out if start <= b[0] < end}.values())


def ok_klines(inst, interval, start, end):
    bar = {"1h": "1H", "1m": "1m"}[interval]
    out, after = [], end
    while after > start:
        q = urllib.parse.urlencode(dict(instId=inst, bar=bar, after=after, limit=100))
        d = get("https://www.okx.com/api/v5/market/history-candles?" + q)
        rows = d.get("data") or []
        if not rows:
            break
        out += [[int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in rows]
        after = int(rows[-1][0])
        time.sleep(0.11)
    return sorted({b[0]: b for b in out if start <= b[0] < end}.values())


def cb_klines(product, start, end):
    """Coinbase の 1 分足 (USD 建て)。代金は 量 × 終値 の見当"""
    out, s = [], start
    while s < end:
        e = min(end, s + 300 * M)
        q = urllib.parse.urlencode(dict(granularity=60, start=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(s / 1000)),
                                         end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime((e - 1) / 1000))))
        rows = get(f"https://api.exchange.coinbase.com/products/{product}/candles?" + q)
        if isinstance(rows, list):
            out += [[r[0] * 1000, r[3], r[2], r[1], r[4], r[5] * r[4]] for r in rows]  # [t, low, high, open, close, vol]
        s = e
        time.sleep(0.35)
    return sorted({b[0]: b for b in out if start <= b[0] < end}.values())


def kr_minutes(pair, start, end, max_pages=200):
    """Kraken の約定記録から 1 分足を作る (USD 建て)"""
    since = start * 1000000
    bars = {}
    for _ in range(max_pages):
        d = get(f"https://api.kraken.com/0/public/Trades?pair={pair}&since={since}&count=1000")
        if d.get("error"):
            break
        res = d["result"]
        rows = next(v for k, v in res.items() if k != "last")
        if not rows:
            break
        stop = False
        for p, q, t, *_ in rows:
            tm = int(float(t) * 1000)
            if tm >= end:
                stop = True
                break
            k = tm // M * M
            p, q = float(p), float(q)
            b = bars.get(k)
            if b is None:
                bars[k] = [k, p, p, p, p, p * q]
            else:
                b[2], b[3], b[4], b[5] = max(b[2], p), min(b[3], p), p, b[5] + p * q
        if stop or int(res["last"]) == since:
            break
        since = int(res["last"])
        time.sleep(1.1)
    return [bars[k] for k in sorted(bars)]


FETCH = {"binance": bn_klines, "bybit": by_klines, "okx": ok_klines}


def load(d, venue):
    return json.load(open(os.path.join(d, f"{venue}_1h.json")))


def cmd_fetch(d):
    os.makedirs(d, exist_ok=True)
    now = int(time.time() * 1000) // H * H
    for venue, syms in (("binance", BN), ("bybit", BY), ("okx", OK)):
        path = os.path.join(d, f"{venue}_1h.json")
        data = json.load(open(path)) if os.path.exists(path) else {"fetched": now, "bars": {}}
        for s in syms:
            if s in data["bars"]:
                continue
            try:
                data["bars"][s] = FETCH[venue](s, "1h", 1500000000000, now)
            except RuntimeError as e:
                print(venue, s, "取れない", e, flush=True)
                continue
            b = data["bars"][s]
            print(venue, s, len(b), "本", day(b[0][0]) if b else "—", "〜", day(b[-1][0]) if b else "—", flush=True)
            json.dump(data, open(path, "w"))


# ---- 決まり ----

def find_fills(bars, band=0.005, cooldown=168, exit_low=False, skip_gap=False):
    closes = [b[4] for b in bars]
    fills, busy = [], {x: -1 for x in DEPTHS}
    for i in range(720, len(bars)):
        if skip_gap and bars[i][0] - bars[i - 24][0] > 27 * H:
            continue  # skip_gap: 手前 24 本の中に取引の止まった時間がある (再開直後の古い基準で置かない)
        ref = statistics.median(closes[i - 24:i])
        base = statistics.median(closes[i - 720:i])
        if band is not None and abs(ref / base - 1) > band:
            continue
        for dep in DEPTHS:
            if i <= busy[dep]:
                continue
            L = ref * (1 - dep)
            if bars[i][3] >= L:
                continue
            busy[dep] = i + cooldown
            f = {"i": i, "t": bars[i][0], "d": dep, "ref": ref, "L": L, "low": bars[i][3]}
            for h in (1, 24, 168):
                j = i + h
                if j < len(bars):
                    px = bars[j][3] if exit_low else bars[j][4]  # exit_low: 出口の足の安値で売れた (悪い側の見当)
                    f[h] = px / L - 1 - FEE
                else:
                    f[h] = None
            f["worst"] = min(b[3] for b in bars[i:i + 169]) / L - 1
            fills.append(f)
    return fills


def day(t):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t / 1000))


def pct(x):
    return "  —  " if x is None else f"{x * 100:+.1f}%"


def table(title, fills):
    print(f"\n### {title}")
    print("深さ | 約定 | +1h 平均/中央値 | +24h 平均/中央値 | +7日 平均/中央値 | +7日に負け | 7日の最悪")
    for dep in DEPTHS:
        fs = [f for f in fills if f["d"] == dep]
        if not fs:
            print(f"{dep * 100:.0f}% | 0")
            continue
        cells = []
        for h in (1, 24, 168):
            v = [f[h] for f in fs if f[h] is not None]
            cells.append(f"{pct(statistics.mean(v))} / {pct(statistics.median(v))}" if v else "—")
        neg = sum(1 for f in fs if f[168] is not None and f[168] < 0)
        print(f"{dep * 100:.0f}% | {len(fs)} | " + " | ".join(cells) + f" | {neg} | {pct(min(f['worst'] for f in fs))}")


def run(bars_by_sym, **kw):
    allf = []
    for s, bars in bars_by_sym.items():
        for f in find_fills(bars, **kw):
            f["sym"] = s
            allf.append(f)
    return allf


def cmd_repro(d):
    data = load(d, "binance")
    print("取得:", day(data["fetched"]), "UTC")
    bars = data["bars"]
    for s, b in bars.items():
        print(f"  {s}: {len(b)} 本 {day(b[0][0])[:10] if b else '—'} 〜 {day(b[-1][0])[:10] if b else '—'}")
    base = run(bars)
    table("31 と同じ決まり (全期間・21 組)", base)
    table("2024 年以降", [f for f in base if f["t"] >= 1704067200000])
    print("\n約定の一覧 (深さ 3% 以上):")
    for f in sorted(base, key=lambda f: f["t"]):
        if f["d"] >= 0.03:
            print(f"  {day(f['t'])} {f['sym']:10s} {f['d'] * 100:.0f}% 指値{f['L']:.4f} 安値{f['low']:.4f} "
                  f"+1h{pct(f[1])} +24h{pct(f[24])} +7d{pct(f[168])} 最悪{pct(f['worst'])}")
    # 同じ日の約定は 1 つの事故。日付ごとにまとめる
    print("\n深さ 3% 以上の約定を日付でまとめる (同じ日の別の組は 1 回の事故):")
    for dep in (0.03, 0.05, 0.10):
        days = sorted({day(f["t"])[:10] for f in base if f["d"] == dep})
        print(f"  {dep * 100:.0f}%: {len(days)} 日  " + " ".join(days))
    # 感度
    for band in (0.01, 0.02, None):
        alt = run(bars, band=band)
        table(f"置く条件を ±{band * 100:.0f}% にゆるめる" if band else "置く条件なし", alt)
        ust = [f for f in alt if f["sym"] == "USTUSDT" and f["d"] >= 0.02]
        for f in ust:
            print(f"    UST {day(f['t'])} {f['d'] * 100:.0f}% +24h{pct(f[24])} +7d{pct(f[168])}")
    print("\n取引の止まったあと、再開した最初の 24 本の中の約定 (基準が止まる前の値段のまま):")
    for f in base:
        b = bars[f["sym"]]
        if b[f["i"]][0] - b[f["i"] - 24][0] > 27 * H:
            gap = max(b[k + 1][0] - b[k][0] for k in range(f["i"] - 24, f["i"])) // H
            print(f"  {day(f['t'])} {f['sym']} {f['d'] * 100:.0f}% 止まっていた {gap} 時間 "
                  f"+24h{pct(f[24])} +7d{pct(f[168])}")
    table("再開直後の約定を除く", run(bars, skip_gap=True))
    table("出口を足の安値にする (悪い側)", run(bars, exit_low=True))
    table("休みを 24 時間にする", run(bars, cooldown=24))
    table("ステーブルだけ (包みを除く)", [f for f in base if f["sym"] not in WRAPS])
    table("包みだけ", [f for f in base if f["sym"] in WRAPS])


def cmd_venues(d):
    for venue in ("bybit", "okx"):
        data = load(d, venue)
        print(f"\n## {venue}  取得 {day(data['fetched'])} UTC")
        for s, b in data["bars"].items():
            print(f"  {s}: {len(b)} 本 {day(b[0][0])[:10] if b else '—'} 〜 {day(b[-1][0])[:10] if b else '—'}")
        # Bybit の USTCUSDT は 2022-05-13 からは 1:1 を捨てた別の通貨 (USTC)。約定はそれより前だけ数える (出口の値段は後も使う)
        fills = [f for f in run(data["bars"]) if not (f["sym"] == "USTCUSDT" and f["t"] >= UST_END)]
        table(f"{venue} 全部", fills)
        table(f"{venue} ステーブル", [f for f in fills if f["sym"] not in WRAPS])
        table(f"{venue} 包み", [f for f in fills if f["sym"] in WRAPS])
        table(f"{venue} 2024 年以降", [f for f in fills if f["t"] >= 1704067200000])
        print("\n約定の一覧 (深さ 2% 以上)。代金 = その 1 時間と次の 1 時間で、足まるごと指値より下の 1 分足の代金 (下限):")
        for f in sorted(fills, key=lambda f: f["t"]):
            if f["d"] < 0.02:
                continue
            try:
                m = FETCH[venue](f["sym"], "1m", f["t"], f["t"] + 2 * H)
                vol = sum(b[5] for b in m if b[2] < f["L"])
            except RuntimeError:
                vol = None
            print(f"  {day(f['t'])} {f['sym']:11s} {f['d'] * 100:.0f}% 指値{f['L']:.4f} 安値{f['low']:.4f} "
                  f"+1h{pct(f[1])} +24h{pct(f[24])} +7d{pct(f[168])} 最悪{pct(f['worst'])} 代金{'—' if vol is None else f'{vol:,.0f}'}")


def cmd_cross(d):
    """Binance の約定 (深さ 2% 以上、Bybit の足がある 2021-10 以降) の瞬間に、他の場の同じ組がいくらだったか"""
    bn = load(d, "binance")["bars"]
    fills = [f for f in run(bn) if f["d"] >= 0.02 and f["sym"] in SAME and f["t"] >= 1634860800000]
    seen = set()
    print("Binance で刺さった 1 時間の中で、Binance の 1 分足の安値が最初に指値を割った分を見る。")
    print("他の場の値段は、その 1 つ前の分の終値 (先読みなし) と、その分の安値。基準 = Binance の基準 (ref) からの離れ")
    for f in sorted(fills, key=lambda f: f["t"]):
        key = (f["sym"], f["t"])
        if key in seen:
            continue
        seen.add(key)
        deps = sorted(g["d"] for g in fills if (g["sym"], g["t"]) == key)
        m = {b[0]: b for b in bn_klines(f["sym"], "1m", f["t"] - 5 * M, f["t"] + 2 * H)}
        hit = next((t for t in sorted(m) if t >= f["t"] and m[t][3] < f["L"]), None)
        if hit is None:
            print(f"\n{day(f['t'])} {f['sym']} 1 分足で指値割れが見つからない")
            continue
        print(f"\n{day(f['t'])} {f['sym']} 深さ {', '.join(f'{x * 100:.0f}%' for x in deps)}  割った分 {day(hit)}  "
              f"Binance 安値 {pct(m[hit][3] / f['ref'] - 1)} (+24h 損益 {pct(f[24])}, +7d {pct(f[168])})")
        for venue, sym in SAME[f["sym"]]:
            try:
                o = {b[0]: b for b in FETCH[venue](sym, "1m", f["t"] - 5 * M, f["t"] + 2 * H)}
            except RuntimeError as e:
                print(f"   {venue} {sym}: 取れない {e}")
                continue
            prev = o.get(hit - M)
            cur = o.get(hit)
            lo2h = min((b[3] for t, b in o.items() if t >= f["t"]), default=None)
            print(f"   {venue:5s} {sym:10s} 直前の終値 {pct(prev[4] / f['ref'] - 1) if prev else '足なし'}  "
                  f"同じ分の安値 {pct(cur[3] / f['ref'] - 1) if cur else '足なし'}  "
                  f"2 時間の安値 {pct(lo2h / f['ref'] - 1) if lo2h else '—'}")


EVENTS = [
    ("UST 2022-05", "2022-05-07", "2022-05-14", [
        ("binance", "USTUSDT"), ("binance", "USTBUSD"), ("bybit", "USTCUSDT"), ("coinbase", "UST-USD"), ("coinbase", "USDT-USD")]),
    ("USDC 2023-03", "2023-03-10", "2023-03-14", [
        ("binance", "USDCUSDT"), ("bybit", "USDCUSDT"), ("okx", "USDC-USDT"), ("kraken", "USDCUSD"), ("coinbase", "USDT-USD")]),
    ("USDe 2025-10", "2025-10-10", "2025-10-12", [
        ("binance", "USDEUSDT"), ("binance", "USDEUSDC"), ("bybit", "USDEUSDT"), ("bybit", "USDEUSDC"), ("kraken", "USDEUSD")]),
]


def ts(s):
    return int(time.mktime(time.strptime(s, "%Y-%m-%d")) - time.timezone) * 1000


def fetch_1m(venue, sym, a, b):
    if venue == "coinbase":
        return cb_klines(sym, a, b)
    if venue == "kraken":
        return kr_minutes(sym, a, b)
    return FETCH[venue](sym, "1m", a, b)


def cmd_events(d):
    for name, a, b, legs in EVENTS:
        a, b = ts(a), ts(b)
        path = os.path.join(d, f"event_{name.split()[0]}.json")
        if os.path.exists(path):
            series = json.load(open(path))
        else:
            series = {}
            for venue, sym in legs:
                try:
                    series[f"{venue}:{sym}"] = fetch_1m(venue, sym, a, b)
                except RuntimeError as e:
                    print(name, venue, sym, "取れない", e)
            json.dump(series, open(path, "w"))
        print(f"\n## {name}  ({day(a)} 〜 {day(b)} UTC, 1 分足)")
        print("場:組 | 足の数 | 最安値 (時刻) | 0.99 割れの分数 | 0.97 割れ | 0.95 割れ | 最後の終値 | 最安値までの代金")
        for k, bars in series.items():
            if not bars:
                print(f"{k} | 0")
                continue
            lo = min(bars, key=lambda x: x[3])
            n = [sum(1 for x in bars if x[4] < th) for th in (0.99, 0.97, 0.95)]
            print(f"{k} | {len(bars)} | {lo[3]:.4f} ({day(lo[0])}) | {n[0]} | {n[1]} | {n[2]} | {bars[-1][4]:.4f} | "
                  f"{sum(x[5] for x in bars if x[0] <= lo[0]):,.0f}")
        # 1 時間ごとの終値を並べる (場どうしのずれが見える)
        keys = [k for k in series if series[k]]
        hourly = {k: {x[0] // H * H: x[4] for x in series[k]} for k in keys}
        lows = {k: {} for k in keys}
        for k in keys:
            for x in series[k]:
                h = x[0] // H * H
                lows[k][h] = min(lows[k].get(h, 9), x[3])
        print("\n時刻 (UTC) | " + " | ".join(keys) + "   (各場: その 1 時間の安値 / 終値)")
        for h in range(a, b, H):
            row = [f"{lows[k].get(h, float('nan')):.3f}/{hourly[k].get(h, float('nan')):.3f}" for k in keys]
            if any(lows[k].get(h, 1) < 0.995 for k in keys if "USDT-USD" not in k):
                print(day(h) + " | " + " | ".join(row))
        # 判別の決まりを当てる: Binance の 1 分足の終値が −3% を割った分に、他の場の直前の分の終値の中央値が −1% 以内か
        main = keys[0]
        others = [k for k in keys[1:] if "USDT-USD" not in k and not k.startswith("binance")]
        mm = {x[0]: x for x in series[main]}
        om = {k: {x[0]: x for x in series[k]} for k in others}
        print(f"\n判別の当てはめ ({main} の 1 分足の安値で見る。他の場 = {', '.join(others)})")
        for th in (0.98, 0.97, 0.95, 0.90):
            hits = [t for t in sorted(mm) if mm[t][3] < th]
            if not hits:
                print(f"  {th:.2f} 割れ: 無し")
                continue
            t0 = hits[0]
            vals = []
            for k in others:
                prev = max((t for t in om[k] if t < t0), default=None)
                if prev is not None and t0 - prev <= 10 * M:
                    vals.append((k, om[k][prev][4]))
            local = [k for k, v in vals if v >= 0.99]
            print(f"  {th:.2f} 割れ 最初 {day(t0)}: 他の場の直前の終値 " +
                  ", ".join(f"{k} {v:.4f}" for k, v in vals) +
                  f"  → {'板だけのずれに見える' if vals and len(local) == len(vals) else '他の場も下げている'}")


if __name__ == "__main__":
    cmds = {"fetch": cmd_fetch, "repro": cmd_repro, "venues": cmd_venues, "cross": cmd_cross, "events": cmd_events}
    if len(sys.argv) >= 3 and sys.argv[1] in cmds:
        cmds[sys.argv[1]](sys.argv[2])
    else:
        print(__doc__)
