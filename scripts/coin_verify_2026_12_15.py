"""通貨のページを別の目で確かめるための読み取り (2026-12-15)。公開 API、鍵なし、標準ライブラリだけ、読み取りだけ。

書いた担当のスクリプト (coin_refresh_2026_12_15.py など) とは別に、最小限の数字を測り直す。

python3 -I scripts/coin_verify_2026_12_15.py ETH SOL LINK > out.txt

測るもの (銘柄ごと):
- 上場の有無: Binance 現物 (USDT 組)・Binance USDT 先物・Bybit linear・OKX SWAP (USDT)・Hyperliquid perp
- 日足 (Binance 現物 USDT 組、上場からの全部、UTC 0 時区切り、未確定の今日の足は捨てる):
  最高値 (高値ベース) とその日、今の終値と最高値からの下げ幅、直近 30/90/365 日の年率ボラ
  (普通の騰落率の標準偏差 × √365)、BTC との相関とベータ (直近 365 日、普通の騰落率)、直近 365 日の騰落率
- Binance 現物 30 日の売買代金 (USDT 建て) と BTC 比
- Hyperliquid funding (1 時間ごと): 直近 30/90 日の年率 (合計 ÷ 日数 × 365)、マイナスの割合、
  0.00125% ちょうどの割合
- Binance 先物 funding (8 時間ごと、ある場合): 直近 90 日の年率とマイナスの割合
- CoinGecko: 流通量・総量・上限
"""
import datetime as dt
import json
import math
import statistics
import sys
import time
import urllib.request

UA = {"User-Agent": "research", "Content-Type": "application/json"}
SPOT = "https://data-api.binance.vision/api/v3"
HL = "https://api.hyperliquid.xyz/info"
DAY = 86400 * 1000
GECKO = {
    "ETH": "ethereum", "SOL": "solana", "LINK": "chainlink", "USDT": "tether", "USDC": "usd-coin",
    "TRX": "tron", "ADA": "cardano", "NEAR": "near", "LTC": "litecoin", "ZEC": "zcash",
    "FIL": "filecoin", "ALGO": "algorand", "STRK": "starknet", "PUMP": "pump-fun", "BCH": "bitcoin-cash",
    "UNI": "uniswap", "ARB": "arbitrum", "PEPE": "pepe", "WLD": "worldcoin-wld", "TRUMP": "official-trump",
    "BTC": "bitcoin",
}
# Binance 先物・Hyperliquid での名前が違うもの
BN_FUT = {"PEPE": "1000PEPEUSDT"}
HL_NAME = {"PEPE": "kPEPE"}


def get(url, body=None, tries=4):
    for i in range(tries):
        try:
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                return {"_error": str(e)}
            time.sleep(1.5 * (i + 1))


def klines(sym):
    out, start = [], 0
    while True:
        rows = get(f"{SPOT}/klines?symbol={sym}&interval=1d&limit=1000&startTime={start}")
        if not isinstance(rows, list) or not rows:
            break
        out += rows
        if len(rows) < 1000:
            break
        start = rows[-1][0] + DAY
    today = int(time.time() * 1000) // DAY * DAY
    return [r for r in out if r[0] < today]


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def rets(rows):
    return {rows[i][0]: float(rows[i][4]) / float(rows[i - 1][4]) - 1 for i in range(1, len(rows))}


def vol(r):
    return statistics.pstdev(r) * math.sqrt(365) if len(r) > 2 else None


def price(name, btc):
    rows = klines(f"{name}USDT")
    if not rows:
        return {"spot": "Binance 現物 USDT 組なし"}
    hi = max(rows, key=lambda r: float(r[2]))
    last = float(rows[-1][4])
    r = rets(rows)
    keys = sorted(r)
    out = {
        "first_day": day(rows[0][0]), "last_day": day(rows[-1][0]), "last_close": last,
        "ath": float(hi[2]), "ath_day": day(hi[0]), "from_ath": last / float(hi[2]) - 1,
    }
    for n in (30, 90, 365):
        out[f"vol{n}"] = vol([r[k] for k in keys[-n:]])
    if len(rows) > 365:
        out["chg365"] = last / float(rows[-366][4]) - 1
    if btc and name != "BTC":
        common = [k for k in keys[-365:] if k in btc]
        a = [r[k] for k in common]
        b = [btc[k] for k in common]
        if len(a) > 30:
            out["corr365"] = statistics.correlation(a, b)
            out["beta365"] = statistics.covariance(a, b) / statistics.variance(b)
    out["quote_vol30"] = sum(float(x[7]) for x in rows[-30:])
    return out


def listings(name):
    res = {}
    t = get(f"{SPOT}/ticker/price?symbol={name}USDT")
    res["binance_spot"] = isinstance(t, dict) and "price" in t
    fs = BN_FUT.get(name, f"{name}USDT")
    t = get(f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={fs}")
    res["binance_fut"] = fs if isinstance(t, dict) and "markPrice" in t else False
    t = get(f"https://api.bybit.com/v5/market/tickers?category=linear&symbol={fs}")
    res["bybit_linear"] = fs if isinstance(t, dict) and t.get("result", {}).get("list") else False
    t = get(f"https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId={name}-USDT-SWAP")
    res["okx_swap"] = bool(isinstance(t, dict) and t.get("data"))
    return res


def hl_funding(name, now):
    coin = HL_NAME.get(name, name)
    rows, start = [], now - 90 * DAY
    while start < now:
        r = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": start})
        if not isinstance(r, list) or not r:
            break
        rows += r
        nxt = r[-1]["time"] + 1
        if nxt <= start or len(r) < 500:
            break
        start = nxt
    if not rows:
        return {"hl": "なし"}
    out = {"hl_coin": coin}
    for n in (30, 90):
        xs = [float(x["fundingRate"]) for x in rows if x["time"] >= now - n * DAY]
        if xs:
            out[f"hl{n}_ann"] = sum(xs) / n * 365
            out[f"hl{n}_neg"] = sum(1 for x in xs if x < 0) / len(xs)
            out[f"hl{n}_pinned"] = sum(1 for x in xs if abs(x - 0.0000125) < 1e-10) / len(xs)
            out[f"hl{n}_n"] = len(xs)
    return out


def bn_funding(name, now):
    fs = BN_FUT.get(name, f"{name}USDT")
    rows = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={fs}&startTime={now - 90 * DAY}&limit=1000")
    if not isinstance(rows, list) or not rows:
        return {}
    xs = [float(x["fundingRate"]) for x in rows]
    return {"bn90_ann": sum(xs) / 90 * 365, "bn90_neg": sum(1 for x in xs if x < 0) / len(xs), "bn90_n": len(xs)}


def gecko(name):
    g = GECKO.get(name)
    if not g:
        return {}
    r = get(f"https://api.coingecko.com/api/v3/coins/{g}?localization=false&tickers=false&community_data=false&developer_data=false")
    md = r.get("market_data", {}) if isinstance(r, dict) else {}
    time.sleep(3)
    return {k: md.get(k) for k in ("circulating_supply", "total_supply", "max_supply")} | {
        "mcap_usd": (md.get("market_cap") or {}).get("usd"),
        "gecko_ath": (md.get("ath") or {}).get("usd"), "gecko_ath_date": (md.get("ath_date") or {}).get("usd"),
    }


def main():
    names = sys.argv[1:]
    now = int(time.time() * 1000)
    print("取得:", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    btc_rows = klines("BTCUSDT")
    btc = rets(btc_rows)
    btc_qv = sum(float(x[7]) for x in btc_rows[-30:])
    for n in names:
        p = price(n, btc)
        if "quote_vol30" in p:
            p["quote_vol30_vs_btc"] = p["quote_vol30"] / btc_qv
        d = {"name": n} | listings(n) | p | hl_funding(n, now) | bn_funding(n, now) | gecko(n)
        print(json.dumps(d, ensure_ascii=False, default=lambda x: round(x, 6) if isinstance(x, float) else str(x)))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
