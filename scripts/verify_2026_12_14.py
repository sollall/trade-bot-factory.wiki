"""[[Polymarket]]・[[Coincheck]]・[[TON]] の検証用の取り直し (2026-12-14。公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

書いた人のスクリプト (pages_polymarket_coincheck.py、pages8.py) とは別に書いた。計算の決まり:
ボラ = 対数収益率の標準偏差 (n-1) × √365、相関・ベータ・騰落率は普通の騰落率、funding の年率 = 期間の率の合計 ÷ 日数 × 365。

python3 -I scripts/verify_2026_12_14.py pm      # Polymarket (分布、板、410、geoblock)
python3 -I scripts/verify_2026_12_14.py cc      # Coincheck
python3 -I scripts/verify_2026_12_14.py ton     # 銘柄名、つないだ日足、出来事の日、funding、チェーンの値
"""
import collections
import datetime as dt
import json
import math
import statistics as st
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
DAY = 86400000


def get(url, body=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30) as r:
                b = r.read()
                return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < 3:
                time.sleep(8 * (i + 1))
                continue
            raise


def code(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return r.status, r.read()[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


# ---------------- Polymarket ----------------

def pm():
    G, C = "https://gamma-api.polymarket.com", "https://clob.polymarket.com"
    print("取得", now())
    tick, size, neg = collections.Counter(), collections.Counter(), collections.Counter()
    fee, fvol, flag, extra = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    ms_all, vol = [], 0.0
    for i in range(30):
        try:
            ms = get(f"{G}/markets?order=volume24hr&ascending=false&closed=false&active=true&limit=100&offset={i * 100}")
        except urllib.error.HTTPError as e:
            print(f"  offset {i * 100}: HTTP {e.code} {e.read()[:150]!r}")
            break
        if not ms:
            break
        for m in ms:
            ms_all.append(m)
            v = float(m.get("volume24hr") or 0)
            vol += v
            tick[m.get("orderPriceMinTickSize")] += 1
            size[m.get("orderMinSize")] += 1
            neg[m.get("negRisk")] += 1
            fs = m.get("feeSchedule") or {}
            k = (m.get("feeType"), fs.get("rate"), m.get("feesEnabled"))
            fee[k] += 1
            fvol[k] += v
            extra[(fs.get("exponent"), fs.get("takerOnly"), fs.get("rebateRate"))] += 1
            flag[(m.get("feesEnabled"), m.get("makerBaseFee"), m.get("takerBaseFee"))] += 1
        time.sleep(0.2)
    print(f"市場 {len(ms_all)} 件、24h 出来高の合計 {vol:,.0f}")
    print("刻み", dict(tick), "\n最小", dict(size), "\nnegRisk", dict(neg))
    for k, n in fee.most_common():
        print(f"  {n:5d} 件 24h {fvol[k]:>12,.0f}  feeType={k[0]} rate={k[1]} feesEnabled={k[2]}")
    print("exponent/takerOnly/rebateRate", dict(extra))
    print("feesEnabled/makerBaseFee/takerBaseFee", dict(flag))
    sports = sum(v for k, v in fvol.items() if k[0] and "sports" in k[0])
    print(f"スポーツの割合 {sports / vol:.1%}")
    print("上位の市場:")
    for m in ms_all[:10]:
        tok = json.loads(m.get("clobTokenIds") or "[]")
        try:
            b = get(f"{C}/book?token_id={tok[0]}") if tok else {}
        except urllib.error.HTTPError as e:  # 決着した直後の市場は板が無い (404)
            b = {"tick_size": f"HTTP {e.code}"}
        bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids", [])), reverse=True)
        asks = sorted((float(x["price"]), float(x["size"])) for x in b.get("asks", []))
        line = f"  {m['question'][:55]!r} 24h {float(m.get('volume24hr') or 0):,.0f} gamma 刻み {m.get('orderPriceMinTickSize')} 最小 {m.get('orderMinSize')}" \
               f" / book tick {b.get('tick_size')} min {b.get('min_order_size')} feeType {m.get('feeType')} secondsDelay {m.get('secondsDelay')}" \
               f" umaBond {m.get('umaBond')} umaReward {m.get('umaReward')} resolvedBy {m.get('resolvedBy')}"
        if bids and asks:
            mid = (bids[0][0] + asks[0][0]) / 2
            line += f" bid {bids[0][0]} ask {asks[0][0]} ±2c 買い {sum(p * q for p, q in bids if p >= mid - 0.02):,.0f} 売り {sum(p * q for p, q in asks if p <= mid + 0.02):,.0f}"
        print(line)
        if tok:
            print("    fee-rate", code(f"{C}/fee-rate?token_id={tok[0]}"), "tick-size", code(f"{C}/tick-size?token_id={tok[0]}"))
        time.sleep(0.3)
    tok = json.loads(ms_all[1].get("clobTokenIds") or "[]")[0]
    print("clob /prices-history:", code(f"{C}/prices-history?market={tok}&interval=1d&fidelity=60"))
    for q in (f"market={tok}&interval=1d&fidelity=60", f"token_id={tok}&interval=1d", f"asset={tok}&interval=1d"):
        print(f"data /v2/prices-history?{q[:12]}…:", code(f"https://data-api.polymarket.com/v2/prices-history?{q}"))
    print("gamma offset=2100:", code(f"{G}/markets?order=volume24hr&ascending=false&closed=false&active=true&limit=100&offset=2100"))
    g = get("https://polymarket.com/api/geoblock")
    g.pop("ip", None)  # 実行元の IP は出さない
    print("geoblock (この実行元の IP):", g)


# ---------------- Coincheck ----------------

def cc():
    B = "https://coincheck.com"
    print("取得", now())
    s = get(f"{B}/api/exchange_status")["exchange_status"]
    print(len(s), "組", collections.Counter(x["status"] for x in s))
    print("available:", [x["pair"] for x in s if x["status"] == "available"])
    print("その他:", [(x["pair"], x["status"]) for x in s if x["status"] != "available"])
    for pair in ("btc_jpy", "eth_jpy"):
        ob = get(f"{B}/api/order_books?pair={pair}")
        tk = get(f"{B}/api/ticker?pair={pair}")
        bids = [(float(p), float(q)) for p, q in ob["bids"]]
        asks = [(float(p), float(q)) for p, q in ob["asks"]]
        mid = (bids[0][0] + asks[0][0]) / 2
        print(f"{pair}: bid {bids[0][0]:,.0f} ask {asks[0][0]:,.0f} 幅 {asks[0][0] - bids[0][0]:,.0f} 円 ({(asks[0][0] - bids[0][0]) / mid * 1e4:.1f} bps)"
              f" 段数 {len(bids)}/{len(asks)} 24h 出来高 {float(tk['volume']):,.1f} (約 {float(tk['volume']) * mid / 1e8:.2f} 億円)"
              f" 高値 {tk['high']} 安値 {tk['low']}")
        for w in (0.001, 0.005):
            bq = sum(q for p, q in bids if p >= mid * (1 - w))
            aq = sum(q for p, q in asks if p <= mid * (1 + w))
            print(f"  ±{w:.1%}: 買い {bq:.2f} ({bq * mid / 1e4:,.0f} 万円) 売り {aq:.2f} ({aq * mid / 1e4:,.0f} 万円)")
        tr = get(f"{B}/api/trades?pair={pair}&limit=100")["data"]
        px = [p for p, _ in ob["bids"] + ob["asks"]] + [x["rate"] for x in tr]
        print(f"  整数でない価格 {sum(1 for p in px if float(p) != int(float(p)))} / {len(px)}、"
              f"約定 100 件 {tr[-1]['created_at']} 〜 {tr[0]['created_at']}、最小の約定 {min(float(x['amount']) for x in tr)}")
        print("  orders/rate buy 0.1:", get(f"{B}/api/exchange/orders/rate?order_type=buy&pair={pair}&amount=0.1"))
        time.sleep(0.5)


# ---------------- TON / GRAM ----------------

SPOT = "https://data-api.binance.vision/api/v3"
FUT = "https://fapi.binance.com/fapi/v1"
HL = "https://api.hyperliquid.xyz/info"


def kl(sym, **kw):
    q = "&".join(f"{k}={v}" for k, v in kw.items())
    return get(f"{SPOT}/klines?symbol={sym}&interval=1d&{q}")


def names():
    print("-- 銘柄名 (公開 API)")
    for lab, url in (("Binance 現物", f"{SPOT}/exchangeInfo?symbols=%5B%22TONUSDT%22,%22GRAMUSDT%22%5D"),):
        for s in get(url)["symbols"]:
            print(f"  {lab} {s['symbol']}: {s['status']}")
    for s in get(f"{FUT}/exchangeInfo")["symbols"]:
        if s["symbol"] in ("TONUSDT", "GRAMUSDT"):
            print(f"  Binance 先物 {s['symbol']}: {s['status']} deliveryDate {day(s['deliveryDate'])} onboard {day(s['onboardDate'])}")
    for cat in ("spot", "linear"):
        for sym in ("TONUSDT", "GRAMUSDT"):
            r = get(f"https://api.bybit.com/v5/market/instruments-info?category={cat}&symbol={sym}")["result"]["list"]
            print(f"  Bybit {cat} {sym}:", [(x["symbol"], x["status"]) for x in r] or "無し")
    for t in ("SPOT", "SWAP"):
        r = get(f"https://www.okx.com/api/v5/public/instruments?instType={t}")["data"]
        print(f"  OKX {t}:", [(x["instId"], x["state"]) for x in r if x["instId"] in ("TON-USDT", "GRAM-USDT", "TON-USDT-SWAP", "GRAM-USDT-SWAP")] or "無し")
    u = get(HL, {"type": "meta"})["universe"]
    print("  Hyperliquid:", [(x["name"], "isDelisted" if x.get("isDelisted") else "live", x.get("szDecimals"), x.get("maxLeverage")) for x in u if x["name"] in ("TON", "GRAM")])
    for p in ("TON-USD", "GRAM-USD"):
        c, b = code(f"https://api.exchange.coinbase.com/products/{p}")
        print(f"  Coinbase {p}: HTTP {c}", (json.loads(b).get("status"), json.loads(b).get("trading_disabled")) if c == 200 and b.endswith(b"}") else b[:120])


def series(fill):
    new = kl("GRAMUSDT", limit=400)[:-1]  # 最後の 1 本は途中の足
    old = [r for r in kl("TONUSDT", limit=1000) if float(r[5]) > 0 and r[0] < new[0][0]]
    rows = {r[0]: float(r[4]) for r in old + new}
    gap = [day(t) for t in range(old[-1][0] + DAY, new[0][0], DAY)]
    if fill:
        for t in range(old[-1][0] + DAY, new[0][0], DAY):
            rows[t] = float(old[-1][4])
    return rows, old, new, gap


def stats(rows, btc, n, lab):
    ts = sorted(t for t in rows if t in btc)[-(n + 1):]
    c, b = [rows[t] for t in ts], [btc[t] for t in ts]
    ra = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    rb = [b[i] / b[i - 1] - 1 for i in range(1, len(b))]
    la = [math.log(1 + x) for x in ra]
    cov = st.covariance(ra, rb)
    print(f"  {lab} 直近 {n} 日 ({day(ts[0])}〜{day(ts[-1])}、{len(ts)} 本): ボラ {st.stdev(la) * 365 ** 0.5:.1%}"
          f" 5% 超 {sum(1 for x in ra if abs(x) > 0.05)} 日 相関 {cov / st.stdev(ra) / st.stdev(rb):.3f} ベータ {cov / st.variance(rb):.3f}"
          f" 騰落率 {c[-1] / c[0] - 1:+.1%}")


def ton_price():
    print("-- つないだ日足 (Binance 現物 TONUSDT + GRAMUSDT)")
    btc = {r[0]: float(r[4]) for r in get(f"{SPOT}/klines?symbol=BTCUSDT&interval=1d&limit=400")[:-1]}
    rows, old, new, gap = series(True)
    print(f"  TONUSDT の最後 {day(old[-1][0])} 終値 {old[-1][4]} 出来高 {old[-1][5]} / GRAMUSDT の最初 {day(new[0][0])} 始値 {new[0][1]} 終値 {new[0][4]} / 足が無い日 {gap}")
    for n in (30, 90, 365):
        stats(rows, btc, n, "埋めた")
    stats(series(False)[0], btc, 364, "埋めない (07-01 を飛ばす)")
    stats({t: v for t, v in rows.items() if t >= new[0][0]}, btc, len(new) - 1, "GRAMUSDT だけ")
    ts = sorted(rows)[-366:]
    allr = {r[0]: r for r in old + new}
    hi = max((allr[t] for t in ts if t in allr), key=lambda r: float(r[2]))
    lo = min((allr[t] for t in ts if t in allr), key=lambda r: float(r[3]))
    print(f"  365 日の高値 {hi[2]} ({day(hi[0])}) 安値 {lo[3]} ({day(lo[0])}) 最新終値 {rows[ts[-1]]} 高値から {rows[ts[-1]] / float(hi[2]) - 1:+.1%}")
    # 07-01 にほかの場は動いていたか (Bybit 現物の日足)
    for sym in ("TONUSDT", "GRAMUSDT"):
        s = int(dt.datetime(2026, 6, 29, tzinfo=dt.timezone.utc).timestamp() * 1000)
        try:
            r = get(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={sym}&interval=D&start={s}&end={s + 4 * DAY}")["result"]["list"]
            print(f"  Bybit 現物 {sym} 06-29〜07-03:", [(day(int(x[0])), x[1], x[4]) for x in reversed(r)])
        except Exception as e:  # noqa: BLE001
            print(f"  Bybit 現物 {sym}: 取得失敗 {e}")
    print("-- 出来事の日 (終値どうし。かっこは BTC)")
    for d in ("2024-08-24", "2024-08-25", "2024-08-26", "2024-08-27", "2024-08-28", "2025-06-01", "2025-10-10", "2026-05-04", "2026-05-05",
              "2026-05-06", "2026-05-07", "2026-06-01", "2026-06-02", "2026-06-04", "2026-12-03", "2026-12-04"):
        s = int(dt.datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000) - DAY
        out = []
        for sym in ("TONUSDT" if d < "2026-07-02" else "GRAMUSDT", "BTCUSDT"):
            r = kl(sym, startTime=s, limit=2)
            pc = float(r[0][4])
            out.append(f"{sym} 前日終値 {r[0][4]} 終値 {r[1][4]} {float(r[1][4]) / pc - 1:+.1%} 安値 {float(r[1][3]) / pc - 1:+.1%} 高値 {float(r[1][2]) / pc - 1:+.1%}")
        print(" ", d, " / ".join(out))
    r = kl("TONUSDT", startTime=int(dt.datetime(2024, 8, 23, tzinfo=dt.timezone.utc).timestamp() * 1000), limit=4)
    b = kl("BTCUSDT", startTime=int(dt.datetime(2024, 8, 23, tzinfo=dt.timezone.utc).timestamp() * 1000), limit=4)
    print(f"  2024-08-23 終値 {r[0][4]} → 08-26 終値 {r[3][4]}: {float(r[3][4]) / float(r[0][4]) - 1:+.1%} (BTC {float(b[3][4]) / float(b[0][4]) - 1:+.1%})")
    r = kl("TONUSDT", startTime=int(dt.datetime(2026, 5, 3, tzinfo=dt.timezone.utc).timestamp() * 1000), limit=5)
    print(f"  2026-05-03 終値 {r[0][4]} → 05-07 終値 {r[4][4]}: {float(r[4][4]) / float(r[0][4]):.2f} 倍")


def fsum(lab, rows, end):
    for days in (90, 30, 7):
        x = [v for t, v in rows if end - days * DAY <= t <= end]
        print(f"  {lab} 直近 {days} 日: {len(x)} 回 平均 {sum(x) / len(x):.5%}/回 年率 {sum(x) / days * 365:.1%}"
              f" マイナス {sum(1 for v in x if v < 0) / len(x):.0%} 最小 {min(x):.4%}")


def ton_funding():
    print("-- funding (GRAM)")
    end = int(time.time() * 1000)
    start = end - 91 * DAY
    hl, t = [], start
    while True:
        r = get(HL, {"type": "fundingHistory", "coin": "GRAM", "startTime": t, "endTime": end})
        hl += [(x["time"], float(x["fundingRate"])) for x in r]
        if len(r) < 500:
            break
        t = r[-1]["time"] + 1
    fsum("Hyperliquid", hl, end)
    x = [v for t, v in hl if t >= end - 90 * DAY]
    print(f"    ちょうど 0.00125% の割合 {sum(1 for v in x if abs(v - 0.0000125) < 1e-9) / len(x):.0%}")
    bn = [(x["fundingTime"], float(x["fundingRate"])) for x in get(f"{FUT}/fundingRate?symbol=GRAMUSDT&startTime={start}&limit=1000")]
    fsum("Binance", bn, end)
    print("    Binance の間隔 (時間)", collections.Counter(round((bn[i][0] - bn[i - 1][0]) / 3600000) for i in range(1, len(bn))),
          [x for x in get(f"{FUT}/fundingInfo") if x["symbol"] == "GRAMUSDT"])
    by, e = [], end
    while e > start:
        r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol=GRAMUSDT&endTime={e}&limit=200")["result"]["list"]
        if not r:
            break
        by += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in r]
        e = int(r[-1]["fundingRateTimestamp"]) - 1
    fsum("Bybit", by, end)


def ton_chain():
    print("-- チェーンの値 (tonapi)")
    cfg = get("https://tonapi.io/v2/blockchain/config")
    sus = cfg.get("44") or {}
    acc, bal, stt = sus.get("accounts", []), 0, collections.Counter()
    for i in range(0, len(acc), 100):
        for x in get("https://tonapi.io/v2/accounts/_bulk", {"account_ids": acc[i:i + 100]})["accounts"]:
            bal += x["balance"] / 1e9
            stt[x["status"]] += 1
        time.sleep(1.5)
    until = sus.get("suspended_until", 0)
    print(f"  設定 44: {len(acc)} 口座 (重複を除くと {len(set(acc))})、残高 {bal:,.0f}、状態 {dict(stt)}、期限 {until} ="
          f" {dt.datetime.fromtimestamp(until, dt.timezone.utc):%Y-%m-%d %H:%M:%S} UTC")
    time.sleep(1.5)
    bf = get("https://tonapi.io/v2/accounts/0:ed1691307050047117b998b561d8de82d31fbf84910ced6eb5fc92e7485ef8a7")
    print(f"  {bf.get('name')}: 残高 {bf['balance'] / 1e9:,.0f}、最後の動き {dt.datetime.fromtimestamp(bf['last_activity'], dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
    time.sleep(1.5)
    v = get("https://tonapi.io/v2/blockchain/validators")
    s = sorted((int(x["stake"]) / 1e9 for x in v["validators"]), reverse=True)
    print(f"  検証役 {len(s)}、預け入れ {sum(s):,.0f}、上位 10 {sum(s[:10]):,.0f}、設定 17 {cfg.get('17')}")
    for x in get("https://api.llama.fi/v2/chains"):
        if x["name"] == "TON":
            print("  DefiLlama 預かり額", round(x["tvl"]))
    g = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=the-open-network")[0]
    print("  CoinGecko:", {k: g.get(k) for k in ("symbol", "name", "current_price", "market_cap", "total_supply", "circulating_supply", "ath", "ath_date")})


def ton():
    print("取得", now())
    for f in (names, ton_price, ton_funding, ton_chain):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            print(f"[{f.__name__}] 失敗: {e!r}")


if __name__ == "__main__":
    {"pm": pm, "cc": cc, "ton": ton}[sys.argv[1]]()
