"""入出金の比較: 取引所の公開の通貨情報 (鍵なし) から、出金手数料・最小額・入金の承認数を読む。

読み取りだけ・標準ライブラリだけ・鍵は不要。
使い方: python3 -I scripts/deposit_withdraw_compare.py

対象:
- Bitget  GET https://api.bitget.com/api/v2/spot/public/coins
- KuCoin  GET https://api.kucoin.com/api/v3/currencies/{coin}
- Gate    GET https://api.gateio.ws/api/v4/wallet/currency_chains?currency={coin}  (手数料は出ない。最小額と停止の有無)
- Coinbase GET https://api.exchange.coinbase.com/currencies/{coin}  (手数料は出ない。最小・最大と対応ネットワーク)
- Unit (Hyperliquid の BTC・ETH・SOL の入出金) GET https://api.hyperunit.xyz/v2/estimate-fees
- 相場の様子: Binance 現物の 24 時間の騰落率 GET https://data-api.binance.vision/api/v3/ticker/24hr
- Binance GET https://www.binance.com/bapi/capital/v1/public/capital/getNetworkCoinAll
  (公式の手数料ページが使う公開の口。API 文書には載っていない。文書にある /sapi/v1/capital/config/getall は鍵が要る)
"""
import json
import time
import urllib.request

COINS = ["USDT", "USDC", "BTC", "ETH", "SOL"]

# 取引所ごとのネットワーク名 -> 共通の名前
NET = {
    # Binance
    "ETH": "Ethereum", "TRX": "Tron", "BSC": "BSC", "ARBITRUM": "Arbitrum", "BASE": "Base",
    "OPTIMISM": "Optimism", "MATIC": "Polygon", "SOL": "Solana", "BTC": "Bitcoin",
    "SEGWITBTC": "Bitcoin(SegWit)", "LIGHTNING": "Lightning", "PLASMA": "Plasma", "TON": "TON",
    # Bitget
    "ERC20": "Ethereum", "TRC20": "Tron", "BEP20": "BSC", "ArbitrumOne": "Arbitrum", "Optimism": "Optimism",
    "OPTIMISM_BG": "Optimism", "Polygon": "Polygon", "POLYGON": "Polygon", "Plasma": "Plasma",
    # KuCoin
    "eth": "Ethereum", "trx": "Tron", "bsc": "BSC", "arbitrum": "Arbitrum", "base": "Base",
    "optimism": "Optimism", "matic": "Polygon", "sol": "Solana", "btc": "Bitcoin", "bech32": "Bitcoin(SegWit)",
    "btcln": "Lightning", "plasma": "Plasma", "ton": "TON",
    # Gate
    "ARBEVM": "Arbitrum", "BASEEVM": "Base", "OPETH": "Optimism", "XPL": "Plasma",
    # Coinbase
    "ethereum": "Ethereum", "polygon": "Polygon", "solana": "Solana", "bitcoin": "Bitcoin",
    "hyperliquid": "Hyperliquid",
}
KEEP = {"Ethereum", "Tron", "BSC", "Arbitrum", "Base", "Optimism", "Polygon", "Solana", "Bitcoin",
        "Bitcoin(SegWit)", "Lightning", "Plasma", "TON", "Hyperliquid"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "wiki-research/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def norm(name):
    n = NET.get(name)
    if n is None and name.upper() in NET:
        n = NET[name.upper()]
    return n


def main():
    print("取得:", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    rows = []  # (coin, net, ex, fee, min, confirm, note)

    bn = {c["coin"]: c for c in get("https://www.binance.com/bapi/capital/v1/public/capital/getNetworkCoinAll")["data"]}
    bg = {c["coin"]: c for c in get("https://api.bitget.com/api/v2/spot/public/coins")["data"]}
    for coin in COINS:
        for n in bn[coin]["networkList"]:
            net = norm(n["network"])
            if net in KEEP:
                note = "" if n["withdrawEnable"] and n["depositEnable"] else "停止中"
                rows.append((coin, net, "Binance", n["withdrawFee"], n["withdrawMin"],
                             "%s (出金できるまで %s)" % (n["minConfirm"], n.get("unLockConfirm", n.get("lockConfirm"))),
                             "最大 %s, 目安 %s 分 %s" % (n.get("withdrawMax"), n.get("estimatedArrivalTime"), note)))
        for n in bg[coin]["chains"]:
            net = norm(n["chain"])
            if net in KEEP:
                note = "" if n["withdrawable"] == "true" and n["rechargeable"] == "true" else "停止中"
                rows.append((coin, net, "Bitget", n["withdrawFee"], n["minWithdrawAmount"], n["depositConfirm"],
                             "混雑 %s %s" % (n.get("congestion"), note)))
        ku = get("https://api.kucoin.com/api/v3/currencies/%s" % coin)["data"]
        for n in ku["chains"]:
            net = norm(n["chainId"])
            if net in KEEP:
                note = "" if n["isWithdrawEnabled"] and n["isDepositEnabled"] else "停止中"
                fee = n["withdrawalMinFee"] + ("" if n["withdrawFeeRate"] in ("0", None) else " + %s 倍" % n["withdrawFeeRate"])
                rows.append((coin, net, "KuCoin", fee, n["withdrawalMinSize"],
                             "%s (先に反映 %s)" % (n["confirms"], n["preConfirms"]), note))
        for n in get("https://api.gateio.ws/api/v4/wallet/currency_chains?currency=%s" % coin):
            net = norm(n["chain"])
            if net in KEEP:
                note = "停止中" if n["is_disabled"] or n["is_withdraw_disabled"] or n["is_deposit_disabled"] else ""
                rows.append((coin, net, "Gate", "-", n.get("withdraw_amount_min"), "-", note))
        cb = get("https://api.exchange.coinbase.com/currencies/%s" % coin)
        for n in cb.get("supported_networks", []):
            net = norm(n["id"])
            if net in KEEP:
                rows.append((coin, net, "Coinbase", "-", n.get("min_withdrawal_amount"),
                             n.get("network_confirmations"),
                             "最大 %s, 状態 %s" % (n.get("max_withdrawal_amount"), n.get("status"))))

    unit = get("https://api.hyperunit.xyz/v2/estimate-fees")
    for k in ("bitcoin", "ethereum", "solana"):
        v = unit.get(k, {})
        print("Unit %s: 入金の目安 %s・出金の目安 %s・入金のネットワーク手数料 %s・出金のネットワーク手数料 %s" % (
            k, v.get("depositEta"), v.get("withdrawalEta"), v.get("deposit-fee-in-units"), v.get("withdrawal-fee-in-units")))
    for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        t = get("https://data-api.binance.vision/api/v3/ticker/24hr?symbol=" + sym)
        print("%s 終値 %s・24 時間の騰落率 %s%%" % (sym, t["lastPrice"], t["priceChangePercent"]))

    rows.sort(key=lambda r: (COINS.index(r[0]), r[1], r[2]))
    print("通貨\tネットワーク\t取引所\t出金手数料\t出金の最小\t入金の承認数\t備考")
    for r in rows:
        print("\t".join(str(x) for x in r))


if __name__ == "__main__":
    main()
