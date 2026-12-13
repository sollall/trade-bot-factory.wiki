"""合図 1 件ごとに、直前 4 時間の Binance 現物の約定 (aggTrades) を落とし、買いの刻み方の特徴を出す。

使い方: python3 spot_accum_trades.py <ev.json のあるディレクトリ>   (ev.json は合図の一覧: sym, t = 入る足の開始時刻 ms)
出力: <dir>/trades/<sym>_<t>.npz (時刻ms, 値段, 数量, 買いなら 1) と <dir>/tf.json (特徴)
"""
import json, sys, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

D = Path(sys.argv[1]); T = D / "trades"; T.mkdir(exist_ok=True)
WIN = 4 * 3600_000
MAXP = 40
lock = threading.Lock(); nxt = [0.0]


def get(u):
    for i in range(6):
        with lock:
            now = time.time(); nxt[0] = max(nxt[0] + 0.085, now); d = nxt[0] - now
        if d > 0: time.sleep(d)
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent": "research"}), timeout=30))
        except Exception as e:
            err = e; time.sleep(3 + 6 * i)
    raise err


def fetch(e):
    f = T / f"{e['sym']}_{e['t']}.npz"
    if f.exists(): return
    a, b = e["t"] - WIN, e["t"]
    base = f"https://api.binance.com/api/v3/aggTrades?symbol={e['sym']}&limit=1000"
    try:
        r = get(f"{base}&startTime={a}&endTime={a + 3600_000 - 1}")
        h = 1
        while not r and h < 4:      # 最初の 1 時間に約定が無いとき
            r = get(f"{base}&startTime={a + h * 3600_000}&endTime={a + (h + 1) * 3600_000 - 1}"); h += 1
        rows, full = [], True
        for _ in range(MAXP):
            rows += [(x["T"], float(x["p"]), float(x["q"]), 0 if x["m"] else 1) for x in r if x["T"] < b]
            if not r or r[-1]["T"] >= b: break
            r = get(f"{base}&fromId={r[-1]['a'] + 1}")
        else:
            full = False
        np.savez_compressed(f, x=np.array(rows, dtype=float).reshape(-1, 4), full=full)
    except Exception as ex:
        print("skip", e["sym"], e["t"], ex, flush=True)


def feats(e):
    f = T / f"{e['sym']}_{e['t']}.npz"
    if not f.exists(): return None
    z = np.load(f); x = z["x"]
    if len(x) < 20: return None
    t, usd, buy = x[:, 0], x[:, 1] * x[:, 2], x[:, 3] == 1
    bt, bu = t[buy], usd[buy]
    if len(bu) < 10: return None
    gap = np.diff(bt) / 1000
    # 同じ大きさの買い: 金額を有効 2 桁に丸めて、いちばん多い大きさが買いの件数・金額に占める割合
    r2 = np.array([float(f"{v:.2g}") for v in bu]); vals, cnt = np.unique(r2, return_counts=True); k = cnt.argmax()
    q2 = np.array([float(f"{v:.3g}") for v in x[buy, 2]]); _, qc = np.unique(q2, return_counts=True)
    bins = np.bincount(((bt - (e["t"] - WIN)) // 300_000).astype(int).clip(0, 47), weights=bu, minlength=48)
    srt = np.sort(bu)[::-1]
    return {
        "sym": e["sym"], "t": e["t"], "full": bool(z["full"]), "n": int(len(x)), "n_buy": int(len(bu)),
        "buy_usd": float(bu.sum()), "ratio": float(bu.sum() / usd.sum()),
        "med_buy": float(np.median(bu)), "med_sell": float(np.median(usd[~buy])) if (~buy).sum() else 0.0,
        "gap_cv": float(gap.std() / gap.mean()) if gap.mean() > 0 else 0.0,          # 買いの間隔のばらつき。機械的に等間隔なら小さい
        "gap_p90_med": float(np.percentile(gap, 90) / max(np.median(gap), 0.001)),
        "mode_n": float(cnt[k] / len(bu)), "mode_usd": float(bu[r2 == vals[k]].sum() / bu.sum()),
        "qmode_n": float(qc.max() / len(bu)),                                          # 同じ数量 (有効 3 桁) の買いの割合
        "top5": float(srt[:5].sum() / bu.sum()), "top1": float(srt[0] / bu.sum()),     # 大口 数件に寄っているか
        "bins": float((bins > 0).mean()),                                              # 5 分の箱 48 個のうち、買いがあった割合
        "bin_max": float(bins.max() / bu.sum()),                                       # いちばん多い 5 分に寄った割合
        "bin_cv": float(bins.std() / bins.mean()),                                     # 5 分ごとの買い額のばらつき。ならして買うと小さい
        "half2": float(bu[bt >= e["t"] - WIN / 2].sum() / bu.sum()),                   # 後半 2 時間の割合
        "size_ratio": float(np.median(bu) / max(np.median(usd[~buy]), 1e-9)) if (~buy).sum() else 0.0,
        "sec0": float(np.mean((bt // 1000) % 60 < 2)),                                 # 毎分 0〜1 秒の買いの割合 (時計で動く機械)
    }


ev = json.load(open(D / "ev.json"))
with ThreadPoolExecutor(8) as ex:
    for i, _ in enumerate(ex.map(fetch, ev)):
        if i % 100 == 0: print(i, "/", len(ev), flush=True)
out = [f for f in map(feats, ev) if f]
json.dump(out, open(D / "tf.json", "w"))
print("done", len(out), "/", len(ev), "打ち切り", sum(not f["full"] for f in out))
