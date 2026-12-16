"""fundingの比較 の 2026-12-16 追記分。多くの場 × BTC・ETH・SOL の資金調達率を直近 N 日で並べる。

公開 API だけ。鍵不要・読み取りだけ・標準ライブラリだけ。
    python3 -I funding_compare_2026_12_16.py [日数=90]

- 率はすべて「買いが払う向きが正」の小数 (1 回あたり)。年率は UTC の 1 日ごとに足した値の平均 × 365。
- 場: Binance・Bybit・OKX・Hyperliquid・Lighter (元の 5 か所、取り方は funding_compare.py と同じ)
       + KuCoin・MEXC・HTX・Gate・Bitget・Deribit・edgeX・Bitstamp
- Deribit は 1 時間ごとの行の interest_1h を足す (BTC・ETH はコイン建ての BTC-PERPETUAL・ETH-PERPETUAL、SOL は SOL_USDC-PERPETUAL)。
- edgeX は精算の回だけ (filterSettlementFundingRate=true)。
- Bitstamp は履歴が直近 100 回 (約 33 日) しか返らない。
- Variational は過去の実績を返す公開 API が無いので入れていない。
- 相場の様子として、Binance 現物の日足から期間の騰落率と最大下落を出す。
"""
import json, sys, time, urllib.request, statistics as st
from collections import defaultdict, Counter

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
COINS = ["BTC", "ETH", "SOL"]
EX = ["Binance", "Bybit", "OKX", "HL", "Lighter", "KuCoin", "MEXC", "HTX", "Gate", "Bitget", "Deribit", "edgeX", "Bitstamp"]
now = int(time.time()) // 3600 * 3600
start = now - DAYS * 86400


def get(url, data=None, tries=6):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(10 if "429" in str(e) else 2 + 2 * i)
    raise err


def sec(ms):
    return int(ms) // 1000


# ---- 元の 5 か所 (funding_compare.py と同じ) ----
def binance(c):
    out, t = {}, start * 1000
    while t < now * 1000:
        rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={c}USDT&startTime={t}&endTime={now * 1000}&limit=200")
        for r in rows:
            out[sec(r["fundingTime"])] = float(r["fundingRate"])
        if len(rows) < 200:
            break
        t = rows[-1]["fundingTime"] + 1
        time.sleep(0.5)
    return out


def bybit(c):
    out, end = {}, now * 1000
    while end > start * 1000:
        rows = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={c}USDT&startTime={start * 1000}&endTime={end}&limit=200")["result"]["list"]
        for r in rows:
            out[sec(r["fundingRateTimestamp"])] = float(r["fundingRate"])
        if len(rows) < 200:
            break
        end = int(rows[-1]["fundingRateTimestamp"]) - 1
        time.sleep(0.3)
    return out


def okx(c):
    out, after = {}, ""
    while True:
        rows = get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={c}-USDT-SWAP&limit=100" + (f"&after={after}" if after else ""))["data"]
        for r in rows:
            out[sec(r["fundingTime"])] = float(r["realizedRate"] or r["fundingRate"])
        if not rows or len(rows) < 100 or int(rows[-1]["fundingTime"]) < start * 1000:
            break
        after = rows[-1]["fundingTime"]
        time.sleep(0.3)
    return out


def hl(c):
    out, t = {}, start * 1000
    while t < now * 1000:
        rows = get("https://api.hyperliquid.xyz/info", {"type": "fundingHistory", "coin": c, "startTime": t, "endTime": now * 1000})
        for r in rows:
            out[round(r["time"] / 1000 / 3600) * 3600] = float(r["fundingRate"])
        if len(rows) < 500:
            break
        t = rows[-1]["time"] + 1
        time.sleep(3)
    time.sleep(3)
    return out


LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
_lt = {}


def lighter(c):
    if not _lt:
        _lt.update({x["symbol"]: x for x in get(LT + "orderBookDetails")["order_book_details"]})
    mid = _lt[c]["market_id"]
    out, end = {}, now
    while end > start:
        f = get(LT + f"fundings?market_id={mid}&resolution=1h&start_timestamp={start}&end_timestamp={end}&count_back=1000")["fundings"]
        if not f:
            break
        for r in f:
            out[r["timestamp"]] = float(r["rate"]) * (1 if r["direction"] == "long" else -1) / 100
        first = min(r["timestamp"] for r in f)
        if first >= end:
            break
        end = first - 1
        time.sleep(1.5)
    return out


# ---- 追加の場 ----
def kucoin(c):
    sym = {"BTC": "XBTUSDTM"}.get(c, c + "USDTM")
    out, end = {}, now * 1000
    while end > start * 1000:
        s = max(start * 1000, end - 30 * 86400000)
        for r in get(f"https://api-futures.kucoin.com/api/v1/contract/funding-rates?symbol={sym}&from={s}&to={end}")["data"]:
            out[sec(r["timepoint"])] = float(r["fundingRate"])
        end = s
        time.sleep(0.3)
    return out


def mexc(c):
    out, p = {}, 1
    while True:
        d = get(f"https://contract.mexc.com/api/v1/contract/funding_rate/history?symbol={c}_USDT&page_num={p}&page_size=100")["data"]
        rows = d["resultList"]
        for r in rows:
            out[sec(r["settleTime"])] = float(r["fundingRate"])
        if not rows or sec(rows[-1]["settleTime"]) < start or p >= d["totalPage"]:
            break
        p += 1
        time.sleep(0.3)
    return out


def htx(c):
    out, p = {}, 1
    while True:
        d = get(f"https://api.hbdm.com/linear-swap-api/v1/swap_historical_funding_rate?contract_code={c}-USDT&page_size=50&page_index={p}")["data"]
        rows = d["data"]
        for r in rows:
            out[sec(r["funding_time"])] = float(r["funding_rate"])
        if not rows or sec(rows[-1]["funding_time"]) < start or p >= d["total_page"]:
            break
        p += 1
        time.sleep(0.3)
    return out


def gate(c):
    out, end = {}, now
    while end > start:
        rows = get(f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={c}_USDT&limit=1000&from={start}&to={end}")
        for r in rows:
            out[int(r["t"])] = float(r["r"])
        if len(rows) < 1000:
            break
        end = min(int(r["t"]) for r in rows) - 1
        time.sleep(0.3)
    return out


def bitget(c):
    out, p = {}, 1
    while p < 30:
        rows = get(f"https://api.bitget.com/api/v2/mix/market/history-fund-rate?symbol={c}USDT&productType=usdt-futures&pageSize=100&pageNo={p}")["data"]
        for r in rows:
            out[sec(r["fundingTime"])] = float(r["fundingRate"])
        if not rows or sec(rows[-1]["fundingTime"]) < start:
            break
        p += 1
        time.sleep(0.3)
    return out


def deribit(c):
    name = {"BTC": "BTC-PERPETUAL", "ETH": "ETH-PERPETUAL"}.get(c, f"{c}_USDC-PERPETUAL")
    out, t = {}, start * 1000
    while t < now * 1000:
        e = min(t + 30 * 86400000, now * 1000)
        for r in get(f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name={name}&start_timestamp={t}&end_timestamp={e}")["result"]:
            out[sec(r["timestamp"])] = float(r["interest_1h"])
        t = e
        time.sleep(0.3)
    return out


EDGEX = "https://edgex-prod-v2.edgex.exchange/api/v2/public"
EDGEX_ID = {"BTC": "30000001", "ETH": "30000002", "SOL": "30000003"}


def edgex(c):
    out, off = {}, ""
    while True:
        url = (f"{EDGEX}/funding/getFundingRatePage?contractId={EDGEX_ID[c]}&size=100&filterSettlementFundingRate=true"
               f"&filterBeginTimeInclusive={start * 1000}&filterEndTimeExclusive={now * 1000}")
        if off:
            url += "&offsetData=" + off
        d = get(url)["data"]
        for r in d["dataList"]:
            out[sec(r["fundingTime"])] = float(r["fundingRate"])
        off = d.get("nextPageOffsetData") or ""
        if not off or not d["dataList"]:
            break
        time.sleep(0.3)
    return out


def bitstamp(c):
    h = get(f"https://www.bitstamp.net/api/v2/funding_rate_history/{c.lower()}usd-perp/")["funding_rate_history"]
    return {int(r["timestamp"]): float(r["funding_rate"]) for r in h}


FETCH = {"Binance": binance, "Bybit": bybit, "OKX": okx, "HL": hl, "Lighter": lighter, "KuCoin": kucoin, "MEXC": mexc,
         "HTX": htx, "Gate": gate, "Bitget": bitget, "Deribit": deribit, "edgeX": edgex, "Bitstamp": bitstamp}


def daily(h, step_h):
    d, n = defaultdict(float), defaultdict(int)
    for t, v in h.items():
        d[t // 86400] += v; n[t // 86400] += 1
    need = max(1, int(24 / step_h * 0.8))
    return {k: v for k, v in d.items() if n[k] >= need}


def interval(h):
    ts = sorted(h)
    return dict(Counter((b - a) // 3600 for a, b in zip(ts, ts[1:]) if b - a <= 8 * 3600 + 60).most_common())


def market():
    print("== 相場 (Binance 現物の日足、普通の騰落率) ==")
    for c in COINS:
        # 注: 日足は 00:00 UTC 始まりなので、start が 03:00 だと最初の足は翌日 (ページの相場の表の見出しはこれに合わせてある)
        k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={c}USDT&interval=1d&startTime={start * 1000}&limit=1000")
        cl = [float(x[4]) for x in k]
        o = float(k[0][1]); peak, mdd = o, 0
        for x in cl:
            peak = max(peak, x); mdd = min(mdd, x / peak - 1)
        mon = defaultdict(list)
        for x in k:
            mon[time.strftime("%Y-%m", time.gmtime(x[0] / 1000))].append(float(x[4]))
        print(f"  {c}: 始値 {o:,.2f} → 終値 {cl[-1]:,.2f} ({cl[-1] / o - 1:+.1%})、期間の最高値からの最大下落 {mdd:+.1%}、"
              f"月末の終値 {', '.join(f'{m} {v[-1]:,.0f}' for m, v in sorted(mon.items()))}")


print(f"期間 {DAYS} 日: {time.strftime('%Y-%m-%d %H:%M', time.gmtime(start))} 〜 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))}"
      f" (取得開始 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())})", flush=True)
market()
data, dd = {}, {}
for c in COINS:
    for e in EX:
        try:
            h = {t: v for t, v in FETCH[e](c).items() if start <= t < now}
        except Exception as err:
            print(f"  {c} {e}: 取得失敗 {err}", flush=True); h = {}
        data[c, e] = h
        iv = interval(h)
        step = max(iv, key=iv.get) if iv else 8
        dd[c, e] = daily(h, step)
        rng = f"{time.strftime('%m-%d %H:%M', time.gmtime(min(h)))}〜{time.strftime('%m-%d %H:%M', time.gmtime(max(h)))}" if h else "-"
        print(f"  {c} {e}: {len(h)} 回 {rng}, 間隔(時間:回) {iv}", flush=True)

first_day, last_day = start // 86400 + 1, now // 86400 - 1  # 端の欠けた日を外す
days_all = list(range(first_day, last_day + 1))
last30 = set(days_all[-30:])

print("\n== 各場 (年率 %、日ごとの合計の平均 × 365。マイナス・0 ちょうどは 1 回ごとの割合) ==")
for c in COINS:
    for e in EX:
        h, d = data[c, e], dd[c, e]
        ds = [d[k] * 365 * 100 for k in days_all if k in d]
        if not ds:
            print(f"{c:4s} {e:8s} データ無し"); continue
        d30 = [d[k] * 365 * 100 for k in days_all if k in d and k in last30]
        neg = sum(1 for v in h.values() if v < 0) / len(h)
        zero = sum(1 for v in h.values() if v == 0) / len(h)
        negd = sum(1 for v in ds if v < 0) / len(ds)
        print(f"{c:4s} {e:8s} 日数 {len(ds):3d} 年率 平均 {st.mean(ds):6.1f} 中央値 {st.median(ds):6.1f} 直近30日 {st.mean(d30) if d30 else float('nan'):6.1f} "
              f"マイナス {neg:5.1%} (日 {negd:5.1%}) 0ちょうど {zero:5.1%} 最大 {max(h.values()) * 100:+.4f}% 最小 {min(h.values()) * 100:+.4f}%", flush=True)

print("\n== Binance との差 (行の場 − Binance、年率 %、共通の日だけ。全期間 / 直近 30 日、日ごとの相関) ==")
for c in COINS:
    B = dd[c, "Binance"]
    for e in EX[1:]:
        A = dd[c, e]
        com = [k for k in days_all if k in A and k in B]
        if len(com) < 10:
            print(f"{c:4s} {e:8s} -"); continue
        diff = [(A[k] - B[k]) * 365 * 100 for k in com]
        d30 = [(A[k] - B[k]) * 365 * 100 for k in com if k in last30]
        cor = st.correlation([A[k] for k in com], [B[k] for k in com])
        print(f"{c:4s} {e:8s} 日数 {len(com):3d} 差 {st.mean(diff):+6.1f} 直近30日 {st.mean(d30):+6.1f} 相関 {cor:+.2f}", flush=True)

print("\n== 直近 30 日 (全場がそろう期間) の年率、3 銘柄の平均で並べる ==")
avg = {}
for e in EX:
    v = []
    for c in COINS:
        d = dd[c, e]
        x = [d[k] * 365 * 100 for k in days_all if k in d and k in last30]
        if x:
            v.append(st.mean(x))
    if len(v) == len(COINS):
        avg[e] = st.mean(v)
for e, v in sorted(avg.items(), key=lambda x: -x[1]):
    print(f"  {e:8s} {v:6.1f}")
