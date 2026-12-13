"""時間帯の偏りは、手数料がほぼ 0 の場 (Lighter 標準口座・Hyperliquid HIP-3 成長モード) なら残るか。一次評価。

標準ライブラリだけ・鍵不要・読むだけ (売買しない)。
  python3 -I season_zero_fee.py [a|b|all] [キャッシュ用のディレクトリ (既定 /tmp/season_zero_fee)]

a: 暗号資産 (BTC・ETH)。Binance 現物 1 時間足 (2017-08〜)。時間帯の決まりを「前の期間で選び、次の年で試す」。
   決まりは最初に決めた 6 通りだけ (下の RULES)。試す年は 2020〜2026 (選ぶ期間と試す期間は重ならない)。
   費用: 0 / 往復 1bp / 2bp、資金調達率 (Binance 先物の実績を精算時刻どおり・同じ率を 1 時間ごとに均した場合・
   Hyperliquid の 1 時間ごとの実績)。Lighter の BTC・ETH の板をいま 1 回読んで、気配の幅を出す。
b: 株 perp (Hyperliquid xyz) の夜間持ち (米国の引けで買い、翌営業日の寄りで売る) と、その逆 (寄りで買い引けで売る)。
   perp の足の始値をその時刻の値段とする。時刻の取り方は最初に決めた 4 通り (下の VARIANTS)。
   本物の株は Yahoo Finance の日足 (非公式の公開エンドポイント) の始値・終値。同じ期間と 10 年。
   費用: 成行 0.009% × 往復 (成長モード) または 0.09% × 往復、気配の幅 (いまの板を 1 回)、持つ間の資金調達率 (実績)。

点検: 同じ年の中のでたらめな時刻で同じ回数・同じ長さを持った場合の分布での位置 (2000 回)、上位 3 回を除いた値、
年ごと・前半後半の符号。騰落率は普通の騰落率 (出る値 / 入る値 − 1) の足し算。bp = 0.01%。
"""
import bisect
import datetime as dt
import json
import math
import os
import random
import statistics as st
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

H = 3600000
NY = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
HL = "https://api.hyperliquid.xyz/info"
LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
UA = {"User-Agent": "Mozilla/5.0 (research script)", "accept": "application/json"}
NSIM = 2000
CACHE = "/tmp/season_zero_fee"


def get(url, body=None, tries=6):
    h, data = dict(UA), None
    if body is not None:
        h["content-type"] = "application/json"
        data = json.dumps(body).encode()
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=40) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 + 5 * i)
    raise RuntimeError("%s: %s" % (url, err))


def cached(name, fn):
    p = os.path.join(CACHE, name + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    json.dump(v, open(p, "w"))
    return v


def day(ms):
    return time.strftime("%Y-%m-%d", time.gmtime(ms / 1000))


def tstat(xs):
    if len(xs) < 3:
        return 0.0
    sd = st.stdev(xs)
    return st.mean(xs) / (sd / math.sqrt(len(xs))) if sd else 0.0


class Series:
    """時刻つきの率の列。(a, b] の合計を引く"""

    def __init__(self, rows):
        rows = sorted(rows)
        self.t = [r[0] for r in rows]
        self.cum = [0.0]
        for r in rows:
            self.cum.append(self.cum[-1] + r[1])

    def sum(self, a, b):
        return self.cum[bisect.bisect_right(self.t, b)] - self.cum[bisect.bisect_right(self.t, a)]

    def covers(self, a):
        return bool(self.t) and self.t[0] <= a


# ---------------------------------------------------------------- 取得
def binance_1h(sym):
    def f():
        out, s = [], 0
        while True:
            rows = get("https://api.binance.com/api/v3/klines?symbol=%s&interval=1h&limit=1000&startTime=%d" % (sym, s))
            out += [[r[0], float(r[1])] for r in rows]
            if len(rows) < 1000:
                break
            s = rows[-1][0] + 1
            time.sleep(0.15)
        return out
    return cached("binance_1h_" + sym, f)


def binance_funding(sym):
    def f():
        out, s = [], 1546300800000
        while True:
            rows = get("https://fapi.binance.com/fapi/v1/fundingRate?symbol=%s&startTime=%d&limit=1000" % (sym, s))
            out += [[r["fundingTime"], float(r["fundingRate"])] for r in rows]
            if len(rows) < 1000:
                break
            s = rows[-1]["fundingTime"] + 1
            time.sleep(1.5)
        return out
    return cached("binance_funding_" + sym, f)


def hl_funding(coin, start=0):
    def f():
        out, s = [], start
        while True:
            rows = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": s})
            out += [[r["time"], float(r["fundingRate"])] for r in rows]
            if len(rows) < 500:
                break
            s = rows[-1]["time"] + 1
            time.sleep(0.4)
        return out
    return cached("hl_funding_" + coin.replace(":", "_"), f)


def hl_candles(coin, iv, ms):
    def f():
        now = int(time.time() * 1000)
        rows = {}
        for s in (now - 5000 * ms, now - 2500 * ms):
            for r in get(HL, {"type": "candleSnapshot", "req": {"coin": coin, "interval": iv, "startTime": s, "endTime": now}}):
                rows[r["t"]] = float(r["o"])
            time.sleep(0.8)
        return sorted([k, v] for k, v in rows.items())
    return cached("hl_%s_%s" % (iv, coin.replace(":", "_")), f)


def yahoo(sym):
    def f():
        u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=10y&interval=1d&events=div%%2Csplit" % sym
        d = get(u)["chart"]["result"][0]
        q = d["indicators"]["quote"][0]
        divs = {}
        for v in d.get("events", {}).get("dividends", {}).values():
            divs[dt.datetime.fromtimestamp(v["date"], NY).date().isoformat()] = v["amount"]
        rows = []
        for t, o, c in zip(d["timestamp"], q["open"], q["close"]):
            if o and c:
                dd = dt.datetime.fromtimestamp(t, NY).date().isoformat()
                rows.append([dd, o, c, divs.get(dd, 0.0)])
        time.sleep(1)
        return rows
    return cached("yahoo_" + sym, f)


# ---------------------------------------------------------------- a: 暗号資産
LENS = (1, 2, 4, 8)
RULES = [  # 名前, 向き, 種類 (fixed: (時, 長さ) / wf: 選ぶ長さの候補), 選ぶ期間の日数
    ("F1 固定: 21 時 UTC に買い 1 時間 (3 節の結論)", +1, ("fixed", 21, 1), 0),
    ("F2 固定: 23 時 UTC に売り 1 時間 (3 節の結論)", -1, ("fixed", 23, 1), 0),
    ("W1 手前 2 年で t 値が最大の 1 時間を買う", +1, ("wf", (1,)), 730),
    ("W2 手前 2 年で t 値が最大の (時刻 × 1/2/4/8 時間) を買う", +1, ("wf", LENS), 730),
    ("W3 手前 1 年で t 値が最大の (時刻 × 1/2/4/8 時間) を買う", +1, ("wf", LENS), 365),
    ("W4 手前 2 年で t 値が最小の (時刻 × 1/2/4/8 時間) を売る", -1, ("wf", LENS), 730),
]
TEST_YEARS = range(2020, 2027)


def ystart(y):
    return int(dt.datetime(y, 1, 1, tzinfo=UTC).timestamp() * 1000)


def part_a():
    print("# a. 暗号資産の時間帯 (前の期間で選び、次の年で試す)")
    print("決まりは %d 通り × 2 銘柄 = %d 個。これで全部 (ほかは試していない)。" % (len(RULES), 2 * len(RULES)))
    rnd = random.Random(20261213)
    summary = []
    for sym, coin in (("BTCUSDT", "BTC"), ("ETHUSDT", "ETH")):
        px = dict(binance_1h(sym))
        try:
            fb_rows = binance_funding(sym)
        except Exception as e:  # noqa: BLE001
            print("\n**%s: Binance 先物の資金調達率は取れなかった (%s)。下の表の Binance の列は 0 と出るが、取れていないだけ。**" % (sym, e))
            fb_rows = []
        fb = Series(fb_rows)
        # 同じ率を 1 時間ごとに均す: 精算 T の率 r を、手前 8 時間 (T-7h..T) の毎時に r/8 ずつ (Lighter・Hyperliquid の払い方に近い形)
        fp = Series([[t - k * H, r / 8] for t, r in ((round(t / H) * H, r) for t, r in fb_rows) for k in range(8)])
        fh = Series([[round(t / H) * H, r] for t, r in hl_funding(coin)])
        ts = sorted(px)
        print("\n## %s  足 %s〜%s (%d 本)、Binance 先物の資金調達率 %s〜 (%d 回)、Hyperliquid の資金調達率 %s〜 (%d 回)" % (
            sym, day(ts[0]), day(ts[-1]), len(ts), day(fb.t[0]) if fb.t else "取れず", len(fb.t), day(fh.t[0]), len(fh.t)))
        # (時, 長さ) ごとの全部の持ち: [(入る時刻, 騰落率)]
        tr = {(h, L): [] for h in range(24) for L in LENS}
        allr = {L: [] for L in LENS}  # どの時刻でも: [(t, 騰落率)]
        for t in ts:
            hr = (t // H) % 24
            for L in LENS:
                e = px.get(t + L * H)
                if e:
                    r = e / px[t] - 1
                    tr[(hr, L)].append((t, r))
                    allr[L].append((t, r))

        def cut(rows, a, b, L):
            """入る時刻が a 以上、出る時刻が b 以下"""
            i = bisect.bisect_left(rows, (a, -9))
            j = bisect.bisect_left(rows, (b - L * H + 1, -9))
            return rows[i:j]

        for name, sg, kind, train in RULES:
            print("\n### %s — %s" % (sym, name))
            print("| 年 | 選んだ決まり (選ぶ期間の t 値) | 回数 | 合計 (費用 0) | 1 回の平均 | 往復 1bp 込み | 往復 2bp 込み | 資金調達率の合計 (プラスは払い、マイナスは受け取り): Binance の精算どおり / 毎時に均す / Hyperliquid 実績 | でたらめ (同じ年・同じ回数・同じ長さ) の中の位置 |")
            print("|---|---|---|---|---|---|---|---|---|")
            allt, sims, yearsum, hl_n = [], [0.0] * NSIM, [], 0
            for y in TEST_YEARS:
                a, b = ystart(y), ystart(y + 1)
                if kind[0] == "fixed":
                    h, L, tv = kind[1], kind[2], None
                else:
                    best = None
                    for hh in range(24):
                        for LL in kind[1]:
                            xs = [r for _, r in cut(tr[(hh, LL)], a - train * 24 * H, a, LL)]
                            v = sg * tstat(xs)
                            if len(xs) > 100 and (best is None or v > best[0]):
                                best = (v, hh, LL)
                    tv, h, L = best[0] * sg, best[1], best[2]
                rows = cut(tr[(h, L)], a, b, L)
                g = [sg * r for _, r in rows]
                f1 = [sg * fb.sum(t, t + L * H) for t, _ in rows]
                f2 = [sg * fp.sum(t, t + L * H) for t, _ in rows]
                hl_ok = [(t, r) for t, r in rows if fh.covers(t)]
                f3 = [sg * fh.sum(t, t + L * H) for t, _ in hl_ok]
                pool = [sg * r for _, r in cut(allr[L], a, b, L)]
                n = len(g)
                ys = [sum(rnd.choices(pool, k=n)) for _ in range(NSIM)]
                sims = [x + v for x, v in zip(sims, ys)]
                pos = sum(v < sum(g) for v in ys) / NSIM
                allt += [(t, x, p, q) for (t, _), x, p, q in zip(rows, g, f1, f2)]
                hl_n += len(f3)
                yearsum.append(sum(g))
                print("| %d | %02d 時から %d 時間%s | %d | %+.1f%% | %+.2fbp | %+.1f%% | %+.1f%% | %+.2f%% / %+.2f%% / %s | %.0f%% |" % (
                    y, h, L, "" if tv is None else " (t=%+.1f)" % tv, n, sum(g) * 100, st.mean(g) * 1e4,
                    (sum(g) - n * 1e-4) * 100, (sum(g) - n * 2e-4) * 100, sum(f1) * 100, sum(f2) * 100,
                    ("%+.2f%% (%d 回)" % (sum(f3) * 100, len(f3))) if f3 else "—", pos * 100))
            g = [x[1] for x in allt]
            n = len(g)
            top = sorted(g, reverse=True)[3:]
            pos = sum(v < sum(g) for v in sims) / NSIM
            half = len(yearsum) // 2
            fa, fq = sum(x[2] for x in allt), sum(x[3] for x in allt)
            print("| **全部** | | %d | %+.1f%% | %+.2fbp (t=%+.1f) | %+.1f%% | %+.1f%% | %+.2f%% / %+.2f%% / — | %.0f%% |" % (
                n, sum(g) * 100, st.mean(g) * 1e4, tstat(g), (sum(g) - n * 1e-4) * 100, (sum(g) - n * 2e-4) * 100, fa * 100, fq * 100, pos * 100))
            print("\n- でたらめの合計の中央値 %+.1f%% (相場の地合いの分)。上位 3 回を除くと 合計 %+.1f%%・平均 %+.2fbp。" % (
                st.median(sims) * 100, sum(top) * 100, st.mean(top) * 1e4))
            print("- プラスの年 %d/%d。前半 (%d〜%d) %+.1f%%、後半 (%d〜%d) %+.1f%%。" % (
                sum(v > 0 for v in yearsum), len(yearsum), TEST_YEARS[0], TEST_YEARS[half - 1], sum(yearsum[:half]) * 100,
                TEST_YEARS[half], TEST_YEARS[-1], sum(yearsum[half:]) * 100))
            print("- 費用を全部引いた 1 回の平均: 往復 1bp + 資金調達率 (毎時に均す) で %+.2fbp、往復 2bp + 同じで %+.2fbp。" % (
                (sum(g) - fq) / n * 1e4 - 1, (sum(g) - fq) / n * 1e4 - 2))
            summary.append((sym, name.split(" ")[0], n, st.mean(g) * 1e4, tstat(g), (sum(g) - fq) / n * 1e4 - 1, pos * 100,
                            st.mean(top) * 1e4, sum(v > 0 for v in yearsum), len(yearsum)))
    print("\n## a のまとめ")
    print("| 銘柄 | 決まり | 回数 | 1 回の平均 (費用 0) | t | 往復 1bp + 資金調達率 (毎時に均す) 込み | でたらめの中の位置 | 上位 3 回を除いた平均 | プラスの年 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in summary:
        print("| %s | %s | %d | %+.2fbp | %+.1f | %+.2fbp | %.0f%% | %+.2fbp | %d/%d |" % s)
    lighter_book()


def lighter_book():
    print("\n## Lighter の BTC・ETH の板 (いま、5 秒おきに 3 回)")
    print("| 銘柄 | 取得 (UTC) | 最良の買い / 売り | 気配の幅 | 1 万ドルを成行で往復する費用 | 10 万ドル | 読めた 250 注文ずつの合計 (買い / 売り) |")
    print("|---|---|---|---|---|---|---|")
    for name, mid_ in (("BTC", 1), ("ETH", 0)):
        for k in range(3):
            try:
                ob = get(LT + "orderBookOrders?market_id=%d&limit=250" % mid_)
            except Exception as e:  # noqa: BLE001
                print("| %s | 取れなかった: %s |" % (name, e))
                break
            bids = sorted(((float(x["price"]), float(x["remaining_base_amount"])) for x in ob["bids"]), reverse=True)
            asks = sorted((float(x["price"]), float(x["remaining_base_amount"])) for x in ob["asks"])
            m = (bids[0][0] + asks[0][0]) / 2

            def fill(side, usd):
                left, cost = usd, 0.0
                for p, q in side:
                    take = min(left, p * q)
                    cost += take * abs(p / m - 1)
                    left -= take
                    if left <= 0:
                        return cost / usd
                return None

            def rt(usd):
                a, b = fill(asks, usd), fill(bids, usd)
                return "%.2fbp" % ((a + b) * 1e4) if a is not None and b is not None else "板が足りない"

            print("| %s | %s | %.2f / %.2f | %.2fbp | %s | %s | %.0f 万ドル / %.0f 万ドル |" % (
                name, time.strftime("%m-%d %H:%M:%S", time.gmtime()), bids[0][0], asks[0][0], (asks[0][0] / bids[0][0] - 1) * 1e4,
                rt(1e4), rt(1e5), sum(p * q for p, q in bids) / 1e4, sum(p * q for p, q in asks) / 1e4))
            time.sleep(5)


# ---------------------------------------------------------------- b: 株 perp
STOCKS = [("xyz:NVDA", "NVDA"), ("xyz:TSLA", "TSLA"), ("xyz:AAPL", "AAPL"), ("xyz:GOOGL", "GOOGL"), ("xyz:MSTR", "MSTR"),
          ("xyz:XYZ100", "QQQ"), ("xyz:SP500", "SPY")]
# 名前, 足, 足の長さ ms, 引けの時刻 (ET 時, 分), 寄りの時刻。D は偶数時 (UTC) の足しか無いので冬時間は 17:00 と 09:00
VARIANTS = [
    ("A 1 時間足: 16:00 ET → 翌営業日 10:00 ET", "1h", H, (16, 0), (10, 0)),
    ("B 1 時間足: 16:00 ET → 翌営業日 09:00 ET (寄りの前)", "1h", H, (16, 0), (9, 0)),
    ("C 30 分足: 16:00 ET → 翌営業日 09:30 ET (期間は約半分)", "30m", H // 2, (16, 0), (9, 30)),
    ("D 2 時間足 (上場からの全期間): 夏時間 16:00 → 10:00 ET、冬時間 17:00 → 09:00 ET", "2h", 2 * H, None, None),
]
FEE_GROWTH, FEE_NORMAL = 0.00009, 0.0009


def et_ms(d, hm):
    return int(dt.datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=NY).timestamp() * 1000)


def hl_spreads():
    meta, ctx = get(HL, {"type": "metaAndAssetCtxs", "dex": "xyz"})
    info = {u["name"]: (u, c) for u, c in zip(meta["universe"], ctx)}
    out = {}
    print("\n## Hyperliquid xyz の板 (いま 1 回、取得 %s UTC = 米国が閉まっている時間なら平日より広いはず)" % time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    print("| 銘柄 | 成長モード | 最良の買い / 売り | 気配の幅 | 1 万ドルを成行で往復する費用 (手数料の前) | 24 時間の出来高 | いまの資金調達率 (年率) |")
    print("|---|---|---|---|---|---|---|")
    for coin, _ in STOCKS:
        b = get(HL, {"type": "l2Book", "coin": coin})
        bids = [(float(x["px"]), float(x["sz"])) for x in b["levels"][0]]
        asks = [(float(x["px"]), float(x["sz"])) for x in b["levels"][1]]
        m = (bids[0][0] + asks[0][0]) / 2

        def fill(side, usd=1e4):
            left, cost = usd, 0.0
            for p, q in side:
                take = min(left, p * q)
                cost += take * abs(p / m - 1)
                left -= take
                if left <= 0:
                    return cost / usd
            return None

        a, bb = fill(asks), fill(bids)
        u, c = info[coin]
        sp = asks[0][0] / bids[0][0] - 1
        out[coin] = (sp, u.get("growthMode") == "enabled")
        print("| %s | %s | %s / %s | %.2fbp | %s | %.0f 万ドル | %+.1f%% |" % (
            coin, u.get("growthMode", "無し"), bids[0][0], asks[0][0], sp * 1e4,
            "%.2fbp" % ((a + bb) * 1e4) if a is not None and bb is not None else "板が足りない (20 段)",
            float(c["dayNtlVlm"]) / 1e4, float(c["funding"]) * 24 * 365 * 100))
        time.sleep(0.3)
    return out


def describe(xs):
    return "%+.1fbp (t=%+.1f)" % (st.mean(xs) * 1e4, tstat(xs)) if len(xs) > 2 else "—"


def part_b():
    print("\n# b. 株 perp の夜間持ち (引けで買い翌営業日の寄りで売る) と、その逆 (寄りで買い引けで売る)")
    print("時刻の取り方は %d 通り × %d 銘柄。これで全部。" % (len(VARIANTS), len(STOCKS)))
    rnd = random.Random(20261213)
    try:
        spreads = hl_spreads()
    except Exception as e:  # noqa: BLE001
        print("板は取れなかった: %s" % e)
        spreads = {}
    real = {s: yahoo(s) for _, s in STOCKS}
    summary = []
    for vname, iv, ms, close_hm, open_hm in VARIANTS:
        print("\n## %s" % vname)
        print("| 銘柄 | 期間 | 夜の数 | 夜間 perp: 平均 (t) | 勝ち | うち平日の夜 | うち週末・休日またぎ | 同じ夜の本物 (Yahoo 引け→寄り) | 昼 perp (寄り→引け): 平均 (t) | 同じ日の本物の昼 | 夜間の資金調達率 (払い) 平均 | 夜間でたらめの中の位置 | 上位 3 夜を除いた平均 | 前半 / 後半の平均 | プラスの月 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for coin, sym in STOCKS:
            try:
                px = dict(hl_candles(coin, iv, ms))
                fund = Series(hl_funding(coin))
            except Exception as e:  # noqa: BLE001
                print("| %s | 取れなかった: %s |" % (coin, e))
                continue
            ts = sorted(px)
            days = [(dt.date.fromisoformat(r[0]), r[1], r[2], r[3]) for r in real[sym]]
            days = [d for d in days if et_ms(d[0], (9, 30)) >= ts[0] - 24 * H]

            def hm(d, which):
                if close_hm:
                    return close_hm if which == "c" else open_hm
                dst = dt.datetime(d.year, d.month, d.day, 12, tzinfo=NY).dst() != dt.timedelta(0)
                return ((16, 0) if dst else (17, 0)) if which == "c" else ((10, 0) if dst else (9, 0))

            nights, dayleg = [], []  # (入る ms, 出る ms, perp の騰落率, 本物の騰落率, 資金調達率, 平日の夜か)
            for i, (d, o, c, _) in enumerate(days):
                to, tc = et_ms(d, hm(d, "o")), et_ms(d, hm(d, "c"))
                if to in px and tc in px:
                    dayleg.append((to, tc, px[tc] / px[to] - 1, c / o - 1, fund.sum(to, tc), True))
                if i + 1 < len(days):
                    d2, o2, _, div2 = days[i + 1]
                    t2 = et_ms(d2, hm(d2, "o"))
                    if tc in px and t2 in px:
                        nights.append((tc, t2, px[t2] / px[tc] - 1, (o2 + div2) / c - 1, fund.sum(tc, t2), (d2 - d).days == 1))
            if len(nights) < 20:
                print("| %s | 足りない (%d 夜) |" % (coin, len(nights)))
                continue
            g = [x[2] for x in nights]
            # でたらめ: 同じ長さ (各夜の実際の時間) を、期間の中のでたらめな時刻から持つ
            starts = {}
            for x in nights:
                L = x[1] - x[0]
                if L not in starts:
                    starts[L] = [px[t + L] / px[t] - 1 for t in ts if t + L in px]
            sims = [sum(rnd.choice(starts[x[1] - x[0]]) for x in nights) for _ in range(NSIM)]
            pos = sum(v < sum(g) for v in sims) / NSIM
            top = sorted(g, reverse=True)[3:]
            hf = len(g) // 2
            months = {}
            for x in nights:
                months.setdefault(day(x[0])[:7], []).append(x[2])
            wk, we = [x[2] for x in nights if x[5]], [x[2] for x in nights if not x[5]]
            fmean = st.mean(x[4] for x in nights)
            print("| %s | %s〜%s | %d | %s | %d/%d | %s (%d) | %s (%d) | %s | %s (%d 日) | %s | %+.2fbp | %.0f%% | %+.1fbp | %+.1fbp / %+.1fbp | %d/%d |" % (
                coin, day(nights[0][0]), day(nights[-1][1]), len(g), describe(g), sum(v > 0 for v in g), len(g),
                describe(wk), len(wk), describe(we), len(we), describe([x[3] for x in nights]),
                describe([x[2] for x in dayleg]), len(dayleg), describe([x[3] for x in dayleg]), fmean * 1e4, pos * 100,
                st.mean(top) * 1e4, st.mean(g[:hf]) * 1e4, st.mean(g[hf:]) * 1e4, sum(sum(v) > 0 for v in months.values()), len(months)))
            sp, growth = spreads.get(coin, (None, None))
            dl = [x[2] for x in dayleg]
            dfund = st.mean(x[4] for x in dayleg)
            summary.append((vname.split(" ")[0], coin, len(g), st.mean(g), fmean, st.mean(dl), dfund, sp, growth, st.median(sims) / len(g)))
    print("\n## b の費用込み (1 回の平均、bp)")
    print("費用 = 成行の手数料 × 往復 + 気配の幅 (上の 1 回の実測。入りと出で半分ずつ) + 持つ間の資金調達率 (実績、買いが払う分)。")
    print("| 取り方 | 銘柄 | いまの成長モード | 夜間買い: 費用 0 | 成長モード (0.009%) | 通常 (0.09%) | 昼買い: 費用 0 | 成長モード | 通常 | 昼売り (逆): 成長モード | でたらめな時刻の同じ長さの平均 (地合い) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for v, coin, n, gm, fm, dm, dfm, sp, growth, base in summary:
        if sp is None:
            print("| %s | %s | 板が取れず費用は出せない |" % (v, coin))
            continue
        cg, cn = 2 * FEE_GROWTH + sp, 2 * FEE_NORMAL + sp
        print("| %s | %s | %s | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f | %+.1f |" % (
            v, coin, "有り" if growth else "無し", gm * 1e4, (gm - cg - fm) * 1e4, (gm - cn - fm) * 1e4,
            dm * 1e4, (dm - cg - dfm) * 1e4, (dm - cn - dfm) * 1e4, (-dm - cg + dfm) * 1e4, base * 1e4))
    real_long(real)


def real_long(real):
    print("\n## 本物の株 (Yahoo の日足、10 年): 夜間 (引け→翌営業日の寄り、配当は足し戻し) と 昼 (寄り→引け)")
    rnd = random.Random(20261213)
    print("\n| 銘柄 | 期間 | 日数 | 夜間: 1 日の平均 (t) | 昼: 1 日の平均 (t) | 夜間 − 昼 の合計 | 夜と昼の札をでたらめに入れ替えたときの位置 | 夜間の上位 3 日を除いた平均 | 夜間がプラスの年 | 夜間 > 昼 の年 | 夜間の最小 (分割の点検) | 夜間のうち平日の夜 (あとから足した内訳) | 夜間のうち週末・休日またぎ (同) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    per_year = {}
    for _, sym in STOCKS:
        rows = real[sym]
        ov = [(rows[i + 1][0], (rows[i + 1][1] + rows[i + 1][3]) / rows[i][2] - 1, rows[i + 1][2] / rows[i + 1][1] - 1) for i in range(len(rows) - 1)]
        n, o = [x[1] for x in ov], [x[2] for x in ov]
        gap = [(dt.date.fromisoformat(rows[i + 1][0]) - dt.date.fromisoformat(rows[i][0])).days for i in range(len(rows) - 1)]
        wk, we = [a for a, g in zip(n, gap) if g == 1], [a for a, g in zip(n, gap) if g > 1]
        diff = sum(n) - sum(o)
        sims = [sum((a - b) if rnd.random() < 0.5 else (b - a) for a, b in zip(n, o)) for _ in range(NSIM)]
        pos = sum(v < diff for v in sims) / NSIM
        ys = {}
        for d, a, b in ov:
            ys.setdefault(d[:4], []).append((a, b))
        per_year[sym] = ys
        top = sorted(n, reverse=True)[3:]
        print("| %s | %s〜%s | %d | %s | %s | %+.0f%% | %.0f%% | %+.1fbp | %d/%d | %d/%d | %+.1f%% | %s (%d) | %s (%d) |" % (
            sym, ov[0][0], ov[-1][0], len(ov), describe(n), describe(o), diff * 100, pos * 100, st.mean(top) * 1e4,
            sum(sum(a for a, _ in v) > 0 for v in ys.values()), len(ys),
            sum(sum(a for a, _ in v) > sum(b for _, b in v) for v in ys.values()), len(ys), min(n) * 100, describe(wk), len(wk), describe(we), len(we)))
    years = sorted({y for v in per_year.values() for y in v})
    print("\n年ごとの合計 (夜間 / 昼、%)。最初と最後の年は 1 年に満たない")
    print("| 銘柄 | " + " | ".join(years) + " |")
    print("|---|" + "---|" * len(years))
    for _, sym in STOCKS:
        print("| %s | " % sym + " | ".join(
            ("%+.0f / %+.0f" % (sum(a for a, _ in per_year[sym][y]) * 100, sum(b for _, b in per_year[sym][y]) * 100)) if y in per_year[sym] else "—"
            for y in years) + " |")
    print("\n直近だけ (1 日の平均 bp: 夜間 / 昼)")
    print("| 銘柄 | 直近 3 年 | 直近 1 年 | 直近 143 営業日 (perp の 1 時間足と同じくらい) |")
    print("|---|---|---|---|")
    for _, sym in STOCKS:
        rows = real[sym]
        ov = [((rows[i + 1][1] + rows[i + 1][3]) / rows[i][2] - 1, rows[i + 1][2] / rows[i + 1][1] - 1) for i in range(len(rows) - 1)]
        print("| %s | " % sym + " | ".join(
            "%+.1f (t=%+.1f) / %+.1f (t=%+.1f)" % (st.mean(a for a, _ in ov[-k:]) * 1e4, tstat([a for a, _ in ov[-k:]]),
                                                   st.mean(b for _, b in ov[-k:]) * 1e4, tstat([b for _, b in ov[-k:]]))
            for k in (756, 252, 143)) + " |")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if len(sys.argv) > 2:
        CACHE = sys.argv[2]
    os.makedirs(CACHE, exist_ok=True)
    print("実行 %s UTC、キャッシュ %s" % (time.strftime("%Y-%m-%d %H:%M", time.gmtime()), CACHE))
    if what in ("a", "all"):
        part_a()
    if what in ("b", "all"):
        part_b()
