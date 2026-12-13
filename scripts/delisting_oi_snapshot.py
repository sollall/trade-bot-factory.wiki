"""上場廃止の告知中の銘柄の、建玉・値動き・資金調達率を記録する (公開 API だけ、鍵不要、読み取りだけ)。

Binance の建玉の履歴は直近 30 日しか返らないので、告知が出たら停止日までに実行して残す。
使い方: python3 delisting_oi_snapshot.py "2026-12-08 03:00" HEI MOVR   (時刻は告知の UTC。結果は /tmp/delisting_oi_snapshot.json)
"""
import datetime as dt
import json
import sys
import urllib.request

H = 3600_000


def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))


def main():
    T = int(dt.datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
    fx = "https://fapi.binance.com"
    btc = {r[0]: float(r[4]) for r in get(f"{fx}/fapi/v1/klines?symbol=BTCUSDT&interval=1h&startTime={T - 3 * H}&limit=500")}
    out = {"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "announce": sys.argv[1], "symbols": {}}
    for base in sys.argv[2:]:
        s = base + "USDT"
        k = get(f"{fx}/fapi/v1/klines?symbol={s}&interval=1h&startTime={T - 3 * H}&limit=500")
        oi = {x["timestamp"]: x for x in get(f"{fx}/futures/data/openInterestHist?symbol={s}&period=1h&startTime={T - 3 * H}&limit=500")}
        ls = {x["timestamp"]: x for x in get(f"{fx}/futures/data/globalLongShortAccountRatio?symbol={s}&period=1h&startTime={T - 3 * H}&limit=500")}
        fr = get(f"{fx}/fapi/v1/fundingRate?symbol={s}&startTime={T}&limit=1000")
        kk = {r[0]: r for r in k}
        p0, b0 = float(kk[T][4]), btc[T]
        rows = []
        for r in k:
            c, x = float(r[4]), oi.get(r[0])
            rows.append({"h": (r[0] - T) // H, "close": c, "high": float(r[2]), "ret": c / p0 - 1,
                         "vs_btc": (c / p0) / (btc[r[0]] / b0) - 1, "quote_vol": float(r[7]),
                         "oi": float(x["sumOpenInterest"]) if x else None,
                         "oi_usd": float(x["sumOpenInterestValue"]) if x else None,
                         "long_short_accounts": float(ls[r[0]]["longShortRatio"]) if r[0] in ls else None})
        try:
            b = get(f"https://api.bybit.com/v5/market/open-interest?category=linear&symbol={s}&intervalTime=1h&startTime={T - 3 * H}&endTime={T + 400 * H}&limit=200")["result"]["list"]
            by = {(int(x["timestamp"]) - T) // H: float(x["openInterest"]) for x in b}
        except Exception as e:  # Bybit に無い銘柄
            by = {"error": str(e)}
        after = [r for r in rows if r["h"] > 0]
        out["symbols"][base] = {"entry": p0, "max_high_after": max(r["high"] for r in after) / p0 - 1,
                                "funding_sum_short_side": sum(float(x["fundingRate"]) for x in fr), "funding_n": len(fr),
                                "rows": rows, "bybit_oi": by}
        for r in rows:
            if r["h"] in (-1, 0, 1, 4, 12, 24, 48, 72) or r is rows[-1]:
                print(base, r)
        print(base, "max_high_after", out["symbols"][base]["max_high_after"], "funding", out["symbols"][base]["funding_sum_short_side"])
    json.dump(out, open("/tmp/delisting_oi_snapshot.json", "w"))


if __name__ == "__main__":
    main()
