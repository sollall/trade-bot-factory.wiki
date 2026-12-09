"""取引所ページ (OKX / Bybit / Lighter) 用: BTC 無期限の資金調達率の直近の実績を公開 API から読む。
標準ライブラリだけ・鍵不要・読み取りだけ。使い方: python3 -I pages2.py
"""
import json
import time
import urllib.request

UA = {"User-Agent": "research"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return json.load(r)


def stats(name, rates, per_day):
    n = len(rates)
    if not n:
        print(name, "no data")
        return
    avg = sum(rates) / n
    neg = sum(1 for r in rates if r < 0) / n
    print(f"{name}: n={n} avg={avg*100:+.5f}%/回 年率={avg*per_day*365*100:+.2f}% "
          f"max={max(rates)*100:+.4f}% min={min(rates)*100:+.4f}% 負の割合={neg*100:.1f}%")


def okx():
    rates, after = [], ""
    for _ in range(5):  # 1 ページ 100 回 (公開 API はおよそ 3 か月分まで)
        d = get("https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=100" + after)["data"]
        if not d:
            break
        rates += [float(x["realizedRate"]) for x in d]
        after = "&after=" + d[-1]["fundingTime"]
        first, last = d[-1]["fundingTime"], None
        time.sleep(0.3)
    print("OKX oldest", time.strftime("%Y-%m-%d", time.gmtime(int(first) / 1000)))
    stats("OKX BTC-USDT-SWAP", rates, 3)


def bybit():
    rows = get("https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=200")["result"]["list"]
    end = int(rows[-1]["fundingRateTimestamp"]) - 1
    time.sleep(0.3)
    rows += get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=200&endTime={end}")["result"]["list"]
    print("Bybit oldest", time.strftime("%Y-%m-%d", time.gmtime(int(rows[-1]["fundingRateTimestamp"]) / 1000)))
    stats("Bybit BTCUSDT", [float(x["fundingRate"]) for x in rows], 3)


def lighter():
    now = int(time.time())
    d = get(f"https://mainnet.zklighter.elliot.ai/api/v1/fundings?market_id=1&resolution=1h"
            f"&start_timestamp={now-90*86400}&end_timestamp={now}&count_back=2200")
    fs = d.get("fundings", [])
    # rate は %/時、direction "long" = 買いが払う (実測結果 11 節の解釈)
    rates = [float(f["rate"]) / 100 * (1 if f["direction"] == "long" else -1) for f in fs]
    if fs:
        print("Lighter range", time.strftime("%Y-%m-%d", time.gmtime(int(fs[0]["timestamp"]))),
              time.strftime("%Y-%m-%d", time.gmtime(int(fs[-1]["timestamp"]))))
    stats("Lighter BTC (market_id=1)", rates, 24)


for f in (okx, bybit, lighter):
    try:
        f()
    except Exception as e:  # noqa: BLE001
        print(f.__name__, "error", e)
