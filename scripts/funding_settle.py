"""資金調達 (funding) の受け渡し時刻の前後の値動きを、公開データだけで測る。

仮説: 率の絶対値が大きい銘柄では、払う側が受け渡しの直前に建玉を閉じ、直後に建て直す。
  率が大きくプラス (買いが払う) なら、受け渡し前に下がって後に戻る。マイナスなら逆。

標準ライブラリだけ・鍵不要・読み取りだけ。キャッシュは /tmp/funding_settle/<venue>.db (sqlite)。

使い方 (順番に。どれも途中で止めても続きから取れる):
  python3 -I funding_settle.py funding binance   # 全銘柄の資金調達率の履歴 (2 年)
  python3 -I funding_settle.py btc     binance   # BTCUSDT の 1 分足 (全期間)
  python3 -I funding_settle.py klines  binance   # 対象の回の前後の 1 分足 + でたらめ用の 1 分足
  python3 -I funding_settle.py analyze binance   # 集計 (標準出力に表、/tmp/funding_settle/<venue>_result.json)
  venue は binance か bybit。

最初に決めた決まり (結果を見てから変えていない):
  期間     2024-12-13 00:00 UTC 〜 2026-12-13 00:00 UTC。前半 / 後半は 2025-12-13 で分ける
  対象     USDT 建ての無期限先物。1 回の率の絶対値が 0.1% 以上 / 0.3% 以上 / 0.5% 以上 の 3 段 (累積)
  件数の上限  0.1%〜0.3% の帯 (今回の率も前回の率も 0.3% 未満の回) が 15,000 回を超えたら、(銘柄, 時刻) のハッシュで
           15,000 回に間引く。0.3% 以上は全部。間引いたときは「0.1% 以上」が大きい率に片寄るので、帯だけの表を別に出す
  合図     (1) settled = その回の確定した率 (直前まで少し動くので、わずかに先読み)
           (2) prev    = 同じ銘柄の 1 つ前の回の率 (先読みなし)。向きも前回の符号、受け取る率は今回の実際の率
  値段     1 分足の始値。「+k 分」= 受け渡し時刻 + k 分に始まる足の始値
  売買の形 A30/A5/A1: 受け渡しの 30/5/1 分前に受け取る側で入り、+1 分で出る (率を受け取る)
           B10/B30  : +1 分に「払う側が戻ってくる向き」(率が正なら買い) で入り、+10/+30 分で出る
           C        : 60 分前に受け取る側の向きで入り、1 分前に出る (率は受け取らない。前の下げだけ)
  費用     taker_open  = 成行 0.05% x 往復、始値で約定
           taker_worst = 成行 0.05% x 往復、入る足・出る足の不利な端 (買いは高値、売りは安値) で約定
           maker       = 指値 0.02% x 往復、始値で約定したと仮定 (約定しない場合は見ていない)
  でたらめ near = 同じ銘柄の 120 分前を中心にした同じ長さ (同じ日・同じ地合い。1 時間ごとの銘柄は除く)
           rand = 同じ銘柄・同じ月の、受け渡しでない時刻 (時が 4 で割って 2 余る正時。1 時間ごとの銘柄は毎時 30 分)
"""
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import random
import sqlite3
import statistics as st
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

MIN, H, DAY = 60_000, 3600_000, 86400_000
T_START = int(dt.datetime(2024, 12, 13, tzinfo=dt.timezone.utc).timestamp() * 1000)
T_END = int(dt.datetime(2026, 12, 13, tzinfo=dt.timezone.utc).timestamp() * 1000)
T_HALF = int(dt.datetime(2025, 12, 13, tzinfo=dt.timezone.utc).timestamp() * 1000)
THRS = (0.001, 0.003, 0.005)
BAND_CAP = 15000
PRE, POST = 180, 60  # 回ごとに取る足: T-180 分 〜 T+60 分
OFFS = (-60, -30, -10, -5, -1, 0, 1, 5, 10, 30, 60)
SEGS = list(zip(OFFS[:-1], OFFS[1:]))
STRATS = {  # 名前: (向き = d * 率の符号, 入る分, 出る分, 率を受け取るか)
    "A30": (-1, -30, 1, True), "A5": (-1, -5, 1, True), "A1": (-1, -1, 1, True),
    "B10": (1, 1, 10, False), "B30": (1, 1, 30, False), "C": (-1, -60, -1, False),
}
FEE_T, FEE_M = 0.0010, 0.0004
CACHE = "/tmp/funding_settle"
UA = {"user-agent": "research", "accept": "application/json"}
_pause = [0.0]
_lock = threading.Lock()


def http(url, venue):
    for i in range(8):
        w = _pause[0] - time.time()
        if w > 0:
            time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
                used = r.headers.get("x-mbx-used-weight-1m")
                if used and int(used) > 1900:
                    _pause[0] = (int(time.time()) // 60 + 1) * 60 + 1
                j = json.load(r)
            if venue == "bybit" and isinstance(j, dict) and j.get("retCode") == 10006:
                time.sleep(3 + 2 * i)
                continue
            return j
        except urllib.error.HTTPError as e:
            if e.code in (403, 418, 429):
                _pause[0] = time.time() + 30 * (i + 1)
            elif e.code in (400, 404):
                return None
            else:
                time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    raise RuntimeError("fetch failed: " + url)


def db(venue):
    os.makedirs(CACHE, exist_ok=True)
    c = sqlite3.connect(f"{CACHE}/{venue}.db", timeout=120)
    c.execute("create table if not exists fund(sym text, t integer, rate real, mark real, primary key(sym, t))")
    c.execute("create table if not exists kl(sym text, t0 integer, n integer, blob text, primary key(sym, t0, n))")
    c.execute("create table if not exists btc(t integer primary key, o real)")
    c.execute("create table if not exists meta(k text primary key, v text)")
    return c


# ---------- 資金調達率の履歴 ----------
def raw(url):
    """バイト列を返す。404 は None。"""
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "research"}), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    raise RuntimeError("fetch failed: " + url)


def funding_binance(c):
    """月ごとの公開アーカイブ (data.binance.vision) から取り、今月ぶんだけ API で足す。
    API の /fapi/v1/fundingRate は 1 回 200 件を超えると途中から 403 になり、銘柄なしで 200 件ずつだと
    同じ時刻の行が 200 件を超えて取りこぼすので、長い期間には使わない。"""
    V = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
    pre, syms, marker = "data/futures/um/monthly/fundingRate/", [], ""
    while True:
        x = raw(f"{V}?delimiter=/&prefix={pre}&marker={marker}").decode()
        syms += [t.split("</Prefix>")[0][len(pre):-1] for t in x.split("<CommonPrefixes><Prefix>")[1:]]
        if "<IsTruncated>true" not in x:
            break
        marker = x.split("<NextMarker>")[1].split("</NextMarker>")[0]
    syms = sorted(s for s in set(syms) if s.endswith("USDT"))
    months, y, m = [], 2024, 12
    while (y, m) < (2026, 12):
        months.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    done = {r[0] for r in c.execute("select k from meta where k like 'fv:%'")}
    jobs = [(s, mo) for s in syms for mo in months if f"fv:{s}:{mo}" not in done]
    print("archive symbols", len(syms), "files to try", len(jobs), flush=True)

    def one(job):
        import io
        import zipfile
        s, mo = job
        q = urllib.parse.quote(s)
        b = raw(f"https://data.binance.vision/{pre}{q}/{q}-fundingRate-{mo}.zip")
        if b is None:
            return job, []
        z = zipfile.ZipFile(io.BytesIO(b))
        out = []
        for line in z.read(z.namelist()[0]).decode().splitlines():
            f = line.split(",")
            if f[0].isdigit():
                out.append((s, int(f[0]), float(f[2]), 0.0))
        return job, out

    with cf.ThreadPoolExecutor(8) as ex:
        for i, (job, out) in enumerate(ex.map(one, jobs)):
            c.executemany("insert or ignore into fund values(?,?,?,?)", out)
            c.execute("insert or replace into meta values(?, '1')", (f"fv:{job[0]}:{job[1]}",))
            if i % 500 == 0:
                c.commit()
                print(i, job, len(out), flush=True)
    c.commit()
    # 今月ぶん (アーカイブにまだ無い) は API で銘柄ごとに 200 件ずつ
    dec = int(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    live = {r[0] for r in c.execute("select distinct sym from fund where t >= ?", (dec - 3 * DAY,))}
    ei = http("https://fapi.binance.com/fapi/v1/exchangeInfo", "binance")
    live |= {x["symbol"] for x in ei["symbols"] if x["contractType"] == "PERPETUAL" and x["quoteAsset"] == "USDT"}
    done = {r[0] for r in c.execute("select k from meta where k like 'fa:%'")}
    for i, s in enumerate(sorted(live)):
        if "fa:" + s in done:
            continue
        t = dec
        while t < T_END:
            r = http(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={urllib.parse.quote(s)}&startTime={t}&endTime={T_END}&limit=200", "binance")
            time.sleep(0.62)  # 500 回 / 5 分 の枠
            if not r:
                break
            c.executemany("insert or replace into fund values(?,?,?,?)", [
                (x["symbol"], x["fundingTime"], float(x["fundingRate"]), float(x.get("markPrice") or 0)) for x in r])
            if len(r) < 200:
                break
            t = r[-1]["fundingTime"] + 1
        c.execute("insert or replace into meta values(?, '1')", ("fa:" + s,))
        c.commit()
        if i % 50 == 0:
            print("api", i, s, flush=True)


def funding_bybit(c):
    syms = []
    for status in ("Trading", "Closed"):
        cur = ""
        while True:
            j = http(f"https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000&status={status}&cursor={cur}", "bybit")
            if not j or not j.get("result"):
                break
            syms += [x["symbol"] for x in j["result"]["list"] if x.get("contractType") == "LinearPerpetual" and x["symbol"].endswith("USDT")]
            cur = j["result"].get("nextPageCursor") or ""
            if not cur:
                break
    syms = sorted(set(syms))
    done = {r[0] for r in c.execute("select k from meta where k like 'fd:%'")}
    print("bybit symbols", len(syms), "done", len(done), flush=True)

    def one(sym):
        out, e = [], T_END
        while e > T_START:
            j = http(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={T_START}&endTime={e}&limit=200", "bybit")
            time.sleep(0.1)
            rows = (j or {}).get("result", {}).get("list") or []
            if not rows:
                break
            out += [(sym, int(x["fundingRateTimestamp"]), float(x["fundingRate"]), 0.0) for x in rows]
            e = min(int(x["fundingRateTimestamp"]) for x in rows) - 1
            if len(rows) < 200:
                break
        return sym, out

    with cf.ThreadPoolExecutor(4) as ex:
        for i, (sym, out) in enumerate(ex.map(one, [s for s in syms if "fd:" + s not in done])):
            c.executemany("insert or replace into fund values(?,?,?,?)", out)
            c.execute("insert or replace into meta values(?, '1')", ("fd:" + sym,))
            c.commit()
            if i % 20 == 0:
                print(i, sym, len(out), flush=True)


# ---------- 1 分足 ----------
def kl_fetch(venue, sym, t0, n):
    """t0 から n 本。[[o,h,l,c] か None] を n 個。"""
    if venue == "binance":
        r = http(f"https://fapi.binance.com/fapi/v1/klines?symbol={urllib.parse.quote(sym)}&interval=1m&startTime={t0}&limit={n}", venue)
        rows = [(x[0], x[1], x[2], x[3], x[4]) for x in (r or [])]
    else:
        j = http(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={urllib.parse.quote(sym)}&interval=1&start={t0}&end={t0 + (n - 1) * MIN}&limit={n}", venue)
        rows = [(int(x[0]), x[1], x[2], x[3], x[4]) for x in ((j or {}).get("result", {}).get("list") or [])]
    out = [None] * n
    for t, o, h, l, cl in rows:
        i = (t - t0) // MIN
        if 0 <= i < n and (t - t0) % MIN == 0:
            out[i] = [float(o), float(h), float(l), float(cl)]
    return out


def btc_fetch(c, venue):
    row = c.execute("select max(t) from btc").fetchone()
    s = (row[0] + MIN) if row and row[0] else T_START - PRE * MIN
    end = T_END + 2 * H
    step = 1500 if venue == "binance" else 1000
    while s < end:
        bars = kl_fetch(venue, "BTCUSDT", s, step)
        c.executemany("insert or replace into btc values(?,?)", [(s + i * MIN, b[0]) for i, b in enumerate(bars) if b])
        c.commit()
        s += step * MIN
        time.sleep(0.25 if venue == "binance" else 0.1)
        if (s // MIN) % 30000 < step:
            print("btc", dt.datetime.fromtimestamp(s / 1000, dt.timezone.utc).isoformat()[:16], flush=True)


# ---------- 対象の回 ----------
def load_events(c):
    """全銘柄の履歴から対象の回を作る。戻り値: (events, 全回数, 銘柄数)"""
    per = {}
    for sym, t, rate, mark in c.execute("select sym, t, rate, mark from fund where t >= ? and t < ? order by sym, t", (T_START, T_END)):
        tm = round(t / MIN) * MIN
        if sym not in per or per[sym][-1][0] != tm:
            per.setdefault(sym, []).append((tm, rate, mark))
        elif mark:
            per[sym][-1] = (tm, rate, mark)
    evs, total = [], 0
    for sym, rows in per.items():
        total += len(rows)
        last = rows[-1][0]
        ended = last < T_END - 2 * DAY
        for i, (t, r, mark) in enumerate(rows):
            gap = (t - rows[i - 1][0]) / H if i else None
            prev = rows[i - 1][1] if i and gap <= 8.5 else None
            if abs(r) < THRS[0] and (prev is None or abs(prev) < THRS[0]):
                continue
            hh = int(hashlib.md5(f"{sym}{t}".encode()).hexdigest()[:8], 16)
            evs.append(dict(sym=sym, t=t, r=r, prev=prev, mark=mark, gap=gap, hash=hh,
                            near_end=ended and last - t < 7 * DAY))
    # 0.1〜0.3% の帯 (どちらの合図でも 0.3% 未満) が多すぎたら間引く
    band = [e for e in evs if max(abs(e["r"]), abs(e["prev"] or 0)) < THRS[1]]
    keep_frac = 1.0
    if len(band) > BAND_CAP:
        cut = sorted(e["hash"] for e in band)[BAND_CAP]
        keep_frac = BAND_CAP / len(band)
        evs = [e for e in evs if max(abs(e["r"]), abs(e["prev"] or 0)) >= THRS[1] or e["hash"] < cut]
    for e in evs:
        rng = random.Random(e["hash"])
        d0 = dt.datetime.fromtimestamp(e["t"] / 1000, dt.timezone.utc)
        m0 = int(dt.datetime(d0.year, d0.month, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        m1 = int(dt.datetime(d0.year + d0.month // 12, d0.month % 12 + 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        first, last = per[e["sym"]][0][0], per[e["sym"]][-1][0]
        lo, hi = max(m0, first, T_START), min(m1, last, T_END)
        e["one_h"] = e["gap"] is not None and e["gap"] <= 1.5
        e["tp"] = None
        for _ in range(50):
            if hi - lo < 12 * H:
                break
            hr = rng.randrange(lo // H, hi // H)
            tp = hr * H + (30 * MIN if e["one_h"] else 0)
            if (e["one_h"] or (hr % 24) % 4 == 2) and abs(tp - e["t"]) > 3 * H:
                e["tp"] = tp
                break
    return evs, total, len(per), keep_frac


def klines(c, venue):
    evs, total, nsym, keep = load_events(c)
    print(f"全 {total} 回・{nsym} 銘柄、対象 {len(evs)} 回 (帯の間引き率 {keep:.3f})", flush=True)
    jobs = set()
    for e in evs:
        jobs.add((e["sym"], e["t"] - PRE * MIN, PRE + POST + 1))
        if e["tp"]:
            jobs.add((e["sym"], e["tp"] - 60 * MIN, 121))
    have = set(c.execute("select sym, t0, n from kl"))
    todo = sorted(jobs - have)
    print("1 分足の取得", len(todo), "/", len(jobs), flush=True)
    with cf.ThreadPoolExecutor(12) as ex:
        for i, (job, bars) in enumerate(zip(todo, ex.map(lambda j: kl_fetch(venue, *j), todo))):
            c.execute("insert or replace into kl values(?,?,?,?)", (*job, json.dumps(bars)))
            if i % 500 == 0:
                c.commit()
                print(i, job[0], flush=True)
    c.commit()


# ---------- 集計 ----------
def stats(xs):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return dict(n=n, mean=xs[0] if xs else None, med=xs[0] if xs else None, win=None, t=None)
    m, sd = st.mean(xs), st.stdev(xs)
    return dict(n=n, mean=m, med=st.median(xs), win=sum(x > 0 for x in xs) / n, t=m / (sd / n ** 0.5) if sd else None)


def pc(x, d=3):
    return "   n/a" if x is None else f"{x * 100:+.{d}f}%"


def measure(bars, ci, s, btc, tc, fund_r):
    """bars[ci] が中心 (受け渡し時刻) の足。s = 合図の符号。戻り値 None = 足が欠けている。"""
    need = set(OFFS)
    if any(ci + k < 0 or ci + k >= len(bars) or bars[ci + k] is None for k in need):
        return None
    P = lambda k: bars[ci + k][0]
    B = lambda k: btc.get(tc + k * MIN)
    out = {"seg": {}, "segb": {}, "st": {}}
    for a, b in SEGS:
        x = s * (P(b) / P(a) - 1)
        out["seg"][(a, b)] = x
        out["segb"][(a, b)] = x - s * (B(b) / B(a) - 1) if B(a) and B(b) else None
    for name, (dd, kin, kout, recv) in STRATS.items():
        d = dd * s
        gross = d * (P(kout) / P(kin) - 1)
        bi, bo = bars[ci + kin], bars[ci + kout]
        pin = bi[1] if d > 0 else bi[2]
        pout = bo[2] if d > 0 else bo[1]
        worst = d * (pout / pin - 1)
        fund = -d * fund_r if recv else 0.0
        bt = d * (B(kout) / B(kin) - 1) if B(kin) and B(kout) else None
        out["st"][name] = dict(gross=gross, worst=worst, fund=fund, gross_b=None if bt is None else gross - bt)
    return out


def analyze(c, venue):
    evs, total, nsym, keep = load_events(c)
    btc = dict(c.execute("select t, o from btc"))
    kl = {}
    for sym, t0, n, blob in c.execute("select sym, t0, n, blob from kl"):
        kl[(sym, t0, n)] = blob
    res = {"venue": venue, "total_settlements": total, "symbols": nsym, "events": len(evs), "band_keep": keep}
    print(f"# {venue}: 全 {total} 回・{nsym} 銘柄。対象 (どちらかの合図で 0.1% 以上) {len(evs)} 回、帯の間引き率 {keep:.3f}")
    print(f"BTC の 1 分足 {len(btc)} 本")
    rows, nomiss = [], 0
    for e in evs:
        blob = kl.get((e["sym"], e["t"] - PRE * MIN, PRE + POST + 1))
        if not blob:
            nomiss += 1
            continue
        bars = json.loads(blob)
        e["bars"] = bars
        e["pl"] = json.loads(kl[(e["sym"], e["tp"] - 60 * MIN, 121)]) if e["tp"] and (e["sym"], e["tp"] - 60 * MIN, 121) in kl else None
        rows.append(e)
    print(f"足が取れていない回: {nomiss}")
    res["no_kline"] = nomiss
    month = lambda t: dt.datetime.fromtimestamp(t / 1000, dt.timezone.utc).strftime("%Y-%m")

    for sig in ("settled", "prev"):
        # ">=0.1%(混)" は 0.3% 以上の全部 + 間引いた帯なので、大きい率に片寄る。帯だけの "0.1-0.3%" を別に出す
        for thr, band in ((THRS[0], True), (THRS[0], False), (THRS[1], False), (THRS[2], False)):
            key = f"{sig} 0.1-0.3%(帯・間引き後)" if band else f"{sig}>={thr * 100:.1f}%" + ("(混)" if thr == THRS[0] and keep < 1 else "")
            sel, dropped = [], 0
            for e in rows:
                v = e["r"] if sig == "settled" else e["prev"]
                if v is None or abs(v) < thr:
                    continue
                if band and max(abs(e["r"]), abs(e["prev"] or 0)) >= THRS[1]:
                    continue
                s = 1 if v > 0 else -1
                m = measure(e["bars"], PRE, s, btc, e["t"], e["r"])
                if m is None:
                    dropped += 1
                    continue
                near = None if e["one_h"] else measure(e["bars"], PRE - 120, s, btc, e["t"] - 120 * MIN, 0.0)
                rnd = measure(e["pl"], 60, s, btc, e["tp"], 0.0) if e["pl"] else None
                sel.append((e, s, m, near, rnd))
            n = len(sel)
            if n < 5:
                print(f"\n## {key}: {n} 回 (少なすぎ)")
                continue
            syms = {}
            for x in sel:
                syms.setdefault(x[0]["sym"], []).append(x)
            top = sorted(((len(v), k) for k, v in syms.items()), reverse=True)[:10]
            pos = sum(x[1] > 0 for x in sel)
            out = dict(n=n, symbols=len(syms), pos_rate=pos, one_h=sum(x[0]["one_h"] for x in sel),
                       near_end=sum(x[0]["near_end"] for x in sel), top10_share=sum(k for k, _ in top) / n,
                       top10=[(s_, k) for k, s_ in top], seg={}, strat={})
            print(f"\n## {key}: {n} 回・{len(syms)} 銘柄 (率が正 {pos} / 負 {n - pos}、1 時間ごとの回 {out['one_h']}、"
                  f"終了前 7 日の回 {out['near_end']}、上位 10 銘柄で {out['top10_share']:.0%})")
            out["dropped_missing_bars"] = dropped
            print(f"  前後 60 分の足が欠けて外した回: {dropped}")
            print("  多い銘柄:", ", ".join(f"{s_}:{k}" for k, s_ in top))
            ab = [abs(x[0]["r"]) for x in sel]
            print(f"  実際の率の絶対値: 平均 {pc(st.mean(ab))} 中央値 {pc(st.median(ab))}")
            mk = [abs(x[0]["mark"] / x[0]["bars"][PRE][0] - 1) for x in sel if x[0]["mark"]]
            if mk:
                mk.sort()
                out["mark_gap"] = dict(n=len(mk), med=st.median(mk), p95=mk[int(len(mk) * 0.95)], max=mk[-1])
                print(f"  マーク価格 (履歴の値) と受け渡し時刻の足の始値のずれ: 中央値 {pc(out['mark_gap']['med'])} "
                      f"95% 点 {pc(out['mark_gap']['p95'])} 最大 {pc(mk[-1])} ({len(mk)} 回)")
            print("  区間ごとの値動き (率の符号にそろえた。正 = 率が正のとき上がった)")
            print("  区間        | 平均    中央値  勝率 |BTC引き平均 中央値| near 平均  中央値 | rand 平均  中央値")
            for sg in SEGS:
                a = stats([x[2]["seg"][sg] for x in sel])
                b = stats([x[2]["segb"][sg] for x in sel])
                p1 = stats([x[3]["seg"][sg] for x in sel if x[3]])
                p2 = stats([x[4]["seg"][sg] for x in sel if x[4]])
                out["seg"][f"{sg[0]}..{sg[1]}"] = dict(ev=a, btc_adj=b, near=p1, rand=p2)
                print(f"  {sg[0]:+4d}〜{sg[1]:+4d}  | {pc(a['mean'])} {pc(a['med'])} {a['win']:.0%} | {pc(b['mean'])} {pc(b['med'])} "
                      f"| {pc(p1['mean'])} {pc(p1['med'])} | {pc(p2['mean'])} {pc(p2['med'])}")
            print(f"  でたらめの件数: near {sum(1 for x in sel if x[3])}、rand {sum(1 for x in sel if x[4])}")
            print("  売買の形 (1 回あたり)")
            for name in STRATS:
                g = [x[2]["st"][name]["gross"] for x in sel]
                gb = [x[2]["st"][name]["gross_b"] for x in sel]
                f = [x[2]["st"][name]["fund"] for x in sel]
                w = [x[2]["st"][name]["worst"] for x in sel]
                n_to = [a + b - FEE_T for a, b in zip(g, f)]
                n_tw = [a + b - FEE_T for a, b in zip(w, f)]
                n_mk = [a + b - FEE_M for a, b in zip(g, f)]
                gf = [a + b for a, b in zip(g, f)]
                top3 = sorted(n_to)[:-3]
                bysym = [st.mean(x[2]["st"][name]["gross"] + x[2]["st"][name]["fund"] for x in v) for v in syms.values()]
                bym = {}
                for x, v in zip(sel, gf):
                    bym.setdefault(month(x[0]["t"]), []).append(v)
                mm = [st.mean(v) for v in bym.values()]
                h1 = [v for x, v in zip(sel, gf) if x[0]["t"] < T_HALF]
                h2 = [v for x, v in zip(sel, gf) if x[0]["t"] >= T_HALF]
                ne = [v for x, v in zip(sel, gf) if not x[0]["near_end"]]
                no1h = [v for x, v in zip(sel, gf) if not x[0]["one_h"]]
                nr = stats([x[3]["st"][name]["gross"] for x in sel if x[3]])
                rd = stats([x[4]["st"][name]["gross"] for x in sel if x[4]])
                nrw = stats([x[3]["st"][name]["worst"] for x in sel if x[3]])
                o = dict(gross=stats(g), gross_btc_adj=stats(gb), fund=stats(f), gross_plus_fund=stats(gf),
                         net_taker_open=stats(n_to), net_taker_worst=stats(n_tw), net_maker=stats(n_mk),
                         net_taker_open_ex_top3=st.mean(top3), sym_mean=stats(bysym),
                         months_pos=sum(v > 0 for v in mm), months=len(mm), half1=stats(h1), half2=stats(h2),
                         ex_near_end=stats(ne), ex_one_h=stats(no1h), placebo_near=nr, placebo_rand=rd, placebo_near_worst=nrw,
                         worst=stats(w))
                out["strat"][name] = o
                print(f"  [{name}] 値動き 平均 {pc(o['gross']['mean'])} 中央値 {pc(o['gross']['med'])} 勝率 {o['gross']['win']:.0%} "
                      f"(BTC 引き {pc(o['gross_btc_adj']['mean'])}) / 率の受け取り 平均 {pc(o['fund']['mean'])}")
                print(f"        値動き+率 平均 {pc(o['gross_plus_fund']['mean'])} 中央値 {pc(o['gross_plus_fund']['med'])} t={o['gross_plus_fund']['t']:.1f}"
                      f" | でたらめの値動き near {pc(nr['mean'])} (中央値 {pc(nr['med'])}) rand {pc(rd['mean'])} (中央値 {pc(rd['med'])})")
                print(f"        費用後: 成行・始値 平均 {pc(o['net_taker_open']['mean'])} 中央値 {pc(o['net_taker_open']['med'])} 勝率 {o['net_taker_open']['win']:.0%}"
                      f" | 成行・不利な端 平均 {pc(o['net_taker_worst']['mean'])} 中央値 {pc(o['net_taker_worst']['med'])} 勝率 {o['net_taker_worst']['win']:.0%}"
                      f" | 指値 平均 {pc(o['net_maker']['mean'])} 中央値 {pc(o['net_maker']['med'])} 勝率 {o['net_maker']['win']:.0%}")
                print(f"        点検 (値動き+率、費用前。上位 3 回除きだけ成行・始値の費用後): 上位 3 回除き {pc(o['net_taker_open_ex_top3'])}"
                      f" | 銘柄ごとの平均の平均 {pc(o['sym_mean']['mean'])} (正の銘柄 {o['sym_mean']['win'] or 0:.0%}, t={o['sym_mean']['t'] or 0:.1f})"
                      f" | 正の月 {o['months_pos']}/{o['months']}"
                      f" | 前半 {pc(o['half1']['mean'])} (n={o['half1']['n']}) 後半 {pc(o['half2']['mean'])} (n={o['half2']['n']})"
                      f" | 終了前 7 日を除く {pc(o['ex_near_end']['mean'])} (n={o['ex_near_end']['n']})"
                      f" | 1 時間ごとを除く {pc(o['ex_one_h']['mean'])} (n={o['ex_one_h']['n']})")
            res[key] = out
    json.dump(res, open(f"{CACHE}/{venue}_result.json", "w"), ensure_ascii=False, indent=1, default=str)


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("binance", "bybit"):
        sys.exit(__doc__)
    cmd, venue = sys.argv[1:]
    c = db(venue)
    if cmd == "funding":
        (funding_binance if venue == "binance" else funding_bybit)(c)
    elif cmd == "btc":
        btc_fetch(c, venue)
    elif cmd == "klines":
        klines(c, venue)
    elif cmd == "analyze":
        analyze(c, venue)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
