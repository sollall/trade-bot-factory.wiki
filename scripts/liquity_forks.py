"""Liquity v2 (BOLD) と、そのフォーク (Nerite・Felix) の清算と償還を、公開 RPC の eth_getLogs で数える。

- 標準ライブラリだけ。鍵不要。読み取りだけ (eth_getLogs / eth_getTransactionByHash / eth_getTransactionReceipt / eth_call)。
- python3 -I liquity_forks.py [日数 (既定 90。HyperEVM は 1 回 1,000 ブロックしか読めないので既定 30)]
- 清算の呼び出し者の報酬 = ガス補償 (Liquidation の _boldGasCompensation。名前は旧いが中身は WETH/WHYPE の固定額)
  + 担保の一部 (_collGasCompensation)。担保のドル換算は event の _price を使う。ガス補償の WETH/WHYPE とガス代は取得時の価格。
- 遅れ: 清算された trove ごとに、清算ブロックの 1 つ前からさかのぼって、過去ブロックの eth_call で
  PriceFeed.fetchPrice() の価格と TroveManager.getCurrentICR(trove, 価格) を取り、ICR < MCR が成り立ち始めた最初のブロックを探す
  (指数的にさかのぼってから二分探索。上限 MAXBACK 秒)。fetchPrice は状態を変える関数だが eth_call なので書き込まない。
"""
import functools, json, sys, time, urllib.request, statistics, threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

print = functools.partial(print, flush=True)
UA = {"content-type": "application/json", "User-Agent": "research"}
T_LIQ = "0x7243af9a1cff94d3429b2ee00b78c1c10589259f20dc167cb67704f38f9e824e"  # Liquidation(uint256 x10)
T_RED = "0x84ec8e1674d62e3a8ff294b1a7f53527d2d10291765fadf94e0ce431b2334334"  # Redemption(uint256 x6)
T_OP = "0x962110f281c1213763cd97a546b337b3cbfd25a31ea9723e9d8b7376ba45da1a"   # TroveOperation(uint256,uint8,uint256,uint256,uint256,int256,uint256,int256)
MAXBACK = 3 * 86400

# 出典: Liquity v2 https://github.com/liquity/bold/blob/main/contracts/addresses/1.json
#       Nerite https://github.com/NeriteOrg/docs/blob/main/docs/technical-documentation/contracts.md
#       Felix https://usefelix.gitbook.io/docs/developers/market-1-feusd-cdp.md
# 各行: 名前, 担保, TroveManager, PriceFeed
SYSTEMS = {
    "Liquity v2 (Ethereum)": dict(
        logs=["https://mainnet.gateway.tenderly.co"], step=50000, bt=12.0, gas="ETH",
        arch=["https://mainnet.gateway.tenderly.co", "https://eth-mainnet.public.blastapi.io"],
        tm=[("WETH", "0x7bcb64b2c9206a5b699ed43363f6f98d4776cf5a", "0xcc5f8102eb670c89a4a3c567c13851260303c24f"),
            ("wstETH", "0xa2895d6a3bf110561dfe4b71ca539d84e1928b22", "0xe7aa2ba9e086a379d3beb224098bc634a46e314e"),
            ("rETH", "0xb2b2abeb5c357a234363ff5d180912d319e3e19e", "0x34f1e9c7dcc279ec70d3c4488eb2d80fba8b7b2b")]),
    "Nerite (Arbitrum)": dict(
        logs=["https://arb1.arbitrum.io/rpc"], step=5_000_000, bt=0.25, gas="ETH",
        arch=["https://arbitrum.gateway.tenderly.co", "https://arbitrum-one.public.blastapi.io"],
        tm=[("WETH", "0x56698cd47d5194c2b7f947ac8370b3cb7359e709", "0x8483efa691ce3f20edcc9f8453f85b64f9872fcb"),
            ("wstETH", "0xffd282a7184dbbe2e142156a08860f2be994fb98", "0x2148affe49a44a15d6bc71a0a8f302d43cf99d52"),
            ("rETH", "0x4895d30b7e18b67872a7542d9e876ce444244311", "0x28d0931811b956366f86164d1c088fcbeb0711d5"),
            ("rsETH", "0x8d7b268cc6d33b460428d8e938de26573596bc85", "0x95e9327e6abf146570cd24402bdbcb56a9a5ba8a"),
            ("weETH", "0x76bb92e886d61da119ee8eb3fbcbc722da346550", "0x39c2a023b8aed406671a0bed1b02fe548f0d2098"),
            ("ARB", "0xbdd4ab4128c414520b3669e155b7ecfb348af7f0", "0xc2a8b601947beaf2efe650a39de3e3e0b5c95721"),
            ("COMP", "0xcfc1b1098d53951811210b6b88feb6a8572267fe", "0x375bbb7cfc3b438d9d4a0f745569017f47eb55d8"),
            ("tBTC", "0x285b3d3813d7a132d3f1ab48bb5a585e1363cdeb", "0x993d4ed0ec1936bd86d765666dfb96bef6fdad10")]),
    "Felix (HyperEVM)": dict(
        logs=["https://hyperliquid-json-rpc.stakely.io", "https://rpc.hypurrscan.io", "https://999.rpc.thirdweb.com"],
        step=1000, bt=1.0, gas="HYPE", maxdays=30,
        arch=["https://hyperliquid-json-rpc.stakely.io", "https://rpc.hypurrscan.io", "https://999.rpc.thirdweb.com"],
        tm=[("WHYPE", "0x3100f4e7bda2ed2452d9a57eb30260ab071bbe62", "0x12a1868b89789900e413a6241ca9032dd1873a51"),
            ("UBTC", "0xbbe5f227275f24b64bd290a91f55723a00214885", "0xf59f338424062dd1d44a9b4dd2721128a45358ab"),
            ("kHYPE", "0x7c07bb77b1cf9a5b40d92f805c10d90c90957e4a", "0x0a04e685f12e47b22b03c3763add63f1dd73265c"),
            ("wstHYPE", "0x58446c58caa8a6f6cc8be343f812ebf0b997c001", "0x067e69ad6bdb8ee95cac31b34626f48eb6f169a2")]),
}

_rr = defaultdict(int)
_lk = threading.Lock()


def rpc(urls, method, params, tries=8):
    err = None
    for i in range(tries):
        with _lk:
            u = urls[_rr[tuple(urls)] % len(urls)]; _rr[tuple(urls)] += 1
        try:
            r = urllib.request.Request(u, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(), UA)
            d = json.load(urllib.request.urlopen(r, timeout=60))
            if "result" in d:
                return d["result"]
            err = d.get("error")
            if "revert" in str(err).lower():
                return None
        except Exception as e:  # 429 などは間を空けて別の RPC へ
            err = e
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{method} {err}")


def words(data):
    h = data[2:]
    return [int(h[i:i + 64], 16) for i in range(0, len(h), 64)]


def sint(x):
    return x - (1 << 256) if x >> 255 else x


def price_usd(sym):
    if sym == "HYPE":
        r = urllib.request.Request("https://api.hyperliquid.xyz/info", json.dumps({"type": "allMids"}).encode(), UA)
        return float(json.load(urllib.request.urlopen(r, timeout=30))["HYPE"])
    r = urllib.request.Request("https://api.binance.com/api/v3/ticker/price?symbol=ETHUSDT", headers={"User-Agent": "research"})
    return float(json.load(urllib.request.urlopen(r, timeout=30))["price"])


def get_logs_blockscout(cfg, frm, to):
    """Ethereum の公開 RPC は広い範囲の eth_getLogs を断る (403) ので、Blockscout の公開 API (Etherscan 互換の getLogs) で取る。"""
    out = []
    for t in cfg["tm"]:
        for topic in (T_LIQ, T_RED):
            a = frm
            while True:
                u = (f"{cfg['blockscout']}?module=logs&action=getLogs&fromBlock={a}&toBlock={to}&address={t[1]}&topic0={topic}")
                d = {}
                for i in range(10):
                    try:
                        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research"}), timeout=60))
                        if d.get("status") == "1" or d.get("message") == "No logs found":
                            break
                    except Exception:
                        pass
                    time.sleep(3 * (i + 1))
                if d.get("status") != "1" and d.get("message") != "No logs found":
                    raise RuntimeError(f"blockscout getLogs {str(d)[:200]}")
                r = d.get("result") or []
                for x in r:
                    x["topics"] = [y for y in x["topics"] if y]
                    x["address"] = x["address"].lower()
                out += r
                if len(r) < 1000:
                    break
                a = int(r[-1]["blockNumber"], 16)
                out = [x for x in out if not (int(x["blockNumber"], 16) == a and x["address"] == t[1] and x["topics"][0] == topic)]
    return out


def get_logs(cfg, frm, to):
    if cfg.get("blockscout"):
        return get_logs_blockscout(cfg, frm, to)
    addrs = [t[1] for t in cfg["tm"]]
    ranges = [(a, min(a + cfg["step"] - 1, to)) for a in range(frm, to + 1, cfg["step"])]
    out = []

    if cfg["step"] > 100000:  # Arbitrum の公開 RPC は「アドレス 1 つ・topic 1 つ」なら広い範囲を読める
        jobs = [([a], [t], rg) for a in addrs for t in (T_LIQ, T_RED) for rg in ranges]
    else:
        jobs = [(addrs, [[T_LIQ, T_RED]], rg) for rg in ranges]

    def one(j):
        return rpc(cfg["logs"], "eth_getLogs", [{"address": j[0][0] if len(j[0]) == 1 else j[0], "topics": j[1], "fromBlock": hex(j[2][0]), "toBlock": hex(j[2][1])}])
    with ThreadPoolExecutor(6 if cfg["step"] <= 1000 else 2) as ex:
        for r in ex.map(one, jobs):
            out += r
    return out


def call(cfg, to, data, block):
    return rpc(cfg["arch"], "eth_call", [{"to": to, "data": data}, hex(block)])


def liquidatable(cfg, tm, pf, trove, mcr, block):
    p = call(cfg, pf, "0x0fdb11cf", block)  # fetchPrice()
    if not p or len(p) < 66:
        return None
    price = int(p[2:66], 16)
    icr = call(cfg, tm, "0xc067e95c" + f"{trove:064x}" + f"{price:064x}", block)  # getCurrentICR(uint256,uint256)
    if not icr:
        return None
    return int(icr, 16) < mcr


def first_liq_block(cfg, tm, pf, trove, mcr, L):
    """ICR < MCR が L-1 から連続して成り立つ区間の頭。L-1 で成り立たなければ L (= 同じブロック)。"""
    hi = L - 1
    if not liquidatable(cfg, tm, pf, trove, mcr, hi):
        return L
    good, step, cap = hi, 1, int(MAXBACK / cfg["bt"])
    while True:
        b = hi - step
        if hi - b > cap:
            return None  # 上限より前
        r = liquidatable(cfg, tm, pf, trove, mcr, b)
        if not r:
            lo = b; break
        good = b; step *= 2
    while good - lo > 1:  # lo: 成り立たない, good: 成り立つ
        m = (lo + good) // 2
        if liquidatable(cfg, tm, pf, trove, mcr, m):
            good = m
        else:
            lo = m
    return good


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * len(v)))] if v else None


def main():
    days = float(sys.argv[1]) if len(sys.argv) > 1 else 90
    only = sys.argv[2] if len(sys.argv) > 2 else ""  # 例: Nerite
    px = {"ETH": price_usd("ETH"), "HYPE": price_usd("HYPE")}
    print(f"取得 {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}  ETH ${px['ETH']:.0f}  HYPE ${px['HYPE']:.2f}")
    for name, cfg in SYSTEMS.items():
        if only and only not in name:
            continue
        d = min(days, cfg.get("maxdays", days))
        head = int(rpc(cfg["logs"], "eth_blockNumber", []), 16)
        frm = head - int(d * 86400 / cfg["bt"])
        # 実際のブロック時間で開始ブロックを補正
        tb = int(rpc(cfg["logs"], "eth_getBlockByNumber", [hex(frm), False])["timestamp"], 16)
        th = int(rpc(cfg["logs"], "eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)
        bt = (th - tb) / (head - frm)
        frm = head - int(d * 86400 / bt)
        cfg["bt"] = bt
        t0 = time.time()
        logs = get_logs(cfg, frm, head)
        sym = {t[1]: t[0] for t in cfg["tm"]}
        pfs = {t[1]: t[2] for t in cfg["tm"]}
        liqs = [l for l in logs if l["topics"][0] == T_LIQ]
        reds = [l for l in logs if l["topics"][0] == T_RED]
        ops = defaultdict(list)
        print(f"\n== {name}  {d:.0f} 日 (ブロック {frm}〜{head}, 1 ブロック {bt:.2f} 秒)  ログ {len(logs)} 本  {time.time() - t0:.0f} 秒")
        red_usd = sum(words(l["data"])[1] / 1e18 for l in reds)
        print(f"償還 (Redemption) {len(reds)} 回  合計 {red_usd:,.0f} 枚 (ステーブル)")
        print(f"清算 (Liquidation イベント) {len(liqs)} 回")
        if not liqs:
            continue
        rows = []
        for l in liqs:
            w = words(l["data"])
            tm = l["address"].lower()
            tx = rpc(cfg["arch"], "eth_getTransactionByHash", [l["transactionHash"]])
            rc = rpc(cfg["arch"], "eth_getTransactionReceipt", [l["transactionHash"]])
            if (l["transactionHash"], tm) not in ops:
                for x in rc["logs"]:  # 清算された trove は、同じ tx の TroveOperation (操作 5 = liquidate) から
                    if x["topics"][0] == T_OP and x["address"].lower() == tm and words(x["data"])[0] == 5:
                        ops[(l["transactionHash"], tm)].append(int(x["topics"][1], 16))
            gas = int(rc["gasUsed"], 16) * int(rc.get("effectiveGasPrice") or tx["gasPrice"], 16) / 1e18
            ntx = sum(1 for x in liqs if x["transactionHash"] == l["transactionHash"])
            reward = w[2] / 1e18 * px[cfg["gas"]] + w[3] * w[9] / 1e36
            debt = (w[0] + w[1]) / 1e18
            rows.append(dict(tm=tm, sym=sym[tm], blk=int(l["blockNumber"], 16), tx=l["transactionHash"], frm=tx["from"].lower(),
                             to=(tx.get("to") or "").lower(), gas=gas * px[cfg["gas"]] / ntx, reward=reward, debt=debt,
                             sp=w[0] / 1e18, redist=w[1] / 1e18, troves=ops.get((l["transactionHash"], tm), [])))
        print(f"清算された trove {sum(len(v) for v in ops.values())} 個")
        callers = Counter(r["frm"] for r in rows)
        rew = defaultdict(float)
        for r in rows:
            rew[r["frm"]] += r["reward"]
        tot = sum(rew.values())
        hhi = sum((v / tot) ** 2 for v in rew.values()) if tot else 0
        print(f"呼び出し者 (tx の from) {len(callers)} アドレス  tx の宛先 {len(set(r['to'] for r in rows))} 種  報酬の合計 ${tot:,.0f}  HHI {hhi:.2f}")
        for a, n in callers.most_common(5):
            print(f"  {a}  {n} 回  報酬 ${rew[a]:,.0f} ({rew[a] / tot:.0%})" if tot else f"  {a} {n}")
        print("担保別:", dict(Counter(r["sym"] for r in rows)))
        net = [r["reward"] - r["gas"] for r in rows]
        print(f"1 回あたり 報酬 中央値 ${statistics.median(r['reward'] for r in rows):,.1f}  ガス代 中央値 ${statistics.median(r['gas'] for r in rows):,.2f}  "
              f"差 中央値 ${statistics.median(net):,.1f}  報酬<ガス代 {sum(1 for x in net if x < 0)} 回  "
              f"SP 引受の債務 {sum(r['sp'] for r in rows):,.0f}  再分配 {sum(r['redist'] for r in rows):,.0f}")
        # 遅れ (trove ごと)。MCR は TroveManager.borrowerOperations() -> MCR()
        mcr = {}
        for t in cfg["tm"]:
            bo = rpc(cfg["logs"], "eth_call", [{"to": t[1], "data": "0x77553ad4"}, "latest"])  # borrowerOperations()
            m = rpc(cfg["logs"], "eth_call", [{"to": "0x" + bo[-40:], "data": "0x794e5724"}, "latest"]) if bo else None  # MCR()
            mcr[t[1]] = int(m, 16) if m else None
        print("MCR:", {sym[k]: (v / 1e16 if v else None) for k, v in mcr.items()})
        delays = []
        for r in rows:
            for tr in r["troves"]:
                try:
                    fb = first_liq_block(cfg, r["tm"], pfs[r["tm"]], tr, mcr[r["tm"]], r["blk"]) if mcr[r["tm"]] else None
                except Exception as e:
                    fb = None; print("  遅れ 失敗", r["tx"], e)
                dl = None if fb is None else (r["blk"] - fb) * bt
                delays.append(dl)
                print(f"  {time.strftime('%m-%d %H:%M', time.gmtime(th - (head - r['blk']) * bt))} {r['sym']:6s} 債務 {r['debt']:>10,.0f}  "
                      f"報酬 ${r['reward']:>8,.1f}  ガス ${r['gas']:>6,.2f}  遅れ {('>3日' if dl is None else f'{dl:,.0f} 秒')}  "
                      f"from {r['frm'][:10]} to {r['to'][:10]}  {r['tx']}")
        ok = [x for x in delays if x is not None]
        if ok:
            print(f"遅れ (秒) 中央値 {statistics.median(ok):,.0f}  75% {q(ok, .75):,.0f}  90% {q(ok, .9):,.0f}  最大 {max(ok):,.0f}  "
                  f"同じブロック {sum(1 for x in ok if x == 0)} / {len(delays)}  3 日超・不明 {len(delays) - len(ok)}")


if __name__ == "__main__":
    main()
