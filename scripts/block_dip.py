"""アルトの主なプールで、ブロックをまたいで残った急な値動きに指値を置いていたら戻りで取れたか (標準ライブラリだけ・鍵不要・読むだけ)。

  python3 block_dip.py pools <eth|base|bsc|arbitrum> <出力.json> [--pages 10]     # GeckoTerminal の出来高上位 (1 分 30 回まで)
  python3 block_dip.py fetch <net> <pools.json> <出力.jsonl> [--days 7]
  python3 block_dip.py study <net> <pools.json> <swaps.jsonl> [--pool 0x..]

見るのは「ブロックの終わりの値段」だけ。同じブロックの中で作って戻すヒゲ (サンドイッチ・同じブロックの裁定) は、
ブロックの終わりには消えているので入らない。外から置いた指値が間に合うのは、ブロックの終わりに残った動きだけ。

  置き方   1 つ前の取引のあったブロックの終わりの値段 pre から d だけ離して買い指値 (pre × (1 − d))。売りは pre × (1 + d)
  約定     ブロックの終わりの値段が、指値をさらに「プールの手数料 + 0.1%」以上通り抜けたとき、指値の値段で約定したとみなす
           (ソルバーがプールで買って指値に渡すとき、手数料を払っても利益が出る幅)
  手仕舞い  N 秒後のプールの値段で成行。プールの手数料を引く。滑り・ガス代は引いていない
読めるのは Uniswap V3 型・V2 型・Uniswap V4。相手が WETH / USDC / USDT / DAI などのプールだけ。
"""
import bisect, collections, json, re, statistics, sys, time, urllib.request

NET = {
    "eth": dict(rpc="https://rpc.mevblocker.io", step=1000, v4="0x000000000004444c5dc75cb358380d2e3de08a90",
                quote={"0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2", "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48",
                       "0xdac17f958d2ee523a2206206994597c13d831ec7", "0x6b175474e89094c44da98b954eedeac495271d0f",
                       "0x0000000000000000000000000000000000000000"}),
    "base": dict(rpc="https://base-rpc.publicnode.com", step=2000, chunk=5, v4="0x498581ff718922c3f8e6a244956af099b2652b2b",
                 quote={"0x4200000000000000000000000000000000000006", "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913",
                        "0x0000000000000000000000000000000000000000"}),
    "bsc": dict(rpc="https://bsc-rpc.publicnode.com", step=2000, v4=None, chunk=5,
                quote={"0xbb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c", "0x55d398326f99059ff775485246999027b3197955",
                       "0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d", "0x8d0d000ee44948fc98c9b98a4fa4921476f08b0d"}),
    "arbitrum": dict(rpc="https://arb1.arbitrum.io/rpc", step=5000, v4=None,
                     quote={"0x82af49447d8a07e3bd95bd0d56f35241523fbab1", "0xaf88d065e77c8cc2239327c5edb3a432268e5831",
                            "0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9"}),
}
V3 = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
PCS3 = "0x19b47279256b2a23a1665c810c8d55a1758940ee09377d4f8d26497a3577dc83"
V2SYNC = "0x1c411e9a96e071241c2f21f7726b17ae89e3cab4c78be50e062b03a9fffbbad1"
V4 = "0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f"
URL = ""


def get(url):
    req = urllib.request.Request(url, headers={"accept": "application/json", "user-agent": "research"})
    return json.load(urllib.request.urlopen(req, timeout=40))


def call(m, p, tries=6):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode(),
                                         {"content-type": "application/json", "user-agent": "research"})
            res = json.load(urllib.request.urlopen(req, timeout=60))
            if "result" in res:
                return res["result"]
            err = res.get("error")
            if m == "eth_getLogs":
                raise ValueError(err)
        except ValueError:
            raise
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(1 + 2 * i)
    raise RuntimeError(f"{m}: {err}")


def word(data, i):
    return int(data[2 + 64 * i: 66 + 64 * i], 16)


def cmd_pools(net, out, pages):
    quote, pools = NET[net]["quote"], []
    for page in range(1, pages + 1):
        for _ in range(6):
            try:
                j = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/pools?page={page}&sort=h24_volume_usd_desc")
                break
            except Exception as e:  # noqa: BLE001
                print("待つ", e, flush=True)
                time.sleep(25)
        else:
            break
        for p in j["data"]:
            a, r = p["attributes"], p["relationships"]
            t = [r["base_token"]["data"]["id"].split("_", 1)[1].lower(), r["quote_token"]["data"]["id"].split("_", 1)[1].lower()]
            inq = [x in quote for x in t]
            if sum(inq) != 1:           # 相手がちょうど片方だけのプール (アルト/基軸)
                continue
            base = t[inq.index(False)]
            qt = t[inq.index(True)]
            m = re.search(r"([\d.]+)%", a["name"])
            pools.append(dict(address=a["address"].lower(), name=a["name"], dex=r["dex"]["data"]["id"], base=base, quote=qt,
                              base0=int(base, 16) < int(qt, 16), fee=float(m.group(1)) / 100 if m else 0.003,
                              liq=float(a["reserve_in_usd"] or 0), vol24=float(a["volume_usd"]["h24"] or 0),
                              created=a.get("pool_created_at")))
        time.sleep(2.5)
    json.dump(pools, open(out, "w"), ensure_ascii=False, indent=1)
    print(len(pools), "プール")


def logs(flt, frm, to, step):
    a = frm
    while a <= to:
        b = min(to, a + step - 1)
        try:
            got = call("eth_getLogs", [dict(flt, fromBlock=hex(a), toBlock=hex(b))])
        except ValueError as e:
            if step <= 10:
                raise RuntimeError(e)
            step = max(10, step // 2)
            continue
        yield from got
        a = b + 1


def cmd_fetch(net, pools_path, out, days):
    cfg = NET[net]
    head = int(call("eth_blockNumber", []), 16) - 5
    ts = lambda b: int(call("eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)  # noqa: E731
    t_head = ts(head)
    sec = (t_head - ts(head - 50000)) / 50000
    frm = head - int(days * 86400 / sec)
    pools = json.load(open(pools_path))
    plain = [p["address"] for p in pools if len(p["address"]) == 42]
    ids = [p["address"] for p in pools if len(p["address"]) == 66]
    ch = cfg.get("chunk", len(plain) or 1)       # 公開 RPC によっては、1 回に指定できるアドレスが少ない
    flts = [dict(address=plain[i:i + ch], topics=[[V3, PCS3, V2SYNC]]) for i in range(0, len(plain), ch)]
    if ids and cfg["v4"]:
        flts.append(dict(address=cfg["v4"], topics=[V4, ids]))
    n, v4fee = 0, {}
    with open(out, "w") as f:
        f.write(json.dumps({"head": head, "t_head": t_head, "sec": sec, "frm": frm}) + "\n")
        for flt in flts:
            last = {}        # (プール, ブロック) ごとに、最後のログの値段だけ残す
            cur = None
            for lg in logs(flt, frm, head, cfg["step"]):
                if lg.get("removed"):
                    continue
                d, t = lg["data"], lg["topics"][0]
                blk, li = int(lg["blockNumber"], 16), int(lg["logIndex"], 16)
                if t == V4:
                    pool, ratio = lg["topics"][1], (word(d, 2) / 2**96) ** 2
                    v4fee[pool] = word(d, 5) / 1e6
                elif t == V2SYNC:
                    r0, r1 = word(d, 0), word(d, 1)
                    pool, ratio = lg["address"].lower(), (r1 / r0 if r0 else 0)
                else:
                    pool, ratio = lg["address"].lower(), (word(d, 2) / 2**96) ** 2
                if not ratio:
                    continue
                if cur is not None and blk != cur:
                    for (pl, b), (_, r, c) in last.items():
                        f.write(json.dumps([pl, b, r, c]) + "\n")
                    n += len(last)
                    last = {}
                    if n % 20000 < len(plain):
                        print(f"{n} 行  {100 * (blk - frm) / (head - frm):.0f}%", flush=True)
                cur = blk
                k = (pool, blk)
                c = last[k][2] + 1 if k in last else 1
                if k not in last or li > last[k][0]:
                    last[k] = (li, ratio, c)
                else:
                    last[k] = (last[k][0], last[k][1], c)
            for (pl, b), (_, r, c) in last.items():
                f.write(json.dumps([pl, b, r, c]) + "\n")
        f.write(json.dumps({"v4fee": v4fee}) + "\n")
    print("終わり", n)


def stat(xs):
    if not xs:
        return "—"
    return f"{100 * statistics.mean(xs):+.2f}% / {100 * statistics.median(xs):+.2f}% / {100 * sum(x > 0 for x in xs) / len(xs):.0f}%"


def cmd_study(net, pools_path, swaps_path, only):
    pools = {p["address"]: p for p in json.load(open(pools_path))}
    series = collections.defaultdict(list)
    with open(swaps_path) as f:
        meta = json.loads(f.readline())
        for line in f:
            row = json.loads(line)
            if isinstance(row, dict):
                for k, v in row["v4fee"].items():
                    if k in pools and v < 0.5:
                        pools[k]["fee"] = v
                continue
            pl, b, r, c = row
            p = pools.get(pl)
            if p and r:
                series[pl].append((b, r if p["base0"] else 1 / r))
    sec, span_days = meta["sec"], (meta["head"] - meta["frm"]) * meta["sec"] / 86400
    HS = [12, 60, 300, 3600]
    DS = [0.01, 0.02, 0.03, 0.05]
    tot = collections.defaultdict(list)      # (向き, d, h) -> 損益
    per = collections.defaultdict(list)      # (プール, 向き, d) -> (ブロック, 300 秒後の損益)
    days = collections.defaultdict(set)
    print(f"{net}: {len(series)} プール, {span_days:.1f} 日, 1 ブロック {sec:.2f} 秒")
    for pl, s in series.items():
        if only and pl != only:
            continue
        s.sort()
        p = pools[pl]
        fee = p["fee"]
        blocks = [x[0] for x in s]
        for i in range(1, len(s)):
            b, px = s[i]
            pre = s[i - 1][1]
            disp = px / pre - 1
            for d in DS:
                need = d + fee + 0.001
                if disp <= -need:
                    side, fill = "買い", pre * (1 - d)
                elif disp >= need:
                    side, fill = "売り", pre * (1 + d)
                else:
                    continue
                for h in HS:
                    tb = b + max(1, round(h / sec))
                    if tb > meta["head"]:
                        continue
                    ph = s[bisect.bisect_right(blocks, tb) - 1][1]
                    r = ph * (1 - fee) / fill - 1 if side == "買い" else fill / (ph / (1 - fee)) - 1
                    tot[(side, d, h)].append(r)
                    if h == 300:
                        per[(pl, side, d)].append((b, r))
                        days[(side, d)].add((pl, int((b - meta["frm"]) * sec // 86400)))
    print("\n全体 (平均 / 中央値 / 勝率)")
    print("| 向き | 離れ d | 約定 | " + " | ".join(f"{h} 秒後" for h in HS) + " |")
    print("|---|---|---|" + "---|" * len(HS))
    for side in ("買い", "売り"):
        for d in DS:
            n = len(tot[(side, d, HS[0])])
            print(f"| {side} | {100 * d:.0f}% | {n} | " + " | ".join(stat(tot[(side, d, h)]) for h in HS) + " |")
    for d in (0.02,):
        print(f"\nプールごと (d = {100 * d:.0f}%、300 秒後、買い。約定 3 回以上)")
        print("| プール | DEX | 厚み | 24h 出来高 | 手数料 | 約定 | 平均 / 中央値 / 勝率 | 合計 |")
        print("|---|---|---|---|---|---|---|---|")
        rows = []
        for (pl, side, dd), ev in per.items():
            if side == "買い" and dd == d and len(ev) >= 3:
                rs = [r for _, r in ev]
                rows.append((sum(rs), pl, rs))
        for tot_r, pl, rs in sorted(rows, reverse=True):
            p = pools[pl]
            print(f"| {p['name']} `{pl[:10]}` | {p['dex']} | ${p['liq']:,.0f} | ${p['vol24']:,.0f} | {100 * p['fee']:.2f}% | {len(rs)} | {stat(rs)} | {100 * tot_r:+.1f}% |")


if __name__ == "__main__":
    a = sys.argv
    opt = lambda k, dflt: type(dflt)(a[a.index(k) + 1]) if k in a else dflt  # noqa: E731
    URL = NET[a[2]]["rpc"]
    if a[1] == "pools":
        cmd_pools(a[2], a[3], opt("--pages", 10))
    elif a[1] == "fetch":
        cmd_fetch(a[2], a[3], a[4], opt("--days", 7.0))
    else:
        cmd_study(a[2], a[3], a[4], opt("--pool", ""))
