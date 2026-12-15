"""Polymarket: 「ほぼ決まった側」を 90〜99.9 セントで買うと残るか (読むだけ)。

先に polymarket_near_certain_fetch.py で集めたフォルダを渡す:
  python3 polymarket_near_certain_study.py <フォルダ> [--losers]

数え方
- 約定の 1 行は成行側 (taker) から見た 1 取引。side=BUY は taker がその枚を値段 p で買った。
  side=SELL は taker が売った = 指値側 (maker) がその枚を p で買った。
- 「成行で買う」: BUY の行。儲け = 当たり(1 か 0) / p − 1 − 手数料。手数料は 率 × (1−p) (買った額に対する割合)。
- 「指値で買う」: SELL の行。儲け = 当たり / p − 1 (手数料なし)。
- 時期: 約定が endDate の 24 時間より前 / 24 時間以内 / endDate より後。スポーツは endDate が試合開始なので「後」は試合中〜決着待ち。
- 持つ日数: 約定から closedTime (決着) まで。
- まとめ方: 出来事 (event) ごとに金額で重みをつけた平均を作り、出来事の間で単純平均と t 値。
  同じ試合の市場どうしは結果がつながっているので、市場や約定の数では数えない。
- 0 / 1 で決着しなかった市場 (0.5 ずつの払い戻しなど) は別に数えて、集計から外す。
"""
import datetime as dt
import glob
import json
import math
import os
import sys
from collections import defaultdict

BUCKETS = [(0.90, 0.95), (0.95, 0.98), (0.98, 0.99), (0.99, 0.995), (0.995, 0.999), (0.999, 1.0001)]
BANDS = [(0, 1e3, "〜1千"), (1e3, 1e4, "1千〜1万"), (1e4, 1e5, "1万〜10万"), (1e5, 1e18, "10万〜")]
PHASES = ["24時間より前", "24時間以内", "endDateの後"]


def ts(s):
    if not s:
        return None
    s = s.replace(" ", "T").replace("Z", "+00:00")
    if s.endswith("+00"):
        s += ":00"
    try:
        return dt.datetime.fromisoformat(s).timestamp()
    except ValueError:
        head, _, tail = s.partition(".")
        frac = tail.split("+")[0][:6].ljust(6, "0")
        return dt.datetime.fromisoformat(f"{head}.{frac}+00:00").timestamp()


def group(fee_type):
    f = fee_type or "none"
    if f.startswith("sports"):
        return "スポーツ"
    if f.startswith("crypto") or f.startswith("finance"):
        return "暗号資産・金融"
    if f.startswith("weather"):
        return "天気"
    return "そのほか"


def bucket(p):
    for lo, hi in BUCKETS:
        if lo <= p < hi:
            return f"{lo:.3f}-{min(hi, 1):.3f}"
    return None


def band(v):
    for lo, hi, name in BANDS:
        if lo <= v < hi:
            return name


def main():
    folder = sys.argv[1]
    markets = []
    for p in glob.glob(folder + "/markets_*.json"):
        markets += json.load(open(p))
    # key -> event -> [cost, pnl, cost*days, n_trades, lost_cost]
    agg = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0, 0, 0.0]))
    losers = []
    n_used = n_odd = n_missing = 0
    for m in markets:
        path = f"{folder}/trades/{m['conditionId']}.json"
        if not os.path.exists(path):
            n_missing += 1
            continue
        rows = json.load(open(path))
        if isinstance(rows, dict):
            n_missing += 1
            continue
        try:
            pay = [float(x) for x in json.loads(m["outcomePrices"])]
        except Exception:
            n_odd += 1
            continue
        if sorted(pay) != [0.0, 1.0]:
            n_odd += 1
            continue
        end, closed = ts(m["endDate"]), ts(m["closedTime"])
        if end is None or closed is None:
            n_odd += 1
            continue
        n_used += 1
        fs = m.get("feeSchedule") or {}
        rate = float(fs.get("rate") or 0) if m.get("feesEnabled") else 0.0
        g, vb = group(m.get("feeType")), band(m.get("volumeNum") or 0)
        ev = m.get("eventId") or m["conditionId"]
        for t, oi, side, price, size, _w in rows:
            b = bucket(price)
            if b is None or oi not in (0, 1):
                continue
            view = "成行で買う" if side == "BUY" else "指値で買う"
            phase = PHASES[0] if t < end - 86400 else PHASES[1] if t < end else PHASES[2]
            cost = price * size
            fee = rate * (1 - price) * cost if side == "BUY" else 0.0
            pnl = pay[oi] * size - cost - fee
            days = max(closed - t, 0) / 86400
            for key in ((view, "全部", "全部", "全部", b), (view, g, "全部", "全部", b), (view, "全部", vb, "全部", b),
                        (view, "全部", "全部", phase, b), (view, g, vb, phase, b), (view, g, "全部", phase, b)):
                a = agg[key][ev]
                a[0] += cost
                a[1] += pnl
                a[2] += cost * days
                a[3] += 1
                if pay[oi] == 0:
                    a[4] += cost
            if pay[oi] == 0 and price >= 0.95:
                losers.append((cost, price, view, phase, g, m["volumeNum"], m["slug"], t - end))

    print(f"市場 {len(markets)}、使った {n_used}、0/1 で決着していない {n_odd}、約定が取れていない {n_missing}")

    def table(title, keys):
        print(f"\n### {title}")
        print("| 条件 | 値段 | 出来事 | 約定 | 金額($) | 外れた出来事 | 金額あたりの儲け | 出来事の平均 | t | 持つ日数 | 年率 |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for label, key in keys:
            evs = agg.get(key)
            if not evs:
                continue
            cost = sum(a[0] for a in evs.values())
            pnl = sum(a[1] for a in evs.values())
            cd = sum(a[2] for a in evs.values())
            n = sum(a[3] for a in evs.values())
            lost = sum(1 for a in evs.values() if a[4] > 0)
            rets = [a[1] / a[0] for a in evs.values() if a[0] > 0]
            mean = sum(rets) / len(rets)
            sd = math.sqrt(sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)) if len(rets) > 1 else 0
            tval = mean / (sd / math.sqrt(len(rets))) if sd > 0 else float("nan")
            days = cd / cost if cost else 0
            ann = pnl / cd * 365 if cd > 0 else float("nan")
            print(f"| {label} | {key[4]} | {len(evs)} | {n} | {cost:,.0f} | {lost} | {pnl / cost * 100:+.2f}% | "
                  f"{mean * 100:+.2f}% | {tval:+.1f} | {days:.1f} | {ann * 100:+.0f}% |")

    bs = [f"{lo:.3f}-{min(hi, 1):.3f}" for lo, hi in BUCKETS]
    for view in ("成行で買う", "指値で買う"):
        table(f"{view}: 全部", [("全部", (view, "全部", "全部", "全部", b)) for b in bs])
        table(f"{view}: 分野ごと", [(g, (view, g, "全部", "全部", b)) for g in ("スポーツ", "暗号資産・金融", "天気", "そのほか") for b in bs])
        table(f"{view}: 市場の出来高ごと", [(v, (view, "全部", v, "全部", b)) for _, _, v in BANDS for b in bs])
        table(f"{view}: 時期ごと", [(ph, (view, "全部", "全部", ph, b)) for ph in PHASES for b in bs])
        table(f"{view}: スポーツ以外 × 時期", [(f"{g} {ph}", (view, g, "全部", ph, b))
                                           for g in ("暗号資産・金融", "天気", "そのほか") for ph in PHASES for b in bs])
        table(f"{view}: スポーツ以外 × 小さい市場 (出来高 1 万ドル未満) × 時期",
              [(f"{g} {v} {ph}", (view, g, v, ph, b)) for g in ("暗号資産・金融", "天気", "そのほか")
               for v in ("〜1千", "1千〜1万") for ph in PHASES for b in bs])

    if "--losers" in sys.argv:
        print("\n### 0.95 以上で買って外れた約定 (金額の大きい順、上位 40)")
        for cost, price, view, phase, g, vol, slug, rel in sorted(losers, reverse=True)[:40]:
            print(f"- ${cost:,.0f} @ {price:.3f} {view} {phase} ({rel / 3600:+.1f}h) {g} 出来高 ${vol:,.0f} {slug}")


if __name__ == "__main__":
    main()
