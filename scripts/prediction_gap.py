"""Polymarket と Hyperliquid HIP-4 の「同じ試合の勝敗」の価格差を測る (読み取りだけ・鍵不要)。

使い方: python3 -I prediction_gap.py [--days 3] [--step 15]

- HL: info API の outcomeMeta から NBA / NFL の勝敗 (template:sportsContestWinner) を拾う。
  銘柄名は "#<outcome*10+side>" (side 0 = participantA)。価格は candleSnapshot の終値。
- Polymarket: gamma API の tag_slug=nba / nfl の未決着イベントから moneyline を拾い、
  clob の /prices-history で履歴、/book で今の板。
- 同じ試合 = 両チームが一致し、開始時刻の差が 2 時間以内。
- 差 = HL の participantA の値 − Polymarket の同じチームの値 (0〜1、1 = 100 セント)。
"""
import json
import sys
import time
import urllib.parse
import urllib.request

HL = "https://api.hyperliquid.xyz/info"
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
UA = {"User-Agent": "research"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def hl(body):
    req = urllib.request.Request(HL, data=json.dumps(body).encode(),
                                 headers={**UA, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def parse_desc(s):
    out = {}
    for part in s.split("|"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k] = v
    return out


def ts_hl(s):  # 20261211-0000 (UTC)
    return time.mktime(time.strptime(s, "%Y%m%d-%H%M")) - time.timezone


def ts_pm(s):  # 2026-12-11 00:00:00+00
    return time.mktime(time.strptime(s[:19], "%Y-%m-%d %H:%M:%S")) - time.timezone


def hl_games():
    meta = hl({"type": "outcomeMeta"})
    games = []
    for o in meta["outcomes"]:
        if o["name"] != "template:sportsContestWinner":
            continue
        d = parse_desc(o["description"])
        if d.get("competition") not in ("NBA", "NFL"):
            continue
        games.append({"outcome": o["outcome"], "league": d["competition"],
                      "a": d["participantA"], "b": d["participantB"],
                      "start": ts_hl(d["scheduledStart"])})
    return meta, games


def pm_games():
    out = []
    for tag in ("nba", "nfl"):
        for off in range(0, 400, 50):
            evs = get(f"{GAMMA}/events?tag_slug={tag}&closed=false&limit=50&offset={off}")
            if not evs:
                break
            for e in evs:
                for m in e.get("markets", []):
                    if m.get("sportsMarketType") != "moneyline" or not m.get("gameStartTime"):
                        continue
                    if m.get("slug") != e.get("slug"):
                        continue
                    out.append({"slug": e["slug"], "title": e["title"],
                                "restricted": e.get("restricted"),
                                "names": json.loads(m["outcomes"]),
                                "tokens": json.loads(m["clobTokenIds"]),
                                "start": ts_pm(m["gameStartTime"]),
                                "fee": m.get("feeSchedule"),
                                "liq": float(m.get("liquidity") or 0)})
            time.sleep(0.3)
    return out


def match(h, pms):
    for p in pms:
        if abs(p["start"] - h["start"]) > 7200:
            continue
        ia = [i for i, n in enumerate(p["names"]) if h["a"].endswith(n)]
        ib = [i for i, n in enumerate(p["names"]) if h["b"].endswith(n)]
        if len(ia) == 1 and len(ib) == 1 and ia != ib:
            return p, ia[0]
    return None, None


def hl_series(coin, start, end, step):
    iv = {5: "5m", 15: "15m", 60: "1h"}[step]
    cs = hl({"type": "candleSnapshot", "req": {"coin": coin, "interval": iv,
                                               "startTime": int(start * 1000), "endTime": int(end * 1000)}})
    return {int(c["t"]) // 1000: (float(c["c"]), float(c["v"])) for c in cs}


def pm_series(token, start, end, step):
    q = urllib.parse.urlencode({"market": token, "startTs": int(start), "endTs": int(end), "fidelity": step})
    h = get(f"{CLOB}/prices-history?{q}").get("history", [])
    return [(int(x["t"]), float(x["p"])) for x in h]


def best(book, side):
    lv = book.get(side) or []
    if not lv:
        return None
    px = [float(x["px"] if "px" in x else x["price"]) for x in lv]
    return max(px) if side in ("bids",) else min(px)


def main():
    days = 3
    step = 15
    args = sys.argv[1:]
    if "--days" in args:
        days = float(args[args.index("--days") + 1])
    if "--step" in args:
        step = int(args[args.index("--step") + 1])
    now = time.time()
    start = now - days * 86400
    meta, hg = hl_games()
    pms = pm_games()
    print(f"# 取得 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))}  HL 勝敗 {len(hg)} 試合 / PM moneyline {len(pms)}")
    rows = []
    for h in sorted(hg, key=lambda x: x["start"]):
        p, ip = match(h, pms)
        if not p:
            print(f"  対応なし: {h['league']} {h['a']} vs {h['b']}")
            continue
        coin = f"#{h['outcome'] * 10}"
        end = min(now, h["start"])  # 試合が始まる前まで (始まると両方とも激しく動く)
        hs = hl_series(coin, start, end, step)
        time.sleep(0.2)
        ps = pm_series(p["tokens"][ip], start, end, step)
        time.sleep(0.2)
        # Polymarket の点を step 分の箱に入れ、箱の最後の値を使う
        pbox = {}
        for t, v in ps:
            pbox[t - t % (step * 60)] = v
        # HL は出来高 0 の箱も前の終値を繰り返すので、出来高のある箱だけを数える
        gaps = []
        for t in sorted(hs):
            c, v = hs[t]
            if v <= 0:
                continue
            # HL の箱の終値は箱の終わりの値。PM は同じ箱の最後の値
            if t in pbox:
                gaps.append((t, c - pbox[t]))
        # 今の板
        hb = hl({"type": "l2Book", "coin": coin})
        hbid = best({"bids": hb["levels"][0]}, "bids")
        hask = best({"asks": hb["levels"][1]}, "asks")
        pb = get(f"{CLOB}/book?token_id={p['tokens'][ip]}")
        pbid, pask = best(pb, "bids"), best(pb, "asks")
        time.sleep(0.2)
        # 板の上で取れる差: 片方で買って、もう片方で売る (手数料は含めない)
        cross = None
        if None not in (hbid, hask, pbid, pask):
            cross = max(pbid - hask, hbid - pask)
        rows.append((h, p, coin, gaps, (hbid, hask), (pbid, pask), cross,
                     sum(v for c, v in hs.values())))
    print()
    print("| 試合 | HL 銘柄 | 比べた箱 | 差の中央値 (セント) | |差| の 90% 点 | 2 セント超の箱 | 2 セント超の最長 (分) | 今の板 HL 買/売 | 今の板 PM 買/売 | 板どうしの交差 | HL 出来高 (枚) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    allg = []
    for h, p, coin, gaps, hbk, pbk, cross, hv in rows:
        g = [x for _, x in gaps]
        allg += g
        if g:
            sg = sorted(g)
            ag = sorted(abs(x) for x in g)
            med = sg[len(sg) // 2] * 100
            p90 = ag[int(0.9 * (len(ag) - 1))] * 100
            over = sum(1 for x in g if abs(x) > 0.02)
            # 連続: 箱が隣り合っていて、どちらも 2 セント超
            run = longest = 0
            prev = None
            for t, x in gaps:
                if abs(x) > 0.02 and prev is not None and t - prev == step * 60 and run:
                    run += 1
                elif abs(x) > 0.02:
                    run = 1
                else:
                    run = 0
                longest = max(longest, run)
                prev = t
            s = f"{len(g)} | {med:+.1f} | {p90:.1f} | {over} | {longest * step}"
        else:
            s = "0 | - | - | - | -"
        fmt = lambda a: "/".join("-" if x is None else f"{x:.3f}" for x in a)
        cr = "-" if cross is None else f"{cross * 100:+.1f}"
        print(f"| {h['a']} vs {h['b']} ({time.strftime('%m-%d %H:%M', time.gmtime(h['start']))} UTC) | `{coin}` | {s} | {fmt(hbk)} | {fmt(pbk)} | {cr} | {hv:.0f} |")
    if allg:
        ag = sorted(abs(x) for x in allg)
        print(f"\n全部: 箱 {len(ag)}、|差| の中央値 {ag[len(ag) // 2] * 100:.1f} セント、90% 点 {ag[int(0.9 * (len(ag) - 1))] * 100:.1f}、"
              f"最大 {ag[-1] * 100:.1f}、2 セント超 {sum(1 for x in ag if x > 0.02)} 箱、5 セント超 {sum(1 for x in ag if x > 0.05)} 箱")


if __name__ == "__main__":
    main()
