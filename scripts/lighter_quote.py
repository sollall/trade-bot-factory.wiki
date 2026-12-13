"""手数料 0 の Lighter に、5 分足ごとの両側の指値 (±k·σ) を置いたらどうなるかを足で近似する。

標準ライブラリだけ・鍵なし・読み取りだけ (売買はしない)。キャッシュは /tmp/lighter_quote_cache。

使い方:
  python3 -I scripts/lighter_quote.py fetch [日数=180]   # Lighter の 5 分足 (日数ぶん)・1 分足 (4 日)、
                                                          # Hyperliquid の 5 分足・1 分足 (直近 5,000 本だけ)、Lighter の板 1 回
  python3 -I scripts/lighter_quote.py study               # 集計して表を出す

決まり (最初に決めた分だけ。良く見えるまでいじらない):
- 銘柄: BTC・ETH・SOL・LINK・AVAX・HYPE (Lighter と Hyperliquid の両方にあるもの。6 つで固定)
- 幅: h = k × σ、σ = 直近 60 本の 5 分足の対数リターンの標準偏差 (x2_multicoin と同じ)。k は 1 と 2 だけ
- 置き方: 足 i のあいだ、中心 × (1 − h) に買い、中心 × (1 + h) に売りを 1 本ずつ。
  中心は (a) Lighter の 1 つ前の足の終値、(b) Hyperliquid の 1 つ前の足の終値 × (直前 60 本の Lighter ÷ HL の中央値)。
  (b) は Hyperliquid の足がある直近 約 17 日だけ
- 足 i の始値がすでに指値を越えていたら置けない (約定なし)
- 約定: (触) 安値 ≦ 買い指値 / 高値 ≧ 売り指値、(抜) 安値 < 買い指値 × (1 − 0.2bp) / 高値 > 売り指値 × (1 + 0.2bp)
  (0.2bp は x2_multicoin の through_bps と同じ)
- 評価: (E1) 約定 1 件ごとに、同じ足の終値で値洗い。(E2) 在庫を −1〜+1 単位に限り、反対側が約定するまで持つ。
  日ごとの値洗い損益 (1 単位 = 1 ドルの名目、bp で表示)
- 手数料: 0 (Lighter 標準口座) と 約定 1 回 1.5bp (Hyperliquid の maker 基本ティア) の 2 通り
- 比べるもの: 何もしない (= 0)、でたらめ (同じ回数を、でたらめな足・でたらめな向きで、足の始値で売買。200 回)、
  同じ決まりを Hyperliquid の足に 1.5bp で当てたもの (直近 約 17 日)
- 点検: 上位 3 件 (E1 は約定、E2 は日) を除いた平均、中央値、期間を半分に分けた符号

足でしか見ていない。板の順番待ち・取り消しの 300 ms の遅れ・約定できた量は測れない。
"""

import json
import math
import os
import random
import statistics as st
import sys
import time
import urllib.request

LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
HL = "https://api.hyperliquid.xyz/info"
CACHE = "/tmp/lighter_quote_cache"
COINS = ["BTC", "ETH", "SOL", "LINK", "AVAX", "HYPE"]
KS = [1.0, 2.0]
SIGMA_BARS = 60
THROUGH = 0.2 / 10_000
HL_MAKER = 1.5 / 10_000
M5 = 300_000
REQ = {"n": 0, "bad": 0}


def get(url, body=None, tries=6):
    for a in range(tries):
        REQ["n"] += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-script", "Content-Type": "application/json"},
                                         data=json.dumps(body).encode() if body else None)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            REQ["bad"] += 1
            print(f"  retry ({e}) {url[-70:]}", flush=True)
            time.sleep(65 if "429" in str(e) or "405" in str(e) else 5 * (a + 1))
    raise SystemExit("届かない: " + url)


def path(name):
    os.makedirs(CACHE, exist_ok=True)
    return os.path.join(CACHE, name)


def save(name, obj):
    with open(path(name), "w") as f:
        json.dump(obj, f)


def load(name):
    with open(path(name)) as f:
        return json.load(f)


# ---- 取得

def lighter_candles(mid, res, t0, t1):
    """[t, o, h, l, c, 出来高USD] を古い順に。1 回 500 本なので後ろから遡る。"""
    out, end = {}, t1
    step = 60_000 if res == "1m" else M5
    while end - t0 > step:  # 残りが足 1 本より短いと 400 が返る
        c = get(LT + f"candles?market_id={mid}&resolution={res}&start_timestamp={t0}&end_timestamp={end}&count_back=500").get("c") or []
        time.sleep(1.1)  # 1 分 60 回の枠に収める
        if not c:
            break
        for x in c:
            out[x["t"]] = [x["t"], x["o"], x["h"], x["l"], x["c"], x.get("V", 0)]
        first = min(x["t"] for x in c)
        if first >= end:
            break
        end = first - 1
    return [out[k] for k in sorted(out) if k >= t0]


def hl_candles(coin, interval):
    now = int(time.time() * 1000)
    c = get(HL, {"type": "candleSnapshot", "req": {"coin": coin, "interval": interval, "startTime": 0, "endTime": now}})
    return [[x["t"], float(x["o"]), float(x["h"]), float(x["l"]), float(x["c"]), float(x["v"]) * float(x["c"])] for x in c]


def cmd_fetch(days):
    now = int(time.time() * 1000)
    det = get(LT + "orderBookDetails")["order_book_details"]
    ids = {m["symbol"]: m for m in det if m["symbol"] in COINS}
    save("markets.json", {s: {k: ids[s].get(k) for k in ("market_id", "daily_quote_token_volume", "last_trade_price", "price_decimals")} for s in ids})
    books = {}
    for s in COINS:
        b = get(LT + f"orderBookOrders?market_id={ids[s]['market_id']}&limit=250")
        books[s] = {"t": int(time.time() * 1000),
                    "bids": [[float(x["price"]), float(x["remaining_base_amount"])] for x in b["bids"]],
                    "asks": [[float(x["price"]), float(x["remaining_base_amount"])] for x in b["asks"]]}
        time.sleep(1.1)
    save("books.json", books)
    for s in COINS:
        save(f"hl_5m_{s}.json", hl_candles(s, "5m"))
        save(f"hl_1m_{s}.json", hl_candles(s, "1m"))
        time.sleep(0.5)
    t0 = time.time()
    for s in COINS:
        mid = ids[s]["market_id"]
        save(f"lt_1m_{s}.json", lighter_candles(mid, "1m", now - 4 * 86400_000, now))
        cs = lighter_candles(mid, "5m", now - days * 86400_000, now)
        save(f"lt_5m_{s}.json", cs)
        print(f"{s}: Lighter 5m {len(cs)} 本、リクエスト累計 {REQ['n']} (失敗 {REQ['bad']})", flush=True)
    save("fetch_meta.json", {"t": now, "days": days, "requests": REQ["n"], "failed": REQ["bad"], "seconds": time.time() - t0})
    print("取得おわり。リクエスト", REQ["n"], "失敗", REQ["bad"])


# ---- 集計

def sigma(closes):
    r = [math.log(b / a) for a, b in zip(closes, closes[1:])]
    return st.stdev(r)


_Q = {}


def quotes(cs, k, ref=None):
    """足ごとの (i, 買い指値, 売り指値, h)。ref = 中心に使う別の場の足 {t: 終値}。"""
    key = (id(cs), k, id(ref))
    if key not in _Q:
        _Q[key] = _quotes(cs, k, ref)
    return _Q[key]


def _quotes(cs, k, ref):
    out = []
    for i in range(SIGMA_BARS + 1, len(cs)):
        w = cs[i - SIGMA_BARS - 1:i]
        if cs[i][0] - w[0][0] != (SIGMA_BARS + 1) * M5:  # 欠けのある窓は使わない
            continue
        closes = [x[4] for x in w]
        s = sigma(closes)
        if s <= 0:
            continue
        mid = closes[-1]
        if ref is not None:
            rat = [x[4] / ref[x[0]] for x in w if x[0] in ref]
            if len(rat) < SIGMA_BARS or w[-1][0] not in ref:
                continue
            mid = ref[w[-1][0]] * st.median(rat)
        h = k * s
        out.append((i, mid * (1 - h), mid * (1 + h), h))
    return out


def filled(bar, bid, ask, through):
    """(買いが約定したか, 売りが約定したか)"""
    _, o, h, l, _c, _ = bar
    thr = THROUGH if through else 0.0
    buy = o > bid and (l < bid * (1 - thr) if through else l <= bid)
    sell = o < ask and (h > ask * (1 + thr) if through else h >= ask)
    return buy, sell


def run(cs, k, through, fee, ref=None):
    """E1 の約定ごとの損益 [(t, pnl)] と、E2 の日ごとの損益 {day: pnl}、件数など。"""
    e1, daily = [], {}
    pos = cash = 0.0
    inv = 0
    prev_eq = 0.0
    nq = both = 0
    hs = []
    for i, bid, ask, h in quotes(cs, k, ref):
        bar = cs[i]
        nq += 1
        hs.append(h)
        buy, sell = filled(bar, bid, ask, through)
        if buy:
            e1.append((bar[0], bar[4] / bid - 1 - fee))
        if sell:
            e1.append((bar[0], 1 - bar[4] / ask - fee))
        both += buy and sell
        if buy and inv < 1:
            pos += 1 / bid
            cash -= 1 + fee
            inv += 1
        if sell and inv > -1:
            pos -= 1 / ask
            cash += 1 - fee
            inv -= 1
        eq = cash + pos * bar[4]
        d = bar[0] // 86400_000
        daily[d] = daily.get(d, 0.0) + eq - prev_eq
        prev_eq = eq
    return {"e1": e1, "daily": daily, "nq": nq, "both": both, "h": st.mean(hs) if hs else 0.0}


def rand_runs(cs, k, n_trades, runs=200, seed=1):
    """でたらめ: 同じ回数を、でたらめな足・向きで、足の始値で売買 (手数料 0)。E1 の平均と E2 の合計の分布。"""
    rng = random.Random(seed)
    idx = [q[0] for q in quotes(cs, k)]
    if not idx or n_trades == 0:
        return None
    e1m, e2t = [], []
    for _ in range(runs):
        pick = {}
        for i in rng.choices(idx, k=n_trades):
            pick[i] = rng.choice((1, -1))
        e1 = [s * (cs[i][4] / cs[i][1] - 1) for i, s in pick.items()]
        pos = cash = 0.0
        inv = 0
        for i in idx:
            s = pick.get(i)
            if s and -1 <= inv + s <= 1:
                pos += s / cs[i][1]
                cash -= s
                inv += s
        e1m.append(st.mean(e1))
        e2t.append(cash + pos * cs[idx[-1]][4])
    e1m.sort()
    e2t.sort()
    q = lambda xs, p: xs[int(p * (len(xs) - 1))]
    return {"e1": (st.mean(e1m), q(e1m, 0.05), q(e1m, 0.95)), "e2": (st.mean(e2t), q(e2t, 0.05), q(e2t, 0.95))}


def bp(x):
    return f"{x * 1e4:+.2f}"


def e1_line(e1):
    if len(e1) < 8:
        return f"約定 {len(e1)} (少ない)"
    p = sorted(x[1] for x in e1)
    half = sorted(e1)[len(e1) // 2][0]
    a = [x[1] for x in e1 if x[0] < half]
    b = [x[1] for x in e1 if x[0] >= half]
    win = sum(x > 0 for x in p) / len(p)
    return (f"約定 {len(p):6d} 平均 {bp(st.mean(p))}bp 中央値 {bp(st.median(p))}bp 勝率 {win:4.0%} "
            f"上位3除く {bp(st.mean(p[:-3]))}bp 前半 {bp(st.mean(a))} 後半 {bp(st.mean(b))}")


def e2_line(daily):
    ds = sorted(daily)
    v = [daily[d] for d in ds]
    if len(v) < 6:
        return f"{len(v)} 日 合計 {bp(sum(v))}bp (日数が少ない)"
    t = st.mean(v) / (st.stdev(v) / math.sqrt(len(v))) if st.stdev(v) > 0 else 0.0
    a, b = v[:len(v) // 2], v[len(v) // 2:]
    top = sorted(v)[:-3]
    return (f"{len(v):3d} 日 合計 {bp(sum(v))}bp 日平均 {bp(st.mean(v))}bp 日中央値 {bp(st.median(v))}bp t {t:+.1f} "
            f"上位3日除く平均 {bp(st.mean(top))} 前半 {bp(st.mean(a))} 後半 {bp(st.mean(b))} プラスの日 {sum(x > 0 for x in v) / len(v):.0%}")


def merge_daily(ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, 0.0) + v
    return out


def table(title, data, refs=None, fees=(0.0, HL_MAKER), rand=True):
    """data = {coin: 足}。k × 約定の決まり × 手数料 の全通りを、銘柄ごとと合計で出す。"""
    print(f"\n=== {title} ===")
    for s, cs in data.items():
        if cs:
            print(f"  {s}: {len(cs)} 本 {time.strftime('%Y-%m-%d', time.gmtime(cs[0][0] / 1000))}〜"
                  f"{time.strftime('%Y-%m-%d', time.gmtime(cs[-1][0] / 1000))} 値段 {cs[0][4]:g} → {cs[-1][4]:g} ({cs[-1][4] / cs[0][4] - 1:+.1%})")
    for k in KS:
        for through in (False, True):
            for fee in fees:
                tag = f"k={k:g} {'抜' if through else '触'} 手数料 {fee * 1e4:g}bp"
                res = {s: run(cs, k, through, fee, refs.get(s) if refs else None) for s, cs in data.items() if cs}
                print(f"\n[{tag}]")
                for s, r in res.items():
                    days = max(1, len(r["daily"]))
                    print(f"  {s:5s} h平均 {r['h'] * 1e4:5.1f}bp 約定/日 {len(r['e1']) / days:5.1f} 両側同時 {r['both']:5d} | E1 {e1_line(r['e1'])}")
                    print(f"        E2 {e2_line(r['daily'])}")
                    if rand and fee == 0.0:
                        rr = rand_runs(data[s], k, len(r["e1"]))
                        if rr:
                            print(f"        でたらめ: E1 平均 {bp(rr['e1'][0])}bp (5〜95% {bp(rr['e1'][1])}〜{bp(rr['e1'][2])}) "
                                  f"E2 合計 {bp(rr['e2'][0])}bp (5〜95% {bp(rr['e2'][1])}〜{bp(rr['e2'][2])})")
                allf = [x for r in res.values() for x in r["e1"]]
                print(f"  全銘柄 E1 {e1_line(allf)}")
                print(f"  全銘柄 E2 {e2_line(merge_daily([r['daily'] for r in res.values()]))}")


def xcorr(a, b, lag):
    """a[t] と b[t+lag] の相関。lag > 0 なら a が先。"""
    ks = [t for t in a if t + lag * 60_000 in b]
    if len(ks) < 100:
        return None, len(ks)
    x = [a[t] for t in ks]
    y = [b[t + lag * 60_000] for t in ks]
    mx, my = st.mean(x), st.mean(y)
    num = sum((p - mx) * (q - my) for p, q in zip(x, y))
    den = math.sqrt(sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y))
    return (num / den if den else None), len(ks)


def rets(cs, step):
    d = {x[0]: x[4] for x in cs}
    return {t: math.log(c / d[t - step]) for t, c in d.items() if t - step in d}


def cmd_study():
    lt5 = {s: load(f"lt_5m_{s}.json") for s in COINS}
    hl5 = {s: load(f"hl_5m_{s}.json") for s in COINS}
    meta = load("fetch_meta.json")
    print("取得:", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(meta["t"] / 1000)),
          f"リクエスト {meta['requests']} 回 (失敗 {meta['failed']})、{meta['seconds'] / 60:.1f} 分")
    print("試した通り数: k 2 × 約定の決まり 2 × 手数料 2 × 評価 2 (E1・E2) を、(1) Lighter 全期間 (2) 共通期間 Lighter (3) 共通期間 HL の足 "
          "(4) 共通期間 中心 = HL の終値、の 4 つの組に。銘柄 6 は固定")

    table("1. Lighter の足・中心 = Lighter の前の終値・全期間", lt5)

    t0 = max(hl5[s][0][0] for s in COINS)
    ltc = {s: [x for x in lt5[s] if x[0] >= t0] for s in COINS}
    hlc = {s: [x for x in hl5[s] if x[0] >= t0] for s in COINS}
    table("2. 共通期間 (HL の足がある直近) ・Lighter の足・中心 = Lighter の前の終値", ltc, rand=False)
    table("3. 共通期間・Hyperliquid の足・中心 = HL の前の終値 (x2 の形に近い比べ先。手数料 1.5bp の行が HL の実費)", hlc, rand=False)
    refs = {s: {x[0]: x[4] for x in hl5[s]} for s in COINS}
    table("4. 共通期間・Lighter の足・中心 = HL の前の終値 × 直前 60 本の比の中央値", ltc, refs=refs, rand=False)

    print("\n=== 5. 1 分足の相互相関 (Lighter のリターン と HL のリターン。lag > 0 = HL が先、Lighter が後) ===")
    for s in COINS:
        a = rets(load(f"hl_1m_{s}.json"), 60_000)
        b = rets(load(f"lt_1m_{s}.json"), 60_000)
        row = []
        n = 0
        for lag in (-3, -2, -1, 0, 1, 2, 3):
            c, n = xcorr(a, b, lag)
            row.append(f"{lag:+d}:{c:+.3f}" if c is not None else f"{lag:+d}: n/a")
        print(f"  {s:5s} n={n:5d}  " + "  ".join(row))
    print("  5 分足でも同じ (lag は 5 分単位):")
    for s in COINS:
        a, b = rets(hl5[s], M5), rets(lt5[s], M5)
        row = []
        for lag in (-1, 0, 1):
            ks = [t for t in a if t + lag * M5 in b]
            x = [a[t] for t in ks]
            y = [b[t + lag * M5] for t in ks]
            row.append(f"{lag:+d}:{st.correlation(x, y):+.3f}")
        print(f"  {s:5s} n={len(ks):5d}  " + "  ".join(row))

    print("\n=== 6. Lighter の板 (1 回だけ。上から 250 本ずつ) ===")
    books = load("books.json")
    mk = load("markets.json")
    for s in COINS:
        b = books[s]
        bid, ask = b["bids"][0][0], b["asks"][0][0]
        mid = (bid + ask) / 2
        dep = lambda side, w: sum(p * q for p, q in b[side] if abs(p / mid - 1) <= w / 1e4)
        far = max(abs(b["bids"][-1][0] / mid - 1), abs(b["asks"][-1][0] / mid - 1)) * 1e4
        r = run(lt5[s], 1.0, False, 0.0)
        print(f"  {s:5s} 幅 {(ask - bid) / mid * 1e4:5.2f}bp  厚み (買い/売り、ドル) ±2bp {dep('bids', 2):>10,.0f}/{dep('asks', 2):>10,.0f} "
              f"±5bp {dep('bids', 5):>10,.0f}/{dep('asks', 5):>10,.0f} ±10bp {dep('bids', 10):>10,.0f}/{dep('asks', 10):>10,.0f} "
              f"(250 本で {far:.0f}bp まで) 24h 出来高 {mk[s]['daily_quote_token_volume']:,.0f} k=1 の h 平均 {r['h'] * 1e4:.1f}bp")
    print("\n=== 7. 回数の枠 ===")
    print(f"  取得のときの実績: {meta['requests']} 回を {meta['seconds'] / 60:.1f} 分で (1 回ごとに 1.1 秒待ち)、失敗 {meta['failed']} 回")
    n = len(COINS)
    print(f"  出し直しの見積もり: {n} 銘柄 × (取り消し 2 + 新規 2) = 5 分に {4 * n} 回 = 1 分 {4 * n / 5:.1f} 回。枠は 1 分 60 回 (標準口座、文書の値)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        cmd_fetch(int(sys.argv[2]) if len(sys.argv) > 2 else 180)
    elif len(sys.argv) > 1 and sys.argv[1] == "study":
        cmd_study()
    else:
        print(__doc__)
