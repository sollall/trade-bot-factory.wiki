"""Morpho Blue の清算: 「清算できるようになってから実行まで」の遅れ・清算者の偏り・報酬とガス。直近 30 日。
清算の一覧は Morpho の公開 API (blue-api.morpho.org、2027-01-31 廃止予定)、遅れとガスは公開 RPC (過去ブロックの eth_call)。
遅れの推定: 清算ブロック B の 1 つ前から過去に遡り、各ブロック末の状態で
  借入 = borrowShares * (totalBorrowAssets+1) / (totalBorrowShares+1e6)
  上限 = collateral * oracle.price() / 1e36 * lltv / 1e18
を比べ、借入 > 上限 が続いている最初のブロックを「清算可能になったブロック」とする (段階的に遡ってから二分探索)。
未計上の利息 (lastUpdate 以降) は入れないので、遅れはやや短めに出る。途中で健全に戻った場合は最後の連続区間の頭を取る。
使い方: python3 -I morpho_liq.py [標本数/市場規模/チェーン=25] [日数=30] [chainId,... 既定は 1,8453,999]"""
import json, sys, time, random, urllib.request, statistics as st
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
UA = {"content-type": "application/json", "user-agent": "research"}
API = "https://blue-api.morpho.org/graphql"
CHAINS = {  # chainId: (名前, Morpho Blue, RPC 群, ネイティブ通貨)
    1: ("Ethereum", "0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb", ["https://rpc.mevblocker.io", "https://mainnet.gateway.tenderly.co", "https://eth-mainnet.public.blastapi.io"], "ETH"),
    8453: ("Base", "0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb", ["https://base-rpc.publicnode.com", "https://mainnet.base.org"], "ETH"),
    # HyperEVM: rpc.hyperliquid.xyz と stakely は eth_call の過去ブロック指定を無視して最新の状態を返す (2026-12-10 確認)。drpc は効く
    999: ("HyperEVM", "0x68e37dE8d93d3496ae143F2E900490f6280C57cD", ["https://hyperliquid.drpc.org"], "HYPE"),
}
SEL_POS, SEL_MKT, SEL_PRICE = "0x93c52062", "0x5c60e39a", "0xa035b1fe"  # position(bytes32,address) market(bytes32) price()

def post(url, body, timeout=30):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers=UA), timeout=timeout))

def rpc(chain, method, params):
    urls = CHAINS[chain][2]; err = None
    for k in range(6):
        u = urls[k % len(urls)]
        try:
            r = post(u, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
            if "error" in r: err = r["error"]; time.sleep(0.5 * (k + 1)); continue
            return r["result"]
        except Exception as e: err = e; time.sleep(0.5 * (k + 1))
    raise RuntimeError(f"{method}: {str(err)[:160]}")

def gql(q):
    for k in range(5):
        try:
            d = post(API, {"query": q}, 60)
            if d.get("data"): return d["data"]
            err = d.get("errors")
        except Exception as e: err = e
        time.sleep(2 * (k + 1))
    raise RuntimeError(str(err)[:300])

def fetch_liqs(chain, since):
    out, skip, until, seen = [], 0, 2**31 - 1, set()
    while True:
        if skip >= 9000:  # API は skip <= 10000 まで。時刻で区切り直す
            until = min(l["timestamp"] for l in out); skip = 0
        d = gql('{ marketTransactions(first: 1000, skip: %d, orderBy: Timestamp, orderDirection: Desc, where:{chainId_in:[%d], type_in:[Liquidation], timestamp_gte: %d, timestamp_lte: %d}) { items { blockNumber timestamp txHash logIndex user{address} market{ marketId lltv oracle{address} loanAsset{symbol decimals price{usd}} collateralAsset{symbol decimals price{usd}} state{supplyAssetsUsd} } data { ... on MarketTransactionLiquidationData { liquidator repaidAssets seizedAssets badDebtAssets } } } } }' % (skip, chain, since, until))
        it = d["marketTransactions"]["items"]; skip += len(it)
        for l in it:
            k = (l["txHash"], l["logIndex"])
            if k not in seen: seen.add(k); out.append(l)
        if not it: return out  # 1 ページの件数は 1000 未満のことがあるので、空になるまで読む

def words(h): h = h[2:]; return [int(h[i:i + 64], 16) for i in range(0, len(h), 64)]

def liquidatable(chain, l, b):
    morpho = CHAINS[chain][1]; mid = l["market"]["marketId"][2:]; usr = l["user"]["address"][2:].lower().rjust(64, "0")
    tag = hex(b)
    pos = words(rpc(chain, "eth_call", [{"to": morpho, "data": SEL_POS + mid + usr}, tag]))
    if pos[1] == 0: return False
    mk = words(rpc(chain, "eth_call", [{"to": morpho, "data": SEL_MKT + mid}, tag]))
    px = words(rpc(chain, "eth_call", [{"to": l["market"]["oracle"]["address"], "data": SEL_PRICE}, tag]))[0]
    debt = pos[1] * (mk[2] + 1) // (mk[3] + 10**6)
    cap = pos[2] * px // 10**36 * int(l["market"]["lltv"]) // 10**18
    return debt > cap

def delay(chain, l, maxback):
    B = l["blockNumber"]
    if not liquidatable(chain, l, B - 1): return 0, B
    good, bad = None, B - 1  # bad = 清算可能だと分かっている最古のブロック
    step = 2
    while step <= maxback:
        b = B - step
        if liquidatable(chain, l, b): bad = b; step *= 4
        else: good = b; break
    if good is None: return None, None  # maxback より前から清算可能 (打ち切り)
    while bad - good > 1:
        m = (bad + good) // 2
        if liquidatable(chain, l, m): bad = m
        else: good = m
    return B - bad, bad

def ts(chain, b): return int(rpc(chain, "eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)

def lif(lltv): return min(1.15, 1 / (0.3 * lltv + 0.7))  # Morpho Blue の清算インセンティブ係数

def size_bucket(usd):
    return "<1M" if usd < 1e6 else "1-10M" if usd < 1e7 else "10-100M" if usd < 1e8 else ">=100M"

def q(xs, p): xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")

def main():
    sys.stdout.reconfigure(line_buffering=True)
    per = int(sys.argv[1]) if len(sys.argv) > 1 else 25; days = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    now = int(time.time()); since = now - days * 86400
    eth = float(json.load(urllib.request.urlopen(urllib.request.Request("https://api.binance.com/api/v3/ticker/price?symbol=ETHUSDT", headers=UA)))["price"])
    for k in range(8):
        try: hype = float(post("https://api.hyperliquid.xyz/info", {"type": "allMids"})["HYPE"]); break
        except Exception: time.sleep(5 * (k + 1))
    native = {"ETH": eth, "HYPE": hype}
    print(f"取得 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))} / 直近 {days} 日 / ETH=${eth:.0f} HYPE=${hype:.2f}")
    random.seed(1)
    only = [int(c) for c in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(CHAINS)
    for chain, (name, morpho, _, nat) in CHAINS.items():
        if chain not in only: continue
        L = fetch_liqs(chain, since)
        for l in L:
            m = l["market"]; d = l["data"]
            lp = (m["loanAsset"].get("price") or {}).get("usd") or 0
            l["repaid_usd"] = int(d["repaidAssets"]) / 10 ** m["loanAsset"]["decimals"] * lp
            l["reward_usd"] = l["repaid_usd"] * (lif(int(m["lltv"]) / 1e18) - 1)
            l["size"] = (m.get("state") or {}).get("supplyAssetsUsd") or 0
            l["bucket"] = size_bucket(l["size"])
        print(f"\n===== {name} (chainId {chain}): 清算 {len(L)} 件, 市場 {len({l['market']['marketId'] for l in L})}, 借り手 {len({l['user']['address'] for l in L})}")
        if not L: continue
        liq = Counter(l["data"]["liquidator"].lower() for l in L); rew = defaultdict(float)
        for l in L: rew[l["data"]["liquidator"].lower()] += l["reward_usd"]
        tot = sum(rew.values())
        print(f"清算者 {len(liq)} アドレス / 報酬合計 ${tot:,.0f} (返済額 × (LIF−1)、今の価格) / 返済合計 ${sum(l['repaid_usd'] for l in L):,.0f}")
        for a, r in sorted(rew.items(), key=lambda x: -x[1])[:5]:
            print(f"  {a}  件数 {liq[a]:5d} ({liq[a]/len(L):.0%})  報酬 ${r:,.0f} ({r/tot if tot else 0:.0%})")
        hhi = sum((r / tot) ** 2 for r in rew.values()) if tot else 0
        print(f"  報酬の HHI {hhi:.2f}")
        print("  市場規模別: 規模 | 件数 | 清算者数 | 返済額の中央値 | 報酬合計 | 報酬 $10 超の件数")
        for bk in ["<1M", "1-10M", "10-100M", ">=100M"]:
            S = [l for l in L if l["bucket"] == bk]
            if S: print(f"    {bk:7s} | {len(S):5d} | {len({l['data']['liquidator'] for l in S}):3d} | ${st.median(l['repaid_usd'] for l in S):,.2f} | ${sum(l['reward_usd'] for l in S):,.0f} | {sum(l['reward_usd']>10 for l in S)}")
        # 遅れの標本: 市場規模ごとに、報酬 $1 超から per 件ずつ (少なければ全部)
        samp = []
        for bk in ["<1M", "1-10M", "10-100M", ">=100M"]:
            S = [l for l in L if l["bucket"] == bk and l["reward_usd"] > 1]
            samp += random.sample(S, min(per, len(S)))
        prev = defaultdict(list)  # 同じ借り手・同じ市場の清算ブロック (分割清算の 2 件目以降を見分ける)
        for l in L: prev[(l["market"]["marketId"], l["user"]["address"].lower())].append(l["blockNumber"])
        ntx = Counter(l["txHash"] for l in L)  # 1 tx で複数件を清算したら、ガスを件数で割る
        bt = {1: 12, 8453: 2, 999: 1}[chain]; maxback = int(3 * 86400 / bt)  # 3 日より前は打ち切り
        def work(l):
            try:
                dl, start = delay(chain, l, maxback)
                rc = rpc(chain, "eth_getTransactionReceipt", [l["txHash"]])
                gas = int(rc["gasUsed"], 16) * int(rc.get("effectiveGasPrice", "0x0"), 16) + int(rc.get("l1Fee", "0x0") or "0x0", 16)
                l["gas_usd"] = gas / 1e18 * native[nat] / ntx[l["txHash"]]; l["to"] = (rc.get("to") or "").lower()
                l["delay_blocks"] = dl
                l["cont"] = start is not None and any(start <= b < l["blockNumber"] for b in prev[(l["market"]["marketId"], l["user"]["address"].lower())])
                l["delay_s"] = None if dl is None else (0 if dl == 0 else l["timestamp"] - ts(chain, start))
            except Exception as e:
                l["err"] = str(e)[:120]
            return l
        with ThreadPoolExecutor(6) as ex: R = list(ex.map(work, samp))
        ok = [l for l in R if "err" not in l]; ncont = sum(l.get("cont", False) for l in ok); ok = [l for l in ok if not l.get("cont")]; cut = [l for l in ok if l["delay_blocks"] is None]; dd = [l for l in ok if l["delay_blocks"] is not None]
        print(f"  遅れの標本 {len(samp)} 件 (取得失敗 {len(R)-len(ok)-ncont}、分割清算の 2 件目以降で除外 {ncont}、3 日超で打ち切り {len(cut)})")
        print("  規模 | n | 同じブロック(0) | 1 ブロック | 遅れ秒 中央値 | 75% | 90% | 最大 | 報酬中央値 | ガス中央値 | 報酬−ガス<0 の割合")
        for bk in ["<1M", "1-10M", "10-100M", ">=100M", "全部"]:
            S = dd if bk == "全部" else [l for l in dd if l["bucket"] == bk]
            if not S: continue
            sec = [l["delay_s"] for l in S]
            print(f"    {bk:7s} | {len(S):3d} | {sum(l['delay_blocks']==0 for l in S):3d} | {sum(l['delay_blocks']==1 for l in S):3d} | {st.median(sec):.0f} | {q(sec,.75):.0f} | {q(sec,.9):.0f} | {max(sec):.0f} | ${st.median(l['reward_usd'] for l in S):,.2f} | ${st.median(l['gas_usd'] for l in S):,.3f} | {sum(l['reward_usd']<l['gas_usd'] for l in S)/len(S):.0%}")
        slow = sorted(dd, key=lambda l: -l["delay_s"])[:8]
        print("  遅かったもの: 遅れ秒 | ブロック | 市場規模 | 担保/借入 | 返済 $ | 報酬 $ | ガス $ | 清算者 | tx")
        for l in slow:
            m = l["market"]
            print(f"    {l['delay_s']:7d} | {l['delay_blocks']:6d} | ${l['size']:,.0f} | {m['collateralAsset']['symbol']}/{m['loanAsset']['symbol']} | {l['repaid_usd']:,.2f} | {l['reward_usd']:,.2f} | {l['gas_usd']:.3f} | {l['data']['liquidator'][:10]} | {l['txHash']}")
        for l in cut[:5]:
            m = l["market"]; print(f"    打ち切り: 市場 ${l['size']:,.0f} {m['collateralAsset']['symbol']}/{m['loanAsset']['symbol']} 返済 ${l['repaid_usd']:,.2f} 報酬 ${l['reward_usd']:,.2f} tx {l['txHash']}")
        errs = [l["err"] for l in R if "err" in l][:3]
        if errs: print("  失敗の例:", errs)

if __name__ == "__main__":
    main()
