"""Binance の現物と無期限の 15 分足 (taker buy の内訳つき) を、両方ある USDT 銘柄ぶん集めて保存する。

使い方: python3 spot_accum_fetch.py <保存先ディレクトリ> [日数=120] [何日前までか=0]
保存: <保存先>/<SYMBOL>.npz に spot / perp の配列 (列: 開始時刻ms, 始値, 高値, 安値, 終値, 売買代金, taker buy の売買代金)
"""
import json, sys, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
DAYS = int(sys.argv[2]) if len(sys.argv) > 2 else 120
BAR = 900_000
AGO = int(sys.argv[3]) if len(sys.argv) > 3 else 0
END = int(time.time() * 1000) // BAR * BAR - AGO * 86400_000
START = END - DAYS * 86400_000
SPOT, PERP = "https://api.binance.com/api/v3", "https://fapi.binance.com/fapi/v1"


class Pace:
    """1 分あたりの回数を抑える"""
    def __init__(self, per_min): self.gap, self.t, self.lock = 60 / per_min, 0.0, threading.Lock()
    def wait(self):
        with self.lock:
            now = time.time(); self.t = max(self.t + self.gap, now); d = self.t - now
        if d > 0: time.sleep(d)


PACE = {SPOT: Pace(1200), PERP: Pace(380)}


def get(u):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent": "research"}), timeout=30))
        except Exception as e:
            err = e; time.sleep(2 + 5 * i)
    raise err


def klines(base, sym):
    rows, t = [], START
    while t < END:
        PACE[base].wait()
        r = get(f"{base}/klines?symbol={sym}&interval=15m&startTime={t}&endTime={END - 1}&limit=1000")
        if not r: break
        rows += [(x[0], x[1], x[2], x[3], x[4], x[7], x[10]) for x in r]
        if len(r) < 1000: break
        t = r[-1][0] + BAR
    return np.array(rows, dtype=float).reshape(-1, 7)


def one(sym):
    f = OUT / f"{sym}.npz"
    if f.exists(): return
    try:
        np.savez_compressed(f, spot=klines(SPOT, sym), perp=klines(PERP, sym))
    except Exception as e:
        print("skip", sym, e, flush=True)


spot = {s["symbol"] for s in get(f"{SPOT}/exchangeInfo")["symbols"] if s["quoteAsset"] == "USDT" and s["status"] == "TRADING"}
perp = {s["symbol"] for s in get(f"{PERP}/exchangeInfo")["symbols"] if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL" and s["status"] == "TRADING"}
syms = sorted(spot & perp)
print("現物と無期限の両方がある銘柄", len(syms), "期間", DAYS, "日", flush=True)
with ThreadPoolExecutor(8) as ex:
    for i, _ in enumerate(ex.map(one, syms)):
        if i % 25 == 0: print(i, "/", len(syms), flush=True)
print("done")
