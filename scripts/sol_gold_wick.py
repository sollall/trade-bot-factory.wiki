"""Solana の PAXG の Orca プールで、ずれを見てから戻す取引をしていたら幾ら取れたか (標準ライブラリだけ・鍵不要・読むだけ)。

  python3 sol_gold_wick.py bars <pool> <bars.json> [--days 30]          # GeckoTerminal の 1 分足 (プールのトークン建て)
  python3 sol_gold_wick.py fetch <pool> <bars.json> <swaps.jsonl> [--d 0.003]
        # 1 分足で基準から d 以上ずれた分を探し、その 2 分前〜12 分後の取引だけ読む (途中から再開できる)
  python3 sol_gold_wick.py study <bars.json> <swaps.jsonl> --usd <B 1 枚の USD> --dec-b <B の桁> [--size 1000]

公開 RPC の事情 (2026-12-15 に確認):
  api.mainnet-beta.solana.com  署名の一覧は 30 日前まで読める。getTransaction は古いものも読めるが、毎秒 1 件以下 (429 が出る)
  solana-rpc.publicnode.com    getTransaction が並列で毎秒 30 件ほど読めるが、約 1 日より前の取引は null
  → 全部の取引は読めないので、1 分足でずれた分だけを読む

読むのは Orca Whirlpool の Traded イベント (tx のログの "Program data:")。1 回の Swap ごとに
前後の値段 (sqrt_price)・入出金・手数料が入っている。値段は「B / A」(生の単位)。

study の考え方 (ずれを見てから、自分で戻しのスワップを送る形):
  基準     直前 30 分の 1 分足の終値の中央値 (自分のプールの値段だけ。外の金の値段は見ない)
  合図     Swap の直後の値段が基準から d 以上ずれた
  自分     合図から delay 秒後に着く。そのときまだ「手数料 + 0.05%」以上ずれていれば、値段を基準 (から手数料ぶん手前) まで戻す量を
           プールで交換する。量の上限は size_usd。プールの厚み L は、ずれを作った Swap の量と値段の動きから逆算 (一定とみなす)
  損益     (1) 基準の値段で評価 (2) 10 分後のプールの値段で、手数料を払って戻したとして評価。どちらもガス代は引いていない
  手元に両方の金トークンを持っている前提 (どちら向きのずれにも応じられる)
"""
import base64, bisect, json, math, os, statistics, sys, time, urllib.request

RPC_SIGS = "https://api.mainnet-beta.solana.com"
RPC_FAST = "https://solana-rpc.publicnode.com"
TRADED = bytes.fromhex("e1ca49af932ba096")
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
UA = {"content-type": "application/json", "user-agent": "research-script"}


def b58(b):
    n = int.from_bytes(b, "big"); s = ""
    while n:
        n, r = divmod(n, 58); s = B58[r] + s
    return "1" * (len(b) - len(b.lstrip(b"\0"))) + s


def post(url, payload, tries=10):
    body = json.dumps(payload).encode()
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, body, UA), timeout=60) as r:
                d = json.load(r)
            if "error" in d and d["error"].get("code") in (429, -32429, -32005):
                raise RuntimeError("rate")
            return d
        except Exception:
            time.sleep(min(30, 1.5 * 2 ** i))
    raise RuntimeError("rpc failed")


def get(url):
    for i in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "research-script"}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(min(60, 3 * 2 ** i))
    raise RuntimeError("get failed")


def decode(tx, pool):
    out = []
    for l in tx["meta"].get("logMessages") or []:
        if not l.startswith("Program data: "):
            continue
        try:
            d = base64.b64decode(l[14:] + "==")
        except Exception:
            continue
        if len(d) < 121 or d[:8] != TRADED or b58(d[8:40]) != pool:
            continue
        q = [int.from_bytes(d[73 + 8 * i:81 + 8 * i], "little") for i in range(6)]
        out.append(dict(a2b=d[40], pre=int.from_bytes(d[41:57], "little"), post=int.from_bytes(d[57:73], "little"),
                        inp=q[0], out=q[1], lp_fee=q[4], proto_fee=q[5]))
    return out


# ---- 1 分足

def bars(pool, path, days):
    start = time.time() - days * 86400
    rows, before = {}, int(time.time()) + 60
    while before > start:
        d = get(f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute"
                f"?aggregate=1&limit=1000&currency=token&before_timestamp={before}")
        lst = d["data"]["attributes"]["ohlcv_list"]
        if not lst: break
        for r in lst: rows[r[0]] = r
        before = min(r[0] for r in lst)
        print("bars", len(rows), time.strftime("%m-%d %H:%M", time.gmtime(before)), file=sys.stderr)
        time.sleep(2.5)
    out = sorted(r for r in rows.values() if r[0] >= start)
    json.dump(out, open(path, "w"))


def load_bars(path):
    b = json.load(open(path))
    return [r[0] for r in b], b


def ref_fn(bars_path):
    """時刻 t の基準 = t より前 30 分の 1 分足の終値の中央値 (t を含む分は使わない)。"""
    bt, b = load_bars(bars_path)
    closes = [r[4] for r in b]

    def ref(t):
        hi = bisect.bisect_left(bt, (t // 60) * 60)
        lo = bisect.bisect_left(bt, (t // 60) * 60 - 1800)
        if hi - lo >= 3: return statistics.median(closes[lo:hi])
        return closes[hi - 1] if hi > 0 else None
    return ref


def windows(bars_path, d):
    bt, b = load_bars(bars_path)
    ref = ref_fn(bars_path)
    w = []
    for r in b:
        rf = ref(r[0])
        if rf and (r[2] / rf - 1 >= d or 1 - r[3] / rf >= d):
            w.append([r[0] - 120, r[0] + 720])
    merged = []
    for s, e in w:
        if merged and s <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], e)
        else: merged.append([s, e])
    return merged


def fetch(pool, bars_path, path, d):
    bt, _ = load_bars(bars_path)
    start = bt[0]
    win = windows(bars_path, d)
    print("windows", len(win), "minutes", sum(e - s for s, e in win) // 60, file=sys.stderr)
    sig_path = path + ".sigs"
    if not os.path.exists(sig_path):
        sigs, before = [], None
        while True:
            p = {"limit": 1000}
            if before: p["before"] = before
            r = post(RPC_SIGS, {"jsonrpc": "2.0", "id": 1, "method": "getSignaturesForAddress", "params": [pool, p]})["result"]
            if not r: break
            sigs += [dict(sig=s["signature"], slot=s["slot"], t=s["blockTime"]) for s in r if s["err"] is None and s.get("blockTime")]
            before = r[-1]["signature"]
            print("sigs", len(sigs), time.strftime("%m-%d %H:%M", time.gmtime(r[-1]["blockTime"] or 0)), file=sys.stderr)
            if (r[-1].get("blockTime") or 0) < start: break
            time.sleep(0.5)
        with open(sig_path, "w") as f:
            for s in sigs: f.write(json.dumps(s) + "\n")
    sigs = [json.loads(l) for l in open(sig_path)]
    starts = [s for s, _ in win]

    def inside(t):
        i = bisect.bisect_right(starts, t) - 1
        return i >= 0 and t <= win[i][1]
    done_path = path + ".done"
    done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
    todo = [s for s in sigs if inside(s["t"]) and s["sig"] not in done]
    print("todo", len(todo), "of", len(sigs), file=sys.stderr)
    with open(path, "a") as f, open(done_path, "a") as fd:
        for k, s in enumerate(todo):
            q = {"jsonrpc": "2.0", "id": 1, "method": "getTransaction",
                 "params": [s["sig"], {"encoding": "json", "maxSupportedTransactionVersion": 1}]}
            tx = None
            if time.time() - s["t"] < 20 * 3600:
                tx = post(RPC_FAST, q).get("result")
            if tx is None:
                tx = post(RPC_SIGS, q).get("result")
                time.sleep(0.8)
            if tx is None:
                continue
            for j, ev in enumerate(decode(tx, pool)):
                f.write(json.dumps(dict(sig=s["sig"], slot=tx["slot"], t=tx["blockTime"], j=j, **ev)) + "\n")
            fd.write(s["sig"] + "\n")
            if k % 100 == 0:
                f.flush(); fd.flush()
                print("tx", k, "/", len(todo), time.strftime("%m-%d %H:%M", time.gmtime(s["t"])), file=sys.stderr)


# ---- 集計

def study(bars_path, path, usd_b, dec_b, size_usd=1000, delays=(2, 5, 30), ds=(0.003, 0.005, 0.01, 0.02)):
    """値段は生の「B / A」。1 分足 (currency=token) は「A の値段を B で」なので、生の値段とは 10^(dec_b - dec_a) 倍違う。
    倍率は Swap の値段と 1 分足の終値の比から決める。"""
    ev = [json.loads(l) for l in open(path)]
    ev.sort(key=lambda e: (e["slot"], e["sig"], e["j"]))
    bt, b = load_bars(bars_path)
    ref_bar = ref_fn(bars_path)
    raw = lambda x: (x / 2 ** 64) ** 2
    # 1 分足と生の値段の倍率 (ほぼ 10 の累乗)
    ratio = statistics.median(raw(e["post"]) / ref_bar(e["t"] + 60) for e in ev[::max(1, len(ev) // 200)] if ref_bar(e["t"] + 60))
    k = 10 ** round(math.log10(ratio))
    if not 0.5 < ratio / k < 2:  # 1 分足が A/B の向きだった
        k = None
    ref = (lambda t: (ref_bar(t) * k) if ref_bar(t) else None) if k else (lambda t: (1 / ref_bar(t)) if ref_bar(t) else None)
    ts = [e["t"] for e in ev]; ps = [raw(e["post"]) for e in ev]
    fee = statistics.median((e["lp_fee"] + e["proto_fee"]) / e["inp"] for e in ev if e["inp"])
    days = (bt[-1] - bt[0]) / 86400
    print(f"swaps {len(ev)}  {time.strftime('%m-%d', time.gmtime(bt[0]))} -> {time.strftime('%m-%d', time.gmtime(bt[-1]))} ({days:.1f} 日)  fee {fee*100:.3f}%  倍率 {ratio:.3g}")

    def liq(e):
        dsq = abs(e["post"] - e["pre"]) / 2 ** 64
        if dsq == 0: return None
        bq = (e["inp"] - e["lp_fee"] - e["proto_fee"]) if not e["a2b"] else e["out"]
        return bq / dsq

    def px_at(t):
        i = bisect.bisect_right(ts, t) - 1
        return ps[i] if i >= 0 else None

    for d in ds:
        for delay in delays:
            trades, last = [], -1e9
            for i, e in enumerate(ev):
                t = e["t"]; r = ref(t)
                if r is None or t < last + 60: continue
                dev = ps[i] / r - 1
                if abs(dev) < d: continue
                last = t
                pa = px_at(t + delay - 0.5)  # 同じ秒の後の取引も、着くまでに起きたとみなす
                pa = px_at(t + delay) if pa is None else pa
                dev_a = pa / r - 1
                if abs(dev_a) < fee + 0.0005 or (dev_a > 0) != (dev > 0):
                    trades.append(dict(t=t, dev=dev, missed=True)); continue
                L = liq(e)
                if not L: continue
                target = r * (1 - fee) if dev_a > 0 else r * (1 + fee)
                sa, st_ = math.sqrt(pa), math.sqrt(target)
                unit = 10 ** dec_b
                dy = L * abs(st_ - sa) / unit           # B の数量
                dx_b = L * abs(1 / st_ - 1 / sa) * r / unit  # A の数量を、基準の値段で B に直したもの
                pay, got = (dx_b, dy) if dev_a > 0 else (dy, dx_b)
                usd = usd_b
                scale = min(1.0, size_usd / (pay * usd)) if pay > 0 else 0
                pay *= scale; got *= scale
                fee_cost = pay * fee
                pnl_ref = (got - pay - fee_cost) * usd
                p10 = px_at(t + delay + 600)
                if dev_a > 0:
                    pnl_10 = (got * (1 - fee) * r / p10 - pay - fee_cost) * usd
                else:
                    pnl_10 = (got * p10 / r * (1 - fee) - pay - fee_cost) * usd
                trades.append(dict(t=t, dev=dev, dev_a=dev_a, missed=False, pay_usd=pay * usd, pnl_ref=pnl_ref, pnl_10=pnl_10))
            hit = [x for x in trades if not x["missed"]]
            line = f"d={d*100:.1f}% delay={delay:>2}s: 合図 {len(trades):3d} / 間に合った {len(hit):3d}"
            if hit:
                line += (f"  交換額 中央値 ${statistics.median(x['pay_usd'] for x in hit):,.0f}"
                         f"  基準で評価 計 ${sum(x['pnl_ref'] for x in hit):,.1f}"
                         f"  10分後に戻す 計 ${sum(x['pnl_10'] for x in hit):,.1f} (勝ち {sum(x['pnl_10'] > 0 for x in hit)}/{len(hit)}, 1 日 ${sum(x['pnl_10'] for x in hit)/days:,.2f})")
            print(line)
            if delay == 5 and d == 0.005:
                for x in sorted(hit, key=lambda x: -x["pnl_10"])[:6] + sorted(hit, key=lambda x: x["pnl_10"])[:3]:
                    print(f"     {time.strftime('%m-%d %H:%M:%S', time.gmtime(x['t']))} ずれ {x['dev']*100:+.2f}% 着いた時 {x['dev_a']*100:+.2f}%"
                          f" 交換 ${x['pay_usd']:,.0f} 基準 ${x['pnl_ref']:.2f} 10分 ${x['pnl_10']:.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, dflt: type(dflt)(a[a.index(k) + 1]) if k in a else dflt
    if a[0] == "bars":
        bars(a[1], a[2], opt("--days", 30.0))
    elif a[0] == "fetch":
        fetch(a[1], a[2], a[3], opt("--d", 0.003))
    elif a[0] == "study":
        study(a[1], a[2], opt("--usd", 3650.0), opt("--dec-b", 6), opt("--size", 1000.0))
