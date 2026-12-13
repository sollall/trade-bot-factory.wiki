"""TON (2026-06 から GRAM) と OP の通貨ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

python3 -I scripts/pages8.py              # 2 通貨すべて
python3 -I scripts/pages8.py OP           # 指定した通貨だけ
python3 -I scripts/pages8.py --events     # 出来事の日の騰落率だけ

測り方は pages4.py〜pages7.py と同じ (関数は pages7.py をそのまま写した)。
日足は Binance 現物 (無ければ Binance USDⓈ-M 先物) の UTC 0 時区切り。最新の未確定の足は捨てる。
ボラは対数収益率の標準偏差 × √365、相関とベータは普通の騰落率で BTCUSDT (同じ場) と比べる。
funding は Hyperliquid `fundingHistory` (1 時間ごと) と Binance `GET /fapi/v1/fundingRate` の直近 90 日。
年率 = 期間の率の合計 ÷ 日数 × 365。

pages7.py から変えたもの:
- TON は 2026-06 に GRAM へ名前が変わった。場ごとの名前を `NAME` で読み替える (Binance・Bybit・OKX・Hyperliquid は GRAM、
  Coinbase は TON-USD のまま)。
- TON の日足は Binance 現物の TONUSDT (2026-06-30 まで) と GRAMUSDT (2026-07-02 から) をつなぐ (`daily()`)。
  2026-07-01 は Binance に足が無い。06-30 の終値 1.600 = 07-02 の始値 1.600 なので、動かなかった 1 日として埋める
  (この日の騰落率は 0%。ほかの場では動いていたはずで、そこは測っていない)。枚数の付け替えは無い。
- `EVENTS` を TON と OP の出来事の日に差し替え。2026-07-02 より前の TON は TONUSDT で読む。
- `side()` を差し替え: TON は toncenter・tonapi (ブロック高、検証役の数と預け入れ、チェーンの設定 44 で止められた口座の残高と期限、
  TON Believers Fund の残高)、OP は Optimism 公式の流通量と解除の見通しの表 (Google スプレッドシートの CSV)、
  OP Mainnet の公開 RPC (OP の `totalSupply`)、DefiLlama (チェーンごとの手数料・収益と預かり額)。CoinGecko (流通量)。
- `oi()` を本体の流れに入れた。
"""
import csv
import datetime as dt
import io
import json
import math
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
HL = "https://api.hyperliquid.xyz/info"


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                time.sleep(10 * (i + 1))  # 他の担当も叩いているので長めに待つ
                continue
            raise


def ts(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def safe(name, fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] 取得失敗: {e}")


def daily(sym):
    if sym == "GRAMUSDT":  # 旧 TONUSDT (2026-06-30 まで) と GRAMUSDT (2026-07-02 から) をつなぐ。Binance 現物
        base = "https://data-api.binance.vision/api/v3/klines"
        new = get(f"{base}?symbol=GRAMUSDT&interval=1d&limit=367")[:-1]
        old = [r for r in get(f"{base}?symbol=TONUSDT&interval=1d&limit=1000") if float(r[5]) > 0 and r[0] < new[0][0]]
        print(f"  つなぎ目: TONUSDT の最後 {ts(old[-1][0])[:10]} 終値 {old[-1][4]} / GRAMUSDT の最初 {ts(new[0][0])[:10]} 始値 {new[0][1]}")
        # 2026-07-01 は Binance に足が無い (取引停止の日)。06-30 の終値 = 07-02 の始値なので、動かなかった 1 日として埋める
        day = 86400000
        if new[0][0] - old[-1][0] == 2 * day:
            c = old[-1][4]
            old.append([old[-1][0] + day, c, c, c, c, "0", old[-1][0] + 2 * day - 1, "0", 0, "0", "0", "0"])
        return (old + new)[-366:], "Binance 現物 TONUSDT+"
    # 現物と先物の長い方を使う (HYPE は Binance 現物の上場が新しく、先物の方が長い)
    best = (None, None)
    for base, src in (("https://data-api.binance.vision/api/v3/klines", "Binance 現物"),
                      ("https://fapi.binance.com/fapi/v1/klines", "Binance USDⓈ-M 先物")):
        try:
            d = get(f"{base}?symbol={sym}&interval=1d&limit=367")
            if d and (best[0] is None or len(d) > len(best[0]) + 30):
                best = (d[:-1], src)
        except urllib.error.HTTPError:
            continue
    return best


def stats(coin):
    sym = NAME.get(coin, coin) + "USDT"
    d, src = daily(sym)
    if not d:
        print(coin, "日足が取れない")
        return
    b = get("https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=367")[:-1]
    if src.endswith("先物"):
        b = get("https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1d&limit=367")[:-1]
    calc(coin, sym, d, b, src)


def calc(coin, sym, d, b, src):
    bm = {r[0]: float(r[4]) for r in b}
    d = [r for r in d if r[0] in bm]
    c = [float(r[4]) for r in d]
    cb = [bm[r[0]] for r in d]
    ra = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    rb = [cb[i] / cb[i - 1] - 1 for i in range(1, len(cb))]
    la = [math.log(c[i] / c[i - 1]) for i in range(1, len(c))]
    print(f"== {coin} 日足 ({src} {sym}) {ts(d[0][0])[:10]} - {ts(d[-1][0])[:10]} ({len(d)} 本)")
    for n in (30, 90, 365):
        if len(la) < n:
            continue
        x = la[-n:]
        mu = sum(x) / n
        sd = (sum((v - mu) ** 2 for v in x) / (n - 1)) ** 0.5
        big = sum(1 for v in ra[-n:] if abs(v) > 0.05)
        ya, yb = ra[-n:], rb[-n:]
        ma, mb = sum(ya) / n, sum(yb) / n
        cov = sum((p - ma) * (q - mb) for p, q in zip(ya, yb))
        corr = cov / (sum((p - ma) ** 2 for p in ya) ** 0.5 * sum((q - mb) ** 2 for q in yb) ** 0.5)
        beta = cov / sum((q - mb) ** 2 for q in yb)
        print(f"  直近{n}日: 年率ボラ {sd * 365 ** 0.5:.1%}, 5%超の日 {big}, BTC との相関 {corr:.2f}, ベータ {beta:.2f}")
    hi = max(d, key=lambda r: float(r[2]))
    lo = min(d, key=lambda r: float(r[3]))
    print("  期間の高値", hi[2], ts(hi[0])[:10], "安値", lo[3], ts(lo[0])[:10], "最新終値", d[-1][4],
          f"期間の騰落率 {c[-1] / c[0] - 1:+.1%}")
    order = sorted(range(len(ra)), key=lambda i: ra[i])
    for i in order[:3] + order[::-1][:3]:
        print("  大きな日", ts(d[i + 1][0])[:10], f"{ra[i]:+.1%}", "BTC", f"{rb[i]:+.1%}")
    print("  直近30日の平均日次代金 (USDT)", round(sum(float(r[7]) for r in d[-30:]) / 30))
    # 曜日 (直近 90 日、平日と土日の出来高と絶対騰落率)
    wk, we = [], []
    for i in range(len(d) - 90, len(d)):
        wd = dt.datetime.fromtimestamp(d[i][0] / 1000, dt.timezone.utc).weekday()
        (we if wd >= 5 else wk).append((float(d[i][7]), abs(c[i] / c[i - 1] - 1)))
    for lab, g in (("平日", wk), ("土日", we)):
        print(f"  直近90日 {lab}: 平均代金 {sum(v for v, _ in g) / len(g):,.0f} 平均の絶対騰落 {sum(a for _, a in g) / len(g):.2%}")


def ticker(coin):
    sym = NAME.get(coin, coin) + "USDT"
    for base, lab in (("https://data-api.binance.vision/api/v3", "Binance 現物"), ("https://fapi.binance.com/fapi/v1", "Binance 先物")):
        try:
            t = get(f"{base}/ticker/24hr?symbol={sym}")
            bk = get(f"{base}/ticker/bookTicker?symbol={sym}")
            print(f"  {lab} {sym}: last {t['lastPrice']} vol {t['volume']} quoteVol {float(t['quoteVolume']):,.0f}"
                  f" bid {bk['bidPrice']} ask {bk['askPrice']}")
            ex = get(f"{base}/exchangeInfo" + (f"?symbol={sym}" if "api/v3" in base else ""))
            for s in ex["symbols"]:
                if s["symbol"] == sym:
                    f = {x["filterType"]: x for x in s["filters"]}
                    mn = f.get("NOTIONAL", f.get("MIN_NOTIONAL", {}))
                    print(f"    tick {f['PRICE_FILTER']['tickSize']} step {f['LOT_SIZE']['stepSize']}"
                          f" minNotional {mn.get('minNotional', mn.get('notional'))}")
        except urllib.error.HTTPError as e:
            print(f"  {lab} {sym}: 無し ({e.code})")
    try:
        p = get(f"https://api.exchange.coinbase.com/products/{coin}-USD")
        s = get(f"https://api.exchange.coinbase.com/products/{coin}-USD/stats")
        tk = get(f"https://api.exchange.coinbase.com/products/{coin}-USD/ticker")
        print(f"  Coinbase {coin}-USD: status {p['status']} quote_inc {p['quote_increment']} base_inc {p['base_increment']}"
              f" vol {s['volume']} last {s['last']} bid {tk['bid']} ask {tk['ask']}")
    except urllib.error.HTTPError as e:
        print(f"  Coinbase {coin}-USD: 無し ({e.code})")


def hl_ctx(coins):
    meta, ctx = get(HL, {"type": "metaAndAssetCtxs"})
    for a, c in zip(meta["universe"], ctx):
        if a["name"] in coins or a["name"] in [NAME.get(c) for c in coins]:
            HL_PERPS.add(a["name"])
            print("  HL perp", a, {k: c.get(k) for k in ("funding", "markPx", "oraclePx", "openInterest", "dayNtlVlm", "dayBaseVlm")})
    time.sleep(2)
    sm, sc = get(HL, {"type": "spotMetaAndAssetCtxs"})
    names = {t["index"]: t["name"] for t in sm["tokens"]}
    for u in sm["universe"]:
        base = names.get(u["tokens"][0])
        if base in HL_SPOT_NAMES and names.get(u["tokens"][1]) in ("USDC", "USDT0", "USDH"):
            c = sc[u["index"]]
            print("  HL spot", base, "/", names[u["tokens"][1]], u["name"], {k: c.get(k) for k in ("markPx", "dayNtlVlm")})


def hl_book(coin):
    l2 = get(HL, {"type": "l2Book", "coin": coin})
    bids, asks = l2["levels"]
    mid = (float(bids[0]["px"]) + float(asks[0]["px"])) / 2
    print(f"  HL {coin} 板 最良 {bids[0]['px']} / {asks[0]['px']} (幅 {(float(asks[0]['px']) - float(bids[0]['px'])) / mid * 1e4:.2f}bp)"
          f" 上位20段 買い {sum(float(x['px']) * float(x['sz']) for x in bids):,.0f} 売り {sum(float(x['px']) * float(x['sz']) for x in asks):,.0f} USD")


def summarize(lab, rows, end):
    """rows: [(時刻 ms, 率)]。窓は取得時刻 end から数えた日数で切る。
    年率 = 窓の中の率の合計 ÷ 日数 × 365 (間隔が途中で変わっても合う。pages4.py・coin_compare.py と同じ)。"""
    print(f"  {lab}: {len(rows)} 回")
    for days in (90, 30, 7):
        x = [r for t, r in rows if t >= end - days * 86400 * 1000]
        if not x:
            continue
        m = sum(x) / len(x)
        print(f"    直近{days}日: 平均 {m:.6%}/回 年率 {sum(x) / days * 365:.1%} マイナス {sum(1 for v in x if v < 0) / len(x):.0%}"
              f" 最大 {max(x):.5%} 最小 {min(x):.5%}")


def funding(coin):
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows = []
    s = start
    hl = NAME.get(coin, coin)
    if hl not in HL_PERPS:
        print(f"  HL {coin} perp: 無し (metaAndAssetCtxs の universe に無い)")
        s = end
    while s < end:
        time.sleep(3)
        r = get(HL, {"type": "fundingHistory", "coin": hl, "startTime": s})
        if not r:
            break
        rows += r
        s = r[-1]["time"] + 1
        if len(r) < 500:
            break
    if rows:
        fr = [float(x["fundingRate"]) for x in rows]
        print(f"  HL {coin} funding {ts(rows[0]['time'])} - {ts(rows[-1]['time'])} UTC")
        summarize("HL (1 時間ごと)", [(x["time"], float(x["fundingRate"])) for x in rows], end)
        print(f"    金利分ちょうど (0.00125%/時) の割合 {sum(1 for v in fr if abs(v - 0.0000125) < 1e-12) / len(fr):.0%}")
    try:
        sym = NAME.get(coin, coin) + "USDT"
        info = get("https://fapi.binance.com/fapi/v1/fundingInfo")
        iv = next((x for x in info if x["symbol"] == sym), None)
        print("  Binance fundingInfo", iv or "(既定: 8 時間ごと、上下限は既定)")
        # limit を 200 より大きくすると 403 が返る (この環境で確認) ので 200 件ずつ取る
        b, s = [], start
        while True:
            r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={s}&limit=200")
            b += r
            if len(r) < 200:
                break
            s = r[-1]["fundingTime"] + 1
            time.sleep(1)
        if b:
            times = [x["fundingTime"] for x in b]
            gaps = sorted({round((times[i] - times[i - 1]) / 3600000) for i in range(1, len(times))})
            step = 8 if not iv else iv["fundingIntervalHours"]
            print(f"  Binance {sym} funding {ts(b[0]['fundingTime'])} - {ts(b[-1]['fundingTime'])} UTC, 間隔 {gaps} 時間")
            summarize(f"Binance ({step} 時間ごと)", [(x["fundingTime"], float(x["fundingRate"])) for x in b], end)
    except urllib.error.HTTPError as e:
        print("  Binance funding 取得失敗", e.code)



HL_PERPS = set()
HL_SPOT_NAMES = set()


def extra(coin):
    """Bybit と OKX の現物・perp、Bybit perp の funding。"""
    coin = NAME.get(coin, coin)
    sym = coin + "USDT"
    for cat in ("spot", "linear"):
        if cat == "linear":
            sym = BYBIT_PERP.get(coin, sym)
        r = get(f"https://api.bybit.com/v5/market/tickers?category={cat}&symbol={sym}")
        for x in r.get("result", {}).get("list", []):
            print(f"  Bybit {cat} {sym}: last {x['lastPrice']} vol {x['volume24h']} turnover {float(x['turnover24h']):,.0f}"
                  f" bid {x.get('bid1Price')} ask {x.get('ask1Price')} OI {x.get('openInterest')} OI額 {x.get('openInterestValue')}")
        if not r.get("result", {}).get("list"):
            print(f"  Bybit {cat} {sym}: 無し ({r.get('retMsg')})")
        else:
            i = get(f"https://api.bybit.com/v5/market/instruments-info?category={cat}&symbol={sym}")["result"]["list"][0]
            print("    ", {k: i.get(k) for k in ("priceFilter", "lotSizeFilter", "fundingInterval", "upperFundingRate", "lowerFundingRate", "launchTime")})
    for inst in (f"{coin}-USDT", f"{coin}-USDT-SWAP"):
        r = get(f"https://www.okx.com/api/v5/market/ticker?instId={inst}")
        if r.get("data"):
            x = r["data"][0]
            print(f"  OKX {inst}: last {x['last']} vol24h {x['vol24h']} volCcy24h {x['volCcy24h']} bid {x['bidPx']} ask {x['askPx']}")
        else:
            print(f"  OKX {inst}: 無し ({r.get('msg')})")
    # Bybit perp の funding 直近 90 日 (新しい順に 200 件ずつ返る)
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    rows, e = [], end
    while True:
        r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={start}&endTime={e}&limit=200")
        lst = r.get("result", {}).get("list", [])
        if not lst:
            break
        rows += lst
        e = int(lst[-1]["fundingRateTimestamp"]) - 1
        if len(lst) < 200:
            break
        time.sleep(1)
    if rows:
        rows.sort(key=lambda x: int(x["fundingRateTimestamp"]))
        t = [int(x["fundingRateTimestamp"]) for x in rows]
        gaps = sorted({round((t[i] - t[i - 1]) / 3600000) for i in range(1, len(t))})
        print(f"  Bybit {sym} funding {ts(t[0])} - {ts(t[-1])} UTC, 間隔 {gaps} 時間")
        summarize(f"Bybit ({gaps[-1] if len(gaps) == 1 else gaps} 時間ごと)", [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in rows], end)


BYBIT_PERP = {}
NAME = {"TON": "GRAM"}  # 2026-06 の名前変更。Binance・Bybit・OKX・Hyperliquid は GRAM。Coinbase は TON-USD のまま


def oi(coin):
    """Binance 先物の建玉 (枚数と、その時点の最終値で換算したドル)。"""
    sym = NAME.get(coin, coin) + "USDT"
    o = get(f"https://fapi.binance.com/fapi/v1/openInterest?symbol={sym}")
    px = float(get(f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={sym}")["price"])
    print(f"  Binance 先物 {sym} 建玉 {float(o['openInterest']):,.0f} 枚 = 約 {float(o['openInterest']) * px:,.0f} USDT ({ts(o['time'])} UTC)")


EVENTS = {  # ページの本文で触れた日。日足終値どうしの騰落率と、その日の安値 (前日終値比) を出す
    "TON": ["2024-08-24", "2024-08-25", "2024-08-26", "2024-08-27", "2024-08-28", "2024-08-29", "2025-06-01", "2025-10-10",
            "2026-05-04", "2026-05-05", "2026-05-06", "2026-05-07", "2026-06-01", "2026-06-02", "2026-06-04",
            "2026-12-03", "2026-12-04"],
    "OP": ["2025-10-10", "2026-01-08", "2026-01-28", "2026-02-18", "2026-02-19", "2026-02-20", "2026-09-18",
           "2026-10-09", "2026-10-13", "2026-10-14", "2026-10-29", "2026-10-30", "2026-12-03", "2026-12-04"],
}


def events(coin):
    for day in EVENTS.get(coin, []):
        st = int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp() * 1000) - 86400000
        out = []
        name = "TON" if coin == "TON" and day < "2026-07-02" else NAME.get(coin, coin)
        for sym in (name + "USDT", "BTCUSDT"):
            r = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={st}&limit=2")
            if len(r) == 2 and ts(r[1][0])[:10] == day:
                pc = float(r[0][4])
                out.append(f"{sym} 終値 {r[1][4]} ({float(r[1][4]) / pc - 1:+.1%}) 安値 {float(r[1][3]) / pc - 1:+.1%}"
                           f" 高値 {float(r[1][2]) / pc - 1:+.1%}")
        print("  出来事の日", day, " / ".join(out))


def llama_fees(slug, dtp):
    """チェーンそのものの手数料 (利用者が払ったガス代) と収益 (L1 に払った分を引いた残り。DefiLlama の定義)。"""
    r = get(f"https://api.llama.fi/summary/fees/{slug}?dataType={dtp}")
    return r.get("name"), r.get("total24h"), r.get("total7d"), r.get("total30d")


def side(coins):
    """本文の補助の数字。どれも鍵なし。"""
    if "TON" in coins:
        m = get("https://toncenter.com/api/v3/masterchainInfo")["last"]
        print(f"  toncenter masterchain seqno {m['seqno']} ({ts(int(m['gen_utime']) * 1000)} UTC)")
        v = get("https://tonapi.io/v2/blockchain/validators")
        st = sorted((int(x["stake"]) / 1e9 for x in v["validators"]), reverse=True)
        tot = int(v["total_stake"]) / 1e9
        print(f"  tonapi validators: {len(st)} 役、預け入れの合計 {tot:,.0f}、最小 {int(v['min_stake']) / 1e9:,.0f}、"
              f"上位 10 の割合 {sum(st[:10]) / tot:.1%}、上位 3 分の 1 を超えるのに要る数 "
              f"{next(i + 1 for i in range(len(st)) if sum(st[:i + 1]) > tot / 3)}")
        cfg = get("https://tonapi.io/v2/blockchain/config")
        print("  チェーンの設定 15/16/17:", cfg.get("15"), cfg.get("16"), cfg.get("17"))
        sus = cfg.get("44") or {}
        acc, bal, stt = sus.get("accounts", []), 0, {}
        for i in range(0, len(acc), 100):  # 2023-02 の投票で止められた初期の採掘者の口座
            for x in get("https://tonapi.io/v2/accounts/_bulk", {"account_ids": acc[i:i + 100]})["accounts"]:
                bal += x["balance"] / 1e9
                stt[x["status"]] = stt.get(x["status"], 0) + 1
            time.sleep(1)
        print(f"  設定 44 (止められた口座): {len(acc)} 口座、残高の合計 {bal:,.0f}、状態 {stt}、"
              f"期限 {ts(sus.get('suspended_until', 0) * 1000)} UTC")
        bf = get("https://tonapi.io/v2/accounts/0:ed1691307050047117b998b561d8de82d31fbf84910ced6eb5fc92e7485ef8a7")
        print(f"  {bf.get('name')} ({bf.get('interfaces')}): 残高 {bf['balance'] / 1e9:,.0f}、最後の動き {ts(bf['last_activity'] * 1000)} UTC")
    if "OP" in coins:
        req = urllib.request.Request("https://static.optimism.io/tokenomics/circulatingSupply.txt", headers=UA)
        print("  Optimism 公式の流通量:", urllib.request.urlopen(req, timeout=30).read().decode().strip())
        req = urllib.request.Request("https://docs.google.com/spreadsheets/d/1qVMhLmmch3s6XSbiBe8hgD4ntMkPIOhc1WrhsYsQc7M/export?format=csv", headers=UA)
        for row in csv.reader(io.StringIO(urllib.request.urlopen(req, timeout=30).read().decode())):  # 公式の解除の見通し
            if row and row[0].split(" at ")[0].strip() in ("Total OP Allocated", "Circulating Supply", "Committed") or row[0][:3] == "FY ":
                print("  公式の表:", [c.strip().replace("\n", "") for c in row if c.strip()])
        body = {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                "params": [{"to": "0x4200000000000000000000000000000000000042", "data": "0x18160ddd"}, "latest"]}
        sup = int(get("https://mainnet.optimism.io", body)["result"], 16) / 1e18
        print(f"  OP Mainnet RPC totalSupply(OP): {sup:,.0f} (最初の 4,294,967,296 との差 {sup - 2 ** 32:+,.0f})")
        for ch in ("op-mainnet", "base", "unichain", "ink", "soneium", "world-chain", "arbitrum"):
            for dtp in ("dailyFees", "dailyRevenue"):
                try:
                    print(f"  DefiLlama fees {ch} {dtp}: 24h/7d/30d", llama_fees(ch, dtp))
                except Exception as e:  # noqa: BLE001
                    print(f"  DefiLlama fees {ch} {dtp}: 取得失敗 {e}")
                time.sleep(1)
    tv = {x["name"]: x.get("tvl") for x in get("https://api.llama.fi/v2/chains")}
    print("  DefiLlama v2/chains 預かり額:", {k: round(tv[k]) for k in ("TON", "OP Mainnet", "Base", "Arbitrum", "Unichain", "Ink", "Soneium", "World Chain") if k in tv})
    ids = {"TON": "the-open-network", "OP": "optimism"}
    want = [c for c in coins if c in ids]
    r = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(ids[c] for c in want))
    for x in r:
        print(f"  CoinGecko {x['symbol'].upper()} ({x['name']}): 流通 {x['circulating_supply']:,.0f} 総量 {x['total_supply'] or 0:,.0f}"
              f" 上限 {x['max_supply']} 時価総額 {x['market_cap']:,.0f} USD ATH {x.get('ath')} ({x.get('ath_date')})"
              f" ATL {x.get('atl')} ({x.get('atl_date')})")


def japan(coins):
    """国内の取引所の公開 API に、その銘柄の円建ての組 (取引所形式) があるか (coin_compare.py と同じ)。"""
    src = (
        ("bitFlyer", "https://api.bitflyer.com/v1/markets",
         lambda r: [m["product_code"].split("_")[0] for m in r if m["product_code"].endswith("_JPY")]),
        ("bitbank", "https://api.bitbank.cc/v1/spot/pairs",
         lambda r: [p["base_asset"] for p in r["data"]["pairs"] if p["quote_asset"] == "jpy"]),
        ("GMOコイン", "https://api.coin.z.com/public/v1/symbols",  # 土曜の朝 (日本時間) は定期メンテナンスで取れない
         lambda r: [s["symbol"].split("_")[0] for s in r["data"]]),
        ("Coincheck", "https://coincheck.com/api/exchange_status",
         lambda r: [s["pair"].split("_")[0] for s in r["exchange_status"] if s["pair"].endswith("_jpy")]),
        ("BitTrade", "https://api-cloud.bittrade.co.jp/v1/common/symbols",
         lambda r: [s["base-currency"] for s in r["data"] if s["quote-currency"] == "jpy" and s.get("state") == "online"]),
    )
    for ex, url, pick in src:
        try:
            have = {n.upper() for n in pick(get(url, tries=2))}
            print(f"  {ex}: " + ", ".join(f"{c} {'あり (' + '/'.join(n for n in (c, NAME.get(c)) if n in have) + ')' if {c, NAME.get(c)} & have else 'なし'}" for c in coins))
        except Exception as e:  # noqa: BLE001
            print(f"  {ex}: 取得失敗 ({type(e).__name__}: {str(e)[:60]})")




ONLY_EVENTS = "--events" in sys.argv  # 出来事の日の騰落率だけ
sys.argv = [a for a in sys.argv if a != "--events"]
COINS = [c.upper() for c in sys.argv[1:]] or ["TON", "OP"]
HL_SPOT_NAMES.update(COINS)
HL_SPOT_NAMES.update(NAME.get(c, c) for c in COINS)
HL_SPOT_NAMES.update("U" + c for c in COINS)
print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
if ONLY_EVENTS:
    for coin in COINS:
        print(f"\n######## {coin}")
        safe(coin + " events", events, coin)
    sys.exit(0)
safe("hl_ctx", hl_ctx, COINS)
for coin in COINS:
    print(f"\n######## {coin}")
    safe(coin + " stats", stats, coin)
    safe(coin + " ticker", ticker, coin)
    safe(coin + " oi", oi, coin)
    time.sleep(2)
    if NAME.get(coin, coin) in HL_PERPS:
        safe(coin + " book", hl_book, NAME.get(coin, coin))
    safe(coin + " funding", funding, coin)
    safe(coin + " extra", extra, coin)
    safe(coin + " events", events, coin)
print("\n######## 補助の数字")
safe("side", side, COINS)
print("\n######## 国内 (円建ての組)")
safe("japan", japan, COINS)
