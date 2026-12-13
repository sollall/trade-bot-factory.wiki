"""Solana の指定秒のブロックを取り、wSOL と USDC/USDT が逆向きに動いた (tx, owner) ごとの約定値段を出す。
使い方: python sol_wick.py <unix 秒> [...]   -> 秒ごとに、前後 1 秒のブロックの SOL⇔USDC/USDT の約定と、中央値から 0.4% 以上離れたものを出す
公開 RPC (api.mainnet-beta.solana.com) だけ。鍵は不要、読み取りだけ。
"""
import json, statistics, sys, time, urllib.request

RPC = "https://api.mainnet-beta.solana.com"
WSOL = "So11111111111111111111111111111111111111112"
STABLE = {"EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "USDC", "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": "USDT"}


def rpc(method, params, tries=8):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(RPC, body, {"content-type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                j = json.load(r)
            if "error" in j:
                if j["error"].get("code") in (-32007, -32009):  # skipped slot
                    return None
                raise RuntimeError(j["error"])
            return j["result"]
        except Exception as e:
            time.sleep(2 + 3 * i)
            err = e
    raise err


def block_time(slot):
    for s in range(slot, slot + 10):
        t = rpc("getBlockTime", [s])
        if t is not None:
            return s, t
    raise RuntimeError("no block")


def find_slot(ts):
    hi = rpc("getSlot", [])
    _, thi = block_time(hi)
    lo = hi - int((thi - ts) / 0.4) - 3000
    while hi - lo > 1:
        mid = (lo + hi) // 2
        _, t = block_time(mid)
        if t < ts:
            lo = mid
        else:
            hi = mid
    return hi


def swaps(block):
    for tx in block.get("transactions", []):
        meta = tx.get("meta") or {}
        if meta.get("err"):
            continue
        sig = tx["transaction"]["signatures"][0]
        signer = tx["transaction"]["message"]["accountKeys"][0]
        d = {}
        for side, sgn in (("preTokenBalances", -1), ("postTokenBalances", 1)):
            for b in meta.get(side) or []:
                k = (b.get("owner"), b["mint"])
                amt = float(b["uiTokenAmount"]["uiAmount"] or 0)
                d[k] = d.get(k, 0) + sgn * amt
        owners = {o for o, _ in d}
        for o in owners:
            sol = d.get((o, WSOL), 0)
            for m, name in STABLE.items():
                usd = d.get((o, m), 0)
                if abs(sol) > 1e-6 and abs(usd) > 1e-3 and sol * usd < 0:
                    yield {"sig": sig, "signer": signer, "owner": o, "sol": sol, "usd": usd, "stable": name,
                           "price": abs(usd / sol), "idx": block["transactions"].index(tx)}


def show(ts, rows):
    pools = [r for r in rows if r["owner"] != r["signer"]]
    med = statistics.median(r["price"] for r in pools)
    print(f"== {ts}  約定 (プール側) {len(pools)}  中央値 {med:.4f}")
    for r in sorted(pools, key=lambda r: (r["slot"], r["idx"])):
        dev = (r["price"] / med - 1) * 100
        if abs(dev) >= 0.4:
            print(f"slot {r['slot']} #{r['idx']:4d} t={r['blockTime']} owner={r['owner']} {r['stable']} sol={r['sol']:+.4f} "
                  f"usd={r['usd']:+.2f} px={r['price']:.4f} dev={dev:+.2f}% sig={r['sig']}")


def main():
    for ts in map(int, sys.argv[1:]):
        s0 = find_slot(ts - 1)
        rows = []
        s = s0
        while True:
            b = rpc("getBlock", [s, {"encoding": "json", "maxSupportedTransactionVersion": 1,
                                     "transactionDetails": "full", "rewards": False}])
            if b is not None:
                if b["blockTime"] > ts + 1:
                    break
                for r in swaps(b):
                    r.update(slot=s, blockTime=b["blockTime"])
                    rows.append(r)
            s += 1
            time.sleep(0.3)
        show(ts, rows)


if __name__ == "__main__":
    main()
