"""新興の無期限先物 DEX (Lighter・Aster・Extended・GRVT・Paradex) の板で、直前の終値から d% 離して置いた指値が
ヒゲで約定していたら幾らになったか。hl_wick.py (実測結果 25) と同じ置き方。標準ライブラリだけ・鍵不要・読むだけ。

  python3 -I newdex_wick.py fetch <venue> <出力.json> [--days 7] [--top 30] [--min-vol 200000]
        venue = lighter / aster / extended / grvt / paradex
  python3 -I newdex_wick.py ref <出力.json> <venue の json>...     # 同じ銘柄の Binance 先物の 1 分足 (比べる相手)
  python3 -I newdex_wick.py study <ref.json> <venue の json>...

置き方: 足 t の始まりに、足 t-1 の終値 × (1 - d) に買い指値 (売りは × (1 + d))。足 t の安値 (高値) が届けば指値の値段で約定とみなす。
        足 t-1 に約定が無い (出来高 0・足が無い) ときは置かない。
値付け (手数料は引かない。引けばもっと悪くなる):
  自分の終値  = 同じ足の終値 / 5 分後の足の終値 (その DEX の最後の約定値)
  よその値段  = 同じ分の Binance 先物の終値 × (直前 60 本の「DEX 終値 ÷ Binance 終値」の中央値)。Binance に同じ銘柄があるものだけ
「その DEX だけのヒゲ」= 同じ分の Binance の安値 (高値) が、Binance の 1 本前の終値から d/2 も動いていない約定。
"""
import bisect, json, statistics, sys, time, urllib.request

UA = {"User-Agent": "research-script", "content-type": "application/json"}
MIN = 60000
DS = (0.003, 0.005, 0.01, 0.02, 0.05)


def get(url, body=None, tries=6):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, UA)
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 + 8 * i)
    raise RuntimeError(f"{url[:90]}: {err}")


# ---- 各 DEX: markets() -> [(出来高USD, 銘柄名, 内部ID, Binance で探す名前)]、candles(id, t0, t1) -> [[t,o,h,l,c,出来高USD]]

LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
AS = "https://fapi.asterdex.com/fapi/v1/"
EX = "https://api.starknet.extended.exchange/api/v1/info/"
GV = "https://market-data.grvt.io/full/v1/"
PD = "https://api.prod.paradex.trade/v1/"


def lighter_markets():
    d = get(LT + "orderBookDetails")["order_book_details"]
    return [(float(x["daily_quote_token_volume"]), x["symbol"], x["market_id"], x["symbol"]) for x in d if x["status"] == "active"]


def lighter_candles(mid, t0, t1):
    out, end = {}, t1
    while end > t0:
        c = get(LT + f"candles?market_id={mid}&resolution=1m&start_timestamp={t0}&end_timestamp={end}&count_back=500").get("c") or []
        c = [x for x in c if x["t"] < end]
        if not c:
            break
        for x in c:
            out[x["t"]] = [x["t"], x["o"], x["h"], x["l"], x["c"], x["V"]]
        end = min(x["t"] for x in c)
        time.sleep(0.25)
    return [out[k] for k in sorted(out)]


def aster_markets():
    d = get(AS + "ticker/24hr")
    return [(float(x["quoteVolume"]), x["symbol"], x["symbol"], x["symbol"].replace("USD1", "").replace("USDT", "")) for x in d]


def aster_candles(sym, t0, t1):
    out, s = [], t0
    while s < t1:
        c = get(AS + f"klines?symbol={sym}&interval=1m&startTime={s}&limit=1500")
        if not c:
            break
        out += [[x[0], float(x[1]), float(x[2]), float(x[3]), float(x[4]), float(x[7])] for x in c]
        if len(c) < 1500:
            break
        s = c[-1][0] + MIN
        time.sleep(0.25)
    return out


def extended_markets():
    d = get(EX + "markets")["data"]
    return [(float(x["marketStats"]["dailyVolume"]), x["name"], x["name"], x["name"].split("-")[0]) for x in d if x.get("active")]


def extended_candles(name, t0, t1):
    out, end = {}, t1
    while end > t0:
        c = get(EX + f"candles/{name}/trades?interval=PT1M&limit=2500&endTime={end}").get("data") or []
        c = [x for x in c if x["T"] < end]
        if not c:
            break
        for x in c:
            p = float(x["c"])
            out[x["T"]] = [x["T"], float(x["o"]), float(x["h"]), float(x["l"]), p, float(x["v"]) * p]
        end = min(x["T"] for x in c)
        time.sleep(0.25)
    return [out[k] for k in sorted(out) if k >= t0]


def grvt_markets():
    ins = get(GV + "all_instruments", {"kind": ["PERPETUAL"], "is_active": True})["result"]
    out = []
    for x in ins:
        t = get(GV + "ticker", {"instrument": x["instrument"]}).get("result") or {}
        vol = float(t.get("buy_volume_24h_q") or 0) + float(t.get("sell_volume_24h_q") or 0)
        out.append((vol / 2, x["instrument"], x["instrument"], x["instrument"].split("_")[0]))   # 買い・売りの両側を数えているので半分
        time.sleep(0.1)
    return out


def grvt_candles(ins, t0, t1):
    out, end = {}, t1 * 1000000
    while end > t0 * 1000000:      # cursor は 2 本しか返さないので、end_time をずらして遡る
        r = get(GV + "kline", {"instrument": ins, "interval": "CI_1_M", "type": "TRADE", "limit": 1000,
                               "start_time": str(t0 * 1000000), "end_time": str(end)}).get("result") or []
        new = 0
        for x in r:
            t = int(x["open_time"]) // 1000000
            new += t not in out
            out[t] = [t, float(x["open"]), float(x["high"]), float(x["low"]), float(x["close"]), float(x["volume_q"])]
        if not new:
            break
        end = min(int(x["open_time"]) for x in r)
        time.sleep(0.2)
    return [out[k] for k in sorted(out)]


def paradex_markets():
    d = get(PD + "markets/summary?market=ALL")["results"]
    return [(float(x.get("volume_24h") or 0), x["symbol"], x["symbol"], x["symbol"].split("-")[0]) for x in d if x["symbol"].endswith("-PERP")]


def paradex_candles(sym, t0, t1):
    out, s, step = [], t0, 400 * MIN
    while s < t1:
        c = get(PD + f"markets/klines?symbol={sym}&resolution=1&start_at={s}&end_at={min(t1, s + step)}").get("results") or []
        out += [[x[0], x[1], x[2], x[3], x[4], x[5]] for x in c]   # 出来高は USD
        s += step
        time.sleep(0.15)
    return out


def _bn(sym, t0, t1):
    out, s = [], t0
    while s < t1:
        c = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1m&startTime={s}&limit=1500")
        if not c:
            break
        out += [[x[0], float(x[1]), float(x[2]), float(x[3]), float(x[4]), float(x[7])] for x in c]
        if len(c) < 1500:
            break
        s = c[-1][0] + MIN
        time.sleep(0.2)
    return out


VENUES = {"lighter": (lighter_markets, lighter_candles), "aster": (aster_markets, aster_candles),
          "extended": (extended_markets, extended_candles), "grvt": (grvt_markets, grvt_candles),
          "paradex": (paradex_markets, paradex_candles)}


def opt(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def cmd_fetch(venue, out):
    days, top, min_vol = opt("--days", 7), int(opt("--top", 30)), opt("--min-vol", 2e5)
    markets, candles = VENUES[venue]
    ms = sorted(markets(), reverse=True)
    n_all, n_big = len(ms), sum(m[0] >= min_vol for m in ms)
    ms = [m for m in ms if m[0] >= min_vol][:top]
    now = int(time.time() * 1000) // MIN * MIN
    data = {"venue": venue, "fetched": now, "days": days, "markets_all": n_all, "markets_over_min_vol": n_big, "coins": {}}
    for vol, name, mid, base in ms:
        try:
            cs = candles(mid, now - int(days * 86400000), now)
        except RuntimeError as e:
            print("  skip", name, e, flush=True)
            continue
        data["coins"][name] = {"vol": vol, "base": base, "1m": cs}
        print(venue, name, round(vol), len(cs), flush=True)
        json.dump(data, open(out, "w"))


def cmd_ref(out, paths):
    info = get("https://fapi.binance.com/fapi/v1/exchangeInfo")
    live = {s["symbol"] for s in info["symbols"] if s["status"] == "TRADING" and s["contractType"] == "PERPETUAL"}
    bases, t0, t1 = set(), 1 << 62, 0
    for p in paths:
        d = json.load(open(p))
        t0, t1 = min(t0, d["fetched"] - int(d["days"] * 86400000)), max(t1, d["fetched"])
        bases |= {c["base"] for c in d["coins"].values()}
    data = {}
    for b in sorted(bases):
        sym = b.upper().replace("K", "1000", 1) + "USDT" if b.startswith("k") else b.upper() + "USDT"
        if sym not in live:
            continue
        data[b] = _bn(sym, t0, t1)
        print("binance", sym, len(data[b]), flush=True)
        json.dump(data, open(out, "w"))


def fills(cs, d, side, ref):
    """約定ごとに dict: own0 / own5 / fair (無ければ None) / local (Binance が動いていないか。無ければ None) / usd (その足の出来高)"""
    ts = [c[0] for c in cs]
    out = []
    for k in range(1, len(cs) - 1):
        t, o, h, l, c, v = cs[k]
        pt, pc, pv = cs[k - 1][0], cs[k - 1][4], cs[k - 1][5]
        if pt != t - MIN or pv <= 0 or pc <= 0:
            continue
        lim = pc * (1 - side * d)
        if (side > 0 and l > lim) or (side < 0 and h < lim):
            continue
        f = {"t": t, "usd": v, "own0": side * (c / lim - 1), "own5": None, "fair": None, "local": None, "lim": lim}
        j = bisect.bisect_right(ts, t + 5 * MIN) - 1
        if j < len(cs) - 1 and cs[j][0] >= t:
            f["own5"] = side * (cs[j][4] / lim - 1)
        if ref:
            r, rp = ref.get(t), ref.get(t - MIN)
            if r and rp:
                ratios = [cs[i][4] / ref[cs[i][0]][4] for i in range(max(0, k - 60), k) if cs[i][0] in ref and cs[i][5] > 0]
                if len(ratios) >= 10:
                    f["fair"] = side * (r[4] * statistics.median(ratios) / lim - 1)
                    move = 1 - r[3] / rp[4] if side > 0 else r[2] / rp[4] - 1
                    f["local"] = move < d / 2
        out.append(f)
    return out


def stat(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return "-"
    return f"{statistics.mean(xs) * 100:+.2f}% / {statistics.median(xs) * 100:+.2f}% / {sum(x > 0 for x in xs) / len(xs) * 100:.0f}% ({len(xs)})"


def cmd_study(refpath, paths):
    refs = {b: {c[0]: c for c in cs} for b, cs in json.load(open(refpath)).items()}
    for p in paths:
        d = json.load(open(p))
        coins = {n: c for n, c in d["coins"].items() if len(c["1m"]) >= 3}
        days = sum((c["1m"][-1][0] - c["1m"][0][0]) / 86400000 for c in coins.values())
        bars = sum(len(c["1m"]) for c in coins.values())
        traded = sum(sum(1 for x in c["1m"] if x[5] > 0) for c in coins.values())
        with_ref = sum(1 for c in coins.values() if c["base"] in refs)
        print(f"\n# {d['venue']}  銘柄 {len(coins)} (全 {d['markets_all']}、出来高の下限以上 {d['markets_over_min_vol']})  Binance に相手がある {with_ref}"
              f"  銘柄・日 {days:.0f}  約定のあった分 {traded / max(1, days * 1440) * 100:.0f}%  (足 {bars})")
        print("| 向き | 離れ d | 約定 | 銘柄・日あたり | 同じ足の終値 | 5 分後 | よその値段 | その DEX だけのヒゲ: 数 | 同 よその値段 | 同 足の出来高の中央値 |")
        print("|" + "---|" * 10)
        events = []
        for side, sname in ((1, "買い"), (-1, "売り")):
            for dd in DS:
                fs = []
                for n, c in coins.items():
                    for f in fills(c["1m"], dd, side, refs.get(c["base"])):
                        f["coin"] = n
                        fs.append(f)
                if not fs:
                    continue
                loc = [f for f in fs if f["local"]]
                print(f"| {sname} | {dd * 100:.1f}% | {len(fs)} | {len(fs) / days:.2f} | {stat([f['own0'] for f in fs])} | {stat([f['own5'] for f in fs])} | "
                      f"{stat([f['fair'] for f in fs])} | {len(loc)} | {stat([f['fair'] for f in loc])} | "
                      f"{('$%.0f' % statistics.median([f['usd'] for f in loc])) if loc else '-'} |")
                if dd == 0.01:
                    events += [(f["fair"], sname, f) for f in loc]
        events.sort(key=lambda x: -x[0])
        print("\n  d=1% の「その DEX だけのヒゲ」上位 (よその値段での損益 / 向き / 銘柄 / 時刻 UTC / 足の出来高):")
        for pnl, sname, f in events[:12]:
            print(f"    {pnl * 100:+.2f}% {sname} {f['coin']} {time.strftime('%m-%d %H:%M', time.gmtime(f['t'] / 1000))} ${f['usd']:.0f}")
        by = {}
        for pnl, sname, f in events:
            by[f["coin"]] = by.get(f["coin"], 0) + 1
        print("  銘柄ごとの数:", sorted(by.items(), key=lambda x: -x[1])[:10])


def main():
    cmd = sys.argv[1]
    if cmd == "fetch":
        cmd_fetch(sys.argv[2], sys.argv[3])
    elif cmd == "ref":
        cmd_ref(sys.argv[2], [a for a in sys.argv[3:] if a.endswith(".json")])
    else:
        cmd_study(sys.argv[2], [a for a in sys.argv[3:] if a.endswith(".json")])


if __name__ == "__main__":
    main()
