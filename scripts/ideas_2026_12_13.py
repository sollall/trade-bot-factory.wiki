"""bot の案 4 つの一次評価 (2026-12-13)。標準ライブラリだけ・鍵不要・読むだけ。
  python3 -I ideas_2026_12_13.py <キャッシュ用の json> [a|b|c|d ...]

a: PAXG ÷ XAUT の開きに逆張り (Bybit の先物どうし、1 時間足)
b: BTC の資金調達率 (72 時間平均) が深いマイナスになったら買う (Binance 先物、8 時間ごと)
c: 低ボラのアルトを買い・高ボラのアルトを売る (Binance 先物の日足、週 1 回)
d: PAXG 現物を買い・金の先物 (XAUUSDT) を売る (Binance、1 時間足と資金調達率)
"""
import json, math, os, random, statistics as st, sys, time, urllib.parse, urllib.request

H = 3600000
D = 24 * H


def get(url, **q):
    err = None
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-script"}), timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 5 * i)
    raise RuntimeError(err)


def bn(host, path, sym, interval, start, step):
    out = []
    now = int(time.time() * 1000)
    while start < now:
        rows = get(host + path, symbol=sym, interval=interval, startTime=start, limit=1000)
        if not rows:
            break
        out += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4])] for r in rows]
        if len(rows) < 1000:
            break
        start = rows[-1][0] + step
        time.sleep(0.2)
    return out


def bn_funding(sym, start):
    out = []
    while True:
        rows = get("https://fapi.binance.com/fapi/v1/fundingRate", symbol=sym, startTime=start, limit=1000)
        out += [[r["fundingTime"], float(r["fundingRate"])] for r in rows]
        if len(rows) < 1000:
            return out
        start = rows[-1]["fundingTime"] + 1
        time.sleep(0.5)


def bybit(sym, start):
    out = {}
    end = int(time.time() * 1000)
    while end > start:
        rows = get("https://api.bybit.com/v5/market/kline", category="linear", symbol=sym, interval=60, end=end, limit=1000)["result"]["list"]
        if not rows:
            break
        for r in rows:
            out[int(r[0])] = float(r[4])
        new_end = int(rows[-1][0]) - 1
        if new_end >= end:
            break
        end = new_end
        time.sleep(0.2)
    return out


def cached(cache, key, fn):
    if key not in cache:
        cache[key] = fn()
        json.dump(cache, open(CACHE, "w"))
    return cache[key]


def day(t):
    return time.strftime("%Y-%m-%d", time.gmtime(t / 1000))


def line(name, r):
    if not r:
        print(f"  {name}: 0 回")
        return
    top3 = sum(sorted(r)[-3:])
    print(f"  {name}: {len(r)} 回 合計 {sum(r):+.1%} 平均 {st.mean(r):+.2%} 中央値 {st.median(r):+.2%} 勝ち {sum(x > 0 for x in r)} 最悪 {min(r):+.1%} 上位3回を除く合計 {sum(r) - top3:+.1%}")


def study_a(c):
    print("\n# a. PAXG ÷ XAUT の開きに逆張り (Bybit 先物、1 時間足の終値)")
    p = {int(k): v for k, v in cached(c, "by_PAXG", lambda: bybit("PAXGUSDT", 1743638400000)).items()}
    x = {int(k): v for k, v in cached(c, "by_XAUT", lambda: bybit("XAUTUSDT", 1743638400000)).items()}
    ts = sorted(set(p) & set(x))
    r = [p[t] / x[t] for t in ts]
    print(f"  期間 {day(ts[0])} 〜 {day(ts[-1])}、{len(ts)} 本。往復の費用は 4 本で 0.30% と置いた。資金調達率は入れていない")
    for win in (168, 720):
        for thr in (0.004, 0.006, 0.010):
            res, pos, i = [], 0, win
            half = {}
            while i < len(ts) - 1:
                dev = r[i] / st.median(r[i - win:i]) - 1
                if pos == 0 and abs(dev) > thr:
                    pos, e, ei = (-1 if dev > 0 else 1), r[i + 1], i + 1
                elif pos and (abs(dev) < 0.001 or i - ei >= 24 * 14):
                    ret = pos * (r[i + 1] / e - 1) - 0.003
                    res.append(ret)
                    half.setdefault(ts[ei] < ts[len(ts) // 2], []).append(ret)
                    pos = 0
                i += 1
            line(f"基準 {win // 24} 日・開き {thr:.1%}", res)
            print(f"      前半 {sum(half.get(True, [])):+.1%} ({len(half.get(True, []))} 回) / 後半 {sum(half.get(False, [])):+.1%} ({len(half.get(False, []))} 回)")


def study_b(c):
    print("\n# b. BTC の資金調達率が深いマイナスになったら買う (Binance 先物)")
    f = cached(c, "bn_f_BTC", lambda: bn_funding("BTCUSDT", 1567296000000))
    k = cached(c, "bn_8h_BTC", lambda: bn("https://fapi.binance.com", "/fapi/v1/klines", "BTCUSDT", "8h", 1567296000000, 8 * H))
    px = {b[0]: b[1] for b in k}  # 8h 足の始値 = 資金調達の時刻の値段
    ts = [t // (8 * H) * (8 * H) for t, _ in f]
    rate = [x for _, x in f]
    apr = [None] * 8 + [st.mean(rate[i - 8:i + 1]) * 3 * 365 for i in range(8, len(rate))]
    print(f"  期間 {day(ts[0])} 〜 {day(ts[-1])}、{len(ts)} 回。72 時間平均 (9 回) の年率。合図は「初めて下回った回」(手前 7 日に合図が無いこと)。手数料の前")
    valid = [i for i in range(9, len(ts)) if ts[i] in px]
    rng = random.Random(1)
    for thr in (-0.05, -0.10, -0.20):
        ev, last = [], -10**9
        for i in valid:
            if apr[i] < thr and apr[i - 1] >= thr and i - last > 21:
                ev.append(i)
                last = i
        print(f"  年率 {thr:+.0%} を下回る: {len(ev)} 回  年ごと: " + " ".join(f"{y}:{n}" for y, n in sorted({y: sum(1 for i in ev if day(ts[i])[:4] == y) for y in {day(ts[i])[:4] for i in ev}}.items())))
        for hd in (1, 3, 7, 14):
            n = hd * 3
            fr = lambda i: px[ts[i] + n * 8 * H] / px[ts[i]] - 1 if ts[i] + n * 8 * H in px else None  # noqa: E731
            r = [fr(i) for i in ev if fr(i) is not None]
            allr = [fr(i) for i in valid if fr(i) is not None]
            if not r:
                continue
            m = st.mean(r)
            sims = [st.mean(rng.sample(allr, len(r))) for _ in range(2000)]
            pctl = sum(s < m for s in sims) / len(sims)
            top3 = (sum(r) - sum(sorted(r)[-3:])) / max(1, len(r) - 3)
            print(f"    +{hd:2d} 日: 平均 {m:+.2%} 中央値 {st.median(r):+.2%} 勝ち {sum(x > 0 for x in r)}/{len(r)} 最悪 {min(r):+.1%} | いつでも買った平均 {st.mean(allr):+.2%} | でたらめな日の中で {pctl:.0%} の位置 | 上位3回を除く平均 {top3:+.2%}")


COINS = ["ETH", "SOL", "XRP", "BNB", "DOGE", "ADA", "LINK", "SUI", "AVAX", "TRX", "LTC", "BCH", "NEAR", "UNI", "AAVE", "ARB", "FIL", "ALGO",
         "ZEC", "ENA", "WLD", "HYPE", "1000PEPE", "STRK", "TRUMP", "PUMP", "DOT", "ATOM", "OP", "APT"]


def study_c(c):
    print("\n# c. 低ボラのアルトを買い・高ボラのアルトを売る (Binance 先物の日足、週 1 回、片側 5 銘柄)")
    start = 1640995200000  # 2022-01-01
    cl = {}
    for s in ["BTC"] + COINS:
        try:
            k = cached(c, "bn_1d_" + s, lambda s=s: bn("https://fapi.binance.com", "/fapi/v1/klines", s + "USDT", "1d", start, D))
        except RuntimeError:
            continue
        cl[s] = {b[0]: b[4] for b in k}
    days = sorted(cl["BTC"])
    ret = {s: {t: math.log(cl[s][t] / cl[s][t - D]) for t in cl[s] if t - D in cl[s]} for s in cl}
    print(f"  期間 {day(days[0])} 〜 {day(days[-1])}、{len(cl) - 1} 銘柄 (いま残っている銘柄だけ = 選別の偏りあり)。資金調達率は入れていない")
    for mode in ("同額", "ベータをそろえる"):
        wk, prev, turn, sides = [], {}, [], []
        for i in range(120, len(days) - 7, 7):
            t = days[i]
            stats = {}
            for s in COINS:
                if s not in ret:
                    continue
                w = [ret[s].get(days[j]) for j in range(i - 29, i + 1)]
                wb = [(ret[s].get(days[j]), ret["BTC"].get(days[j])) for j in range(i - 89, i + 1)]
                if None in w or any(a is None or b is None for a, b in wb):
                    continue
                mb = st.mean(b for _, b in wb)
                beta = sum((a - st.mean(a_ for a_, _ in wb)) * (b - mb) for a, b in wb) / sum((b - mb) ** 2 for _, b in wb)
                stats[s] = (st.pstdev(w), beta)
            if len(stats) < 12:
                continue
            order = sorted(stats, key=lambda s: stats[s][0])
            lo, hi = order[:5], order[-5:]
            bl, bh = st.mean(stats[s][1] for s in lo), st.mean(stats[s][1] for s in hi)
            if mode == "同額":
                wl, wh = 0.5, 0.5
            else:
                wl, wh = (1 / bl) / (1 / bl + 1 / bh), (1 / bh) / (1 / bl + 1 / bh)
            w = {**{s: wl / 5 for s in lo}, **{s: -wh / 5 for s in hi}}
            t2 = days[i + 7]
            rl = st.mean(cl[s][t2] / cl[s][t] - 1 for s in lo)
            rh = st.mean(cl[s][t2] / cl[s][t] - 1 for s in hi)
            wk.append((t, wl * rl - wh * rh))
            sides.append((rl, rh, cl["BTC"][t2] / cl["BTC"][t] - 1))
            turn.append(sum(abs(w.get(s, 0) - prev.get(s, 0)) for s in set(w) | set(prev)))
            prev = w
        r = [x for _, x in wk]
        cost = st.mean(turn) * 0.00065
        sharpe = st.mean(r) / st.pstdev(r) * math.sqrt(52)
        eq, peak, dd = 1, 1, 0
        for x in r:
            eq *= 1 + x - cost
            peak = max(peak, eq)
            dd = min(dd, eq / peak - 1)
        print(f"  [{mode}] {len(r)} 週 週平均 {st.mean(r):+.2%} (費用 約 {cost:.2%}/週) 年率の見当 {st.mean(r) * 52:+.0%} → 費用込み {(st.mean(r) - cost) * 52:+.0%} シャープ {sharpe:.2f} 勝ち週 {sum(x > 0 for x in r) / len(r):.0%} 最大の落ち込み {dd:.0%} 最終 {eq - 1:+.0%}")
        for y in sorted({day(t)[:4] for t, _ in wk}):
            yr = [x - cost for t, x in wk if day(t)[:4] == y]
            print(f"      {y}: {sum(yr):+.0%} ({len(yr)} 週)", end="")
        print()
        print(f"      低ボラ側の週平均 {st.mean(a for a, _, _ in sides):+.2%} / 高ボラ側 {st.mean(b for _, b, _ in sides):+.2%} / BTC {st.mean(x for _, _, x in sides):+.2%}")
        corr_b = sum((a - st.mean(r)) * (b[2] - st.mean(x[2] for x in sides)) for a, b in zip(r, sides)) / (len(r) * st.pstdev(r) * st.pstdev(x[2] for x in sides))
        print(f"      BTC の週の騰落との相関 {corr_b:+.2f}")


def study_d(c):
    print("\n# d. PAXG 現物を買い・金の先物 (Binance XAUUSDT) を売る")
    s0 = 1765411200000  # 2025-12-11
    sp = {b[0]: b[4] for b in cached(c, "bn_1h_PAXG_spot", lambda: bn("https://data-api.binance.vision", "/api/v3/klines", "PAXGUSDT", "1h", s0, H))}
    pf = {b[0]: b[4] for b in cached(c, "bn_1h_XAU", lambda: bn("https://fapi.binance.com", "/fapi/v1/klines", "XAUUSDT", "1h", s0, H))}
    f = cached(c, "bn_f_XAU", lambda: bn_funding("XAUUSDT", s0))
    ts = sorted(set(sp) & set(pf))
    basis = [sp[t] / pf[t] - 1 for t in ts]
    fund = sum(x for _, x in f)
    print(f"  期間 {day(ts[0])} 〜 {day(ts[-1])}、{len(ts)} 本")
    print(f"  PAXG 現物 ÷ 金の先物 − 1: 最初 {basis[0]:+.2%} 最後 {basis[-1]:+.2%} 最小 {min(basis):+.2%} 最大 {max(basis):+.2%} 中央値 {st.median(basis):+.2%}")
    yrs = (ts[-1] - ts[0]) / (365 * D)
    print(f"  受け取った資金調達率の合計 {fund:+.2%} ({len(f)} 回、年率 {fund / yrs:+.1%})。うち 0 より大きい回 {sum(x > 0 for _, x in f) / len(f):.0%}、合計の半分を稼いだのは上位 {next(n for n in range(1, len(f)) if sum(sorted((x for _, x in f), reverse=True)[:n]) >= fund / 2)} 回")
    tot = fund + (basis[-1] - basis[0])
    print(f"  持ちっぱなしの損益 (建てた額に対して): 資金調達 {fund:+.2%} + 開きの変化 {basis[-1] - basis[0]:+.2%} = {tot:+.2%}。現物の代金 + 先物の証拠金 (1/3) の資金あたりでは {tot / 1.33:+.2%} (年率 {tot / 1.33 / yrs:+.1%})")
    eq, peak, dd, fi, acc = [], -9, 0, 0, 0.0
    for t, b in zip(ts, basis):
        while fi < len(f) and f[fi][0] <= t:
            acc += f[fi][1]
            fi += 1
        v = acc + b - basis[0]
        peak = max(peak, v)
        dd = min(dd, v - peak)
    print(f"  途中の最大の落ち込み (建てた額に対して) {dd:+.2%}")
    by = {}
    for t, x in f:
        by[day(t)[:7]] = by.get(day(t)[:7], 0) + x
    print("  月ごとの資金調達: " + " ".join(f"{m[2:]}:{v:+.2%}" for m, v in sorted(by.items())))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    CACHE = sys.argv[1]
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for w in (sys.argv[2:] or list("abcd")):
        {"a": study_a, "b": study_b, "c": study_c, "d": study_d}[w](cache)
