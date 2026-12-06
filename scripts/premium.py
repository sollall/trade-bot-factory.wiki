"""国ごとの価格差: キムチプレミアム (Upbit) と 日本 (bitbank) を日足 ~2 年ぶん。シグナルとして使えるかも見る。
為替: Upbit の KRW-USDT を直接使うとプレミアムが消える (USDT 自体にプレミアムが乗る) ので、実勢の為替 (frankfurter = ECB) を使う。"""
import json, time, urllib.request, statistics as st, datetime as dt
def get(url):
    req = urllib.request.Request(url, headers={"user-agent": "research", "accept": "application/json"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
        except Exception as e: err = e; time.sleep(1 + 2 * i)
    raise err
N = 730
# Binance 日足 (UTC 0:00 始値基準 → 終値 = 翌 0:00)
def bin_daily(sym):
    out, end = {}, None
    while len(out) < N:
        rows = get(f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1d&limit=1000" + (f"&endTime={end}" if end else ""))
        for r in rows: out[dt.datetime.utcfromtimestamp(r[0] / 1000).date().isoformat()] = float(r[4])
        end = rows[0][0] - 1
        if len(rows) < 1000: break
    return out
def upbit_daily(mkt):
    out, to = {}, ""
    while len(out) < N:
        rows = get(f"https://api.upbit.com/v1/candles/days?market={mkt}&count=200" + (f"&to={to}" if to else ""))
        if not rows: break
        for r in rows: out[r["candle_date_time_utc"][:10]] = float(r["trade_price"])   # Upbit 日足は UTC 0:00 区切り
        to = rows[-1]["candle_date_time_utc"] + "Z"
        time.sleep(0.15)
    return out
def bitbank_daily(pair):
    out = {}
    for y in (2024, 2025, 2026):
        try:
            for o, h, l, c, v, ts in get(f"https://public.bitbank.cc/{pair}/candlestick/1day/{y}")["data"]["candlestick"][0]["ohlcv"]:
                out[dt.datetime.utcfromtimestamp(ts / 1000).date().isoformat()] = float(c)
        except Exception as e: print("bitbank", y, e)
    return out
end = dt.date.today(); s = end - dt.timedelta(days=N + 10)
fx = get(f"https://api.frankfurter.dev/v1/{s}..{end}?base=USD&symbols=KRW,JPY")["rates"]
def fxat(d, c):
    x = dt.date.fromisoformat(d)
    for _ in range(6):
        if x.isoformat() in fx: return fx[x.isoformat()][c]
        x -= dt.timedelta(days=1)
btc = bin_daily("BTCUSDT"); kbtc = upbit_daily("KRW-BTC"); kusdt = upbit_daily("KRW-USDT"); jbtc = bitbank_daily("btc_jpy")
rows = []
for d in sorted(set(btc) & set(kbtc) & set(kusdt)):
    k, j = fxat(d, "KRW"), fxat(d, "JPY")
    if not k: continue
    rows.append(dict(d=d, btc=btc[d], kimchi=kbtc[d] / k / btc[d] - 1, usdt_krw=kusdt[d] / k - 1,
                     japan=(jbtc[d] / j / btc[d] - 1) if d in jbtc else None))
json.dump(rows, open("premium.json", "w"))
def q(xs, p): xs = sorted(xs); return xs[int(p * (len(xs) - 1))]
for key in ("kimchi", "usdt_krw", "japan"):
    xs = [r[key] * 100 for r in rows if r[key] is not None]
    print(f"{key:9s} n={len(xs)} mean={st.mean(xs):5.2f}% sd={st.pstdev(xs):4.2f} p5={q(xs,.05):5.2f} p50={q(xs,.5):5.2f} p95={q(xs,.95):5.2f} min={min(xs):5.2f} max={max(xs):5.2f} last={xs[-1]:5.2f}")
# 直近 12 か月の四半期ごとの平均
for key in ("kimchi", "japan"):
    by = {}
    for r in rows:
        if r[key] is not None: by.setdefault(r["d"][:7], []).append(r[key] * 100)
    print(key, " ".join(f"{m[2:]}:{st.mean(v):.1f}" for m, v in sorted(by.items())[-14:]))
# シグナル: 今日のキムチ (水準 / 5 日変化) → 翌 1 日・翌 5 日の BTC リターン
def fwd(i, h): return rows[i + h]["btc"] / rows[i]["btc"] - 1
for name, f in (("kimchi level", lambda i: rows[i]["kimchi"]), ("kimchi 5d chg", lambda i: rows[i]["kimchi"] - rows[i - 5]["kimchi"]),
                ("kimchi z30", lambda i: (rows[i]["kimchi"] - st.mean(r["kimchi"] for r in rows[i - 30:i])) / (st.pstdev([r["kimchi"] for r in rows[i - 30:i]]) or 1))):
    for h in (1, 5):
        idx = list(range(31, len(rows) - h))
        x = [f(i) for i in idx]; y = [fwd(i, h) for i in idx]
        c = st.correlation(x, y)
        srt = sorted(zip(x, y)); n = len(srt) // 5
        qs = [st.mean(v for _, v in srt[k * n:(k + 1) * n]) * 100 for k in range(5)]
        # 前半/後半で安定か
        hh = len(idx) // 2
        c1 = st.correlation(x[:hh], y[:hh]); c2 = st.correlation(x[hh:], y[hh:])
        print(f"{name:14s} h={h}d corr={c:+.3f} (前半 {c1:+.3f} / 後半 {c2:+.3f}) 5分位の平均リターン% = " + " ".join(f"{v:+.2f}" for v in qs))
