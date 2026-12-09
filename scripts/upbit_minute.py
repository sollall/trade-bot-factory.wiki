"""Upbit のウォン市場の上場を分単位で取り直し、上場前から Binance に USDT 無期限があった銘柄の
その後の値動きを BTC 対比で測る (実測結果 6 節 `upbit.py` の測り直し)。

- 上場時刻: 今も KRW 市場にある銘柄は Upbit の最初の 1 分足 (公開 API の candles)。
  上場廃止などで candles が取れない銘柄は、Upbit の公告本文の「거래지원 개시 시점」(分まで、KST)。
- 公告: https://api-manager.upbit.com/api/v1/announcements (category=trade) の
  「KRW 마켓 디지털 자산 추가」「신규 거래지원 안내 (KRW ...)」。公告の時刻も別の起点として使う。
- 値段: Binance USDT 無期限の 1 分足の始値 (fapi klines)。BTCUSDT 無期限で割って BTC 対比。
使い方: python3 -I upbit_minute.py  (結果を upbit_minute.json に書き、集計を表示する)
"""
import json, re, time, urllib.request, statistics as st, datetime as dt, sys

UA = {"user-agent": "research", "accept": "application/json"}
START, END = "2025-01-01", "2026-11-20"   # 上場日の範囲 (+14 日が取れるところまで)
KST = dt.timezone(dt.timedelta(hours=9))


def get(u, tries=5):
    err = None
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            err = e; time.sleep(1 + 2 * i)
        except Exception as e:
            err = e; time.sleep(1 + 2 * i)
    raise err


def ms(t):
    return int(t.timestamp() * 1000)


def collect():
    global ann, ev
    # ---- 1. Upbit の公告から KRW 市場への追加を拾う ----
    def announcements():
        out, page = [], 1
        while True:
            d = get(f"https://api-manager.upbit.com/api/v1/announcements?os=web&page={page}&per_page=20&category=trade")
            ns = d["data"]["notices"]
            if not ns:
                break
            out += ns
            if ns[-1]["first_listed_at"] < "2024-12-01":
                break
            page += 1; time.sleep(0.3)
        return out


    def parse_start(body, year):
        """本文の表の「거래지원 개시 시점」欄 (例: 12월 9일 21시 예정 / 1월 3일 17시 30분) を KST の時刻にする。"""
        m = re.search(r"(\d{1,2})월\s*(\d{1,2})일\s*(\d{1,2})시(?:\s*(\d{1,2})분)?", body.split("거래지원 개시 시점", 1)[-1])
        if not m:
            return None
        mo, d, h, mi = int(m[1]), int(m[2]), int(m[3]), int(m[4] or 0)
        return dt.datetime(year, mo, d, h, mi, tzinfo=KST)


    notes = announcements()
    print("公告 (거래) 件数", len(notes), "最古", notes[-1]["first_listed_at"], file=sys.stderr)
    ann = {}   # coin -> {"ann": 公告時刻, "start": 本文の開始時刻, "title": ...}
    for n in sorted(notes, key=lambda n: n["first_listed_at"]):
        t = n["title"]
        if "KRW" not in t or not ("추가" in t or "신규 거래지원" in t):
            continue
        if "변경" in t or "연기" in t or "종료" in t or "유의" in t:
            # 開始時刻の変更・延期は本文の時刻だけ取り直す (下で上書き)
            pass
        at = dt.datetime.fromisoformat(n["first_listed_at"])
        if not (START <= at.astimezone(dt.timezone.utc).strftime("%Y-%m-%d") <= END):
            continue
        for coin in re.findall(r"\(([A-Z0-9]{2,15})\)", t):
            if coin in ("KRW", "BTC", "USDT"):
                continue
            if coin in ann and "변경" not in t and "연기" not in t:
                continue
            det = get(f"https://api-manager.upbit.com/api/v1/announcements/{n['id']}"); time.sleep(0.3)
            start = parse_start(det["data"]["body"], at.year) if det else None
            if start and start < at - dt.timedelta(days=1):   # 年をまたぐ (12 月公告で 1 月開始)
                start = start.replace(year=at.year + 1)
            rec = ann.setdefault(coin, {"ann": at, "title": t})
            if start:
                rec["start"] = start
    print("KRW 追加の公告で拾えた銘柄", len(ann), file=sys.stderr)

    # ---- 2. 今 KRW 市場にある銘柄は最初の 1 分足 ----
    krw = {m["market"][4:] for m in get("https://api.upbit.com/v1/market/all") if m["market"].startswith("KRW-")}


    def first_minute(c):
        m = f"KRW-{c}"
        r = get(f"https://api.upbit.com/v1/candles/months?market={m}&count=200"); time.sleep(0.12)
        if not r:
            return None
        m0 = r[-1]["candle_date_time_utc"][:10]
        if not (START[:7] <= m0[:7] <= END[:7]):
            return "old" if m0 < START else None
        to = (dt.datetime.fromisoformat(m0) + dt.timedelta(days=33)).strftime("%Y-%m-%dT00:00:00Z")
        d = get(f"https://api.upbit.com/v1/candles/days?market={m}&count=40&to={to}"); time.sleep(0.12)
        d0 = dt.datetime.fromisoformat(d[-1]["candle_date_time_utc"]).replace(tzinfo=dt.timezone.utc)
        to = (d0 + dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        h = get(f"https://api.upbit.com/v1/candles/minutes/60?market={m}&count=24&to={to}"); time.sleep(0.12)
        h0 = dt.datetime.fromisoformat(h[-1]["candle_date_time_utc"]).replace(tzinfo=dt.timezone.utc)
        to = (h0 + dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        x = get(f"https://api.upbit.com/v1/candles/minutes/1?market={m}&count=60&to={to}"); time.sleep(0.12)
        return dt.datetime.fromisoformat(x[-1]["candle_date_time_utc"]).replace(tzinfo=dt.timezone.utc)


    ev = {}   # coin -> dict(t0, src, ann, listed_now)
    for c in sorted(krw):
        f = first_minute(c)
        if isinstance(f, dt.datetime):
            ev[c] = {"t0": f, "src": "1分足", "listed_now": True}
    for c, a in ann.items():
        e = ev.get(c)
        if e is None and c not in krw and a.get("start"):
            ev[c] = {"t0": a["start"].astimezone(dt.timezone.utc), "src": "公告本文", "listed_now": False}
            e = ev[c]
        if e is not None and e["t0"] - a["ann"] < dt.timedelta(days=2):   # 2 日より前の公告は別の市場の話
            e["ann"] = a["ann"].astimezone(dt.timezone.utc)
            e["ann_start"] = a.get("start")
    noann = sorted(c for c, e in ev.items() if "ann" not in e)
    print("1分足で見つけた新規 KRW", sum(e["src"] == "1分足" for e in ev.values()),
          "上場廃止で公告から", sum(e["src"] == "公告本文" for e in ev.values()),
          "公告が見つからない", noann, file=sys.stderr)

    # ---- 3. Binance 無期限 ----
    info = get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]
    perps = {}
    for s in info:
        if s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL":
            perps.setdefault(s["baseAsset"], s)
    _cache = {}


    def px(sym, t_ms):
        """t_ms を含む 1 分足の始値。無ければ None。"""
        t_ms -= t_ms % 60000
        k = (sym, t_ms)
        if k not in _cache:
            r = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1m&startTime={t_ms}&limit=1")
            time.sleep(0.05)
            _cache[k] = float(r[0][1]) if r and r[0][0] == t_ms else None
        return _cache[k]


    H = {"1h": 3600_000, "1d": 86400_000, "7d": 7 * 86400_000, "14d": 14 * 86400_000}
    rows, skipped = [], []
    for c, e in sorted(ev.items(), key=lambda kv: kv[1]["t0"]):
        s = perps.get(c) or perps.get("1000" + c) or perps.get("1000000" + c)
        t0 = ms(e["t0"])
        if not s:
            skipped.append((c, "Binance に USDT 無期限なし")); continue
        if s["onboardDate"] > t0 - 86400_000:
            skipped.append((c, "Binance 無期限の上場が Upbit の 1 日前より後")); continue
        sym = s["symbol"]
        p0, b0 = px(sym, t0), px("BTCUSDT", t0)
        if p0 is None:
            skipped.append((c, "上場時刻の 1 分足なし")); continue
        r = {"coin": c, "sym": sym, "t0": e["t0"].isoformat(), "src": e["src"], "listed_now": e["listed_now"]}
        if e.get("ann"):
            r["ann"] = e["ann"].isoformat()
        for k, h in H.items():
            p, b = px(sym, t0 + h), px("BTCUSDT", t0 + h)
            if p and b:
                r[k] = (p / p0) / (b / b0) - 1
        p, b = px(sym, t0 - 86400_000), px("BTCUSDT", t0 - 86400_000)
        if p and b:
            r["pre1d"] = (p0 / p) / (b0 / b) - 1          # 上場前 24 時間 (公告の反応を含む)
        if e.get("ann") and ms(e["ann"]) < t0:
            ta = ms(e["ann"]); p, b = px(sym, ta), px("BTCUSDT", ta)
            if p and b:
                r["ann_to_t0"] = (p0 / p) / (b0 / b) - 1   # 公告 → 取引開始
                for k in ("7d", "14d"):
                    q, bb = px(sym, ta + H[k]), px("BTCUSDT", ta + H[k])
                    if q and bb:
                        r["ann_" + k] = (q / p) / (bb / b) - 1
        rows.append(r)
    json.dump({"rows": rows, "skipped": skipped, "noann": noann}, open("upbit_minute.json", "w"), ensure_ascii=False, indent=1)
    return rows, skipped




if "--from-json" in sys.argv:   # 取り直さずに集計だけ (upbit_minute.json を使う)
    _d = json.load(open("upbit_minute.json")); rows, skipped = _d["rows"], _d["skipped"]
    for r in rows:   # 公告が取引開始より 2 日以上前なら別の市場の公告とみなして捨てる
        if "ann" in r and (dt.datetime.fromisoformat(r["t0"]) - dt.datetime.fromisoformat(r["ann"])).days >= 2:
            for k in ("ann", "ann_to_t0", "ann_7d", "ann_14d"):
                r.pop(k, None)
else:
    rows, skipped = collect()

# ---- 4. 集計 ----
def stats(xs):
    n = len(xs)
    if n < 3:
        return f"n={n}"
    m, sd = st.mean(xs), st.stdev(xs)
    return f"n={n} 平均 {m*100:+.1f}% 中央値 {st.median(xs)*100:+.1f}% t={m/(sd/n**.5):+.1f} 上げ {sum(x>0 for x in xs)/n:.0%}"


def trimmed(xs):
    s = sorted(xs)
    k = max(1, round(len(s) * 0.1))
    return f"上位3件除く 平均 {st.mean(s[:-3])*100:+.1f}% t={st.mean(s[:-3])/(st.stdev(s[:-3])/len(s[:-3])**.5):+.1f} | 上位10%({k}件)除く 平均 {st.mean(s[:-k])*100:+.1f}% | 上下10%除く 平均 {st.mean(s[k:-k])*100:+.1f}%"


print("対象", len(rows), "うち上場廃止 (公告から)", sum(not r["listed_now"] for r in rows))
for k in ("pre1d", "ann_to_t0", "1h", "1d", "7d", "14d", "ann_7d", "ann_14d"):
    xs = [r[k] for r in rows if k in r]
    print(f"[{k}] {stats(xs)}")
    if k in ("7d", "14d", "ann_7d", "ann_14d") and len(xs) > 10:
        print("    ", trimmed(xs))
        s = sorted(xs); print("     最小 %+.0f%% 10%%点 %+.0f%% 90%%点 %+.0f%% 最大 %+.0f%%" % (s[0]*100, s[len(s)//10]*100, s[-len(s)//10-1]*100, s[-1]*100))
        top = sorted(((r[k], r["coin"]) for r in rows if k in r), reverse=True)[:5]
        print("     上位", ", ".join(f"{c} {v*100:+.0f}%" for v, c in top))
for y in ("2025", "2026"):
    for k in ("1h", "1d", "7d", "14d"):
        xs = [r[k] for r in rows if k in r and r["t0"].startswith(y)]
        print(f"{y} [{k}] {stats(xs)}")
for name, f in (("今も上場", lambda r: r["listed_now"]), ("上場廃止", lambda r: not r["listed_now"]),
                ("上場前24hで +10%以上", lambda r: r.get("pre1d", 0) > 0.10),
                ("上場前24hで +10%未満", lambda r: r.get("pre1d", 0) <= 0.10)):
    for k in ("7d", "14d"):
        print(f"{name} [{k}] {stats([r[k] for r in rows if k in r and f(r)])}")
print("除外", len(skipped), {why: sum(w == why for _, w in skipped) for why in set(w for _, w in skipped)})

# ---- 5. 売り側から見た補足: 7 日間の資金調達率の合計と、途中の最大の上げ (BTC 対比ではなく銘柄だけ) ----
print("--- 補足 (取引開始から 7 日) ---")
fund, mae = [], []
for r in rows:
    t0 = int(dt.datetime.fromisoformat(r["t0"]).timestamp() * 1000)
    f = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={r['sym']}&startTime={t0}&endTime={t0 + 7*86400_000}&limit=100")
    time.sleep(0.3)
    if f:
        fund.append(sum(float(x["fundingRate"]) for x in f))
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={r['sym']}&interval=1h&startTime={t0 - t0 % 3600_000}&limit=169")
    time.sleep(0.1)
    if k and len(k) > 100:
        p0 = float(k[0][1]); mae.append(max(float(x[2]) for x in k) / p0 - 1)
print("資金調達率の 7 日合計 (正 = 買いが払う = 売りが受け取る):", stats(fund))
print("7 日の途中の最高値 / 取引開始の価格 - 1:", stats(mae))
s = sorted(mae); print("    50%%点 %+.0f%% 75%%点 %+.0f%% 90%%点 %+.0f%% 最大 %+.0f%%" % (s[len(s)//2]*100, s[len(s)*3//4]*100, s[len(s)*9//10]*100, s[-1]*100))
# 年の半分ずつ・前後半で向きが揃うか
for name, lo, hi in (("2025 前半", "2025-01", "2025-07"), ("2025 後半", "2025-07", "2026-01"), ("2026 前半", "2026-01", "2026-07"), ("2026 後半", "2026-07", "2027-01")):
    print(name, "[7d]", stats([r["7d"] for r in rows if "7d" in r and lo <= r["t0"][:7] < hi]))
