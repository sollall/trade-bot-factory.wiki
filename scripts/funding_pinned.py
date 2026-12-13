"""資金調達率が上限・下限に張り付いた無期限先物の、その後の値動き (公開 API だけ・鍵不要・読むだけ・標準ライブラリだけ)。

使い方:
  python3 -I funding_pinned.py            # 取得 (キャッシュがあれば使う) と集計。初回は数十分
  python3 -I funding_pinned.py --offline  # キャッシュだけで集計をやり直す (無いものは飛ばす)
キャッシュと結果: /tmp/funding_pinned/ (結果は result.json、事象の一覧は events.json)

合図 (最初に決めた 3 通りだけ。あとから足さない):
  S2a  Binance USDT 無期限 (上場廃止済み = SETTLING も含む)。8 時間あたりに直した率 (率 × 8 ÷ 間隔) の絶対値が 0.5% 以上。
       手前 7 日に 0.5% 以上の回が 1 つも無いこと。期間 2023-01-01〜月次ファイルのある最後の月まで。
       率の履歴は data.binance.vision の月次ファイル (fapi の fundingRate は 100 回ほどで 403 になり数分止められた)。
       間隔はファイルの欄ではなく、前の回との時刻の差で出す (1〜8 時間に丸める)
  S2b  同じで 1% 以上 (手前 7 日に 1% 以上の回が無い)
  S1   OKX USDT 無期限 (今ある銘柄だけ、履歴は約 3 か月)。受け渡しの間隔が前の回より短くなり 8 時間未満になった回。
       手前 7 日に S1 が無いこと。向きは、その回と 1 つ前の回のうち 8 時間換算の絶対値が大きいほうの符号
向き: 率がプラス (買いが払う) = 「プラスの張り付き」、マイナス (売りが払う) = 「マイナスの張り付き」
起点: 合図の受け渡し時刻に始まる 1 時間足の始値 (その回の率は受け取らない)。出口は +1・+4・+24・+72・+168 時間の足の始値。
       途中で上場廃止 (Binance の deliveryDate) になったら、最後に出来高のあった足の終値で出たことにする
売買の形: A = 率を受け取る側 (プラスなら売り、マイナスなら買い)。損益 = 値動き + 持つ間の率の実績 − 0.05% × 2
          B = その逆 (払う側)。損益 = −(A の値動き + 率) − 0.05% × 2
BTC 対比: (1 + 銘柄) ÷ (1 + BTC) − 1。BTC は Binance の BTCUSDT 無期限 (OKX の合図にも同じものを使う)
でたらめ: 合図 1 つにつき、同じ銘柄・同じ月 (UTC) のでたらめな時刻を 3 つ (種は固定)。向きは元の合図と同じにする
分け方: 上場から 30 日以内 / 上場廃止 (deliveryDate) の手前 14 日以内 / Binance 現物の廃止告知 (実測結果 20 節と同じ拾い方) の
        告知〜廃止日 +7 日 / Upbit の KRW 追加の公告 (6 節と同じ拾い方) の −1 日〜+7 日
"""
import collections
import concurrent.futures
import io
import json
import os
import random
import re
import statistics as st
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile

H = 3600_000
D = 24 * H
C = "/tmp/funding_pinned"
OFFLINE = "--offline" in sys.argv
START = 1672531200000  # 2023-01-01 UTC
NOW = int(time.time() * 1000) // H * H
HS = (1, 4, 24, 72, 168)
FEE = 0.001  # 0.05% × 往復
NCTRL = 3
UA = {"User-Agent": "research-script", "accept": "application/json"}


def get(url, pause=0.0, **q):
    if OFFLINE:
        return None
    u = url + ("?" + urllib.parse.urlencode(q) if q else "")
    for i in range(6):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
            if pause:
                time.sleep(pause)
            return r
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            print("  http", e.code, u[:90], file=sys.stderr, flush=True)
            time.sleep(60 if e.code in (418, 429, 403) else 3 + 3 * i)
        except Exception as e:  # noqa: BLE001
            print("  err", repr(e)[:80], u[:90], file=sys.stderr, flush=True)
            time.sleep(3 + 3 * i)
    return None


def cached(name, fn):
    p = os.path.join(C, name + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    if OFFLINE:
        return None
    v = fn()
    if v is not None:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tmp = "%s.%d.%d.tmp" % (p, os.getpid(), threading.get_ident())
        with open(tmp, "w") as fh:
            json.dump(v, fh)
        os.replace(tmp, p)
    return v


def ymd(t):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t / 1000))


# ---------- Binance ----------
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
DUMP = "data/futures/um/monthly/fundingRate/"


def getraw(u):
    if OFFLINE:
        return None
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 + 3 * i)
        except Exception:  # noqa: BLE001
            time.sleep(3 + 3 * i)
    return None


def dump_symbols():
    """公開の置き場 (data.binance.vision) に資金調達率の月次ファイルがある銘柄の一覧。"""
    def f():
        out, marker = [], ""
        while True:
            x = getraw(S3 + "?delimiter=/&prefix=" + DUMP + ("&marker=" + urllib.parse.quote(marker) if marker else ""))
            if x is None:
                return None
            x = x.decode()
            out += re.findall(r"<Prefix>" + DUMP + r"([^/<]+)/</Prefix>", x)
            m = re.search(r"<NextMarker>([^<]+)</NextMarker>", x)
            if "<IsTruncated>true" not in x or not m:
                return out
            marker = m.group(1)
    return cached("bn_dump_symbols", f) or []


def bn_funding(sym):
    """月次ファイル (2022-12 以降) から [時刻, 率]。fapi の fundingRate は 100 回ほどで 403 になり数分止められたので使わない。"""
    def f():
        x = getraw(S3 + "?delimiter=/&prefix=" + DUMP + sym + "/")
        if x is None:
            return None
        out = []
        for mth in sorted(set(re.findall(sym + r"-fundingRate-(\d{4}-\d{2})\.zip<", x.decode()))):
            if mth < "2022-12":
                continue
            z = getraw("https://data.binance.vision/%s%s/%s-fundingRate-%s.zip" % (DUMP, sym, sym, mth))
            if z is None:
                return None
            zf = zipfile.ZipFile(io.BytesIO(z))
            for ln in zf.read(zf.namelist()[0]).decode().splitlines():
                c = ln.split(",")
                if c[0].isdigit():
                    out.append([int(c[0]), float(c[2])])
        return out
    return cached("bn_dump/" + sym, f)


def bn_window(sym, t):
    """t−1 時間から 171 本の 1 時間足。{開始時刻: [始値, 高値, 安値, 終値, 出来高]}"""
    def f():
        k = get("https://fapi.binance.com/fapi/v1/klines", pause=0.06, symbol=sym, interval="1h", startTime=t - H, limit=171)
        return [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in k] if isinstance(k, list) else None
    k = cached("bn_k/%s_%d" % (sym, t), f)
    return {r[0]: r[1:] for r in k} if k else {}


def bn_btc():
    def f():
        out, s = [], START - D
        while s < NOW:
            k = get("https://fapi.binance.com/fapi/v1/klines", pause=0.3, symbol="BTCUSDT", interval="1h", startTime=s, limit=1500)
            if not k:
                break
            out += [[r[0], float(r[1])] for r in k]
            s = k[-1][0] + H
        return out
    return {r[0]: r[1] for r in (cached("bn_btc", f) or [])}


def norm(rows):
    """[(時刻, 率)] → [(丸めた時刻, 率, 間隔 (時間), 8 時間換算)]。間隔は前の回との差 (1〜8 時間に丸める)。"""
    rows = sorted((round(t / H) * H, r) for t, r in rows)
    out = []
    for i, (t, r) in enumerate(rows):
        gap = (t - rows[i - 1][0]) / H if i else (rows[1][0] - t) / H if len(rows) > 1 else 8
        gap = min(8, max(1, gap))
        out.append((t, r, gap, r * 8 / gap))
    return out


def first_cross(nr, thr):
    sig, last = [], None
    for t, r, gap, r8 in nr:
        if abs(r8) >= thr:
            if (last is None or t - last > 7 * D) and START <= t < NOW:
                sig.append((t, r8, gap))
            last = t
    return sig


# ---------- OKX ----------
def okx_funding(inst):
    def f():
        out, after = [], None
        while True:
            q = dict(instId=inst, limit=100)
            if after:
                q["after"] = after
            d = get("https://www.okx.com/api/v5/public/funding-rate-history", pause=0.22, **q)
            rows = (d or {}).get("data") if d else None
            if d is None:
                return None
            if not rows:
                return out
            out += [[int(r["fundingTime"]), float(r["realizedRate"] or r["fundingRate"])] for r in rows]
            after = rows[-1]["fundingTime"]
    return cached("okx_fr/" + inst, f)


def okx_window(inst, t):
    def f():
        out = []
        for a in (t + 170 * H, t + 70 * H):
            d = get("https://www.okx.com/api/v5/market/history-candles", pause=0.12, instId=inst, bar="1H", after=a, limit=100)
            if d is None or "data" not in d:
                return None
            out += [[int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in d["data"]]
        return out
    k = cached("okx_k/%s_%d" % (inst, t), f)
    return {r[0]: r[1:] for r in k} if k else {}


def okx_signals(rows):
    """間隔が前の回より短くなり 8 時間未満になった回 (手前 7 日に同じ合図なし)。"""
    rows = sorted((round(t / H) * H, r) for t, r in rows)
    sig, last = [], None
    for i in range(2, len(rows)):
        g, gp = rows[i][0] - rows[i - 1][0], rows[i - 1][0] - rows[i - 2][0]
        if g < gp and g < 8 * H and g > 0:
            t = rows[i][0]
            a, b = rows[i][1] * 8 * H / g, rows[i - 1][1] * 8 * H / gp
            r8 = a if abs(a) >= abs(b) else b
            if last is None or t - last > 7 * D:
                sig.append((t, r8, g / H, gp / H, a, b))
            last = t
    return sig


# ---------- 告知 ----------
def binance_delist_anns():
    def f():
        out = []
        for page in range(1, 40):
            d = get("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query", pause=0.5, type=1, catalogId=161, pageNo=page, pageSize=50)
            arts = d["data"]["catalogs"][0]["articles"] if d else []
            if not arts:
                break
            out += [[a["releaseDate"], a["title"]] for a in arts]
            if arts[-1]["releaseDate"] < START:
                break
        return out
    spot = []
    for t, title in cached("bn_anns", f) or []:
        m = re.match(r"Binance Will Delist (.+?) on (\d{4}-\d{2}-\d{2})", title)
        if m:
            end = _utc(m.group(2))
            for s in re.split(r",| and ", m.group(1)):
                if s.strip():
                    spot.append((s.strip(), t, end))
    return spot


def _utc(d):
    import calendar
    return calendar.timegm(time.strptime(d, "%Y-%m-%d")) * 1000


def upbit_anns():
    def f():
        out, page = [], 1
        while True:
            d = get("https://api-manager.upbit.com/api/v1/announcements", pause=0.3, os="web", page=page, per_page=20, category="trade")
            ns = d["data"]["notices"] if d else []
            if not ns:
                break
            out += [[n["first_listed_at"], n["title"]] for n in ns]
            if ns[-1]["first_listed_at"] < "2022-12-01":
                break
            page += 1
        return out
    import datetime as dt
    res = []
    for at, title in cached("upbit_anns", f) or []:
        if "KRW" not in title or not ("추가" in title or "신규 거래지원" in title):
            continue
        t = int(dt.datetime.fromisoformat(at).timestamp() * 1000)
        for coin in re.findall(r"\(([A-Z0-9]{2,15})\)", title):
            if coin not in ("KRW", "BTC", "USDT"):
                res.append((coin, t))
    return res


def base_of(sym):
    b = sym.replace("-USDT-SWAP", "")
    b = b[:-4] if b.endswith("USDT") else b
    return re.sub(r"^(1000000|1000|1M)", "", b)


# ---------- 事象 1 つを測る ----------
def measure(win, fr, t, sign, btc, delivery, tmax=None):
    """win: 足, fr: [(時刻, 率)] 昇順, sign: 率の符号 (+1 = 買いが払う)。A の向きは −sign。"""
    e = win.get(t)
    if not e or e[4] <= 0 or e[0] <= 0 or t not in btc:
        return None
    p0, dirA = e[0], -sign
    rec = {"ret": {}, "btc": {}, "A": {}, "B": {}, "up": {}, "dn": {}, "fund": {}, "settled": False}
    for h in HS:
        te = t + h * H
        if te > (tmax or NOW):
            continue
        if te >= delivery:
            live = [k for k in sorted(win) if t <= k < delivery and win[k][4] > 0]
            if not live:
                continue
            px, tb, rec["settled"] = win[live[-1]][3], min(te, live[-1] + H), True
        else:
            x = win.get(te)
            if not x or x[0] <= 0:
                continue
            px, tb = x[0], te
        if tb not in btc:
            continue
        r = px / p0 - 1
        f = sum(x[1] for x in fr if t < x[0] <= min(te, delivery))
        bars = [win[k] for k in range(t, te, H) if k in win and k < delivery]
        rec["ret"][h] = r
        rec["btc"][h] = (1 + r) / (btc[tb] / btc[t]) - 1
        rec["fund"][h] = f
        gross = dirA * r - dirA * f
        rec["A"][h] = gross - FEE
        rec["B"][h] = -gross - FEE
        rec["up"][h] = max(b[1] for b in bars) / p0 - 1 if bars else 0.0
        rec["dn"][h] = 1 - min(b[2] for b in bars) / p0 if bars else 0.0
    return rec if rec["ret"] else None


def collect():
    rng = random.Random(20261213)
    btc = bn_btc()
    print("BTC の足", len(btc), file=sys.stderr, flush=True)
    events, meta = [], {}

    # ---- Binance ----
    info = cached("bn_info", lambda: get("https://fapi.binance.com/fapi/v1/exchangeInfo"))
    syms = [s for s in info["symbols"] if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL" and s["status"] in ("TRADING", "SETTLING")]
    meta["bn_symbols"] = len(syms)
    meta["bn_settling"] = sum(s["status"] == "SETTLING" for s in syms)
    spot_del, upb = binance_delist_anns(), upbit_anns()
    meta["spot_delist_names"] = len({s for s, _, _ in spot_del})
    meta["upbit_names"] = len({c for c, _ in upb})
    dump = set(dump_symbols())
    api = {s["symbol"] for s in info["symbols"]}
    meta["dump_symbols_usdt"] = sum(x.endswith("USDT") for x in dump)
    meta["dump_only_usdt (API の一覧に無い)"] = sorted(x for x in dump if x.endswith("USDT") and x not in api)
    meta["api_only (月次ファイルが無い)"] = sorted(s["symbol"] for s in syms if s["symbol"] not in dump)
    with concurrent.futures.ThreadPoolExecutor(12) as ex:   # 先にまとめて取る (キャッシュに入る)
        list(ex.map(bn_funding, [s["symbol"] for s in syms]))
    bfr = bn_funding("BTCUSDT") or []
    bn_end = round(max(t for t, _ in bfr) / H) * H if bfr else NOW
    meta["bn_funding_end"] = ymd(bn_end)
    got = miss = rows_n = 0
    todo = []
    for n, s in enumerate(syms):
        sym = s["symbol"]
        fr = bn_funding(sym)
        if fr is None:
            miss += 1
            continue
        got += 1
        if n % 50 == 0:
            print("Binance 率", n, "/", len(syms), file=sys.stderr, flush=True)
        if len(fr) < 2:
            continue
        nr = norm(fr)
        rows_n += sum(1 for x in nr if x[0] >= START)
        delivery = s["deliveryDate"] if s["status"] == "SETTLING" else 1 << 60
        fr2 = [(x[0], x[1]) for x in nr]
        for name, thr in (("S2a", 0.005), ("S2b", 0.01)):
            for t, r8, gap in first_cross(nr, thr):
                todo.append((name, sym, s, t, r8, gap, fr2, delivery))
    meta.update(bn_funding_ok=got, bn_funding_missing=miss, bn_funding_rows=rows_n)
    print("Binance の合図 (足を取る前)", len(todo), file=sys.stderr, flush=True)

    def flags(sym, t, onboard, delivery):
        b = base_of(sym)
        return {
            "new": 0 <= t - onboard < 30 * D,
            "futdel": 0 <= delivery - t <= 14 * D,
            "spotdel": any(x == b and a <= t <= e + 7 * D for x, a, e in spot_del),
            "spotdel_ever": any(x == b for x, _, _ in spot_del),
            "upbit": any(c == b and a - D <= t <= a + 7 * D for c, a in upb),
            "upbit_ever": any(c == b for c, _ in upb),
        }

    def ctrl_times(t, lo, hi):
        tm = time.gmtime(t / 1000)
        import calendar
        m0 = calendar.timegm((tm.tm_year, tm.tm_mon, 1, 0, 0, 0)) * 1000
        m1 = calendar.timegm((tm.tm_year + (tm.tm_mon == 12), tm.tm_mon % 12 + 1, 1, 0, 0, 0)) * 1000
        lo, hi = max(lo, m0), min(hi, m1 - H, NOW - H)
        if hi <= lo:
            return []
        return [rng.randrange(lo // H, hi // H + 1) * H for _ in range(NCTRL)]

    # でたらめな時刻を先に全部決め (乱数の進み方を取得の成否に左右させない)、足をまとめて並行で取る
    ctl = [ctrl_times(x[3], x[6][0][0], min(x[6][-1][0], x[7] - H)) for x in todo]
    want = sorted({(x[1], tt) for x, c in zip(todo, ctl) for tt in [x[3]] + c})
    print("Binance の足の窓", len(want), file=sys.stderr, flush=True)
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda a: bn_window(*a) and None, want))
    for i, (name, sym, s, t, r8, gap, fr2, delivery) in enumerate(todo):
        sign = 1 if r8 > 0 else -1
        m = measure(bn_window(sym, t), fr2, t, sign, btc, delivery, bn_end)
        cts = ctl[i]
        if not m:
            meta["nopx_" + name] = meta.get("nopx_" + name, 0) + 1
            continue
        ev = dict(defn=name, venue="binance", sym=sym, t=t, sign=sign, r8=r8, gap=gap, ctrl=[], **m)
        ev.update(flags(sym, t, s["onboardDate"], delivery))
        for ct in cts:
            cm = measure(bn_window(sym, ct), fr2, ct, sign, btc, delivery, bn_end)
            if cm:
                ev["ctrl"].append(dict(t=ct, **cm))
        events.append(ev)

    # ---- OKX ----
    oi = cached("okx_info", lambda: get("https://www.okx.com/api/v5/public/instruments", instType="SWAP"))
    insts = [x for x in (oi or {}).get("data", []) if x["instId"].endswith("-USDT-SWAP")]
    meta["okx_instruments"] = len(insts)
    oldest, okx_got, otodo = [], 0, []
    for n, x in enumerate(insts):
        inst = x["instId"]
        fr = okx_funding(inst)
        if n % 50 == 0:
            print("OKX 率", n, "/", len(insts), file=sys.stderr, flush=True)
        if not fr or len(fr) < 3:
            continue
        okx_got += 1
        fr = sorted((round(t / H) * H, r) for t, r in fr)
        oldest.append(fr[0][0])
        for sg in okx_signals(fr):
            otodo.append((inst, x, sg, fr))
    meta.update(okx_funding_ok=okx_got, okx_oldest_median=ymd(st.median(oldest)) if oldest else None,
                okx_oldest_min=ymd(min(oldest)) if oldest else None)
    print("OKX の合図 (足を取る前)", len(otodo), file=sys.stderr, flush=True)
    octl = [ctrl_times(x[2][0], x[3][0][0], x[3][-1][0]) for x in otodo]
    want = sorted({(x[0], tt) for x, c in zip(otodo, octl) for tt in [x[2][0]] + c})
    print("OKX の足の窓", len(want), file=sys.stderr, flush=True)
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda a: okx_window(*a) and None, want))
    for i, (inst, x, (t, r8, g, gp, a, b), fr) in enumerate(otodo):
        sign = 1 if r8 > 0 else -1
        exp = int(x["expTime"]) if x.get("expTime") else 1 << 60
        m = measure(okx_window(inst, t), fr, t, sign, btc, exp)
        cts = octl[i]
        if not m:
            meta["nopx_S1"] = meta.get("nopx_S1", 0) + 1
            continue
        ev = dict(defn="S1", venue="okx", sym=inst, t=t, sign=sign, r8=r8, gap=g, gap_prev=gp, same_sign=(a > 0) == (b > 0), ctrl=[], **m)
        ev.update(flags(inst, t, int(x.get("listTime") or 0), exp))
        for ct in cts:
            cm = measure(okx_window(inst, ct), fr, ct, sign, btc, exp)
            if cm:
                ev["ctrl"].append(dict(t=ct, **cm))
        events.append(ev)
    return events, meta


# ---------- 集計 ----------
def stats(xs):
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return None
    tr = xs[3:-3] if n > 8 else xs
    sd = st.stdev(xs) if n > 1 else 0.0
    return dict(n=n, mean=st.mean(xs), med=st.median(xs), trim3=st.mean(tr), win=sum(x > 0 for x in xs) / n,
                t=st.mean(xs) / (sd / n ** 0.5) if sd > 0 else 0.0, lo=xs[0], hi=xs[-1])


def fmt(s):
    if not s:
        return "n=0"
    return "n=%4d 平均=%+6.2f%% 中央値=%+6.2f%% 上下3除く=%+6.2f%% 勝ち=%3.0f%% t=%+5.1f 最小=%+7.1f%% 最大=%+7.1f%%" % (
        s["n"], s["mean"] * 100, s["med"] * 100, s["trim3"] * 100, s["win"] * 100, s["t"], s["lo"] * 100, s["hi"] * 100)


def col(evs, key, h):
    return [e[key][str(h)] if str(h) in e[key] else e[key][h] for e in evs if (str(h) in e[key] or h in e[key])]


def by_symbol(evs, key, h):
    d = collections.defaultdict(list)
    for e in evs:
        v = e[key].get(str(h), e[key].get(h))
        if v is not None:
            d[e["sym"]].append(v)
    return [st.mean(v) for v in d.values()]


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")


def report(events, meta):
    out = {"meta": meta, "tables": {}}
    P = print
    P("=== 取れた範囲 ===")
    for k, v in meta.items():
        P(" ", k, v)
    for defn in ("S2a", "S2b", "S1"):
        all_ = [e for e in events if e["defn"] == defn]
        if not all_:
            P("\n#####", defn, "事象なし")
            continue
        ts = [e["t"] for e in all_]
        P("\n##### %s: %d 件、%d 銘柄、%s 〜 %s" % (defn, len(all_), len({e["sym"] for e in all_}), ymd(min(ts)), ymd(max(ts))))
        P("  年ごとの件数", dict(sorted(collections.Counter(time.gmtime(t / 1000).tm_year for t in ts).items())))
        P("  符号: プラス %d、マイナス %d。途中で上場廃止 %d" % (sum(e["sign"] > 0 for e in all_), sum(e["sign"] < 0 for e in all_), sum(e["settled"] for e in all_)))
        P("  間隔 (時間) の内訳", dict(sorted(collections.Counter(e["gap"] for e in all_).items())))
        P("  |8 時間換算の率| 中央値 %.2f%% 最大 %.2f%%" % (st.median(abs(e["r8"]) for e in all_) * 100, max(abs(e["r8"]) for e in all_) * 100))
        for fl in ("new", "futdel", "spotdel", "spotdel_ever", "upbit", "upbit_ever"):
            P("  印 %-13s %4d 件 (%d 銘柄)" % (fl, sum(e[fl] for e in all_), len({e["sym"] for e in all_ if e[fl]})))
        if defn == "S1":
            P("  その回と前の回の符号が同じ: %d / %d" % (sum(e.get("same_sign", False) for e in all_), len(all_)))
        top = collections.Counter(e["sym"] for e in all_).most_common(8)
        P("  件数の多い銘柄", top)
        for sign, sname in ((1, "プラスの張り付き (買いが払う)"), (-1, "マイナスの張り付き (売りが払う)")):
            evs = [e for e in all_ if e["sign"] == sign]
            if not evs:
                continue
            ctrl = [c for e in evs for c in e["ctrl"]]
            clean = [e for e in evs if not (e["new"] or e["futdel"] or e["spotdel"] or e["upbit"])]
            P("\n--- %s / %s: %d 件 (%d 銘柄)、でたらめ %d 件、印なし %d 件 ---" % (defn, sname, len(evs), len({e["sym"] for e in evs}), len(ctrl), len(clean)))
            tmed = st.median(e["t"] for e in evs)
            key_tab = {}
            for h in HS:
                P(" [+%d 時間]" % h)
                rows = [
                    ("値動き そのまま", stats(col(evs, "ret", h))),
                    ("  でたらめ (そのまま)", stats(col(ctrl, "ret", h))),
                    ("値動き BTC 対比", stats(col(evs, "btc", h))),
                    ("  でたらめ (BTC 対比)", stats(col(ctrl, "btc", h))),
                    ("持つ間の率の合計 (符号つき)", stats(col(evs, "fund", h))),
                    ("A 受け取る側 損益", stats(col(evs, "A", h))),
                    ("  でたらめ A (同じ向き)", stats(col(ctrl, "A", h))),
                    ("B 払う側 損益", stats(col(evs, "B", h))),
                    ("  でたらめ B (同じ向き)", stats(col(ctrl, "B", h))),
                    ("A 銘柄ごとの平均", stats(by_symbol(evs, "A", h))),
                    ("A 印なしだけ", stats(col(clean, "A", h))),
                    ("A 前半", stats(col([e for e in evs if e["t"] < tmed], "A", h))),
                    ("A 後半", stats(col([e for e in evs if e["t"] >= tmed], "A", h))),
                ]
                for fl, lab in (("new", "A 上場 30 日以内"), ("futdel", "A 先物廃止の手前 14 日"), ("spotdel", "A 現物廃止の告知中"), ("upbit", "A Upbit 公告の前後")):
                    rows.append((lab, stats(col([e for e in evs if e[fl]], "A", h))))
                for y in sorted({time.gmtime(e["t"] / 1000).tm_year for e in evs}):
                    rows.append(("A %d 年" % y, stats(col([e for e in evs if time.gmtime(e["t"] / 1000).tm_year == y], "A", h))))
                for lab, s in rows:
                    P("   %-28s %s" % (lab, fmt(s)))
                key_tab[h] = {lab.strip(): s for lab, s in rows}
            # 途中の最悪の含み損
            for h in (72, 168):
                adv_a = col(evs, "up" if sign > 0 else "dn", h)   # A: プラスなら売り → 上げが痛い
                adv_b = col(evs, "dn" if sign > 0 else "up", h)
                for lab, v in (("A", adv_a), ("B", adv_b)):
                    if v:
                        P("  途中の最悪の含み損 %s +%d 時間: 中央値 %.1f%% 9 割点 %.1f%% 最大 %.1f%% 20%%超 %d 件 50%%超 %d 件 (n=%d)" % (
                            lab, h, st.median(v) * 100, pct(v, 0.9) * 100, max(v) * 100, sum(x > 0.2 for x in v), sum(x > 0.5 for x in v), len(v)))
                        key_tab["mae_%s_%d" % (lab, h)] = dict(med=st.median(v), p90=pct(v, 0.9), max=max(v), over20=sum(x > 0.2 for x in v), over50=sum(x > 0.5 for x in v), n=len(v))
            # 上位・下位
            for h in (24, 168):
                v = sorted(((e["A"].get(h, e["A"].get(str(h))), e["sym"], ymd(e["t"])) for e in evs if e["A"].get(h, e["A"].get(str(h))) is not None))
                P("  A +%d 時間 下位 3: %s" % (h, [(s, d, "%+.0f%%" % (x * 100)) for x, s, d in v[:3]]))
                P("  A +%d 時間 上位 3: %s" % (h, [(s, d, "%+.0f%%" % (x * 100)) for x, s, d in v[-3:]]))
            out["tables"]["%s_%s" % (defn, "pos" if sign > 0 else "neg")] = key_tab
    json.dump(out, open(os.path.join(C, "result.json"), "w"), ensure_ascii=False, indent=1)


def extra(events):
    """結果を見たあとに足した点検 2 つ (合図や売買の形は変えていない)。S2a・S2b のマイナスの張り付きだけ。
    1. 同じ日 (UTC) の合図を 1 つにまとめた平均 (同じ日に固まる合図は独立でない)
    2. +1 時間の下げは、入るのが 1 分・5 分遅れても残るか (Binance の 1 分足。種を固定して 400 件を抜き取り)
    """
    P = print
    for defn in ("S2a", "S2b"):
        evs = [e for e in events if e["defn"] == defn and e["sign"] < 0]
        P("\n##### 追加の点検 %s / マイナスの張り付き (%d 件)" % (defn, len(evs)))
        P("  合図のあった日数 %d、1 日の最多 %s" % (len({e["t"] // D for e in evs}), collections.Counter(time.strftime("%Y-%m-%d", time.gmtime(e["t"] / 1000)) for e in evs).most_common(3)))
        for h in HS:
            d = collections.defaultdict(list)
            for e in evs:
                if h in e["B"]:
                    d[e["t"] // D].append(e["B"][h])
            P("  B +%3d 時間 日ごとにまとめた平均: %s" % (h, fmt(stats([st.mean(v) for v in d.values()]))))
        if defn != "S2a":
            continue
        smp = random.Random(7).sample(evs, min(400, len(evs)))

        def mins(e):
            def f():
                k = get("https://fapi.binance.com/fapi/v1/klines", pause=0.1, symbol=e["sym"], interval="1m", startTime=e["t"] - 5 * 60000, limit=66)
                return [[r[0], float(r[1]), float(r[4])] for r in k] if isinstance(k, list) else None
            return cached("bn_m/%s_%d" % (e["sym"], e["t"]), f)
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            ks = list(ex.map(mins, smp))
        res = collections.defaultdict(list)
        for e, k in zip(smp, ks):
            m = {r[0]: r for r in (k or [])}
            t, M = e["t"], 60000
            if not all(x in m for x in (t - 5 * M, t - M, t, t + M, t + 5 * M, t + 60 * M)):
                continue
            end = m[t + 60 * M][1]
            res["受け渡しの 5 分前の始値 → 受け渡しの分の始値"].append(m[t][1] / m[t - 5 * M][1] - 1)
            res["受け渡しの分の始値 → +1 分の始値"].append(m[t + M][1] / m[t][1] - 1)
            res["受け渡しの分の始値 → +60 分 (本体と同じ区間)"].append(end / m[t][1] - 1)
            res["+1 分の始値 → +60 分"].append(end / m[t + M][1] - 1)
            res["+5 分の始値 → +60 分"].append(end / m[t + 5 * M][1] - 1)
        P("  1 分足 (抜き取り %d 件のうち足がそろった %d 件)。値動きそのまま、売りの損益ではない:" % (len(smp), len(res["+1 分の始値 → +60 分"])))
        for lab, v in res.items():
            P("   %-40s %s" % (lab, fmt(stats(v))))


def main():
    os.makedirs(C, exist_ok=True)
    events, meta = collect()
    json.dump({"events": events, "meta": meta}, open(os.path.join(C, "events.json"), "w"))
    report(events, meta)
    extra(events)


if __name__ == "__main__":
    main()
