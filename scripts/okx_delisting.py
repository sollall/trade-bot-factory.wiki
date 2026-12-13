"""OKX の現物の上場廃止の告知のあと、同じ銘柄の Binance / Bybit の perp がどう動いたか (公開 API だけ、鍵不要、読み取りだけ)。

- 告知: OKX の `api/v5/support/announcements?annType=announcements-delistings` の全ページ。
  題名が「OKX to delist A, B and C spot trading pairs」のものだけ (銘柄名が題名にある)。時刻は pTime。
- 値動き: 告知を含む 1 時間足の終値を起点に、+24 時間・+72 時間・+7 日の終値。BTC 対比。
  Binance の USDT 無期限を先に見て、無ければ Bybit。告知の足に出来高が無ければ「売る場所なし」。
- OKX 自身の足は、廃止後は API から消えるので使わない。
使い方: python3 okx_delisting.py   (結果は /tmp/okx_delisting.json)
"""
import datetime as dt
import json
import re
import statistics as st
import time
import urllib.request

H = 3600_000


def get(u):
    for _ in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        except Exception:
            time.sleep(1)
    return None


def anns():
    out = []
    for pg in range(1, 40):
        r = get(f"https://www.okx.com/api/v5/support/announcements?annType=announcements-delistings&page={pg}")
        if not r or not r.get("data") or not r["data"][0]["details"]:
            break
        out += r["data"][0]["details"]
        if pg >= int(r["data"][0].get("totalPage") or 0):
            break
        time.sleep(0.3)
    return out


def bn(sym, a, n):
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}USDT&interval=1h&startTime={a}&limit={n}")
    time.sleep(0.2)
    return {r[0]: (float(r[4]), float(r[2]), float(r[7])) for r in k} if isinstance(k, list) else {}


def by(sym, a, n):
    d = get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={sym}USDT&interval=60&start={a}&end={a + n * H}&limit=1000")
    time.sleep(0.2)
    rows = ((d or {}).get("result") or {}).get("list") or []
    return {int(r[0]): (float(r[4]), float(r[2]), float(r[6])) for r in rows}


def q(v):
    if not v:
        return "n=0"
    v = sorted(v)
    return "n=%d 平均=%+.1f%% 中央値=%+.1f%% 下げた数=%d 最小=%+.1f%% 最大=%+.1f%%" % (
        len(v), st.mean(v) * 100, st.median(v) * 100, sum(x < 0 for x in v), v[0] * 100, v[-1] * 100)


def main():
    rows, nowhere = [], []
    for a in anns():
        m = re.match(r"OKX to delist (.+?) spot trading pairs?\s*$", a["title"])
        if not m or "USD" in m.group(1) or "selected" in m.group(1) or "several" in m.group(1):
            continue
        syms = [s for s in re.split(r",\s*|\s+and\s+", m.group(1)) if re.fullmatch(r"[A-Z0-9]{2,10}", s)]
        t = int(a["pTime"])
        t0 = t // H * H
        btc = bn("BTC", t0 - H, 171)
        for s in syms:
            for venue, f in (("binance", bn), ("bybit", by)):
                k = f(s, t0 - H, 171)
                if t0 in k and t0 - H in k and k[t0][2] > 0:
                    break
            else:
                nowhere.append(s)
                continue
            p0, b0 = k[t0][0], btc[t0][0]
            e = {"sym": s, "ann": dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "venue": venue,
                 "first_hour": k[t0][0] / k[t0 - H][0] - 1, "vol_mult": k[t0][2] / k[t0 - H][2] if k[t0 - H][2] else None}
            for name, h in (("24h", 24), ("72h", 72), ("7d", 168)):
                if t0 + h * H in k and t0 + h * H in btc:
                    e[name] = (k[t0 + h * H][0] / p0) / (btc[t0 + h * H][0] / b0) - 1
            after = [v[1] for tt, v in k.items() if t0 < tt <= t0 + 168 * H]
            e["max_up_7d"] = max(after) / p0 - 1 if after else None
            rows.append(e)
            print(e)
    json.dump({"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "rows": rows, "nowhere": nowhere}, open("/tmp/okx_delisting.json", "w"))
    print("perp なし:", len(nowhere), nowhere)
    print("告知の 1 時間 (直前の足の終値 → 告知の足の終値)", q([e["first_hour"] for e in rows]))
    for k in ("24h", "72h", "7d"):
        print(k, "BTC 対比", q([e[k] for e in rows if k in e]))
    print("7 日のうちの高値 (売値から)", q([e["max_up_7d"] for e in rows if e["max_up_7d"] is not None]),
          "| +20% 超:", sum(e["max_up_7d"] >= 0.2 for e in rows if e["max_up_7d"] is not None))
    g = {}
    for e in rows:
        if "72h" in e:
            g.setdefault(e["ann"], []).append(e["72h"])
    print("告知ごと (+72 時間)", q([st.mean(v) for v in g.values()]))


if __name__ == "__main__":
    main()
