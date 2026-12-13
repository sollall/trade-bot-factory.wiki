"""Aster・Extended・GRVT・Paradex のページの検証用 (公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

python3 -I scripts/verify_newdex_pages.py                 # 4 つとも
python3 -I scripts/verify_newdex_pages.py aster grvt      # 選んで
python3 -I scripts/verify_newdex_pages.py paradex_book grvt_unit aster_index   # 追加の確かめ

ページを書いた人のスクリプト (pages_aster_extended.py、pages_grvt_paradex.py) とは別に書いた。
見るのは「API の応答の読み方」が合っているか:

- 単位: funding の率が小数か % か、1 回あたりか 1 時間あたりか 8 時間あたりか
- 出来高が片側 (約定 1 件を 1 回) か両側 (買いと売りで 2 回) か
  - GRVT: 約定の一覧 (`trade_history`) を 24 時間ぶん足し、`ticker` の buy + sell、1 時間足 24 本と比べる
- GRVT の funding の上限 (`adjusted_funding_rate_cap`) の単位: Binance の `fundingInfo` の同じ銘柄と比べる
- Paradex の funding: 30 日の index の差 ÷ 値段 (1 時間ごと と 8 時間ごと の 2 通り) と、表示の率の平均 × 回数
- 年率 = 期間の率の合計 ÷ 日数 × 365
"""
import collections
import json
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research", "Content-Type": "application/json"}
AS = "https://fapi.asterdex.com/fapi/v1/"
EX = "https://api.starknet.extended.exchange/api/v1/"
GV = "https://market-data.grvt.io/full/v1/"
PD = "https://api.prod.paradex.trade/v1/"
BN = "https://fapi.binance.com/fapi/v1/"
DAYS = 30
C = collections.Counter


def get(url, body=None, tries=4):
    for i in range(tries):
        try:
            data = json.dumps(body).encode() if body is not None else None
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 418):
                print(f"  HTTP {e.code}: 制限。60 秒待つ")
                time.sleep(60)
                continue
            print(f"  HTTP {e.code}: {url}")
            return None
        except (urllib.error.URLError, TimeoutError) as e:
            if i == tries - 1:
                print(f"  届かない: {url} ({e})")
                return None
            time.sleep(2)


def utc(t):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t))


def stats(name, pct, days, unit):
    """pct: 1 回ごとの率 (%)。days: 期間の日数。"""
    n, tot = len(pct), sum(pct)
    print(f"  {name}: {n} 回 / {days:.2f} 日, 合計 {tot:+.4f}%, 平均 {tot / n:+.6f}% ({unit}), 年率 {tot / days * 365:+.2f}%, "
          f"最大 {max(pct):+.5f}%, 最小 {min(pct):+.5f}%, マイナス {sum(x < 0 for x in pct) / n * 100:.1f}%")


def aster():
    print("== Aster ==  取得", utc(time.time()), "UTC")
    ei = get(AS + "exchangeInfo")
    print("rateLimits:", ei["rateLimits"])
    sy = ei["symbols"]
    tr = [s for s in sy if s["status"] == "TRADING"]
    print("銘柄", len(sy), "取引中", len(tr), "建値", dict(C(s["quoteAsset"] for s in tr)), "種類", dict(C(s["contractType"] for s in sy)),
          "status", dict(C(s["status"] for s in sy)))
    print("liquidationFee の分布 (全銘柄):", dict(C(s.get("liquidationFee") for s in sy)),
          " maintMarginPercent:", dict(C(s.get("maintMarginPercent") for s in sy)), " requiredMarginPercent:", dict(C(s.get("requiredMarginPercent") for s in sy)))
    for name in ("BTCUSDT", "ETHUSDT"):
        s = [x for x in sy if x["symbol"] == name][0]
        print(name, {f["filterType"]: {k: v for k, v in f.items() if k != "filterType"} for f in s["filters"]}, s["timeInForce"], s.get("orderTypes"))
    v3 = get("https://fapi.asterdex.com/fapi/v3/exchangeInfo")
    print("v3 exchangeInfo:", "読めた" if v3 and v3.get("symbols") else "読めない", len((v3 or {}).get("symbols") or []))
    fi = get(AS + "fundingInfo")
    print("fundingInfo", len(fi), "間隔:", dict(C(x["fundingIntervalHours"] for x in fi)))
    trs = {s["symbol"] for s in tr}
    print("  うち取引中の銘柄だけ:", dict(C(x["fundingIntervalHours"] for x in fi if x["symbol"] in trs)))
    for x in fi:
        if x["symbol"] in ("BTCUSDT", "ETHUSDT", "BNBUSDT", "ASTERUSDT"):
            print("  ", x)
    print("  金利が 0 の銘柄:", [x["symbol"] for x in fi if float(x["interestRate"]) == 0][:20])
    tk = get(AS + "ticker/24hr")
    print(f"24h quoteVolume: 全 {sum(float(x['quoteVolume']) for x in tk) / 1e6:.0f}M, "
          + ", ".join(f"{s} {float([x for x in tk if x['symbol'] == s][0]['quoteVolume']) / 1e6:.0f}M" for s in ("BTCUSDT", "ETHUSDT")))
    now = int(time.time() * 1000)
    for name in ("BTCUSDT", "ETHUSDT"):
        p = get(AS + f"premiumIndex?symbol={name}")
        oi = get(AS + f"openInterest?symbol={name}")
        bt = get(AS + f"ticker/bookTicker?symbol={name}")
        print(name, "mark", p["markPrice"], "index", p["indexPrice"], "lastFundingRate", p["lastFundingRate"], "OI", oi["openInterest"],
              f"= {float(oi['openInterest']) * float(p['markPrice']) / 1e6:.0f}M", "bid/ask", bt["bidPrice"], bt["askPrice"])
        r = get(AS + f"fundingRate?symbol={name}&startTime={now - DAYS * 86400000}&endTime={now}&limit=1000")
        r.sort(key=lambda x: x["fundingTime"])
        gaps = C(round((b["fundingTime"] - a["fundingTime"]) / 3600000) for a, b in zip(r, r[1:]))
        print(f"  funding {utc(r[0]['fundingTime'] / 1000)} 〜 {utc(r[-1]['fundingTime'] / 1000)}, 間隔 (時間) {dict(gaps)}")
        pct = [float(x["fundingRate"]) * 100 for x in r]
        stats("funding", pct, len(r) * 8 / 24, "1 回 = 8 時間")
        print(f"  +0.01% ちょうどの回: {sum(abs(x - 0.01) < 1e-9 for x in pct) / len(pct) * 100:.1f}%")


def extended():
    print("== Extended ==  取得", utc(time.time()), "UTC")
    mk = get(EX + "info/markets")["data"]
    act = [m for m in mk if m.get("active") and m.get("status") == "ACTIVE"]
    perp = [m for m in act if m["type"] == "PERPETUAL"]
    print("全", len(mk), "type × status:", dict(C((m["type"], m["status"], m.get("active")) for m in mk)))
    print("取引中の先物", len(perp), dict(C((m["isRfq"], m["category"] if m["category"] == "Crypto" else "RWA等") for m in perp)),
          "category:", dict(C(m["category"] for m in perp)))
    print("現物:", [m["name"] for m in act if m["type"] != "PERPETUAL"])
    vol = lambda ms: sum(float(m["marketStats"]["dailyVolume"]) for m in ms)
    oi = lambda ms: sum(float(m["marketStats"]["openInterest"]) for m in ms)
    print(f"24h 出来高: 先物 全 {vol(perp) / 1e6:.1f}M, RFQ {vol([m for m in perp if m['isRfq']]) / 1e6:.2f}M; 建玉 全 {oi(perp) / 1e6:.1f}M")
    print("出来高の上位:", [(m["name"], round(float(m["marketStats"]["dailyVolume"]) / 1e6, 1)) for m in sorted(perp, key=lambda m: -float(m["marketStats"]["dailyVolume"]))[:4]])
    print("最大レバレッジ:", dict(C(m["tradingConfig"]["maxLeverage"] for m in perp)))
    print("hourlyFundingRateCap (板だけ):", dict(C(m["tradingConfig"]["hourlyFundingRateCap"] for m in perp if not m["isRfq"])))
    now = int(time.time() * 1000)
    for name in ("BTC-USD", "ETH-USD"):
        m = [x for x in mk if x["name"] == name][0]
        tc, st = dict(m["tradingConfig"]), m["marketStats"]
        rf = tc.pop("riskFactorConfig")
        print(name, tc)
        print("  riskFactor:", [(x["upperBound"], x["riskFactor"]) for x in rf[:4]])
        print("  stats:", {k: st[k] for k in ("dailyVolume", "markPrice", "indexPrice", "bidPrice", "askPrice", "fundingRate", "openInterest", "openInterestBase")})
        rows, cur = [], None
        while True:
            u = EX + f"info/{name}/funding?startTime={now - DAYS * 86400000}&endTime={now}&limit=1000" + (f"&cursor={cur}" if cur else "")
            d = get(u)
            rows += d.get("data") or []
            cur = (d.get("pagination") or {}).get("cursor")
            if not cur or not d.get("data") or len(rows) >= DAYS * 24:
                break
        rows = sorted({x["T"]: x for x in rows}.values(), key=lambda x: x["T"])
        gaps = C(round((b["T"] - a["T"]) / 60000) for a, b in zip(rows, rows[1:]))
        print(f"  funding {utc(rows[0]['T'] / 1000)} 〜 {utc(rows[-1]['T'] / 1000)}, 間隔 (分) {dict(gaps)}")
        pct = [float(x["f"]) * 100 for x in rows]
        stats("funding", pct, len(rows) / 24, "1 時間")
        print(f"  0.0013% の回: {sum(abs(x - 0.0013) < 1e-9 for x in pct) / len(pct) * 100:.1f}%")


def grvt():
    print("== GRVT ==  取得", utc(time.time()), "UTC")
    ins = get(GV + "all_instruments", {"is_active": True})["result"]
    print("銘柄 (active):", len(ins), dict(C((x["kind"], x.get("asset_class"), x["quote"]) for x in ins)))
    print("funding の間隔:", dict(C(x.get("funding_interval_hours") for x in ins)), " min_notional:", dict(C(x.get("min_notional") for x in ins)))
    print("  min_notional が 5 でない銘柄:", [(x["instrument"], x["min_notional"]) for x in ins if float(x["min_notional"]) != 5])
    # 上限の単位: Binance の同じ銘柄の上限 (小数) と比べる。GRVT が % なら、ちょうど 100 倍になるはず
    bn = {x["symbol"]: x for x in (get(BN + "fundingInfo") or [])}
    ratio, same_iv, n = C(), 0, 0
    for x in ins:
        b = bn.get(x["base"] + "USDT")
        if b and x.get("asset_class") == "CRYPTO":
            n += 1
            ratio[round(float(x["adjusted_funding_rate_cap"]) / float(b["adjustedFundingRateCap"]), 2)] += 1
            same_iv += x["funding_interval_hours"] == b["fundingIntervalHours"]
    print(f"Binance の fundingInfo にある暗号資産 {n} 銘柄: 上限の比 (GRVT ÷ Binance) {dict(ratio)}, 間隔が同じ {same_iv}")
    for sym in ("BTC_USDT_Perp", "ETH_USDT_Perp"):
        i = get(GV + "instrument", {"instrument": sym})["result"]
        t = get(GV + "ticker", {"instrument": sym})["result"]
        print(sym, {k: i.get(k) for k in ("tick_size", "min_size", "min_notional", "max_position_size", "base_decimals", "funding_interval_hours",
                                         "adjusted_funding_rate_cap", "adjusted_funding_rate_floor", "venues")})
        mark = float(t["mark_price"])
        print(f"  ticker: mark {mark:.1f}, bid/ask {t['best_bid_price']}/{t['best_ask_price']}, buy_q {float(t['buy_volume_24h_q']) / 1e6:.1f}M + sell_q "
              f"{float(t['sell_volume_24h_q']) / 1e6:.1f}M, OI {t['open_interest']} = {float(t['open_interest']) * mark / 1e6:.0f}M, funding_rate {t['funding_rate']}, "
              f"funding_rate_8h_curr {t.get('funding_rate_8h_curr')}")
        m = get(GV + "margin_rules", {"instrument": sym})
        m = m.get("result", m)
        print("  証拠金の段:", [(b["notional_cap"], b["initial_margin_rate"], b["maintenance_margin_rate"]) for b in m["risk_brackets"][:4]], "段の数", len(m["risk_brackets"]))
        # 出来高は片側か両側か: 約定の一覧を 24 時間ぶん足す
        now = int(time.time())
        trades, cur = [], None
        while True:
            b = {"instrument": sym, "limit": 1000, "start_time": str((now - 86400) * 10**9), "end_time": str(now * 10**9)}
            if cur:
                b["cursor"] = cur
            r = get(GV + "trade_history", b)
            trades += r["result"]
            cur = r.get("next")
            if not cur or not r["result"]:
                break
            time.sleep(0.15)
        tot = sum(float(x["size"]) for x in trades)
        buy = sum(float(x["size"]) for x in trades if x["is_taker_buyer"])
        k = get(GV + "kline", {"instrument": sym, "interval": "CI_1_H", "type": "TRADE", "limit": 24})["result"]
        print(f"  約定の一覧 24h: {len(trades)} 件 (trade_id の重複 {len(trades) - len({x['trade_id'] for x in trades})}), 数量の合計 {tot:.1f} "
              f"(taker 買い {buy:.1f} / 売り {tot - buy:.1f}); ticker buy_b {t['buy_volume_24h_b']} + sell_b {t['sell_volume_24h_b']}; "
              f"1 時間足 24 本 {sum(float(x['volume_b']) for x in k):.1f}")
        r = get(GV + "funding", {"instrument": sym, "limit": 1000, "start_time": str((now - DAYS * 86400) * 10**9), "end_time": str(now * 10**9)})["result"]
        r.sort(key=lambda x: int(x["funding_time"]))
        print(f"  funding {utc(int(r[0]['funding_time']) / 1e9)} 〜 {utc(int(r[-1]['funding_time']) / 1e9)}, 間隔 {dict(C(x['funding_interval_hours'] for x in r))}")
        stats("funding (% と読む)", [float(x["funding_rate"]) for x in r], sum(x["funding_interval_hours"] for x in r) / 24, "1 回")
        time.sleep(0.3)


def paradex():
    print("== Paradex ==  取得", utc(time.time()), "UTC")
    mk = get(PD + "markets")["results"]
    perps = [x for x in mk if x["asset_kind"] == "PERP"]
    print("銘柄:", len(mk), dict(C(x["asset_kind"] for x in mk)))
    print("perp の (funding_multiplier, max_funding_rate):", dict(C((x.get("funding_multiplier"), x.get("max_funding_rate")) for x in perps)))
    for cap in ("0.02", "0.1", "0.01"):
        print(f"  max_funding_rate {cap}:", [x["symbol"].replace("-USD-PERP", "") for x in perps if x.get("max_funding_rate") == cap][:40])
    for kind in ("interactive_fee", "api_fee", "rpi_fee"):
        print(f"perp の {kind} (maker, taker):", dict(C((x["fee_config"][kind]["maker_fee"]["fee"], x["fee_config"][kind]["taker_fee"]["fee"])
                                                      for x in perps if x.get("fee_config") and kind in x["fee_config"])))
    print("perp の fee_provision_rate:", dict(C(x.get("fee_provision_rate") for x in perps)), " max_open_orders:", dict(C(x.get("max_open_orders") for x in perps)),
          " funding_period_hours:", dict(C(x.get("funding_period_hours") for x in perps)))
    opt = [x for x in mk if "OPTION" in x["asset_kind"]]
    print("オプションの api_fee:", dict(C((x["fee_config"]["api_fee"]["maker_fee"]["fee"], x["fee_config"]["api_fee"]["taker_fee"]["fee"]) for x in opt if x.get("fee_config"))))
    sm = get(PD + "markets/summary?market=ALL")["results"]
    pv = sorted(((float(x.get("volume_24h") or 0), x["symbol"]) for x in sm if x["symbol"].endswith("-PERP")), reverse=True)
    print(f"perp の 24h 出来高の合計 {sum(v for v, _ in pv) / 1e6:.2f}M, 上位:", [(s, round(v)) for v, s in pv[:5]])
    cfg = get(PD + "system/config")
    print("system/config:", {k: cfg.get(k) for k in ("liquidation_fee", "partial_liquidation_buffer", "partial_liquidation_share_increment")})
    print("保険基金:", get(PD + "insurance"))
    for sym in ("BTC-USD-PERP", "ETH-USD-PERP"):
        m = [x for x in mk if x["symbol"] == sym][0]
        s = [x for x in sm if x["symbol"] == sym][0]
        print(sym, {k: m.get(k) for k in ("price_tick_size", "order_size_increment", "min_notional", "max_order_size", "position_limit", "max_open_orders",
                                         "price_bands_width", "max_funding_rate", "interest_rate", "clamp_rate", "delta1_cross_margin_params", "fee_config")})
        mark = float(s["mark_price"])
        print(f"  summary: mark {mark:.1f}, bid/ask {s['bid']}/{s['ask']} ({(float(s['ask']) - float(s['bid'])) / mark * 1e4:.1f} bp), 24h {float(s['volume_24h']) / 1e3:.0f}K, "
              f"OI {s['open_interest']} = {float(s['open_interest']) * mark / 1e6:.2f}M, funding_rate {s['funding_rate']}")
        # 最新の約定の一覧 (公開): 約定 1 件が 1 行か
        tr = get(PD + f"trades?market={sym}&page_size=100")["results"]
        print(f"  公開の約定 100 件: id の重複 {len(tr) - len({x['id'] for x in tr})}, side {dict(C(x['side'] for x in tr))}")
        now = int(time.time()) // 3600 * 3600
        ts = list(range(now - DAYS * 86400, now + 1, 3600))
        idx, px, r8 = {}, {}, {}
        for t in ts:
            d = get(PD + f"funding/data?market={sym}&page_size=1&end_at={t * 1000}")["results"]
            if d:
                idx[t] = float(d[0]["funding_index"])
                r8[t] = float(d[0]["funding_rate"]) * 100
                # funding_premium = funding_rate × 値段 なので、値段 = premium ÷ rate (率が 0 に近いときは使わない)
                if abs(float(d[0]["funding_rate"])) > 1e-7:
                    px[t] = float(d[0]["funding_premium"]) / float(d[0]["funding_rate"])
            time.sleep(0.05)
        ks = sorted(idx)
        last = None
        for t in ks:          # 値段が取れなかった時刻は、前の値を使う
            last = px.get(t, last)
            px[t] = last
        print(f"  funding {utc(ks[0])} 〜 {utc(ks[-1])} UTC, 標本 {len(ks)}; 値段 (premium ÷ rate) の最初と最後 {px[ks[0]]:.0f} / {px[ks[-1]]:.0f}")
        for step, label in ((1, "1 時間ごと"), (8, "8 時間ごと")):
            sub = ks[::step]
            pct = [(idx[b] - idx[a]) / px[a] * 100 for a, b in zip(sub, sub[1:]) if px[a]]
            stats(f"index の差 ÷ 値段 ({label})", pct, (sub[-1] - sub[0]) / 86400, label)
        v = [r8[t] for t in ks]
        print(f"  表示の 8 時間率 (標本 {len(v)}): 平均 {sum(v) / len(v):+.5f}% → 30 日の合計の見込み {sum(v) / len(v) * DAYS * 3:+.4f}%, 最大 {max(v):+.5f}%, 最小 {min(v):+.5f}%")


def paradex_book():
    """Paradex の板: RPI (個人の注文とだけ当たる指値) を除いた板と、込みの板で、最良気配の幅がどれだけ違うか。"""
    import statistics
    print("== Paradex の板 (RPI なし / 込み) ==  取得", utc(time.time()), "UTC")
    for m in ("BTC-USD-PERP", "ETH-USD-PERP"):
        a, b, c = [], [], []
        for _ in range(12):
            x, y = get(PD + f"bbo/{m}"), get(PD + f"bbo/{m}/interactive")
            s = get(PD + f"markets/summary?market={m}")["results"][0]
            mid = (float(y["bid"]) + float(y["ask"])) / 2
            for out, q in ((a, x), (b, y), (c, s)):
                out.append((float(q["ask"]) - float(q["bid"])) / mid * 1e4)
            time.sleep(2)
        print(f"{m} 幅 (bp) の中央値, 12 回: bbo (RPI なし) {statistics.median(a):.1f} (最小 {min(a):.1f} / 最大 {max(a):.1f}), "
              f"bbo/interactive (RPI 込み) {statistics.median(b):.1f}, markets/summary {statistics.median(c):.1f}")
        for label, path in (("RPI なし", f"orderbook/{m}?depth=50"), ("RPI 込み", f"orderbook/{m}/interactive?depth=50")):
            o = get(PD + path)
            print(f"   板 50 段 ({label}): 買い {sum(float(p) * float(q) for p, q in o['bids']):,.0f} ドル / 売り {sum(float(p) * float(q) for p, q in o['asks']):,.0f} ドル")


def grvt_unit():
    """GRVT の ticker の funding_rate の単位: 1 時間ごとの銘柄で、ticker の値と履歴 (% と確かめた) の桁を並べる。"""
    print("== GRVT ticker の funding_rate ==  取得", utc(time.time()), "UTC")
    for x in get(GV + "all_instruments", {"is_active": True})["result"]:
        if x["funding_interval_hours"] == 1:
            t = get(GV + "ticker", {"instrument": x["instrument"]})["result"]
            h = get(GV + "funding", {"instrument": x["instrument"], "limit": 3})["result"]
            print(x["instrument"], "上限", x["adjusted_funding_rate_cap"], "ticker", t.get("funding_rate"),
                  "履歴:", [(utc(int(y["funding_time"]) / 1e9)[11:], y["funding_rate"]) for y in h])


def aster_index():
    """Aster の指数価格: 中央値なら取引所の値段そのもの (小数 2 桁など) になるはず。分母の小さい分数なら加重平均。"""
    from fractions import Fraction
    print("== Aster の indexPrice ==  取得", utc(time.time()), "UTC")
    d = {x["symbol"]: x for x in get(AS + "premiumIndex")}
    for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"):
        v = d[s]["indexPrice"]
        best = min((abs(float(Fraction(v).limit_denominator(n)) - float(v)), Fraction(v).limit_denominator(n).denominator) for n in (100, 1000, 5000))
        print(f"  {s} {v}  近い分数の分母 {best[1]} (ずれ {best[0]:.1e})")


if __name__ == "__main__":
    funcs = {"aster": aster, "extended": extended, "grvt": grvt, "paradex": paradex,
             "paradex_book": paradex_book, "grvt_unit": grvt_unit, "aster_index": aster_index}
    for name in sys.argv[1:] or ["aster", "extended", "grvt", "paradex"]:
        funcs[name]()
