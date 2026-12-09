"""2026-04 の KelpDAO rsETH 流出後の Aave WETH 凍結で、aWETH などの割引がどう開いて戻ったかを測る。

標準ライブラリだけ・鍵不要・読み取りだけ。python3 -I scripts/aave_freeze.py [キャッシュの置き場]

1. Aave v3 (Ethereum Core) の WETH 利用率: 6 時間ごとに eth_call (aWETH.totalSupply、
   variableDebtWETH.totalSupply、WETH.balanceOf(aWETH))
2. CoW Protocol の約定 (GPv2Settlement の Trade イベント) から aWETH・waEthWETH・LST/LRT の約定価格
3. DefiLlama の 1 時間ごとの価格 (aWETH・rsETH・weETH・ezETH・wstETH を ETH 建てで)
"""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

RPC = "https://gateway.tenderly.co/public/mainnet"  # 公開 RPC。getLogs は 1 万ブロック・1 万件まで
UA = {"User-Agent": "research", "Content-Type": "application/json"}
START, END = 1775779200, 1780272000  # 2026-04-10 00:00 UTC 〜 2026-06-01 00:00 UTC
CACHE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/aave_freeze_cache"

SETTLEMENT = "0x9008d19f58aabd9ed0d60971565aa8510560ab41"
TRADE_TOPIC = "0xa07a543ab8a018198e99ca0184c93fe9050a79400a0a723441f84de1d972cc17"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
ETH = "0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
AWETH = "0x4d5f47fa6a74757f35c14fd3a6ef8e3c9bc514e8"
VDWETH = "0xea51d7853eefb32b6ee06b1c12e6dcca88be0ffe"
WAWETH = "0x0bfc9d54fc184518a81162f8fb99c2eaca081202"  # static aToken (ERC4626)
ALIDOWETH = "0xfa1fdbbd71b0aa16162d76914d69cd8cb3ef92da"  # Aave Lido 市場の aWETH
USD = {"0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": 6, "0xdac17f958d2ee523a2206206994597c13d831ec7": 6,
       "0x6b175474e89094c44da98b954eedeac495271d0f": 18}


def http(url, body=None, tries=6):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def rpc(method, params):
    for i in range(6):
        r = http(RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
        if "result" in r:
            return r["result"]
        time.sleep(2 + 3 * i)
    raise RuntimeError(r)


def cached(name, fn):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + ".json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    v = fn()
    with open(p, "w") as f:
        json.dump(v, f)
    return v


def day_blocks():
    out = {}
    for t in range(START, END + 1, 86400):
        out[str(t)] = http(f"https://coins.llama.fi/block/ethereum/{t}")["height"]
        time.sleep(0.3)
    return out


def block_at(db, t):
    ts = sorted(int(k) for k in db)
    for a, b in zip(ts, ts[1:]):
        if a <= t <= b:
            return int(db[str(a)] + (db[str(b)] - db[str(a)]) * (t - a) / (b - a))
    return db[str(ts[-1])]


def call_uint(to, data, block):
    r = rpc("eth_call", [{"to": to, "data": data}, hex(block)])
    return int(r, 16) if r and r != "0x" else None


def aave_series(db):
    def one(t):
        b = block_at(db, t)
        sup = call_uint(AWETH, "0x18160ddd", b)
        debt = call_uint(VDWETH, "0x18160ddd", b)
        cash = call_uint(WETH, "0x70a08231" + AWETH[2:].rjust(64, "0"), b)
        wa = call_uint(WAWETH, "0x07a2d13a" + hex(10**18)[2:].rjust(64, "0"), b)  # convertToAssets(1e18)
        return [t, b, sup / 1e18, debt / 1e18, cash / 1e18, (wa or 0) / 1e18]
    ts = list(range(START, END, 6 * 3600))
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(one, ts))


def cow_trades(db):
    b0, b1 = db[str(START)], db[str(END)]
    chunks = [(a, min(a + 4999, b1)) for a in range(b0, b1 + 1, 5000)]

    def one(c):
        logs = rpc("eth_getLogs", [{"address": SETTLEMENT, "fromBlock": hex(c[0]), "toBlock": hex(c[1]),
                                    "topics": [TRADE_TOPIC]}])
        out = []
        for lg in logs:
            d = lg["data"][2:]
            w = [d[i:i + 64] for i in range(0, 64 * 5, 64)]
            out.append([int(lg["blockNumber"], 16), lg["transactionHash"], "0x" + lg["topics"][1][26:],
                        "0x" + w[0][24:], "0x" + w[1][24:], str(int(w[2], 16)), str(int(w[3], 16))])
        return out
    res = []
    with ThreadPoolExecutor(3) as ex:
        for part in ex.map(one, chunks):
            res.extend(part)
    return res


def symbol(addr):
    try:
        r = rpc("eth_call", [{"to": addr, "data": "0x95d89b41"}, "latest"])
        h = r[2:]
        if len(h) >= 192:
            n = int(h[64:128], 16)
            return bytes.fromhex(h[128:128 + 2 * n]).decode(errors="replace")
        return bytes.fromhex(h[:64]).rstrip(b"\0").decode(errors="replace")
    except Exception:  # noqa: BLE001
        return "?"


def llama_hourly(keys):
    out = {}
    for k in keys:
        pts = []
        t = START
        while t < END:
            r = http(f"https://coins.llama.fi/chart/{k}?start={t}&span=240&period=1h")
            for c in r.get("coins", {}).values():
                pts.extend((p["timestamp"], p["price"]) for p in c["prices"])
            t += 240 * 3600
            time.sleep(0.5)
        out[k] = sorted(set(pts))
    return out


def near(series, t):
    """series は (時刻, 値) の並び。t に一番近い値 (2 時間以内)。"""
    lo, hi = 0, len(series) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if series[m][0] < t:
            lo = m + 1
        else:
            hi = m
    best = min((series[i] for i in (lo - 1, lo) if 0 <= i < len(series)), key=lambda p: abs(p[0] - t))
    return best[1] if abs(best[0] - t) <= 7200 else None


def day(t):
    return time.strftime("%m-%d", time.gmtime(t))


def main():
    db = {k: v for k, v in cached("day_blocks", day_blocks).items()}
    aave = cached("aave", lambda: aave_series(db))
    print("## Aave v3 Core の WETH (6 時間ごと、UTC)")
    print("日時 | 預かり aWETH | 借り | 手元の WETH | 利用率 | waEthWETH→WETH")
    for t, b, sup, debt, cash, wa in aave:
        if (t - START) % 86400 == 0 or "04-17" <= day(t) <= "04-23":
            print(f"{time.strftime('%m-%d %H', time.gmtime(t))} | {sup:,.0f} | {debt:,.0f} | {cash:,.0f} | "
                  f"{debt / (debt + cash):.2%} | {wa:.5f}")

    keys = ["coingecko:ethereum", "ethereum:" + AWETH, "coingecko:kelp-dao-restaked-eth",
            "coingecko:wrapped-eeth", "coingecko:renzo-restaked-eth", "coingecko:wrapped-steth"]
    ll = cached("llama", lambda: llama_hourly(keys))
    eth = ll["coingecko:ethereum"]

    trades = cached("cow_trades", lambda: cow_trades(db))
    print(f"\nCoW の約定 {len(trades):,} 件 (ブロック {db[str(START)]}〜{db[str(END)]})")
    b2t = lambda b: START + (b - db[str(START)]) / (db[str(END)] - db[str(START)]) * (END - START)  # noqa: E731

    # ETH 建てにできる相手: WETH/ETH はそのまま、ドル安定通貨は DefiLlama の ETH 価格で
    def eth_value(tok, amt, t):
        if tok in (WETH, ETH):
            return int(amt) / 1e18
        if tok in USD:
            p = near(eth, t)
            return int(amt) / 10 ** USD[tok] / p if p else None
        return None

    # aWETH (と waEthWETH・Lido 市場 aWETH) を中心に、相手が ETH 建てにできる約定だけ集める
    counts = {}  # WETH/ETH と組んだ約定の件数
    for _, _, _, s, bt, _, _ in trades:
        if s in (WETH, ETH):
            counts[bt] = counts.get(bt, 0) + 1
        if bt in (WETH, ETH):
            counts[s] = counts.get(s, 0) + 1

    def lookup():
        addrs = [a for a, n in counts.items() if n >= 20]
        with ThreadPoolExecutor(4) as ex:
            return dict(zip(addrs, ex.map(symbol, addrs)))
    syms = cached("symbols", lookup)
    want = {AWETH: "aEthWETH", WAWETH: "waEthWETH", ALIDOWETH: "aEthLidoWETH"}
    for a, s in syms.items():
        if s.lower() in ("rseth", "weeth", "ezeth", "wsteth", "steth", "pufeth", "rsweth", "aethweeth",
                         "aethwsteth", "aethrseth", "wrseth"):
            want[a] = s
    rows = []  # (時刻, 記号, 向き, 量 (トークン), ETH 建て価格)
    for blk, tx, owner, s, bt, sa, ba in trades:
        t = b2t(blk)
        if s in want:
            v = eth_value(bt, ba, t)
            if v:
                rows.append((t, want[s], "sell", int(sa) / 1e18, v / (int(sa) / 1e18), tx))
        elif bt in want:
            v = eth_value(s, sa, t)
            if v:
                rows.append((t, want[bt], "buy", int(ba) / 1e18, v / (int(ba) / 1e18), tx))
    with open(os.path.join(CACHE, "rows.json"), "w") as f:
        json.dump(rows, f)

    # 基準 (割引 0 の価格): aWETH は 1、waEthWETH は convertToAssets、LST/LRT は 4/10〜4/17 の約定の中央値
    def wa_rate(t):
        best = min(aave, key=lambda r: abs(r[0] - t))
        return best[5]
    base = {}
    for sym in set(r[1] for r in rows):
        pre = sorted(r[4] for r in rows if r[1] == sym and r[0] < 1776470400)
        base[sym] = pre[len(pre) // 2] if pre else None
    base["aEthWETH"] = base["aEthLidoWETH"] = 1.0

    def disc(r):
        fair = wa_rate(r[0]) if r[1] == "waEthWETH" else base.get(r[1])
        return 1 - r[4] / fair if fair else None

    for sym in sorted(set(r[1] for r in rows)):
        rs = [r for r in rows if r[1] == sym]
        print(f"\n## CoW: {sym} ({len(rs)} 件, 基準 {base.get(sym)})")
        print("日 | 件数 | 売りの量 | 買いの量 | 量で重みづけた割引 | 最大の割引 | 割引≥1% の量 | ≥2% | ≥5%")
        days = sorted(set(day(r[0]) for r in rs))
        for d in days:
            dr = [r for r in rs if day(r[0]) == d and disc(r) is not None]
            if not dr:
                continue
            sv = sum(r[3] for r in dr if r[2] == "sell")
            bv = sum(r[3] for r in dr if r[2] == "buy")
            w = sum(r[3] * disc(r) for r in dr) / sum(r[3] for r in dr)
            mx = max(disc(r) for r in dr)
            q = [sum(r[3] for r in dr if r[2] == "sell" and disc(r) >= k) for k in (0.01, 0.02, 0.05)]
            print(f"{d} | {len(dr)} | {sv:,.1f} | {bv:,.1f} | {w:+.2%} | {mx:+.2%} | {q[0]:,.1f} | {q[1]:,.1f} | {q[2]:,.1f}")

    print("\n## DefiLlama 1 時間値 (ETH 建て、日ごとの最小と終値)")
    for k in keys[1:]:
        s = ll[k]
        print(f"\n{k}")
        for d0 in range(START, END, 86400):
            vals = [p / near(eth, t) for t, p in s if d0 <= t < d0 + 86400 and near(eth, t)]
            if vals:
                print(f"{day(d0)} | 最小 {min(vals):.4f} | 最大 {max(vals):.4f} | 終 {vals[-1]:.4f}")


RSETH = "0xa1290d69c65a6fe4df752f95823fae25cb99e5a7"
UNI_SWAP = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"


def uni_rseth(db):
    """Uniswap v3 の rsETH/WETH 4 プール (手数料 0.01/0.05/0.3/1%) の Swap。token0 = rsETH。"""
    pools = []
    for fee in (100, 500, 3000, 10000):
        d = "0x1698ee82" + RSETH[2:].rjust(64, "0") + WETH[2:].rjust(64, "0") + hex(fee)[2:].rjust(64, "0")
        pools.append("0x" + rpc("eth_call", [{"to": "0x1F98431c8aD98523631AE4a59f267346ea31F984", "data": d},
                                             "latest"])[-40:])
    b0, b1 = db[str(START)], db[str(END)]

    def sgn(x):
        v = int(x, 16)
        return v - (1 << 256) if v >= 1 << 255 else v

    def one(a):
        logs = rpc("eth_getLogs", [{"address": pools, "fromBlock": hex(a), "toBlock": hex(min(a + 4999, b1)),
                                    "topics": [UNI_SWAP]}])
        return [[int(lg["blockNumber"], 16), sgn(lg["data"][2:66]), sgn(lg["data"][66:130])] for lg in logs]
    out = []
    with ThreadPoolExecutor(3) as ex:
        for part in ex.map(one, range(b0, b1 + 1, 5000)):
            out.extend(part)
    return out


def main2():
    db = cached("day_blocks", day_blocks)
    sw = cached("uni_rseth_swaps", lambda: uni_rseth(db))
    b0, b1 = db[str(START)], db[str(END)]
    base = 1.0685  # 4/10〜4/17 の約定価格 (WETH/rsETH) の水準
    print("\n## Uniswap v3 rsETH/WETH (日ごと。割引は 1.0685 WETH を基準)")
    print("日 | 件数 | rsETH 売り | rsETH 買い | 量で重みづけた価格 | 最安 | 割引 | 最大の割引 | 割引≥5% の売り")
    days = {}
    for b, a0, a1 in sw:
        if a0:
            t = START + (b - b0) / (b1 - b0) * (END - START)
            days.setdefault(day(t), []).append((a0 / 1e18, -a1 / a0))
    for d in sorted(days):
        x = days[d]
        v = sum(abs(q) for q, _ in x)
        vw = sum(abs(q) * p for q, p in x) / v
        mn = min(p for _, p in x)
        sold = sum(q for q, _ in x if q > 0)
        bought = -sum(q for q, _ in x if q < 0)
        s5 = sum(q for q, p in x if q > 0 and 1 - p / base >= 0.05)
        print(f"{d} | {len(x)} | {sold:,.1f} | {bought:,.1f} | {vw:.4f} | {mn:.4f} | {1 - vw / base:+.1%} | "
              f"{1 - mn / base:+.1%} | {s5:,.1f}")


if __name__ == "__main__":
    main()
    main2()
