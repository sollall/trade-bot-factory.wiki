"""トークン化株・株 perp の規模と、本物の株価からのずれを公開 API で測る。

- 標準ライブラリだけ、鍵は不要、読み取りだけ。
- 使い方: python3 -I tokenized_stocks.py [size|dev|funding|all]   (既定は all)
- size    : いまの 24 時間出来高と建玉 (Hyperliquid HIP-3 の各 dex、Lighter、Binance・Bybit・OKX の株 perp と
            Binance の Pre-IPO perp、Kraken の xStocks、Binance の bStocks の一部)
- dev     : 本物の株価 (Yahoo Finance の 15 分足、時間外を含む) と、各場の 1 時間足を比べる。
            平日 (通常取引の時間) のずれと、週末 (金曜 20:00 ET → 日曜 20:00 ET) の動き。本物は直近 60 営業日、
            各場の足は取れる本数で長さが違う (Binance・Bybit 約 83 日、OKX 約 66 日、HL・Lighter・Gate 60 日、Kraken 30 日)。
- funding : NVDA・TSLA の perp の資金調達率、直近 30 日の年率 (Binance・Bybit・OKX・Hyperliquid xyz・Lighter)

決めごと
- 騰落率は普通の騰落率 (a / b − 1)。
- 「本物」は Yahoo Finance の非公式の公開エンドポイント。夜間の取引 (Blue Ocean など、日〜木 20:00〜翌 4:00 ET) は
  入っていないので、月曜の最初の値は 4:00 ET (時間外) と 9:30 ET (寄り) の 2 つを見る。
- 各場の足の「始値」を、その時刻の値段として使う。出来高 0 の足は捨てる (古い値が残るため)。
- USDT 建て・USD 建て・USDC 建てをそのまま比べている (ステーブルコインのずれ 0.0x% が混ざる)。
- 配当を枚数や倍率で返すトークンは、値段が株価 × 倍率になることがある。平日の比の中央値を「水準」として出し、
  ずれはその水準からの離れで見る。
"""
import datetime as dt
import json
import statistics as st
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
UA = {"User-Agent": "Mozilla/5.0 (research script)", "accept": "application/json"}
HL = "https://api.hyperliquid.xyz/info"
LT = "https://mainnet.zklighter.elliot.ai/api/v1/"
DAYS = 60
NOW = int(time.time())


def get(url, body=None, tries=4):
    h = dict(UA)
    data = None
    if body is not None:
        h["content-type"] = "application/json"
        data = json.dumps(body).encode()
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 2 * i)
    raise RuntimeError(f"{url}: {err}")


def pct(x, d=2):
    return f"{x * 100:+.{d}f}%"


# ---------------------------------------------------------------- size
# 株でも ETF でもないもの (商品・為替・金利・指数そのもの・暗号資産)。規模を分けるためだけの手作りの表。
NON_EQUITY = {
    "GOLD", "SILVER", "CL", "BRENTOIL", "WTIOIL", "WTI", "BRENT", "COPPER", "NATGAS", "PLATINUM", "PALLADIUM",
    "XAU", "XAG", "XCU", "XPT", "XPD", "EUR", "GBP", "JPY", "KRW", "EURUSD", "GBPUSD", "USDJPY", "USDKRW",
    "USDCHF", "USDCAD", "AUDUSD", "NZDUSD", "US10Y", "10Y", "2Y", "30Y", "BTCD", "TOTAL2", "OTHERS", "HYPE2",
    "PAXG", "URNM", "CORN", "WHEAT", "SOYBEAN", "COFFEE", "COCOA", "SUGAR", "ALUMINIUM", "NICKEL", "ZINC",
}


def size():
    print("== 規模 (取得 %s UTC) ==" % dt.datetime.now(UTC).strftime("%Y-%m-%d %H:%M"))
    # Hyperliquid HIP-3
    dexs = [d for d in get(HL, {"type": "perpDexs"}) if d]
    print("\n[Hyperliquid HIP-3] dex / 上場中の銘柄数 (うち株・ETF・株価指数・Pre-IPO とみなした数) / 24h 出来高 / 建玉 (百万ドル)")
    for d in dexs:
        meta, ctx = get(HL, {"type": "metaAndAssetCtxs", "dex": d["name"]})
        rows = []
        for u, c in zip(meta["universe"], ctx):
            if u.get("isDelisted"):
                continue
            name = u["name"].split(":")[-1]
            rows.append((name, float(c["dayNtlVlm"]), float(c["openInterest"]) * float(c["markPx"] or 0),
                         u.get("maxLeverage"), name not in NON_EQUITY))
        eq = [r for r in rows if r[4]]
        print(f"  {d['name']:5s} ({d.get('fullName')}): 全 {len(meta['universe'])} 上場中 {len(rows)} (株など {len(eq)})"
              f" / 全部 {sum(r[1] for r in rows) / 1e6:,.0f} 株など {sum(r[1] for r in eq) / 1e6:,.0f}"
              f" / 建玉 全部 {sum(r[2] for r in rows) / 1e6:,.0f} 株など {sum(r[2] for r in eq) / 1e6:,.0f}")
        if rows:
            top = sorted(rows, key=lambda r: -r[1])[:12]
            print("        上位: " + ", ".join(f"{r[0]}({r[1] / 1e6:.0f}M,{r[3]}x)" for r in top))
            lev = sorted({r[3] for r in eq})
            print(f"        株などの最大レバレッジ: {lev}")
        mult = sorted({m[1] for m in d.get("assetToFundingMultiplier") or []})
        if mult:
            print(f"        funding 倍率 (perpDexs の assetToFundingMultiplier に出ている値): {mult}")
        time.sleep(0.4)
    # Lighter
    ob = get(LT + "orderBookDetails")["order_book_details"]
    rw = [o for o in ob if o.get("market_type") == "perp" and o.get("status") == "active"
          and str(o.get("funding_premium_multiplier")) not in ("100", "None")]
    eq = [o for o in rw if o["symbol"].replace("USD", "") not in NON_EQUITY and o["symbol"] not in NON_EQUITY]
    f = lambda xs, k: sum(float(o[k]) for o in xs) / 1e6  # noqa: E731
    print(f"\n[Lighter] RWA・Pre-IPO の perp (funding_premium_multiplier が 100 以外) {len(rw)} (株・ETF・株価指数・Pre-IPO とみなした数 {len(eq)})"
          f" / 24h 出来高 {f(rw, 'daily_quote_token_volume'):,.0f} → 株など {f(eq, 'daily_quote_token_volume'):,.0f}"
          f" / 建玉 {f(rw, 'open_interest_usd'):,.0f} → 株など {f(eq, 'open_interest_usd'):,.0f}")
    top = sorted(eq, key=lambda o: -float(o["daily_quote_token_volume"]))[:12]
    print("        上位: " + ", ".join(f"{o['symbol']}({float(o['daily_quote_token_volume']) / 1e6:.0f}M,"
                                      f"{10000 // int(o['min_initial_margin_fraction'])}x)" for o in top))
    pre = [o for o in rw if str(o.get("funding_premium_multiplier")) == "1"]
    print("        倍率 1/100 (Pre-IPO・プレローンチ): " + ", ".join(
        f"{o['symbol']}({float(o['daily_quote_token_volume']) / 1e6:.1f}M)" for o in pre))
    # Binance
    ei = get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]
    tk = {x["symbol"]: x for x in get("https://fapi.binance.com/fapi/v1/ticker/24hr")}
    # underlyingType は EQUITY (米国株)・HK_EQUITY・KR_EQUITY・TW_EQUITY・CN_EQUITY・PREMARKET (Pre-IPO)・COMMODITY・FX
    tradfi = [s for s in ei if s.get("contractType") == "TRADIFI_PERPETUAL" and s["status"] == "TRADING"]
    kinds = {}
    for s in tradfi:
        kinds[s.get("underlyingType")] = kinds.get(s.get("underlyingType"), 0) + 1
    print(f"\n[Binance TradFi perp] 種類ごとの銘柄数: {kinds}")
    pre = [s["symbol"] for s in tradfi if s.get("underlyingType") == "PREMARKET"]
    print("        Pre-IPO (PREMARKET): " + ", ".join(f"{n}({float(tk[n]['quoteVolume']) / 1e6:.1f}M)" for n in pre if n in tk))
    eqs = [s for s in tradfi if s.get("underlyingType", "").endswith("EQUITY")]
    v = sorted(((float(tk[s["symbol"]]["quoteVolume"]), s["symbol"]) for s in eqs if s["symbol"] in tk), reverse=True)
    print(f"        株 (各国の EQUITY) {len(eqs)} 銘柄 / 24h 出来高 {sum(a for a, _ in v) / 1e6:,.0f} 百万 USDT"
          " (最大レバレッジは鍵の要る API にしか無いので出さない)")
    print("        上位: " + ", ".join(f"{n}({a / 1e6:.0f}M)" for a, n in v[:12]))
    oi = 0.0
    for a, n in v[:10]:
        o = get(f"https://fapi.binance.com/fapi/v1/openInterest?symbol={n}")
        oi += float(o["openInterest"]) * float(tk[n]["lastPrice"])
        time.sleep(0.1)
    print(f"        出来高上位 10 銘柄の建玉の合計 {oi / 1e6:,.0f} 百万 USDT")
    # Bybit
    ins, cur = [], ""
    while True:
        r = get("https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000" + (f"&cursor={cur}" if cur else ""))["result"]
        ins += r["list"]
        cur = r.get("nextPageCursor")
        if not cur:
            break
    kinds = {x["symbol"]: x.get("symbolType") for x in ins if x.get("symbolType") in ("stock", "ETF") and x["status"] == "Trading"}
    bt = get("https://api.bybit.com/v5/market/tickers?category=linear")["result"]["list"]
    v = sorted(((float(x["turnover24h"]), x["symbol"], float(x["openInterestValue"])) for x in bt if x["symbol"] in kinds), reverse=True)
    lev = sorted({float(x["leverageFilter"]["maxLeverage"]) for x in ins if x["symbol"] in kinds})
    print(f"\n[Bybit 株・ETF perp] {len(kinds)} 銘柄 / 24h 出来高 {sum(a for a, _, _ in v) / 1e6:,.0f} 百万 USDT"
          f" / 建玉 {sum(o for _, _, o in v) / 1e6:,.0f} / 最大レバレッジ {lev}")
    print("        上位: " + ", ".join(f"{n}({a / 1e6:.0f}M)" for a, n, _ in v[:12]))
    # OKX (instCategory 3 を株・ETF・Pre-IPO とみなす。TSLA・AAPL がここに入っているのを確かめた)
    oins = [x for x in get("https://www.okx.com/api/v5/public/instruments?instType=SWAP")["data"] if x.get("instCategory") == "3" and x["state"] == "live"]
    ot = {x["instId"]: x for x in get("https://www.okx.com/api/v5/market/tickers?instType=SWAP")["data"]}
    v = sorted(((float(ot[x["instId"]]["volCcy24h"]) * float(ot[x["instId"]]["last"]), x["instId"]) for x in oins if x["instId"] in ot), reverse=True)
    lev = sorted({float(x["lever"]) for x in oins})
    print(f"\n[OKX 株 perp (instCategory 3)] {len(oins)} 銘柄 / 24h 出来高 約 {sum(a for a, _ in v) / 1e6:,.0f} 百万 USDT / 最大レバレッジ {lev}")
    print("        上位: " + ", ".join(f"{n}({a / 1e6:.0f}M)" for a, n in v[:12]))
    # Kraken xStocks (現物)
    kt = get("https://api.kraken.com/0/public/Ticker?asset_class=tokenized_asset")["result"]
    v = sorted(((float(x["v"][1]) * float(x["p"][1]), n) for n, x in kt.items() if "SPV" not in n), reverse=True)
    print(f"\n[Kraken xStocks 現物] {len(v)} ペア (SPV の付く重複は除いた) / 24h 出来高 {sum(a for a, _ in v) / 1e6:,.1f} 百万ドル")
    print("        上位: " + ", ".join(f"{n}({a / 1e6:.2f}M)" for a, n in v[:10]))
    # Binance bStocks (現物、決め打ちの 10 銘柄だけ)
    names = ["NVDAB", "TSLAB", "SPYB", "QQQB", "GOOGLB", "MSTRB", "CRCLB", "SPCXB", "MUB", "AAPLB"]
    tot, parts = 0.0, []
    for n in names:
        try:
            x = get(f"https://api.binance.com/api/v3/ticker/24hr?symbol={n}USDT", tries=1)
            tot += float(x["quoteVolume"])
            parts.append(f"{n}({float(x['quoteVolume']) / 1e6:.1f}M)")
        except RuntimeError:
            parts.append(f"{n}(無し)")
    print(f"\n[Binance bStocks 現物、10 銘柄だけ] 24h 出来高 {tot / 1e6:,.1f} 百万 USDT: " + ", ".join(parts))


# ---------------------------------------------------------------- candles (1h): {ts(sec): (open, high, low, vol)}
def c_hl(coin):
    c = get(HL, {"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": (NOW - DAYS * 86400) * 1000, "endTime": NOW * 1000}})
    return {x["t"] // 1000: (float(x["o"]), float(x["h"]), float(x["l"]), float(x["v"])) for x in c}


def c_binance(sym, base="https://fapi.binance.com/fapi/v1/klines"):
    c = get(f"{base}?symbol={sym}&interval=1h&limit=1000") + []
    c0 = get(f"{base}?symbol={sym}&interval=1h&limit=1000&endTime={c[0][0] - 1}") if c else []
    return {x[0] // 1000: (float(x[1]), float(x[2]), float(x[3]), float(x[5])) for x in c0 + c}


def c_bybit(sym, cat="linear"):
    out, end = {}, NOW * 1000
    for _ in range(2):
        r = get(f"https://api.bybit.com/v5/market/kline?category={cat}&symbol={sym}&interval=60&limit=1000&end={end}")["result"]["list"]
        if not r:
            break
        for x in r:
            out[int(x[0]) // 1000] = (float(x[1]), float(x[2]), float(x[3]), float(x[5]))
        end = int(r[-1][0]) - 1
    return out


def c_okx(inst):
    out, after = {}, ""
    for _ in range(16):
        r = get(f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar=1H&limit=100" + (f"&after={after}" if after else ""))["data"]
        if not r:
            break
        for x in r:
            out[int(x[0]) // 1000] = (float(x[1]), float(x[2]), float(x[3]), float(x[5]))
        after = r[-1][0]
        time.sleep(0.15)
    return out


def c_kraken(pair):  # 直近 720 本 (30 日) しか返らない
    r = get(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60&asset_class=tokenized_asset")["result"]
    d = [v for k, v in r.items() if k != "last"][0]
    return {int(x[0]): (float(x[1]), float(x[2]), float(x[3]), float(x[6])) for x in d}


def c_gate(pair):
    out = {}
    for frm in (NOW - DAYS * 86400, NOW - DAYS * 43200):
        r = get(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={pair}&interval=1h&from={frm}&to={min(NOW, frm + DAYS * 43200)}")
        for x in r:  # [t, quote_vol, close, high, low, open, base_vol, closed]
            out[int(x[0])] = (float(x[5]), float(x[3]), float(x[4]), float(x[6]))
    return out


def c_lighter(mid):
    out, end = {}, NOW
    for _ in range(4):
        r = get(LT + f"candles?market_id={mid}&resolution=1h&start_timestamp={NOW - DAYS * 86400}&end_timestamp={end}&count_back=500").get("c") or []
        if not r:
            break
        for x in r:
            t = int(x["t"]) // 1000 if int(x["t"]) > 10**11 else int(x["t"])
            out[t] = (float(x["o"]), float(x["h"]), float(x["l"]), float(x.get("v", x.get("V", 1)) or 0))
        end = min(out) - 1
        if end < NOW - DAYS * 86400:
            break
    return out


def yahoo(sym):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=15m&range=60d&includePrePost=true&events=div%2Csplit")["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    bars = {t: (o, c) for t, o, c in zip(r["timestamp"], q["open"], q["close"]) if o and c}
    return bars, r.get("events") or {}


def lighter_ids():
    return {o["symbol"]: o["market_id"] for o in get(LT + "orderBookDetails")["order_book_details"] if o.get("market_type") == "perp"}


TICKERS = ["NVDA", "TSLA", "AAPL", "GOOGL", "MSTR", "SPY", "QQQ"]


def venues(lid):
    return [  # (名前, 種類, 取得関数)
        ("HL xyz (perp)", "perp", lambda s: c_hl("xyz:" + s)),
        ("Lighter (perp)", "perp", lambda s: c_lighter(lid[s])),
        ("Binance (perp)", "perp", lambda s: c_binance(s + "USDT")),
        ("Bybit (perp)", "perp", lambda s: c_bybit(s + "USDT")),
        ("OKX (perp)", "perp", lambda s: c_okx(s + "-USDT-SWAP")),
        ("bStocks@Binance 現物", "token", lambda s: c_binance(s + "BUSDT", "https://api.binance.com/api/v3/klines")),
        ("xStocks@Kraken 現物 (30日)", "token", lambda s: c_kraken(s + "xUSD")),
        ("xStocks@Bybit 現物", "token", lambda s: c_bybit(s + "XUSDT", "spot")),
        ("Ondo@Gate 現物", "token", lambda s: c_gate(s + "ON_USDT")),
    ]


def dev():
    print("== 本物の株価からのずれ (取得 %s UTC、直近 約 %d 日) ==" % (dt.datetime.now(UTC).strftime("%Y-%m-%d %H:%M"), DAYS))
    real, ev = {}, {}
    for s in TICKERS:
        real[s], ev[s] = yahoo(s)
        time.sleep(0.5)
    t0 = min(min(b) for b in real.values())
    print("本物の足: %s 〜 %s UTC" % (dt.datetime.fromtimestamp(t0, UTC).strftime("%Y-%m-%d %H:%M"),
                                dt.datetime.fromtimestamp(max(max(b) for b in real.values()), UTC).strftime("%Y-%m-%d %H:%M")))
    for s in TICKERS:
        for kind, d in ev[s].items():
            for e in d.values():
                when = dt.datetime.fromtimestamp(e["date"], UTC).strftime("%Y-%m-%d")
                print(f"  期間中の {kind}: {s} {when} {e.get('amount', e.get('splitRatio'))}")
    # 金曜の一覧 (本物の最後の足が金曜 19:45 ET 付近にある週だけ)
    fridays = []
    d = dt.datetime.fromtimestamp(t0, NY).date()
    while d < dt.datetime.fromtimestamp(NOW, NY).date():
        if d.weekday() == 4:
            fridays.append(d)
        d += dt.timedelta(1)
    lid = lighter_ids()
    for vname, kind, fn in venues(lid):
        wk_dev, ext_dev, level, rows = [], [], {}, []
        got = []
        for s in TICKERS:
            try:
                c = fn(s)
            except Exception as e:  # noqa: BLE001  (その場に銘柄が無い、取得の失敗、など)
                print(f"  ({vname}: {s} は取れなかったので抜く: {str(e)[:80]})")
                continue
            c = {t: x for t, x in c.items() if x[3] > 0}
            if len(c) < 100:
                continue
            got.append(s)
            rb = real[s]
            # 平日: 通常取引の時間 (10:00〜15:00 ET の正時)、時間外 (それ以外で本物の足がある正時 = 4:00〜9:00、16:00〜19:00 ET)
            reg, ext = [], []
            for t, x in c.items():
                if t not in rb:
                    continue
                h = dt.datetime.fromtimestamp(t, NY)
                if h.weekday() > 4:
                    continue
                r = x[0] / rb[t][0] - 1
                (reg if 10 <= h.hour <= 15 else ext).append(r)
            if len(reg) < 20:
                continue
            lv = st.median(reg)
            level[s] = lv
            wk_dev += [abs(r - lv) for r in reg]
            ext_dev += [abs(r - lv) for r in ext]
            # 週末
            for f in fridays:
                fri20 = int(dt.datetime(f.year, f.month, f.day, 20, tzinfo=NY).timestamp())
                sun20 = int(dt.datetime.combine(f + dt.timedelta(2), dt.time(20), tzinfo=NY).timestamp())
                mon = f + dt.timedelta(3)
                mon04 = int(dt.datetime.combine(mon, dt.time(4), tzinfo=NY).timestamp())
                mon0930 = int(dt.datetime.combine(mon, dt.time(9, 30), tzinfo=NY).timestamp())
                # 金曜の時間外の最後の足 (Yahoo の足は時期により 19:00 か 20:00 ET で終わる)
                last = [rb[t][1] for t in sorted(rb) if fri20 - 7200 <= t < fri20]
                if not last or mon0930 not in rb:
                    continue  # 祝日などで本物の足が無い週は捨てる
                ref = last[-1] * (1 + lv)  # その場の水準に合わせた「金曜の最後の本物の値」
                win = [c[t] for t in c if fri20 <= t < sun20]
                if len(win) < 12 or sun20 not in c:
                    continue
                hi = max(x[1] for x in win) / ref - 1
                lo = min(x[2] for x in win) / ref - 1
                wmove = c[sun20][0] / ref - 1
                g04 = (rb[mon04][0] / last[-1] - 1) if mon04 in rb else None
                g0930 = rb[mon0930][0] / last[-1] - 1
                start = (c[fri20][0] / ref - 1) if fri20 in c else None
                rows.append((s, f, hi, lo, wmove, g04, g0930, start, len(win)))
        if not level:
            print(f"\n[{vname}] データ無し")
            continue
        q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(len(xs) * p))]  # noqa: E731
        print(f"\n[{vname}] 銘柄 {','.join(level)}")
        print("  平日・通常取引の時間の水準 (場 ÷ 本物 − 1 の中央値): " + ", ".join(f"{s} {pct(v)}" for s, v in level.items()))
        print(f"  水準からの離れ |x|: 通常取引 n={len(wk_dev)} 中央値 {st.median(wk_dev) * 100:.2f}% 95%点 {q(wk_dev, .95) * 100:.2f}% 最大 {max(wk_dev) * 100:.2f}%"
              + (f" / 時間外 n={len(ext_dev)} 中央値 {st.median(ext_dev) * 100:.2f}% 95%点 {q(ext_dev, .95) * 100:.2f}%" if len(ext_dev) > 20 else ""))
        if len(rows) < 5:
            print(f"  週末: 使える組が {len(rows)} しか無い")
            continue
        rows4 = [r for r in rows if r[5] is not None]
        wm = [r[4] for r in rows4]
        g4 = [r[5] for r in rows4]
        g9 = [r[6] for r in rows]
        exc = [max(abs(r[2]), abs(r[3])) for r in rows]
        miss = [abs((1 + r[4]) / (1 + r[5]) - 1) for r in rows4]
        same = [r for r in rows4 if abs(r[4]) > 0.002 and abs(r[5]) > 0.002]
        hit = sum((r[4] > 0) == (r[5] > 0) for r in same)
        wkn = len({r[1] for r in rows})
        ab = lambda xs: [abs(x) for x in xs]  # noqa: E731
        mm = lambda xs: f"中央値 {st.median(xs) * 100:.2f}% 平均 {st.mean(xs) * 100:.2f}% 最大 {max(xs) * 100:.2f}%"  # noqa: E731
        print(f"  週末 (金 20:00 ET → 日 20:00 ET): 銘柄×週末 n={len(rows)} ({wkn} 週末、{min(r[1] for r in rows)} 〜 {max(r[1] for r in rows)})")
        st0 = [abs(r[7]) for r in rows if r[7] is not None]
        if st0:
            print(f"    金曜 20:00 ET の時点の、金曜の最後の本物の値との差 |x|: 中央値 {st.median(st0) * 100:.2f}%")
        print(f"    週末のあいだの高値・安値の離れ (大きいほう): {mm(exc)} 95%点 {q(exc, .95) * 100:.2f}%")
        print(f"    日曜 20:00 ET の値の、金曜からの動き |x|: {mm(ab(wm))}")
        print(f"    本物の月曜 4:00 ET (時間外の最初の値) の、金曜からの窓 |x|: {mm(ab(g4))}")
        print(f"    本物の月曜 9:30 ET (寄り) の、金曜からの窓 |x|: {mm(ab(g9))}")
        print(f"    日曜 20:00 ET の値と月曜 4:00 ET の本物の差 |x|: {mm(miss)}  (「金曜のまま」と置いた場合の差 = 上の 4:00 の窓)")
        if len(rows4) > 8 and st.pstdev(wm) > 0 and st.pstdev(g4) > 0:
            print(f"    週末の動きと月曜 4:00 の窓の相関 {st.correlation(wm, g4):+.2f} / 向きが合った割合 {hit}/{len(same)} (どちらも 0.2% 超動いた組)")
        worst = sorted(rows, key=lambda r: -max(abs(r[2]), abs(r[3])))[:3]
        for r in worst:
            print(f"    大きかった例: {r[0]} {r[1]} の週末 高 {pct(r[2])} 安 {pct(r[3])} 日曜 20:00 {pct(r[4])} → 月曜 4:00 {pct(r[5]) if r[5] is not None else '無し'} → 月曜寄り {pct(r[6])}")
        time.sleep(0.5)


# ---------------------------------------------------------------- funding (30 日、年率)
def funding():
    print("== 株 perp の資金調達率、直近 30 日の年率 (買いが払う向きが正。取得 %s UTC) ==" % dt.datetime.now(UTC).strftime("%Y-%m-%d %H:%M"))
    start = (NOW - 30 * 86400) * 1000
    lid = lighter_ids()
    for s in ("NVDA", "TSLA"):
        out = []
        r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}USDT&startTime={start}&limit=200")
        out.append(("Binance", sum(float(x["fundingRate"]) for x in r) / 30 * 365, len(r)))
        r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={s}USDT&startTime={start}&endTime={NOW * 1000}&limit=200")["result"]["list"]
        out.append(("Bybit", sum(float(x["fundingRate"]) for x in r) / 30 * 365, len(r)))
        r = [x for x in get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={s}-USDT-SWAP&limit=100")["data"] if int(x["fundingTime"]) >= start]
        if r:
            span = (NOW * 1000 - min(int(x["fundingTime"]) for x in r)) / 86400000
            out.append((f"OKX ({span:.0f} 日ぶん)", sum(float(x["realizedRate"]) for x in r) / span * 365, len(r)))
        hs, t = [], start
        while True:
            r = get(HL, {"type": "fundingHistory", "coin": "xyz:" + s, "startTime": t})
            hs += r
            if len(r) < 500:
                break
            t = r[-1]["time"] + 1
            time.sleep(1)
        out.append(("HL xyz", sum(float(x["fundingRate"]) for x in hs) / 30 * 365, len(hs)))
        r = get(LT + f"fundings?market_id={lid[s]}&resolution=1h&start_timestamp={start // 1000}&end_timestamp={NOW}&count_back=1000")["fundings"]
        r = [x for x in r if int(x["timestamp"]) >= start // 1000]
        tot = sum(float(x["rate"]) / 100 * (1 if x["direction"] == "long" else -1) for x in r)
        out.append(("Lighter", tot / 30 * 365, len(r)))
        print(f"  {s}: " + " / ".join(f"{n} {pct(v, 1)} ({k} 回)" for n, v, k in out))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("size", "all"):
        size()
    if what in ("dev", "all"):
        print()
        dev()
    if what in ("funding", "all"):
        print()
        funding()
