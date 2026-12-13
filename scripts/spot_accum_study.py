"""現物の成行買いが何時間も片寄ったあと (先物は片寄らない)、無期限の値段はどう動くか。Binance 15 分足。

使い方: python3 spot_accum_study.py <spot_accum_fetch.py の保存先>
合図は確定した足だけで作り、次の足の始値で無期限を買ったとして、その先の動きを BTC 対比で見る。
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd

D = Path(sys.argv[1])
BAR = 900_000
WARM = 30 * 96          # 普段の出来高を測る 30 日
HZ = {"1h": 4, "4h": 16, "12h": 48, "24h": 96, "48h": 192}
COOL = 96               # 同じ銘柄は 24 時間あけて数える
COST = 0.0020           # 往復の手数料とすべりの仮置き (小さい銘柄の成行)


def frame(a):
    return pd.DataFrame(a[:, 1:], index=a[:, 0].astype("int64"), columns=["o", "h", "l", "c", "q", "tb"])


def load(sym):
    z = np.load(D / f"{sym}.npz")
    if len(z["spot"]) < WARM + 200 or len(z["perp"]) < WARM + 200: return None
    s, p = frame(z["spot"]), frame(z["perp"])
    idx = np.arange(max(s.index[0], p.index[0]), min(s.index[-1], p.index[-1]) + 1, BAR)
    if len(idx) < WARM + 200: return None
    s, p = s.reindex(idx), p.reindex(idx)
    for f in (s, p):
        f[["q", "tb"]] = f[["q", "tb"]].fillna(0.0)
        f["c"] = f["c"].ffill()
        for k in ("o", "h", "l"): f[k] = f[k].fillna(f["c"])
    return s, p


def features(s, p, W):
    f = pd.DataFrame(index=s.index)
    sq, stb = s["q"].rolling(W).sum(), s["tb"].rolling(W).sum()
    pq, ptb = p["q"].rolling(W).sum(), p["tb"].rolling(W).sum()
    f["s_ratio"] = stb / sq.where(sq > 0)
    f["p_ratio"] = ptb / pq.where(pq > 0)
    f["s_buy"] = stb
    f["s_q"] = sq
    f["s_base"] = sq.shift(W).rolling(WARM).median()        # 窓の手前 30 日の、同じ長さの窓の代金の中央値
    f["bars"] = (s["q"] > 0).rolling(W).sum()                 # 窓のうち約定があった足の数
    f["hot"] = ((s["tb"] > 0.6 * s["q"]) & (s["q"] > 0)).rolling(W).sum()   # 買いが 6 割を超えた足の数
    f["run"] = p["c"] / p["c"].shift(W) - 1                   # 窓のあいだにもう上がった分
    return f


def events(sym, s, p, btc, mask, W):
    out, last = [], -10**9
    po, ph, pl = p["o"].values, p["h"].values, p["l"].values
    t = p.index.values
    bo = btc.reindex(p.index)["o"].ffill().values
    for i in np.flatnonzero(mask.values):
        if i - last < COOL or i + 1 >= len(t): continue
        last = i
        e = po[i + 1]
        if not e > 0: continue
        r = {"sym": sym, "t": int(t[i + 1]), "entry": e}
        for k, h in HZ.items():
            j = i + 1 + h
            if j < len(t):
                r[k] = po[j] / e - 1
                r[k + "_x"] = r[k] - (bo[j] / bo[i + 1] - 1)
                r[k + "_up"] = ph[i + 1:j].max() / e - 1
                r[k + "_dn"] = pl[i + 1:j].min() / e - 1
        out.append(r)
    return out


def line(name, ev, keys=("1h", "4h", "12h", "24h", "48h")):
    s = f"{name:<34} n={len(ev):<5}"
    for k in keys:
        x = np.array([e[k + "_x"] for e in ev if k + "_x" in e])
        if len(x) < 8: s += f" | {k}: -"; continue
        x = x - COST
        # 日ごとにまとめて t を出す (同じ日の合図は同じ相場に乗っているので、別々に数えない)
        days = pd.Series(x).groupby([e["t"] // 86400_000 for e in ev if k + "_x" in e]).mean()
        tt = days.mean() / (days.std(ddof=1) / len(days) ** 0.5) if len(days) > 3 else float("nan")
        top = np.sort(x)[:-max(1, len(x) // 20)].mean()      # 上位 5% を除いた平均
        s += f" | {k}: 平均 {x.mean()*100:+.2f}% 中央 {np.median(x)*100:+.2f}% 勝 {np.mean(x>0):.0%} 上5%除 {top*100:+.2f}% t={tt:+.1f}"
    print(s)


syms = sorted(f.stem for f in D.glob("*.npz"))
btc = load("BTCUSDT")[1]
data = {}
for sym in syms:
    if sym in ("BTCUSDT", "ETHUSDT", "USDCUSDT", "FDUSDUSDT"): continue
    r = load(sym)
    if r: data[sym] = r
t0 = min(p.index[0] for _, p in data.values()) + WARM * BAR
t1 = max(p.index[-1] for _, p in data.values())
print("銘柄", len(data), "合図を数える期間", pd.to_datetime(t0, unit="ms").date(), "〜", pd.to_datetime(t1, unit="ms").date())
print(f"損益は BTC 対比、往復コスト {COST*100:.2f}% を引いたあと。t は日ごとにまとめた値。\n")

ALL = {}
for W in (8, 16, 24):
    feats = {sym: features(s, p, W) for sym, (s, p) in data.items()}
    def run(name, cond, save=None):
        ev = []
        for sym, (s, p) in data.items():
            f = feats[sym]
            ev += events(sym, s, p, btc, cond(f).fillna(False) & f["s_base"].notna(), W)
        line(f"[{W*15//60}h] {name}", ev)
        if save: ALL[save] = ev
        return ev
    liq = lambda f: (f["s_buy"] >= 30_000) & (f["bars"] >= W * 0.75)
    vol = lambda f, m=2: f["s_q"] >= m * f["s_base"]
    base = lambda f: liq(f) & vol(f) & (f["s_ratio"] >= 0.75)
    run("現物の買い 75%+ ・代金 2 倍+", base, f"base{W}")
    run("  + 先物は 55% 以下", lambda f: base(f) & (f["p_ratio"] <= 0.55), f"lead{W}")
    run("  + 先物も 55% 超", lambda f: base(f) & (f["p_ratio"] > 0.55))
    run("  + 先物 55% 以下・まだ +5% 未満", lambda f: base(f) & (f["p_ratio"] <= 0.55) & (f["run"] < 0.05))
    run("  + 先物 55% 以下・もう +5% 以上", lambda f: base(f) & (f["p_ratio"] <= 0.55) & (f["run"] >= 0.05))
    run("  買い 70%+ (ゆるめ)", lambda f: liq(f) & vol(f) & (f["s_ratio"] >= 0.70) & (f["p_ratio"] <= 0.55))
    run("  買い 80%+ (きつめ)", lambda f: liq(f) & vol(f) & (f["s_ratio"] >= 0.80) & (f["p_ratio"] <= 0.55))
    run("  代金 4 倍+", lambda f: liq(f) & vol(f, 4) & (f["s_ratio"] >= 0.75) & (f["p_ratio"] <= 0.55))
    run("比べる: 代金 2 倍+・上げ 3%+ だが買い 45〜60%", lambda f: (f["bars"] >= W * 0.75) & (f["s_q"] >= 60_000) & vol(f) & f["s_ratio"].between(0.45, 0.60) & (f["run"] >= 0.03))
    run("比べる: 現物の売り 75%+ (買い 25% 以下)", lambda f: (f["bars"] >= W * 0.75) & (f["s_q"] - f["s_buy"] >= 30_000) & vol(f) & (f["s_ratio"] <= 0.25))
    print()

for key in ("lead16", "base16"):
    ev = ALL[key]
    print(f"--- {key}: 前半 / 後半、銘柄の偏り、大当たり")
    mid = (t0 + t1) // 2
    line("前半", [e for e in ev if e["t"] < mid]); line("後半", [e for e in ev if e["t"] >= mid])
    c = pd.Series([e["sym"] for e in ev]).value_counts()
    print("合図の多い銘柄:", ", ".join(f"{k[:-4]}×{v}" for k, v in c.head(12).items()), "| 銘柄数", len(c))
    for k in ("24h",):
        x = sorted(((e[k + "_x"], e["sym"], str(pd.to_datetime(e["t"], unit="ms"))[:16]) for e in ev if k + "_x" in e), reverse=True)
        print("24h 上位:", "; ".join(f"{s[:-4]} {t} {r*100:+.0f}%" for r, s, t in x[:8]))
        print("24h 下位:", "; ".join(f"{s[:-4]} {t} {r*100:+.0f}%" for r, s, t in x[-8:]))
        up = np.array([e["24h_up"] for e in ev if "24h_up" in e]); dn = np.array([e["24h_dn"] for e in ev if "24h_dn" in e])
        print(f"24h のうちの高値: 中央 {np.median(up)*100:+.1f}% / +10% に届いた割合 {np.mean(up>=0.10):.0%} | 安値: 中央 {np.median(dn)*100:+.1f}% / -10% に届いた割合 {np.mean(dn<=-0.10):.0%}")
    print()
json.dump(ALL, open(D / "events.json", "w"))
nm = [e for k in ALL for e in ALL[k] if e["sym"] == "NMRUSDT"]
print("NMR の合図:", sorted({(str(pd.to_datetime(e['t'], unit='ms'))[:16]) for e in nm}))
