"""WETH⇔USDC/USDT の全プールの約定を読み、「1 秒足のヒゲ」が何でできているかを見る (標準ライブラリだけ・鍵不要・読むだけ)。

  python3 weth_wick.py pools <eth|base|arbitrum> <出力.json>          # GeckoTerminal からプール一覧 (遅い。1 分 30 回まで)
  python3 weth_wick.py fetch <eth|base|arbitrum> <pools.json> <出力.jsonl> [--hours 24]
  python3 weth_wick.py study <eth|base|arbitrum> <pools.json> <swaps.jsonl>

読める約定は Uniswap V3 型 (Uniswap・Sushi・Aerodrome Slipstream・PancakeSwap V3) と V2 型だけ。Curve・Uniswap V4 などは入らない。
値段はどれも「1 WETH が何ドルか」(USDC・USDT を 1 ドルとみなす)。
  exec  その約定の値段 (受け渡した量の比。手数料込み)
  pool  約定のあとのプールの値段
  基準  手数料 0.1% 以下で出来高が一番多いプールの、直前の pool
"""
import bisect, collections, json, os, statistics, sys, time, urllib.request

NET = {
    "eth": dict(weth="0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2", rpc="https://ethereum-rpc.publicnode.com", sec=12.0, step=2000),
    "base": dict(weth="0x4200000000000000000000000000000000000006", rpc="https://base-rpc.publicnode.com", sec=0.2, step=20000),
    "arbitrum": dict(weth="0x82af49447d8a07e3bd95bd0d56f35241523fbab1", rpc="https://arb1.arbitrum.io/rpc", sec=0.25, step=20000),
}
V3 = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
PCS3 = "0x19b47279256b2a23a1665c810c8d55a1758940ee09377d4f8d26497a3577dc83"
V2SWAP = "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"
V2SYNC = "0x1c411e9a96e071241c2f21f7726b17ae89e3cab4c78be50e062b03a9fffbbad1"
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
            if m == "eth_getLogs":      # 範囲が広すぎるときは呼ぶ側で刻む
                raise ValueError(err)
        except ValueError:
            raise
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(1 + 2 * i)
    raise RuntimeError(f"{m}: {err}")


def word(data, i, signed=False):
    v = int(data[2 + 64 * i: 66 + 64 * i], 16)
    return v - 2**256 if signed and v >= 2**255 else v


def cmd_pools(net, out):
    w = NET[net]["weth"]
    pools = []
    for page in range(1, 6):
        for i in range(6):
            try:
                j = get(f"https://api.geckoterminal.com/api/v2/networks/{net}/tokens/{w}/pools?page={page}")
                break
            except Exception as e:  # noqa: BLE001
                print("待つ", e, flush=True)
                time.sleep(25)
        else:
            break
        for p in j["data"]:
            a = p["attributes"]
            if ("USDC" in a["name"] or "USDT" in a["name"]) and len(a["address"]) == 42 and a["name"].count("/") == 1:
                pools.append(dict(address=a["address"].lower(), name=a["name"], dex=p["relationships"]["dex"]["data"]["id"],
                                  liq=float(a["reserve_in_usd"] or 0), vol24=float(a["volume_usd"]["h24"] or 0)))
        time.sleep(3)
    json.dump(pools, open(out, "w"), ensure_ascii=False, indent=1)
    print(len(pools), "プール")


def logs(addr, frm, to, step):
    a = frm
    while a <= to:
        b = min(to, a + step - 1)
        try:
            got = call("eth_getLogs", [{"address": addr, "topics": [[V3, PCS3, V2SWAP, V2SYNC]], "fromBlock": hex(a), "toBlock": hex(b)}])
        except ValueError as e:
            if step <= 50:
                raise RuntimeError(e)
            step //= 2
            continue
        yield from got
        a = b + 1


def cmd_fetch(net, pools_path, out, hours):
    cfg = NET[net]
    head = int(call("eth_blockNumber", []), 16) - 5
    frm = head - int(hours * 3600 / cfg["sec"])
    marks = []
    for b in range(frm, head + 1, max(1, (head - frm) // 60)):
        marks.append((b, int(call("eth_getBlockByNumber", [hex(b), False])["timestamp"], 16)))
    marks.append((head, int(call("eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)))
    with open(out, "w") as f:
        f.write(json.dumps({"marks": marks}) + "\n")
        for p in json.load(open(pools_path)):
            addr = p["address"]
            try:
                t0 = "0x" + call("eth_call", [{"to": addr, "data": "0x0dfe1681"}, "latest"])[-40:]
                t1 = "0x" + call("eth_call", [{"to": addr, "data": "0xd21220a7"}, "latest"])[-40:]
            except Exception:  # noqa: BLE001
                print("とばす (token0 が読めない)", p["name"], flush=True)
                continue
            if cfg["weth"] not in (t0, t1):
                continue
            w0 = t0 == cfg["weth"]
            dec = int(call("eth_call", [{"to": t1 if w0 else t0, "data": "0x313ce567"}, "latest"]), 16)
            try:
                fee = int(call("eth_call", [{"to": addr, "data": "0xddca3f43"}, "latest"], tries=1), 16) / 1e6
            except Exception:  # noqa: BLE001
                fee = None
            n, sync = 0, {}
            for lg in logs(addr, frm, head, cfg["step"]):
                if lg.get("removed"):
                    continue
                d, t = lg["data"], lg["topics"][0]
                blk, li = int(lg["blockNumber"], 16), int(lg["logIndex"], 16)
                if t == V2SYNC:
                    sync[lg["transactionHash"]] = (word(d, 0), word(d, 1))
                    continue
                if t == V2SWAP:
                    a0, a1 = word(d, 0) - word(d, 2), word(d, 1) - word(d, 3)
                    r0, r1 = sync.get(lg["transactionHash"], (0, 0))
                    ratio = r1 / r0 if r0 else 0
                else:
                    a0, a1 = word(d, 0, True), word(d, 1, True)
                    ratio = (word(d, 2) / 2**96) ** 2
                aw, au = (a0, a1) if w0 else (a1, a0)
                if not aw or not au or not ratio:
                    continue
                scale = 10 ** (18 - dec)
                pool_px = ratio * scale if w0 else scale / ratio
                f.write(json.dumps(dict(p=addr, b=blk, i=li, tx=lg["transactionHash"], exec=abs(au / aw) * scale, pool=pool_px,
                                        usd=abs(au) / 10**dec, side="sell" if aw > 0 else "buy")) + "\n")
                n += 1
            f.write(json.dumps({"meta": addr, "fee": fee, "n": n}) + "\n")
            print(p["name"], p["dex"], "約定", n, "fee", fee, flush=True)


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")


def cmd_study(net, pools_path, swaps_path):
    cfg = NET[net]
    info = {p["address"]: p for p in json.load(open(pools_path))}
    rows, fee, marks = [], {}, []
    for line in open(swaps_path):
        r = json.loads(line)
        if "marks" in r:
            marks = r["marks"]
        elif "meta" in r:
            fee[r["meta"]] = r["fee"]
        else:
            rows.append(r)
    mb = [m[0] for m in marks]

    def ts(b):
        k = max(1, min(len(marks) - 1, bisect.bisect_right(mb, b)))
        (b0, t0), (b1, t1) = marks[k - 1], marks[k]
        return t0 + (b - b0) * (t1 - t0) / max(1, b1 - b0)

    rows.sort(key=lambda r: (r["b"], r["i"]))
    by = collections.defaultdict(list)
    for r in rows:
        by[r["p"]].append(r)
    hours = (marks[-1][1] - marks[0][1]) / 3600
    # 基準 = 手数料 0.1% 以下で 24 時間の出来高が一番多いプール (手数料の高いプールは値段の追随が遅い)
    ref = max((a for a in by if (fee.get(a) or 1) <= 0.001), key=lambda a: info[a]["vol24"])
    rk = [(r["b"], r["i"]) for r in by[ref]]
    print(f"# {net}  {hours:.1f} 時間  プール {len(by)}  約定 {len(rows)}  基準 {info[ref]['name']} ({info[ref]['dex']})")

    def ref_px(r):
        k = bisect.bisect_left(rk, (r["b"], r["i"]))
        return by[ref][k - 1]["pool"] if k else None

    # 1. プールごと: exec が基準からどれだけ離れて約定しているか
    print("\n## 1. プールごとの約定値段の離れ (exec と基準の差の絶対値)")
    print("| プール | DEX | 厚み $ | 約定 | 手数料 | 離れ 中央値 | 90% 点 | 0.5% 以上の約定 (件 / $) | 1% 以上 (件 / $) |")
    print("|---|---|---|---|---|---|---|---|---|")
    est = {}
    for a, rs in sorted(by.items(), key=lambda kv: -info[kv[0]]["liq"]):
        dev = [(abs(r["exec"] / rp - 1), r["usd"]) for r in rs if r["usd"] >= 1 and (rp := ref_px(r))]
        if not dev:
            continue
        est[a] = fee[a] if fee.get(a) is not None else statistics.median(d for d, _ in dev)
        b5, b10 = [u for d, u in dev if d >= 0.005], [u for d, u in dev if d >= 0.01]
        fs = f"{fee[a] * 100:.3g}%" if fee.get(a) is not None else "?"
        print(f"| {info[a]['name']} | {info[a]['dex']} | {info[a]['liq']:,.0f} | {len(rs)} | {fs} | {statistics.median(d for d, _ in dev) * 100:.3f}% | "
              f"{pct([d for d, _ in dev], 0.9) * 100:.3f}% | {len(b5)} / {sum(b5):,.0f} | {len(b10)} / {sum(b10):,.0f} |")

    # 2. 1 秒足のまね: 全プールの exec を 1 秒ごとにまとめ、前の終値から高値・安値がどれだけ離れたか。1 分ごとの最大
    for floor in (1, 100, 1000):
        sec = collections.OrderedDict()
        for r in rows:
            if r["usd"] < floor:
                continue
            s = int(ts(r["b"]))
            c = sec.setdefault(s, dict(h=r, l=r, c=r))
            if r["exec"] > c["h"]["exec"]:
                c["h"] = r
            if r["exec"] < c["l"]["exec"]:
                c["l"] = r
            c["c"] = r
        mins, who, prev = {}, collections.Counter(), None
        for s, c in sec.items():
            if prev:
                up, dn = c["h"]["exec"] / prev - 1, 1 - c["l"]["exec"] / prev
                mv, src = (up, c["h"]) if up >= dn else (dn, c["l"])
                if mv > mins.get(s // 60, (0, None))[0]:
                    mins[s // 60] = (mv, src)
            prev = c["c"]["exec"]
        mv = [m for m, _ in mins.values()]
        for m, src in mins.values():
            if m >= 0.005:
                who[info[src["p"]]["name"] + " " + info[src["p"]]["dex"]] += 1
        print(f"\n## 2. 1 秒足のまね (${floor} 以上の約定だけ): 1 分ごとの「1 秒で動いた最大」  {len(mv)} 分")
        print(f"中央値 {statistics.median(mv) * 100:.3f}%  90% 点 {pct(mv, 0.9) * 100:.3f}%  最大 {max(mv) * 100:.2f}%  "
              f"0.5% 以上の分 {sum(m >= 0.005 for m in mv) / len(mv) * 100:.1f}%  0.8% 以上 {sum(m >= 0.008 for m in mv) / len(mv) * 100:.1f}%")
        if who:
            print("0.5% 以上の分で端を付けたプール:", ", ".join(f"{k} {v}" for k, v in who.most_common(5)))

    # 3. プールの値段そのものが基準から離れた回数 (手数料の幅を超えた分) と、戻るまで
    print("\n## 3. プールの値段が基準から「手数料 + X」以上離れた回数と、戻るまで (基準が動いて戻った分も含む)")
    print("| プール | X | 回数 | 作った約定の $ 中央値 | 同じブロック | 2 秒以内 | 12 秒以内 | 60 秒以内 | それ以上・戻らず | 離れの最大 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for a, rs in sorted(by.items(), key=lambda kv: -info[kv[0]]["liq"]):
        if a == ref or a not in est:
            continue
        merged = sorted([(r["b"], r["i"], 0, r) for r in rs] + [(r["b"], r["i"], 1, r) for r in by[ref]], key=lambda x: (x[0], x[1]))
        for X in (0.003, 0.01):
            pp = rp = None
            inside, ev, cur = True, [], None
            for b, _, tag, r in merged:
                if tag:
                    rp = r["pool"]
                else:
                    pp = r["pool"]
                if pp is None or rp is None:
                    continue
                ex = abs(pp / rp - 1) - est[a]
                if cur is None and ex >= X and inside and not tag:
                    cur = dict(b=b, usd=r["usd"], mx=ex)
                elif cur is not None:
                    cur["mx"] = max(cur["mx"], ex)
                    if ex < X / 2:
                        cur["gap"] = (b - cur["b"], ts(b) - ts(cur["b"]))
                        ev.append(cur)
                        cur = None
                inside = ex < X
            if cur is not None:
                ev.append(cur)
            if not ev:
                continue
            k = collections.Counter()
            for e in ev:
                g = e.get("gap")
                k["same" if g and g[0] == 0 else "s2" if g and g[1] <= 2 else "s12" if g and g[1] <= 12 else "s60" if g and g[1] <= 60 else "long"] += 1
            print(f"| {info[a]['name']} {info[a]['dex']} | {X * 100:.1f}% | {len(ev)} | {statistics.median(e['usd'] for e in ev):,.0f} | {k['same']} | {k['s2']} | "
                  f"{k['s12']} | {k['s60']} | {k['long']} | {max(e['mx'] for e in ev) * 100:.2f}% |")


def main():
    global URL
    cmd, net = sys.argv[1], sys.argv[2]
    URL = os.environ.get("WETH_WICK_RPC", NET[net]["rpc"])
    if cmd == "pools":
        cmd_pools(net, sys.argv[3])
    elif cmd == "fetch":
        hours = float(sys.argv[sys.argv.index("--hours") + 1]) if "--hours" in sys.argv else 24
        cmd_fetch(net, sys.argv[3], sys.argv[4], hours)
    else:
        cmd_study(net, sys.argv[3], sys.argv[4])


if __name__ == "__main__":
    main()
