"""上場廃止の告知の直後、何分で下げ終わるかを 1 分足で見る (公開 API だけ、鍵不要、読み取りだけ)。

入力は delisting_stop.py の出力 (銘柄・告知時刻・売値 p0 = 告知を含む 1 時間足の終値)。
告知の直前の 1 分足の終値 (pre) と、告知の n 分後の 1 分足の終値を、p0 と比べる。
使い方: python3 delisting_entry_timing.py /tmp/delisting_stop.json
"""
import json
import statistics as st
import sys
import time
import urllib.request

M, H = 60_000, 3_600_000


def get(u):
    for _ in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        except Exception:
            time.sleep(1)
    return []


def q(v):
    v = sorted(v)
    return "n=%d 平均=%+.1f%% 中央値=%+.1f%% 最小=%+.1f%% 最大=%+.1f%%" % (len(v), st.mean(v) * 100, st.median(v) * 100, v[0] * 100, v[-1] * 100)


def main():
    rows = [r for r in json.load(open(sys.argv[1]))["rows"] if r["main"] and "bn" in r]
    out = []
    for r in rows:
        a = r["ann"]
        t0 = a // H * H
        k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={r['sym']}USDT&interval=1m&startTime={t0 - 5 * M}&endTime={t0 + H - 1}&limit=70")
        time.sleep(0.15)
        if not k:
            continue
        kk = {x[0]: x for x in k}
        am = a // M * M  # 告知を含む 1 分足
        e = {"sym": r["sym"], "p0": r["bn"]["p0"], "pre": float(kk[am - M][4]) if am - M in kk else None}
        for n in (0, 1, 2, 5, 15, 30):
            if am + n * M in kk:
                e[n] = float(kk[am + n * M][4])
                later = [float(x[2]) for x in k if x[0] > am + n * M]  # その 1 時間の残りの高値
                e[f"hi{n}"] = max(later) / e[n] - 1 if later else 0.0
        out.append(e)
    print("直前 → 1 時間足の終値", q([e["p0"] / e["pre"] - 1 for e in out if e["pre"]]))
    for n in (0, 1, 2, 5, 15, 30):
        print(f"+{n} 分: 1 時間足の終値との差", q([e[n] / e["p0"] - 1 for e in out if n in e]),
              "| 直前との差", q([e[n] / e["pre"] - 1 for e in out if n in e and e["pre"]]),
              "| その 1 時間のうちに +10% / +20% に触れた数",
              sum(e[f"hi{n}"] >= 0.1 for e in out if n in e), "/", sum(e[f"hi{n}"] >= 0.2 for e in out if n in e))


if __name__ == "__main__":
    main()
