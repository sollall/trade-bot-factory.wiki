"""Convex 型フォーク (Aura Finance の各チェーン) の earmarkRewards 呼び出し報酬を、直近 ~30 日で集計する。
- 報酬率 (earmarkIncentive など) は Booster コントラクトから eth_call で読む
- 報酬トークン (BAL) の Transfer(from=Booster) を tx ごとにまとめ、
  合計に対する割合が earmarkIncentive に合う宛先 = 呼び出し者 とみなす (近似)
- 各プールの報酬コントラクト宛ての送金から「プールごとの前回呼び出しからの経過時間」を出し、
  報酬が一定の速さで貯まると仮定して「ガス代を超えてから何分放置されたか」を推定する
- 比較用に本家 Convex ("cvx") と、Stake DAO v2 の Accountant の harvest ("sd-*", Harvest イベントの harvesterFee) も同じ形で出す
使い方: python3 -I convex_forks.py [eth arb base op gno poly avax fra cvx sd-eth sd-arb sd-base sd-op]
(既定は全部)。読み取りだけ、鍵不要。価格は CoinGecko の公開 API。"""
import json, sys, time, urllib.request, urllib.error, statistics as st
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

UA = {"content-type": "application/json", "user-agent": "research"}
LITE = "0x98Ef32edd24e2c92525E59afc4475C1242a30184"  # Aura BoosterLite (L2 共通のアドレス)
TEN = "https://%s.gateway.tenderly.co"; PN = "https://%s.publicnode.com"
# 名前: ([RPC ...] 先頭が eth_getLogs 用, getLogs の 1 回の幅, Booster, ガス代の通貨, 報酬トークンの CoinGecko id)
# 公開 RPC は古いブロックの getLogs を断るものが多い (2026-12 時点)。通ったものを先頭に置く
CHAINS = {
    "eth":  ([TEN % "mainnet", PN % "ethereum-rpc"], 50000, "0xA57b8d98dAE62B26Ec3bcC4a365338157060B234", "ethereum", "balancer"),
    "arb":  (["https://arb1.arbitrum.io/rpc", PN % "arbitrum-one-rpc"], 500000, LITE, "ethereum", "balancer"),
    "base": ([PN % "base-rpc"], 50000, LITE, "ethereum", "balancer"),
    "op":   ([TEN % "optimism", PN % "optimism-rpc"], 50000, LITE, "ethereum", "balancer"),
    "gno":  ([TEN % "gnosis", PN % "gnosis-rpc"], 50000, LITE, "xdai", "balancer"),
    "poly": ([TEN % "polygon", PN % "polygon-bor-rpc"], 50000, LITE, "polygon-ecosystem-token", "balancer"),
    "avax": ([PN % "avalanche-c-chain-rpc" + "/ext/bc/C/rpc"], 50000, LITE, "avalanche-2", "balancer"),
    "fra":  ([PN % "fraxtal-rpc", TEN % "fraxtal"], 50000, LITE, "frax-ether", "balancer"),
    # 比較用: 本家 Convex (Ethereum)
    "cvx":  ([TEN % "mainnet", PN % "ethereum-rpc"], 50000, "0xF403C135812408BFbE8713b5A23a04b3D48AAE31", "ethereum", "curve-dao-token"),
}
T = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
DAYS = 30

def post(url, body):
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            err = "%s %s" % (e.code, e.read()[:150]); time.sleep(3 * (i + 1))
        except Exception as e:
            err = e; time.sleep(1 + i)
    raise RuntimeError(str(err)[:200])

def rpc(urls, m, p):
    for u in (urls if isinstance(urls, list) else [urls]):
        try:
            r = post(u, {"jsonrpc": "2.0", "id": 1, "method": m, "params": p})
            if "error" in r: err = r["error"]; continue
            return r["result"]
        except Exception as e: err = e
    raise RuntimeError(str(err)[:200])

def batch(urls, calls, size=10):
    def one(c):
        return rpc(urls, c[0], c[1])
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(one, calls))

def call_uint(url, to, sel):
    return int(rpc(url, "eth_call", [{"to": to, "data": "0x" + sel}, "latest"]), 16)

def block_at(url, ts, hi):
    gt = lambda b: int(rpc(url, "eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)
    th = gt(hi); bt = (th - gt(hi - 10000)) / 10000          # 直近のブロック時間から見当をつける
    g = int(hi - (th - ts) / bt); lo, up = max(1, g - 20000), min(hi, g + 20000)
    if gt(lo) > ts or gt(up) < ts: return g                   # 見当が外れたら見当のまま (±数分の誤差)
    while lo < up:
        mid = (lo + up) // 2
        if gt(mid) < ts: lo = mid + 1
        else: up = mid
    return lo

def logs_all(url, q, frm, to, step):
    rng = [(b, min(b + step - 1, to)) for b in range(frm, to + 1, step)]
    def one(r):
        return rpc(url, "eth_getLogs", [dict(q, fromBlock=hex(r[0]), toBlock=hex(r[1]))])
    with ThreadPoolExecutor(4) as ex:
        return [l for part in ex.map(one, rng) for l in part]

def price(ids):
    u = "https://api.coingecko.com/api/v3/simple/price?ids=%s&vs_currencies=usd" % ",".join(ids)
    return {k: v["usd"] for k, v in json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent": "research"}), timeout=30)).items()}

def run(name, px):
    url, step, booster, gas_id, rw_id = CHAINS[name]
    inc = call_uint(url, booster, "3a088cd2")      # earmarkIncentive()
    lock = call_uint(url, booster, "50940618")     # lockIncentive()
    stk = call_uint(url, booster, "62d28ac7")      # stakerIncentive()
    plat = call_uint(url, booster, "26232a2e")     # platformFee()
    den = call_uint(url, booster, "d73792a9")      # FEE_DENOMINATOR()
    tok = "0x" + rpc(url, "eth_call", [{"to": booster, "data": "0x6a4874a1"}, "latest"])[-40:]  # crv()
    head = int(rpc(url, "eth_blockNumber", []), 16)
    now = int(rpc(url, "eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)
    frm = block_at(url, now - DAYS * 86400, head)
    logs = logs_all(url, {"address": tok, "topics": [T, "0x" + "0" * 24 + booster[2:].lower()]}, frm, head, step)
    tx = defaultdict(lambda: defaultdict(float)); blk = {}
    for l in logs:
        h = l["transactionHash"]; tx[h]["0x" + l["topics"][2][26:]] += int(l["data"], 16) / 1e18; blk[h] = int(l["blockNumber"], 16)
    share = inc / den; pool_share = 1 - (inc + lock + stk + plat) / den
    # 手数料の宛先 = 多くの tx に出てくる宛先
    seen = defaultdict(int)
    for h, by in tx.items():
        for a in by: seen[a] += 1
    calls = []
    for h, by in tx.items():
        tot = sum(by.values())
        if tot <= 0 or len(by) < 3: continue
        cand = [(a, v) for a, v in by.items() if abs(v / tot - share) / share < 0.15]
        if not cand: continue
        caller, rew = min(cand, key=lambda x: x[1])
        fee_addr = {a for a in by if seen[a] > 0.3 * len(tx) and a != caller}
        pools = {a: v for a, v in by.items() if a != caller and a not in fee_addr}
        calls.append(dict(h=h, caller=caller, rew=rew, tot=tot, pools=pools, b=blk[h]))
    # receipt と時刻
    rc = batch(url, [("eth_getTransactionReceipt", [c["h"]]) for c in calls])
    bl = sorted({c["b"] for c in calls})
    bts = dict(zip(bl, [int(x["timestamp"], 16) for x in batch(url, [("eth_getBlockByNumber", [hex(b), False]) for b in bl])]))
    for c, r in zip(calls, rc):
        g = int(r["gasUsed"], 16) * int(r.get("effectiveGasPrice") or "0x0", 16) + int(r.get("l1Fee") or "0x0", 16)
        c["gas"] = g / 1e18 * px[gas_id]; c["from"] = r["from"]; c["to"] = r["to"]; c["t"] = bts[c["b"]]
        c["usd"] = c["rew"] * px[rw_id]
    tot_usd = sum(c["usd"] for c in calls); gas_usd = sum(c["gas"] for c in calls)
    print(f"\n== {name}  Booster {booster}  報酬トークン {tok}")
    print(f"  earmarkIncentive {inc}/{den} ({share:.2%})  lock {lock} staker {stk} platform {plat}  プール数 {call_uint(url, booster, '081e3eda')}")
    print(f"  ブロック {frm}〜{head} ({DAYS} 日)  Booster からの送金 {len(logs)} 件, earmark とみられる tx {len(calls)}")
    if not calls: return dict(chain=name, n=0)
    print(f"  呼び出し報酬 合計 ${tot_usd:.2f}  ガス代 合計 ${gas_usd:.2f}  差し引き ${tot_usd - gas_usd:.2f}")
    who = defaultdict(lambda: [0, 0.0, 0.0])
    for c in calls: w = who[c["caller"]]; w[0] += 1; w[1] += c["usd"]; w[2] += c["gas"]
    print(f"  受取人 {len(who)}  送信者 {len({c['from'] for c in calls})}")
    for a, (n, u, g) in sorted(who.items(), key=lambda x: -x[1][1])[:5]:
        print(f"    {a} {n:5d} 回 報酬 ${u:9.2f} ({u / tot_usd if tot_usd else 0:.0%}) ガス ${g:8.2f}")
    us = sorted(c["usd"] for c in calls); gs = sorted(c["gas"] for c in calls)
    print(f"  1 回の報酬 中央値 ${st.median(us):.3f} 90%点 ${us[int(len(us) * .9)]:.3f} / 1 回のガス 中央値 ${st.median(gs):.4f} 90%点 ${gs[int(len(gs) * .9)]:.4f}")
    print(f"  報酬 > ガス の tx {sum(c['usd'] > c['gas'] for c in calls)}/{len(calls)}")
    # 放置時間: プールごとに前回の earmark からの経過。報酬は一定の速さで貯まると仮定
    last = {}; idle = []; idle_usd = []; gaps = []
    for c in sorted(calls, key=lambda c: c["t"]):
        n = max(1, len(c["pools"])); g = c["gas"] / n
        for p, v in c["pools"].items():
            r = v * share / pool_share * px[rw_id]   # このプールぶんの呼び出し報酬
            if p in last:
                dt = c["t"] - last[p]; gaps.append(dt)
                if dt > 0 and r > g:
                    be = g / (r / dt)                   # ガス代を超えるまでの時間
                    idle.append((dt - be) / 60); idle_usd.append(r - g)
            last[p] = c["t"]
    if gaps:
        gm = sorted(x / 3600 for x in gaps)
        print(f"  同じプールの呼び出し間隔 (時間) 中央値 {st.median(gm):.1f} 25%点 {gm[len(gm) // 4]:.1f} 75%点 {gm[len(gm) * 3 // 4]:.1f}")
    if idle:
        im = sorted(idle)
        print(f"  採算が合ってからの放置 (分) n={len(im)} 中央値 {st.median(im):.0f} 25%点 {im[len(im) // 4]:.0f} 75%点 {im[len(im) * 3 // 4]:.0f}  (採算割れの呼び出し {len(gaps) - len(im)})")
    return dict(chain=name, n=len(calls), usd=tot_usd, gas=gas_usd, top=max(w[1] for w in who.values()) / tot_usd if tot_usd else 0,
                idle_med=st.median(idle) if idle else None)

# Stake DAO v2 の Curve 用 Accountant。harvest(gauges, data, receiver) を誰でも呼べ、
# 報酬の harvestFeePercent ぶん (CRV) を receiver が受け取る。Harvest イベントに harvesterFee が出る
# アドレスの出典: https://github.com/stake-dao/offchain-registry (data/address-book/address-book.json)
SD = {
    "sd-eth": ([TEN % "mainnet", PN % "ethereum-rpc"], 50000, "0x93b4B9bd266fFA8AF68e39EDFa8cFe2A62011Ce0", "ethereum", "curve-dao-token"),
    "sd-arb": (["https://arb1.arbitrum.io/rpc", TEN % "arbitrum", PN % "arbitrum-one-rpc"], 500000, "0x93b4B9bd266fFA8AF68e39EDFa8cFe2A62011Ce0", "ethereum", "curve-dao-token"),
    "sd-base": ([PN % "base-rpc"], 50000, "0x8f872cE018898ae7f218E5a3cE6Fe267206697F8", "ethereum", "curve-dao-token"),
    "sd-op": ([TEN % "optimism"], 50000, "0x8f872cE018898ae7f218E5a3cE6Fe267206697F8", "ethereum", "curve-dao-token"),
}
HARVEST = "0xeaedd1267621f4a8ee97011faf0e67800ad3063714bd179f078c980bb9a3fa3d"

def run_sd(name, px):
    url, step, acc, gas_id, tok_id = SD[name]
    fee = call_uint(url, acc, "89acf147") / 1e18; pfee = call_uint(url, acc, "cd3f29e9") / 1e18
    tok = "0x" + rpc(url, "eth_call", [{"to": acc, "data": "0x99248ea7"}, "latest"])[-40:]
    head = int(rpc(url, "eth_blockNumber", []), 16)
    now = int(rpc(url, "eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)
    frm = block_at(url, now - DAYS * 86400, head)
    logs = logs_all(url, {"address": acc, "topics": [HARVEST]}, frm, head, step)
    print(f"\n== {name}  Stake DAO Accountant {acc}  報酬トークン {tok}")
    print(f"  harvestFee {fee:.3%}  protocolFee {pfee:.1%}  ブロック {frm}〜{head} ({DAYS} 日)  Harvest イベント {len(logs)}")
    if not logs: return dict(chain=name, n=0)
    ev = []
    for l in logs:
        d = l["data"][2:]; w = [int(d[i:i + 64], 16) for i in range(0, len(d), 64)]
        ev.append(dict(h=l["transactionHash"], vault="0x" + l["topics"][1][26:], amt=w[2] / 1e18, hf=w[4] / 1e18, b=int(l["blockNumber"], 16)))
    hs = sorted({e["h"] for e in ev}); rc = dict(zip(hs, batch(url, [("eth_getTransactionReceipt", [h]) for h in hs])))
    bl = sorted({e["b"] for e in ev})
    bts = dict(zip(bl, [int(x["timestamp"], 16) for x in batch(url, [("eth_getBlockByNumber", [hex(b), False]) for b in bl])]))
    tx = {}
    for h in hs:
        r = rc[h]; g = int(r["gasUsed"], 16) * int(r.get("effectiveGasPrice") or "0x0", 16) + int(r.get("l1Fee") or "0x0", 16)
        es = [e for e in ev if e["h"] == h]
        tx[h] = dict(gas=g / 1e18 * px[gas_id], frm=r["from"], to=r["to"], usd=sum(e["hf"] for e in es) * px[tok_id], n=len(es), t=bts[es[0]["b"]])
    tot = sum(t["usd"] for t in tx.values()); gas = sum(t["gas"] for t in tx.values())
    print(f"  harvest の tx {len(tx)}  呼び出し報酬 合計 ${tot:.2f}  ガス代 合計 ${gas:.2f}  差し引き ${tot - gas:.2f}")
    who = defaultdict(lambda: [0, 0.0, 0.0])
    for t in tx.values(): w = who[t["frm"]]; w[0] += 1; w[1] += t["usd"]; w[2] += t["gas"]
    print(f"  送信者 {len(who)}  呼び出し先 {dict(Counter_(t['to'] for t in tx.values()))}")
    for a, (n, u, g) in sorted(who.items(), key=lambda x: -x[1][1])[:5]:
        print(f"    {a} {n:5d} 回 報酬 ${u:9.2f} ({u / tot if tot else 0:.0%}) ガス ${g:8.2f}")
    us = sorted(t["usd"] for t in tx.values()); gs = sorted(t["gas"] for t in tx.values())
    print(f"  1 回の報酬 中央値 ${st.median(us):.3f} 90%点 ${us[int(len(us) * .9)]:.3f} / 1 回のガス 中央値 ${st.median(gs):.4f} 90%点 ${gs[int(len(gs) * .9)]:.4f}")
    print(f"  報酬 > ガス の tx {sum(t['usd'] > t['gas'] for t in tx.values())}/{len(tx)}")
    last = {}; idle = []; gaps = []
    for e in sorted(ev, key=lambda e: bts[e["b"]]):
        t = bts[e["b"]]; r = e["hf"] * px[tok_id]; g = tx[e["h"]]["gas"] / tx[e["h"]]["n"]
        if e["vault"] in last:
            dt = t - last[e["vault"]]; gaps.append(dt)
            if dt > 0 and r > g: idle.append((dt - g / (r / dt)) / 60)
        last[e["vault"]] = t
    if gaps:
        gm = sorted(x / 3600 for x in gaps)
        print(f"  同じ vault の harvest 間隔 (時間) 中央値 {st.median(gm):.1f} 25%点 {gm[len(gm) // 4]:.1f} 75%点 {gm[len(gm) * 3 // 4]:.1f}  vault 数 {len(last)}")
    if idle:
        im = sorted(idle)
        print(f"  採算が合ってからの放置 (分) n={len(im)} 中央値 {st.median(im):.0f} 25%点 {im[len(im) // 4]:.0f} 75%点 {im[len(im) * 3 // 4]:.0f}  (採算割れ {len(gaps) - len(im)})")
    return dict(chain=name, n=len(tx), usd=tot, gas=gas, top=max(w[1] for w in who.values()) / tot if tot else 0, idle_med=st.median(idle) if idle else None)

def Counter_(it):
    c = defaultdict(int)
    for x in it: c[x] += 1
    return c

if __name__ == "__main__":
    names = sys.argv[1:] or list(CHAINS) + list(SD)
    px = price(["balancer", "ethereum", "xdai", "polygon-ecosystem-token", "avalanche-2", "frax-ether", "curve-dao-token"])
    print("価格 (CoinGecko, 取得時点)", px, time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
    res = []
    for n in names:
        try: res.append(run_sd(n, px) if n in SD else run(n, px))
        except Exception as e: print(f"\n== {n} 失敗: {str(e)[:200]}")
    print("\nまとめ", json.dumps(res, ensure_ascii=False))
