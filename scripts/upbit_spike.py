"""Upbit のウォン市場で 1 時間の出来高が急に増えた銘柄について、その後の Binance USDT 無期限での
値動きを BTC 対比で測る (次に調べること 10 番の前段。市場の性質として見るだけ)。

- 出来高: Upbit 公開 API の 60 分足 (https://api.upbit.com/v1/candles/minutes/60) の candle_acc_trade_price (ウォン)。
  急増 = その 1 時間の出来高 ÷ 直前 168 時間 (7 日) の 1 時間平均 が 3 / 5 / 10 / 20 倍以上。
  同じ銘柄は 24 時間に 1 回だけ数える (続けて起きた分は捨てる)。
- 値段: Binance USDT 無期限の 1 時間足 (https://fapi.binance.com/fapi/v1/klines)。
  急増した 1 時間が終わった時刻 (次の足の始値) で入り、+1h / +4h / +24h の始値で出たとして、
  (銘柄の騰落率) − (BTCUSDT 無期限の騰落率) を測る。
- 比べる相手: 同じ銘柄のでたらめの時刻 (各急増につき 20 回)。
- 分け方: 急増した 1 時間に Upbit の値段が上げたか下げたか、韓国時間 9 時台 (UTC 0 時台 = 日足の切り替え直後) かそれ以外か。
使い方: python3 -I upbit_spike.py [日数=120]  (生データを /tmp/upbit_spike_cache.json に置き、集計を表示)
"""
import json, os, random, statistics as st, sys, time, threading, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

UA = {"user-agent": "research", "accept": "application/json"}
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 120
CACHE = "/tmp/upbit_spike_cache.json"
H = 3600 * 1000
_last = {}
_lock = threading.Lock()


def get(u, gap=0.13, tries=6):
    # 取引所ごとに間隔を空ける (Upbit は秒 8 回まで、Binance は秒 3 回程度)
    host = u.split("/")[2]
    err = None
    for i in range(tries):
        with _lock:
            now = time.time()
            nxt = max(now, _last.get(host, 0.0) + gap)
            _last[host] = nxt
        if nxt > now:
            time.sleep(nxt - now)
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            err = e; time.sleep(1 + 2 * i)
        except Exception as e:
            err = e; time.sleep(1 + 2 * i)
    raise err


def upbit_hours(market, end):
    out, to = {}, end
    start = end - dt.timedelta(days=DAYS + 8)
    while to > start:
        r = get("https://api.upbit.com/v1/candles/minutes/60?market=%s&count=200&to=%s"
                % (market, to.strftime("%Y-%m-%dT%H:%M:%SZ")))
        if not r:
            break
        for c in r:
            t = int(dt.datetime.fromisoformat(c["candle_date_time_utc"]).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
            out[t] = (c["opening_price"], c["trade_price"], c["candle_acc_trade_price"])
        oldest = min(dt.datetime.fromisoformat(c["candle_date_time_utc"]) for c in r).replace(tzinfo=dt.timezone.utc)
        if len(r) < 200:
            break
        to = oldest
    return out


def binance_opens(sym, t0, t1):
    out, s = {}, t0
    while s < t1:
        r = get("https://fapi.binance.com/fapi/v1/klines?symbol=%s&interval=1h&startTime=%d&limit=1500" % (sym, s), gap=0.3)
        if not r:
            break
        for k in r:
            out[k[0]] = float(k[1])
        if len(r) < 1500:
            break
        s = r[-1][0] + H
    return out


def collect():
    end = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    mk = [m["market"] for m in get("https://api.upbit.com/v1/market/all") if m["market"].startswith("KRW-")]
    ex = get("https://fapi.binance.com/fapi/v1/exchangeInfo", gap=1)
    perps = {s["symbol"] for s in ex["symbols"] if s["contractType"] == "PERPETUAL" and s["status"] == "TRADING"
             and s["quoteAsset"] == "USDT"}
    pairs = []
    for m in mk:
        b = m[4:]
        if b == "BTC":
            continue
        for sym in (b + "USDT", "1000" + b + "USDT", "1000000" + b + "USDT"):
            if sym in perps:
                pairs.append((m, sym)); break
    print("Upbit KRW %d 銘柄、うち Binance perp あり %d" % (len(mk), len(pairs)), file=sys.stderr)
    t1 = int(end.timestamp() * 1000) + H
    t0 = t1 - (DAYS + 10) * 24 * H
    data = {"end": end.isoformat(), "days": DAYS, "btc": binance_opens("BTCUSDT", t0, t1), "coins": {}}
    def one(p):
        m, sym = p
        u = upbit_hours(m, end)
        b = binance_opens(sym, t0, t1)
        data["coins"][m] = {"sym": sym, "up": u, "bn": b}
        print(m, sym, len(u), len(b), file=sys.stderr)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, pairs))
    return data


def stats(xs):
    if not xs:
        return "n=0"
    xs = sorted(xs)
    n = len(xs); k = int(n * 0.05)
    trim = xs[k:n - k] if n - 2 * k > 0 else xs
    notop = xs[:n - k] if n - k > 0 else xs
    sd = st.pstdev(xs) if n > 1 else 0
    return "n=%4d 平均%+6.2f%% 中央%+6.2f%% 上げ%3.0f%% 上下5%%除く%+6.2f%% 上5%%除く%+6.2f%% t=%+.1f" % (
        n, 100 * st.mean(xs), 100 * st.median(xs), 100 * sum(x > 0 for x in xs) / n,
        100 * st.mean(trim), 100 * st.mean(notop), st.mean(xs) / (sd / n ** 0.5) if sd else 0)


def excess(c, btc, t, hz):
    a, b = c["bn"].get(t), c["bn"].get(t + hz * H)
    x, y = btc.get(t), btc.get(t + hz * H)
    if None in (a, b, x, y):
        return None
    return (b / a - 1) - (y / x - 1)


def analyze(data):
    btc = {int(k): v for k, v in data["btc"].items()}
    coins = {}
    for m, c in data["coins"].items():
        coins[m] = {"sym": c["sym"], "up": {int(k): v for k, v in c["up"].items()},
                    "bn": {int(k): v for k, v in c["bn"].items()}}
    rnd = random.Random(1)
    HZ = (1, 4, 24)
    # 直前 168 時間の平均 (取引の無い時間は Upbit が足を返さないので 0 とみなす)。上場から 7 日未満は使わない
    ratio = {}
    for m, c in coins.items():
        ts = sorted(c["up"]); r = {}; run = 0.0; t0 = ts[0]
        for t in range(t0, ts[-1] + H, H):
            if t - t0 >= 168 * H:
                avg = run / 168
                if t in c["up"] and avg > 0:
                    r[t] = c["up"][t][2] / avg
            run += c["up"][t][2] if t in c["up"] else 0.0
            old = t - 168 * H
            if old >= t0 and old in c["up"]:
                run -= c["up"][old][2]
        ratio[m] = r
    for thr in (3, 5, 10, 20):
        ev = []
        for m, c in coins.items():
            last = -10 ** 15
            for t in sorted(ratio[m]):
                if ratio[m][t] < thr or t - last < 24 * H:
                    continue
                last = t
                o, cl, _ = c["up"][t]
                e = t + H  # 急増した足が閉じた時刻
                ev.append({"m": m, "e": e, "upret": cl / o - 1, "kst9": dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).hour == 0,
                           "during": excess(c, btc, t, 1), **{h: excess(c, btc, e, h) for h in HZ}})
        print("\n=== 急増 = 直前 7 日平均の %d 倍以上: %d 件、%d 銘柄 ===" % (thr, len(ev), len({x["m"] for x in ev})))
        groups = [("全部", lambda x: True), ("Upbit で上げた足", lambda x: x["upret"] > 0),
                  ("Upbit で下げた足", lambda x: x["upret"] <= 0), ("韓国 9 時台", lambda x: x["kst9"]),
                  ("韓国 9 時台以外", lambda x: not x["kst9"]),
                  ("9 時台以外・上げた足", lambda x: (not x["kst9"]) and x["upret"] > 0)]
        for name, f in groups:
            sub = [x for x in ev if f(x)]
            print(" [%s]" % name)
            print("   急増した 1 時間の間 (参考): %s" % stats([x["during"] for x in sub if x["during"] is not None]))
            for h in HZ:
                print("   +%2dh: %s" % (h, stats([x[h] for x in sub if x[h] is not None])))
        # でたらめの時刻 (同じ銘柄・同じ期間から 20 回ずつ)
        base = {h: [] for h in HZ}
        for x in ev:
            c = coins[x["m"]]; ts = list(c["bn"])
            for _ in range(20):
                t = rnd.choice(ts)
                for h in HZ:
                    v = excess(c, btc, t, h)
                    if v is not None:
                        base[h].append(v)
        print(" [でたらめの時刻 (同じ銘柄、各 20 回)]")
        for h in HZ:
            print("   +%2dh: %s" % (h, stats(base[h])))
        # 月ごと (+24h)。同じ時刻に多くの銘柄が重なるので、時刻の数も出す (t 値は重なりの分だけ大きく出る)
        print(" 急増の起きた時刻の数: %d (1 時刻あたり 平均 %.1f 銘柄)" % (len({x["e"] for x in ev}), len(ev) / max(1, len({x["e"] for x in ev}))))
        for gname, f in (("全部", lambda x: True), ("Upbit で上げた足", lambda x: x["upret"] > 0),
                         ("Upbit で下げた足", lambda x: x["upret"] <= 0)):
            bym = {}
            for x in ev:
                if x[24] is not None and f(x):
                    bym.setdefault(dt.datetime.fromtimestamp(x["e"] / 1000, dt.timezone.utc).strftime("%Y-%m"), []).append(x[24])
            print(" [月ごと +24h %s]" % gname)
            for k in sorted(bym):
                print("   %s: %s" % (k, stats(bym[k])))


if __name__ == "__main__":
    if os.path.exists(CACHE):
        data = json.load(open(CACHE))
    else:
        data = collect()
        json.dump(data, open(CACHE, "w"))
    print("期間: %s までの %d 日 (Upbit 60 分足 / Binance USDT 無期限 1 時間足)" % (data["end"], data["days"]))
    analyze(data)
