"""配布 (エアドロップ) つきで上場したトークンを、上場後に perp で売ったらどうだったかを公開データで調べる。

標準ライブラリだけ・鍵なし・読み取りだけ (売買はしない)。キャッシュは /tmp/tge_short_cache (URL ごと)。

使い方:
  python3 -I scripts/tge_short.py resolve     # 銘柄ごとに、現物・perp の最初の足を 4 つの場で探して表にする
  python3 -I scripts/tge_short.py study       # 売りの決まりを当てて集計 (resolve の結果を使う。無ければ先に作る)
  python3 -I scripts/tge_short.py study nobase  # 比べ先 (Binance の新規 perp 全部) を省く
  python3 -I scripts/tge_short.py study asof=2026-12-13  # その日を「いま」として集計 (その日のキャッシュを使い回す)

対象 (値段を見る前に決めた。日付は記憶によるもので、取引所の最初の足で突き合わせる):
  A = 2024 年以降に配布つきでトークンを出した無期限先物 DEX・取引の基盤 (wiki の 7 つ + 同じ種類で名前を挙げられるもの)
  B = 2024 年以降に、ポイント・エアドロップを主な配り方にして上場した大きめのトークン (名前を挙げられるもの全部)
  2026 年の B は名前を挙げられないので入っていない (2026 年は A の DIME・EDGE・GRVT・XTEN だけ)。
  「名前を挙げられるもの」なので、話題になった銘柄に寄っている。いま perp が残っているかでは選んでいない
  (Binance・Bybit は廃止済みの perp の足も返す)。

決まり (最初に決めた分だけ):
  TGE の時刻 = Binance・Bybit・OKX の現物の最初の 1 時間足のうち一番早いもの (記憶の日付の ±3 日以内なら)。
               無ければ記憶の日付の翌日 00:00 UTC。
  T0 = max(TGE, 4 つの場 (Binance・Bybit・Hyperliquid・OKX) のどこかに perp ができた時刻)
  売り R1: T0+1 日に売り、30 日持つ   R2: T0+1 日・60 日   R3: T0+7 日・30 日   R4: T0+7 日・60 日
       R5: R1 に +20% の損切り (1 時間足の高値が建値 × 1.2 に届いたら、その値か始値の高いほうで買い戻す)
  場: 売る時点で perp がある場のうち Binance → Bybit → Hyperliquid → OKX の順で最初のもの。値段は 1 時間足の始値
  損益 (売り側、建値に対する比): 値動き + 資金調達の受け払い (実績) − 費用 0.3% (taker 0.05% × 2 + 滑り 0.1% × 2)
  BTC 対比: 同額の BTCUSDT (Binance perp) の買いを足す。BTC の資金調達も入れ、費用は合計 0.5%
  途中の最悪の含み損: 1 時間足の高値で (値段だけ)
比べるもの:
  (1) Binance に 2024 年以降にできた USDT 建て perp のうち対象に入っていないもの全部に、同じ決まり (T0 = 最初の足)。
      値段だけ (資金調達は取らない。2026-12-13 の実行中に Binance の fundingRate が 403 を返すようになったため)
  (2) 古いアルト 20 銘柄 (固定) を、同じ日に同じ長さだけ売った平均 (値段だけ、BTC 対比)
点検: 中央値、上位 3 件を除いた平均、月ごとにまとめた t 値、売った日の順で半分に分けた符号
"""

import hashlib
import json
import math
import os
import statistics as st
import sys
import time
import urllib.error
import urllib.request

CACHE = "/tmp/tge_short_cache"
H = 3600_000
D = 86400_000
NOW = int(time.time() * 1000) // D * D  # 日の境目に切り下げる (キャッシュの鍵を安定させるため)
FEE = 0.003
FEE_HEDGED = 0.005
STOP = 0.20
RULES = [("R1", 1, 30, False), ("R2", 1, 60, False), ("R3", 7, 30, False), ("R4", 7, 60, False), ("R5", 1, 30, True)]
OLD_ALTS = ["ETH", "SOL", "XRP", "DOGE", "ADA", "AVAX", "LINK", "DOT", "LTC", "BCH",
            "TRX", "UNI", "ATOM", "NEAR", "FIL", "APT", "ARB", "OP", "SUI", "AAVE"]

# (記号, 組, 記憶の TGE 日)。値段を見る前に書いた一覧。
TOKENS = [
    # A: 無期限先物 DEX・取引の基盤
    ("JUP", "A", "2024-01-31"), ("AEVO", "A", "2024-03-13"), ("PRCL", "A", "2024-04-16"), ("DRIFT", "A", "2024-05-16"),
    ("ZEX", "A", "2024-06-27"), ("ORDER", "A", "2024-08-26"), ("HYPE", "A", "2024-11-29"), ("F", "A", "2024-12-06"),
    ("BLUE", "A", "2024-12-11"), ("KILO", "A", "2025-03-27"), ("MYX", "A", "2025-05-06"), ("AVNT", "A", "2025-09-09"),
    ("ASTER", "A", "2025-09-17"), ("LIT", "A", "2025-12-30"), ("DIME", "A", "2026-03-05"), ("EDGE", "A", "2026-03-31"),
    ("GRVT", "A", "2026-07-30"), ("XTEN", "A", "2026-11-30"),
    # B: 配布つきで上場した大きめのトークン (2024)
    ("MANTA", "B", "2024-01-18"), ("ALT", "B", "2024-01-25"), ("DYM", "B", "2024-02-06"), ("STRK", "B", "2024-02-20"),
    ("ETHFI", "B", "2024-03-18"), ("ENA", "B", "2024-04-02"), ("W", "B", "2024-04-03"), ("TNSR", "B", "2024-04-08"),
    ("SAGA", "B", "2024-04-09"), ("OMNI", "B", "2024-04-17"), ("MERL", "B", "2024-04-19"), ("REZ", "B", "2024-04-30"),
    ("KMNO", "B", "2024-04-30"), ("MODE", "B", "2024-05-07"), ("NOT", "B", "2024-05-16"), ("TAIKO", "B", "2024-06-05"),
    ("IO", "B", "2024-06-11"), ("ZK", "B", "2024-06-17"), ("ZRO", "B", "2024-06-20"), ("BLAST", "B", "2024-06-26"),
    ("DOGS", "B", "2024-08-26"), ("CATI", "B", "2024-09-20"), ("HMSTR", "B", "2024-09-26"), ("EIGEN", "B", "2024-10-01"),
    ("CARV", "B", "2024-10-10"), ("PUFFER", "B", "2024-10-14"), ("DEEP", "B", "2024-10-14"), ("DBR", "B", "2024-10-17"),
    ("SCR", "B", "2024-10-22"), ("X", "B", "2024-10-24"), ("GRASS", "B", "2024-10-28"), ("SWELL", "B", "2024-11-07"),
    ("ZRC", "B", "2024-11-25"), ("MAJOR", "B", "2024-11-28"), ("MOVE", "B", "2024-12-09"), ("ME", "B", "2024-12-10"),
    ("VANA", "B", "2024-12-16"), ("PENGU", "B", "2024-12-17"), ("USUAL", "B", "2024-12-18"),
    # B (2025)
    ("BIO", "B", "2025-01-03"), ("SONIC", "B", "2025-01-07"), ("PLUME", "B", "2025-01-21"), ("ANIME", "B", "2025-01-23"),
    ("BERA", "B", "2025-02-06"), ("LAYER", "B", "2025-02-11"), ("IP", "B", "2025-02-13"), ("KAITO", "B", "2025-02-20"),
    ("SHELL", "B", "2025-02-27"), ("RED", "B", "2025-03-06"), ("BMT", "B", "2025-03-18"), ("NIL", "B", "2025-03-24"),
    ("PARTI", "B", "2025-03-25"), ("WAL", "B", "2025-03-27"), ("BABY", "B", "2025-04-10"), ("KERNEL", "B", "2025-04-14"),
    ("WCT", "B", "2025-04-15"), ("HYPER", "B", "2025-04-22"), ("ZORA", "B", "2025-04-23"), ("INIT", "B", "2025-04-24"),
    ("SIGN", "B", "2025-04-28"), ("OBOL", "B", "2025-05-07"), ("SXT", "B", "2025-05-08"), ("DOOD", "B", "2025-05-09"),
    ("SOON", "B", "2025-05-23"), ("HUMA", "B", "2025-05-26"), ("SOPH", "B", "2025-05-28"), ("RESOLV", "B", "2025-06-10"),
    ("HOME", "B", "2025-06-10"), ("SPK", "B", "2025-06-17"), ("NEWT", "B", "2025-06-24"), ("H", "B", "2025-06-25"),
    ("SAHARA", "B", "2025-06-26"), ("ERA", "B", "2025-07-17"), ("TREE", "B", "2025-07-29"), ("PROVE", "B", "2025-08-05"),
    ("TOWNS", "B", "2025-08-05"), ("HEMI", "B", "2025-08-29"), ("SOMI", "B", "2025-09-02"), ("OPEN", "B", "2025-09-08"),
    ("LINEA", "B", "2025-09-10"), ("ZKC", "B", "2025-09-15"), ("BARD", "B", "2025-09-18"), ("0G", "B", "2025-09-22"),
    ("XPL", "B", "2025-09-25"), ("MIRA", "B", "2025-09-26"), ("EDEN", "B", "2025-09-30"), ("2Z", "B", "2025-10-02"),
    ("ENSO", "B", "2025-10-14"), ("TURTLE", "B", "2025-10-22"), ("MET", "B", "2025-10-23"), ("KITE", "B", "2025-11-03"),
    ("MMT", "B", "2025-11-04"), ("ALLO", "B", "2025-11-11"), ("MON", "B", "2025-11-24"),
]
# 同じ記号の別物を避けるための上書き (resolve の表を見て、値段の集計の前に入れた)。{記号: {場: 使う名前 または None}}
OVERRIDE = {}
VENUES = ["binance", "bybit", "hl", "okx"]
STAT = {"req": 0}


def ts(day):
    return int(time.mktime(time.strptime(day + " UTC", "%Y-%m-%d %Z")) - time.timezone) * 1000


def day(t, fmt="%Y-%m-%d"):
    return time.strftime(fmt, time.gmtime(t / 1000))


def cget(url, body=None, fresh=False):
    """URL ごとにキャッシュする GET / POST。存在しない銘柄 (HTTP 400 など) は None。"""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.sha1((url + json.dumps(body or "")).encode()).hexdigest() + ".json")
    if os.path.exists(p) and not fresh:
        with open(p) as f:
            return json.load(f)
    out = None
    for a in range(7):
        STAT["req"] += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script", "Content-Type": "application/json"},
                                         data=json.dumps(body).encode() if body else None)
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 422, 500, 403) and a >= (0 if e.code in (400, 404, 422) else 2):
                out = None
                break
            time.sleep(70 if e.code in (429, 418) else 3 * (a + 1))
        except Exception:
            time.sleep(3 * (a + 1))
    else:
        raise SystemExit("届かない: " + url)
    time.sleep(0.7 if "fundingRate?" in url else 0.12)  # Binance の資金調達率は 5 分 500 回まで
    with open(p, "w") as f:
        json.dump(out, f)
    return out


# ---- 場ごとの足 [t, o, h, l, c] と資金調達 [(t, rate)]。rate は買いが払う向きが正

def bn_kl(sym, itv, t0, t1, fut=True):
    base = "https://fapi.binance.com/fapi/v1/klines" if fut else "https://api.binance.com/api/v3/klines"
    lim = 1500 if fut else 1000
    step = H if itv == "1h" else D
    out, s = [], t0
    while s < t1:
        e = min(t1, s + lim * step)
        c = cget(f"{base}?symbol={sym}&interval={itv}&startTime={s}&endTime={e - 1}&limit={lim}")
        if not c:
            if c is None:
                return out
        else:
            out += [[x[0], float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in c]
        s = e
    return out


def bn_first(sym, since, fut=True):
    base = "https://fapi.binance.com/fapi/v1/klines" if fut else "https://api.binance.com/api/v3/klines"
    c = cget(f"{base}?symbol={sym}&interval=1h&startTime={since}&limit=1")
    return c[0][0] if c else None


def by_kl(sym, itv, t0, t1, cat="linear"):
    step = H if itv == "60" else D
    out, s = {}, t0
    while s < t1:
        e = min(t1, s + 1000 * step)
        r = cget(f"https://api.bybit.com/v5/market/kline?category={cat}&symbol={sym}&interval={itv}&start={s}&end={e - 1}&limit=1000")
        if not r or r.get("retCode") != 0:
            return []
        for x in r["result"]["list"]:
            out[int(x[0])] = [int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])]
        s = e
    return [out[k] for k in sorted(out)]


def by_first(sym, since, cat="linear"):
    d = by_kl(sym, "D", since // D * D, NOW, cat)
    if not d:
        return None
    h = by_kl(sym, "60", d[0][0] - D, d[0][0] + 2 * D, cat)
    h = [x for x in h if x[0] >= since]
    return h[0][0] if h else d[0][0]


def okx_kl(inst, bar, t0, t1):
    out, after = {}, t1
    while after > t0:
        r = cget(f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar={bar}&after={after}&limit=100")
        if not r or r.get("code") != "0" or not r["data"]:
            break
        for x in r["data"]:
            out[int(x[0])] = [int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])]
        after = min(int(x[0]) for x in r["data"])
    return [out[k] for k in sorted(out) if k >= t0]


def okx_first(inst, since):
    d = okx_kl(inst, "1Dutc", since // D * D, NOW)
    if not d:
        return None
    h = [x for x in okx_kl(inst, "1H", d[0][0] - D, d[0][0] + 2 * D) if x[0] >= since]
    return h[0][0] if h else d[0][0]


def hl_kl(coin, itv, t0, t1):
    out, s = {}, t0
    step = H if itv == "1h" else D
    while s < t1:
        e = min(t1, s + 4000 * step)
        c = cget("https://api.hyperliquid.xyz/info", {"type": "candleSnapshot", "req": {"coin": coin, "interval": itv, "startTime": s, "endTime": e - 1}})
        for x in c or []:
            out[x["t"]] = [x["t"], float(x["o"]), float(x["h"]), float(x["l"]), float(x["c"])]
        s = e
    return [out[k] for k in sorted(out)]


def hl_first(coin, since):
    d = hl_kl(coin, "1d", since // D * D, NOW)
    if not d:
        return None
    h = [x for x in hl_kl(coin, "1h", d[0][0] - D, d[0][0] + 2 * D) if x[0] >= since]
    return h[0][0] if h else d[0][0]


def bn_fund(sym, t0, t1):
    out, s = [], t0
    while s < t1:
        r = cget(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={s}&endTime={t1 - 1}&limit=1000")
        if r is None:  # まれに 403 が返る組み合わせがある。endTime を外して取り直す (範囲の外は使う側で捨てる)
            r = cget(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={s}&limit=1000")
        if not r:
            break
        out += [(x["fundingTime"], float(x["fundingRate"])) for x in r]
        if len(r) < 1000 or r[-1]["fundingTime"] >= t1:
            break
        s = r[-1]["fundingTime"] + 1
    return out


def by_fund(sym, t0, t1):
    out, e = {}, t1
    while e > t0:
        r = cget(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={t0}&endTime={e - 1}&limit=200")
        if not r or r.get("retCode") != 0 or not r["result"]["list"]:
            break
        for x in r["result"]["list"]:
            out[int(x["fundingRateTimestamp"])] = float(x["fundingRate"])
        if len(r["result"]["list"]) < 200:
            break
        e = min(out)
    return sorted(out.items())


def hl_fund(coin, t0, t1):
    out, s = [], t0
    while s < t1:
        r = cget("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": coin, "startTime": s, "endTime": t1 - 1})
        if not r:
            break
        out += [(x["time"], float(x["fundingRate"])) for x in r]
        if len(r) < 500:
            break
        s = r[-1]["time"] + 1
    return out


def okx_fund(inst, t0, t1):
    out, after = {}, t1
    while after > t0:
        r = cget(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={inst}&after={after}&limit=100")
        if not r or r.get("code") != "0" or not r["data"]:
            break
        for x in r["data"]:
            out[int(x["fundingTime"])] = float(x["realizedRate"] or x["fundingRate"])
        after = min(out)
    return sorted((t, v) for t, v in out.items() if t >= t0)


def names(sym, venue, spot=False):
    ov = OVERRIDE.get(sym, {}).get(venue + ("_spot" if spot else ""), "-")
    if ov != "-":
        return [ov] if ov else []
    if venue in ("binance", "bybit"):
        return [sym + "USDT"] if spot else [sym + "USDT", "1000" + sym + "USDT"]
    if venue == "okx":
        return [sym + "-USDT"] if spot else [sym + "-USDT-SWAP"]
    return [sym, "k" + sym]


FIRST = {"binance": lambda n, s: bn_first(n, s), "bybit": lambda n, s: by_first(n, s),
         "okx": okx_first, "hl": hl_first}
FIRST_SPOT = {"binance": lambda n, s: bn_first(n, s, False), "bybit": lambda n, s: by_first(n, s, "spot"), "okx": okx_first}
KL = {"binance": lambda n, a, b: bn_kl(n, "1h", a, b), "bybit": lambda n, a, b: by_kl(n, "60", a, b),
      "okx": lambda n, a, b: okx_kl(n, "1H", a, b), "hl": lambda n, a, b: hl_kl(n, "1h", a, b)}
KL_SPOT = {"binance": lambda n, a, b: bn_kl(n, "1h", a, b, False), "bybit": lambda n, a, b: by_kl(n, "60", a, b, "spot"),
           "okx": lambda n, a, b: okx_kl(n, "1H", a, b)}
FUND = {"binance": bn_fund, "bybit": by_fund, "okx": okx_fund, "hl": hl_fund}


def first_of(table, sym, venue, since, spot=False):
    """(名前, 最初の足の時刻, 前からあったか)。since の 2 日以内に足があれば「前からあった」= 同じ記号の別物の疑い。"""
    for n in names(sym, venue, spot):
        t = table[venue](n, since)
        if t is not None:
            return n, t, t - since < 2 * D
    return None, None, False


def resolve():
    rows = []
    for sym, grp, mem in TOKENS:
        m = ts(mem)
        r = {"sym": sym, "grp": grp, "mem": m, "spot": {}, "perp": {}, "flags": []}
        for v in ("binance", "bybit", "okx"):
            n, t, pre = first_of(FIRST_SPOT, sym, v, m - 20 * D, True)
            if t and pre:
                r["flags"].append(f"{v} 現物が記憶の 20 日前より前からある")
            elif t:
                r["spot"][v] = [n, t]
        for v in VENUES:
            n, t, pre = first_of(FIRST, sym, v, m - 75 * D)
            if t and pre:
                r["flags"].append(f"{v} perp が記憶の 75 日前より前からある")
            elif t:
                r["perp"][v] = [n, t]
        obs = min((x[1] for x in r["spot"].values()), default=None)
        if obs is not None and abs(obs - m) <= 3 * D + D:
            r["tge"], r["tge_src"] = obs, "現物の最初の足"
        else:
            r["tge"], r["tge_src"] = m + D, "記憶の日付の翌日"
            if obs is not None:
                r["flags"].append(f"現物の最初の足 {day(obs)} が記憶と 3 日より離れている")
        pf = min((x[1] for x in r["perp"].values()), default=None)
        r["t0"] = max(r["tge"], pf) if pf is not None else None
        rows.append(r)
        print(f"{sym:7s} {grp} 記憶 {mem} TGE {day(r['tge'], '%Y-%m-%d %H')} ({r['tge_src']}) perp: "
              + " ".join(f"{v}={(x[1] - r['tge']) / D:+.1f}日" for v, x in r["perp"].items())
              + ("" if r["perp"] else "無し") + (" | " + "; ".join(r["flags"]) if r["flags"] else ""), flush=True)
    with open(os.path.join(CACHE, "resolved.json"), "w") as f:
        json.dump(rows, f)
    return rows


# ---- 売りの決まり

_btc = {}


def btc():
    if not _btc:
        for x in bn_kl("BTCUSDT", "1h", ts("2023-12-01"), NOW):
            _btc[x[0]] = x
        _btc["fund"] = bn_fund("BTCUSDT", ts("2023-12-01"), NOW)
    return _btc


def trade(venue, name, te, hold_days, stop, with_funding=True, pre=None):
    """te (1 時間に切り上げ) に売り、hold_days 後に買い戻す。まだ終わっていなければ None。"""
    te = -(-te // H) * H
    tx = te + hold_days * D
    if tx > NOW:
        return None
    bars = pre if pre is not None else {x[0]: x for x in KL[venue](name, te, tx + H)}
    if te not in bars:
        return {"err": "建てる時刻の足が無い"}
    b = btc()
    entry = bars[te][1]
    mae = mae_h = 0.0
    t, exit_px, note = te, None, ""
    last = te
    while t < tx:
        x = bars.get(t)
        if x:
            last = t
            mae = max(mae, x[2] / entry - 1)
            if t in b and te in b:
                mae_h = max(mae_h, x[2] / entry - b[t][3] / b[te][1])
            if stop and x[2] >= entry * (1 + STOP):
                exit_px, tx, note = max(x[1], entry * (1 + STOP)), t + H, "損切り"
                break
        t += H
    if exit_px is None:
        if tx in bars:
            exit_px = bars[tx][1]
        else:
            exit_px, note = bars[last][4], f"足が {day(last)} で切れた"
    fund = None
    if with_funding:
        fr = FUND[venue](name, te, tx)
        if fr:  # 1 件も返らないときは「取れなかった」扱い (集計に件数を出す)
            fund = sum(r * (bars.get(ft // H * H, [0, entry])[1]) / entry for ft, r in fr if te <= ft < tx)
    px = 1 - exit_px / entry
    out = {"te": te, "tx": tx, "venue": venue, "entry": entry, "px": px, "fund": fund, "mae": mae, "mae_h": mae_h, "note": note}
    if te in b and (tx in b):
        bleg = b[tx][1] / b[te][1] - 1
        bfund = -sum(r for ft, r in b["fund"] if te <= ft < tx)
        out["btc"] = bleg
        out["px_h"] = px + bleg
        out["net_h"] = px + bleg + (fund or 0.0) + bfund - FEE_HEDGED
    out["net"] = px + (fund or 0.0) - FEE
    return out


def pick_venue(perp, te):
    for v in VENUES:
        if v in perp and perp[v][1] <= te:
            return v, perp[v][0]
    return None, None


def basket(te, hold_days):
    """古いアルト 20 銘柄を同じ時刻に売った平均 (値段だけ、BTC 対比)。"""
    te = -(-te // H) * H
    tx = te + hold_days * D
    b = btc()
    v = []
    for a in OLD_ALTS:
        k = _alts.setdefault(a, {x[0]: x[1] for x in bn_kl(a + "USDT", "1h", ts("2023-12-01"), NOW)})
        if te in k and tx in k:
            v.append(1 - k[tx] / k[te] + b[tx][1] / b[te][1] - 1)
    return st.mean(v) if v else None


_alts = {}


def pct(x):
    return "   n/a" if x is None else f"{x * 100:+6.1f}%"


def line(label, xs, times=None):
    xs = [x for x in xs]
    if len(xs) < 5:
        return f"  {label:34s} n={len(xs)} (少ない)"
    s = sorted(xs)
    out = f"  {label:34s} n={len(xs):3d} 平均 {pct(st.mean(xs))} 中央値 {pct(st.median(xs))} 勝率 {sum(x > 0 for x in xs) / len(xs):4.0%} 上位3除く {pct(st.mean(s[:-3]))} 下位3除く {pct(st.mean(s[3:]))}"
    if times:
        bym = {}
        for t, x in zip(times, xs):
            bym.setdefault(day(t, "%Y-%m"), []).append(x)
        m = [st.mean(v) for v in bym.values()]
        if len(m) > 2 and st.stdev(m) > 0:
            out += f" 月ごと t {st.mean(m) / (st.stdev(m) / math.sqrt(len(m))):+.1f} ({len(m)} か月)"
        o = sorted(zip(times, xs))
        a, b = [x for _, x in o[:len(o) // 2]], [x for _, x in o[len(o) // 2:]]
        out += f" 前半 {pct(st.mean(a))} 後半 {pct(st.mean(b))}"
    return out


def q(xs, p):
    s = sorted(xs)
    return s[int(p * (len(s) - 1))]


def summarize(title, trades, price_only=False):
    """trades = [(sym, grp, trade)]"""
    ok = [(s, g, t) for s, g, t in trades if t and "err" not in t and "net_h" in t]
    print(f"\n--- {title}: {len(ok)} 件")
    if len(ok) < 5:
        return
    T = [t["te"] for _, _, t in ok]
    print(line("値動きだけ (売り)", [t["px"] for _, _, t in ok], T))
    print(line("値動きだけ (BTC 対比)", [t["px_h"] for _, _, t in ok], T))
    if not price_only:
        f = [t["fund"] for _, _, t in ok if t["fund"] is not None]
        print(line(f"資金調達 (受け取りが正、{len(ok) - len(f)} 件は取れず 0 扱い)", f))
        print(line("損益 (資金調達・費用込み)", [t["net"] for _, _, t in ok], T))
        print(line("損益 (BTC 対比、資金調達・費用込み)", [t["net_h"] for _, _, t in ok], T))
    m = [t["mae"] for _, _, t in ok]
    mh = [t["mae_h"] for _, _, t in ok]
    print(f"  途中の最悪の含み損 (値段だけ): 中央値 {pct(-st.median(m))} 75% 点 {pct(-q(m, .75))} 90% 点 {pct(-q(m, .9))} 最悪 {pct(-max(m))} | "
          f"20% 超 {sum(x > .2 for x in m)} 件 50% 超 {sum(x > .5 for x in m)} 件 100% 超 {sum(x > 1 for x in m)} 件 | BTC 対比の最悪 中央値 {pct(-st.median(mh))} 最悪 {pct(-max(mh))}")
    n = sum(1 for _, _, t in ok if t["note"] == "損切り")
    cut = sum(1 for _, _, t in ok if t["note"].startswith("足が"))
    if n or cut:
        print(f"  損切りにかかった {n} 件、足が途中で切れた {cut} 件")


def study(with_base):
    p = os.path.join(CACHE, "resolved.json")
    rows = json.load(open(p)) if os.path.exists(p) else resolve()
    print("取得:", day(NOW, "%Y-%m-%d %H:%M UTC"), " 対象", len(rows), "銘柄 (A", sum(r["grp"] == "A" for r in rows), "/ B", sum(r["grp"] == "B" for r in rows), ")")
    noperp = [r["sym"] for r in rows if r["t0"] is None]
    print("4 つの場のどこにも perp が見つからない:", ", ".join(noperp) or "無し")
    have = [r for r in rows if r["t0"] is not None]
    print("\n== perp ができた日 (TGE からの日数。マイナスは上場前の perp) ==")
    for v in VENUES:
        d = [(r["perp"][v][1] - r["tge"]) / D for r in have if v in r["perp"]]
        if d:
            print(f"  {v:8s} {len(d):3d} 銘柄  中央値 {st.median(d):+6.1f} 日  TGE 当日まで (≦1 日) {sum(x <= 1 for x in d)}  7 日以内 {sum(x <= 7 for x in d)}  30 日より後 {sum(x > 30 for x in d)}")
    d = [(r["t0"] - r["tge"]) / D for r in have]
    print(f"  どこか 1 つ {len(d):3d} 銘柄  T0 − TGE の中央値 {st.median(d):+.1f} 日  1 日以内 {sum(x <= 1 for x in d)}  7 日より後 {sum(x > 7 for x in d)}")

    # 初日の高値からどれだけ落ちた所で売るか (R1 の建値)
    drops = []
    all_tr = {r[0]: [] for r in RULES}
    detail = []
    for r in have:
        row = {"sym": r["sym"], "grp": r["grp"]}
        for rid, wait, hold, stop in RULES:
            te = r["t0"] + wait * D
            v, n = pick_venue(r["perp"], te)
            t = trade(v, n, te, hold, stop) if v else None
            if t and "err" not in t:
                t["basket"] = basket(te, hold)
            all_tr[rid].append((r["sym"], r["grp"], t))
            row[rid] = t
        detail.append(row)
        # 初日 = TGE から 24 時間。現物があれば現物、無ければ perp
        hi = None
        if r["spot"] and r["tge_src"] == "現物の最初の足":
            v = min(r["spot"], key=lambda k: r["spot"][k][1])
            bars = KL_SPOT[v](r["spot"][v][0], r["tge"], r["tge"] + D)
            hi = max((x[2] for x in bars), default=None)
        elif r["t0"] == r["tge"]:
            v, n = pick_venue(r["perp"], r["tge"])
            if v:
                bars = KL[v](n, r["tge"], r["tge"] + D)
                hi = max((x[2] for x in bars), default=None)
        t1 = row.get("R1")
        if hi and t1 and "err" not in t1 and r["t0"] - r["tge"] <= D:
            unit = 1000 if r["perp"][t1["venue"]][0].startswith("1000") and r["tge_src"] == "現物の最初の足" else 1  # 1000 枚単位の perp
            drops.append((r["sym"], t1["entry"] / unit / hi - 1))
    with open(os.path.join(CACHE, "trades.json"), "w") as f:
        json.dump(detail, f)

    print("\n== 銘柄ごと (R1 = T0+1 日に売り 30 日 / R4 = T0+7 日に売り 60 日。BTC 対比・資金調達・費用込み) ==")
    for row in detail:
        a, b = row.get("R1"), row.get("R4")
        if a and "err" in a:
            print(f"  {row['sym']:7s} {row['grp']} {a['err']}")
            continue
        if not a:
            print(f"  {row['sym']:7s} {row['grp']} まだ 30 日たっていない / 場が無い")
            continue
        print(f"  {row['sym']:7s} {row['grp']} {day(a['te'])} {a['venue']:7s} R1 値動き {pct(a['px'])} BTC対比 {pct(a.get('px_h'))} 資金調達 {pct(a['fund'])} "
              f"損益 {pct(a.get('net_h'))} 含み損 {pct(-a['mae'])} {a['note']}"
              + (f" | R4 損益 {pct(b.get('net_h'))} 資金調達 {pct(b['fund'])} 含み損 {pct(-b['mae'])} {b['note']}" if b and 'err' not in b else ""))

    if drops:
        v = [x for _, x in drops]
        print(f"\n== 初日 (TGE から 24 時間) の高値に対する R1 の建値: {len(v)} 銘柄 (T0 が TGE の 1 日以内のものだけ) ==")
        print(f"  中央値 {pct(st.median(v))}  25% 点 {pct(q(v, .25))}  75% 点 {pct(q(v, .75))}  最小 {pct(min(v))}  最大 {pct(max(v))}")

    print("\n== 集計 (売り側から見た損益。プラス = 売りの勝ち) ==")
    for rid, wait, hold, stop in RULES:
        name = f"{rid}: T0+{wait} 日に売り・{hold} 日" + (" +20% で損切り" if stop else "")
        summarize(name + " [全部]", all_tr[rid])
        summarize(name + " [A: 無期限 DEX]", [x for x in all_tr[rid] if x[1] == "A"])
        summarize(name + " [B: 配布つき全般]", [x for x in all_tr[rid] if x[1] == "B"])
        ok = [t for _, _, t in all_tr[rid] if t and "err" not in t and t.get("basket") is not None and "px_h" in t]
        if ok:
            print(line("比べ先(2) 古いアルト 20 を同じ日に売る (値段・BTC 対比)", [t["basket"] for t in ok], [t["te"] for t in ok]))
            print(line("対象 − 比べ先(2) (値段・BTC 対比)", [t["px_h"] - t["basket"] for t in ok], [t["te"] for t in ok]))

    if not with_base:
        return
    print("\n== 比べ先 (1): Binance に 2024 年以降にできた USDT 建て perp のうち、対象に入っていないもの全部 ==")
    info = cget("https://fapi.binance.com/fapi/v1/exchangeInfo")
    used = {x[0] for r in rows for v, x in r["perp"].items() if v == "binance"}
    base = [s for s in info["symbols"] if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT"
            and s["onboardDate"] >= ts("2024-01-01") and s["symbol"] not in used]
    print(f"  {len(base)} 銘柄 (うち取引終了の印 {sum(s['status'] != 'TRADING' for s in base)}。一覧から消えた廃止済みは入らない)")
    btr = {r[0]: [] for r in RULES}
    for i, s in enumerate(base):
        if not s["symbol"].isascii():  # 記号が英数字でないものは URL が通らないので外す
            continue
        t0 = bn_first(s["symbol"], s["onboardDate"] - D)
        if t0 is None:
            continue
        time.sleep(1.0)  # 同じ IP のほかの利用とあわせて重みの枠 (1 分 2400) を超えないよう、ゆっくり取る
        pre = {x[0]: x for x in bn_kl(s["symbol"], "1h", t0 + D, min(NOW, t0 + 68 * D + H))}
        for rid, wait, hold, stop in RULES:
            btr[rid].append((s["symbol"], "X", trade("binance", s["symbol"], t0 + wait * D, hold, stop, with_funding=False, pre=pre)))
        if i % 50 == 0:
            print(f"  ... {i}/{len(base)} (リクエスト {STAT['req']})", file=sys.stderr, flush=True)
    for rid, wait, hold, stop in RULES:
        summarize(f"比べ先(1) {rid} (値段だけ。資金調達は取っていない)", btr[rid], price_only=True)


if __name__ == "__main__":
    for a in sys.argv[2:]:
        if a.startswith("asof="):  # 前に取った日のキャッシュをそのまま使う (例: asof=2026-12-13)
            NOW = ts(a[5:])
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "resolve":
        resolve()
    elif cmd == "study":
        study("nobase" not in sys.argv)
    else:
        print(__doc__)
    print(f"(新しく取りに行ったリクエスト {STAT['req']} 回)", file=sys.stderr)
