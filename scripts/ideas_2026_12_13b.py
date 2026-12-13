"""bot の案 3 つの一次評価 (2026-12-13、その 2)。標準ライブラリだけ・鍵不要・読むだけ。
  python3 -I ideas_2026_12_13b.py <キャッシュ用の json> [lev|btc|ewy ...]

lev: レバレッジ ETF の perp (KORU・SOXL・SOXS・MUU・TQQQ) を、元の perp から計算した値と比べる。週末の離れは月曜に閉じるか
btc: 週末の暗号資産株 perp (MSTR・COIN・IREN・BMNR・HOOD・CRCL) を BTC の動き × ベータと比べる。離れは月曜に戻るか
ewy: 韓国 ETF (EWY) の perp と、Samsung・SK hynix の perp から作った値のずれは戻るか

値段は Hyperliquid の HIP-3 (xyz) の 1 時間足の始値、本物の終値は Yahoo Finance の日足 (非公式の公開エンドポイント)。
時刻は米東部時間 (ET)。2026 年の夏時間 (3/8〜11/1) だけ対応。
"""
import datetime as dt, json, os, statistics as st, sys, time, urllib.request

H = 3600000
PERPS = ["xyz:KORU", "xyz:EWY", "xyz:SOXL", "xyz:SOXS", "xyz:SMH", "xyz:MUU", "xyz:MU", "xyz:TQQQ", "xyz:XYZ100",
         "xyz:MSTR", "xyz:COIN", "xyz:IREN", "xyz:BMNR", "xyz:HOOD", "xyz:CRCL", "xyz:SMSN", "xyz:SKHX", "BTC"]
REAL = ["KORU", "EWY", "SOXL", "SOXS", "SMH", "MUU", "MU", "TQQQ", "QQQ", "MSTR", "COIN", "IREN", "BMNR", "HOOD", "CRCL"]
HOLIDAYS = {"2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26"}


def hl(body):
    err = None
    for i in range(5):
        try:
            r = urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(r, timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 3 * i)
    raise RuntimeError(err)


def fetch(path):
    if os.path.exists(path):
        return json.load(open(path))
    now = int(time.time() * 1000)
    c = {"at": now, "px": {}, "fund": {}, "real": {}}
    for coin in PERPS:
        rows = {}
        for s in (now - 5000 * H, now - 2500 * H):
            for r in hl({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": s, "endTime": now}}):
                rows[r["t"]] = [float(r["o"]), float(r["h"]), float(r["l"]), float(r["c"]), float(r["v"])]
            time.sleep(0.3)
        c["px"][coin] = sorted([k] + v for k, v in rows.items())
        s, f = now - 210 * 24 * H, []
        while True:
            r = hl({"type": "fundingHistory", "coin": coin, "startTime": s})
            f += [[x["time"], float(x["fundingRate"])] for x in r]
            if len(r) < 500:
                break
            s = r[-1]["time"] + 1
            time.sleep(0.25)
        c["fund"][coin] = f
        print("取得", coin, len(c["px"][coin]), "本", file=sys.stderr, flush=True)
    for s in REAL:
        u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=1y&interval=1d&events=div%%2Csplit" % s
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30))["chart"]["result"][0]
        divs = {time.strftime("%Y-%m-%d", time.gmtime(v["date"])): v["amount"] for v in d.get("events", {}).get("dividends", {}).values()}
        c["real"][s] = {"t": d["timestamp"], "c": d["indicators"]["quote"][0]["close"], "div": divs}
        time.sleep(1)
    json.dump(c, open(path, "w"))
    return c


def et_off(ms):
    a = dt.datetime(2026, 3, 8, 7, tzinfo=dt.timezone.utc).timestamp() * 1000
    b = dt.datetime(2026, 11, 1, 6, tzinfo=dt.timezone.utc).timestamp() * 1000
    return -4 if a <= ms < b else -5


def et(ms):
    return dt.datetime.fromtimestamp(ms / 1000 + et_off(ms) * 3600, dt.timezone.utc)


def et_ms(day, hour):
    ms = int(dt.datetime(day.year, day.month, day.day, hour, tzinfo=dt.timezone.utc).timestamp() * 1000)
    return ms - et_off(ms) * H


def closes(c, sym):
    """[(16:00 ET の ms, 終値, 次の営業日の配当)]"""
    d = c["real"][sym]
    rows = []
    for t, cl in zip(d["t"], d["c"]):
        if cl is not None:
            day = dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
            rows.append((day, cl))
    out = []
    for i, (day, cl) in enumerate(rows):
        nxt = rows[i + 1][0].isoformat() if i + 1 < len(rows) else None
        out.append((et_ms(day, 16), cl - d["div"].get(nxt, 0.0), day))
    return out


def weekends(c):
    """(金曜の日付, 金 16:00, 金 20:00, 日 19:00, 月 04:00, 月 10:00) の ms。月曜が休場の週は除く"""
    start = min(r[0] for r in c["px"]["xyz:EWY"])
    day = et(start).date()
    out = []
    while et_ms(day, 16) < c["at"]:
        if day.weekday() == 4 and day.isoformat() not in HOLIDAYS:
            sun, mon = day + dt.timedelta(days=2), day + dt.timedelta(days=3)
            if mon.isoformat() not in HOLIDAYS:
                out.append((day, et_ms(day, 16), et_ms(day, 20), et_ms(sun, 19), et_ms(mon, 4), et_ms(mon, 10)))
        day += dt.timedelta(days=1)
    return out


def fund_sum(c, coin, a, b):
    return sum(r for t, r in c["fund"][coin] if a < t <= b)


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def ols(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    res = [y - my - b * (x - mx) for x, y in zip(xs, ys)]
    se = (sum(r * r for r in res) / max(1, len(xs) - 2) / sxx) ** 0.5
    return b, (b / se if se else 0.0), my - b * mx


# ---------- lev ----------
LEV = [  # 名前, ETF の perp, ETF の本物, 元の perp, 元の本物 (無ければ None), 倍率, 形
    ("KORU ← EWY ×3", "xyz:KORU", "KORU", "xyz:EWY", "EWY", 3, "lin"),
    ("MUU ← MU ×2", "xyz:MUU", "MUU", "xyz:MU", "MU", 2, "lin"),
    ("SOXS ← SOXL (同じ指数の ±3 倍)", "xyz:SOXS", "SOXS", "xyz:SOXL", "SOXL", -1, "lin"),
    ("TQQQ ← XYZ100 ×3", "xyz:TQQQ", "TQQQ", "xyz:XYZ100", None, 3, "lin"),
    ("SOXL ← SMH ×3 (指数が違う。参考)", "xyz:SOXL", "SOXL", "xyz:SMH", "SMH", 3, "lin"),
]


def lev(c):
    print("# lev: レバレッジ ETF の perp と、元の perp から計算した値")
    print("d = ETF の perp ÷ [金曜の本物の終値 × (1 + 倍率 × 元の perp の金曜終値からの動き)] − 1 (%)。+ は ETF の perp が割高")
    wk = weekends(c)
    for name, pe, re_, pu, ru, L, _ in LEV:
        A = {r[0]: r for r in c["px"][pe]}
        B = {r[0]: r for r in c["px"][pu]}
        ce = {x[0]: x[1] for x in closes(c, re_)}
        cu = {x[0]: x[1] for x in closes(c, ru)} if ru else None
        print("\n## %s" % name)
        print("| 金曜 | 金 16:00 | 金 20:00 | 週末の最大 (時刻) | 日 19:00 | 月 04:00 | 月 10:00 | 売買: 入った d → 月 10:00 | 値動きの損益 | funding | 週末の ETF 側の出来高 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        res = {thr: [] for thr in (0.5, 0.75, 1.0, 1.5)}
        drift = []
        for day, t16, t20, s19, m4, m10 in wk:
            if not all(t in A and t in B for t in (t16, t20, s19, m10)) or t16 not in ce:
                continue
            base_u = cu[t16] if cu else B[t16][1]

            def d(t):
                return (A[t][1] / (ce[t16] * (1 + L * (B[t][1] / base_u - 1))) - 1) * 100

            ts = [t for t in range(t20, s19 + H, H) if t in A and t in B]
            ds = [(d(t), t) for t in ts]
            mx = max(ds, key=lambda x: abs(x[0]))
            vol = sum(A[t][5] * A[t][1] for t in ts)
            cell = "—"
            for thr in res:
                hit = next(((v, t) for v, t in ds if abs(v - d(t16)) >= thr), None)
                if hit:
                    v, t = hit
                    sg = 1 if v > d(t16) else -1
                    pnl = sg * (v - d(m10))
                    # funding: ETF 側を sg の向きに売り、元を L×sg 買う (率 × 建玉、ETF の建玉 1 に対して)
                    f = sg * (fund_sum(c, pe, t, m10) - L * fund_sum(c, pu, t, m10)) * 100
                    res[thr].append((day, pnl, f, (m10 - t) / H))
                    if thr == 0.75:
                        cell = "%+.2f → %+.2f | %+.2f | %+.2f" % (v, d(m10), pnl, f)
            if cell == "—":
                cell = "— | — | —"
            drift.append((d(s19) - d(t16), d(m10) - d(s19)))
            print("| %s | %+.2f | %+.2f | %+.2f (%s) | %+.2f | %s | %+.2f | %s | %.1f 万ドル |" % (
                day.strftime("%m-%d"), d(t16), d(t20), mx[0], et(mx[1]).strftime("%a %H"), d(s19), ("%+.2f" % d(m4)) if m4 in A and m4 in B else "—", d(m10), cell, vol / 1e4))
        if len(drift) >= 4:
            b, tv, _ = ols([x[0] for x in drift], [x[1] for x in drift])
            print("\n週末に開いた分 (金 16:00 → 日 19:00) と、そのあと月 10:00 までの動きの傾き: %.2f (t=%.1f、%d 週末。−1 なら全部閉じる)" % (b, tv, len(drift)))
        print("\n| 入る線 (金 16:00 の d から) | 回数 | 値動きの損益 平均 / 中央値 | 勝ち | 最悪 | funding 平均 | 費用 0.10% 込み 平均 | 費用 0.75% 込み 平均 | 持つ時間 中央値 |")
        print("|---|---|---|---|---|---|---|---|---|")
        for thr, tr in res.items():
            if tr:
                p = [x[1] for x in tr]
                f = [x[2] for x in tr]
                tot = [a + b for a, b in zip(p, f)]
                print("| %.2f%% | %d | %+.2f%% / %+.2f%% | %d/%d | %+.2f%% | %+.2f%% | %+.2f%% | %+.2f%% | %.0f 時間 |" % (
                    thr, len(p), st.mean(p), st.median(p), sum(v > 0 for v in p), len(p), min(p), st.mean(f), st.mean(tot) - 0.10, st.mean(tot) - 0.75, st.median([x[3] for x in tr])))


# ---------- btc ----------
def btc(c):
    print("\n# btc: 週末の暗号資産株 perp と、BTC の動き × ベータ")
    print("ベータは手前 60 営業日の日次 (16:00 ET どうし) の回帰。離れ = 株 perp の金曜終値からの動き − ベータ × BTC の動き (%)")
    wk = weekends(c)
    BT = {r[0]: r[1] for r in c["px"]["BTC"]}
    print("\n| 銘柄 | 週末 | ベータ (中央値) | 日 19:00 の動き: 株 perp と ベータ×BTC の相関 | 離れ (日 19:00) の中央値|.| / 最大 | 離れ → 月 10:00 までの戻りの傾き (t) | 離れ 2% 超で逆に持った回数 | その損益 平均 / 勝ち / 最悪 | 週末の途中の離れ 3% 超 → 日 19:00 までの戻り 平均 (回数) |")
    print("|---|---|---|---|---|---|---|---|---|")
    pooled = []
    for sym in ("MSTR", "COIN", "IREN", "BMNR", "HOOD", "CRCL"):
        A = {r[0]: r[1] for r in c["px"]["xyz:" + sym]}
        cl = closes(c, sym)
        rows, betas, intr = [], [], []
        for day, t16, t20, s19, m4, m10 in wk:
            i = next((k for k, x in enumerate(cl) if x[0] == t16), None)
            if i is None or i < 61 or not all(t in A and t in BT for t in (t16, s19, m10)):
                continue
            hist = [(cl[k][1] / cl[k - 1][1] - 1, BT[cl[k][0]] / BT[cl[k - 1][0]] - 1) for k in range(i - 59, i + 1) if cl[k][0] in BT and cl[k - 1][0] in BT]
            if len(hist) < 40:
                continue
            beta = ols([h[1] for h in hist], [h[0] for h in hist])[0]
            betas.append(beta)
            base = cl[i][1]
            act = (A[s19] / base - 1) * 100
            pred = beta * (BT[s19] / BT[t16] - 1) * 100
            after = ((A[m10] / A[s19] - 1) - beta * (BT[m10] / BT[s19] - 1)) * 100
            rows.append((act, pred, act - pred, after))
            hit = next((t for t in range(t20, s19, H) if t in A and t in BT and abs((A[t] / base - 1) * 100 - beta * (BT[t] / BT[t16] - 1) * 100) >= 3), None)
            if hit:
                r0 = (A[hit] / base - 1) * 100 - beta * (BT[hit] / BT[t16] - 1) * 100
                intr.append((1 if r0 > 0 else -1) * (r0 - (act - pred)))
        if len(rows) < 6:
            print("| %s | %d | 足りない |" % (sym, len(rows)))
            continue
        pooled += rows
        r = [x[2] for x in rows]
        b, tv, _ = ols(r, [x[3] for x in rows])
        mx, my = st.mean([x[0] for x in rows]), st.mean([x[1] for x in rows])
        cor = sum((x[0] - mx) * (x[1] - my) for x in rows) / (sum((x[0] - mx) ** 2 for x in rows) * sum((x[1] - my) ** 2 for x in rows)) ** 0.5
        tr = [-(1 if x[2] > 0 else -1) * x[3] for x in rows if abs(x[2]) >= 2]
        print("| %s | %d | %.2f | %+.2f | %.2f%% / %.2f%% | %+.2f (%.1f) | %d | %s | %s |" % (
            sym, len(rows), st.median(betas), cor, st.median([abs(v) for v in r]), max(abs(v) for v in r), b, tv, len(tr),
            ("%+.2f%% / %d/%d / %+.2f%%" % (st.mean(tr), sum(v > 0 for v in tr), len(tr), min(tr))) if tr else "—",
            ("%+.2f%% (%d)" % (st.mean(intr), len(intr))) if intr else "—"))
    b, tv, _ = ols([x[2] for x in pooled], [x[3] for x in pooled])
    tr = [-(1 if x[2] > 0 else -1) * x[3] for x in pooled if abs(x[2]) >= 2]
    print("\n全銘柄まとめ (%d 個、同じ週末が重なるので独立ではない): 戻りの傾き %+.2f (t=%.1f)。離れ 2%% 超で逆に持つと %d 回、平均 %+.2f%%、勝ち %d、最悪 %+.2f%% (費用の前)" % (
        len(pooled), b, tv, len(tr), st.mean(tr) if tr else 0, sum(v > 0 for v in tr), min(tr) if tr else 0))


# ---------- ewy ----------
def ewy(c):
    print("\n# ewy: EWY の perp と、Samsung・SK hynix の perp から作った値")
    E = {r[0]: r[1] for r in c["px"]["xyz:EWY"]}
    S = {r[0]: r[1] for r in c["px"]["xyz:SMSN"]}
    K = {r[0]: r[1] for r in c["px"]["xyz:SKHX"]}
    ts = sorted(set(E) & set(S) & set(K))
    ts = [t for a, t in zip([None] + ts, ts) if a is not None and t - a == H]
    W = 24 * 30
    rows = []  # (t, 残りの累積からの離れ z%, 次の k 時間の残りの動き)
    import math
    lr = lambda P, t: math.log(P[t] / P[t - H])  # noqa: E731
    cum, hist = 0.0, []
    for i, t in enumerate(ts):
        if i >= W and i % 24 == 0 or i == W:
            xs1 = [lr(S, u) for u in ts[i - W:i]]
            xs2 = [lr(K, u) for u in ts[i - W:i]]
            ys = [lr(E, u) for u in ts[i - W:i]]
            # 2 変数の最小二乗 (切片なし)
            a11, a22, a12 = sum(x * x for x in xs1), sum(x * x for x in xs2), sum(x * y for x, y in zip(xs1, xs2))
            b1, b2 = sum(x * y for x, y in zip(xs1, ys)), sum(x * y for x, y in zip(xs2, ys))
            det = a11 * a22 - a12 * a12
            w = ((b1 * a22 - b2 * a12) / det, (a11 * b2 - a12 * b1) / det)
            r2 = 1 - sum((y - w[0] * p - w[1] * q_) ** 2 for y, p, q_ in zip(ys, xs1, xs2)) / sum(y * y for y in ys)
        if i >= W:
            cum += lr(E, t) - w[0] * lr(S, t) - w[1] * lr(K, t)
            hist.append((t, cum * 100, w, r2))
    print("重みは手前 30 日の 1 時間足の回帰 (1 日ごとに更新)。直近の重み Samsung %.2f・SK hynix %.2f、説明できる割合 %.0f%%、%d 時間" % (hist[-1][2][0], hist[-1][2][1], hist[-1][3] * 100, len(hist)))
    print("\n| 離れ (手前 48 時間の平均から) | 回数 | 入ってから平均に戻る or 48 時間で出る: 損益 平均 / 中央値 | 勝ち | 最悪 | 費用 0.10% 込み | 費用 0.50% 込み |")
    print("|---|---|---|---|---|---|---|")
    for thr in (0.5, 0.75, 1.0, 1.5):
        tr, k = [], 48
        while k < len(hist):
            m = st.mean(x[1] for x in hist[k - 48:k])
            z = hist[k][1] - m
            if abs(z) >= thr:
                j = k + 1
                while j < len(hist) - 1 and j - k < 48 and (hist[j][1] - m) * z > 0:
                    j += 1
                tr.append((1 if z > 0 else -1) * (hist[k][1] - hist[j][1]))
                k = j + 1
            else:
                k += 1
        if tr:
            print("| %.2f%% | %d | %+.2f%% / %+.2f%% | %d/%d | %+.2f%% | %+.2f%% | %+.2f%% |" % (thr, len(tr), st.mean(tr), st.median(tr), sum(v > 0 for v in tr), len(tr), min(tr), st.mean(tr) - 0.10, st.mean(tr) - 0.50))
    d1 = [b[1] - a[1] for a, b in zip(hist, hist[1:])]
    m = st.mean(d1)
    ac = sum((a - m) * (b - m) for a, b in zip(d1, d1[1:])) / sum((a - m) ** 2 for a in d1)
    print("\n残りの 1 時間の動き: 標準偏差 %.2f%%、1 つ前との相関 %+.2f (マイナスなら行って戻る)" % (st.pstdev(d1), ac))


if __name__ == "__main__":
    cache = fetch(sys.argv[1])
    print("取得 %s UTC" % time.strftime("%Y-%m-%d %H:%M", time.gmtime(cache["at"] / 1000)))
    todo = sys.argv[2:] or ["lev", "btc", "ewy"]
    for k in todo:
        {"lev": lev, "btc": btc, "ewy": ewy}[k](cache)
