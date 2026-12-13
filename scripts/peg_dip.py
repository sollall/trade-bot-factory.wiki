"""1:1 のはずの組 (ステーブル同士・包みと元) の Binance 現物の板に、深い買い指値を置きっぱなしにしていたら
何回・何ドル刺さり、その後どうなったかの事象調査。標準ライブラリだけ・鍵不要・読むだけ。

  python3 -I peg_dip.py fetch <出力.json>
  python3 -I peg_dip.py study <入力.json>

決め方 (先読みなし):
  基準 ref[i]   = 手前 24 本の 1 時間足の終値の中央値
  置く条件      = ref[i] が手前 30 日の終値の中央値から ±0.5% 以内 (もう崩れている組には置かない)
  指値 L        = ref[i] × (1 − d)、d = 1・2・3・5・10%
  約定          = その 1 時間の安値 < L なら L で買えたとする
  刺さった量    = その 1 時間と次の 1 時間の 1 分足で、高値 < L の足の代金の合計 (足まるごと L より下 = 控えめな下限) と、
                  安値 < L の足の代金の合計 (上限)。約定 1 件ごとの記録が取れれば「値段 < L の約定の代金」も出す
  出口          = 約定の足から +1h・+6h・+24h・+7 日の 1 時間足の終値で売ったとする。手数料は往復 0.2% を引く
  休み          = 約定したら 7 日は置かない (同じ事故を何度も数えない)
"""
import json, statistics, sys, time, urllib.parse, urllib.request

HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]
H = 3600000
STABLES = ["USDCUSDT", "TUSDUSDT", "BUSDUSDT", "DAIUSDT", "SUSDUSDT", "USDPUSDT", "PAXUSDT", "USDSBUSDT", "USTUSDT",
           "FDUSDUSDT", "XUSDUSDT", "USD1USDT", "BFUSDUSDT", "USDEUSDT", "RLUSDUSDT", "USDSUSDT"]
WRAPS = ["WBTCBTC", "BTCBBTC", "BETHETH", "WBETHETH", "BNSOLSOL"]
DEPTHS = [0.01, 0.02, 0.03, 0.05, 0.10]
HORIZ = [1, 6, 24, 168]
FEE = 0.002
COOLDOWN = 168


def get(path, **q):
    err = None
    for i in range(5):
        for host in HOSTS:
            try:
                url = host + path + "?" + urllib.parse.urlencode(q)
                return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=40))
            except Exception as e:  # noqa: BLE001
                err = e
        time.sleep(2 + 5 * i)
    raise RuntimeError(err)


def klines(sym, interval, start, end):
    step = {"1h": H, "1m": 60000}[interval]
    out = []
    while start < end:
        rows = get("/api/v3/klines", symbol=sym, interval=interval, startTime=start, endTime=end - 1, limit=1000)
        if not rows:
            break
        out += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in rows]  # t o h l c 代金
        start = rows[-1][0] + step
        time.sleep(0.15)
    return out


def trades_below(sym, start, end, limit_px, max_pages=400):
    """値段 < limit_px の約定の代金の合計。取れなければ None"""
    total, n, pages, frm = 0.0, 0, 0, None
    while pages < max_pages:
        q = dict(symbol=sym, limit=1000)
        if frm is None:
            q.update(startTime=start, endTime=min(end, start + H) - 1)
        else:
            q.update(fromId=frm)
        try:
            rows = get("/api/v3/aggTrades", **q)
        except RuntimeError:
            return None
        if not rows:
            if frm is None and start + H < end:
                start += H
                continue
            break
        pages += 1
        done = False
        for r in rows:
            if r["T"] >= end:
                done = True
                break
            n += 1
            if float(r["p"]) < limit_px:
                total += float(r["p"]) * float(r["q"])
        if done:
            break
        frm = rows[-1]["a"] + 1
        time.sleep(0.1)
    return {"quote": total, "trades": n, "capped": pages >= max_pages} if n else None


def find_fills(bars):
    """足の列から、深さごとの約定を返す"""
    closes = [b[4] for b in bars]
    fills = []
    busy = {d: -1 for d in DEPTHS}
    for i in range(24 * 30, len(bars)):
        ref = statistics.median(closes[i - 24:i])
        base = statistics.median(closes[i - 24 * 30:i])
        if abs(ref / base - 1) > 0.005:
            continue
        for d in DEPTHS:
            if i <= busy[d]:
                continue
            L = ref * (1 - d)
            if bars[i][3] < L:
                busy[d] = i + COOLDOWN
                f = {"i": i, "t": bars[i][0], "d": d, "ref": ref, "L": L, "low": bars[i][3]}
                for h in HORIZ:
                    f[f"r{h}"] = closes[i + h] / L - 1 - FEE if i + h < len(bars) else None
                after = bars[i:i + 169]
                f["worst7d"] = min(b[3] for b in after) / L - 1
                rec = next((k for k, b in enumerate(after) if k > 0 and b[4] >= ref * 0.99), None)
                f["recover_h"] = rec
                fills.append(f)
    return fills


def cmd_fetch(out):
    now = int(time.time() * 1000) // H * H
    data = {"fetched": now, "symbols": {}}
    for sym in STABLES + WRAPS:
        try:
            bars = klines(sym, "1h", 0, now)
        except RuntimeError as e:
            print(sym, "取れない", e)
            continue
        fills = find_fills(bars)
        for f in fills:
            m = klines(sym, "1m", f["t"], f["t"] + 2 * H)
            f["vol_lo"] = sum(b[5] for b in m if b[2] < f["L"])
            f["vol_hi"] = sum(b[5] for b in m if b[3] < f["L"])
            f["min_1m"] = min((b[3] for b in m), default=None)
            f["agg"] = trades_below(sym, f["t"], f["t"] + 2 * H, f["L"])
        data["symbols"][sym] = {"first": bars[0][0] if bars else None, "last": bars[-1][0] if bars else None, "bars": len(bars), "fills": fills}
        print(sym, len(bars), "本", len(fills), "約定", flush=True)
    json.dump(data, open(out, "w"))


def day(t):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t / 1000))


def pct(x):
    return "   —  " if x is None else f"{x * 100:+6.1f}%"


def summarize(name, fills):
    print(f"\n## {name}")
    print("深さ | 約定 | +1h 平均/中央値/負け | +24h 平均/中央値/負け | +7d 平均/中央値/負け | 7 日の最悪 | 代金の下限の中央値")
    for d in DEPTHS:
        fs = [f for f in fills if f["d"] == d]
        if not fs:
            continue
        cells = []
        for h in (1, 24, 168):
            v = [f[f"r{h}"] for f in fs if f[f"r{h}"] is not None]
            cells.append(f"{pct(statistics.mean(v))}/{pct(statistics.median(v))}/{sum(x < 0 for x in v)}" if v else "—")
        worst = min(f["worst7d"] for f in fs)
        vol = statistics.median(f["vol_lo"] for f in fs)
        print(f"{d * 100:4.0f}% | {len(fs):3d} | " + " | ".join(cells) + f" | {pct(worst)} | {vol:,.0f}")


def cmd_study(path):
    data = json.load(open(path))
    print("取得:", day(data["fetched"]), "UTC")
    allf = []
    for sym, s in data["symbols"].items():
        print(f"\n# {sym}  {day(s['first'])[:10]} 〜 {day(s['last'])[:10]}  ({s['bars']} 本)")
        for f in s["fills"]:
            f["sym"] = sym
            allf.append(f)
            agg = f.get("agg")
            a = "—" if not agg else f"{agg['quote']:,.0f}" + ("+" if agg["capped"] else "")
            print(f"  {day(f['t'])} 深さ{f['d'] * 100:3.0f}% 指値{f['L']:.5f} 安値{f['low']:.5f} "
                  f"+1h{pct(f['r1'])} +6h{pct(f['r6'])} +24h{pct(f['r24'])} +7d{pct(f['r168'])} 最悪{pct(f['worst7d'])} "
                  f"戻り{f['recover_h']}h 代金 下限{f['vol_lo']:,.0f} 上限{f['vol_hi']:,.0f} 約定記録{a}")
    summarize("全部", allf)
    summarize("ステーブル", [f for f in allf if f["sym"] in STABLES])
    summarize("ステーブル (UST を除く)", [f for f in allf if f["sym"] in STABLES and f["sym"] != "USTUSDT"])
    summarize("包み", [f for f in allf if f["sym"] in WRAPS])
    summarize("2024 年以降", [f for f in allf if f["t"] >= 1704067200000])


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "fetch":
        cmd_fetch(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "study":
        cmd_study(sys.argv[2])
    else:
        print(__doc__)
