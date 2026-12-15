"""Polymarket の決着済み市場と、その約定の履歴を集める (読むだけ)。

使い方:
  python3 polymarket_near_certain_fetch.py <出力先のフォルダ> <開始日 YYYY-MM-DD> <終了日 YYYY-MM-DD> [出来高の下限]

- 市場: gamma API の /markets/keyset。closed=true で、endDate が期間内、出来高が下限以上。
- 約定: data API の /v2/trades?condition=<conditionId>。新しい順に、1 市場あたり最大 MAX_TRADES 件。
- 途中で止めても、同じ引数でもう一度動かせば続きから取る。
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

G = "https://gamma-api.polymarket.com"
D = "https://data-api.polymarket.com"
MAX_TRADES = 5000
KEEP = ("id", "slug", "question", "conditionId", "endDate", "startDate", "closedTime", "eventStartTime",
        "volumeNum", "outcomes", "outcomePrices", "clobTokenIds", "feeType", "feeSchedule", "feesEnabled",
        "negRisk", "orderPriceMinTickSize", "holdingRewardsEnabled", "automaticallyResolved",
        "umaResolutionStatuses", "resolvedBy")


def get(url, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=40) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (400, 404, 410, 422):
                raise
            time.sleep(1.5 * (i + 1))
        except Exception:
            time.sleep(1.5 * (i + 1))
    raise RuntimeError("取れない: " + url[:120])


def fetch_markets(start, end, vmin):
    out, cursor = [], None
    while True:
        q = {"closed": "true", "limit": 500, "end_date_min": start + "T00:00:00Z",
             "end_date_max": end + "T00:00:00Z", "volume_num_min": vmin}
        if cursor:
            q["after_cursor"] = cursor
        r = get(f"{G}/markets/keyset?" + urllib.parse.urlencode(q))
        ms = r.get("markets") or []
        for m in ms:
            row = {k: m.get(k) for k in KEEP}
            ev = (m.get("events") or [{}])[0]
            row["eventId"] = ev.get("id")
            row["eventSlug"] = ev.get("slug")
            out.append(row)
        cursor = r.get("next_cursor")
        print(f"  市場 {len(out)}", file=sys.stderr, flush=True)
        if not cursor or not ms:
            return out


def fetch_trades(cid):
    rows, off = [], 0
    while off < MAX_TRADES:
        r = get(f"{D}/v2/trades?condition={cid}&limit=1000&offset={off}")
        d = r.get("data") or []
        rows += [(t["timestamp"], t["outcome_index"], t["side"], t["price"], t["size"], t["proxy_wallet"][-6:]) for t in d]
        if not (r.get("pagination") or {}).get("has_more") or not d:
            break
        off += len(d)
    return rows


def main():
    out, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
    vmin = float(sys.argv[4]) if len(sys.argv) > 4 else 500
    os.makedirs(out + "/trades", exist_ok=True)
    mpath = f"{out}/markets_{start}_{end}.json"
    if os.path.exists(mpath):
        markets = json.load(open(mpath))
    else:
        markets = fetch_markets(start, end, vmin)
        json.dump(markets, open(mpath, "w"))
    print("市場の数:", len(markets), file=sys.stderr)

    todo = [m for m in markets if not os.path.exists(f"{out}/trades/{m['conditionId']}.json")]

    def work(m):
        try:
            rows = fetch_trades(m["conditionId"])
        except Exception as e:  # 取れなかった市場は印だけ残して先へ
            rows = {"error": str(e)[:200]}
        json.dump(rows, open(f"{out}/trades/{m['conditionId']}.json", "w"))

    done = 0
    with ThreadPoolExecutor(6) as ex:
        for _ in ex.map(work, todo):
            done += 1
            if done % 500 == 0:
                print(f"  約定 {done}/{len(todo)}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
