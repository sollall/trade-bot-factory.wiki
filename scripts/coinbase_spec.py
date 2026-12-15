"""Coinbase の仕様を公開 API から数える (鍵不要、読み取りだけ、標準ライブラリだけ)。

- Coinbase Exchange: 板の数 (状態・建て通貨ごと)、主要銘柄の刻みと最小、応答のキャッシュのヘッダ
- Advanced Trade の公開 API: 現物の板の数と主要銘柄の最小、先物 (米国 CDE の無期限風・期限付き、旧 INTX の無期限)
  の数・funding の間隔・いまの率・証拠金率
- 公式のステータスページ (status.coinbase.com / status.exchange.coinbase.com、Statuspage の公開 JSON):
  直近 50 件の障害、月ごとの上場・取引停止の告知の数
使い方: python3 coinbase_spec.py   (結果は標準出力)
"""
import collections as C
import datetime as dt
import json
import re
import time
import urllib.request

EX = "https://api.exchange.coinbase.com"
AT = "https://api.coinbase.com/api/v3/brokerage/market"
UA = {"User-Agent": "Mozilla/5.0"}
MAJORS = ["BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "USDT-USD"]


def get(url, with_headers=False):
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)
            body = json.load(r)
            return (body, {k.lower(): v for k, v in r.headers.items()}) if with_headers else body
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (i + 1))
    raise err


def exchange():
    print("== Coinbase Exchange /products ==")
    p = get(EX + "/products")
    print("全件", len(p), "状態", C.Counter(x["status"] for x in p))
    on = [x for x in p if x["status"] == "online"]
    print("online の建て通貨", C.Counter(x["quote_currency"] for x in on).most_common(10))
    print("online のうち limit_only", sum(x["limit_only"] for x in on), [x["id"] for x in on if x["limit_only"]],
          "post_only", sum(x["post_only"] for x in on), "cancel_only", sum(x["cancel_only"] for x in on),
          "auction_mode", sum(x["auction_mode"] for x in on), "trading_disabled", sum(x["trading_disabled"] for x in on))
    by = {x["id"]: x for x in p}
    for m in MAJORS:
        x = by.get(m)
        if x:
            print(" ", m, "quote_inc", x["quote_increment"], "base_inc", x["base_increment"], "min_market_funds", x["min_market_funds"],
                  "max_slip", x["max_slippage_percentage"], "fx_stablecoin", x["fx_stablecoin"], "status", x["status"])
    cur = get(EX + "/currencies")
    print("currencies 件数", len(cur), "状態", C.Counter(c.get("status") for c in cur))
    for path in ("/products/BTC-USD/candles?granularity=60", "/products/BTC-USD/ticker", "/products/BTC-USD/book?level=2"):
        _, h = get(EX + path, True)
        print("  ヘッダ", path, h.get("cache-control"), "age", h.get("age"), "残り回数のヘッダ", [k for k in h if "limit" in k])


def advanced():
    print("== Advanced Trade 公開 API ==")
    sp = get(AT + "/products?product_type=SPOT")["products"]
    print("現物 件数", len(sp), "状態", C.Counter(x["status"] for x in sp), "trading_disabled", sum(x["trading_disabled"] for x in sp),
          "venue", C.Counter(x["product_venue"] for x in sp))
    by = {x["product_id"]: x for x in sp}
    for m in MAJORS:
        x = by.get(m)
        if x:
            print(" ", m, "price_inc", x["price_increment"], "base_inc", x["base_increment"], "base_min", x["base_min_size"],
                  "quote_min", x["quote_min_size"], "quote_max", x["quote_max_size"], "alias_to", x["alias_to"])
    fut = get(AT + "/products?product_type=FUTURE")["products"]
    perp = get(AT + "/products?product_type=FUTURE&contract_expiry_type=PERPETUAL")["products"]
    print("先物 (既定の一覧)", len(fut), C.Counter((x["product_venue"], x["future_product_details"]["funding_interval"]) for x in fut))
    cde = [x for x in fut if x["future_product_details"]["funding_interval"]]
    print("  funding のある CDE 契約 (無期限風)", len(cde), "満期", C.Counter(x["future_product_details"]["contract_expiry"][:10] for x in cde),
          "funding_time", C.Counter(x["future_product_details"]["funding_time"] for x in cde).most_common(2))
    for x in cde[:8]:
        f = x["future_product_details"]
        print("   ", x["product_id"], x["display_name"], "枚", f["contract_size"], f["contract_root_unit"], "刻み", x["price_increment"],
              "最小枚", x["base_min_size"], "率", f["funding_rate"], "日中証拠金", f["intraday_margin_rate"]["long_margin_rate"],
              "夜間証拠金", f["overnight_margin_rate"]["long_margin_rate"], "24h 出来高 USD", x["approximate_quote_24h_volume"])
    print("旧 INTX の無期限", len(perp), C.Counter(x["product_venue"] for x in perp),
          "funding_time", C.Counter((x["future_product_details"]["funding_time"] or "")[:16] for x in perp).most_common(3))
    for x in perp:
        if x["product_id"] in ("BTC-PERP-INTX", "ETH-PERP-INTX"):
            print("   ", x["product_id"], "price", x["price"], "volume_24h", repr(x["volume_24h"]), "funding_time", x["future_product_details"]["funding_time"])
    _, h = get(AT + "/products/BTC-USD/ticker?limit=1", True)
    print("  AT ticker のヘッダ", h.get("cache-control"), h.get("cf-cache-status"))
    t = get(AT + "/products/BTC-USD/ticker?limit=1")["trades"][0]["time"]
    print("  AT ticker の最新の約定", t, "取得", dt.datetime.now(dt.timezone.utc).isoformat()[:23])


def status():
    for host in ("status.coinbase.com", "status.exchange.coinbase.com"):
        print("==", host, "==")
        inc = get(f"https://{host}/api/v2/incidents.json")["incidents"]
        print("直近", len(inc), "件 (", inc[-1]["created_at"][:10], "以降 ) 影響", C.Counter(x["impact"] for x in inc))
        for x in inc:
            if x["impact"] in ("major", "critical") or re.search(r"Trad|API|Order|Derivativ", x["name"]):
                c = dt.datetime.fromisoformat(x["created_at"]).astimezone(dt.timezone.utc)
                r = dt.datetime.fromisoformat(x["resolved_at"]).astimezone(dt.timezone.utc) if x["resolved_at"] else None
                print("  ", c.strftime("%Y-%m-%d %H:%M"), "〜", r.strftime("%m-%d %H:%M") if r else "-", x["impact"], x["name"], x["shortlink"])
        months = C.OrderedDict()
        for pg in range(1, 7):
            for m in get(f"https://{host}/history.json?page={pg}")["months"]:
                k = f'{m["year"]}-{m["name"][:3]}'
                n = [i["name"] for i in m["incidents"]]
                months[k] = (len(n), sum(bool(re.search(r"Suspension|Delist", s, re.I)) for s in n),
                             sum(bool(re.search(r"Markets? Open|Full Trading|Trading Available", s, re.I)) for s in n),
                             sum(i["impact"] in ("major", "critical") for i in m["incidents"]))
        print("  月ごと (告知の総数, 取引停止の予告, 上場, major/critical)", dict(months))


if __name__ == "__main__":
    print("取得", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    exchange()
    advanced()
    status()
