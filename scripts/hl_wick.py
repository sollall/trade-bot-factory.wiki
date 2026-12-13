"""Hyperliquid の先物の板で、直前の終値から d% 離して置いた指値がヒゲで約定していたら幾らになったか (標準ライブラリだけ・鍵不要・読むだけ)。

  python3 hl_wick.py fetch <出力.json> [--min-vol 200000]    # 1 分足と 5 分足 (取れるのは直近 5,000 本ずつ)
  python3 hl_wick.py study <入力.json>

置き方: 足 t の始まりに、足 t-1 の終値 × (1 - d) に買い指値 (売りは × (1 + d))。足 t の安値がそこに届けば、指値の値段で約定したとみなす。
手仕舞い: 同じ足の終値 / その N 分後の足の終値 (成行)。手数料は maker 0.015% + taker 0.045% = 0.06% を引く。
足ごとに置き直す前提で、約定した数だけ数える (資金の上限・同時に持つ数の上限は入れていない)。約定できた量は分からない。
"""
import bisect, collections, json, statistics, sys, time, urllib.request

API = "https://api.hyperliquid.xyz/info"
FEE = 0.0006
DS = (0.005, 0.01, 0.02, 0.03, 0.05)


def post(body):
    err = None
    for i in range(6):
        try:
            req = urllib.request.Request(API, json.dumps(body).encode(), {"content-type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 + 10 * i)
    raise RuntimeError(err)


def cmd_fetch(out, min_vol):
    meta, ctx = post({"type": "metaAndAssetCtxs"})
    coins = sorted(((float(x["dayNtlVlm"]), u["name"]) for u, x in zip(meta["universe"], ctx) if not u.get("isDelisted")), reverse=True)
    coins = [(v, n) for v, n in coins if v >= min_vol]
    now = int(time.time() * 1000)
    data = {"fetched": now, "coins": {}}
    for v, n in coins:
        data["coins"][n] = {"vol": v}
        for iv, ms in (("1m", 60000), ("5m", 300000)):
            cs = post({"type": "candleSnapshot", "req": {"coin": n, "interval": iv, "startTime": now - 5000 * ms, "endTime": now}})
            data["coins"][n][iv] = [[c["t"], float(c["o"]), float(c["h"]), float(c["l"]), float(c["c"]), float(c["v"])] for c in cs]
            time.sleep(1.6)
        print(n, round(v), len(data["coins"][n]["1m"]), len(data["coins"][n]["5m"]), flush=True)
    json.dump(data, open(out, "w"))


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def fills(cs, ms, d, side, horizons):
    """約定ごとに (時刻, {N 分後: 手数料込みの損益}, その足の出来高 USD)"""
    ts = [c[0] for c in cs]
    out = []
    for k in range(1, len(cs) - 1):       # 最後の足は確定していないかもしれないので使わない
        t, o, h, l, c, v = cs[k]
        if cs[k - 1][0] != t - ms:
            continue
        lim = cs[k - 1][4] * (1 - side * d)
        if (side > 0 and l > lim) or (side < 0 and h < lim):
            continue
        res = {}
        for n in horizons:
            j = bisect.bisect_right(ts, t + n * 60000) - 1
            if n and (j >= len(cs) - 1 or cs[j][0] < t + n * 60000 - 5 * ms):
                continue                   # 先の足がまだ無い
            res[n] = side * (cs[j][4] / lim - 1) - FEE
        out.append((t, res, v * lim))
    return out


def cmd_study(path):
    data = json.load(open(path))
    coins = data["coins"]
    tiers = (("出来高 $2,000 万以上", 2e7, 1e18), ("$100 万〜$2,000 万", 1e6, 2e7), ("$100 万未満", 0, 1e6))
    for iv, ms, hz in (("1m", 60000, (0, 5, 15, 60)), ("5m", 300000, (0, 15, 60, 240))):
        span = [(c[iv][-1][0] - c[iv][0][0]) / 86400000 for c in coins.values() if c[iv]]
        btc = coins["BTC"][iv]
        print(f"\n# {iv} 足  銘柄 {len(span)}  期間 中央値 {statistics.median(span):.1f} 日  BTC {btc[0][4]:.0f} -> {btc[-1][4]:.0f} ({(btc[-1][4] / btc[0][4] - 1) * 100:+.1f}%)")
        bidx = {c[0]: c for c in btc}
        for side, sname in ((1, "買い (下ヒゲ)"), (-1, "売り (上ヒゲ)")):
            print(f"\n## {sname}")
            print("| 離れ d | 銘柄の層 | 約定 | 銘柄・日あたり | BTC も動いた割合 | 一番多い 1 時間の割合 | " + " | ".join(
                f"{'同じ足の終値' if n == 0 else str(n) + ' 分後'} 平均 / 中央値 / 勝率" for n in hz) + " |")
            print("|" + "---|" * (6 + len(hz)))
            for d in DS:
                for tname, lo, hi in tiers + (("全部", 0, 1e18),):
                    fs, days, mkt = [], 0.0, 0
                    for name, c in coins.items():
                        if not (lo <= c["vol"] < hi) or len(c[iv]) < 3:
                            continue
                        days += (c[iv][-1][0] - c[iv][0][0]) / 86400000
                        for t, res, usd in fills(c[iv], ms, d, side, hz):
                            fs.append((t, res))
                            b, bp = bidx.get(t), bidx.get(t - ms)
                            if b and bp and name != "BTC" and (1 - b[3] / bp[4] if side > 0 else b[2] / bp[4] - 1) >= d / 4:
                                mkt += 1
                    if not fs:
                        continue
                    hour = collections.Counter(t // 3600000 for t, _ in fs).most_common(1)[0][1]
                    cols = []
                    for n in hz:
                        r = [res[n] for _, res in fs if n in res]
                        cols.append(f"{statistics.mean(r) * 100:+.2f}% / {statistics.median(r) * 100:+.2f}% / {sum(x > 0 for x in r) / len(r) * 100:.0f}%" if r else "-")
                    print(f"| {d * 100:.1f}% | {tname} | {len(fs)} | {len(fs) / days:.2f} | {mkt / len(fs) * 100:.0f}% | {hour / len(fs) * 100:.0f}% | " + " | ".join(cols) + " |")


def main():
    if sys.argv[1] == "fetch":
        mv = float(sys.argv[sys.argv.index("--min-vol") + 1]) if "--min-vol" in sys.argv else 2e5
        cmd_fetch(sys.argv[2], mv)
    else:
        cmd_study(sys.argv[2])


if __name__ == "__main__":
    main()
