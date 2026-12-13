"""Upbit の「거래 유의 종목 (投資注意)」指定の告知のあと、その銘柄を海外の perp で売ったらどうなるか
(公開 API だけ、鍵不要、読み取りだけ、標準ライブラリだけ)。あわせて Binance の Monitoring Tag の付与の告知も同じ形で測る。

決まり (結果を見る前に固定。変えない):
- 指定の告知 = Upbit の告知 API (category=trade) で、題名に「유의 종목 … 지정」があり 연장・해제・유지 でないもの。
  時刻は first_listed_at (秒まで)。銘柄は題名の (XXX)。題名に無い一括の告知 (「8종」など) は本文から拾う。
- 結末 = 同じ銘柄の、次の「해제 (解除)」か「거래지원 종료 (廃止)」の告知。「연장 (延長)」は回数だけ数える。
- perp = 指定の告知を含む 1 時間足に出来高がある USDT 無期限。Binance → Bybit の順で最初にあった場の 1 分足を使う。
  OKX・Hyperliquid は「あったか」だけ調べる。
- 値動き = 告知の分の 1 分足の始値 (= 告知の直前の値) から、+5 分・+1 時間・+24 時間・+7 日・+14 日・結末の告知の分まで。
  BTC 対比は (1 + 銘柄) ÷ (1 + BTC) − 1 (BTC は Binance の BTCUSDT 無期限)。
- 売る形 A: 告知 +5 分の 1 分足の始値で売り、結末の告知 +5 分の 1 分足の始値で買い戻す。
  売る形 B: A に、売値の 20% 上に触れたら買い戻す損切りを足す (1 分足の高値で判定、約定は線 + 滑り 2%。実測結果 20 節と同じ置き方)。
  どちらも手数料 0.05% × 往復と、持っていた間の資金調達率の実績 (売り側から見た合計) を入れる。
  結末がまだ出ていない指定は A・B に入れない (件数だけ出す)。perp が結末の前に消えたら最後の足で閉じる。
- 比べる相手: (1) BTC 対比、(2) 同じ期間・Binance の USDT 無期限のうち、指定前 30 日の 1 日の売買代金が
  その銘柄の 1/3〜3 倍の銘柄 (日足の始値どうし) の中央値。
- Monitoring Tag: Binance の告知 (catalog 49 と 161) の「Binance Will Extend the Monitoring Tag to Include …」。
  告知 +5 分で売り、14 日後に買い戻す (A')、同じ + 20% の損切り (B')。

使い方:
  python3 -I upbit_caution.py            # 取得して集計。結果は /tmp/upbit_caution.json、取得物は /tmp/upbit_caution_cache/
  python3 -I upbit_caution.py --list     # 指定の告知と結末の一覧だけ (足は取らない)
  python3 -I upbit_caution.py --no-mon   # Monitoring Tag を飛ばす
  python3 -I upbit_caution.py --no-ctl   # 似た規模の銘柄との比較を飛ばす
"""
import datetime as dt
import hashlib
import json
import os
import re
import statistics as st
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"user-agent": "research", "accept": "application/json"}
M, H, D = 60_000, 3600_000, 86400_000
FEE = 0.001          # 0.05% × 往復
STOP = 0.20          # 売値から 20% 上
STOP_SLIP = 0.02     # 損切りの約定の滑り (20 節と同じ)
HEDGE_FEE = 0.001    # BTC を反対に持つ往復
ENTRY_DELAY = 5 * M
FROM = "2019-09-01"  # Binance の USDT 無期限が始まった頃から
CACHE = "/tmp/upbit_caution_cache"
os.makedirs(CACHE, exist_ok=True)
NOW = int(time.time() * 1000)
UTC = dt.timezone.utc
ALIAS = {"MANTRA": ["MANTRA", "OM"]}   # Upbit の記号と perp の記号が違うもの (2026 の改名)
RENAMED = {"PDA": "PLA"}               # Upbit の中で記号が変わったもの (結末の告知を元の記号に寄せる)
NOT_SYM = {"KRW", "BTC", "USDT", "ETH", "ERC", "KST", "UTC", "DAXA", "IOS", "OS", "FAQ", "API", "NFT", "USD", "ERC20", "DAO"}


def get(url, body=None, tries=6, give_up=()):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA, data=json.dumps(body).encode() if body else None)
            if body:
                req.add_header("content-type", "application/json")
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in give_up:
                return None
            if e.code in (403, 418, 429, 500, 502, 503):
                time.sleep(5 * (i + 1))
                continue
            try:
                return json.load(e)
            except Exception:
                return None
        except Exception:
            time.sleep(2 + 2 * i)
    return None


def cached(key, fn, fresh=False):
    p = os.path.join(CACHE, hashlib.sha1(key.encode()).hexdigest()[:20] + ".json")
    if os.path.exists(p) and not fresh:
        return json.load(open(p))
    v = fn()
    if v is not None:
        json.dump(v, open(p, "w"), ensure_ascii=False)
    return v


def iso(t):
    return dt.datetime.fromtimestamp(t / 1000, UTC).strftime("%Y-%m-%d %H:%M")


def to_ms(s):
    return int(dt.datetime.fromisoformat(s).timestamp() * 1000)


# ---------------------------------------------------------------- 1. Upbit の告知
def upbit_notices():
    def f():
        out, page = [], 1
        while True:
            d = get(f"https://api-manager.upbit.com/api/v1/announcements?os=web&page={page}&per_page=20&category=trade")
            ns = d["data"]["notices"]
            if not ns:
                break
            out += ns
            page += 1
            time.sleep(0.4)
        return out
    return cached("upbit-notices-" + dt.date.today().isoformat(), f)


def upbit_body(nid):
    def f():
        time.sleep(0.6)
        d = get(f"https://api-manager.upbit.com/api/v1/announcements/{nid}")
        return (d or {}).get("data")
    d = cached(f"upbit-detail-{nid}", f)
    return (d or {}).get("body") or ""


def syms_in(text):
    out = []
    for m in re.finditer(r"(?<![A-Za-z0-9])([A-Z0-9]{2,10})(?![A-Za-z0-9])", text):
        s = m.group(1)
        if s not in NOT_SYM and re.search(r"[A-Z]", s) and s not in out:
            out.append(s)
    return out


def body_syms(body):
    out = []
    for m in re.finditer(r"\(([A-Z0-9]{2,10})\)|(?<![A-Za-z0-9])([A-Z0-9]{2,10})/(?:KRW|BTC|USDT)", body):
        s = m.group(1) or m.group(2)
        if s not in NOT_SYM and re.search(r"[A-Z]", s) and s not in out:
            out.append(s)
    return out


def seg_kind(seg):
    if re.search(r"유의\s*종목", seg):
        if "해제" in seg:
            return "rel"
        if "연장" in seg or "유지" in seg:
            return "ext"
        if "지정" in seg:
            return "des"
    if re.search(r"유의\s*촉구|투자\s*유의\s*안내", seg):
        return "urge"
    if re.search(r"거래\s*지원\s*종료", seg):
        return "end"
    return None


def classify(n):
    """告知 1 件 → [(種類, 銘柄)]。種類 = des 指定 / ext 延長 / rel 解除 / end 廃止 / urge 注意喚起。"""
    title = n["title"]
    segs = re.split(r" - | 및 |(?<=종료), ", title)
    kinds = [seg_kind(s) for s in segs]
    own = [syms_in(re.sub(r"\(\s*\d+/\d+[^)]*\)", "", s)) for s in segs]
    loose = [x for k, o in zip(kinds, own) if k is None for x in o]
    res = []
    for i, (k, o) in enumerate(zip(kinds, own)):
        if k is None:
            continue
        claimed = [x for j, (k2, o2) in enumerate(zip(kinds, own)) if j != i and k2 is not None for x in o2]
        mine = [x for x in o if x not in loose] or [x for x in o]
        bulk = re.search(r"\d+\s*종", title) is not None
        if not mine:
            mine = [x for x in loose if x not in claimed]
        if (not mine or bulk) and k != "urge":
            mine = mine + [x for x in body_syms(upbit_body(n["id"])) if x not in claimed and x not in mine]
        res += [(k, s) for s in mine]
    return res


def build_events():
    notes = sorted(upbit_notices(), key=lambda n: n["first_listed_at"])
    acts = []   # (t, kind, sym, notice)
    for n in notes:
        t = n["title"]
        if not re.search(r"유의|거래\s*지원\s*종료", t):
            continue
        if re.search(r"마켓 거래\s*지원 종료", t) and "KRW" not in t:   # 2018-19 の ETH/BTC 市場の組だけの廃止
            continue
        for k, s in classify(n):
            acts.append((to_ms(n["first_listed_at"]), k, RENAMED.get(s, s), n))
    events = []
    for i, (t, k, s, n) in enumerate(acts):
        if k != "des":
            continue
        e = {"sym": s, "t": t, "id": n["id"], "title": n["title"], "edited": n["listed_at"] != n["first_listed_at"],
             "ext": 0, "outcome": "pending", "t_out": None, "out_id": None, "urge_before": None}
        for t2, k2, s2, n2 in acts[:i]:
            if s2 == s and k2 == "urge" and t - 7 * D <= t2 < t:
                e["urge_before"] = t2
        for t2, k2, s2, n2 in acts[i + 1:]:
            if s2 != s or t2 < t:
                continue
            if k2 == "ext":
                e["ext"] += 1
            elif k2 in ("rel", "end"):
                e["outcome"], e["t_out"], e["out_id"], e["out_title"] = k2, t2, n2["id"], n2["title"]
                break
            elif k2 == "des":
                break
        body = upbit_body(n["id"])
        e["daxa"] = bool(re.search(r"DAXA|닥사|공동협의체", body))
        events.append(e)
    return [e for e in events if iso(e["t"]) >= FROM], acts


# ---------------------------------------------------------------- 2. perp の足
def bn_raw(sym, iv, a, b):
    out, cur = [], a
    while cur < b:
        k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval={iv}&startTime={cur}&endTime={b - 1}&limit=1500")
        time.sleep(0.2)
        if not isinstance(k, list) or not k:
            break
        out += [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7])] for r in k]
        if len(k) < 1500:
            break
        cur = k[-1][0] + 1
    return out


def by_raw(sym, iv, a, b):
    out, end = {}, b - 1
    step = {"1": M, "60": H, "D": D}[str(iv)]
    for _ in range(400):
        d = get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={sym}&interval={iv}&start={a}&end={end}&limit=1000")
        time.sleep(0.12)
        rows = ((d or {}).get("result") or {}).get("list") or []
        if not rows:
            if out or end <= a:
                break
            end -= 500 * step   # Bybit は、perp が消えたあとの時刻を end にすると空を返す。手前へずらして探す
            continue
        for r in rows:
            out[int(r[0])] = [int(r[0])] + [float(x) for x in r[1:5]] + [float(r[6])]
        end = int(rows[-1][0]) - 1
        if end <= a:   # 1000 本より少なく返ることがある (perp の終わり際) ので、本数では止めない
            break
    return [out[k] for k in sorted(out)]


def bars(venue, sym, iv, a, b):
    """[t,o,h,l,c,売買代金]、始値時刻 a..b (b は含まない)。iv は '1m' '1h' '1d'。"""
    if b > NOW - H:   # まだ伸びる区間はキャッシュの鍵に日付を入れる
        key = f"{venue}|{sym}|{iv}|{a}|{b}|{dt.date.today()}"
    else:
        key = f"{venue}|{sym}|{iv}|{a}|{b}"
    if venue == "bn":
        return cached(key, lambda: bn_raw(sym, iv, a, b) or None) or []
    return cached("v2|" + key, lambda: by_raw(sym, {"1m": 1, "1h": 60, "1d": "D"}[iv], a, b) or None) or []


def bn_funding(sym, a, b):
    def f():
        out, cur = [], a
        while True:
            r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&endTime={b}&limit=1000")
            time.sleep(0.3)
            if not isinstance(r, list) or not r:
                break
            out += [[x["fundingTime"], float(x["fundingRate"])] for x in r]
            if len(r) < 1000:
                break
            cur = r[-1]["fundingTime"] + 1
        return out
    return cached(f"bnf|{sym}|{a}|{b}", f)


def by_funding(sym, a, b):
    def f():
        out, end = {}, b
        for _ in range(40):
            d = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={a}&endTime={end}&limit=200")
            time.sleep(0.12)
            rows = ((d or {}).get("result") or {}).get("list") or []
            for r in rows:
                out[int(r["fundingRateTimestamp"])] = float(r["fundingRate"])
            if len(rows) < 200:
                break
            end = int(rows[-1]["fundingRateTimestamp"]) - 1
        return [[k, out[k]] for k in sorted(out)]
    return cached(f"byf|{sym}|{a}|{b}", f)


def names(coin):
    out = []
    for c in ALIAS.get(coin, [coin]):
        out += [c, "1000" + c, "1000000" + c, "10000" + c]
    return out


def find_venues(coin, t):
    """告知を含む 1 時間足に出来高がある perp を場ごとに探す。{場: 記号}"""
    def f():
        h0, res = t // H * H, {}
        for c in names(coin):
            k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={c}USDT&interval=1h&startTime={h0}&limit=1")
            time.sleep(0.1)
            if isinstance(k, list) and k and k[0][0] == h0 and float(k[0][7]) > 0:
                res["bn"] = c + "USDT"
                break
        for c in names(coin):
            d = get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={c}USDT&interval=60&start={h0}&end={h0 + H - 1}&limit=1")
            time.sleep(0.1)
            rows = ((d or {}).get("result") or {}).get("list") or []
            if rows and int(rows[0][0]) == h0 and float(rows[0][6]) > 0:
                res["by"] = c + "USDT"
                break
        for c in ALIAS.get(coin, [coin]):
            d = get(f"https://www.okx.com/api/v5/market/history-candles?instId={c}-USDT-SWAP&bar=1H&after={h0 + H}&limit=1")
            time.sleep(0.15)
            rows = (d or {}).get("data") or []
            if rows and int(rows[0][0]) == h0 and float(rows[0][5]) > 0:
                res["okx"] = c + "-USDT-SWAP"
                break
        for c in [x for a in ALIAS.get(coin, [coin]) for x in (a, "k" + a)]:
            d0 = t // D * D
            r = get("https://api.hyperliquid.xyz/info", {"type": "candleSnapshot", "req": {"coin": c, "interval": "1d", "startTime": d0, "endTime": d0 + D - 1}},
                    give_up=(500,))   # Hyperliquid は知らない銘柄に 500 を返す
            time.sleep(0.15)
            if isinstance(r, list) and r and r[0]["t"] == d0 and float(r[0]["v"]) > 0:
                res["hl"] = c
                break
        return res
    return cached(f"venues2|{coin}|{t}", f)


_btc = {}


def btc_at(t):
    t = t // M * M
    if t not in _btc:
        def f():
            k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1m&startTime={t}&limit=1")
            time.sleep(0.08)
            return k[0][1] if isinstance(k, list) and k and k[0][0] == t else None
        v = cached(f"btc|{t}", f)
        _btc[t] = float(v) if v else None
    return _btc[t]


class Series:
    def __init__(self, rows):
        self.rows = rows
        self.idx = {r[0]: i for i, r in enumerate(rows)}

    def open_at(self, t, slack=10):
        """t を含む 1 分足の始値。無ければ slack 分先まで探す。"""
        t = t // M * M
        for k in range(slack + 1):
            i = self.idx.get(t + k * M)
            if i is not None:
                return self.rows[i][1]
        return None

    def between(self, a, b):
        return [r for r in self.rows if a <= r[0] < b]


def rel(p1, p0, b1, b0):
    if not (p1 and p0 and b1 and b0):
        return None
    return (p1 / p0) / (b1 / b0) - 1


# ---------------------------------------------------------------- 3. Upbit の現物 (今も上場している銘柄だけ取れる)
def up_candle(market, t):
    """t の分の 1 分足の始値。その分に約定が無ければ直前 (30 分以内) の足の終値。"""
    def f():
        to = dt.datetime.fromtimestamp((t // M * M + M) / 1000, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        r = get(f"https://api.upbit.com/v1/candles/minutes/1?market={market}&count=1&to={to}")
        time.sleep(0.12)
        if not isinstance(r, list) or not r:
            return {"p": None}
        ct = to_ms(r[0]["candle_date_time_utc"] + "+00:00")
        if ct == t // M * M:
            return {"p": r[0]["opening_price"]}
        if t - ct <= 30 * M:
            return {"p": r[0]["trade_price"]}
        return {"p": None}
    if t > NOW:
        return None
    return cached(f"up|{market}|{t // M * M}", f)["p"]


def up_window(market, t, before=120, after=120):
    def f():
        out, to_t = [], t // M * M + (after + 1) * M
        for _ in range(2):
            to = dt.datetime.fromtimestamp(to_t / 1000, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            r = get(f"https://api.upbit.com/v1/candles/minutes/1?market={market}&count=200&to={to}")
            time.sleep(0.12)
            if not isinstance(r, list) or not r:
                break
            out += [[to_ms(x["candle_date_time_utc"] + "+00:00"), x["opening_price"], x["high_price"], x["low_price"], x["trade_price"], x["candle_acc_trade_price"]] for x in r]
            to_t = out[-1][0]
        return sorted(x for x in out if t - before * M <= x[0] <= t + after * M)
    return cached(f"upw|{market}|{t // M * M}", f)


def volume_peak(rows, t):
    """告知の前後の 1 分足で、売買代金が最大の分と告知の分との差 (分)。それと、告知の分の売買代金 ÷ 直前 60 分の 1 分あたり平均。"""
    w = [r for r in rows if t - 120 * M <= r[0] <= t + 120 * M]
    if len(w) < 30:
        return None, None
    pk = max(w, key=lambda r: r[5])
    pre = [r[5] for r in w if t - 60 * M <= r[0] < t // M * M]
    at = [r[5] for r in w if t // M * M <= r[0] < t // M * M + 5 * M]
    ratio = (sum(at) / max(len(at), 1)) / (sum(pre) / len(pre)) if pre and sum(pre) > 0 and at else None
    return (pk[0] - t // M * M) // M, ratio


# ---------------------------------------------------------------- 4. 1 件の計測
def simulate(S, t_in, t_out, funding, stop):
    """売り t_in の足の始値 → t_out の足の始値。stop があれば 1 分足の高値で判定。"""
    p0 = S.open_at(t_in)
    if not p0:
        return None
    path = S.between(t_in // M * M, t_out)
    if not path:
        return None
    last = path[-1]
    px, tx, hit, forced = S.open_at(t_out), t_out, False, False
    if px is None:   # perp が先に消えた
        px, tx, forced = last[4], last[0] + M, True
    mae = max(r[2] for r in path) / p0 - 1
    if stop is not None:
        lvl = p0 * (1 + stop)
        for r in path:
            if r[0] > t_in // M * M and r[1] >= lvl:
                px, tx, hit = r[1] * (1 + STOP_SLIP), r[0], True
                break
            if r[2] >= lvl:
                px, tx, hit = lvl * (1 + STOP_SLIP), r[0] + M, True
                break
    f = sum(x for ft, x in (funding or []) if t_in < ft <= tx)
    ret = px / p0 - 1
    b0, b1 = btc_at(t_in), btc_at(min(tx, NOW - 5 * M))
    pnl = -ret + f - FEE
    return {"p0": p0, "px": px, "t_exit": tx, "ret": ret, "funding": f, "hit": hit, "forced": forced, "mae": mae,
            "days": (tx - t_in) / D, "pnl": pnl,
            "pnl_vs_btc": pnl + (b1 / b0 - 1) - HEDGE_FEE if b0 and b1 else None}


def measure(sym, venues, t, t_out, hold_fixed=None):
    """t = 告知の時刻。t_out = 結末の告知 (None ならまだ)。hold_fixed = 決まった日数で閉じる形 (Monitoring Tag 用)。"""
    venue = "bn" if "bn" in venues else "by" if "by" in venues else None
    if venue is None:
        return None
    psym = venues[venue]
    t0 = t // M * M
    end = max(t0 + 14 * D, (t_out or 0) + D) + 15 * M
    if hold_fixed:
        end = max(end, t0 + hold_fixed + 15 * M)
    end = min(end, NOW - 10 * M)
    rows = bars(venue, psym, "1m", t0 - 24 * H - 5 * M, end)
    if not rows:
        return None
    S = Series(rows)
    base, b_base = S.open_at(t0, 0), btc_at(t0)
    r = {"venue": venue, "psym": psym, "base": base}
    if not base:
        return None
    pts = {"m5": t0 + 5 * M, "h1": t0 + H, "d1": t0 + D, "d7": t0 + 7 * D, "d14": t0 + 14 * D}
    if t_out:
        pts["out"] = t_out // M * M
    for k, tt in pts.items():
        if tt > NOW - 10 * M:
            continue
        p = S.open_at(tt)
        if p:
            r[k] = p / base - 1
            x = rel(p, base, btc_at(tt), b_base)
            if x is not None:
                r[k + "_b"] = x
    for k, back in (("pre1h", H), ("pre24h", 24 * H)):
        p = S.open_at(t0 - back)
        if p:
            r[k] = base / p - 1
            x = rel(base, p, b_base, btc_at(t0 - back))
            if x is not None:
                r[k + "_b"] = x
    if t_out:   # 結末の告知のあと
        o0 = t_out // M * M
        po, bo = S.open_at(o0, 0), btc_at(o0)
        for k, d_ in (("o_m5", 5 * M), ("o_h1", H), ("o_d1", D)):
            p = S.open_at(o0 + d_) if o0 + d_ < NOW - 10 * M else None
            if po and p:
                r[k] = p / po - 1
                x = rel(p, po, btc_at(o0 + d_), bo)
                if x is not None:
                    r[k + "_b"] = x
    r["peak_min"], r["vol_ratio"] = volume_peak(rows, t)
    t_in = t0 + ENTRY_DELAY
    x_out = (t_out // M * M + ENTRY_DELAY) if t_out else (t0 + hold_fixed if hold_fixed else None)
    if x_out and x_out < NOW - 10 * M:
        fund = (bn_funding if venue == "bn" else by_funding)(psym, t_in, x_out + D)
        r["A"] = simulate(S, t_in, x_out, fund, None)
        r["B"] = simulate(S, t_in, x_out, fund, STOP)
    # 途中の高値 (結末が出ていなくても、告知 +5 分から 14 日の間)
    path = S.between(t_in, min(t0 + 14 * D, NOW))
    p_in = S.open_at(t_in)
    if path and p_in:
        r["max_up_14d"] = max(x[2] for x in path) / p_in - 1
    return r


def upbit_spot(sym, t, t_out):
    """Upbit の KRW 現物 (今も上場している銘柄だけ)。KRW-BTC 対比も。"""
    mk = f"KRW-{sym}"
    t0 = t // M * M
    base = up_candle(mk, t0)
    if not base:
        return None
    bb = up_candle("KRW-BTC", t0)
    r = {}
    pts = {"m5": t0 + 5 * M, "h1": t0 + H, "d1": t0 + D, "d7": t0 + 7 * D, "d14": t0 + 14 * D}
    if t_out:
        o0 = t_out // M * M
        pts.update({"out": o0})
    for k, tt in pts.items():
        if tt > NOW - 10 * M:
            continue
        p = up_candle(mk, tt)
        if p:
            r[k] = p / base - 1
            x = rel(p, base, up_candle("KRW-BTC", tt), bb)
            if x is not None:
                r[k + "_b"] = x
    if t_out:
        po, bo = up_candle(mk, o0), up_candle("KRW-BTC", o0)
        for k, d_ in (("o_m5", 5 * M), ("o_h1", H), ("o_d1", D)):
            p = up_candle(mk, o0 + d_) if o0 + d_ < NOW - 10 * M else None
            if po and p:
                r[k] = p / po - 1
                x = rel(p, po, up_candle("KRW-BTC", o0 + d_), bo)
                if x is not None:
                    r[k + "_b"] = x
    w = up_window(mk, t)
    r["peak_min"], r["vol_ratio"] = volume_peak(w, t)
    # 告知の前後で、1 分で 1% 以上動いた最初の分 (告知 −30 分 〜 +30 分)
    first = None
    for a, b_ in zip(w, w[1:]):
        if t0 - 30 * M <= b_[0] <= t0 + 30 * M and a[4] and abs(b_[4] / a[4] - 1) >= 0.01:
            first = (b_[0] - t0) // M
            break
    r["first_1pct_min"] = first
    return r


# ---------------------------------------------------------------- 5. 似た規模の銘柄との比較
def bn_universe():
    def f():
        info = get("https://fapi.binance.com/fapi/v1/exchangeInfo")
        return [s["symbol"] for s in info["symbols"] if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL"]
    return cached("bn-universe-" + dt.date.today().isoformat(), f)


def daily(sym):
    a = to_ms("2022-01-01T00:00:00+00:00")
    return cached(f"bn-daily|{sym}|{dt.date.today()}", lambda: bn_raw(sym, "1d", a, NOW))


def control(rows_bn, exclude):
    """各指定について、似た売買代金の Binance perp の同じ期間の騰落 (日足の始値どうし) の中央値。"""
    uni = [s for s in bn_universe() if s not in ("BTCUSDT", "ETHUSDT")]
    data = {}
    for i, s in enumerate(uni):
        d = daily(s)
        if d:
            data[s] = {r[0]: r for r in d}
    out = []
    for e in rows_bn:
        psym = e["m"]["psym"]
        me = data.get(psym) or {r[0]: r for r in (daily(psym) or [])}
        d0 = e["t"] // D * D + D            # 告知の次の日足の始値
        d1 = e["t_out"] // D * D + D        # 結末の告知の次の日足の始値
        if d0 not in me or d1 not in me:
            continue
        vol = [me[d0 - k * D][5] for k in range(1, 31) if d0 - k * D in me]
        if len(vol) < 10:
            continue
        v_me = st.mean(vol)
        peers = []
        for s, dd in data.items():
            if s == psym or s in exclude or d0 not in dd or d1 not in dd:
                continue
            v = [dd[d0 - k * D][5] for k in range(1, 31) if d0 - k * D in dd]
            if len(v) < 10 or not (v_me / 3 <= st.mean(v) <= v_me * 3):
                continue
            peers.append(dd[d1][1] / dd[d0][1] - 1)
        if len(peers) < 5:
            continue
        mine = me[d1][1] / me[d0][1] - 1
        out.append({"sym": e["sym"], "t": e["t"], "mine": mine, "peer_med": st.median(peers), "peer_mean": st.mean(peers), "n_peers": len(peers),
                    "pct_rank": sum(p < mine for p in peers) / len(peers)})
    return out


# ---------------------------------------------------------------- 6. Binance の告知 (Monitoring Tag、廃止)
def bn_articles(cid):
    def f():
        out, page = [], 1
        while True:
            d = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId={cid}&pageNo={page}&pageSize=50")
            cat = ((d or {}).get("data") or {}).get("catalogs") or []
            a = cat[0]["articles"] if cat else []
            if not a:
                break
            out += [{"t": x["releaseDate"], "title": x["title"], "code": x["code"]} for x in a]
            page += 1
            time.sleep(0.4)
        return out
    return cached(f"bn-articles-{cid}-{dt.date.today()}", f)


def split_syms(s):
    return [x.strip() for x in re.split(r",|&|\band\b", s) if re.fullmatch(r"[A-Z0-9]{2,12}", x.strip())]


def monitoring_events():
    seen, out = set(), []
    for a in bn_articles(49) + bn_articles(161):
        if a["code"] in seen:
            continue
        seen.add(a["code"])
        m = re.search(r"Extend the Monitoring Tag to Include (.+?)(?:,? (?:and )?Remove| on \d{4}-\d{2}-\d{2}|$)", a["title"])
        if m:
            out.append({"t": a["t"], "title": a["title"], "syms": split_syms(m.group(1))})
    return sorted(out, key=lambda x: x["t"])


def binance_delist_index():
    """銘柄 → [(時刻, 題名)]。上場廃止カテゴリの全告知の題名から。"""
    idx = {}
    for a in bn_articles(161):
        if "Monitoring Tag" in a["title"]:
            continue
        for s in set(re.findall(r"(?<![A-Za-z0-9])([A-Z0-9]{2,12})(?:USDT|USDC)?(?![A-Za-z0-9])", a["title"])):
            idx.setdefault(s, []).append((a["t"], a["title"]))
    return idx


# ---------------------------------------------------------------- 7. 集計
def stats(xs, label=""):
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n == 0:
        return f"{label} n=0"
    if n < 3:
        return f"{label} n={n} " + " ".join(f"{x * 100:+.1f}%" for x in xs)
    m, sd = st.mean(xs), st.stdev(xs)
    s = sorted(xs)
    tr = f" 上下3除く平均 {st.mean(s[3:-3]) * 100:+.1f}%" if n >= 9 else ""
    t = f" t={m / (sd / n ** .5):+.1f}" if sd > 0 else ""
    return (f"{label} n={n} 平均 {m * 100:+.1f}% 中央値 {st.median(xs) * 100:+.1f}%{tr} プラス {sum(x > 0 for x in xs)}/{n} "
            f"最小 {s[0] * 100:+.1f}% 最大 {s[-1] * 100:+.1f}%{t}")


def by_group(rows, keyf, valf):
    g = {}
    for r in rows:
        v = valf(r)
        if v is not None:
            g.setdefault(keyf(r), []).append(v)
    return [st.mean(v) for v in g.values()]


def kst_day(t):
    return dt.datetime.fromtimestamp(t / 1000, dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d")


def report_trades(rows, title):
    print(f"\n--- {title} (売りの損益。プラス = 売りの勝ち。手数料 {FEE * 100:.2f}% と資金調達込み) ---")
    for form in ("A", "B"):
        tr = [r for r in rows if r["m"].get(form)]
        if not tr:
            print(form, "n=0")
            continue
        print(stats([r["m"][form]["pnl"] for r in tr], f"[{form}] そのまま      "))
        print(stats([r["m"][form]["pnl_vs_btc"] for r in tr], f"[{form}] BTC を反対に持つ"))
        print(stats(by_group(tr, lambda r: kst_day(r["t"]), lambda r: r["m"][form]["pnl"]), f"[{form}] 告知の日ごと (そのまま)"))
        print(stats(by_group(tr, lambda r: kst_day(r["t"]), lambda r: r["m"][form]["pnl_vs_btc"]), f"[{form}] 告知の日ごと (BTC 対比)"))
        print(f"    資金調達の合計 (売りから見て): {stats([r['m'][form]['funding'] for r in tr])}")
        print(f"    持った日数 中央値 {st.median(r['m'][form]['days'] for r in tr):.1f} 最大 {max(r['m'][form]['days'] for r in tr):.1f}"
              f" | 損切り {sum(r['m'][form]['hit'] for r in tr)} 件 | perp が先に消えた {sum(r['m'][form]['forced'] for r in tr)} 件")
    tr = [r for r in rows if r["m"].get("A")]
    if tr:
        mae = sorted(r["m"]["A"]["mae"] for r in tr)
        print(f"    途中の最悪の含み損 (A、売値からの高値): 中央値 {st.median(mae) * 100:+.1f}% 最大 {mae[-1] * 100:+.1f}% | +20% 超 {sum(x >= .2 for x in mae)}/{len(mae)} +50% 超 {sum(x >= .5 for x in mae)}/{len(mae)}")


def main():
    events, acts = build_events()
    kinds = {}
    for e in events:
        kinds[e["outcome"]] = kinds.get(e["outcome"], 0) + 1
    print(f"取得 {iso(NOW)} UTC")
    print(f"Upbit の指定 (銘柄ごと、{FROM} 以降): {len(events)} 件 / 告知 {len({e['id'] for e in events})} 本。結末: {kinds}")
    yrs = {}
    for e in events:
        yrs[iso(e["t"])[:4]] = yrs.get(iso(e["t"])[:4], 0) + 1
    print("年ごと:", sorted(yrs.items()))
    print("告知の時刻の秒 (first_listed_at):", sorted({(e['t'] // 1000) % 60 for e in events})[:20], "| 分:", sorted({(e['t'] // M) % 60 for e in events}))
    print("あとで直された告知 (listed_at ≠ first_listed_at):", sum(e["edited"] for e in events), "| 本文に DAXA の語:", sum(e["daxa"] for e in events),
          "| 7 日以内に「유의 촉구」が先に出ていた:", sum(e["urge_before"] is not None for e in events))
    if "--list" in sys.argv:
        for e in events:
            print(iso(e["t"]), e["sym"], e["outcome"], iso(e["t_out"]) if e["t_out"] else "-", "延長", e["ext"], "|", e["title"])
        return

    # perp を探す
    for e in events:
        e["venues"] = find_venues(e["sym"], e["t"])
    have = [e for e in events if "bn" in e["venues"] or "by" in e["venues"]]
    only_other = [e for e in events if e["venues"] and e not in have]
    print(f"\nperp があった (Binance か Bybit): {len(have)} 件 (Binance {sum('bn' in e['venues'] for e in have)}、Bybit {sum('by' in e['venues'] for e in have)}、"
          f"OKX {sum('okx' in e['venues'] for e in events)}、Hyperliquid {sum('hl' in e['venues'] for e in events)})。OKX / Hyperliquid だけ: {[(e['sym'], list(e['venues'])) for e in only_other]}")
    print("perp が無かった:", " ".join(f"{e['sym']}({iso(e['t'])[:7]})" for e in events if not e["venues"]))

    for e in have:
        e["m"] = measure(e["sym"], e["venues"], e["t"], e["t_out"])
        e["up"] = upbit_spot(e["sym"], e["t"], e["t_out"])
        print(e["sym"], iso(e["t"]), "ok" if e["m"] else "足なし", file=sys.stderr)
    rows = [e for e in have if e["m"]]
    print(f"足が取れた: {len(rows)} 件 / 告知の日 {len({kst_day(e['t']) for e in rows})} 日。うち結末あり {sum(e['outcome'] != 'pending' for e in rows)}"
          f" (解除 {sum(e['outcome'] == 'rel' for e in rows)}、廃止 {sum(e['outcome'] == 'end' for e in rows)})、まだ {sum(e['outcome'] == 'pending' for e in rows)}")

    print("\n=== 1 件ごと (perp。base = 告知の分の始値。% は base から。A/B は売りの損益) ===")
    print("告知(UTC)         銘柄    場  結末 延長 | +5分   +1時間  +24時間  +7日   +14日  結末まで | 結末後24h | A      B     途中高値 資金調達 日数 | 出来高の山(分) 倍率 | Upbit +1h +24h 結末まで 結末後24h")

    def pc(x):
        return "   n/a" if x is None else f"{x * 100:+6.1f}"
    for e in rows:
        m, u = e["m"], e["up"] or {}
        a, b = m.get("A") or {}, m.get("B") or {}
        print(f"{iso(e['t'])} {e['sym']:7s} {m['venue']} {e['outcome'][:4]:4s} {e['ext']}   | {pc(m.get('m5'))} {pc(m.get('h1'))} {pc(m.get('d1'))} {pc(m.get('d7'))} {pc(m.get('d14'))} {pc(m.get('out'))} | {pc(m.get('o_d1'))} |"
              f" {pc(a.get('pnl'))} {pc(b.get('pnl'))}{'*' if b.get('hit') else ' '} {pc(a.get('mae'))} {pc(a.get('funding'))} {a.get('days', 0):5.1f} | {str(m.get('peak_min')):>5s} {m.get('vol_ratio') or 0:6.1f} |"
              f" {pc(u.get('h1'))} {pc(u.get('d1'))} {pc(u.get('out'))} {pc(u.get('o_d1'))}")

    print("\n=== 値動き (perp、告知の直前の値から) ===")
    for k, name in (("pre24h", "告知の前 24 時間"), ("pre1h", "告知の前 1 時間"), ("m5", "+5 分"), ("h1", "+1 時間"), ("d1", "+24 時間"), ("d7", "+7 日"), ("d14", "+14 日"), ("out", "結末の告知まで")):
        print(stats([r["m"].get(k) for r in rows], f"{name:10s} そのまま "))
        print(stats([r["m"].get(k + "_b") for r in rows], f"{name:10s} BTC 対比"))
    print("告知の日ごと:")
    for k, name in (("h1", "+1 時間"), ("d1", "+24 時間"), ("d7", "+7 日"), ("d14", "+14 日"), ("out", "結末の告知まで")):
        print(stats(by_group(rows, lambda r: kst_day(r["t"]), lambda r: r["m"].get(k + "_b")), f"  {name:10s} BTC 対比"))
    print("結末の告知のあと (結末の告知の分の始値から):")
    for oc, on in (("rel", "解除"), ("end", "廃止")):
        rr = [r for r in rows if r["outcome"] == oc]
        for k, name in (("o_m5", "+5 分"), ("o_h1", "+1 時間"), ("o_d1", "+24 時間")):
            print(stats([r["m"].get(k) for r in rr], f"  {on} {name:8s} そのまま "))
            print(stats([r["m"].get(k + "_b") for r in rr], f"  {on} {name:8s} BTC 対比"))
    print("結末ごとの、指定 → 結末の告知 (BTC 対比):")
    for oc, on in (("rel", "解除"), ("end", "廃止")):
        print(stats([r["m"].get("out_b") for r in rows if r["outcome"] == oc], f"  {on}"))
    print("告知 +5 分から 14 日の間の高値 (売値から):", stats([r["m"].get("max_up_14d") for r in rows]))
    mu = [r["m"]["max_up_14d"] for r in rows if r["m"].get("max_up_14d") is not None]
    print(f"  +20% 超 {sum(x >= .2 for x in mu)}/{len(mu)}、+50% 超 {sum(x >= .5 for x in mu)}/{len(mu)}")

    done = [r for r in rows if r["outcome"] != "pending"]
    report_trades(done, "売る形 A・B: 結末が出た全部")
    report_trades([r for r in done if r["outcome"] == "rel"], "結末 = 解除")
    report_trades([r for r in done if r["outcome"] == "end"], "結末 = 廃止")
    for y in sorted({iso(r["t"])[:4] for r in done}):
        report_trades([r for r in done if iso(r["t"])[:4] == y], f"{y} 年")
    report_trades([r for r in done if r["urge_before"] is None], "先に「유의 촉구」が出ていなかったものだけ (参考)")

    # Upbit の現物
    ups = [r for r in rows if r["up"]]
    print(f"\n=== Upbit の KRW 現物 (今も足が取れる銘柄だけ: {len(ups)}/{len(rows)} 件。廃止済みの銘柄は取れない) ===")
    for k, name in (("m5", "+5 分"), ("h1", "+1 時間"), ("d1", "+24 時間"), ("d7", "+7 日"), ("d14", "+14 日"), ("out", "結末の告知まで"), ("o_h1", "結末の告知の +1 時間"), ("o_d1", "結末の告知の +24 時間")):
        print(stats([r["up"].get(k) for r in ups], f"{name:12s} Upbit "))
        print(stats([r["m"].get(k) for r in ups], f"{name:12s} perp  "))
        gap = [(1 + r["up"][k]) / (1 + r["m"][k]) - 1 for r in ups if r["up"].get(k) is not None and r["m"].get(k) is not None]
        print(stats(gap, f"{name:12s} Upbit ÷ perp − 1 (為替込み)"))
    for oc, on in (("rel", "解除"), ("end", "廃止")):
        rr = [r for r in ups if r["outcome"] == oc]
        print(stats([r["up"].get("o_d1") for r in rr], f"  {on}の告知の +24 時間 Upbit"), "|", stats([r["m"].get("o_d1") for r in rr], "perp"))
    print("告知の時刻の確かめ (売買代金が最大の分 − 告知の分。±120 分の窓):")
    pk = [r["up"]["peak_min"] for r in ups if r["up"].get("peak_min") is not None]
    print("  Upbit 現物:", sorted(pk), f"| 0〜+5 分に山: {sum(0 <= x <= 5 for x in pk)}/{len(pk)}")
    print("  Upbit 現物で 1 分に 1% 以上動いた最初の分 (−30〜+30 分):", sorted(r["up"]["first_1pct_min"] for r in ups if r["up"].get("first_1pct_min") is not None),
          "| 動きなし", sum(r["up"].get("first_1pct_min") is None for r in ups))
    pk = [r["m"]["peak_min"] for r in rows if r["m"].get("peak_min") is not None]
    print("  perp:", sorted(pk), f"| 0〜+5 分に山: {sum(0 <= x <= 5 for x in pk)}/{len(pk)}")
    vr = [r["m"]["vol_ratio"] for r in rows if r["m"].get("vol_ratio")]
    if vr:
        print(f"  perp の告知後 5 分の売買代金 ÷ 直前 60 分の 1 分平均: 中央値 {st.median(vr):.1f} 倍、3 倍以上 {sum(x >= 3 for x in vr)}/{len(vr)}")

    # 似た規模の銘柄
    ctl = []
    if "--no-ctl" not in sys.argv:
        excl = {r["m"]["psym"] for r in rows}
        ctl = control([r for r in done if r["m"]["venue"] == "bn"], excl)
        print(f"\n=== 似た売買代金の Binance perp との比較 (日足の始値どうし、告知の翌日 → 結末の告知の翌日。{len(ctl)} 件) ===")
        print(stats([c["mine"] for c in ctl], "指定された銘柄      "))
        print(stats([c["peer_med"] for c in ctl], "似た銘柄の中央値    "))
        print(stats([c["mine"] - c["peer_med"] for c in ctl], "差 (指定 − 似た銘柄)"))
        print(stats(by_group(ctl, lambda c: kst_day(c["t"]), lambda c: c["mine"] - c["peer_med"]), "差、告知の日ごと    "))
        print(f"似た銘柄の中での順位 (0 = いちばん下げた): 中央値 {st.median(c['pct_rank'] for c in ctl):.2f}、下位 1/4 に入った {sum(c['pct_rank'] < .25 for c in ctl)}/{len(ctl)}" if ctl else "")

    # Binance の廃止告知との重なり
    idx = binance_delist_index()
    mon = monitoring_events()
    mon_idx = {}
    for a in mon:
        for s in a["syms"]:
            mon_idx.setdefault(s, []).append(a["t"])
    print("\n=== Binance の上場廃止カテゴリの告知との重なり (perp があった指定だけ。指定の 60 日前 〜 結末 (無ければ +14 日) の 60 日後) ===")
    n_ov = n_during = 0
    for r in rows:
        lo, hi = r["t"] - 60 * D, (r["t_out"] or r["t"] + 14 * D) + 60 * D
        names_ = ALIAS.get(r["sym"], [r["sym"]])
        hits = sorted((t, ti) for s in names_ for t, ti in idx.get(s, []) if lo <= t <= hi)
        spot = [(t, ti) for t, ti in hits if re.match(r"Binance Will Delist ", ti)]
        mt = sorted(t for s in names_ for t in mon_idx.get(s, []) if t <= r["t"])
        r["bn_delist"] = [(iso(t), ti) for t, ti in hits]
        r["bn_spot_delist"] = [iso(t) for t, _ in spot]
        r["bn_mon_before"] = iso(mt[-1]) if mt else None
        if spot:
            n_ov += 1
            hold_end = r["t_out"] or r["t"] + 14 * D
            if any(r["t"] <= t <= hold_end for t, _ in spot):
                n_during += 1
        if hits or mt:
            print(f"{r['sym']:7s} 指定 {iso(r['t'])} 結末 {r['outcome']} {iso(r['t_out']) if r['t_out'] else '-'} | Monitoring Tag が先: {r['bn_mon_before']} | " +
                  " / ".join(f"{iso(t)} {ti[:70]}" for t, ti in hits))
    print(f"Binance の現物廃止の告知 (「Binance Will Delist …」) が窓の中にあった: {n_ov}/{len(rows)} 件、うち持っている間 (指定 〜 結末) に出た: {n_during} 件")
    print(f"指定より前に Binance の Monitoring Tag が付いていた: {sum(r['bn_mon_before'] is not None for r in rows)}/{len(rows)} 件")

    # Monitoring Tag
    mrows = []
    if "--no-mon" not in sys.argv:
        print(f"\n=== Binance の Monitoring Tag の付与の告知: {len(mon)} 本、銘柄 {sum(len(a['syms']) for a in mon)} ===")
        for a in mon:
            print(" ", iso(a["t"]), a["syms"], "|", a["title"][:110])
        for a in mon:
            for s in a["syms"]:
                v = find_venues(s, a["t"])
                if "bn" not in v and "by" not in v:
                    mrows.append({"sym": s, "t": a["t"], "m": None})
                    continue
                m = measure(s, v, a["t"], None, hold_fixed=14 * D)
                mrows.append({"sym": s, "t": a["t"], "m": m, "outcome": "fixed14d"})
                print("mon", s, iso(a["t"]), "ok" if m else "足なし", file=sys.stderr)
        mok = [r for r in mrows if r["m"]]
        print(f"perp があって足が取れた: {len(mok)}/{len(mrows)} 銘柄、告知 {len({r['t'] for r in mok})} 本")
        for k, name in (("pre24h", "告知の前 24 時間"), ("m5", "+5 分"), ("h1", "+1 時間"), ("d1", "+24 時間"), ("d7", "+7 日"), ("d14", "+14 日")):
            print(stats([r["m"].get(k) for r in mok], f"{name:10s} そのまま "))
            print(stats([r["m"].get(k + "_b") for r in mok], f"{name:10s} BTC 対比"))
        for k, name in (("d1", "+24 時間"), ("d7", "+7 日"), ("d14", "+14 日")):
            print(stats(by_group(mok, lambda r: r["t"], lambda r: r["m"].get(k + "_b")), f"  告知ごと {name} BTC 対比"))
        report_trades([r for r in mok if r["m"].get("A")], "Monitoring Tag: 告知 +5 分で売り、14 日後に買い戻す (A') / + 20% の損切り (B')")
        pk = [r["m"]["peak_min"] for r in mok if r["m"].get("peak_min") is not None]
        print("  perp の売買代金が最大の分 − 告知の分:", sorted(pk), f"| 0〜+5 分に山: {sum(0 <= x <= 5 for x in pk)}/{len(pk)}")
        for r in mok:
            a, b = r["m"].get("A") or {}, r["m"].get("B") or {}
            print(f"  {iso(r['t'])} {r['sym']:8s} {r['m']['venue']} +1h {pc(r['m'].get('h1'))} +24h {pc(r['m'].get('d1'))} +7d {pc(r['m'].get('d7'))} +14d {pc(r['m'].get('d14'))} | A {pc(a.get('pnl'))} B {pc(b.get('pnl'))}{'*' if b.get('hit') else ' '} 途中高値 {pc(a.get('mae'))}")

    out = sys.argv[-1] if sys.argv[-1].endswith(".json") else "/tmp/upbit_caution.json"
    json.dump({"fetched": iso(NOW), "events": events, "control": ctl, "monitoring": mrows}, open(out, "w"), ensure_ascii=False, indent=1, default=str)
    print("\n保存:", out)


if __name__ == "__main__":
    main()
