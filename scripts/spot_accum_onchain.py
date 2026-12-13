"""発表前の買い集めがオンチェーンに見えるか: ERC-20 の Transfer を公開 RPC の eth_getLogs で取り、取引所の出金・入金と DEX の買いを 1 時間ごとに数える。

- 標準ライブラリだけ。鍵不要。読み取りだけ (eth_getLogs / eth_getBlockByNumber / eth_call)。ラベルは Etherscan のアドレスページの題名を読む。
- 時刻はすべて UTC。数量はトークン枚数。データは /tmp/spot_accum_onchain/ (<銘柄>.json と labels.json)。
- python3 -I spot_accum_onchain.py fetch NMR 2026-11-24 2026-12-11      # Transfer を貯める (同じ銘柄は上書き)
- python3 -I spot_accum_onchain.py labels NMR 160                       # 出来高上位 160 アドレスの公開ラベルを貯める
- python3 -I spot_accum_onchain.py top NMR                              # 送り手・受け手の上位 (ラベルを確かめる材料)
- python3 -I spot_accum_onchain.py event NMR 2026-12-08T01:00 Binance 14 6 30   # 取引所 / 平常の日数 / 前の時間数 / 後の時間数
- python3 -I spot_accum_onchain.py event NMR 2026-12-08T01:00 Upbit 14 6 30
- python3 -I spot_accum_onchain.py hourly NMR 2026-12-07T12 2026-12-09T00 Binance
- python3 -I spot_accum_onchain.py big NMR 2026-12-08T00:00 2026-12-08T06:20 250   # 大きな Transfer を時刻順に
- 出金 = 取引所の hot 財布 → それ以外。入金 = 入金アドレス (ラベル、または hot へ送ったことのあるアドレス) への流入。
  入金アドレスの推定は「期間内に掃き出しがあったもの」に限るので、入金は少なめに出る。DEX は Uniswap V4 PoolManager と
  「Uniswap V…」ラベルのプールだけ (他の DEX は数えていない)。
- 試した出来事: NMR 2026-12-08T01:00 / RLC 2026-10-05T09:00 / MTL 2026-09-12T03:00 / GLM 2026-10-25T01:00 / KNC 2026-10-30T15:00
"""
import functools, json, os, sys, time, urllib.request
from collections import defaultdict
from datetime import datetime, timezone

print = functools.partial(print, flush=True)
UA = {"content-type": "application/json", "User-Agent": "research"}
RPCS = ["https://mainnet.gateway.tenderly.co", "https://ethereum-rpc.publicnode.com", "https://eth.drpc.org"]
T_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
OUT = "/tmp/spot_accum_onchain"
ZERO = "0x" + "0" * 40

# コントラクトは symbol()/decimals() を eth_call で確かめたもの (fetch のときに毎回確かめて表示する)。
TOKENS = {
    "NMR": "0x1776e1f26f98b1a5df9cd347953a26dd3cb46671",
    "RLC": "0x607f4c5bb672230e8672085532f7e901544a7375",
    "MTL": "0xf433089366899d83a9f26a773d59ec7ecf30355e",
    "GLM": "0x7dd9c5cba05e151c895fde1cf355c9a1d5da6429",
    "KNC": "0xdefa4e8a7bcba345f687a2f1456f5edd9ce97202",
}

# ラベル。「確」= この調査で動きから確かめた、または公開ラベルで広く知られていて動きも合う。「未」= 未確認。
# LABELS は analyze 側で上書き・追記する (下の load_labels)。
LABELS = {}


def rpc(method, params, tries=8):
    err = None
    for i in range(tries):
        u = RPCS[i % len(RPCS)] if i else RPCS[0]
        try:
            req = urllib.request.Request(u, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(), UA)
            d = json.load(urllib.request.urlopen(req, timeout=60))
            if "result" in d and d["result"] is not None:
                return d["result"]
            err = d.get("error")
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(0.5 + i)
    raise RuntimeError(f"{method} failed: {err}")


def ts(s):
    for f in ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H", "%Y-%m-%d"):
        try:
            return int(datetime.strptime(s, f).replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            pass
    raise SystemExit(f"時刻が読めない: {s}")


def fmt(t, f="%m-%d %H:%M"):
    return datetime.fromtimestamp(t, timezone.utc).strftime(f)


def block_at(t):
    """時刻 t 以降の最初のブロック (二分探索)。"""
    hi = int(rpc("eth_blockNumber", []), 16)
    lo = hi - int((time.time() - t) / 12) - 50000
    bt = lambda n: int(rpc("eth_getBlockByNumber", [hex(n), False])["timestamp"], 16)
    while lo < hi:
        m = (lo + hi) // 2
        if bt(m) < t:
            lo = m + 1
        else:
            hi = m
    return lo


def fetch(sym, a, b):
    """同じ銘柄を別の期間で取り直すと上書きする。"""
    tok = TOKENS[sym]
    s = rpc("eth_call", [{"to": tok, "data": "0x95d89b41"}, "latest"])
    dec = int(rpc("eth_call", [{"to": tok, "data": "0x313ce567"}, "latest"]), 16)
    print(f"{sym} {tok} symbol()={bytes.fromhex(s[2:]).replace(bytes(1), b'')[-8:]!r} decimals={dec}")
    b0, b1 = block_at(ts(a)), min(block_at(min(ts(b), int(time.time()) - 60)), int(rpc("eth_blockNumber", []), 16))
    rows, step, x = [], 5000, b0
    while x <= b1:
        y = min(x + step - 1, b1)
        logs = rpc("eth_getLogs", [{"address": tok, "fromBlock": hex(x), "toBlock": hex(y), "topics": [T_TRANSFER]}])
        for l in logs:
            if len(l["topics"]) != 3:
                continue
            rows.append([int(l["blockTimestamp"], 16), int(l["blockNumber"], 16), l["transactionHash"], int(l["logIndex"], 16),
                         "0x" + l["topics"][1][26:], "0x" + l["topics"][2][26:], int(l["data"], 16) / 10 ** dec])
        print(f"  {x}-{y} {len(logs)} 件 (累計 {len(rows)})")
        x = y + 1
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(sym=sym, token=tok, dec=dec, b0=b0, b1=b1, rows=rows), open(f"{OUT}/{sym}.json", "w"))
    print(f"保存 {OUT}/{sym}.json {len(rows)} 件 ブロック {b0}-{b1}")


def load(sym):
    return json.load(open(f"{OUT}/{sym}.json"))["rows"]


def lab(a):
    return LABELS.get(a, ("", ""))[0] or a[:10]


def top(sym, a=None, b=None, n=25):
    rows = [r for r in load(sym) if (a is None or r[0] >= ts(a)) and (b is None or r[0] < ts(b))]
    snd, rcv, cs, cr = defaultdict(float), defaultdict(float), defaultdict(int), defaultdict(int)
    for t, _, _, _, f, to, v in rows:
        snd[f] += v; rcv[to] += v; cs[f] += 1; cr[to] += 1
    print(f"{sym} Transfer {len(rows)} 件 合計 {sum(snd.values()):,.0f} 枚")
    for name, d, c, o, oc in (("送り手", snd, cs, rcv, cr), ("受け手", rcv, cr, snd, cs)):
        print(f"-- {name} 上位")
        for k, v in sorted(d.items(), key=lambda kv: -kv[1])[:n]:
            print(f"  {k} {v:>12,.0f} 枚 {c[k]:>5} 件 | 逆向き {o.get(k, 0):>12,.0f} 枚 {oc.get(k, 0):>5} 件 | {LABELS.get(k, ('?', ''))[0]}")


def load_labels():
    p = f"{OUT}/labels.json"
    if os.path.exists(p):
        for a, (name, tags) in json.load(open(p)).items():
            LABELS[a] = (name, tags)


def labels(sym, n=160):
    """出来高の上位 n アドレスの公開ラベル (Etherscan のページ題名) を取り、/tmp/spot_accum_onchain/labels.json に貯める。"""
    import re
    load_labels()
    vol = defaultdict(float)
    for r in load(sym):
        vol[r[4]] += r[6]; vol[r[5]] += r[6]
    for a, v in sorted(vol.items(), key=lambda kv: -kv[1])[:int(n)]:
        if a in LABELS and not LABELS[a][0].startswith("ERR"):
            continue
        try:
            h = urllib.request.urlopen(urllib.request.Request("https://etherscan.io/address/" + a, headers={"User-Agent": "Mozilla/5.0 (research)"}), timeout=30).read().decode("utf8", "ignore")
            t = re.search(r"<title>\s*(.*?)\s*</title>", h, re.S).group(1).strip()
            LABELS[a] = ("" if t.startswith("Address") else t.split("|")[0].strip(), sorted(set(re.findall(r"/accounts/label/([a-z0-9-]+)", h)))[:4])
        except Exception as e:  # noqa: BLE001
            LABELS[a] = ("ERR " + str(e)[:40], [])
        print(a, LABELS[a], round(v))
        json.dump({k: list(x) for k, x in LABELS.items()}, open(f"{OUT}/labels.json", "w"), indent=0)
        time.sleep(0.7)


# 公開ラベルが無く、動きから推定した取引所の財布 (未確認)。
# Upbit: 「Upbit Deposit」ラベルの入金アドレスの掃き出し先 3 つ (利用者への出金もここから) と、その 3 つが余りを送り・補充を受ける 1 つ (コールド相当)。
EXTRA_HOT = {
    "Upbit": ["0x59e2e7aa801aee80a6ebd25981fe02c4b9c1b9f3", "0x10b8c485c04de8ba0a0a03f84c32e746346d872b",
              "0xfb701cbdec27f6a0fcfeb0370557e10f71fc6914", "0x7a1ee9135ca250ceb958efe785a633d5b5a3a4e0"],
}


def classify(rows, ex="Binance"):
    """取引所 ex の財布を分ける。hot = ラベルが「<ex> 数字」「<ex>: Hot/Cold ...」。
    dep (入金アドレス) = ラベルが「<ex> Deposit」、または hot へ送ったことがある hot 以外のアドレス (動きから推定)。"""
    import re
    hot = {a for a, (nm, _) in LABELS.items() if re.match(rf"^{ex}( \d+|: (Hot|Cold))", nm)} | set(EXTRA_HOT.get(ex, ()))
    dep = {a for a, (nm, _) in LABELS.items() if nm.startswith(f"{ex} Deposit")}
    # ラベルつき入金アドレス 3 個以上から受け取っているラベル無しアドレスも hot とみなす (掃き出し先。推定)
    srcs = defaultdict(set)
    for r in rows:
        if r[4] in dep and not LABELS.get(r[5], ("",))[0]:
            srcs[r[5]].add(r[4])
    hot |= {a for a, x in srcs.items() if len(x) >= 3}
    dep -= hot
    dep |= {r[4] for r in rows if r[5] in hot and r[4] not in hot and not LABELS.get(r[4], ("", ""))[0]}
    return hot, dep


def kind(a):
    nm, tags = LABELS.get(a, ("", []))
    if a in DEX_POOLS or "Uniswap V" in nm:
        return "DEX"
    if any(k in nm for k in ("Deposit", "Coinbase", "OKX", "Upbit", "Gate", "Bithumb", "BtcTurk", "Bitvavo", "Kraken", "KuCoin", "MEXC", "Bitget", "Revolut", "Paribu", "Bybit", "HTX", "Crypto.com", "Binance")):
        return "他取引所"
    return "ラベル無し" if not nm else "その他"


# NMR がプールに入る = 売り、出る = 買い。ルーター (1inch・CoW・Kyber) は通り道なので数えない。
DEX_POOLS = {"0x000000000004444c5dc75cb358380d2e3de08a90"}  # Uniswap V4: Pool Manager (全プール共用)


def buckets(sym, ex="Binance"):
    load_labels()
    rows = load(sym)
    hot, dep = classify(rows, ex)
    H = defaultdict(lambda: defaultdict(float))
    for t, _, _, _, f, to, v in rows:
        h = t // 3600 * 3600
        if f in hot and to not in hot:
            H[h]["wd"] += v; H[h]["wd_n"] += 1
            H[h]["wd_" + kind(to)] += v
            H[h]["wd_max"] = max(H[h]["wd_max"], v)
        if to in dep and f not in hot and f not in dep:
            H[h]["dp"] += v; H[h]["dp_n"] += 1
            src = LABELS.get(f, ("",))[0]
            H[h]["dp_from_" + (src.split(" ")[0].rstrip(":") if src else "無印")] += v
        if kind(f) == "DEX" and kind(to) != "DEX":
            H[h]["dex_buy"] += v
        if kind(to) == "DEX" and kind(f) != "DEX":
            H[h]["dex_sell"] += v
    return rows, hot, dep, H


COLS = [("wd", "出金"), ("wd_n", "件"), ("wd_max", "最大1件"), ("wd_ラベル無し", "→無印"), ("wd_他取引所", "→他取引所"), ("dp", "入金"), ("dp_n", "件"), ("dex_buy", "DEX買"), ("dex_sell", "DEX売")]


def hourly(sym, a, b, ex="Binance"):
    rows, hot, dep, H = buckets(sym, ex)
    print(f"{sym} {ex}: hot {len(hot)} 個, 入金アドレス {len(dep)} 個 (うち動きからの推定 {sum(1 for d in dep if not LABELS.get(d, ('',))[0])})")
    print("時刻(UTC)   " + " ".join(f"{n:>9}" for _, n in COLS) + "   純出金")
    for h in range(ts(a), ts(b), 3600):
        d = H.get(h, {})
        print(f"{fmt(h)} " + " ".join(f"{d.get(k, 0):>9,.0f}" for k, _ in COLS) + f" {d.get('wd', 0) - d.get('dp', 0):>9,.0f}")


def event(sym, t0, ex="Binance", base_days=7, pre=12, post=30):
    """t0 の前 base_days 日を平常として、t0-pre 時間 〜 t0+post 時間の各時間を「平常の何番目か (百分位)」で見る。"""
    rows, hot, dep, H = buckets(sym, ex)
    base_days, pre, post = int(base_days), int(pre), int(post)
    t0 = ts(t0) // 3600 * 3600
    first = rows[0][0] // 3600 * 3600 + 3600
    bh = [h for h in range(max(first, t0 - base_days * 86400), t0 - pre * 3600, 3600)]
    if len(bh) < 48:
        print(f"{sym}: 平常の時間が {len(bh)} 時間しか無い"); return
    print(f"{sym} {ex} 出来事 {fmt(t0)}: 平常 = {fmt(bh[0])}〜{fmt(bh[-1])} ({len(bh)} 時間), hot {len(hot)} 個 入金アドレス {len(dep)} 個")
    base = {}
    for k in ("wd", "wd_ラベル無し", "dp", "dex_buy", "dex_sell"):
        xs = sorted(H.get(h, {}).get(k, 0) for h in bh)
        base[k] = xs
        q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
        print(f"  平常 {k:<12} 中央値 {q(.5):>8,.0f} / 90% {q(.9):>8,.0f} / 最大 {xs[-1]:>8,.0f} / 合計/日 {sum(xs) / len(xs) * 24:>9,.0f}")
    pct = lambda k, v: sum(1 for x in base[k] if x < v) / len(base[k]) * 100
    print("時刻(UTC)     出金 (百分位)  →無印 (百分位)    入金 (百分位)   DEX買 (百分位)  DEX売")  # 百分位 = 平常の時間のうち、この値より小さい時間の割合
    for h in range(t0 - pre * 3600, t0 + post * 3600, 3600):
        d = H.get(h, {})
        g = lambda k: f"{d.get(k, 0):>8,.0f} ({pct(k, d.get(k, 0)):>3.0f})"
        src = " ".join(f"{k[8:]}:{v:,.0f}" for k, v in sorted(d.items(), key=lambda kv: -kv[1]) if k.startswith("dp_from_"))
        print(f"{fmt(h)} {g('wd')} {g('wd_ラベル無し')} {g('dp')} {g('dex_buy')} {d.get('dex_sell', 0):>8,.0f}" + ("  <= t0" if h == t0 else "") + (f"  入金元 {src}" if src else ""))


def big(sym, a, b, minv=3000, ex="Binance"):
    """期間内の大きな Transfer を時刻順に (ラベルつき)。"""
    rows, hot, dep, _ = buckets(sym, ex)
    nm = lambda x: (LABELS.get(x, ("",))[0] or ("(Binance 入金アドレス推定)" if x in dep else ""))[:28]
    for t, _, tx, _, f, to, v in rows:
        if ts(a) <= t < ts(b) and v >= float(minv):
            print(f"{fmt(t, '%m-%d %H:%M:%S')} {v:>11,.0f}  {f[:10]} {nm(f):<28} -> {to[:10]} {nm(to):<28} {tx[:14]}")



if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    load_labels()
    {"fetch": fetch, "top": top, "labels": labels, "hourly": hourly, "event": event, "big": big}[cmd](*args)
