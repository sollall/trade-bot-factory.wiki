"""bitFlyer Crypto CFD (FX_BTC_JPY) の資金調達率を、取れる限り古くまで取って測る。
公開 API だけ・鍵不要・読み取りだけ。python3 -I bf_long.py [キャッシュ用ディレクトリ]
- 資金調達率: https://api.bitflyer.com/v1/getfundingratehistory (to= で古い方へページング。最大 500 件/回)
- 1 時間足: https://lightchart.bitflyer.com/api/ohlc (bitFlyer のチャート画面が使う公開エンドポイント。公式 API 文書には無い)
- HL の BTC 資金調達: POST https://api.hyperliquid.xyz/info {"type":"fundingHistory"}
"""
import json, os, sys, time, statistics as st, urllib.request
from datetime import datetime, timezone, timedelta

CACHE = sys.argv[1] if len(sys.argv) > 1 else None
UA = {"user-agent": "research"}


def get(u, body=None):
    req = urllib.request.Request(u, headers={**UA, **({"content-type": "application/json"} if body else {})},
                                 data=json.dumps(body).encode() if body else None)
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            print("retry", u[:80], e); time.sleep(5 + 15 * i)
    raise SystemExit("取得失敗")


def cached(name, fn):
    p = CACHE and os.path.join(CACHE, name)
    if p and os.path.exists(p):
        return json.load(open(p))
    v = fn()
    if p:
        json.dump(v, open(p, "w"))
    return v


def ms(s):  # API の時刻は UTC
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)


def fetch_fr():
    rows, to = {}, None
    while True:
        r = get("https://api.bitflyer.com/v1/getfundingratehistory?product_code=FX_BTC_JPY&count=500" + (f"&to={to}" if to else ""))
        new = [x for x in r if x["calculation_date"] not in rows]
        for x in r:
            rows[x["calculation_date"]] = x
        if not new:
            break
        to = r[-1]["calculation_date"]; time.sleep(0.5)
    return sorted(rows.values(), key=lambda x: x["calculation_date"])


def fetch_ohlc(sym, start_ms):
    # before= は月の初めに丸められ、その前の 1 か月ぶんが返る。月の初めを順にさかのぼる
    out = {}
    now = datetime.now(timezone.utc)
    y, m = now.year, now.month
    befores = [int(time.time() * 1000)]
    while True:
        b = datetime(y, m, 1, tzinfo=timezone.utc)
        befores.append(int(b.timestamp() * 1000))
        if b.timestamp() * 1000 <= start_ms:
            break
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    for b in befores:
        for c in get(f"https://lightchart.bitflyer.com/api/ohlc?symbol={sym}&period=h&type=full&grouping=1&before={b}"):
            if c[4] is not None:
                out[c[0]] = c[4]  # 足の始まり (ms) -> 終値
        time.sleep(0.5)
    return sorted(out.items())


def fetch_hl(start_ms):
    out, t = [], start_ms
    while True:
        r = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": "BTC", "startTime": t})
        if not r:
            break
        out += r
        nt = r[-1]["time"] + 1
        if len(r) < 500 or nt <= t:
            break
        t = nt; time.sleep(1.5)
    return [(x["time"], float(x["fundingRate"])) for x in out]


A = 3 * 365 * 100  # 1 回 (8 時間) の率 -> 年率 %
fr = cached("bf_fr.json", fetch_fr)
x = [r["rate"] for r in fr]
n = len(x)
print(f"資金調達率: {n} 回  {fr[0]['calculation_date']} 〜 {fr[-1]['calculation_date']} (UTC, calculation_date)")
gaps = [(ms(b["calculation_date"]) - ms(a["calculation_date"])) / 3.6e6 for a, b in zip(fr, fr[1:])]
print("  間隔が 8 時間でない回:", sum(g != 8 for g in gaps))
print(f"  全体の年率 {st.mean(x)*A:+.1f}%  正 {sum(v>0 for v in x)/n:.0%}  0.01% ちょうど {sum(v==0.0001 for v in x)/n:.0%}  負 {sum(v<0 for v in x)/n:.0%}  最小 {min(x)*100:.3f}% 最大 {max(x)*100:.3f}%")
qs = st.quantiles(x, n=20)
print(f"  1 回の率 5%点 {qs[0]*100:+.4f}%  中央値 {st.median(x)*100:+.4f}%  95%点 {qs[-1]*100:+.4f}%")

by_y, by_m = {}, {}
for r in fr:
    by_y.setdefault(r["calculation_date"][:4], []).append(r["rate"])
    by_m.setdefault(r["calculation_date"][:7], []).append(r["rate"])
print("年ごと (年率%, 正の割合, 回数):", "  ".join(f"{k}: {st.mean(v)*A:+.1f} ({sum(a>0 for a in v)/len(v):.0%}, {len(v)})" for k, v in sorted(by_y.items())))
months = sorted(by_m)
mm = [st.mean(by_m[m]) for m in months]
print("月ごとの年率%:")
for m, v in zip(months, mm):
    print(f"  {m}: {v*A:+7.1f}  (回数 {len(by_m[m])}, 負の回 {sum(a<0 for a in by_m[m])})")
print(f"  月の年率が負だった月: {sum(v<0 for v in mm)}/{len(mm)}")

# 符号が続く長さ (0 は正側に数える: 0.01% 固定帯と同じく「買いが払う」側ではないが、まれ)
def runs(seq):
    out, cur, k = [], None, 0
    for v in seq:
        s = v < 0
        if s == cur:
            k += 1
        else:
            if cur is not None:
                out.append((cur, k))
            cur, k = s, 1
    out.append((cur, k))
    return out
R = runs(x)
for neg in (False, True):
    L = [k for s, k in R if s == neg]
    print(f"  {'負' if neg else '正'}が続く長さ (回): 平均 {st.mean(L):.1f} 中央値 {st.median(L)} 最長 {max(L)} ({max(L)/3:.0f} 日)  続きの数 {len(L)}")
ML = runs(mm)
print("  月の符号が続く長さ (月):", [("負" if s else "正", k) for s, k in ML])

def ac(seq, lag):
    return st.correlation(seq[:-lag], seq[lag:])
print("自己相関 (1 回ごと): " + "  ".join(f"{l} 回前 {ac(x, l):+.2f}" for l in (1, 3, 9, 21, 90)))
print(f"自己相関 (月の平均): 1 か月前 {ac(mm, 1):+.2f}  符号が前の月と同じ月 {sum((a<0)==(b<0) for a,b in zip(mm,mm[1:]))}/{len(mm)-1}")

# --- 乖離 (CFD / 現物 - 1) ---
start = ms(fr[0]["calculation_date"]) - 9 * 3600 * 1000
fx = dict(cached("ohlc_fx.json", lambda: fetch_ohlc("FX_BTC_JPY", start)))
sp = dict(cached("ohlc_spot.json", lambda: fetch_ohlc("BTC_JPY", start)))
common = sorted(set(fx) & set(sp))
common = [t for t in common if t >= start]  # CFD になる前 (Lightning FX) の足は除く
dev = {t: fx[t] / sp[t] - 1 for t in common if sp[t] > 0}
print(f"\n1 時間足: {len(common)} 本 {datetime.fromtimestamp(common[0]/1000, timezone.utc):%Y-%m-%d} 〜 {datetime.fromtimestamp(common[-1]/1000, timezone.utc):%Y-%m-%d %H:%M} UTC")
dv = list(dev.values())
qd = st.quantiles(dv, n=20)
print(f"  乖離 (終値どうし): 平均 {st.mean(dv)*100:+.3f}%  5%点 {qd[0]*100:+.3f}%  中央値 {st.median(dv)*100:+.3f}%  95%点 {qd[-1]*100:+.3f}%")
pairs = []
for r in fr:
    c = ms(r["calculation_date"])
    w = [dev[t] for t in range(c - 8 * 3600000, c, 3600000) if t in dev]  # 算定前 8 時間の足の終値
    if len(w) >= 6:
        pairs.append((st.mean(w), r["rate"]))
print(f"  算定前 8 時間の乖離の平均 と その回の率: 組 {len(pairs)}  相関 {st.correlation(*zip(*pairs)):+.2f}")
bins = [(-1, -0.004), (-0.004, -0.002), (-0.002, -0.001), (-0.001, -0.0004), (-0.0004, 0.0006), (0.0006, 0.001), (0.001, 0.002), (0.002, 1)]
for lo, hi in bins:
    g = [r for d, r in pairs if lo <= d < hi]
    if g:
        print(f"    乖離 {lo*100:+.2f}%〜{hi*100:+.2f}%: {len(g):5d} 回  率の平均 {st.mean(g)*100:+.4f}%  率が負 {sum(v<0 for v in g)/len(g):.0%}")
nowfx = get("https://api.bitflyer.com/v1/ticker?product_code=FX_BTC_JPY"); nowsp = get("https://api.bitflyer.com/v1/ticker?product_code=BTC_JPY")
print(f"  いまの ticker ({nowfx['timestamp']} UTC): 乖離 {(nowfx['ltp']/nowsp['ltp']-1)*100:+.3f}%  CFD 24h {nowfx['volume_by_product']:.0f} BTC  現物 24h {nowsp['volume_by_product']:.0f} BTC")

# --- 前の月の符号で向きを決めて、受け取る側に立つ ---
hl = cached("hl_btc.json", lambda: fetch_hl(start))
hl_m = {}
for t, r in hl:
    hl_m.setdefault(datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m"), []).append(r)
print(f"\nHL BTC 資金調達: {len(hl)} 回 (1 時間ごと)  年率 {st.mean(r for _, r in hl)*24*365*100:+.1f}%")
LP = 0.0004  # レバレッジポイント 0.04%/日。買建玉・売建玉の両方 (https://bitflyer.com/ja-jp/commission)。毎日かかるとして計算
print("月  向き  bF受取(年率%)  HL側(年率%)  乖離の変化(%)  合計(年率%)  レバポ込み(年率%)")
tot = {"bf": 0, "hl": 0, "dev": 0, "lp": 0}; k = 0
mstart = {}
for t in common:
    mstart.setdefault(datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y-%m"), t)
for prev, m in zip(months, months[1:]):
    side = 1 if st.mean(by_m[prev]) < 0 else -1  # 1 = CFD 買い (負の率を受け取る) / -1 = CFD 売り
    bf = -side * sum(by_m[m])  # 期間の合計 (比率)
    days = len(by_m[m]) / 3
    h = hl_m.get(m, [])
    hlp = side * sum(h) * (days * 24 / len(h)) if h else 0  # ヘッジは HL BTC を逆向き: CFD 買いなら HL 売りで受け取る
    nxt = months[months.index(m) + 1] if m != months[-1] else None
    d0 = dev.get(mstart.get(m)); d1 = dev.get(mstart.get(nxt)) if nxt else dev[common[-1]]
    dd = side * (d1 - d0) if d0 is not None and d1 is not None else 0
    lp = LP * days
    f = 365 / days * 100
    tot["bf"] += bf; tot["hl"] += hlp; tot["dev"] += dd; tot["lp"] += lp; k += days
    print(f"{m}  {'買' if side==1 else '売'}  {bf*f:+8.1f}  {hlp*f:+8.1f}  {dd*100:+6.2f}  {(bf+hlp+dd)*f:+8.1f}  {(bf+hlp+dd-lp)*f:+8.1f}")
f = 365 / k * 100
print(f"通し ({k:.0f} 日): bF {tot['bf']*f:+.1f}%  HL {tot['hl']*f:+.1f}%  乖離 {tot['dev']*f:+.1f}%  合計 {(tot['bf']+tot['hl']+tot['dev'])*f:+.1f}%  レバポ {-tot['lp']*f:.1f}%  レバポ込み {(tot['bf']+tot['hl']+tot['dev']-tot['lp'])*f:+.1f}% (年率)")
print("比較: いつも CFD 売り / いつも CFD 買い の bF 受取 年率 %+.1f%% / %+.1f%%" % (st.mean(x) * A, -st.mean(x) * A))
print("比較: 後から見て毎月当たる向き (先読み) の bF 受取 年率 %+.1f%%" % (sum(abs(sum(v)) for m, v in by_m.items() if m != months[0]) / (k) * 365 * 100))

# 国内で完結する形: いつも CFD 売り + bitFlyer 現物買い (現物に資金調達は無い)。損益 = 受け取る率 + 乖離の縮み - レバポ
print("\nいつも CFD 売り + 現物買い (年ごと、年率%): 受取 / 乖離の変化 / レバポ / 合計")
for y in sorted(by_y):
    ts = [t for t in common if datetime.fromtimestamp(t / 1000, timezone.utc).strftime("%Y") == y]
    days = len(by_y[y]) / 3
    dd = -(dev[ts[-1]] - dev[ts[0]])
    g = sum(by_y[y]); f = 365 / days * 100
    print(f"  {y} ({days:.0f} 日): {g*f:+.1f} / {dd*f:+.1f} / {-LP*days*f:.1f} / {(g+dd-LP*days)*f:+.1f}")
print("  ※ 現物の売買手数料 (Lightning 現物 0.01〜0.15%) と気配の幅は入れていない。レバポを営業日だけと見ても約 250 日で年率 10%")
