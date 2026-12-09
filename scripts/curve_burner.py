"""Curve の競売式 fee burner (DutchAuctionBurner) の約定を数える。

公開 API だけ・読み取りだけ・鍵不要。python3 -I curve_burner.py
- CoW の公開 API: burner を owner とする約定 (trades)、注文の指値 (orders)、ソルバーの競争 (solver_competition)
- 公開 RPC: burner の LotStaged / Taken イベント (直接 take した人)、tx の送り主、ブロック時刻
- DefiLlama の過去価格: 約定時点の市場価格 (割引率の基準)
アドレスの出典: https://docs.curve.finance/developer/fees/dutch-auction-burner
"""
import json, time, urllib.request, urllib.parse
from collections import Counter

UA = {"User-Agent": "research", "Content-Type": "application/json"}
BURNER = "0xc014A92C76709D6c7f7c7841823b7164D6D2AbD4"  # Ethereum
OTHER = {  # CoW API のネットワーク名: burner
    "xdai": "0xCfAaAf26C60Ba300F95220b8c3D99D23F962A2A3",
    "arbitrum_one": "0x66a81a7f703C8306b425C397E8E85965cdf71698",
    "base": "0x275cABb174d5962B5e532e49bcC7e546Da570a31",
    "polygon": "0x3Fe661204F04ce0793D40FeC90aEEd6539dfa788",
}
RPC = "https://rpc.mevblocker.io"  # getLogs は 1 回 10,000 ブロックまで
RPC2 = "https://ethereum-rpc.publicnode.com"
T_TAKEN = "0xb3ec1b9819bd7acdc5dced75778ce2510829c094f1ab60da8dc13f1780371d09"
T_LOT = "0x975d6df2994d6289bd117d40b5be204c50ab26615ff9bb5685b2efd9ec49a892"
FROM_BLOCK = 26_400_000  # 2026-11 の burner 差し替えより前


def get(url, data=None):
    for i in range(4):
        try:
            req = urllib.request.Request(url, data, UA)
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    raise RuntimeError(url)


def rpc(m, p, url=RPC):
    r = get(url, json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode())
    if "error" in r:
        raise RuntimeError(r["error"])
    return r["result"]


def cow(net, path):
    time.sleep(0.3)
    return get("https://api.cow.fi/%s/api/%s" % (net, path))


def llama(ts, tokens):
    q = ",".join("ethereum:" + t for t in tokens)
    d = get("https://coins.llama.fi/prices/historical/%d/%s" % (ts, q)) or {}
    return {k.split(":")[1].lower(): v for k, v in d.get("coins", {}).items()}


def takes_analysis(takes):
    """直接 take の割引率: 払った crvUSD と、受け取ったトークンの市場価値 (DefiLlama) を比べる。ガス代も引く。"""
    if not takes:
        return
    ev = []
    for l in takes:
        d = [int(l["data"][2 + 64 * i: 66 + 64 * i], 16) for i in range(4)]
        ev.append({"token": "0x" + l["topics"][1][-40:], "caller": "0x" + l["topics"][2][-40:],
                   "amount": d[1], "payment": d[2] / 1e18, "block": int(l["blockNumber"], 16), "tx": l["transactionHash"]})
    blocks = sorted({e["block"] for e in ev})
    bts = {}
    for b in blocks:
        bts[b] = int(rpc("eth_getBlockByNumber", [hex(b), False], RPC2)["timestamp"], 16)
    toks = sorted({e["token"] for e in ev})
    dec, sym = {}, {}
    for i in range(0, len(toks), 50):
        cur = get("https://coins.llama.fi/prices/current/" + ",".join("ethereum:" + t for t in toks[i:i + 50])) or {}
        for k, v in cur.get("coins", {}).items():
            dec[k.split(":")[1].lower()] = v.get("decimals")
            sym[k.split(":")[1].lower()] = v.get("symbol")
    q = {"ethereum:" + t: sorted({bts[e["block"]] for e in ev if e["token"] == t}) for t in toks}
    hist = {}
    keys = list(q)
    for i in range(0, len(keys), 20):
        sub = {k: q[k] for k in keys[i:i + 20]}
        r = get("https://coins.llama.fi/batchHistorical?coins=" + urllib.parse.quote(json.dumps(sub)) + "&searchWidth=600") or {}
        for k, v in r.get("coins", {}).items():
            hist[k.split(":")[1].lower()] = v.get("prices", [])
        time.sleep(0.5)
    gas = {}
    for tx in sorted({e["tx"] for e in ev}):
        rc = rpc("eth_getTransactionReceipt", [tx], RPC2) or rpc("eth_getTransactionReceipt", [tx])
        if not rc:
            gas[tx] = (0, "?", None); continue
        gas[tx] = (int(rc["gasUsed"], 16) * int(rc.get("effectiveGasPrice", "0x0"), 16), rc["from"].lower(), rc["to"])
    eth_now = (get("https://coins.llama.fi/prices/current/ethereum:0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2") or {}).get("coins", {})
    eth_px = list(eth_now.values())[0]["price"] if eth_now else 0
    rows = []
    for e in ev:
        t = e["token"]; ts = bts[e["block"]]
        ps = hist.get(t) or []
        if not ps or dec.get(t) is None:
            rows.append(dict(e, value=None, ts=ts)); continue
        p = min(ps, key=lambda x: abs(x["timestamp"] - ts))
        if abs(p["timestamp"] - ts) > 3600:
            rows.append(dict(e, value=None, ts=ts)); continue
        rows.append(dict(e, value=e["amount"] / 10 ** dec[t] * p["price"], ts=ts))
    priced = [r for r in rows if r["value"]]
    tv = sum(r["value"] for r in priced); tp = sum(r["payment"] for r in priced)
    # 1 tx の中に複数 take があるのでガスは tx 単位で数える
    txs = {r["tx"] for r in priced}
    gas_usd = sum(gas[t][0] for t in txs) / 1e18 * eth_px
    print("直接 take %d 件 (tx %d 本)、価格が分かったのは %d 件" % (len(rows), len({r['tx'] for r in rows}), len(priced)))
    print("  受け取った市場価値 %.0f ドル、払った %.0f crvUSD、差 %.0f ドル (割引 %.2f%%)、ガス代 約 %.0f ドル (今の ETH 価格で換算)" % (
        tv, tp, tv - tp, 100 * (1 - tp / tv) if tv else 0, gas_usd))
    ds = sorted(1 - r["payment"] / r["value"] for r in priced)
    if ds:
        print("  1 件の割引: 中央値 %.2f%%、25%% 点 %.2f%%、75%% 点 %.2f%%、最小 %.2f%%、最大 %.2f%%" % (
            100 * ds[len(ds) // 2], 100 * ds[len(ds) // 4], 100 * ds[3 * len(ds) // 4], 100 * ds[0], 100 * ds[-1]))
    by_week = {}
    for r in priced:
        w = time.strftime("%Y-%m-%d", time.gmtime(r["ts"]))
        a = by_week.setdefault(w, [0, 0, 0, set()]); a[0] += r["value"]; a[1] += r["payment"]; a[2] += 1; a[3].add(r["caller"])
    for w, a in sorted(by_week.items()):
        print("  %s: %d 件、市場価値 %.0f ドル、割引 %.2f%%、呼び出し者 %d" % (w, a[2], a[0], 100 * (1 - a[1] / a[0]), len(a[3])))
    by_c = {}
    for r in priced:
        a = by_c.setdefault(r["caller"], [0, 0, 0, set()]); a[0] += r["value"]; a[1] += r["payment"]; a[2] += 1; a[3].add(gas[r["tx"]][1])
    print("  呼び出し者 (Taken の caller) ごと:")
    for c, a in sorted(by_c.items(), key=lambda x: -(x[1][0] - x[1][1])):
        print("    %s %3d 件 市場価値 %8.0f 差 %7.0f ドル (割引 %.2f%%) tx 送り主 %d 人" % (c, a[2], a[0], a[0] - a[1], 100 * (1 - a[1] / a[0]), len(a[3])))
    # 速さ: 窓の開始からの経過時間
    dt = sorted((r["ts"] - (r["ts"] // 86400) * 86400) / 3600 for r in priced)
    if dt:
        print("  窓の開始 (00:00 UTC) から約定までの時間: 中央値 %.1f 時間、最短 %.1f、最長 %.1f" % (dt[len(dt) // 2], dt[0], dt[-1]))
    unp = [r for r in rows if not r["value"]]
    print("  価格が取れなかった take: %d 件 (払った額の合計 %.0f crvUSD)" % (len(unp), sum(r["payment"] for r in unp)))
    top = sorted(priced, key=lambda r: -r["value"])[:10]
    print("  大きい順 10 件:")
    for r in top:
        print("    %s %-8s 価値 %8.0f 払い %8.0f 割引 %.2f%% caller %s" % (time.strftime("%m-%d %H:%M", time.gmtime(r["ts"])),
              sym.get(r["token"], r["token"][:8]), r["value"], r["payment"], 100 * (1 - r["payment"] / r["value"]), r["caller"][:10]))


def main():
    end = int(rpc("eth_blockNumber", []), 16)
    # 1) burner のイベント
    logs, b = [], FROM_BLOCK
    while b <= end:
        logs += rpc("eth_getLogs", [{"address": BURNER, "fromBlock": hex(b), "toBlock": hex(min(end, b + 9999))}])
        b += 10000
    lots = [l for l in logs if l["topics"][0] == T_LOT]
    takes = [l for l in logs if l["topics"][0] == T_TAKEN]
    print("ブロック %d〜%d: LotStaged %d 件、Taken (直接 take) %d 件、その他 %d 件" % (
        FROM_BLOCK, end, len(lots), len(takes), len(logs) - len(lots) - len(takes)))
    windows = Counter(time.strftime("%Y-%m-%d", time.gmtime(int(l["data"][2 + 64 * 3: 66 + 64 * 3], 16))) for l in lots)
    print("競売の窓 (UTC の開始日): 記録数", dict(windows))
    lot_tokens = {"0x" + l["topics"][1][-40:] for l in lots}
    print("競売にかかった銘柄の数:", len(lot_tokens))
    w0 = [int(lots[0]["data"][2 + 64 * i: 66 + 64 * i], 16) for i in range(5)] if lots else None
    if w0:
        print("1 ロットの値段: 開始 %.0f crvUSD → 下限 %.0f crvUSD (%d 秒)" % (w0[1] / 1e18, w0[2] / 1e18, w0[4] - w0[3]))
    takes_analysis(takes)

    # 2) CoW 経由の約定
    trades = cow("mainnet", "v2/trades?owner=" + BURNER) or []
    rows, solvers, bidders_all = [], Counter(), Counter()
    for t in sorted(trades, key=lambda x: x["blockNumber"]):
        blk = rpc("eth_getBlockByNumber", [hex(t["blockNumber"]), False], RPC2)
        ts = int(blk["timestamp"], 16)
        tx = rpc("eth_getTransactionByHash", [t["txHash"]], RPC2)
        order = cow("mainnet", "v1/orders/" + t["orderUid"]) or {}
        comp = cow("mainnet", "v2/solver_competition/by_tx_hash/" + t["txHash"]) or {}
        bids = [s for s in comp.get("solutions", []) if any(o.get("id") == t["orderUid"] for o in s.get("orders", []))]
        bidders = {s["solverAddress"] for s in bids}
        for s in bidders:
            bidders_all[s] += 1
        solvers[tx["from"].lower()] += 1
        px = llama(ts, [t["sellToken"], t["buyToken"]])
        ps, pb = px.get(t["sellToken"].lower()), px.get(t["buyToken"].lower())
        dec = (ps or {}).get("decimals", 18)
        sell = int(t["sellAmount"]) / 10 ** dec
        buy = int(t["buyAmount"]) / 1e18
        limit = int(order.get("buyAmount", 0)) / 1e18
        sv = sell * ps["price"] if ps else None
        bv = buy * (pb["price"] if pb else 1.0)
        disc = (1 - bv / sv) if sv else None
        rows.append((ts, t, ps, sell, sv, bv, limit, disc, len(bidders)))
        print("%s %-8s 売り %.4g (%s ドル) → crvUSD %.2f (指値 %.2f) 割引 %s 入札ソルバー %d 送り主 %s" % (
            time.strftime("%m-%d %H:%M", time.gmtime(ts)), (ps or {}).get("symbol", t["sellToken"][:10]), sell,
            "%.2f" % sv if sv else "?", bv, limit, "%.2f%%" % (100 * disc) if disc is not None else "?",
            len(bidders), tx["from"][:10]))
    tot_s = sum(r[4] for r in rows if r[4])
    tot_b = sum(r[5] for r in rows if r[4])
    print("CoW 経由の約定 %d 件、価格の分かる分の市場価値 %.0f ドル、受け取り %.0f crvUSD、加重割引 %.2f%%" % (
        len(rows), tot_s, tot_b, 100 * (1 - tot_b / tot_s) if tot_s else 0))
    print("約定を出したソルバー (tx の送り主):", dict(solvers))
    print("入札したソルバーの延べ数:", len(bidders_all), dict(bidders_all))

    # 3) 他チェーン (CoW API で約定件数だけ)
    for net, addr in OTHER.items():
        tr = cow(net, "v2/trades?owner=" + addr)
        print("%s: CoW 経由の約定 %s 件" % (net, len(tr) if tr is not None else "取得失敗"))


if __name__ == "__main__":
    main()
