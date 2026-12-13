"""BTC が 1 時間で大きく動いたあと、まだ付いてきていないアルトを同じ向きに持つ (1 時間足の lead-lag) の事象調査。
標準ライブラリだけ・鍵不要・読むだけ。Binance 先物の 1 時間足。

  python3 -I btc_lead_lag_1h.py fetch <出力.json> [--days 730]
  python3 -I btc_lead_lag_1h.py study <入力.json>

合図 (確定足 i): |BTC の 1h 対数リターン| > k × σ (σ は手前 168 本)。
遅れ = r_btc × β − r_alt (β は手前 168 本の回帰)。遅れが BTC と同じ向きに残るアルトを「遅れ組」、逆を「行き過ぎ組」。
足 i+1 の始値で BTC の向きに入り、h 本持って次の足の始値で出る。手数料は引かない。
1 回の合図の中の銘柄は平均して 1 件に数える (同じ時刻の銘柄どうしは独立でないため)。
"""
import json, math, statistics, sys, time, urllib.request

ALTS = ["ETH", "SOL", "LINK", "AVAX", "XRP", "DOGE", "ADA", "BNB", "LTC", "SUI", "AAVE", "NEAR", "ARB", "OP", "UNI", "DOT", "APT", "WLD", "ENA", "WIF"]
H = 3600000
N = 168


def get(url):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 + 8 * i)
    raise RuntimeError(err)


def cmd_fetch(out, days):
    now = int(time.time() * 1000) // H * H
    data = {}
    for c in ["BTC"] + ALTS:
        rows, s = [], now - days * 24 * H
        while s < now:
            k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={c}USDT&interval=1h&startTime={s}&endTime={now - 1}&limit=1500")
            if not k:
                break
            rows += [[x[0], float(x[1]), float(x[4])] for x in k]      # 時刻・始値・終値
            s = k[-1][0] + H
            time.sleep(0.25)
        data[c] = rows
        print(c, len(rows), flush=True)
    json.dump(data, open(out, "w"))


def slope(a, b):
    mb, ma = sum(b) / len(b), sum(a) / len(a)
    var = sum((x - mb) ** 2 for x in b)
    return sum((x - mb) * (y - ma) for x, y in zip(b, a)) / var if var > 0 else None


def line(xs):
    if len(xs) < 3:
        return "-"
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    return f"{m * 100:+.3f}% / {statistics.median(xs) * 100:+.3f}% / {sum(x > 0 for x in xs) / len(xs) * 100:.0f}% / t={m / (sd / math.sqrt(len(xs))):+.1f}"


def cmd_study(path):
    data = json.load(open(path))
    btc = {r[0]: r for r in data["BTC"]}
    ts = sorted(btc)
    alt = {c: {r[0]: r for r in data[c]} for c in ALTS if data.get(c)}
    mid = ts[len(ts) // 2]
    print(f"# 期間 {time.strftime('%Y-%m-%d', time.gmtime(ts[0] / 1000))} 〜 {time.strftime('%Y-%m-%d', time.gmtime(ts[-1] / 1000))}  アルト {len(alt)}")
    for k in (2.0, 3.0):
        ev = []        # (時刻, {h: [遅れ組の平均, 行き過ぎ組の平均, BTC, 遅れ組 − β×BTC]})
        for t in ts[N + 1:]:
            w = [t - j * H for j in range(N + 1, -1, -1)]          # 終値 N+2 個 -> リターン N+1 個
            if any(x not in btc for x in w) or any(t + j * H not in btc for j in range(1, 7)):
                continue
            rb = [math.log(btc[w[j + 1]][2] / btc[w[j]][2]) for j in range(N + 1)]
            sig = statistics.stdev(rb[:-1])
            if abs(rb[-1]) <= k * sig:
                continue
            d = 1 if rb[-1] > 0 else -1
            res = {}
            for h in (1, 2, 4):
                lagg, over, hedged = [], [], []
                rbtc = d * (btc[t + (1 + h) * H][1] / btc[t + H][1] - 1)
                for c, a in alt.items():
                    if any(x not in a for x in w) or t + (1 + h) * H not in a:
                        continue
                    ra = [math.log(a[w[j + 1]][2] / a[w[j]][2]) for j in range(N + 1)]
                    b = slope(ra[:-1], rb[:-1])
                    if b is None:
                        continue
                    r = d * (a[t + (1 + h) * H][1] / a[t + H][1] - 1)
                    if (rb[-1] * b - ra[-1]) * rb[-1] > 0:
                        lagg.append(r)
                        hedged.append(r - b * rbtc)
                    else:
                        over.append(r)
                res[h] = (statistics.mean(lagg) if lagg else None, statistics.mean(over) if over else None, rbtc, statistics.mean(hedged) if hedged else None)
            ev.append((t, res))
        print(f"\n## k = {k}  合図 {len(ev)} 回 (月 {len(ev) / ((ts[-1] - ts[0]) / (30 * 24 * H)):.1f} 回)   平均 / 中央値 / 勝率 / t")
        print("| 期間 | 持つ本数 | 遅れ組 (アルトを BTC の向きに) | 行き過ぎ組 | BTC そのもの | 遅れ組 − β×BTC (BTC を除いた分) |")
        print("|---|---|---|---|---|---|")
        for name, sel in (("全部", lambda t: True), ("前半", lambda t: t < mid), ("後半", lambda t: t >= mid)):
            for h in (1, 2, 4):
                cols = [line([r[h][i] for t, r in ev if sel(t) and r[h][i] is not None]) for i in range(4)]
                print(f"| {name} | {h} | " + " | ".join(cols) + " |")


if sys.argv[1] == "fetch":
    cmd_fetch(sys.argv[2], int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 730)
else:
    cmd_study(sys.argv[2])
