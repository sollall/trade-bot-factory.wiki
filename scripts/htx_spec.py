"""HTX (旧 Huobi) の公開 API から、現物と USDT 無期限の仕様と funding を読む。

標準ライブラリだけ・鍵不要・読み取りだけ。
使い方: python3 -I scripts/htx_spec.py
"""

import collections
import json
import statistics
import time
import urllib.request

SPOT = "https://api.huobi.pro"
SWAP = "https://api.hbdm.com"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ts(ms):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(int(ms) / 1000))


def spot():
    sym = get(f"{SPOT}/v1/settings/common/market-symbols")["data"]
    print("現物 全ペア", len(sym), collections.Counter(s["state"] for s in sym))
    on = [s for s in sym if s["state"] == "online"]
    print("online の建て通貨", collections.Counter(s["qc"] for s in on).most_common(8))
    print("online の tags", collections.Counter(
        t for s in on for t in (s.get("tags") or "").split(",") if t).most_common(12))
    btc = next(s for s in sym if s["symbol"] == "btcusdt")
    print("btcusdt", json.dumps(btc))
    onset = {s["symbol"] for s in on if s["qc"] == "usdt"}
    tick = [t for t in get(f"{SPOT}/market/tickers")["data"] if t["symbol"] in onset]
    vol = sum(t["vol"] for t in tick)
    print(f"USDT 建て online {len(tick)} ペア、24h 出来高合計 {vol / 1e6:.0f} 百万 USDT、"
          f"1 万 USDT 未満 {sum(1 for t in tick if t['vol'] < 1e4)}")
    for t in sorted(tick, key=lambda t: -t["vol"])[:10]:
        print("  ", t["symbol"], f"{t['vol'] / 1e6:.1f}M")
    st = [s["symbol"] for s in on if "st" in (s.get("tags") or "").split(",")]
    print("ST の印", len(st), st[:15])
    d = get(f"{SPOT}/market/depth?symbol=btcusdt&type=step0&depth=5")["tick"]
    print("現物 BTC 最良気配", d["bids"][0], d["asks"][0])


def swap():
    ci = get(f"{SWAP}/linear-swap-api/v1/swap_contract_info?business_type=all")["data"]
    sw = [c for c in ci if c["business_type"] == "swap"]
    print("USDT 先物 全", len(ci), collections.Counter((c["business_type"], c["contract_type"]) for c in ci))
    print("無期限 status", collections.Counter(c["contract_status"] for c in sw))
    print("funding 間隔 (時間)", collections.Counter(c["settlement_period"] for c in sw))
    tradfi = [c for c in sw if {"stock", "tradfi", "commodities", "indices", "stockindex"} & set(c["labels"])]
    print("株・商品・指数の印つき", len(tradfi), "その他", len(sw) - len(tradfi))
    print("  株などの間隔", collections.Counter(c["settlement_period"] for c in tradfi))
    btc = next(c for c in sw if c["contract_code"] == "BTC-USDT")
    print("BTC-USDT", json.dumps(btc))
    codes = {c["contract_code"] for c in sw}
    bm = [t for t in get(f"{SWAP}/linear-swap-ex/market/detail/batch_merged?business_type=all")["ticks"]
          if t["contract_code"] in codes]
    tot = sum(float(t["trade_turnover"]) for t in bm)
    print(f"無期限 24h 売買代金合計 {tot / 1e6:.0f} 百万 USDT、1 万未満 {sum(1 for t in bm if float(t['trade_turnover']) < 1e4)}")
    for t in sorted(bm, key=lambda t: -float(t["trade_turnover"]))[:10]:
        print("  ", t["contract_code"], f"{float(t['trade_turnover']) / 1e6:.1f}M")
    b = next(t for t in bm if t["contract_code"] == "BTC-USDT")
    print("先物 BTC 最良気配", b["bid"], b["ask"])
    # 最大レバレッジ (逐次の調整係数の表の先頭)
    adj = get(f"{SWAP}/linear-swap-api/v1/swap_cross_adjustfactor")["data"]
    lev = collections.Counter(max(x["lever_rate"] for x in a["list"]) for a in adj)
    print("最大レバレッジ (cross)", sorted(lev.items(), reverse=True))
    a = next(a for a in adj if a["contract_code"] == "BTC-USDT")
    top = max(a["list"], key=lambda x: x["lever_rate"])
    print("BTC-USDT 最大レバの調整係数", top)
    pl = get(f"{SWAP}/linear-swap-api/v1/swap_price_limit?contract_code=BTC-USDT")["data"][0]
    ix = get(f"{SWAP}/linear-swap-api/v1/swap_index?contract_code=BTC-USDT")["data"][0]
    print("値幅制限", pl["low_limit"], pl["high_limit"], "指数", ix["index_price"])
    fr = get(f"{SWAP}/linear-swap-api/v1/swap_batch_funding_rate")["data"]
    r = [float(x["funding_rate"]) for x in fr if x["funding_rate"] is not None]
    print(f"いまの funding {len(r)} 銘柄: マイナス {sum(v < 0 for v in r)}, 中央値 {statistics.median(r):.6f}, "
          f"最大 {max(r):.6f}, 最小 {min(r):.6f}")


def funding_hist(code="BTC-USDT"):
    rows, page = [], 1
    while True:
        d = get(f"{SWAP}/linear-swap-api/v1/swap_historical_funding_rate?contract_code={code}"
                f"&page_size=50&page_index={page}")["data"]
        rows += d["data"]
        if page >= d["total_page"]:
            break
        page += 1
        time.sleep(0.2)
    rows.sort(key=lambda x: int(x["funding_time"]))
    print(code, "funding 全", len(rows), ts(rows[0]["funding_time"]), "〜", ts(rows[-1]["funding_time"]))
    gaps = collections.Counter(
        (int(b["funding_time"]) - int(a["funding_time"])) // 3600000 for a, b in zip(rows, rows[1:]))
    print("  間隔 (時間) の分布", gaps.most_common(5))
    print("  funding_fee_type", collections.Counter(x["funding_fee_type"] for x in rows))
    for n, label in ((90, "直近 90 回"), (1095, "直近 1095 回 (約 1 年)"), (len(rows), "全期間")):
        v = [float(x["funding_rate"]) for x in rows[-n:]]
        print(f"  {label}: {ts(rows[-n]['funding_time'])}〜, 平均 {statistics.mean(v) * 100:.5f}%/回 "
              f"(年率 {statistics.mean(v) * 3 * 365 * 100:.2f}%), マイナス {sum(x < 0 for x in v) / len(v) * 100:.1f}%, "
              f"最大 {max(v) * 100:.4f}%, 最小 {min(v) * 100:.4f}%")
    by_year = collections.defaultdict(list)
    for x in rows:
        by_year[ts(x["funding_time"])[:4]].append(float(x["funding_rate"]))
    for y, v in sorted(by_year.items()):
        print(f"  {y}: {len(v)} 回, 平均 {statistics.mean(v) * 100:.5f}%/回 (年率 {statistics.mean(v) * 3 * 365 * 100:.2f}%)")


if __name__ == "__main__":
    print("取得", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
    spot()
    swap()
    funding_hist()
