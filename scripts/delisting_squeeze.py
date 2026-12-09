"""Binance の上場廃止告知のあと、perp を売って踏み上げられた銘柄と、そうでない銘柄を
「告知の時点で分かる」材料で比べる。読み取りだけ、公開 API だけ、鍵不要。

入力: delisting_short.py の出力 JSON (rows[].bn に強制決済までの perp の騰落率 ret がある)
使い方: python3 -I delisting_squeeze.py out.json > squeeze.json

告知の時点で分かる材料 (どれも告知の時刻より前、または告知を含む 1 時間足まで):
- pre_fund: 告知の直前に確定した資金調達率 (fapi/v1/fundingRate)
- qv24: 告知の前 24 時間の perp の出来高 (USDT、fapi/v1/klines の quote volume)
- ret7d: 告知の前 7 日の騰落率 (perp 1 時間足の終値)
- drop1h: 告知を含む 1 時間足の騰落率 (前の足の終値 → その足の終値。売りを入れる値)
- oi: 告知の前の建玉 (futures/data/openInterestHist。直近 30 日しか無いので、多くは取れない)
"""
import json
import statistics
import sys
import time
import urllib.request

H = 3600_000
UA = {"User-Agent": "research"}


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(1 + i)
    print("fail", url, err, file=sys.stderr)
    return None


def feats(sym, ann):
    s = sym + "USDT"
    hour = ann // H * H
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1h"
            f"&startTime={hour - 168 * H}&endTime={hour}&limit=200") or []
    bars = {int(b[0]): b for b in k}
    out = {}
    cur, prev = bars.get(hour), bars.get(hour - H)
    if cur and prev:
        out["drop1h"] = float(cur[4]) / float(prev[4]) - 1
    w = [bars[t] for t in range(hour - 24 * H, hour, H) if t in bars]
    out["qv24"] = sum(float(b[7]) for b in w) if w else None
    old = bars.get(hour - 168 * H)
    if old and prev:
        out["ret7d"] = float(prev[4]) / float(old[4]) - 1
    f = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}"
            f"&startTime={ann - 24 * H}&endTime={ann}&limit=10") or []
    if f:
        out["pre_fund"] = float(f[-1]["fundingRate"])
    oi = get(f"https://fapi.binance.com/futures/data/openInterestHist?symbol={s}"
             f"&period=1h&endTime={ann}&limit=1", tries=1)  # 30 日より前は 400
    if isinstance(oi, list) and oi and abs(int(oi[-1]["timestamp"]) - ann) < 2 * H:
        out["oi_usd"] = float(oi[-1]["sumOpenInterestValue"])
    else:
        out["oi_usd"] = None
    time.sleep(0.3)
    return out


def main():
    d = json.load(open(sys.argv[1]))
    rows = []
    for r in d["rows"]:
        bn = r.get("bn")
        if not bn or bn["ret"] == 0.0:  # QUICK・IDEX: 値が動かず出来高 0
            continue
        x = {"sym": r["sym"], "ann": r["ann"], "ret_to_settle": bn["ret"]}
        x.update(feats(r["sym"], r["ann"]))
        x["oi_over_qv"] = (x["oi_usd"] / x["qv24"]) if x.get("oi_usd") and x.get("qv24") else None
        rows.append(x)
        print(x, file=sys.stderr)

    def grp(name, pred):
        g = [x for x in rows if pred(x)]
        res = {"n": len(g), "syms": [x["sym"] for x in g]}
        for k in ("pre_fund", "qv24", "ret7d", "drop1h"):
            v = [x[k] for x in g if x.get(k) is not None]
            if v:
                res[k] = {"median": statistics.median(v), "min": min(v), "max": max(v)}
        return name, res

    summary = dict([
        grp("squeezed(ret>+20%)", lambda x: x["ret_to_settle"] > 0.20),
        grp("flat(-20%..+20%)", lambda x: -0.20 <= x["ret_to_settle"] <= 0.20),
        grp("fell(ret<-20%)", lambda x: x["ret_to_settle"] < -0.20),
    ])
    json.dump({"fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "rows": rows, "summary": summary}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
