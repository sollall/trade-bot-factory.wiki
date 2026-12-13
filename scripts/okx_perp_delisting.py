"""OKX の無期限先物 (perp) の上場廃止の告知のあと、同じ銘柄の Binance / Bybit の perp がどう動いたか (公開 API だけ、鍵不要、読み取りだけ)。

- 告知: 取得済みの一覧 (既定 /tmp/okxd/anns.json、各 title・pTime・url)。題名に perpetual と delist があるもの。
  延期 (postpone / delay)・USDC 建て・X-Perp だけ・Exchange OS・株 (PANW) は除く。
  題名に銘柄があればそれを使い、「several」の告知は url の HTML から XXXUSDT / XXX-USDT-SWAP を拾う。
- 値動き: 告知を含む 1 時間足の終値を起点に、+24 時間・+72 時間・+7 日の終値。BTC 対比。普通の騰落率。
  Binance の USDT 無期限を先に見て、無ければ Bybit linear。告知の足に出来高が無ければ「perp なし」。
- 銘柄名はそのまま当てる (1000CAT のような倍数付きの別名は探さない)。
使い方: python3 okx_perp_delisting.py [anns.json]   (結果は /tmp/okx_perp_delisting.json)
"""
import datetime as dt
import json
import re
import statistics as st
import sys
import time
import urllib.request

H = 3600_000
STOCKS = {"PANW", "SOXS"}
NOISE = {"OKX", "USDT", "USD", "UM", "USDC"}


def get(u, raw=False):
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20)
            return r.read().decode("utf8", "ignore") if raw else json.load(r)
        except Exception:
            time.sleep(1)
    return None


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


def symbols(a):
    """(銘柄の一覧, 出どころ)。対象外の告知は (None, 理由)。"""
    t = a["title"]
    lo = t.lower()
    if "perpetual" not in lo or "delist" not in lo:
        return None, "perp の廃止ではない"
    if any(w in lo for w in ("postpone", "delay", "usdc-margined", "exchange os")):
        return None, "延期・USDC 建て・Exchange OS"
    if "several" in lo:
        h = get(a["url"], raw=True) or ""
        txt = re.sub(r"<[^>]+>", " ", h)
        s = re.findall(r"\b([A-Z0-9]{2,12})(?:-USDT-SWAP|USDT)\b", txt)
        s = [x for x in dict.fromkeys(s) if x not in NOISE and x not in STOCKS]
        time.sleep(0.2)
        return (s, "本文") if s else (None, "本文から銘柄を拾えず")
    body = re.sub(r"^OKX to delist", "", t)
    body = re.sub(r"\band X-Perp for .*$", "", body)
    s = []
    for x in re.findall(r"\b[A-Z0-9]{2,16}\b", body):
        if x.endswith("USDT") and len(x) > 4:
            x = x[:-4]
        if x not in NOISE and x not in STOCKS and x not in s:
            s.append(x)
    return (s, "題名") if s else (None, "題名に銘柄なし (株など)")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/okxd/anns.json"
    rows, nowhere, skipped, used = [], [], {}, []
    for a in json.load(open(path)):
        syms, src = symbols(a)
        if syms is None:
            if src != "perp の廃止ではない":
                skipped.setdefault(src, []).append(a["title"])
            continue
        t = int(a["pTime"])
        t0 = t // H * H
        ann = dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
        used.append({"ann": ann, "title": a["title"], "src": src, "syms": syms})
        btc = bn("BTC", t0 - H, 171)
        if t0 not in btc:
            skipped.setdefault("BTC の足なし", []).append(a["title"])
            continue
        for s in syms:
            for venue, f in (("binance", bn), ("bybit", by)):
                k = f(s, t0 - H, 171)
                if t0 in k and t0 - H in k and k[t0][2] > 0:
                    break
            else:
                nowhere.append(s)
                continue
            p0, b0 = k[t0][0], btc[t0][0]
            e = {"sym": s, "ann": ann, "src": src, "venue": venue,
                 "first_hour": k[t0][0] / k[t0 - H][0] - 1, "vol_mult": k[t0][2] / k[t0 - H][2] if k[t0 - H][2] else None}
            for name, h in (("24h", 24), ("72h", 72), ("7d", 168)):
                if t0 + h * H in k and t0 + h * H in btc:
                    e[name] = (k[t0 + h * H][0] / p0) / (btc[t0 + h * H][0] / b0) - 1
            after = [v[1] for tt, v in k.items() if t0 < tt <= t0 + 168 * H]
            e["max_up_7d"] = max(after) / p0 - 1 if after else None
            rows.append(e)
            print(e, flush=True)
    json.dump({"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "rows": rows, "nowhere": nowhere,
               "skipped": skipped, "used": used}, open("/tmp/okx_perp_delisting.json", "w"), ensure_ascii=False)
    print("使った告知:", len(used), "(題名から %d、本文から %d)" % (sum(u["src"] == "題名" for u in used), sum(u["src"] == "本文" for u in used)))
    for why, v in skipped.items():
        print("捨てた告知:", why, len(v))
    print("銘柄 (告知×銘柄):", sum(len(u["syms"]) for u in used), "測れた:", len(rows),
          "(binance %d、bybit %d)" % (sum(e["venue"] == "binance" for e in rows), sum(e["venue"] == "bybit" for e in rows)))
    print("perp なし:", len(nowhere), nowhere)
    print("告知の 1 時間 (直前の足の終値 → 告知の足の終値)", q([e["first_hour"] for e in rows]))
    for k in ("24h", "72h", "7d"):
        print(k, "BTC 対比", q([e[k] for e in rows if k in e]))
    mx = [e["max_up_7d"] for e in rows if e["max_up_7d"] is not None]
    print("7 日のうちの高値 (売値から)", q(mx), "| +20% 超:", sum(x > 0.2 for x in mx))
    for k in ("24h", "72h", "7d"):
        g = {}
        for e in rows:
            if k in e:
                g.setdefault(e["ann"], []).append(e[k])
        print("告知ごと (+%s)" % k, q([st.mean(v) for v in g.values()]))
    for src in ("題名", "本文"):
        print("出どころ別 +72h", src, q([e["72h"] for e in rows if "72h" in e and e["src"] == src]))


if __name__ == "__main__":
    main()
