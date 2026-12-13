"""Bybit の現物の上場廃止の告知のあと、同じ銘柄の Binance / Bybit の perp がどう動いたか (公開 API だけ、鍵不要、読み取りだけ)。

- 告知: Bybit の `v5/announcements/index?type=delistings` の全ページ。
  題名が「Delisting of A, B and C」(+ on Bybit / on 日付)・「Notice on Delisting A」のものだけ (銘柄名が題名にある)。
  perp・レバレッジトークン・担保の停止・Alpha・ペア単位 (A/B)・題名に銘柄名が無いもの (「Bybit to Delist 5 Token(s)」など) は数えるだけ。
  時刻は dateTimestamp。00:00 UTC ちょうどのものは日付に丸められているので、別枠でも集計する。
- 値動き: 告知を含む 1 時間足の終値を起点に、+24 時間・+72 時間・+7 日の終値。BTC 対比。
  Binance の USDT 無期限を先に見て、無ければ Bybit linear。告知の足に出来高が無ければ「売る場所なし」。
使い方: python3 bybit_delisting.py   (結果は /tmp/bybit_delisting.json)
"""
import concurrent.futures as cf
import datetime as dt
import json
import re
import statistics as st
import time
import urllib.error
import urllib.request

H = 3600_000


def get(u):
    for _ in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code == 400:  # Binance: その銘柄の perp が無い
                return None
            time.sleep(1)
        except Exception:
            time.sleep(1)
    return None


def anns():
    out = []
    for pg in range(1, 40):
        r = get(f"https://api.bybit.com/v5/announcements/index?locale=en-US&type=delistings&limit=100&page={pg}")
        lst = ((r or {}).get("result") or {}).get("list") or []
        if not lst:
            break
        out += lst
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


SKIP = re.compile(r"Perpetual|Contract|Leveraged|Collateral|collateral|Alpha|Margin|TradFi|/|Spot|pairs?\b|Pair", re.I)
PAT = re.compile(r"^(?:Notice on )?Delisting (?:of )?(.+?)(?: on Bybit| on [A-Z][a-z]{2} \d+, \d{4})?\s*$")


def pick(title):
    """題名から銘柄を拾う。現物の廃止でなければ None、現物らしいが銘柄名が無ければ []。"""
    if re.search(r"Perpetual|Contract|Leveraged|Collateral|Alpha|Margin|TradFi|swap|rebrand|Relisting|Withdrawal|withdrawal|network|Web3|migration", title, re.I):
        return None
    if not re.search(r"Delist", title, re.I):
        return None
    m = PAT.match(title)
    if not m or SKIP.search(m.group(1)) or re.search(r"\d+ (Token|Trading|Spot)", title):
        return []
    return [s for s in re.split(r"\s*(?:,|&|\band\b)\s*", m.group(1)) if re.fullmatch(r"[A-Z0-9]{1,12}", s)]


def one(job):
    t, syms = job
    t0 = t // H * H
    btc = bn("BTC", t0 - H, 171)
    rows, nowhere = [], []
    for s in syms:
        for venue, f in (("binance", bn), ("bybit", by)):
            k = f(s, t0 - H, 171)
            if t0 in k and t0 - H in k and k[t0][2] > 0:
                break
        else:
            nowhere.append(s)
            continue
        if t0 not in btc:
            nowhere.append(s + "(BTC の足なし)")
            continue
        p0, b0 = k[t0][0], btc[t0][0]
        e = {"sym": s, "ann": dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "venue": venue,
             "rounded": t % (24 * H) == 0,
             "first_hour": k[t0][0] / k[t0 - H][0] - 1,
             "first_hour_vs_btc": (k[t0][0] / k[t0 - H][0]) / (btc[t0][0] / btc[t0 - H][0]) - 1 if t0 - H in btc else None,
             "vol_mult": k[t0][2] / k[t0 - H][2] if k[t0 - H][2] else None}
        for name, h in (("24h", 24), ("72h", 72), ("7d", 168)):
            if t0 + h * H in k and t0 + h * H in btc:
                e[name] = (k[t0 + h * H][0] / p0) / (btc[t0 + h * H][0] / b0) - 1
        after = [v[1] for tt, v in k.items() if t0 < tt <= t0 + 168 * H]
        e["max_up_7d"] = max(after) / p0 - 1 if after else None
        rows.append(e)
    return rows, nowhere


def report(label, rows):
    print("==", label, "| 銘柄・告知の組 =", len(rows), "| 告知 =", len({e["ann"] for e in rows}),
          "| binance =", sum(e["venue"] == "binance" for e in rows), "bybit =", sum(e["venue"] == "bybit" for e in rows))
    print("告知の 1 時間 (直前の足の終値 → 告知の足の終値)", q([e["first_hour"] for e in rows]))
    print("告知の 1 時間 BTC 対比", q([e["first_hour_vs_btc"] for e in rows if e["first_hour_vs_btc"] is not None]))
    for k in ("24h", "72h", "7d"):
        print(k, "BTC 対比", q([e[k] for e in rows if k in e]))
    mu = [e["max_up_7d"] for e in rows if e["max_up_7d"] is not None]
    print("7 日のうちの高値 (売値から)", q(mu), "| +20% 超:", sum(x > 0.2 for x in mu))
    for k in ("first_hour", "72h", "7d"):
        g = {}
        for e in rows:
            if k in e:
                g.setdefault(e["ann"], []).append(e[k])
        print("告知ごと (%s)" % k, q([st.mean(v) for v in g.values()]))


def main():
    al = anns()
    jobs, noname, other = [], [], 0
    for a in al:
        syms = pick(a["title"])
        if syms is None:
            other += 1
        elif not syms:
            noname.append(a["title"])
        else:
            jobs.append((int(a["dateTimestamp"]), syms))
    print("告知の総数:", len(al), "| 現物の廃止でない (perp・担保・Alpha など):", other,
          "| 現物らしいが題名に銘柄名なし:", len(noname), "| 使う告知:", len(jobs), "| 銘柄:", sum(len(j[1]) for j in jobs))
    rows, nowhere = [], []
    with cf.ThreadPoolExecutor(4) as ex:
        for r, nw in ex.map(one, jobs):
            rows += r
            nowhere += nw
    rows.sort(key=lambda e: e["ann"])
    for e in rows:
        print(e)
    json.dump({"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "n_ann": len(al), "other": other, "noname": noname,
               "jobs": jobs, "rows": rows, "nowhere": nowhere}, open("/tmp/bybit_delisting.json", "w"))
    print("perp なし (告知の足に出来高なし):", len(nowhere), nowhere)
    report("全部", rows)
    report("時刻が 00:00 に丸められていない告知だけ", [e for e in rows if not e["rounded"]])
    report("Binance の perp だけ", [e for e in rows if e["venue"] == "binance"])


if __name__ == "__main__":
    main()
