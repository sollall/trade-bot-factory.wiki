"""薄い Uniswap V3 型プールのヒゲを拾い、誰が作って誰が戻したかを分ける (標準ライブラリだけ・鍵不要・読むだけ)。

ヒゲ = 薄いプールの値段が、同じ組の厚いプール (基準) の直前の値段から X 以上離れた Swap (直前は X 未満だったもの)。
それぞれのヒゲについて、そのあと薄いプールで最初に起きた Swap (= 戻した取引) を見て、
  サンドイッチ   作った tx と戻した tx の送り手が同じで、同じブロック
  同じブロック   別の送り手が同じブロックで戻した
  N ブロック後   後のブロックで戻った
  戻らず         6 ブロック以内に戻らなかった
に分ける。前後 6 ブロックで 1inch 指値 (OrderFilled) と CoW (Trade) の約定があったか、そこに金のトークンが入っていたかも数える。

  python3 wick_pickup.py --thin 0x7cb85f75e61226060453a997a7733f76707df337 --ref 0x5ae13baaef0620fdae1d355495dc51a17adb4082 \
      --token 0x45804880de22913dafe09f4980848ece6ecbaf78 --days 30
既定の RPC は https://rpc.mevblocker.io (ARB_RPC_ETHEREUM で上書き)。公開 RPC なので遅い。
"""
import argparse, bisect, collections, json, os, time, urllib.request

SWAP = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
ORDER_FILLED = "0xfec331350fce78ba658e082a71da20ac9f8d798a99b3c79681c8440cbfe77e07"   # 1inch Limit Order Protocol v4
COW_TRADE = "0xa07a543ab8a018198e99ca0184c93fe9050a79400a0a723441f84de1d972cc17"      # CoW GPv2Settlement
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
LOP = "0x111111125421ca6dc452d289314280a0f8842a65"
COW = "0x9008d19f58aabd9ed0d60971565aa8510560ab41"
URL = os.environ.get("ARB_RPC_ETHEREUM", "https://rpc.mevblocker.io")


def call(m, p):
    err = None
    for i in range(6):
        try:
            req = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode(),
                                         {"content-type": "application/json", "user-agent": "research"})
            res = json.load(urllib.request.urlopen(req, timeout=40))
            if "result" in res:
                return res["result"]
            err = res.get("error")
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(2 + 3 * i)
    raise RuntimeError(f"{m}: {err}")


def word(data, i):
    return int(data[2 + 64 * i: 66 + 64 * i], 16)


def swaps(pool, frm, to, step):
    """(ブロック, ログ番号, token1/token0 の値段 (生の単位), tx) を古い順に"""
    out, a = [], frm
    while a <= to:
        b = min(to, a + step - 1)
        for lg in call("eth_getLogs", [{"address": pool, "topics": [SWAP], "fromBlock": hex(a), "toBlock": hex(b)}]):
            if not lg.get("removed"):
                out.append((int(lg["blockNumber"], 16), int(lg["logIndex"], 16), (word(lg["data"], 2) / 2**96) ** 2, lg["transactionHash"]))
        a = b + 1
    return sorted(out)


_tx = {}


def tx(h):
    if h not in _tx:
        t, rc = call("eth_getTransactionByHash", [h]), call("eth_getTransactionReceipt", [h])
        _tx[h] = (t["from"].lower(), rc["logs"])
    return _tx[h]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thin", required=True, help="薄いプール")
    ap.add_argument("--ref", required=True, help="厚いプール (基準)。token0 / token1 の並びと桁が薄いプールとそろっていること (例: PAXG/USDT と PAXG/USDC)")
    ap.add_argument("--token", required=True, help="数える金のトークン (1inch / CoW の約定に入っていたか)")
    ap.add_argument("--days", type=float, default=30)
    ap.add_argument("--x", type=float, default=0.01, help="ヒゲとみなす離れ")
    ap.add_argument("--step", type=int, default=1000)
    a = ap.parse_args()
    head = int(call("eth_blockNumber", []), 16)
    frm = head - int(a.days * 86400 / 12)
    thin, ref = swaps(a.thin.lower(), frm, head, a.step), swaps(a.ref.lower(), frm, head, a.step)
    rk = [(r[0], r[1]) for r in ref]
    kinds = collections.Counter()
    for i, (s0, s1) in enumerate(zip(thin, thin[1:])):
        j = bisect.bisect_right(rk, (s1[0], s1[1])) - 1
        if j < 0:
            continue
        p = ref[j][2]
        dev, dev0 = s1[2] / p - 1, s0[2] / p - 1
        if abs(dev) < a.x or abs(dev0) >= a.x:
            continue
        nxt = thin[i + 2] if i + 2 < len(thin) else None
        maker = tx(s1[3])[0]
        if nxt is None or nxt[0] > s1[0] + 5:
            kind = "戻らず"
        elif nxt[0] == s1[0]:
            kind = "サンドイッチ" if tx(nxt[3])[0] == maker else "同じブロック"
        else:
            kind = f"{nxt[0] - s1[0]} ブロック後"
        kinds[kind] += 1
        logs = call("eth_getLogs", [{"address": [LOP, COW], "fromBlock": hex(s1[0]), "toBlock": hex(s1[0] + 5)}])
        hs = {lg["transactionHash"] for lg in logs if lg["topics"][0] in (ORDER_FILLED, COW_TRADE)}
        gold = sum(1 for h in hs if any(lg["address"].lower() == a.token.lower() and lg["topics"][0] == TRANSFER for lg in tx(h)[1]))
        # 値段は token1/token0。向きは基準と同じなので、離れの符号だけ見る
        print(f"ブロック {s1[0]}  離れ {dev:+.1%}  {kind:8s}  前後 6 ブロックの 1inch指値/CoW の約定 {len(hs)} 件 (うち金のトークン入り {gold})  {s1[3]}")
    print("内訳:", dict(kinds))


if __name__ == "__main__":
    main()
