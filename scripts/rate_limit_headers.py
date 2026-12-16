"""取引所・DEX の公開 API を 1 回ずつ叩き、レート制限のヘッダと、足をどこまで遡れるかを見る。

[[APIのレート制限の比較]] の実測に使った。標準ライブラリだけ、鍵は不要、読み取りだけ。
枠を超えるような連打はしない (1 つの URL につき 1 回。間に 0.5 秒あける)。

    python3 scripts/rate_limit_headers.py headers   # 応答ヘッダのうち制限に関係するものを出す
    python3 scripts/rate_limit_headers.py depth     # 1 分足を 30 / 200 / 400 / 800 日前の 5 分間で取り、返るかを見る
"""

import json
import sys
import time
import urllib.request

UA = "Mozilla/5.0 (rate-limit-headers research)"
KEYS = ("rate", "limit", "remain", "weight", "retry", "used")

HEADER_URLS = [
    ("Binance 現物", "https://api.binance.com/api/v3/time", None),
    ("Binance 先物", "https://fapi.binance.com/fapi/v1/time", None),
    ("Bybit", "https://api.bybit.com/v5/market/time", None),
    ("OKX", "https://www.okx.com/api/v5/public/time", None),
    ("Coinbase", "https://api.exchange.coinbase.com/time", None),
    ("Kraken", "https://api.kraken.com/0/public/Time", None),
    ("Bitget", "https://api.bitget.com/api/v2/public/time", None),
    ("Gate", "https://api.gateio.ws/api/v4/spot/time", None),
    ("KuCoin", "https://api.kucoin.com/api/v1/market/orderbook/level1?symbol=BTC-USDT", None),
    ("MEXC", "https://api.mexc.com/api/v3/time", None),
    ("Upbit", "https://api.upbit.com/v1/market/all", None),
    ("Bithumb", "https://api.bithumb.com/v1/market/all", None),
    ("bitFlyer", "https://api.bitflyer.com/v1/gethealth", None),
    ("bitbank", "https://public.bitbank.cc/btc_jpy/ticker", None),
    ("GMOコイン", "https://api.coin.z.com/public/v1/status", None),
    ("Coincheck", "https://coincheck.com/api/ticker", None),
    ("Hyperliquid", "https://api.hyperliquid.xyz/info", {"type": "allMids"}),
    ("Lighter", "https://mainnet.zklighter.elliot.ai/api/v1/orderBooks", None),
    ("Aster", "https://fapi.asterdex.com/fapi/v1/time", None),
    ("Extended", "https://api.starknet.extended.exchange/api/v1/info/markets?market=BTC-USD", None),
    ("GRVT", "https://market-data.grvt.io/full/v1/mini", {"instrument": "BTC_USDT_Perp"}),
    ("Paradex", "https://api.prod.paradex.trade/v1/system/time", None),
    ("edgeX", "https://edgex-prod-v2.edgex.exchange/api/v2/public/meta/getServerTime", None),
    ("Deribit", "https://www.deribit.com/api/v2/public/get_time", None),
    ("Polymarket clob", "https://clob.polymarket.com/time", None),
]


def fetch(url, body=None):
    data = None
    headers = {"User-Agent": UA}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def headers():
    print(time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    for name, url, body in HEADER_URLS:
        try:
            status, h, _ = fetch(url, body)
        except Exception as e:  # noqa: BLE001
            print(f"{name}: error {e}")
            continue
        hit = {k: v for k, v in h.items() if any(s in k.lower() for s in KEYS)
               and not k.lower().startswith("access-control")}
        print(f"{name}: HTTP {status} {hit if hit else '(制限のヘッダなし)'}")
        time.sleep(0.5)


def depth():
    now = int(time.time())
    for days in (30, 200, 400, 800):
        s = now - days * 86400
        e = s + 300
        probes = [
            ("MEXC 現物", f"https://api.mexc.com/api/v3/klines?symbol=BTCUSDT&interval=1m&startTime={s*1000}&endTime={e*1000}"),
            ("OKX candles", f"https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1m&after={e*1000}&limit=2"),
            ("Gate 現物", f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair=BTC_USDT&interval=1m&from={s}&to={e}"),
            ("Lighter", f"https://mainnet.zklighter.elliot.ai/api/v1/candles?market_id=1&resolution=1m&start_timestamp={s*1000}&end_timestamp={e*1000}&count_back=3"),
            ("Extended", f"https://api.starknet.extended.exchange/api/v1/info/candles/BTC-USD/trades?interval=PT1M&limit=2&endTime={e*1000}"),
            ("Paradex", f"https://api.prod.paradex.trade/v1/markets/klines?symbol=BTC-USD-PERP&resolution=1&start_at={s*1000}&end_at={e*1000}"),
            ("edgeX", f"https://edgex-prod-v2.edgex.exchange/api/v2/public/quote/getKline?contractId=30000001&klineType=MINUTE_1&priceType=LAST_PRICE&size=2&filterBeginKlineTimeInclusive={s*1000}&filterEndKlineTimeExclusive={e*1000}"),
        ]
        for name, url in probes:
            try:
                status, _, raw = fetch(url)
                text = raw.decode(errors="replace")[:100]
            except Exception as ex:  # noqa: BLE001
                status, text = "error", str(ex)
            print(f"{days}d {name}: HTTP {status} {text}")
            time.sleep(0.5)


if __name__ == "__main__":
    {"headers": headers, "depth": depth}[sys.argv[1] if len(sys.argv) > 1 else "headers"]()
