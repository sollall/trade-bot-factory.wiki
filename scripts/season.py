"""時間帯・曜日の偏り。Binance 現物 1 時間足 3 年ぶん。年ごとに分けて、同じ向きが続いているかを見る。"""
import json, time, urllib.request, statistics as st, datetime as dt, math, sys
def get(url):
    req = urllib.request.Request(url, headers={"user-agent": "research"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
        except Exception as e: err = e; time.sleep(1 + 2 * i)
    raise err
def klines(sym, n):
    out, end = [], None
    while len(out) < n:
        rows = get(f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1h&limit=1000" + (f"&endTime={end}" if end else ""))
        out = rows + out; end = rows[0][0] - 1
        if len(rows) < 1000: break
    return [(r[0], float(r[1]), float(r[4])) for r in out[-n:]]
YEARS = 3
for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
    k = klines(sym, YEARS * 365 * 24)
    cut = [k[0][0] + i * 365 * 86400_000 for i in range(YEARS + 1)]
    def stats(sel):
        xs = [math.log(c / o) for t, o, c in k if sel(t)]
        return xs
    def tstat(xs): return st.mean(xs) / (st.pstdev(xs) / math.sqrt(len(xs))) if len(xs) > 2 else 0
    print(f"== {sym}  ({dt.datetime.utcfromtimestamp(k[0][0]/1000).date()} 〜)")
    # 時間帯 (UTC): アジア 0-8 / 欧州 8-14 / 米国 14-21 / 引け後 21-24
    sessions = {"asia 00-08": range(0, 8), "eu 08-14": range(8, 14), "us 14-21": range(14, 21), "late 21-24": range(21, 24)}
    for name, hrs in sessions.items():
        line = f"  {name:11s}"
        for y in range(YEARS):
            xs = stats(lambda t: cut[y] <= t < cut[y + 1] and dt.datetime.utcfromtimestamp(t / 1000).hour in hrs)
            line += f"  y{y+1}: {sum(xs)*100:+7.1f}% (t={tstat(xs):+.1f})"
        print(line)
    # 個別の時間
    print("  hour: 年ごとの合計リターン% / 全体 t")
    for h in range(24):
        ys = [sum(stats(lambda t: cut[y] <= t < cut[y + 1] and dt.datetime.utcfromtimestamp(t / 1000).hour == h)) * 100 for y in range(YEARS)]
        allx = stats(lambda t: dt.datetime.utcfromtimestamp(t / 1000).hour == h)
        same = all(v > 0 for v in ys) or all(v < 0 for v in ys)
        print(f"   {h:02d}h " + " ".join(f"{v:+6.1f}" for v in ys) + f"  t={tstat(allx):+.2f}" + ("  *同符号" if same else ""))
    print("  weekday (月=0):")
    for w in range(7):
        ys = [sum(stats(lambda t: cut[y] <= t < cut[y + 1] and dt.datetime.utcfromtimestamp(t / 1000).weekday() == w)) * 100 for y in range(YEARS)]
        allx = stats(lambda t: dt.datetime.utcfromtimestamp(t / 1000).weekday() == w)
        print(f"   {w} " + " ".join(f"{v:+6.1f}" for v in ys) + f"  t={tstat(allx):+.2f}")
    # 週末 (土日) vs 平日, 米国株の取引時間 (平日 14:30-21) vs それ以外
    def us_open(t):
        d = dt.datetime.utcfromtimestamp(t / 1000); return d.weekday() < 5 and 14 <= d.hour < 21
    for name, sel in (("米国株の時間", us_open), ("それ以外", lambda t: not us_open(t))):
        ys = [sum(stats(lambda t: cut[y] <= t < cut[y + 1] and sel(t))) * 100 for y in range(YEARS)]
        print(f"  {name}: " + " ".join(f"{v:+6.1f}" for v in ys))
