"""Hyperliquid の予測市場 (HIP-4): 値段の当てもので「ほぼ決まった側」を買うと残るか (読むだけ)。

先に hip4_record.py で記録したフォルダを渡す:
  python3 -I hip4_near_certain_study.py <フォルダ> [--list]

数え方
- 対象は「期限の時刻に先物の値段が threshold より上か」の市場 (binaryPrice / Recurring の priceBinary)。
- 当たり外れは、記録した先物の仲値 (15 秒ごと) のうち期限にいちばん近い値と threshold を比べて決める。
  本当の決着は数十秒の平均などで決まるので、差が 0.05% 未満のものは「きわどい」として外す。
  消える直前の市場の仲値 (0.9 超か 0.1 未満) とも突き合わせ、食い違いを数える。
- 期限の N 分前の板 (その時刻の前でいちばん新しい記録、古すぎるものは使わない) で、
  高い側 (Yes の売り気配が 0.90〜0.995、または No の側が同じ) を最良の売り気配で 1 回買ったとする。
  儲け = 当たり(1 か 0) × (1 − FEE) − 買値。FEE は決済のときの手数料 0.14% (割引なしの口座。
  2026-12-15 に実際の約定記録から逆算: 現物の成行の率 0.07% の 2 倍が、当たった側の受け取りにかかる。外れた側は 0)。
- 同じ時刻・同じ先物の市場は結果がつながっているので、(先物, 期限) の組ごとに平均してから数える。
"""
import bisect
import calendar
import glob
import json
import math
import sys
import time
from collections import defaultdict

HORIZONS = [60, 30, 15, 10, 5, 3, 2, 1]
FEE = 0.0014
BUCKETS = [(0.50, 0.80), (0.80, 0.90), (0.90, 0.95), (0.95, 0.98), (0.98, 0.995), (0.995, 1.0001)]


def parse_desc(s):
    out = {}
    for part in (s or "").split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k] = v
    return out


def load(folder):
    metas, gone, books, perp_t, perp_v, omid = {}, {}, defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    for p in sorted(glob.glob(folder + "/hip4_*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            k = r["k"]
            if k == "meta":
                metas[r["o"]["outcome"]] = r["o"]
            elif k == "gone":
                gone[r["outcome"]] = r["t"]
            elif k == "book":
                books[int(r["c"][1:]) // 10].append((r["t"], r["b"], r["a"]))
            elif k == "mids":
                for c, v in r["p"].items():
                    perp_t[c].append(r["t"])
                    perp_v[c].append(float(v))
                for c, v in r["m"].items():
                    if c.endswith("0"):
                        omid[int(c[1:]) // 10].append((r["t"], float(v)))
    return metas, gone, books, perp_t, perp_v, omid


def main():
    folder = sys.argv[1]
    metas, gone, books, perp_t, perp_v, omid = load(folder)
    rows, skipped = [], defaultdict(int)
    for oid, t_gone in gone.items():
        o = metas.get(oid)
        if not o:
            continue
        d = parse_desc(o.get("description"))
        thr = d.get("threshold") or d.get("targetPrice")
        perp = d.get("perp") or d.get("underlying")
        tstr = d.get("time") or d.get("expiry")
        if not (thr and perp and tstr) or "binaryPrice" not in o["name"] and d.get("class") != "priceBinary":
            skipped["値段の当てものではない"] += 1
            continue
        exp = calendar.timegm(time.strptime(tstr, "%Y%m%d-%H%M"))
        ts = perp_t.get(perp)
        if not ts:
            skipped["先物の値段が無い"] += 1
            continue
        i = min(range(len(ts)), key=lambda j: abs(ts[j] - exp)) if len(ts) < 50 else None
        if i is None:
            j = bisect.bisect_left(ts, exp)
            i = min([x for x in (j - 1, j) if 0 <= x < len(ts)], key=lambda x: abs(ts[x] - exp))
        if abs(ts[i] - exp) > 40:
            skipped["期限のときの記録が無い"] += 1
            continue
        px, thr = perp_v[perp][i], float(thr)
        if abs(px / thr - 1) < 0.0005:
            skipped["きわどい (差 0.05% 未満)"] += 1
            continue
        yes = 1 if px > thr else 0
        last = [v for t, v in omid.get(oid, []) if exp <= t][-1:] or [v for t, v in omid.get(oid, [])][-1:]
        check = None if not last or 0.1 <= last[0] <= 0.9 else (1 if last[0] > 0.9 else 0)
        rows.append({"oid": oid, "venue": o.get("venue") or "hl", "perp": perp, "exp": exp, "yes": yes, "check": check,
                     "books": books.get(oid, []), "desc": o["description"][:70]})
    agree = sum(1 for r in rows if r["check"] == r["yes"])
    dis = sum(1 for r in rows if r["check"] is not None and r["check"] != r["yes"])
    print(f"決着した値段の当てもの: {len(rows)} (最後の仲値と合う {agree}、食い違う {dis}、最後の仲値では分からない {len(rows) - agree - dis})")
    print("外したもの:", dict(skipped))
    rows = [r for r in rows if r["check"] is None or r["check"] == r["yes"]]

    # (地平, 値段の箱) -> 組 -> [儲けの合計, 回数, 買値の合計, 最良の売りの金額の合計, 幅の合計]
    agg = defaultdict(lambda: defaultdict(lambda: [0.0, 0, 0.0, 0.0, 0.0]))
    detail = []
    for r in rows:
        bk = r["books"]
        bt = [b[0] for b in bk]
        for h in HORIZONS:
            target = r["exp"] - h * 60
            j = bisect.bisect_right(bt, target) - 1
            if j < 0 or target - bt[j] > max(90, h * 20):
                continue
            _, bids, asks = bk[j]
            if not bids or not asks:
                continue
            bb, bsz, ba, asz = float(bids[0][0]), float(bids[0][1]), float(asks[0][0]), float(asks[0][1])
            # 高い側を成行で買う: Yes なら売り気配、No なら 1 − 買い気配
            if (bb + ba) / 2 >= 0.5:
                cost, size, win = ba, asz, r["yes"]
            else:
                cost, size, win = 1 - bb, bsz, 1 - r["yes"]
            for lo, hi in BUCKETS:
                if lo <= cost < hi:
                    a = agg[(h, f"{lo:.3f}-{min(hi, 1):.3f}")][(r["perp"], r["exp"])]
                    a[0] += win * (1 - FEE) - cost
                    a[1] += 1
                    a[2] += cost
                    a[3] += cost * size
                    a[4] += ba - bb
                    detail.append((h, cost, win, r["venue"], r["desc"], size))

    print("\n| 期限の何分前 | 買値 | 組 | 回数 | 外れ | 買値の平均 | 当たった割合 | 1 枚あたりの儲け(セント) | t | 最良気配の金額の平均($) | 幅の平均(セント) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for h in HORIZONS:
        for lo, hi in BUCKETS:
            key = (h, f"{lo:.3f}-{min(hi, 1):.3f}")
            g = agg.get(key)
            if not g:
                continue
            n = sum(a[1] for a in g.values())
            pnl = sum(a[0] for a in g.values())
            cost = sum(a[2] for a in g.values())
            per = [a[0] / a[1] for a in g.values()]
            mean = sum(per) / len(per)
            sd = math.sqrt(sum((x - mean) ** 2 for x in per) / (len(per) - 1)) if len(per) > 1 else 0
            tv = mean / (sd / math.sqrt(len(per))) if sd > 0 else float("nan")
            wins = sum(1 for x in detail if x[0] == h and lo <= x[1] < hi and x[2] == 1)
            print(f"| {h} | {key[1]} | {len(g)} | {n} | {n - wins} | {cost / n:.3f} | {wins / n * 100:.1f}% | {pnl / n * 100:+.2f} | {tv:+.1f} | "
                  f"{sum(a[3] for a in g.values()) / n:,.0f} | {sum(a[4] for a in g.values()) / n * 100:.1f} |")
    if "--list" in sys.argv:
        for x in sorted(detail):
            if x[1] >= 0.9:
                print(x)


if __name__ == "__main__":
    main()
