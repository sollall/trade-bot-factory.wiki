"""Aster・Extended の取引所ページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

python3 -I scripts/pages_aster_extended.py            # 両方
python3 -I scripts/pages_aster_extended.py aster      # Aster だけ
python3 -I scripts/pages_aster_extended.py extended   # Extended だけ

取るもの (BTC と ETH の実値):
- Aster (https://fapi.asterdex.com、Binance 先物と同じ形の API)
  - `GET /fapi/v1/exchangeInfo`: レート制限 (`rateLimits`)、銘柄の数、刻み・最小数量・最小金額 (`filters`)
  - `GET /fapi/v1/premiumIndex`: マーク価格、指数価格、いまの funding rate
  - `GET /fapi/v1/fundingInfo`: funding の間隔と上限・下限 (あれば)
  - `GET /fapi/v1/fundingRate`: funding の実績 (直近 30 日)
  - `GET /fapi/v1/ticker/24hr`: 24 時間の出来高
  - 応答ヘッダの `X-MBX-USED-WEIGHT-*` (1 回の重み)
- Extended (https://api.starknet.extended.exchange/api/v1)
  - `GET /info/markets`: 銘柄の数と種類、刻み・最小数量・上限 (`tradingConfig`)、出来高・建玉・funding (`marketStats`)
  - `GET /info/{market}/funding`: funding の実績 (直近 30 日、1 時間ごと)

年率 = 期間の率の合計 ÷ 日数 × 365 (pages7.py と同じ)。
"""
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "research"}
AS = "https://fapi.asterdex.com/fapi/v1/"
EX = "https://api.starknet.extended.exchange/api/v1/"
DAYS = 30


def get(url, tries=4, headers=False):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                body = json.load(r)
                return (body, dict(r.headers)) if headers else body
        except urllib.error.HTTPError as e:
            if e.code in (429, 418):
                print(f"  HTTP {e.code}: 制限に当たった。60 秒待つ")
                time.sleep(60)
                continue
            print(f"  HTTP {e.code}: {url}")
            return (None, {}) if headers else None
        except (urllib.error.URLError, TimeoutError) as e:
            if i == tries - 1:
                print(f"  届かない: {url} ({e})")
                return (None, {}) if headers else None
            time.sleep(2)
    return (None, {}) if headers else None


def iso(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def summary(rates, times, label):
    """rates: 1 回ごとの率 (小数)。times: ミリ秒。"""
    if not rates:
        print(f"  {label}: 実績なし")
        return
    n = len(rates)
    days = (max(times) - min(times)) / 86400000 or 1
    gaps = sorted((b - a) / 3600000 for a, b in zip(sorted(times), sorted(times)[1:]))
    gap = gaps[len(gaps) // 2] if gaps else float("nan")
    tot = sum(rates)
    neg = sum(1 for r in rates if r < 0)
    print(f"  {label}: {n} 回、{iso(min(times))} 〜 {iso(max(times))} UTC ({days:.1f} 日)、間隔の中央値 {gap:.2f} 時間")
    print(f"    平均 {tot / n * 100:+.5f}% / 回、最大 {max(rates) * 100:+.5f}%、最小 {min(rates) * 100:+.5f}%、"
          f"マイナス {neg / n * 100:.1f}%、年率 {tot / days * 365 * 100:+.2f}%")
    top = {}
    for r in rates:
        top[r] = top.get(r, 0) + 1
    r0, c0 = max(top.items(), key=lambda kv: kv[1])
    print(f"    いちばん多い値 {r0 * 100:+.5f}% ({c0 / n * 100:.1f}%)")


def aster():
    print("=== Aster ===", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    info, hdr = get(AS + "exchangeInfo", headers=True)
    if not info:
        return
    print("  応答ヘッダ:", {k: v for k, v in hdr.items() if k.lower().startswith("x-mbx")})
    print("  rateLimits:", json.dumps(info.get("rateLimits")))
    syms = info["symbols"]
    st, quote, typ = {}, {}, {}
    for s in syms:
        st[s.get("status")] = st.get(s.get("status"), 0) + 1
        if s.get("status") == "TRADING":
            quote[s.get("quoteAsset")] = quote.get(s.get("quoteAsset"), 0) + 1
            typ[s.get("contractType")] = typ.get(s.get("contractType"), 0) + 1
    print(f"  銘柄 {len(syms)} 件、状態 {st}、取引中の建値 {quote}、種類 {typ}")
    for name in ("BTCUSDT", "ETHUSDT"):
        s = next((x for x in syms if x["symbol"] == name), None)
        if not s:
            print(f"  {name}: 無い")
            continue
        keep = {k: s.get(k) for k in ("status", "contractType", "marginAsset", "pricePrecision", "quantityPrecision",
                                      "maintMarginPercent", "requiredMarginPercent", "liquidationFee",
                                      "marketTakeBound", "triggerProtect", "orderTypes", "timeInForce")}
        print(f"  {name}: {json.dumps(keep)}")
        for f in s.get("filters", []):
            print(f"    {json.dumps(f)}")
    prem = get(AS + "premiumIndex") or []
    print(f"  premiumIndex: {len(prem)} 件")
    for p in prem:
        if p.get("symbol") in ("BTCUSDT", "ETHUSDT"):
            print(f"    {json.dumps(p)}")
    fi = get(AS + "fundingInfo")
    if isinstance(fi, list):
        iv = {}
        for x in fi:
            iv[x.get("fundingIntervalHours")] = iv.get(x.get("fundingIntervalHours"), 0) + 1
        print(f"  fundingInfo: {len(fi)} 件、間隔 (時間) ごとの数 {iv}")
        for x in fi:
            if x.get("symbol") in ("BTCUSDT", "ETHUSDT", "ASTERUSDT", "BNBUSDT"):
                print(f"    {json.dumps(x)}")
    else:
        print("  fundingInfo: 取れない", fi)
    tk = get(AS + "ticker/24hr") or []
    tot = sum(float(x.get("quoteVolume") or 0) for x in tk)
    print(f"  24 時間の出来高 (全 {len(tk)} 銘柄の quoteVolume の合計): {tot / 1e9:.2f} 十億")
    for x in sorted(tk, key=lambda x: -float(x.get("quoteVolume") or 0))[:8]:
        print(f"    {x['symbol']}: {float(x['quoteVolume']) / 1e6:.1f} 百万、終値 {x.get('lastPrice')}、24h {x.get('priceChangePercent')}%")
    end = int(time.time() * 1000)
    start = end - DAYS * 86400000
    for name in ("BTCUSDT", "ETHUSDT"):
        rows = get(AS + f"fundingRate?symbol={name}&startTime={start}&endTime={end}&limit=1000") or []
        summary([float(r["fundingRate"]) for r in rows], [int(r["fundingTime"]) for r in rows], f"{name} funding")
        oi = get(AS + f"openInterest?symbol={name}")
        print(f"    openInterest: {json.dumps(oi)}")
        bk = get(AS + f"ticker/bookTicker?symbol={name}")
        if bk:
            b, a = float(bk["bidPrice"]), float(bk["askPrice"])
            print(f"    最良気配 {b} / {a} (幅 {(a - b) / ((a + b) / 2) * 1e4:.2f} bp)")


def extended():
    print("=== Extended ===", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    res = get(EX + "info/markets")
    if not res:
        return
    ms = res["data"]
    cnt, act = {}, {}
    for m in ms:
        key = (m.get("type"), m.get("category"), m.get("status"))
        cnt[key] = cnt.get(key, 0) + 1
    print(f"  銘柄 {len(ms)} 件")
    for k, v in sorted(cnt.items(), key=lambda kv: str(kv[0])):
        print(f"    {k}: {v}")
    extra = sorted({k for m in ms for k in m if k not in ("marketStats", "tradingConfig", "l2Config")})
    print("  銘柄の項目:", extra)
    perps = [m for m in ms if m.get("type", "PERPETUAL") == "PERPETUAL" and m.get("status") == "ACTIVE"]
    vol = sum(float(m["marketStats"].get("dailyVolume") or 0) for m in perps)
    oi = sum(float(m["marketStats"].get("openInterest") or 0) for m in perps)
    print(f"  取引中の perp {len(perps)} 件、24 時間の出来高の合計 {vol / 1e6:.1f} 百万ドル、建玉の合計 {oi / 1e6:.1f} 百万ドル")
    lev = {}
    for m in perps:
        lev[m["tradingConfig"].get("maxLeverage")] = lev.get(m["tradingConfig"].get("maxLeverage"), 0) + 1
    print(f"  最大レバレッジごとの数: {dict(sorted(lev.items(), key=lambda kv: -float(kv[0] or 0)))}")
    for m in sorted(perps, key=lambda m: -float(m["marketStats"].get("dailyVolume") or 0))[:8]:
        s = m["marketStats"]
        flags = {k: m.get(k) for k in m if "rfq" in k.lower() or "prime" in k.lower()}
        print(f"    {m['name']}: 出来高 {float(s['dailyVolume']) / 1e6:.1f} 百万、建玉 {float(s.get('openInterest') or 0) / 1e6:.1f} 百万 {flags}")
    end = int(time.time() * 1000)
    start = end - DAYS * 86400000
    for name in ("BTC-USD", "ETH-USD"):
        m = next((x for x in ms if x["name"] == name), None)
        if not m:
            print(f"  {name}: 無い")
            continue
        top = {k: v for k, v in m.items() if k not in ("marketStats", "tradingConfig", "l2Config")}
        print(f"  {name}: {json.dumps(top)}")
        print(f"    tradingConfig: {json.dumps(m['tradingConfig'])}")
        s = dict(m["marketStats"])
        s.pop("deleverageLevels", None)
        print(f"    marketStats: {json.dumps(s)}")
        b, a = float(s.get("bidPrice") or 0), float(s.get("askPrice") or 0)
        if a and b:
            print(f"    最良気配 {b} / {a} (幅 {(a - b) / ((a + b) / 2) * 1e4:.2f} bp。REST の値は数秒古いことがある)")
        rows, cursor = [], None
        for _ in range(5):
            q = {"startTime": start, "endTime": end, "limit": 1000}
            if cursor:
                q["cursor"] = cursor
            r = get(EX + f"info/{name}/funding?" + urllib.parse.urlencode(q))
            if not r or not r.get("data"):
                break
            rows += r["data"]
            cursor = (r.get("pagination") or {}).get("cursor")
            if len(r["data"]) < 1000 or not cursor:
                break
        seen = {}
        for x in rows:
            seen[int(x["T"])] = float(x["f"])
        summary(list(seen.values()), list(seen.keys()), f"{name} funding (1 時間ごと)")


if __name__ == "__main__":
    which = [a.lower() for a in sys.argv[1:]] or ["aster", "extended"]
    if "aster" in which:
        aster()
    if "extended" in which:
        extended()
