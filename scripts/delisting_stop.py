"""Binance 上場廃止の告知後に perp を売る、を「損切りつき」で測り直す (公開 API だけ、鍵不要、読み取りだけ)。

- 銘柄一覧・告知時刻・強制決済の時刻は delisting_short.py の announcements() をそのまま使う。
- 売り = 告知を含む 1 時間足の終値。その後の足の高値が 売値×(1+損切り幅) に触れたら買い戻し
  (足の始値がすでに超えていたら始値)。損切りの約定には STOP_SLIP の滑りを足す。
  触れなければ既存と同じ出口 (Binance = 強制決済の 1 時間前に始まる足の終値、
  Bybit = 現物の停止日 03:00 UTC の直前の足、先に消えたら最後の足)。
- 損切り幅は 10/20/30/50/100% の決め打ち。探さない。
- 判定は 1 時間足と 1 分足の両方 (1 分足が返らない銘柄は数えて、1 時間足で代用)。
- 資金調達率は売り側から見た合計 (持っていた間だけ)。手数料と滑りで往復 COST、BTC ヘッジに HEDGE_COST。
- 分母は「告知を含む 1 時間足に出来高のある perp があった銘柄」全部。後から分かる条件では絞らない。

使い方: python3 delisting_stop.py [出力.json]   (取得物は /tmp/delisting_stop_cache/ に置く)
"""
import datetime as dt
import hashlib
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import delisting_short as ds  # noqa: E402

H, M = 3600_000, 60_000
COST = 0.002        # 往復の手数料+通常の出入りの滑り (既存と同じ)
STOP_SLIP = 0.02    # 損切りの約定の滑り (保守的に 2%。板は測っていない)
HEDGE_COST = 0.001  # BTC perp を買って売る往復
STOPS = [0.10, 0.20, 0.30, 0.50, 1.00, None]  # None = 損切りなし (既存の再現)
MAIN_FROM = ds.ms("2024-12-18 00:00")
CACHE = "/tmp/delisting_stop_cache"
os.makedirs(CACHE, exist_ok=True)
NOW = int(time.time() * 1000)


def cached(key, fn):
    p = os.path.join(CACHE, hashlib.sha1(key.encode()).hexdigest()[:16] + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    json.dump(v, open(p, "w"))
    return v


def bn_bars(sym, iv, a, b):
    """Binance perp の足 [t,o,h,l,c,quoteVol]、始値時刻 a..b (b は含まない)。"""
    def f():
        out, cur = [], a
        while cur < b:
            k = ds.get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval={iv}&startTime={cur}&endTime={b - 1}&limit=1500")
            time.sleep(0.35)
            if not isinstance(k, list) or not k:
                break
            out += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in k]
            if len(k) < 1500:
                break
            cur = k[-1][0] + 1
        return out
    return cached(f"bn|{sym}|{iv}|{a}|{b}", f)


def bn_funding(sym, a, b):
    def f():
        r = ds.get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={a}&endTime={b}&limit=1000")
        time.sleep(0.35)
        return [[x["fundingTime"], float(x["fundingRate"])] for x in r] if isinstance(r, list) else None
    return cached(f"bnf|{sym}|{a}|{b}", f)


def by_bars(base, iv, a, b):
    """Bybit linear の足 [t,o,h,l,c,turnover]、始値時刻 a..b (b は含まない)。"""
    def f():
        out, end = {}, b - 1
        for _ in range(60):
            d = ds.get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={base}USDT&interval={iv}&start={a}&end={end}&limit=1000")
            time.sleep(0.15)
            rows = ((d or {}).get("result") or {}).get("list") or []
            if not rows:
                break
            for r in rows:
                out[int(r[0])] = [int(r[0])] + [float(x) for x in r[1:5]] + [float(r[6])]
            end = int(rows[-1][0]) - 1
            if end <= a or len(rows) < 1000:
                break
        return [out[k] for k in sorted(out)]
    return cached(f"by|{base}|{iv}|{a}|{b}", f)


def by_funding(base, a, b):
    def f():
        out, end = {}, b
        for _ in range(20):
            d = ds.get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={base}USDT&startTime={a}&endTime={end}&limit=200")
            time.sleep(0.15)
            rows = ((d or {}).get("result") or {}).get("list") or []
            for r in rows:
                out[int(r["fundingRateTimestamp"])] = float(r["fundingRate"])
            if len(rows) < 200:
                break
            end = int(rows[-1]["fundingRateTimestamp"]) - 1
        return [[k, out[k]] for k in sorted(out)]
    return cached(f"byf|{base}|{a}|{b}", f)


def btc_at(t):
    """時刻 t の BTC perp (Binance) の値 = t を含む 1 分足の始値。"""
    t = t // M * M

    def f():
        k = ds.get(f"https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1m&startTime={t}&limit=1")
        time.sleep(0.1)
        return k[0][1] if isinstance(k, list) and k and k[0][0] == t else None
    v = cached(f"btc|{t}", f)
    return float(v) if v else None


def simulate(p0, t_in, bars, step, t_out, p_out, stop):
    """bars (始値時刻 >= t_in) を順に見て損切り。返り値 (出口の値, 出口の時刻, 損切りに掛かったか)。"""
    if stop is not None:
        lvl = p0 * (1 + stop)
        for b in bars:
            if b[0] < t_in or b[0] >= t_out:
                continue
            if b[1] >= lvl:   # 始値がすでに超えている → 始値で
                return b[1] * (1 + STOP_SLIP), b[0], True
            if b[2] >= lvl:   # 足の中で触れた → 損切りの値で
                return lvl * (1 + STOP_SLIP), b[0] + step, True
    return p_out, t_out, False


def trade(p0, t_in, bars, step, t_out, p_out, funding, stop):
    px, tx, hit = simulate(p0, t_in, bars, step, t_out, p_out, stop)
    f = sum(r for ft, r in (funding or []) if t_in <= ft <= tx)
    ret = px / p0 - 1
    b0, b1 = btc_at(t_in), btc_at(min(tx, NOW - 5 * M))
    btc = b1 / b0 - 1 if b0 and b1 else None
    pnl = -ret + f - COST
    return {"ret": ret, "funding": f, "hit": hit, "exit_t": tx, "pnl": pnl,
            "pnl_vs_btc": pnl + btc - HEDGE_COST if btc is not None else None,
            "hours": (tx - t_in) / H}


def collect():
    anns = cached("anns-v1", ds.announcements)
    rows, notes = [], []
    for a in anns:
        t0 = a["t"] // H * H
        t_in = t0 + H
        delist_ms = ds.ms(a["delist"] + " 03:00")
        if delist_ms > NOW:
            notes.append(f"停止日がまだ先なので除外: {a['title']}")
            continue
        for s in a["syms"]:
            base = {"sym": s, "ann": a["t"], "year": dt.datetime.fromtimestamp(a["t"] / 1000, dt.timezone.utc).year,
                    "main": a["t"] >= MAIN_FROM, "delist": a["delist"]}
            # --- Binance ---
            sym = s + "USDT"
            se = ds.ms(a["settle"]) if a["settle"] and (a["named"] is None or s in a["named"]) else None
            end = se or delist_ms
            h1 = bn_bars(sym, "1h", t0, end)
            if h1 and h1[0][0] == t0:
                if h1[0][5] <= 0:
                    notes.append(f"Binance {s}: 告知の足の出来高 0 → perp なし扱い")
                elif se is None:
                    last = [b for b in h1 if b[5] > 0][-1]
                    notes.append(f"Binance {s}: 告知時に perp の足はあるが本文に強制決済の時刻なし (出来高のある最後の足 "
                                 f"{dt.datetime.fromtimestamp(last[0] / 1000, dt.timezone.utc):%Y-%m-%d %H:%M})")
                    base["bn_nosettle"] = True
                if h1[0][5] > 0:
                    live = [b for b in h1 if b[5] > 0]
                    t_out = se if se else live[-1][0] + H
                    lastbar = [b for b in h1 if b[0] < t_out][-1]
                    p0, p_out = h1[0][4], lastbar[4]
                    m1 = bn_bars(sym, "1m", t_in, t_out)
                    ok1m = len(m1) >= 0.95 * (t_out - t_in) / M
                    fund = bn_funding(sym, t_in, t_out)
                    rec = {"p0": p0, "have_1m": ok1m, "n_1m": len(m1), "settle_known": se is not None,
                           "max_up": max(b[2] for b in h1[1:]) / p0 - 1 if len(h1) > 1 else 0.0}
                    for st in STOPS:
                        k = "none" if st is None else str(int(st * 100))
                        rec["1h_" + k] = trade(p0, t_in, h1, H, t_out, p_out, fund, st)
                        rec["1m_" + k] = trade(p0, t_in, m1, M, t_out, p_out, fund, st) if ok1m else rec["1h_" + k]
                    base["bn"] = rec
            # --- Bybit ---
            h1 = by_bars(s, 60, t0, delist_ms)
            if h1 and h1[0][0] == t0 and len(h1) > 1:
                t_out = h1[-1][0] + H
                p0, p_out = h1[0][4], h1[-1][4]
                m1 = by_bars(s, 1, t_in, t_out)
                ok1m = len(m1) >= 0.95 * (t_out - t_in) / M
                fund = by_funding(s, t_in, t_out)
                rec = {"p0": p0, "have_1m": ok1m, "n_1m": len(m1), "to_delist": h1[-1][0] >= delist_ms - 2 * H,
                       "vol0": h1[0][5] <= 0, "max_up": max(b[2] for b in h1[1:]) / p0 - 1}
                for st in STOPS:
                    k = "none" if st is None else str(int(st * 100))
                    rec["1h_" + k] = trade(p0, t_in, h1, H, t_out, p_out, fund, st)
                    rec["1m_" + k] = trade(p0, t_in, m1, M, t_out, p_out, fund, st) if ok1m else rec["1h_" + k]
                base["by"] = rec
            rows.append(base)
            print(s, "bn" in base, "by" in base, file=sys.stderr)
    return anns, rows, notes


def stats(trs, base_trs, key):
    """trs = その損切り幅の取引、base_trs = 同じ銘柄の損切りなし。key = pnl / pnl_vs_btc。"""
    v = [t[key] for t in trs if t[key] is not None]
    if not v:
        return {"n": 0}
    sv = sorted(v)
    return {"n": len(v), "mean": statistics.mean(v), "median": statistics.median(v),
            "wins": sum(x > 0 for x in v), "worst": min(v),
            "stopped": sum(t["hit"] for t in trs),
            "stopped_but_fell": sum(t["hit"] and b["ret"] < 0 for t, b in zip(trs, base_trs)),
            "mean_ex_top3": statistics.mean(sv[:-3]) if len(sv) > 3 else None}


def per_ann(rows, venue, k, key):
    g = {}
    for r in rows:
        if venue in r and r[venue][k][key] is not None:
            g.setdefault(r["ann"], []).append(r[venue][k][key])
    seq = [(a, statistics.mean(v), len(v)) for a, v in sorted(g.items())]
    cum = peak = dd = 0.0
    for _, p, _ in seq:
        cum += p
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    return {"n_ann": len(seq), "total": cum, "max_drawdown": dd, "wins": sum(p > 0 for _, p, _ in seq),
            "seq": [[dt.datetime.fromtimestamp(a / 1000, dt.timezone.utc).strftime("%Y-%m-%d"), round(p, 4), n] for a, p, n in seq]}


def report(rows, label):
    out = {}
    for venue in ("bn", "by"):
        rs = [r for r in rows if venue in r]
        for mode in ("1h", "1m"):
            for st in STOPS:
                k = mode + "_" + ("none" if st is None else str(int(st * 100)))
                trs, base = [r[venue][k] for r in rs], [r[venue][mode + "_none"] for r in rs]
                e = {"raw": stats(trs, base, "pnl"), "vs_btc": stats(trs, base, "pnl_vs_btc"), "by_year": {},
                     "per_ann_raw": per_ann(rs, venue, k, "pnl"), "per_ann_vs_btc": per_ann(rs, venue, k, "pnl_vs_btc")}
                for y in sorted({r["year"] for r in rs}):
                    ty = [r[venue][k] for r in rs if r["year"] == y]
                    by_ = [r[venue][mode + "_none"] for r in rs if r["year"] == y]
                    e["by_year"][y] = {"raw": stats(ty, by_, "pnl"), "vs_btc": stats(ty, by_, "pnl_vs_btc")}
                out[f"{venue}|{k}"] = e
    print(f"\n===== {label} =====")
    for name, e in out.items():
        for kind in ("raw", "vs_btc"):
            s = e[kind]
            if not s["n"]:
                continue
            pa = e["per_ann_" + kind]
            ex = f"{s['mean_ex_top3']:+.3f}" if s["mean_ex_top3"] is not None else "n/a"
            yrs = " ".join(f"{y}:n{v[kind]['n']} avg{v[kind]['mean']:+.3f} med{v[kind]['median']:+.3f}" for y, v in e["by_year"].items() if v[kind]["n"])
            print(f"{name:12s} {kind:6s} n={s['n']:2d} mean={s['mean']:+.3f} med={s['median']:+.3f} win={s['wins']:2d} "
                  f"worst={s['worst']:+.3f} stop={s['stopped']:2d} stop&fell={s['stopped_but_fell']:2d} exTop3={ex} | "
                  f"ann n={pa['n_ann']} win={pa['wins']} total={pa['total']:+.3f} maxDD={pa['max_drawdown']:.3f} | {yrs}")
    return out


def main():
    anns, rows, notes = collect()
    main_rows = [r for r in rows if r["main"]]
    res = {"fetched": dt.datetime.now(dt.timezone.utc).isoformat(),
           "params": {"COST": COST, "STOP_SLIP": STOP_SLIP, "HEDGE_COST": HEDGE_COST},
           "notes": notes, "rows": rows,
           "main": report(main_rows, "2024-12-18 以降の告知"),
           "all": report(rows, "参考: 2024-08 以降の全部")}
    for venue in ("bn", "by"):
        rs = [r for r in main_rows if venue in r]
        print(venue, "件数", len(rs), "1 分足なし", [r["sym"] for r in rs if not r[venue]["have_1m"]])
    print("\n".join(notes))
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/delisting_stop.json", "w"), indent=1)


if __name__ == "__main__":
    main()
