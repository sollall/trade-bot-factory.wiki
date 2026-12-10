"""新興 DEX のトークンの上場後の値動きを CoinGecko の公開 API で調べる。

標準ライブラリだけ・鍵なし・読み取りだけ。
使い方: python3 scripts/new_dex_tokens.py

出すもの (トークンごと):
- CoinGecko に最初の日次の値が載った日 (ほぼ上場日) とその日の値
- 7 日後・30 日後・いまの値と、初日の値からの騰落率
- 期間中の最高値と、そこからの下落率
- 同じ期間の BTC の騰落率 (相場全体の向きを見るため)
- いまの時価総額・完全希薄化後の評価額 (FDV)・流通量

騰落率は普通の騰落率 (値 ÷ 初日の値 − 1)。日次の値は CoinGecko の 00:00 UTC の値。
無料の API は過去 365 日までしか返さないので、それより前に上場したトークンは
「初日」が実際の上場日とずれる (出力の first を見て確かめる)。
"""

import json
import time
import urllib.request
from datetime import datetime, timezone

BASE = "https://api.coingecko.com/api/v3"
# CoinGecko の ID。ASTER は 2025-09 上場で 365 日の外なので初日がずれる。
TOKENS = [
    ("LIT", "lighter"),
    ("DIME", "paradex"),
    ("EDGE", "edgex"),
    ("GRVT", "grvt"),
    ("XTEN", "extended-2"),
    ("ASTER", "aster-2"),
    ("HYPE", "hyperliquid"),
]


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "research-script"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception as e:  # 429 が多いので待って繰り返す
            wait = 20 * (attempt + 1)
            print(f"  retry {path[:40]} ({e}) wait {wait}s", flush=True)
            time.sleep(wait)
    raise SystemExit("CoinGecko に届かない: " + path)


def daily(cg_id):
    d = get(f"/coins/{cg_id}/market_chart?vs_currency=usd&days=365&interval=daily")
    # 最後の 1 点は「いま」の値なので日次の列からは外す
    return [(int(t // 1000), p) for t, p in d["prices"]]


def day(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def at(series, ts):
    """ts 以降で最初の値。"""
    for t, p in series:
        if t >= ts:
            return p
    return None


def pct(a, b):
    return "   n/a" if a is None or b is None else f"{(a / b - 1) * 100:+6.1f}%"


def main():
    print("取得:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    btc = daily("bitcoin")
    time.sleep(8)
    for sym, cg_id in TOKENS:
        s = daily(cg_id)
        time.sleep(8)
        info = get(
            f"/coins/{cg_id}?localization=false&tickers=false"
            "&community_data=false&developer_data=false"
        )
        time.sleep(8)
        m = info["market_data"]
        t0, p0 = s[0]
        now_t, now_p = s[-1]
        p7 = at(s, t0 + 7 * 86400) if now_t - t0 >= 7 * 86400 else None
        p30 = at(s, t0 + 30 * 86400) if now_t - t0 >= 30 * 86400 else None
        peak_t, peak_p = max(s, key=lambda x: x[1])
        b0, b1 = at(btc, t0), btc[-1][1]
        print(
            f"{sym:5} first={day(t0)} p0={p0:.5g} "
            f"d7={pct(p7, p0)} d30={pct(p30, p0)} now={now_p:.5g} ({pct(now_p, p0)}) "
            f"peak={peak_p:.5g}@{day(peak_t)} from_peak={pct(now_p, peak_p)} "
            f"BTC_same={pct(b1, b0)}"
        )
        print(
            f"      mcap={m['market_cap'].get('usd', 0) / 1e6:,.0f}M "
            f"fdv={(m['fully_diluted_valuation'].get('usd') or 0) / 1e6:,.0f}M "
            f"circ={(m.get('circulating_supply') or 0) / 1e6:,.0f}M "
            f"total={(m.get('total_supply') or 0) / 1e6:,.0f}M "
            f"vol24h={m['total_volume'].get('usd', 0) / 1e6:,.2f}M "
            f"ath={m['ath'].get('usd')}@{m['ath_date'].get('usd', '')[:10]} "
            f"atl={m['atl'].get('usd')}@{m['atl_date'].get('usd', '')[:10]}"
        )


if __name__ == "__main__":
    main()
