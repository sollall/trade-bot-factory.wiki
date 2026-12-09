"""Upbit 上場 (取引開始) 時に Binance perp を売り・BTC perp を同額買い、7 日で閉じたときの損益。
資金調達率を全件取り直す (/fapi/v1/fundingRate、limit 200、startTime/endTime でページング)。
標準ライブラリだけ・鍵不要・読み取りだけ。

使い方: python3 -I upbit_funding.py <upbit_minute.json> <raw.json> [out.json]
  upbit_minute.json: upbit_minute.py の出力 (rows: coin, sym, t0)
  raw.json: 6 節の検証で取った Binance 1 分足・1 時間足 (coin -> m1, b1, h1, bh1)
"""
import datetime as dt
import json
import statistics as st
import sys
import time
import urllib.error
import urllib.request

F = "https://fapi.binance.com/fapi/v1/"
UA = {"user-agent": "research", "accept": "application/json"}
H, DAY, MIN = 3600_000, 86400_000, 60_000
DELISTED = {"RAY", "AI", "XCN", "B3", "PUFFER"}
FEE = 4 * 0.0005  # taker 0.05% x 4 回 (2 銘柄 x 建てる・閉じる)
SLIP = 0.004  # 滑り 0.4% (往復・全体)


def get(url):
    for i in range(8):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=20))
        except urllib.error.HTTPError as e:
            if e.code in (403, 418, 429):
                time.sleep(30 * (i + 1))
            elif e.code in (400, 404):
                return None
            else:
                time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    raise RuntimeError("fetch failed: " + url)


def funding(sym, start, end):
    """[start, end) の資金調達を全部。limit 200 ずつ startTime を進める。"""
    out, s = [], start
    while s < end:
        r = get(f"{F}fundingRate?symbol={sym}&startTime={s}&endTime={end - 1}&limit=200")
        time.sleep(0.3)
        if not r:
            break
        out += r
        if len(r) < 200:
            break
        s = r[-1]["fundingTime"] + 1
    seen = {}
    for x in out:
        seen[x["fundingTime"]] = x
    return [seen[k] for k in sorted(seen)]


def kl1m(sym, t):
    r = get(f"{F}klines?symbol={sym}&interval=1m&startTime={t}&limit=1")
    time.sleep(0.15)
    return float(r[0][1]) if r and r[0][0] == t else None


def fpay(fs, p0):
    """1 単位 (建てた時の名目 1) あたりの受け取り。markPrice があればそれで名目を直す。"""
    s = 0.0
    for x in fs:
        mp = x.get("markPrice")
        w = float(mp) / p0 if mp not in (None, "", "0", "0.00000000") else 1.0
        s += float(x["fundingRate"]) * w
    return s


def stats(xs):
    n = len(xs)
    m = st.mean(xs)
    return n, m, st.median(xs), m / (st.stdev(xs) / n ** 0.5)


def main():
    rows = json.load(open(sys.argv[1]))["rows"]
    raw = json.load(open(sys.argv[2]))
    res = []
    for r in rows:
        c, sym = r["coin"], r["sym"]
        if c in DELISTED:
            continue
        o = raw[c]
        t0 = int(dt.datetime.fromisoformat(r["t0"]).timestamp() * 1000)
        t7 = t0 + 7 * DAY
        m1 = {k[0]: k for k in o["m1"]}
        b1 = {k[0]: k for k in o["b1"]}
        p0, b0 = float(m1[t0][1]), float(b1[t0][1])
        p7, b7 = kl1m(sym, t7), kl1m("BTCUSDT", t7)
        if p7 is None or b7 is None:
            print("no exit price", c, file=sys.stderr)
            continue
        fa = funding(sym, t0, t7)
        fb = funding("BTCUSDT", t0, t7)
        # 間隔の確認: 隣り合う払いの間が 8 時間を超える箇所 (取りこぼし) を数える
        gaps = sum(1 for a, b in zip(fa, fa[1:]) if b["fundingTime"] - a["fundingTime"] > 8 * H + MIN)
        iv = st.median([b["fundingTime"] - a["fundingTime"] for a, b in zip(fa, fa[1:])]) / H if len(fa) > 1 else None
        price = -(p7 / p0 - 1) + (b7 / b0 - 1)
        fund = fpay(fa, p0) - fpay(fb, b0)
        net = price + fund - FEE - SLIP
        # 途中の最大の含み損 (値段だけ、資金調達なし)。最初の端の時間は 1 分足、以降は 1 時間足。
        # アルトの高値と BTC の安値を同じ時間に取る (厳しめ)。
        h1 = {k[0]: k for k in o["h1"]}
        bh = {k[0]: k for k in o["bh1"]}
        h0 = t0 - t0 % H
        worst = 0.0
        for t in range(t0, h0 + H, MIN):
            if t in m1 and t in b1:
                worst = min(worst, -(float(m1[t][2]) / p0 - 1) + (float(b1[t][3]) / b0 - 1))
        for t in range(h0 + H, t7 - t7 % H, H):
            if t in h1 and t in bh:
                worst = min(worst, -(float(h1[t][2]) / p0 - 1) + (float(bh[t][3]) / b0 - 1))
        res.append(dict(coin=c, t0=r["t0"], price=price, fund=fund, fund_alt=fpay(fa, p0),
                        fund_btc=fpay(fb, b0), nfund=len(fa), interval_h=iv, gaps=gaps,
                        net=net, mae=worst))
        print(c, f"{net:+.3f}", len(fa), file=sys.stderr, flush=True)

    def show(name, xs):
        n, m, md, t = stats(xs)
        print(f"{name}: n={n} 平均 {m*100:+.1f}% 中央値 {md*100:+.1f}% t={t:+.1f} プラス {sum(x>0 for x in xs)/n:.0%}")

    show("値段だけ", [x["price"] for x in res])
    show("資金調達 (受取-支払)", [x["fund"] for x in res])
    show("資金調達 アルト", [x["fund_alt"] for x in res])
    show("資金調達 BTC", [x["fund_btc"] for x in res])
    show("損益 (費用 0.6%)", [x["net"] for x in res])
    show("損益 (費用 0.4%)", [x["net"] + FEE for x in res])
    wk = {}
    for x in res:
        d = dt.datetime.fromisoformat(x["t0"]).isocalendar()
        wk.setdefault((d[0], d[1]), []).append(x["net"])
    show("週ごと平均 (費用 0.6%)", [st.mean(v) for v in wk.values()])
    show("週ごと平均 (費用 0.4%)", [st.mean(v) + FEE for v in wk.values()])
    mae = sorted(x["mae"] for x in res)
    n = len(mae)
    q = lambda p: mae[min(n - 1, int(p * n))]
    print("含み損: 最悪 {:.1%} 10%点 {:.1%} 25%点 {:.1%} 中央 {:.1%} 75%点 {:.1%}".format(
        mae[0], q(0.10), q(0.25), q(0.5), q(0.75)))
    for th in (0.1, 0.2, 0.3, 0.5, 1.0):
        print(f"  含み損 {th:.0%} 超: {sum(m < -th for m in mae)} 件")
    print("払い間隔 (時間):", sorted({x["interval_h"] for x in res if x["interval_h"]}),
          " 8h 超の空き:", sum(x["gaps"] for x in res))
    res.sort(key=lambda x: x["net"])
    print("下位:", [(x["coin"], round(x["net"], 3), round(x["fund"], 3), round(x["mae"], 2)) for x in res[:6]])
    print("上位:", [(x["coin"], round(x["net"], 3)) for x in res[-5:]])
    if len(sys.argv) > 3:
        json.dump(res, open(sys.argv[3], "w"), indent=1)


if __name__ == "__main__":
    main()
