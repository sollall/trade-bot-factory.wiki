"""[[Polymarket]] と [[Coincheck]] のページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ、読み取りだけ)。

測るもの:
- Polymarket: gamma API で 24 時間の出来高が大きい市場を上から N 件。刻み (orderPriceMinTickSize)・
  最小数量 (orderMinSize)・手数料の決まり (feeSchedule)・negRisk・UMA の保証金と報酬・決着の情報源。
  clob API の /book で各市場の 1 つ目の結果の板 (最良気配、幅、仲値 ±2 セントの中の厚さ)、
  /fee-rate と /tick-size で clob 側の値。gamma の全体の集計 (未決着の市場の数、刻みと最小数量の分布)。
- Coincheck: exchange_status (板で売買できる銘柄と状態)、BTC/JPY・ETH/JPY の ticker・板・直近の約定。
  約定の履歴から、実際に付いた数量の最小値と価格の刻み (観測値) を見る。

python3 -I scripts/pages_polymarket_coincheck.py            # 両方
python3 -I scripts/pages_polymarket_coincheck.py polymarket  # 片方だけ
python3 -I scripts/pages_polymarket_coincheck.py coincheck
"""
import collections
import datetime
import json
import sys
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research"}
JST = datetime.timezone(datetime.timedelta(hours=9))
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
CC = "https://coincheck.com"


def get(url, headers=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read())
        return (body, dict(r.headers)) if headers else body


def safe(name, fn, *a):
    try:
        return fn(*a)
    except urllib.error.HTTPError as e:
        print(f"[{name}] HTTP {e.code}: {e.read()[:200]!r}")
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] 取得失敗: {e}")
    return None


def now():
    t = datetime.datetime.now(datetime.timezone.utc)
    return f"{t:%Y-%m-%d %H:%M:%S} UTC / {t.astimezone(JST):%Y-%m-%d %H:%M:%S} JST"


# ---- Polymarket ----

def pm_book(token):
    b = get(f"{CLOB}/book?token_id={token}")
    bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids", [])), reverse=True)
    asks = sorted((float(x["price"]), float(x["size"])) for x in b.get("asks", []))
    out = {"min_order_size": b.get("min_order_size"), "tick_size": b.get("tick_size"),
           "neg_risk": b.get("neg_risk"), "n": (len(bids), len(asks))}
    if bids and asks:
        bb, ba = bids[0][0], asks[0][0]
        mid = (bb + ba) / 2
        out.update(bid=bb, ask=ba, mid=mid,
                   bid_usd=sum(p * q for p, q in bids if p >= mid - 0.02),
                   ask_usd=sum(p * q for p, q in asks if p <= mid + 0.02),
                   bid_top=bids[0][1], ask_top=asks[0][1])
    return out


def pm_top(n):
    ms = get(f"{GAMMA}/markets?order=volume24hr&ascending=false&closed=false&active=true&limit={n}")
    print(f"\n[Polymarket] 24 時間の出来高が大きい市場 上位 {len(ms)} 件 (gamma /markets)")
    for m in ms:
        toks = json.loads(m.get("clobTokenIds") or "[]")
        names = json.loads(m.get("outcomes") or "[]")
        print(f"- {m['question'][:70]}")
        print(f"    slug={m.get('slug')}  終了={m.get('endDate')}  negRisk={m.get('negRisk')}"
              f"  restricted={m.get('restricted')}  acceptingOrders={m.get('acceptingOrders')}")
        print(f"    24h 出来高 {float(m.get('volume24hr') or 0):,.0f} ドル / 累計 {float(m.get('volumeNum') or 0):,.0f}"
              f" / liquidity {float(m.get('liquidityNum') or 0):,.0f}")
        print(f"    gamma: 刻み {m.get('orderPriceMinTickSize')}  最小数量 {m.get('orderMinSize')}"
              f"  feesEnabled={m.get('feesEnabled')}  feeSchedule={m.get('feeSchedule')}"
              f"  feeType={m.get('feeType')}  makerBaseFee={m.get('makerBaseFee')}  takerBaseFee={m.get('takerBaseFee')}")
        print(f"    決着: resolutionSource={m.get('resolutionSource')!r}  umaBond={m.get('umaBond')}"
              f"  umaReward={m.get('umaReward')}  customLiveness={m.get('customLiveness')}"
              f"  umaResolutionStatuses={m.get('umaResolutionStatuses')}  resolvedBy={m.get('resolvedBy')}")
        print(f"    報酬: rewardsMinSize={m.get('rewardsMinSize')}  rewardsMaxSpread={m.get('rewardsMaxSpread')}"
              f"  holdingRewardsEnabled={m.get('holdingRewardsEnabled')}  secondsDelay={m.get('secondsDelay')}")
        if toks:
            b = safe("book", pm_book, toks[0])
            if b and "mid" in b:
                print(f"    clob /book ({names[0] if names else '?'}): bid {b['bid']} / ask {b['ask']}"
                      f"  幅 {(b['ask'] - b['bid']) * 100:.1f} セント"
                      f"  最良の数量 {b['bid_top']:,.0f} / {b['ask_top']:,.0f} 枚"
                      f"  仲値 ±2 セントの中 買い {b['bid_usd']:,.0f} / 売り {b['ask_usd']:,.0f} ドル"
                      f"  段数 {b['n']}")
            if b:
                print(f"    clob /book: min_order_size={b['min_order_size']}  tick_size={b['tick_size']}"
                      f"  neg_risk={b['neg_risk']}")
            for path in ("fee-rate", "tick-size"):
                r = safe(path, get, f"{CLOB}/{path}?token_id={toks[0]}")
                if r is not None:
                    print(f"    clob /{path}: {r}")
        time.sleep(0.3)


def pm_census(pages):
    """未決着の市場を出来高の大きい順に pages×100 件まで見て、刻み・最小数量・手数料の分布を数える。

    gamma の /markets は limit を大きくしても 1 回 100 件までしか返さなかった (2026-12-14)。
    """
    tick, size, fee, neg, ftype = (collections.Counter() for _ in range(5))
    fvol = collections.Counter()
    n = vol = 0
    for i in range(pages):
        try:
            ms = get(f"{GAMMA}/markets?order=volume24hr&ascending=false&closed=false&active=true"
                     f"&limit=100&offset={i * 100}")
        except urllib.error.HTTPError as e:  # offset が深すぎると 422 (keyset を使えと返る)
            print(f"  (offset {i * 100} で HTTP {e.code}: {e.read()[:120]!r} → ここまでで集計)")
            break
        if not ms:
            break
        for m in ms:
            n += 1
            vol += float(m.get("volume24hr") or 0)
            tick[m.get("orderPriceMinTickSize")] += 1
            size[m.get("orderMinSize")] += 1
            fs = m.get("feeSchedule")
            key = (f"{m.get('feeType')}: " + json.dumps(fs, sort_keys=True)) if fs \
                else f"なし (feesEnabled={m.get('feesEnabled')}, feeType={m.get('feeType')})"
            fee[key] += 1
            fvol[key] += float(m.get("volume24hr") or 0)
            neg[m.get("negRisk")] += 1
        if len(ms) < 100:
            break
        time.sleep(0.2)
    print(f"\n[Polymarket] 未決着の市場 {n} 件を集計 (出来高の大きい順に最大 {pages * 100} 件)。24h 出来高の合計 {vol:,.0f} ドル")
    print(f"  刻み: {dict(tick)}")
    print(f"  最小数量: {dict(size)}")
    print(f"  negRisk: {dict(neg)}")
    print("  feeSchedule:")
    for k, v in fee.most_common():
        print(f"    {v:5d} 件  24h {fvol[k]:>13,.0f} ドル  {k}")


def pm_misc():
    r = safe("clob /time", get, f"{CLOB}/time")
    print(f"\n[Polymarket] clob /time: {r}")
    r = safe("geoblock", get, "https://polymarket.com/api/geoblock")
    if r:
        r.pop("ip", None)  # 実行元の IP は出さない
    print(f"[Polymarket] polymarket.com/api/geoblock (この実行元の IP の判定): {r}")


def polymarket():
    safe("pm_top", pm_top, 12)
    safe("pm_census", pm_census, 30)
    pm_misc()


# ---- Coincheck ----

def decimals(s):
    s = str(s)
    return len(s.split(".")[1].rstrip("0")) if "." in s else 0


def cc_pair(pair):
    tk, hd = get(f"{CC}/api/ticker?pair={pair}", headers=True)
    rl = {k: v for k, v in hd.items() if "rate" in k.lower() or "retry" in k.lower()}
    ob = get(f"{CC}/api/order_books?pair={pair}")
    bids = [(float(p), float(q)) for p, q in ob["bids"]]
    asks = [(float(p), float(q)) for p, q in ob["asks"]]
    bb, ba = bids[0][0], asks[0][0]
    mid = (bb + ba) / 2
    print(f"\n[Coincheck] {pair}  ticker: {tk}")
    print(f"  応答ヘッダーのうちレート制限らしいもの: {rl or '無し'}")
    print(f"  板: bid {bb:,.1f} / ask {ba:,.1f}  幅 {ba - bb:,.1f} 円 ({(ba - bb) / mid * 1e4:.2f} bps)"
          f"  段数 買い {len(bids)} / 売り {len(asks)}"
          f"  いちばん遠い段 {(bids[-1][0] / mid - 1) * 100:+.2f}% / {(asks[-1][0] / mid - 1) * 100:+.2f}%")
    for w in (0.001, 0.005):
        bq = sum(q for p, q in bids if p >= mid * (1 - w))
        aq = sum(q for p, q in asks if p <= mid * (1 + w))
        print(f"  仲値 ±{w * 100:.1f}% の中: 買い {bq:.4f} ({bq * mid / 1e4:,.0f} 万円) / 売り {aq:.4f} ({aq * mid / 1e4:,.0f} 万円)")
    print(f"  24h 出来高 {float(tk['volume']):,.4f} (約 {float(tk['volume']) * mid / 1e8:,.2f} 億円)")
    # 板に載っている価格・数量の文字列から、刻みを観測する
    pd = collections.Counter(decimals(p) for p, _ in ob["bids"] + ob["asks"])
    qd = collections.Counter(decimals(q) for _, q in ob["bids"] + ob["asks"])
    print(f"  板の価格の小数の桁の分布 {dict(pd)}、数量の小数の桁の分布 {dict(qd)}")
    print(f"  板に載っている最小の数量 {min(q for _, q in bids + asks)}")
    tr = get(f"{CC}/api/trades?pair={pair}&limit=100")
    rows = tr.get("data", [])
    if rows:
        am = [float(x["amount"]) for x in rows]
        print(f"  直近の約定 {len(rows)} 件 ({rows[-1]['created_at']} 〜 {rows[0]['created_at']}):"
              f" 数量の最小 {min(am)} / 中央 {sorted(am)[len(am) // 2]} / 最大 {max(am)}、"
              f"価格の小数の桁 {dict(collections.Counter(decimals(x['rate']) for x in rows))}、"
              f"数量の小数の桁 {dict(collections.Counter(decimals(x['amount']) for x in rows))}")
        print(f"  pagination: {tr.get('pagination')}")
    r = safe("rate", get, f"{CC}/api/rate/{pair}")
    print(f"  /api/rate/{pair} (販売所の基準の値): {r}")
    for side in ("buy", "sell"):
        r = safe("exchange/orders/rate", get, f"{CC}/api/exchange/orders/rate?order_type={side}&pair={pair}&amount=0.1")
        print(f"  /api/exchange/orders/rate {side} 0.1: {r}")


def coincheck():
    st = get(f"{CC}/api/exchange_status")["exchange_status"]
    av = [x["pair"] for x in st if x["status"] == "available"]
    print(f"\n[Coincheck] exchange_status: {len(st)} 件 (available {len(av)}): {', '.join(av)}")
    print(f"  available 以外: {[(x['pair'], x['status'], x['availability']) for x in st if x['status'] != 'available']}")
    for pair in ("btc_jpy", "eth_jpy"):
        safe(pair, cc_pair, pair)
        time.sleep(0.5)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    print("取得:", now())
    if which in ("both", "polymarket"):
        polymarket()
    if which in ("both", "coincheck"):
        safe("coincheck", coincheck)


if __name__ == "__main__":
    main()
