"""Binance の値動きに、新興の無期限先物 DEX (GRVT・Aster・Extended・Lighter) の気配が遅れて付いてくるかを測る。
標準ライブラリだけ・鍵不要・読むだけ。

  python3 -I newdex_lag.py sample <出力.jsonl> [--minutes 60]     # 最良気配 (bid/ask) を約 1 秒ごとに記録
  python3 -I newdex_lag.py study <入力.jsonl>...
  python3 -I newdex_lag.py candles <ref.json> <newdex_wick.py の venue json>...   # 1 分足での当たり付け

study の中身:
  1. 合図 = Binance の BTC (または同じ銘柄) の仲値が直近 W 秒で x% 以上動いた瞬間。
  2. その瞬間に DEX の気配がまだ動いていなければ「遅れ」。合図の向きに DEX の ask で買い (bid で売り)、N 秒後に bid で売る (ask で買い戻す)。
     手数料は引かない。気配は自分の PC に届いた時刻で並べる (往復 0.2〜0.3 秒の遅れを含む = 実際に注文できる速さに近い)。
"""
import bisect, json, statistics, sys, threading, time, urllib.request

UA = {"User-Agent": "research-script", "content-type": "application/json"}
COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "HYPE", "SUI", "ADA", "LINK", "ENA", "ZEC", "AAVE"]
GV = "https://market-data.grvt.io/full/v1/"
LT = "https://mainnet.zklighter.elliot.ai/api/v1/"


def get(url, body=None, timeout=4):
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def cmd_sample(out, minutes):
    lock, f, stop = threading.Lock(), open(out, "a"), time.time() + minutes * 60

    def put(venue, coin, bid, ask):
        if bid and ask:
            with lock:
                f.write(json.dumps([round(time.time(), 3), venue, coin, float(bid), float(ask)]) + "\n")

    def loop(fn, every):
        while time.time() < stop:
            t = time.time()
            try:
                fn()
            except Exception:  # noqa: BLE001  取れない回は飛ばす
                pass
            time.sleep(max(0.05, every - (time.time() - t)))

    def binance():
        want = {c + "USDT": c for c in COINS}
        for x in get("https://fapi.binance.com/fapi/v1/ticker/bookTicker"):
            if x["symbol"] in want:
                put("binance", want[x["symbol"]], x["bidPrice"], x["askPrice"])

    def aster():
        want = {c + "USDT": c for c in COINS}
        for x in get("https://fapi.asterdex.com/fapi/v1/ticker/bookTicker"):
            if x["symbol"] in want:
                put("aster", want[x["symbol"]], x["bidPrice"], x["askPrice"])

    def extended():
        want = {c + "-USD": c for c in COINS}
        for x in get("https://api.starknet.extended.exchange/api/v1/info/markets")["data"]:
            if x["name"] in want:
                put("extended", want[x["name"]], x["marketStats"]["bidPrice"], x["marketStats"]["askPrice"])

    def grvt(coin):
        def fn():
            r = get(GV + "mini", {"instrument": coin + "_USDT_Perp"})["result"]
            put("grvt", coin, r["best_bid_price"], r["best_ask_price"])
        return fn

    def lighter(coin, mid):
        def fn():
            r = get(LT + f"orderBookOrders?market_id={mid}&limit=1")
            put("lighter", coin, r["bids"][0]["price"], r["asks"][0]["price"])
        return fn

    jobs = [(binance, 1.0), (aster, 1.0), (extended, 2.0)] + [(grvt(c), 1.0) for c in COINS]
    ids = {x["symbol"]: x["market_id"] for x in get(LT + "orderBookDetails", timeout=30)["order_book_details"] if x["status"] == "active"}
    jobs += [(lighter(c, ids[c]), 1.5) for c in COINS[:8] if c in ids]
    ths = [threading.Thread(target=loop, args=j, daemon=True) for j in jobs]
    for t in ths:
        t.start()
    while time.time() < stop:
        time.sleep(5)
        with lock:
            f.flush()


def load(paths):
    """{(venue, coin): (時刻の列, bid の列, ask の列)}"""
    d = {}
    for line in (x for p in paths for x in open(p)):
        try:
            t, v, c, b, a = json.loads(line)
        except ValueError:
            continue
        if a < b or b <= 0:
            continue
        d.setdefault((v, c), ([], [], []))
        for arr, x in zip(d[(v, c)], (t, b, a)):
            arr.append(x)
    return d


def at(s, t, max_age=5.0):
    """時刻 t に手元で見えていた最後の気配 (bid, ask)。古すぎれば None"""
    i = bisect.bisect_right(s[0], t) - 1
    if i < 0 or t - s[0][i] > max_age:
        return None
    return s[1][i], s[2][i]


def signals(s, window, x, gap=30.0):
    """仲値が window 秒で x 以上動いた瞬間 [(時刻, 向き)]。同じ向きの連発は gap 秒あける"""
    out, last = [], 0.0
    ts = s[0]
    for i in range(len(ts)):
        j = bisect.bisect_left(ts, ts[i] - window)
        if j >= i or ts[i] - ts[j] > window * 1.5 or ts[i] - last < gap:
            continue
        r = (s[1][i] + s[2][i]) / (s[1][j] + s[2][j]) - 1
        if abs(r) >= x:
            out.append((ts[i], 1 if r > 0 else -1, ts[j]))
            last = ts[i]
    return out


def cmd_study(paths):
    d = load(paths)
    venues = sorted({v for v, _ in d if v != "binance"})
    t0, t1 = min(s[0][0] for s in d.values()), max(s[0][-1] for s in d.values())
    btc = d[("binance", "BTC")]
    mids = [(b + a) / 2 for b, a in zip(btc[1], btc[2])]
    print(f"# 記録 {(t1 - t0) / 60:.0f} 分  Binance BTC {mids[0]:.0f} -> {mids[-1]:.0f}  幅 {(max(mids) / min(mids) - 1) * 100:.2f}%")
    print("\n## 気配の細かさと幅 (更新 = bid か ask が前の記録から変わった割合)")
    print("| 場 | 銘柄 | 記録の間隔 中央値 | 幅 (ask−bid) 中央値 | 更新の割合 |")
    print("|---|---|---|---|---|")
    for (v, c), s in sorted(d.items()):
        if c not in ("BTC", "DOGE", "SOL", "XRP"):
            continue
        gaps = [s[0][i] - s[0][i - 1] for i in range(1, len(s[0]))]
        chg = sum(1 for i in range(1, len(s[0])) if (s[1][i], s[2][i]) != (s[1][i - 1], s[2][i - 1])) / max(1, len(gaps))
        sp = statistics.median([(a - b) / b for b, a in zip(s[1], s[2])])
        print(f"| {v} | {c} | {statistics.median(gaps):.2f} 秒 | {sp * 100:.3f}% | {chg * 100:.0f}% |")

    for lead_name in ("BTC", "同じ銘柄"):
        for window, x in ((2, 0.0005), (2, 0.001), (5, 0.002), (10, 0.003)):
            print(f"\n## 合図: Binance の {lead_name} が {window} 秒で {x * 100:.2f}% 以上")
            print("| 場 | 合図 × 銘柄 | 合図の時点で DEX がすでに動いていた分 / Binance の同じ銘柄の動き (中央値) | "
                  + " | ".join(f"{n} 秒後 平均 / 中央値 / 勝率" for n in (2, 5, 15, 60)) + " | 参考: 仲値どうし 5 秒後 平均 |")
            print("|" + "---|" * 8)
            for v in venues:
                res, done, bmove, midres, n = {k: [] for k in (2, 5, 15, 60)}, [], [], [], 0
                for c in COINS:
                    if (v, c) not in d or ("binance", c) not in d or (lead_name == "BTC" and c == "BTC"):
                        continue
                    s, b = d[(v, c)], d[("binance", c)]
                    for t, side, tj in signals(btc if lead_name == "BTC" else b, window, x):
                        q0, qj, bq0, bqj = at(s, t), at(s, tj), at(b, t), at(b, tj)
                        if not (q0 and qj and bq0 and bqj):
                            continue
                        n += 1
                        done.append(side * ((q0[0] + q0[1]) / (qj[0] + qj[1]) - 1))
                        bmove.append(side * ((bq0[0] + bq0[1]) / (bqj[0] + bqj[1]) - 1))
                        entry = q0[1] if side > 0 else q0[0]
                        for k in res:
                            q = at(s, t + k)
                            if q:
                                res[k].append(side * ((q[0] if side > 0 else q[1]) / entry - 1))
                        q = at(s, t + 5)
                        if q:
                            midres.append(side * ((q[0] + q[1]) / (q0[0] + q0[1]) - 1))
                if n < 5:
                    continue
                cols = [f"{statistics.mean(r) * 100:+.3f}% / {statistics.median(r) * 100:+.3f}% / {sum(z > 0 for z in r) / len(r) * 100:.0f}%" if r else "-" for r in res.values()]
                print(f"| {v} | {n} | {statistics.median(done) * 100:+.3f}% / {statistics.median(bmove) * 100:+.3f}% | " + " | ".join(cols)
                      + f" | {statistics.mean(midres) * 100:+.3f}% |")


def cmd_candles(refpath, paths):
    """1 分足: Binance の BTC が 1 分で x% 以上動いた次の 1 分・5 分に、DEX のアルトと Binance の同じアルトがどう動いたか"""
    ref = {b: {c[0]: c for c in cs} for b, cs in json.load(open(refpath)).items()}
    btc = ref["BTC"]
    for p in paths:
        d = json.load(open(p))
        print(f"\n# {d['venue']} (合図の足に DEX で約定があったものだけ。入るのは合図の足の DEX の終値 = 最後の約定値)")
        print("| BTC の 1 分の動き | 合図 × 銘柄 | 合図の足: DEX / Binance 同じ銘柄 (平均) | 次の 1 分: DEX / Binance | 次の 5 分: DEX / Binance | 次の 1 分 DEX 勝率 |")
        print("|" + "---|" * 6)
        for x in (0.003, 0.005, 0.01):
            rows = []
            for n, c in d["coins"].items():
                r = ref.get(c["base"])
                if not r or c["base"] in ("BTC",):
                    continue
                cs = {k[0]: k for k in c["1m"]}
                for t, b in btc.items():
                    bp = btc.get(t - 60000)
                    if not bp or abs(b[4] / bp[4] - 1) < x:
                        continue
                    side = 1 if b[4] > bp[4] else -1
                    v0, vp, v1, v5 = cs.get(t), cs.get(t - 60000), cs.get(t + 60000), cs.get(t + 300000)
                    r0, rp, r1, r5 = r.get(t), r.get(t - 60000), r.get(t + 60000), r.get(t + 300000)
                    if not all((v0, vp, v1, v5, r0, rp, r1, r5)) or v0[5] <= 0:
                        continue
                    rows.append((side * (v0[4] / vp[4] - 1), side * (r0[4] / rp[4] - 1), side * (v1[4] / v0[4] - 1), side * (r1[4] / r0[4] - 1),
                                 side * (v5[4] / v0[4] - 1), side * (r5[4] / r0[4] - 1)))
            if not rows:
                continue
            m = [statistics.mean(z[i] for z in rows) * 100 for i in range(6)]
            print(f"| {x * 100:.1f}% 以上 | {len(rows)} | {m[0]:+.3f}% / {m[1]:+.3f}% | {m[2]:+.3f}% / {m[3]:+.3f}% | {m[4]:+.3f}% / {m[5]:+.3f}% | "
                  f"{sum(z[2] > 0 for z in rows) / len(rows) * 100:.0f}% |")


def main():
    if sys.argv[1] == "sample":
        cmd_sample(sys.argv[2], float(sys.argv[sys.argv.index("--minutes") + 1]) if "--minutes" in sys.argv else 60)
    elif sys.argv[1] == "study":
        cmd_study(sys.argv[2:])
    else:
        cmd_candles(sys.argv[2], sys.argv[3:])


if __name__ == "__main__":
    main()
