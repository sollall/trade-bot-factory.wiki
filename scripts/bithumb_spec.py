"""Bithumb の公開 API を読んで、[[Bithumb]] のページの数字を取り直す。

標準ライブラリだけ、鍵は不要、読み取りだけ。

    python3 -I bithumb_spec.py

出すもの:
- 市場の数 (v1 `/v1/market/all?isDetails=true` と旧 public `/public/ticker/ALL_KRW`・`ALL_BTC`)
- 投資注意 (`market_warning=CAUTION`) と、警報 (`/v1/market/virtual_asset_warning`) の種類・段階
- Upbit の投資注意 (`market_event.warning`) との重なり
- 入出金の状態 (`/public/assetsstatus/ALL`)。投資注意の銘柄で入金が止まっているか
- KRW 市場の 24 時間の取引額 (v1 `/v1/ticker`、1 回 200 銘柄まで)
- 板の値段の差から見た刻み (公開 API に刻みの欄が無いので、板の値の最小の差で推す)
- 告知 API (`/v1/notices`、直近 20 件まで) の題
- 応答ヘッダのレート制限の値

レート制限を超えるまで叩く試験はここには入れていない (取引所に負荷をかけるため)。
"""
import collections
import datetime as dt
import json
import urllib.request
from decimal import Decimal

UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}


def get(url, want_headers=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        body = json.load(r)
        return (body, dict(r.headers)) if want_headers else body


def main():
    print("取得:", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))

    allm, h = get("https://api.bithumb.com/v1/market/all?isDetails=true", True)
    print("レート制限のヘッダ:", {k: v for k, v in h.items() if k.lower().startswith("x-ratelimit")})
    quote = collections.Counter(m["market"].split("-")[0] for m in allm)
    print("v1 市場数:", len(allm), dict(quote))
    caution = sorted(m["market"] for m in allm if m.get("market_warning") == "CAUTION")
    print("投資注意 (CAUTION):", len(caution), caution)

    pk = get("https://api.bithumb.com/public/ticker/ALL_KRW")["data"]
    pb = get("https://api.bithumb.com/public/ticker/ALL_BTC")["data"]
    print("旧 public の数: KRW", len(pk) - 1, "BTC", len(pb) - 1)

    warn = get("https://api.bithumb.com/v1/market/virtual_asset_warning")
    print("警報:", len(warn), "件,", len({w["market"] for w in warn}), "市場")
    print("  種類×段階:", dict(collections.Counter((w["warning_type"], w["warning_step"]) for w in warn)))

    up = get("https://api.upbit.com/v1/market/all?is_details=true")
    up_w = {m["market"].split("-")[1] for m in up if m.get("market_event", {}).get("warning")}
    up_all = {m["market"].split("-")[1] for m in up}
    bh_w = {c.split("-")[1] for c in caution}
    bh_all = {m["market"].split("-")[1] for m in allm}
    print("銘柄 (通貨) の数: Bithumb", len(bh_all), "Upbit", len(up_all), "両方", len(bh_all & up_all))
    print("投資注意の重なり: 両方", sorted(bh_w & up_w))
    print("  Bithumb だけ", sorted(bh_w - up_w), "(うち Upbit に上場あり", sorted((bh_w - up_w) & up_all), ")")
    print("  Upbit だけ", sorted(up_w - bh_w), "(うち Bithumb に上場あり", sorted((up_w - bh_w) & bh_all), ")")

    st = get("https://api.bithumb.com/public/assetsstatus/ALL")["data"]
    print("入出金 (入金, 出金):", dict(collections.Counter((v["deposit_status"], v["withdrawal_status"]) for v in st.values())))
    print("投資注意の銘柄の入金:", {c: st.get(c, {}).get("deposit_status") for c in sorted(bh_w)})

    krw = [m["market"] for m in allm if m["market"].startswith("KRW-")]
    rows = []
    for i in range(0, len(krw), 200):
        rows += get("https://api.bithumb.com/v1/ticker?markets=" + ",".join(krw[i:i + 200]))
    tot = sum(r["acc_trade_price_24h"] for r in rows)
    print(f"KRW 市場の 24 時間の取引額: {tot / 1e8:,.0f} 億ウォン")
    for r in sorted(rows, key=lambda r: -r["acc_trade_price_24h"])[:10]:
        print(f"  {r['market']}: {r['acc_trade_price_24h'] / 1e8:,.0f} 億 (値 {r['trade_price']})")

    ms = "KRW-BTC,KRW-ETH,KRW-XRP,KRW-USDT,KRW-DOGE,KRW-SOL,KRW-PEPE,KRW-WLD,BTC-ETH,BTC-XRP"
    for o in get("https://api.bithumb.com/v1/orderbook?markets=" + ms):
        ps = sorted({Decimal(str(u["ask_price"])) for u in o["orderbook_units"]}
                    | {Decimal(str(u["bid_price"])) for u in o["orderbook_units"]})
        gap = min(b - a for a, b in zip(ps, ps[1:]))
        u = o["orderbook_units"][0]
        a, b = Decimal(str(u["ask_price"])), Decimal(str(u["bid_price"]))
        print(f"  {o['market']}: 買 {b} / 売 {a}, 幅 {float((a - b) / ((a + b) / 2)) * 1e4:.1f} bp, 板の最小の差 {gap}")

    for n in get("https://api.bithumb.com/v1/notices?count=20"):
        print("  告知", n["published_at"], n["categories"], n["title"])


if __name__ == "__main__":
    main()
