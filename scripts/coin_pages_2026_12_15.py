"""PEPE・FIL・TRUMP・LTC のページの 2026-12-15 追記用の読み取り (公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

python3 -I scripts/coin_pages_2026_12_15.py                    # 4 銘柄すべて
python3 -I scripts/coin_pages_2026_12_15.py LTC FIL            # 指定した銘柄だけ
python3 -I scripts/coin_pages_2026_12_15.py --json out.json    # 結果を JSON でも書き出す
python3 -I scripts/coin_pages_2026_12_15.py --extra            # CoinGecko の流通・順位と、TRUMP の 12-14 の足だけ

取るもの:
- ほかの場を足した 24 時間の代金・建玉・刻み (Binance・OKX・Bybit・Hyperliquid・Coinbase・Kraken・Gate・
  Upbit・Bithumb・国内)。円とウォンはドルに直す (円は ECB の参考レート、ウォンは Upbit の KRW-USDT)。
- 板の厚み: 中値から ±0.1%・±0.5%・±1% の中にある指値の合計 (ドル)。API が返す段数の中だけで数える。
  段数が足りず帯の外まで届かなかったときは「以上」の印 (+) を付ける。
- 日足 (Binance 現物、上場から全部): 年ごとの騰落率、上場後の高値と今の位置、大きく動いた日 (BTC と並べる)、
  日中の安値・高値の外れ (前日の終値から)、30/90/365 日のボラ・BTC との相関・ベータ、ETH・SOL・DOGE との相関。
- funding: Binance・Hyperliquid・Bybit・OKX の直近 90/30/7 日。年率 = 期間の率の合計 ÷ 日数 × 365。
  上下限と間隔。Hyperliquid の predictedFundings (3 場の次回の率)。
- 監視・廃止の印: Binance の銘柄のタグ、Upbit の注意 (caution)、Bithumb の警告、Gate の in_delisting、
  Binance・Bybit・OKX の廃止のお知らせに名前が出るか。
- 供給: PEPE (Ethereum の totalSupply、焼却アドレス、上位の保有者)、TRUMP (Solana の総量と、公式の解除表からの計算)、
  FIL (Filfox)、LTC (Blockchair のブロック数と 24 時間の新規発行、litecoinspace のブロック高)。

やり方は scripts/coin_compare.py と同じ (騰落率は終値 ÷ 前の終値 − 1、ボラは対数収益率の標準偏差 × √365)。
気配・出来高・建玉・板は取得した瞬間の 1 回だけの値。
"""
import datetime as dt
import json
import math
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
SPOT = "https://data-api.binance.vision/api/v3"
FUT = "https://fapi.binance.com/fapi/v1"
HL = "https://api.hyperliquid.xyz/info"
BY = "https://api.bybit.com/v5"
OKX = "https://www.okx.com/api/v5"
DAY = 86400 * 1000

# 名前: 各場での銘柄名。mult = 先物の 1 単位が何枚か (1000PEPE など)
COINS = {
    "PEPE": dict(bn_spot="PEPEUSDT", bn_fut="1000PEPEUSDT", bn_mult=1000, by_spot="PEPEUSDT", by_lin="1000PEPEUSDT",
                 by_mult=1000, okx_spot="PEPE-USDT", okx_swap="PEPE-USDT-SWAP", hl="kPEPE", hl_mult=1000,
                 cb="PEPE-USD", kr="PEPEUSD", gate="PEPE_USDT", upbit="KRW-PEPE", bithumb="KRW-PEPE",
                 jp={"Coincheck": "pepe_jpy", "BitTrade": "pepejpy"}),
    "FIL": dict(bn_spot="FILUSDT", bn_fut="FILUSDT", bn_mult=1, by_spot="FILUSDT", by_lin="FILUSDT", by_mult=1,
                okx_spot="FIL-USDT", okx_swap="FIL-USDT-SWAP", hl="FIL", hl_mult=1, cb="FIL-USD", kr="FILUSD",
                gate="FIL_USDT", upbit="KRW-FIL", bithumb="KRW-FIL", jp={}),
    "TRUMP": dict(bn_spot="TRUMPUSDT", bn_fut="TRUMPUSDT", bn_mult=1, by_spot="TRUMPUSDT", by_lin="TRUMPUSDT",
                  by_mult=1, okx_spot="TRUMP-USDT", okx_swap="TRUMP-USDT-SWAP", hl="TRUMP", hl_mult=1,
                  cb="TRUMP-USD", kr="TRUMPUSD", gate="TRUMP_USDT", upbit="KRW-TRUMP", bithumb="KRW-TRUMP",
                  jp={"BitTrade": "trumpjpy"}),
    "LTC": dict(bn_spot="LTCUSDT", bn_fut="LTCUSDT", bn_mult=1, by_spot="LTCUSDT", by_lin="LTCUSDT", by_mult=1,
                okx_spot="LTC-USDT", okx_swap="LTC-USDT-SWAP", hl="LTC", hl_mult=1, cb="LTC-USD", kr="LTCUSD",
                gate="LTC_USDT", upbit="KRW-LTC", bithumb="KRW-LTC",
                jp={"bitbank": "ltc_jpy", "GMOコイン": "LTC", "GMOコイン (レバレッジ)": "LTC_JPY", "BitTrade": "ltcjpy"}),
}


def get(url, body=None, tries=4):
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
                time.sleep(8 * (i + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if i < tries - 1:
                time.sleep(3)
                continue
            raise


def tg(url, body=None):
    try:
        return get(url, body)
    except Exception as e:  # noqa: BLE001
        return {"_err": f"{type(e).__name__}: {str(e)[:80]}"}


def ok(x):
    return x is not None and not (isinstance(x, dict) and "_err" in x)


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def sd(x):
    m = sum(x) / len(x)
    return (sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** 0.5


def corr_beta(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    va, vb = sum((p - ma) ** 2 for p in a), sum((q - mb) ** 2 for q in b)
    return cov / (va * vb) ** 0.5, cov / vb


# ---------- 日足 ----------

def all_klines(base, sym):
    rows, s = [], 0
    while True:
        r = tg(f"{base}/klines?symbol={sym}&interval=1d&limit=1000&startTime={s}")
        if not ok(r) or not r:
            break
        rows += r
        if len(r) < 1000:
            break
        s = r[-1][0] + 1
    now = int(time.time() * 1000)
    return [x for x in rows if x[6] < now]


def price_history(name, ref):
    c = COINS[name]
    d = all_klines(SPOT, c["bn_spot"])
    if not d:
        return None
    t = [r[0] for r in d]
    cl = [float(r[4]) for r in d]
    o = {"first": day(t[0]), "last_day": day(t[-1]), "last": cl[-1], "n": len(d)}
    hi = max(range(len(d)), key=lambda i: float(d[i][2]))
    o["ath_intraday"] = (float(d[hi][2]), day(t[hi]))
    hc = max(range(len(d)), key=lambda i: cl[i])
    o["ath_close"] = (cl[hc], day(t[hc]))
    o["from_ath_close"] = cl[-1] / cl[hc] - 1
    # 年ごと (前年の最後の終値から。最初の年は最初の終値から)
    yr = {}
    for i in range(len(d)):
        yr.setdefault(day(t[i])[:4], []).append(i)
    o["years"] = {}
    for y, idx in yr.items():
        base_i = idx[0] - 1 if idx[0] > 0 else idx[0]
        o["years"][y] = cl[idx[-1]] / cl[base_i] - 1
    # 日々の騰落率と BTC
    btc = ref["BTC"]
    rets = []
    for i in range(1, len(d)):
        r = cl[i] / cl[i - 1] - 1
        b = btc.get(t[i])
        bp = btc.get(t[i - 1])
        rb = b / bp - 1 if b and bp else None
        lo = float(d[i][3]) / cl[i - 1] - 1
        hi_ = float(d[i][2]) / cl[i - 1] - 1
        rets.append((t[i], r, rb, lo, hi_))
    o["top_up"] = [(day(x[0]), x[1], x[2]) for x in sorted(rets, key=lambda x: -x[1])[:6]]
    o["top_dn"] = [(day(x[0]), x[1], x[2]) for x in sorted(rets, key=lambda x: x[1])[:6]]
    o["top_lowwick"] = [(day(x[0]), x[3], x[1]) for x in sorted(rets, key=lambda x: x[3])[:4]]
    o["top_hiwick"] = [(day(x[0]), x[4], x[1]) for x in sorted(rets, key=lambda x: -x[4])[:4]]
    # 直近 365 日の大きく動いた日
    last365 = rets[-365:]
    o["top365"] = [(day(x[0]), x[1], x[2]) for x in sorted(last365, key=lambda x: -abs(x[1]))[:8]]
    # 窓ごとの統計
    o["win"] = {}
    for n in (30, 90, 365):
        w = [x for x in rets[-n:] if x[2] is not None]
        if len(w) < n * 0.9:
            continue
        a = [x[1] for x in w]
        b = [x[2] for x in w]
        cr, be = corr_beta(a, b)
        vol = sd([math.log(1 + v) for v in a]) * 365 ** 0.5
        bvol = sd([math.log(1 + v) for v in b]) * 365 ** 0.5
        rng = sum(float(r[2]) / float(r[3]) - 1 for r in d[-n:]) / n
        o["win"][n] = dict(vol=vol, btc_vol=bvol, corr=cr, beta=be, big5=sum(abs(v) > 0.05 for v in a),
                           big10=sum(abs(v) > 0.10 for v in a), range=rng,
                           ret=cl[-1] / cl[-n - 1] - 1, btc_ret=btc[t[-1]] / btc[t[-n - 1]] - 1 if t[-n - 1] in btc else None)
        # 下げの日だけ・上げの日だけのベータ (BTC の向きで分ける)
        up = [(p, q) for p, q in zip(a, b) if q > 0]
        dn = [(p, q) for p, q in zip(a, b) if q < 0]
        if len(up) > 10 and len(dn) > 10:
            o["win"][n]["beta_up"] = corr_beta([p for p, _ in up], [q for _, q in up])[1]
            o["win"][n]["beta_dn"] = corr_beta([p for p, _ in dn], [q for _, q in dn])[1]
        for other in ("ETH", "SOL", "DOGE"):
            ro = ref.get(other, {})
            pr = [(x[1], ro[x[0]] / ro[x[0] - DAY] - 1) for x in w if x[0] in ro and x[0] - DAY in ro]
            if len(pr) > n * 0.9:
                o["win"][n][f"corr_{other}"] = corr_beta([p for p, _ in pr], [q for _, q in pr])[0]
    # 最大の下げ (直近 365 日の終値)
    peak, mdd = 0.0, 0.0
    for v in cl[-366:]:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    o["mdd365"] = mdd
    o["hi365"] = max((float(r[2]), day(r[0])) for r in d[-365:])
    o["lo365"] = min((float(r[3]), day(r[0])) for r in d[-365:])
    return o


# ---------- 場ごと ----------

def depth_usd(bids, asks, bands=(0.001, 0.005, 0.01)):
    """bids/asks: [(価格, 数量)]。数量は価格と同じ単位の枚数。中値から各帯の中の合計 (ドル建て)。"""
    if not bids or not asks:
        return None
    bb, ba = max(p for p, _ in bids), min(p for p, _ in asks)
    mid = (bb + ba) / 2
    out = {"spread_bp": (ba - bb) / mid * 1e4, "mid": mid}
    lo_b, hi_a = min(p for p, _ in bids), max(p for p, _ in asks)
    for w in bands:
        b = sum(p * q for p, q in bids if p >= mid * (1 - w))
        a = sum(p * q for p, q in asks if p <= mid * (1 + w))
        out[w] = (b, lo_b > mid * (1 - w), a, hi_a < mid * (1 + w))  # (買い, 段が足りないか, 売り, 段が足りないか)
    return out


def fx():
    o = {}
    r = tg("https://api.frankfurter.app/latest?from=USD&to=JPY,KRW")
    if ok(r):
        o["JPY"] = r["rates"]["JPY"]
        o["KRW_ecb"] = r["rates"]["KRW"]
        o["date"] = r["date"]
    u = tg("https://api.upbit.com/v1/ticker?markets=KRW-USDT")
    if ok(u):
        o["KRW_usdt"] = u[0]["trade_price"]
    return o


def venues(name, rates, hl_ctx, ref_px):
    c = COINS[name]
    v = {}
    # Binance 現物
    t = tg(f"{SPOT}/ticker/24hr?symbol={c['bn_spot']}")
    dp = tg(f"{SPOT}/depth?symbol={c['bn_spot']}&limit=5000")
    if ok(t):
        v["Binance 現物"] = {"qv_usd": float(t["quoteVolume"]), "base": float(t["volume"])}
        if ok(dp):
            v["Binance 現物"]["depth"] = depth_usd([(float(p), float(q)) for p, q in dp["bids"]],
                                                [(float(p), float(q)) for p, q in dp["asks"]])
    # Binance 先物
    t = tg(f"{FUT}/ticker/24hr?symbol={c['bn_fut']}")
    oi = tg(f"{FUT}/openInterest?symbol={c['bn_fut']}")
    pi = tg(f"{FUT}/premiumIndex?symbol={c['bn_fut']}")
    dp = tg(f"{FUT}/depth?symbol={c['bn_fut']}&limit=1000")
    if ok(t):
        e = {"qv_usd": float(t["quoteVolume"]), "base": float(t["volume"]) * c["bn_mult"]}
        if ok(oi) and ok(pi):
            e["oi_base"] = float(oi["openInterest"]) * c["bn_mult"]
            e["oi_usd"] = float(oi["openInterest"]) * float(pi["markPrice"])
        if ok(dp):
            e["depth"] = depth_usd([(float(p), float(q)) for p, q in dp["bids"]],
                                   [(float(p), float(q)) for p, q in dp["asks"]])
        v["Binance 先物"] = e
    # OKX
    ins = tg(f"{OKX}/public/instruments?instType=SWAP&instId={c['okx_swap']}")
    ctval = float(ins["data"][0]["ctVal"]) if ok(ins) and ins.get("data") else None
    for lab, inst, kind in (("OKX 先物", c["okx_swap"], "SWAP"), ("OKX 現物", c["okx_spot"], "SPOT")):
        t = tg(f"{OKX}/market/ticker?instId={inst}")
        if not ok(t) or not t.get("data"):
            continue
        x = t["data"][0]
        last = float(x["last"])
        if kind == "SWAP":
            base = float(x["volCcy24h"])  # SWAP の volCcy24h はコインの枚数
            e = {"base": base, "qv_usd": base * last, "ctval": ctval}
            o_ = tg(f"{OKX}/public/open-interest?instType=SWAP&instId={inst}")
            if ok(o_) and o_.get("data"):
                e["oi_base"] = float(o_["data"][0]["oiCcy"])
                e["oi_usd"] = float(o_["data"][0].get("oiUsd") or e["oi_base"] * last)
            mult = ctval or 1
        else:
            e = {"base": float(x["vol24h"]), "qv_usd": float(x["volCcy24h"])}
            mult = 1
        b = tg(f"{OKX}/market/books?instId={inst}&sz=400")
        if ok(b) and b.get("data"):
            bk = b["data"][0]
            e["depth"] = depth_usd([(float(r[0]), float(r[1]) * mult) for r in bk["bids"]],
                                   [(float(r[0]), float(r[1]) * mult) for r in bk["asks"]])
        v[lab] = e
    # Bybit
    for lab, cat, sym, mult, lim in (("Bybit 先物", "linear", c["by_lin"], c["by_mult"], 500),
                                     ("Bybit 現物", "spot", c["by_spot"], 1, 200)):
        t = tg(f"{BY}/market/tickers?category={cat}&symbol={sym}")
        if not ok(t) or not t.get("result", {}).get("list"):
            continue
        x = t["result"]["list"][0]
        e = {"qv_usd": float(x["turnover24h"]), "base": float(x["volume24h"]) * mult}
        if cat == "linear":
            e["oi_base"] = float(x["openInterest"]) * mult
            e["oi_usd"] = float(x["openInterestValue"])
        b = tg(f"{BY}/market/orderbook?category={cat}&symbol={sym}&limit={lim}")
        if ok(b) and b.get("result"):
            e["depth"] = depth_usd([(float(p), float(q)) for p, q in b["result"]["b"]],
                                   [(float(p), float(q)) for p, q in b["result"]["a"]])
        v[lab] = e
    # Hyperliquid
    hc = hl_ctx.get(c["hl"])
    if hc:
        mp = float(hc["markPx"])
        e = {"qv_usd": float(hc["dayNtlVlm"]), "base": float(hc["dayBaseVlm"]) * c["hl_mult"],
             "oi_base": float(hc["openInterest"]) * c["hl_mult"], "oi_usd": float(hc["openInterest"]) * mp}
        time.sleep(1)
        b = tg(HL, {"type": "l2Book", "coin": c["hl"]})
        if ok(b):
            e["depth"] = depth_usd([(float(r["px"]), float(r["sz"])) for r in b["levels"][0]],
                                   [(float(r["px"]), float(r["sz"])) for r in b["levels"][1]])
        v["Hyperliquid perp"] = e
    # Coinbase
    s = tg(f"https://api.exchange.coinbase.com/products/{c['cb']}/stats")
    if ok(s) and "volume" in s:
        e = {"base": float(s["volume"]), "qv_usd": float(s["volume"]) * float(s["last"])}
        b = tg(f"https://api.exchange.coinbase.com/products/{c['cb']}/book?level=2")
        if ok(b) and b.get("bids"):
            e["depth"] = depth_usd([(float(r[0]), float(r[1])) for r in b["bids"]],
                                   [(float(r[0]), float(r[1])) for r in b["asks"]])
        v["Coinbase 現物"] = e
    # Kraken
    k = tg(f"https://api.kraken.com/0/public/Ticker?pair={c['kr']}")
    if ok(k) and k.get("result"):
        x = list(k["result"].values())[0]
        e = {"base": float(x["v"][1]), "qv_usd": float(x["v"][1]) * float(x["p"][1])}
        b = tg(f"https://api.kraken.com/0/public/Depth?pair={c['kr']}&count=500")
        if ok(b) and b.get("result"):
            bk = list(b["result"].values())[0]
            e["depth"] = depth_usd([(float(r[0]), float(r[1])) for r in bk["bids"]],
                                   [(float(r[0]), float(r[1])) for r in bk["asks"]])
        v["Kraken 現物"] = e
    # Gate (現物と先物)
    g = tg(f"https://api.gateio.ws/api/v4/spot/tickers?currency_pair={c['gate']}")
    if ok(g) and g:
        v["Gate 現物"] = {"qv_usd": float(g[0]["quote_volume"]), "base": float(g[0]["base_volume"])}
    g = tg(f"https://api.gateio.ws/api/v4/futures/usdt/tickers?contract={c['gate']}")
    gc = tg(f"https://api.gateio.ws/api/v4/futures/usdt/contracts/{c['gate']}")
    if ok(g) and g:
        x = g[0]
        e = {"qv_usd": float(x.get("volume_24h_quote") or 0), "base": float(x.get("volume_24h_base") or 0)}
        if ok(gc):
            e["oi_usd"] = float(x.get("total_size") or 0) * float(gc["quanto_multiplier"]) * float(x["mark_price"])
            e["in_delisting"] = gc.get("in_delisting")
            e["funding_interval_h"] = gc.get("funding_interval", 0) / 3600
        v["Gate 先物"] = e
    # Upbit・Bithumb (ウォン)
    krw = rates.get("KRW_usdt")
    u = tg(f"https://api.upbit.com/v1/ticker?markets={c['upbit']}")
    if ok(u) and u and krw:
        x = u[0]
        e = {"qv_usd": float(x["acc_trade_price_24h"]) / krw, "base": float(x["acc_trade_volume_24h"]),
             "px_usd": float(x["trade_price"]) / krw}
        e["premium"] = e["px_usd"] / ref_px - 1
        b = tg(f"https://api.upbit.com/v1/orderbook?markets={c['upbit']}")
        if ok(b) and b:
            un = b[0]["orderbook_units"]
            e["depth"] = depth_usd([(float(r["bid_price"]) / krw, float(r["bid_size"])) for r in un],
                                   [(float(r["ask_price"]) / krw, float(r["ask_size"])) for r in un])
        v["Upbit (ウォン)"] = e
    u = tg(f"https://api.bithumb.com/v1/ticker?markets={c['bithumb']}")
    if ok(u) and isinstance(u, list) and u and krw:
        x = u[0]
        e = {"qv_usd": float(x["acc_trade_price_24h"]) / krw, "base": float(x["acc_trade_volume_24h"]),
             "px_usd": float(x["trade_price"]) / krw}
        e["premium"] = e["px_usd"] / ref_px - 1
        v["Bithumb (ウォン)"] = e
    # 国内
    jpy = rates.get("JPY")
    for ex, sym in c["jp"].items():
        e = None
        if ex == "bitbank":
            r = tg(f"https://public.bitbank.cc/{sym}/ticker")
            if ok(r) and r.get("success"):
                x = r["data"]
                e = {"base": float(x["vol"]), "last_jpy": float(x["last"]), "bid": float(x["buy"]), "ask": float(x["sell"])}
        elif ex.startswith("GMO"):
            r = tg(f"https://api.coin.z.com/public/v1/ticker?symbol={sym}")
            if ok(r) and r.get("data"):
                x = r["data"][0]
                e = {"base": float(x["volume"]), "last_jpy": float(x["last"]), "bid": float(x["bid"]), "ask": float(x["ask"])}
        elif ex == "Coincheck":
            r = tg(f"https://coincheck.com/api/ticker?pair={sym}")
            if ok(r) and "last" in r:
                e = {"base": float(r["volume"]), "last_jpy": float(r["last"]), "bid": float(r["bid"]), "ask": float(r["ask"])}
        elif ex == "BitTrade":
            r = tg(f"https://api-cloud.bittrade.co.jp/market/detail/merged?symbol={sym}")
            if ok(r) and r.get("tick"):
                x = r["tick"]
                e = {"base": float(x["amount"]), "last_jpy": float(x["close"]), "bid": float(x["bid"][0]), "ask": float(x["ask"][0])}
        if e and jpy:
            e["qv_usd"] = e["base"] * e["last_jpy"] / jpy
            e["qv_jpy"] = e["base"] * e["last_jpy"]
            mid = (e["bid"] + e["ask"]) / 2
            e["spread_bp"] = (e["ask"] - e["bid"]) / mid * 1e4 if mid else None
            e["premium"] = mid / jpy / ref_px - 1
            v[ex] = e
    return v


def ticks(name):
    """刻みと最小 (Binance 現物・先物、Bybit 先物、OKX 先物)。"""
    c = COINS[name]
    o = {}
    sx = tg(f"{SPOT}/exchangeInfo?symbol={c['bn_spot']}")
    if ok(sx):
        s = sx["symbols"][0]
        f = {x["filterType"]: x for x in s["filters"]}
        o["Binance 現物"] = dict(status=s["status"], tick=f["PRICE_FILTER"]["tickSize"], step=f["LOT_SIZE"]["stepSize"],
                               min_notional=(f.get("NOTIONAL") or {}).get("minNotional"))
    fx_ = tg(f"{FUT}/exchangeInfo")
    if ok(fx_):
        s = next((x for x in fx_["symbols"] if x["symbol"] == c["bn_fut"]), None)
        if s:
            f = {x["filterType"]: x for x in s["filters"]}
            o["Binance 先物"] = dict(status=s["status"], tick=f["PRICE_FILTER"]["tickSize"], step=f["LOT_SIZE"]["stepSize"],
                                   min_notional=f["MIN_NOTIONAL"]["notional"], onboard=day(s["onboardDate"]))
    b = tg(f"{BY}/market/instruments-info?category=linear&symbol={c['by_lin']}")
    if ok(b) and b["result"]["list"]:
        x = b["result"]["list"][0]
        o["Bybit 先物"] = dict(status=x["status"], tick=x["priceFilter"]["tickSize"], step=x["lotSizeFilter"]["qtyStep"],
                             min_notional=x["lotSizeFilter"]["minNotionalValue"], maxlev=x["leverageFilter"]["maxLeverage"],
                             interval_h=x["fundingInterval"] / 60, cap=x["upperFundingRate"], floor=x["lowerFundingRate"])
    k = tg(f"{OKX}/public/instruments?instType=SWAP&instId={c['okx_swap']}")
    if ok(k) and k.get("data"):
        x = k["data"][0]
        o["OKX 先物"] = dict(state=x["state"], tick=x["tickSz"], lot=x["lotSz"], minsz=x["minSz"], ctval=x["ctVal"], maxlev=x["lever"])
    return o


# ---------- funding ----------

def summ(rows, end):
    o = {}
    for n in (90, 30, 7):
        st = end - n * DAY
        w = [r for t, r in rows if st <= t <= end]
        if not w:
            continue
        o[n] = dict(n=len(w), ann=sum(w) / n * 365, neg=sum(1 for r in w if r < 0) / len(w), mn=min(w), mx=max(w))
    return o


def bn_funding(sym, start, end):
    rows, s = [], start
    while True:
        r = tg(f"{FUT}/fundingRate?symbol={sym}&startTime={s}&limit=200")
        if not ok(r) or not r:
            break
        rows += [(x["fundingTime"], float(x["fundingRate"])) for x in r]
        if len(r) < 200:
            break
        s = r[-1]["fundingTime"] + 1
        time.sleep(0.4)
    return rows


def hl_funding(coin, start, end):
    rows, s = [], start
    while s < end:
        time.sleep(2.5)
        r = tg(HL, {"type": "fundingHistory", "coin": coin, "startTime": s})
        if not ok(r) or not r:
            break
        rows += [(x["time"], float(x["fundingRate"])) for x in r]
        s = r[-1]["time"] + 1
        if len(r) < 500:
            break
    return rows


def by_funding(sym, start, end):
    rows, e = [], end
    while e > start:
        r = tg(f"{BY}/market/funding/history?category=linear&symbol={sym}&endTime={e}&limit=200")
        if not ok(r) or not r["result"]["list"]:
            break
        lst = r["result"]["list"]
        rows += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in lst]
        e = int(lst[-1]["fundingRateTimestamp"]) - 1
        if len(lst) < 200:
            break
        time.sleep(0.3)
    return sorted(r for r in rows if r[0] >= start)


def okx_funding(inst, start, end):
    rows, after = [], end
    while after > start:
        r = tg(f"{OKX}/public/funding-rate-history?instId={inst}&after={after}&limit=100")
        if not ok(r) or not r.get("data"):
            break
        lst = r["data"]
        rows += [(int(x["fundingTime"]), float(x["realizedRate"] or x["fundingRate"])) for x in lst]
        after = int(lst[-1]["fundingTime"])
        if len(lst) < 100:
            break
        time.sleep(0.3)
    return sorted(set(r for r in rows if r[0] >= start))


def funding(name, start, end):
    c = COINS[name]
    o = {}
    rows = bn_funding(c["bn_fut"], start, end)
    o["Binance"] = summ(rows, end)
    fi = tg(f"{FUT}/fundingInfo")
    if ok(fi):
        x = next((z for z in fi if z["symbol"] == c["bn_fut"]), None)
        if x:
            o["Binance_info"] = dict(interval_h=x["fundingIntervalHours"], cap=x["adjustedFundingRateCap"],
                                     floor=x["adjustedFundingRateFloor"])
    o["Hyperliquid"] = summ(hl_funding(c["hl"], start, end), end)
    o["Bybit"] = summ(by_funding(c["by_lin"], start, end), end)
    orows = okx_funding(c["okx_swap"], start, end)
    o["OKX"] = summ(orows, end)
    o["OKX_from"] = day(orows[0][0]) if orows else None
    cur = tg(f"{OKX}/public/funding-rate?instId={c['okx_swap']}")
    if ok(cur) and cur.get("data"):
        x = cur["data"][0]
        o["OKX_info"] = dict(cap=x.get("maxFundingRate"), floor=x.get("minFundingRate"), now=x.get("fundingRate"),
                             interval_h=(int(x["nextFundingTime"]) - int(x["fundingTime"])) / 3600000)
    return o


# ---------- 監視・廃止の印 ----------

def flags(names):
    o = {n: {} for n in names}
    p = tg("https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products?includeEtf=true")
    if ok(p):
        for x in p["data"]:
            for n in names:
                if x["s"] == COINS[n]["bn_spot"]:
                    o[n]["Binance のタグ"] = x.get("tags")
    u = tg("https://api.upbit.com/v1/market/all?isDetails=true")
    if ok(u):
        for n in names:
            o[n]["Upbit"] = {x["market"]: x.get("market_event") for x in u if x["market"].split("-")[1] == n}
    b = tg("https://api.bithumb.com/v1/market/all?isDetails=true")
    if ok(b):
        for n in names:
            o[n]["Bithumb"] = {x["market"]: x.get("market_warning") for x in b if x["market"].split("-")[1] == n}
    # 廃止のお知らせ (題に名前が出るか)
    titles = []
    bn = tg("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo=1&pageSize=50")
    if ok(bn):
        for cat in bn["data"]["catalogs"]:
            titles += [("Binance", day(a["releaseDate"]), a["title"]) for a in cat["articles"]]
    by = tg(f"{BY}/announcements/index?locale=en-US&type=delistings&limit=100")
    if ok(by):
        titles += [("Bybit", day(a["dateTimestamp"]), a["title"]) for a in by["result"]["list"]]
    ok_ = tg(f"{OKX}/support/announcements?annType=announcements-delistings")
    if ok(ok_) and ok_.get("data"):
        for pg in ok_["data"]:
            titles += [("OKX", day(int(a["pTime"])), a["title"]) for a in pg["details"]]
    import re
    for n in names:
        o[n]["廃止のお知らせ"] = [t for t in titles if re.search(rf"\b(1000)?{n}\b", t[2])]
    o["_titles_checked"] = {"n": len(titles), "oldest": min((t[1] for t in titles), default=None)}
    return o


# ---------- 供給 ----------

def eth_call(to, data):
    r = tg("https://ethereum-rpc.publicnode.com", {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                                                   "params": [{"to": to, "data": data}, "latest"]})
    return int(r["result"], 16) if ok(r) and "result" in r else None


def supply(name):
    o = {}
    if name == "PEPE":
        tok = "0x6982508145454Ce325dDbE47a25d4ec3d2311933"
        ts = eth_call(tok, "0x18160ddd")
        dead = eth_call(tok, "0x70a08231" + "000000000000000000000000000000000000000000000000000000000000dead")
        o["totalSupply"] = ts / 1e18 if ts else None
        o["dead"] = dead / 1e18 if dead else None
        h = tg(f"https://api.ethplorer.io/getTopTokenHolders/{tok}?apiKey=freekey&limit=20")
        if ok(h):
            o["top"] = [(x["address"], x["share"]) for x in h["holders"]]
    elif name == "TRUMP":
        mint = "6p6xgHyF7AeE6TZkSmFsko444wqoP15icUSqi2jfGiPN"
        r = tg("https://api.mainnet-beta.solana.com", {"jsonrpc": "2.0", "id": 1, "method": "getTokenSupply", "params": [mint]})
        if ok(r) and "result" in r:
            o["sol_supply"] = float(r["result"]["value"]["uiAmountString"])
        time.sleep(2)
        r = tg("https://api.mainnet-beta.solana.com", {"jsonrpc": "2.0", "id": 1, "method": "getTokenLargestAccounts", "params": [mint]})
        o["largest"] = r.get("result", {}).get("value") if ok(r) else None
        o["largest_err"] = None if ok(r) and "result" in r else (r.get("_err") or r.get("error"))
        o["schedule"] = trump_schedule(dt.date.today())
    elif name == "FIL":
        r = tg("https://filfox.info/api/v1/overview")
        if ok(r):
            o = {k: r.get(k) for k in ("height", "circulatingSupply", "totalSupply", "burntSupply", "totalPledgeCollateral",
                                        "dailyCoinsMined", "totalRawBytePower", "totalQualityAdjPower", "totalRawBytePowerDelta",
                                        "activeMiners", "baseFee", "blockReward")}
    elif name == "LTC":
        r = tg("https://api.blockchair.com/litecoin/stats")
        if ok(r):
            x = r["data"]
            o = {k: x.get(k) for k in ("blocks", "circulation", "blocks_24h", "inflation_24h", "inflation_usd_24h",
                                        "median_transaction_fee_usd_24h", "average_transaction_fee_usd_24h",
                                        "transactions_24h", "hashrate_24h", "nodes", "best_block_time")}
        h = tg("https://litecoinspace.org/api/blocks/tip/height")
        o["tip_litecoinspace"] = h if ok(h) else None
        # 直近 4,032 ブロック (約 1 週間) の平均の間隔
        if ok(h):
            try:
                tip = int(h)
                def bt(height):
                    hh = urllib.request.urlopen(urllib.request.Request(
                        f"https://litecoinspace.org/api/block-height/{height}", headers=UA), timeout=30).read().decode()
                    return get(f"https://litecoinspace.org/api/block/{hh}")["timestamp"]
                t1, t0 = bt(tip), bt(tip - 4032)
                o["avg_block_s_4032"] = (t1 - t0) / 4032
                rest = 3360000 - tip
                o["halving_eta"] = dt.datetime.fromtimestamp(t1 + rest * o["avg_block_s_4032"], dt.timezone.utc).strftime("%Y-%m-%d")
                o["halving_eta_150s"] = dt.datetime.fromtimestamp(t1 + rest * 150, dt.timezone.utc).strftime("%Y-%m-%d")
                o["halving_left"] = rest
            except Exception as e:  # noqa: BLE001
                o["blocktime_err"] = str(e)[:80]
    return o


def trump_schedule(today):
    """公式サイトの解除表 (gettrumpmemes.com の Allocation の図) から、ある日までに解けた量を計算する。
    6 つの組: (量, ロックの月数, ロック明けに解ける割合)。残りは 24 か月かけて毎日。発行日は 2025-01-18 とする。"""
    tge = dt.date(2025, 1, 18)
    groups = [(360e6, 3, 0.10), (180e6, 6, 0.25), (180e6, 12, 0.25), (40e6, 3, 0.10), (20e6, 6, 0.25), (20e6, 12, 0.25)]

    def add_months(d, m):
        y, mo = divmod(d.month - 1 + m, 12)
        return dt.date(d.year + y, mo + 1, d.day)

    def unlocked(day_):
        s = 200e6  # 発行時に出た 2 億 (公開の配布 1 億 + 流動性 1 億)
        per_day = 0.0
        for amt, lock, cliff in groups:
            c0 = add_months(tge, lock)
            c1 = add_months(c0, 24)
            if day_ < c0:
                continue
            lin = amt * (1 - cliff)
            span = (c1 - c0).days
            done = min((day_ - c0).days, span)
            s += amt * cliff + lin * done / span
            if day_ < c1:
                per_day += lin / span
        return s, per_day

    o = {}
    for lab, d in (("today", today), ("2026-07-15", dt.date(2026, 7, 15)), ("2027-04-18", dt.date(2027, 4, 18)),
                   ("2027-07-18", dt.date(2027, 7, 18)), ("2028-01-18", dt.date(2028, 1, 18))):
        o[lab] = unlocked(d)
    return o


# ---------- 出力 ----------

def f_(v, nd=1):
    return "-" if v is None else f"{v * 100:+.{nd}f}%"


def m_(v):
    if v is None:
        return "-"
    if v >= 1e8:
        return f"{v / 1e8:.2f}億"
    return f"{v / 1e4:,.1f}万"


def show_extra():
    """ページに書いた補足: CoinGecko の流通・時価総額・順位、TRUMP の 2026-12-14 の 1 時間足 (Binance 現物) と
    Upbit KRW-TRUMP の日足。"""
    cg = tg("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=pepe,filecoin,official-trump,litecoin")
    if ok(cg):
        for x in cg:
            print(f"  CoinGecko {x['id']}: 順位 {x['market_cap_rank']} 時価総額 {m_(x['market_cap'])}ドル"
                  f" 流通 {x['circulating_supply']:,.0f} 総量 {x['total_supply']} 上限 {x['max_supply']}")
    st = int(dt.datetime(2026, 12, 14, tzinfo=dt.timezone.utc).timestamp() * 1000)
    k = tg(f"{SPOT}/klines?symbol=TRUMPUSDT&interval=1h&startTime={st}&limit=24")
    if ok(k):
        print("  TRUMPUSDT 1 時間足 (2026-12-14, UTC): 時刻 始値 高値 安値 終値 代金")
        for r in k:
            print(f"    {dt.datetime.fromtimestamp(r[0] / 1000, dt.timezone.utc):%H:%M} {r[1]} {r[2]} {r[3]} {r[4]} {m_(float(r[7]))}")
    u = tg("https://api.upbit.com/v1/candles/days?market=KRW-TRUMP&count=5")
    if ok(u):
        print("  Upbit KRW-TRUMP 日足: 日 始値 高値 安値 終値 代金 (ウォン)")
        for r in u:
            print(f"    {r['candle_date_time_utc'][:10]} {r['opening_price']} {r['high_price']} {r['low_price']} {r['trade_price']}"
                  f" {m_(r['candle_acc_trade_price'])}")


def main():
    args = sys.argv[1:]
    if "--extra" in args:  # 補足だけ
        show_extra()
        return
    jpath = None
    if "--json" in args:
        i = args.index("--json")
        jpath = args[i + 1]
        del args[i:i + 2]
    names = [a.upper() for a in args] or list(COINS)
    t0 = dt.datetime.now(dt.timezone.utc)
    print("取得開始", t0.strftime("%Y-%m-%d %H:%M UTC"), flush=True)
    end = int(time.time() * 1000)
    start = end - 90 * DAY
    ref = {}
    for n, sym in (("BTC", "BTCUSDT"), ("ETH", "ETHUSDT"), ("SOL", "SOLUSDT"), ("DOGE", "DOGEUSDT")):
        ref[n] = {r[0]: float(r[4]) for r in all_klines(SPOT, sym)}
    rates = fx()
    print("為替", rates)
    hl = tg(HL, {"type": "metaAndAssetCtxs"})
    hl_ctx = {}
    if ok(hl):
        for a, c in zip(hl[0]["universe"], hl[1]):
            if not a.get("isDelisted"):
                hl_ctx[a["name"]] = dict(c, maxLeverage=a.get("maxLeverage"), szDecimals=a.get("szDecimals"))
    pf = tg(HL, {"type": "predictedFundings"})
    res = {"fx": rates, "flags": flags(names), "coins": {}}
    print("\n== 監視・廃止の印", json.dumps(res["flags"], ensure_ascii=False, indent=1))
    for n in names:
        print(f"\n######## {n}", flush=True)
        o = {}
        o["price"] = p = price_history(n, ref)
        ref_px = p["last"] if p else None
        bt = tg(f"{SPOT}/ticker/price?symbol={COINS[n]['bn_spot']}")
        if ok(bt):
            ref_px = float(bt["price"])
        o["ref_px"] = ref_px
        o["venues"] = venues(n, rates, hl_ctx, ref_px)
        o["ticks"] = ticks(n)
        o["hl_meta"] = {k: hl_ctx.get(COINS[n]["hl"], {}).get(k) for k in ("maxLeverage", "szDecimals", "funding", "premium")}
        o["predicted"] = next((v for c, v in pf if c == COINS[n]["hl"]), None) if ok(pf) else None
        o["funding"] = funding(n, start, end)
        o["supply"] = supply(n)
        res["coins"][n] = o
        # 表示
        print(f"価格 {ref_px}  日足 {p['first']}〜{p['last_day']} ({p['n']}本)")
        print(f"  上場後の高値 (日中) {p['ath_intraday']}  終値の高値 {p['ath_close']}  今はそこから {f_(p['from_ath_close'])}")
        print("  年ごと", " ".join(f"{y} {f_(v, 0)}" for y, v in p["years"].items()))
        for w, x in p["win"].items():
            print(f"  {w}日: ボラ {x['vol'] * 100:.0f}% (BTC {x['btc_vol'] * 100:.0f}%) 相関 {x['corr']:.2f} ベータ {x['beta']:.2f}"
                  f" (BTC 上げの日 {x.get('beta_up', float('nan')):.2f} / 下げの日 {x.get('beta_dn', float('nan')):.2f})"
                  f" 5%超 {x['big5']} 10%超 {x['big10']} 日中の幅 平均 {x['range'] * 100:.1f}%"
                  f" 騰落 {f_(x['ret'])} (BTC {f_(x['btc_ret'])})"
                  f" ETH {x.get('corr_ETH', float('nan')):.2f} SOL {x.get('corr_SOL', float('nan')):.2f} DOGE {x.get('corr_DOGE', float('nan')):.2f}")
        print(f"  365日: 高値 {p['hi365']} 安値 {p['lo365']} 最大の下げ {f_(p['mdd365'])}")
        print("  上げの大きい日", [(d, f_(a), f_(b)) for d, a, b in p["top_up"]])
        print("  下げの大きい日", [(d, f_(a), f_(b)) for d, a, b in p["top_dn"]])
        print("  直近365日の大きい日", [(d, f_(a), f_(b)) for d, a, b in p["top365"]])
        print("  日中の安値 (前日終値から)", [(d, f_(a), f_(b)) for d, a, b in p["top_lowwick"]])
        print("  日中の高値 (前日終値から)", [(d, f_(a), f_(b)) for d, a, b in p["top_hiwick"]])
        print("  -- 場")
        for k, e in o["venues"].items():
            dp = e.get("depth")
            ds = ""
            if dp:
                ds = f" 幅 {dp['spread_bp']:.2f}bp" + "".join(
                    f" ±{w * 100:g}% 買 {m_(dp[w][0])}{'+' if dp[w][1] else ''} 売 {m_(dp[w][2])}{'+' if dp[w][3] else ''}"
                    for w in (0.001, 0.005, 0.01))
            extra = ""
            if "oi_usd" in e:
                extra += f" 建玉 {m_(e['oi_usd'])}ドル ({m_(e.get('oi_base'))}枚)"
            if "premium" in e:
                extra += f" 値差 {f_(e['premium'], 2)}"
            if "qv_jpy" in e:
                extra += f" 代金 {m_(e['qv_jpy'])}円 幅 {e['spread_bp']:.1f}bp"
            if "in_delisting" in e:
                extra += f" in_delisting {e['in_delisting']} 間隔 {e.get('funding_interval_h')}h"
            print(f"  {k}: 24h {m_(e.get('qv_usd'))}ドル ({m_(e.get('base'))}枚){extra}{ds}")
        print("  -- 刻み", json.dumps(o["ticks"], ensure_ascii=False))
        print("  -- HL", o["hl_meta"], "予想", o["predicted"])
        print("  -- funding")
        for k in ("Binance", "Hyperliquid", "Bybit", "OKX"):
            for w, x in o["funding"].get(k, {}).items():
                print(f"    {k} {w}日: 年率 {f_(x['ann'])} 負 {x['neg'] * 100:.0f}% ({x['n']}回) 最小 {x['mn'] * 100:.4f}% 最大 {x['mx'] * 100:.4f}%")
        print("    ", {k: v for k, v in o["funding"].items() if k.endswith("_info") or k.endswith("_from")})
        print("  -- 供給", json.dumps(o["supply"], ensure_ascii=False, default=str)[:3000])
    t1 = dt.datetime.now(dt.timezone.utc)
    print("\n取得終了", t1.strftime("%Y-%m-%d %H:%M UTC"))
    if jpath:
        with open(jpath, "w") as fh:
            json.dump({"start": t0.isoformat(), "end": t1.isoformat(), **res}, fh, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
