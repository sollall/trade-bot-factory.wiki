"""Hyperliquid の予測市場 (HIP-4) の板と値段を記録する (読むだけ・鍵不要)。

決着した市場の履歴は info API から消えるので、開いているうちに記録しておく。

使い方:
  python3 -I hip4_record.py <出力先のフォルダ> [動かす時間(時間)。省くと止めるまで]

書き出す行 (1 日 1 ファイルの JSONL):
  {"k":"meta","t":秒,"o":{outcomeMeta の 1 件}}        初めて見た市場
  {"k":"gone","t":秒,"outcome":番号}                    一覧から消えた (決着した)
  {"k":"mids","t":秒,"m":{"#番号":仲値},"p":{"BTC":先物の仲値}}   15 秒ごと
  {"k":"book","t":秒,"c":"#番号","b":[[値段,枚数]...],"a":[...]}  期限が近い・試合が始まった市場は 60 秒ごと、ほかは 15 分ごと

負荷: 1 分あたりの重みは 150 前後 (上限 1,200)。
"""
import calendar
import json
import os
import sys
import time
import urllib.request

URL = "https://api.hyperliquid.xyz/info"
NEAR = 90 * 60  # 期限まで 90 分以内は毎分
SLOW = 15 * 60


def hl(body):
    for i in range(4):
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "User-Agent": "research"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(1 + 2 * i)
    return None


def parse_desc(s):
    out = {}
    for part in (s or "").split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k] = v
    return out


def when(d):
    for k in ("time", "expiry", "scheduledStart"):
        if d.get(k):
            try:
                return calendar.timegm(time.strptime(d[k], "%Y%m%d-%H%M"))
            except ValueError:
                pass
    return None


def main():
    out = sys.argv[1]
    stop = time.time() + float(sys.argv[2]) * 3600 if len(sys.argv) > 2 else None
    os.makedirs(out, exist_ok=True)
    known, last_book = {}, {}
    last_meta = 0
    f, fday = None, None

    def write(row):
        nonlocal f, fday
        day = time.strftime("%Y%m%d", time.gmtime())
        if day != fday:
            if f:
                f.close()
            f, fday = open(f"{out}/hip4_{day}.jsonl", "a"), day
        f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")

    while not stop or time.time() < stop:
        loop = time.time()
        if loop - last_meta >= 60:
            meta = hl({"type": "outcomeMeta"})
            if meta:
                last_meta = loop
                live = {o["outcome"]: o for o in meta["outcomes"]}
                for oid, o in live.items():
                    if oid not in known:
                        d = parse_desc(o.get("description"))
                        known[oid] = {"t": when(d), "perp": d.get("perp") or d.get("underlying"), "sports": "scheduledStart" in d}
                        write({"k": "meta", "t": int(loop), "o": o})
                for oid in [x for x in known if x not in live]:
                    write({"k": "gone", "t": int(loop), "outcome": oid})
                    known.pop(oid)
                    last_book.pop(oid, None)
                for q in meta.get("questions", []):
                    key = ("q", q["question"], len(q.get("settledNamedOutcomes") or []))
                    if key not in last_book:
                        last_book[key] = loop
                        write({"k": "question", "t": int(loop), "q": q})

        mids = hl({"type": "allMids"}) or {}
        perps = {v["perp"] for v in known.values() if v["perp"]}
        pm = {p: mids[p] for p in perps if p in mids}
        for dex in {p.split(":")[0] for p in perps if ":" in p}:
            dm = hl({"type": "allMids", "dex": dex}) or {}
            pm.update({p: dm[p] for p in perps if p in dm})
        write({"k": "mids", "t": round(time.time(), 1), "m": {c: v for c, v in mids.items() if c.startswith("#")}, "p": pm})

        now = time.time()
        for oid, v in list(known.items()):
            t = v["t"]
            near = t is not None and (t - now < NEAR) if not v["sports"] else (t is not None and t - now < 600)
            every = 60 if near else SLOW
            if now - last_book.get(oid, 0) < every:
                continue
            coin = f"#{oid * 10}"
            b = hl({"type": "l2Book", "coin": coin})
            last_book[oid] = now
            if b and b.get("levels"):
                bids, asks = b["levels"]
                write({"k": "book", "t": round(time.time(), 1), "c": coin,
                       "b": [[x["px"], x["sz"]] for x in bids[:5]], "a": [[x["px"], x["sz"]] for x in asks[:5]]})
            time.sleep(0.15)
        if f:
            f.flush()
        time.sleep(max(0.0, 15 - (time.time() - loop)))


if __name__ == "__main__":
    main()
