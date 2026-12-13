"""約定の刻み方の特徴 (spot_accum_trades.py の tf.json) で、合図のあとの値動きが分かれるか。

使い方: python3 spot_accum_trades_study.py <探す期間の dir> <確かめる期間の dir>
特徴ごとに、探す期間の 3 等分の境目を決め、同じ境目を確かめる期間にも当てる。
"""
import sys
import numpy as np, pandas as pd

def load(d):
    a = pd.read_json(d + "/ev.json"); b = pd.read_json(d + "/tf.json")
    return a.merge(b, on=["sym", "t"], suffixes=("", "_tr"))

A, B = load(sys.argv[1]), load(sys.argv[2])
F = ["n_buy", "med_buy", "size_ratio", "gap_cv", "gap_p90_med", "mode_n", "mode_usd", "qmode_n", "top1", "top5", "bins", "bin_max", "bin_cv", "half2", "sec0"]

def stat(x):
    if len(x) < 15: return f"n={len(x):<4} -"
    return f"n={len(x):<4} 平均 {x['24h_x'].mean()*100:+.2f}% 中央 {x['24h_x'].median()*100:+.2f}% +10%到達 {(x['24h_up']>=.1).mean():4.0%} 4h中央 {x['4h_x'].median()*100:+.2f}%"

print("全体  探す:", stat(A), "| 確かめる:", stat(B))
nm = A[(A.sym == "NMRUSDT") & (A.t > 1796600000000)]
for f in F:
    lo, hi = A[f].quantile([1 / 3, 2 / 3])
    print(f"\n{f}  境目 {lo:.3g} / {hi:.3g}" + (f"   NMR(12/8)={nm[f].iloc[0]:.3g}" if len(nm) else ""))
    for name, m in (("低", lambda d: d[f] <= lo), ("中", lambda d: (d[f] > lo) & (d[f] <= hi)), ("高", lambda d: d[f] > hi)):
        print(f"  {name}  探す: {stat(A[m(A)])} | 確かめる: {stat(B[m(B)])}")
    print(f"  順位相関 (24h): 探す {A[f].corr(A['24h_x'], method='spearman'):+.3f} / 確かめる {B[f].corr(B['24h_x'], method='spearman'):+.3f}   (24h 高値): {A[f].corr(A['24h_up'], method='spearman'):+.3f} / {B[f].corr(B['24h_up'], method='spearman'):+.3f}")
