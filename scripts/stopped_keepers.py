"""自動化サービスの終了のあと、止まった処理と報酬付きの処理を Ethereum で見る (読み取りだけ・鍵不要・標準ライブラリだけ)。
1. Chainlink Automation の旧 registry (v1.1 / v1.2 / v2.1) の最後の UpkeepPerformed と、
   v2.1 で最後の 30 日に動いていた upkeep の呼び出し先 (target) が、その後も動いているか (target が出すログの数)
2. 呼び出し先の名前は Sourcify の公開 API (検証済みソースがあるものだけ)
3. 報酬付きで誰でも呼べる関数の代表として Olympus の Heart.beat() (OHM の報酬が時間とともに増える競売式) の直近 30 日
使い方: python3 -I stopped_keepers.py   価格は CoinGecko の公開 API。"""
import sys, json, time, datetime, urllib.request, collections, statistics as st

RPC = "https://mainnet.gateway.tenderly.co"   # 古いブロックの getLogs が通る公開ゲートウェイ (1 回 5 万ブロックまで)
UA = {"content-type": "application/json", "user-agent": "research"}
REG = {"v1.1": "0x7b3EC232b08BD7b4b3305BE0C044D907B2DF960B", "v1.2": "0x02777053d6764996e594c3E88AF1D58D5363a2e6",
       "v2.1": "0x6593c7De001fC8542bB1703532EE1E5aA0D458fD"}
PERFORMED_21 = "0xad8cc9579b21dfe2c2f6ea35ba15b656e46b4f5b0cb424f52739b8ce5cac9c5b"  # v2.1 UpkeepPerformed
HEART = "0x5824850d8a6e46a473445a5af214c7ebd46c5ecb"  # Olympus Kernel の activePolicies から (Sourcify 名 OlympusHeart)
REWARD_ISSUED = "0xf9b6ec770c96c3a6f9225bf3a8463a8ad03e884448af07b4ecd4d19d628946ee"
SEL = {"maxReward": "66a78e6c", "auctionDuration": "0cbf54c8", "frequency": "ead50da3", "currentReward": "07621eca"}
CHUNK, MONTH = 50000, 216000  # 1 か月 ≈ 21.6 万ブロック (12 秒)

def post(url, body=None):
    for i in range(5):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            err = e; time.sleep(3 * (i + 1))  # 429 などは間を空けてやり直す
    raise RuntimeError(str(err)[:200])

def rpc(m, p):
    r = post(RPC, {"jsonrpc": "2.0", "id": 1, "method": m, "params": p})
    if "error" in r: raise RuntimeError(r["error"])
    return r["result"]

def logs(addr, lo, hi, topic=None):
    out = []
    while lo <= hi:
        f = {"address": addr, "fromBlock": hex(lo), "toBlock": hex(min(lo + CHUNK, hi))}
        if topic: f["topics"] = [topic]
        out += rpc("eth_getLogs", [f]); lo += CHUNK + 1
    return out

def ts(b): return datetime.datetime.utcfromtimestamp(int(rpc("eth_getBlockByNumber", [hex(b), False])["timestamp"], 16))

def last_log(addr, head):
    hi = head
    while hi > head - 12 * MONTH:
        L = logs(addr, hi - CHUNK, hi)
        if L: return int(L[-1]["blockNumber"], 16)
        hi -= CHUNK + 1

def name(addr):
    try: return post("https://sourcify.dev/server/v2/contract/1/%s?fields=compilation" % addr)["compilation"]["name"]
    except Exception: return "(未検証)"

def price(ids):
    return post("https://api.coingecko.com/api/v3/simple/price?ids=%s&vs_currencies=usd" % ",".join(ids))

def main():
    head = int(rpc("eth_blockNumber", []), 16)
    print("head", head, ts(head), "UTC")
    if "heart" not in sys.argv:  # "heart" を付けると Olympus Heart だけ
        for k, a in REG.items():
            b = last_log(a, head)
            print("Chainlink registry %s %s 最後のログ: %s" % (k, a, (b, ts(b)) if b else "1 年以内に無し"))
        # v2.1: 直近 5 か月の UpkeepPerformed
        P = logs(REG["v2.1"], head - 5 * MONTH, head, PERFORMED_21)
        stop = int(P[-1]["blockNumber"], 16)
        print("v2.1 最後の UpkeepPerformed", stop, ts(stop), "UTC; 5 か月の件数", len(P))
        fin = collections.Counter(l["topics"][1] for l in P if int(l["blockNumber"], 16) > stop - MONTH)
        print("最後の 30 日に動いた upkeep", len(fin))
        print("回数 | target | 名前 | 残高 LINK | 取り消し済み | target のログ (停止前 30 日 → 直近 30 日)")
        for uid, n in fin.most_common(25):
            r = rpc("eth_call", [{"to": REG["v2.1"], "data": "0xc7c3a19a" + uid[2:]}, "latest"])  # getUpkeep(uint256)
            w = [r[2 + 64 * i: 66 + 64 * i] for i in range(8)]
            tgt, bal, maxv = "0x" + w[1][24:], int(w[4], 16) / 1e18, int(w[6], 16)
            pre, now = len(logs(tgt, stop - MONTH, stop)), len(logs(tgt, head - MONTH, head))
            print(n, tgt, name(tgt), "%.1f" % bal, "yes" if maxv != 2**32 - 1 else "no", pre, "->", now)
    # Olympus Heart
    c = lambda s: int(rpc("eth_call", [{"to": HEART, "data": "0x" + SEL[s]}, "latest"]), 16)
    mx, dur, fq, cur = c("maxReward"), c("auctionDuration"), c("frequency"), c("currentReward")
    print("Heart maxReward %.4f OHM, auctionDuration %ds, frequency %ds, currentReward %.4f OHM" % (mx / 1e9, dur, fq, cur / 1e9))
    R = logs(HEART, head - MONTH, head, REWARD_ISSUED)
    px = price(["olympus", "ethereum"]); ohm, eth = px["olympus"]["usd"], px["ethereum"]["usd"]
    print("価格 OHM %.2f ETH %.2f USD (CoinGecko, 取得時点)" % (ohm, eth))
    rows, who = [], collections.Counter()
    for l in R:
        caller = "0x" + l["data"][26:66]; amt = int(l["data"][66:130], 16) / 1e9  # どちらも indexed でない
        rc = rpc("eth_getTransactionReceipt", [l["transactionHash"]])
        gas = int(rc["gasUsed"], 16) * int(rc["effectiveGasPrice"], 16) / 1e18 * eth
        rows.append((amt * ohm, gas)); who[(rc["from"], caller)] += amt * ohm
    if rows:
        print("Heart 30 日: %d 回, 報酬 合計 %.0f USD (中央値 %.2f), ガス代 合計 %.1f USD (中央値 %.2f), 報酬>ガス %d 回"
              % (len(rows), sum(r for r, _ in rows), st.median(r for r, _ in rows), sum(g for _, g in rows),
                 st.median(g for _, g in rows), sum(r > g for r, g in rows)))
        tot = sum(who.values())
        for (frm, to), v in who.most_common(5): print("  送信者 %s 受取 %s %.0f USD (%.0f%%)" % (frm, to, v, 100 * v / tot))

if __name__ == "__main__":
    main()
