"""GRVT と Paradex の取引所ページ用の読み取り (公開 API、鍵なし、読み取りだけ、標準ライブラリだけ)。

python3 -I scripts/pages_grvt_paradex.py            # 両方
python3 -I scripts/pages_grvt_paradex.py grvt       # GRVT だけ
python3 -I scripts/pages_grvt_paradex.py paradex    # Paradex だけ

取るもの (BTC と ETH の無期限先物):
- 銘柄の数と種類、刻み・最小数量・最小金額・建玉の上限・証拠金率
- いまの気配・マーク価格・24 時間の出来高・建玉
- funding の直近 30 日の実績

GRVT (`https://market-data.grvt.io/full/v1/`、すべて POST):
- `funding` の `funding_rate` は API の仕様書では「percentage points」。% としてそのまま読む (-0.001 = -0.001%)。
- 24 時間の出来高は `buy_volume_24h_q` + `sell_volume_24h_q` (どちらも taker 側の出来高、仕様書による)。

Paradex (`https://api.prod.paradex.trade/v1/`):
- funding は 8 時間ごとの精算が無く、`funding_index` (1 単位あたりの累計、USDC) が毎秒進む。
  1 時間ごとに `funding/data` を 1 件ずつ取り、「index の差 ÷ そのときのマーク価格」をその 1 時間の率とみなす。
  `funding_rate` は 8 時間あたりの率 (小数。0.0001 = 0.01%)。
"""
import collections
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
GV = "https://market-data.grvt.io/full/v1/"
PD = "https://api.prod.paradex.trade/v1/"
DAYS = 30


def get(url, body=None, tries=5):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=30) as r:
                return json.loads(r.read())
        except (urllib.error.URLError, TimeoutError) as e:
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)
            print("  再試行:", type(e).__name__, getattr(e, "code", ""), file=sys.stderr)


def utc(sec):
    return dt.datetime.fromtimestamp(sec, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def stats(name, rates_pct, days, per_day):
    """rates_pct: 1 回ごとの率 (%)。年率 = 合計 ÷ 日数 × 365。"""
    n = len(rates_pct)
    tot = sum(rates_pct)
    neg = sum(1 for r in rates_pct if r < 0)
    print(f"  {name}: {n} 回 / {days:.1f} 日, 合計 {tot:+.4f}%, 平均 {tot / n:+.6f}% / 回 "
          f"(8 時間あたり {tot / n * per_day / 3:+.5f}%), 年率 {tot / days * 365:+.2f}%, "
          f"最大 {max(rates_pct):+.5f}%, 最小 {min(rates_pct):+.5f}%, マイナス {neg / n * 100:.1f}%")


def grvt():
    print("== GRVT ==  取得", utc(time.time()), "UTC")
    ins = get(GV + "all_instruments", {"is_active": True})["result"]
    c = collections.Counter((x["kind"], x.get("asset_class"), x["quote"]) for x in ins)
    print("銘柄 (active):", len(ins), dict(c))
    print("funding の間隔 (時間) ごとの数:", dict(collections.Counter(x.get("funding_interval_hours") for x in ins)))
    print("最小金額 (min_notional) の分布:", dict(collections.Counter(x.get("min_notional") for x in ins)))
    tot = 0.0
    for sym in ("BTC_USDT_Perp", "ETH_USDT_Perp"):
        i = get(GV + "instrument", {"instrument": sym})["result"]
        t = get(GV + "ticker", {"instrument": sym})["result"]
        print(sym)
        print("  instrument:", {k: i.get(k) for k in ("tick_size", "min_size", "min_notional", "max_position_size", "base_decimals",
                                                      "funding_interval_hours", "adjusted_funding_rate_cap",
                                                      "adjusted_funding_rate_floor", "venues", "asset_class")})
        vol = float(t["buy_volume_24h_q"]) + float(t["sell_volume_24h_q"])
        mark = float(t["mark_price"])
        print(f"  ticker: mark {mark:.2f}, index {float(t['index_price']):.2f}, bid {t['best_bid_price']} / ask {t['best_ask_price']} "
              f"(幅 {(float(t['best_ask_price']) - float(t['best_bid_price'])) / mark * 1e4:.2f} bp), "
              f"24h 出来高 buy+sell {vol / 1e6:.1f}M USDT, 建玉 {t['open_interest']} = {float(t['open_interest']) * mark / 1e6:.1f}M USDT, "
              f"funding_rate {t.get('funding_rate')}, interest_rate {t.get('interest_rate')}")
        m = get(GV + "margin_rules", {"instrument": sym})
        m = m.get("result", m)
        for b in m["risk_brackets"][:3]:
            print("  証拠金の段:", {k: b[k] for k in ("tier", "notional_cap", "initial_margin_rate", "maintenance_margin_rate", "max_leverage")})
        print("  証拠金の段の数:", len(m["risk_brackets"]))
        now = int(time.time())
        r = get(GV + "funding", {"instrument": sym, "limit": 1000, "start_time": str((now - DAYS * 86400) * 10**9),
                                 "end_time": str(now * 10**9)})["result"]
        r.sort(key=lambda x: int(x["funding_time"]))
        t0, t1 = int(r[0]["funding_time"]) / 1e9, int(r[-1]["funding_time"]) / 1e9
        hrs = collections.Counter(x.get("funding_interval_hours") for x in r)
        print(f"  funding の実績 {utc(t0)} 〜 {utc(t1)} UTC, 間隔 {dict(hrs)}")
        stats("funding", [float(x["funding_rate"]) for x in r], len(r) * 8 / 24, 3)
        time.sleep(0.3)
    for x in ins:
        t = get(GV + "ticker", {"instrument": x["instrument"]}).get("result") or {}
        tot += float(t.get("buy_volume_24h_q") or 0) + float(t.get("sell_volume_24h_q") or 0)
        time.sleep(0.05)
    print(f"全 perp の 24h 出来高 (buy+sell の合計): {tot / 1e6:.0f}M USDT")


def paradex():
    print("== Paradex ==  取得", utc(time.time()), "UTC")
    mk = get(PD + "markets")["results"]
    print("銘柄:", len(mk), dict(collections.Counter(x["asset_kind"] for x in mk)))
    perps = [x for x in mk if x["asset_kind"] == "PERP"]
    print("perp の funding_period_hours:", dict(collections.Counter(x.get("funding_period_hours") for x in perps)),
          " max_funding_rate:", dict(collections.Counter(x.get("max_funding_rate") for x in perps)),
          " funding_multiplier:", dict(collections.Counter(x.get("funding_multiplier") for x in perps)))
    print("perp の api_fee (maker, taker) の分布:",
          dict(collections.Counter((x["fee_config"]["api_fee"]["maker_fee"]["fee"], x["fee_config"]["api_fee"]["taker_fee"]["fee"])
                                   for x in perps if x.get("fee_config"))))
    sm = get(PD + "markets/summary?market=ALL")["results"]
    pv = sorted(((float(x.get("volume_24h") or 0), x["symbol"]) for x in sm if x["symbol"].endswith("-PERP")), reverse=True)
    print(f"perp の 24h 出来高の合計: {sum(v for v, _ in pv) / 1e6:.2f}M USD, 20 万ドル以上の銘柄 {sum(1 for v, _ in pv if v >= 2e5)}, 上位:",
          [(s, round(v)) for v, s in pv[:6]])
    cfg = get(PD + "system/config")
    print("system/config:", {k: cfg.get(k) for k in ("liquidation_fee", "partial_liquidation_buffer", "partial_liquidation_share_increment")})
    print("保険基金:", get(PD + "insurance"))
    print("system/state:", get(PD + "system/state"))
    for sym in ("BTC-USD-PERP", "ETH-USD-PERP"):
        m = [x for x in mk if x["symbol"] == sym][0]
        s = [x for x in sm if x["symbol"] == sym][0]
        print(sym)
        print("  market:", {k: m.get(k) for k in ("price_tick_size", "order_size_increment", "min_notional", "max_order_size", "position_limit",
                                                  "max_open_orders", "price_bands_width", "max_slippage", "max_tob_spread", "max_funding_rate",
                                                  "max_funding_rate_change", "interest_rate", "clamp_rate", "funding_period_hours",
                                                  "funding_multiplier", "delta1_cross_margin_params", "fee_config", "fee_provision_rate")})
        mark = float(s["mark_price"])
        print(f"  summary: mark {mark:.2f}, spot {float(s['underlying_price']):.2f}, bid {s['bid']} / ask {s['ask']} "
              f"(幅 {(float(s['ask']) - float(s['bid'])) / mark * 1e4:.2f} bp), 24h 出来高 {float(s['volume_24h']) / 1e6:.3f}M USD, "
              f"建玉 {s['open_interest']} = {float(s['open_interest']) * mark / 1e6:.2f}M USD, funding_rate {s['funding_rate']}")
        now = int(time.time()) // 3600 * 3600
        t0 = now - DAYS * 86400
        px = {}
        s_at = t0
        while s_at < now:   # 1 時間足 (マーク価格)
            k = get(PD + f"markets/klines?symbol={sym}&resolution=60&start_at={s_at * 1000}&end_at={min(now, s_at + 400 * 3600) * 1000}"
                         "&price_kind=mark").get("results") or []
            for x in k:
                px[x[0] // 1000] = x[4]
            s_at += 400 * 3600
            time.sleep(0.15)
        idx, r8 = {}, []
        for t in range(t0, now + 1, 3600):
            d = get(PD + f"funding/data?market={sym}&page_size=1&end_at={t * 1000}")["results"]
            if d:
                idx[t] = float(d[0]["funding_index"])
                r8.append(float(d[0]["funding_rate"]) * 100)
            time.sleep(0.06)
        ts = sorted(idx)
        hourly = []
        for a, b in zip(ts, ts[1:]):
            p = px.get(a) or px.get(b)
            if p:
                hourly.append((idx[b] - idx[a]) / p * 100)
        print(f"  funding の実績 {utc(ts[0])} 〜 {utc(ts[-1])} UTC (1 時間ごとの index の差 ÷ マーク価格)")
        stats("1 時間ごと", hourly, len(hourly) / 24, 24)
        print(f"  表示の 8 時間率 (1 時間ごとの標本 {len(r8)} 個): 平均 {sum(r8) / len(r8):+.5f}%, 最大 {max(r8):+.5f}%, 最小 {min(r8):+.5f}%")


if __name__ == "__main__":
    which = sys.argv[1:] or ["grvt", "paradex"]
    if "grvt" in which:
        grvt()
    if "paradex" in which:
        paradex()
