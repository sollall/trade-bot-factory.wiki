"""Curve のプールの預かり額・手数料・見積もりを読むだけのスクリプト (標準ライブラリだけ、鍵不要)。

使い方: python3 -I curve_pools.py [RPC の URL]
  1. Curve の公開 API (api.curve.finance/v1/getPools/all) からチェーンごとの合計と上位 15 プール
  2. Ethereum の主なプールの fee / admin_fee / offpeg_fee_multiplier / mid_fee / out_fee を eth_call で
  3. 主なプールの get_dy (この量を入れたらいくら返るか) を eth_call で
書き込みはしない。Curve の Wiki ページ (Curve.md) の数字はこれで取った。
"""
import collections
import json
import sys
import urllib.request

RPC = sys.argv[1] if len(sys.argv) > 1 else "https://ethereum-rpc.publicnode.com"
UA = {"User-Agent": "wiki-reader", "Content-Type": "application/json"}

# 関数の選択子 (keccak256 の先頭 4 バイト)
SEL = {
    "fee": "ddca3f43", "admin_fee": "fee3f7f9", "offpeg_fee_multiplier": "8edfdd5f",
    "mid_fee": "92526c0c", "out_fee": "ee8de675", "A": "f446c1d0",
}
GET_DY_INT128 = "5e0d443f"   # get_dy(int128,int128,uint256)  StableSwap
GET_DY_UINT = "556d6e9f"     # get_dy(uint256,uint256,uint256) CryptoSwap
PRICE_ORACLE = "68727653"    # price_oracle(uint256)
PRICE_SCALE = "a3f7cdd5"     # price_scale(uint256)


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))


def call(to, data):
    body = {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": "0x" + data}, "latest"]}
    req = urllib.request.Request(RPC, data=json.dumps(body).encode(), headers=UA)
    r = json.load(urllib.request.urlopen(req, timeout=30)).get("result")
    return int(r, 16) if r and r != "0x" else None


def u(x):
    return hex(x)[2:].rjust(64, "0")


def main():
    pools = get("https://api.curve.finance/v1/getPools/all")["data"]["poolData"]
    tot = collections.Counter()
    for p in pools:
        tot[p["blockchainId"]] += p.get("usdTotalExcludingBasePool") or 0
    print("== チェーンごとの預かり額 (百万ドル、基底プールの二重計上を除く) ==")
    for k, v in tot.most_common():
        print(f"{k:12s} {v / 1e6:10.2f}")
    print("合計", round(sum(tot.values()) / 1e6, 2))
    pools.sort(key=lambda p: -(p.get("usdTotalExcludingBasePool") or 0))
    print("\n== 上位 15 プール ==")
    for p in pools[:15]:
        coins = ", ".join(f"{c['symbol']} {int(c['poolBalance']) / 10 ** int(c['decimals']):,.0f}" for c in p["coins"])
        print(p["blockchainId"], p["registryId"], p["name"], p["address"],
              f"{p['usdTotalExcludingBasePool'] / 1e6:.2f}M", "|", coins)

    print("\n== 手数料 (1e10 = 100%) ==")
    for p in pools[:25]:
        if p["blockchainId"] != "ethereum":
            continue
        vals = {k: call(p["address"], s) for k, s in SEL.items()}
        pct = {k: (f"{v / 1e8:.4f}%" if v is not None and k not in ("A", "offpeg_fee_multiplier") else v) for k, v in vals.items()}
        print(p["name"], pct)

    print("\n== 見積もり (get_dy) ==")
    p3 = "0xbEbc44782C7dB0a1A60Cb6fe97d0b483032FF1C7"   # DAI USDC USDT
    for a in (10_000, 1_000_000, 10_000_000):
        print("3pool USDT->USDC", a, call(p3, GET_DY_INT128 + u(2) + u(1) + u(a * 10**6)) / 1e6,
              "USDC->USDT", call(p3, GET_DY_INT128 + u(1) + u(2) + u(a * 10**6)) / 1e6)
    st = "0xDC24316b9AE028F1497c275EB9192a3Ea0f67022"   # ETH stETH
    for a in (1, 100, 1000):
        print("stETH->ETH", a, call(st, GET_DY_INT128 + u(1) + u(0) + u(a * 10**18)) / 1e18,
              "ETH->stETH", call(st, GET_DY_INT128 + u(0) + u(1) + u(a * 10**18)) / 1e18)
    for name, tri in (("TricryptoUSDT", "0xf5f5B97624542D72A9E06f04804Bf81baA15e2B4"),
                      ("tricrypto2", "0xD51a44d3FaE010294C616388b506AcdA1bfAAE46")):   # USDT WBTC WETH
        print(name, "ETH price_oracle", call(tri, PRICE_ORACLE + u(1)) / 1e18, "price_scale", call(tri, PRICE_SCALE + u(1)) / 1e18)
        for a in (1, 10):
            print(" ", name, "WETH->USDT", a, call(tri, GET_DY_UINT + u(2) + u(0) + u(a * 10**18)) / 1e6)
        print(" ", name, "USDT->WETH 1000", call(tri, GET_DY_UINT + u(0) + u(2) + u(1000 * 10**6)) / 1e18)


if __name__ == "__main__":
    main()
