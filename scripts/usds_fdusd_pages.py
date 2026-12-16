"""USDS / DAI と FDUSD のページ用の実測 (標準ライブラリだけ、鍵なし、読み取りだけ)。

使い方: python3 -I scripts/usds_fdusd_pages.py [節の名前 ...]
節: binance90 event2504 events minute depth listing volume supply cg coinbase kraken chain yields
何も渡さなければ全部。結果は標準出力に出すだけで、何も書き込まない。
"""
import json
import statistics
import sys
import time
import urllib.request
from datetime import datetime, timezone

BN = "https://data-api.binance.vision/api/v3"
RPC = "https://ethereum-rpc.publicnode.com"
UA = {"User-Agent": "wiki-research/1.0"}


def get(url, data=None, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={**UA, **({"Content-Type": "application/json"} if data else {})})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def ts(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def ms(s):
    return int(datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() * 1000)


def klines(sym, interval, start=None, end=None, limit=1000):
    out = []
    cur = start
    while True:
        q = f"{BN}/klines?symbol={sym}&interval={interval}&limit={limit}"
        if cur is not None:
            q += f"&startTime={cur}"
        if end is not None:
            q += f"&endTime={end}"
        k = get(q)
        out += k
        if len(k) < limit or start is None:
            break
        cur = k[-1][0] + 1
    return out


def dev_summary(name, rows, ref=1.0):
    """rows: [(open_ms, low, close)]"""
    c = [r[2] / ref - 1 for r in rows]
    lo = min(rows, key=lambda r: r[1])
    print(f"{name}: n={len(rows)} {ts(rows[0][0])}〜{ts(rows[-1][0])} 終値の平均 {statistics.mean(c)*100:+.3f}% "
          f"中央値 {statistics.median(c)*100:+.3f}% 最小 {min(c)*100:+.3f}% 最大 {max(c)*100:+.3f}% "
          f"|ずれ|>0.5% {sum(abs(x) > 0.005 for x in c)} 本 >1% {sum(abs(x) > 0.01 for x in c)} 本 "
          f"安値の最小 {lo[1]} ({ts(lo[0])})")


def binance90():
    end = int(time.time() * 1000)
    start = end - 90 * 86400 * 1000
    for sym in ["FDUSDUSDT", "FDUSDUSDC", "USDSUSDT", "USDCUSDT"]:
        for iv in ["1d", "1h"]:
            k = klines(sym, iv, start, end)
            dev_summary(f"{sym} {iv}", [(r[0], float(r[3]), float(r[4])) for r in k])
    # FDUSD を USDC 建てで直した値 (FDUSDUSDT / USDCUSDT の 1h 終値)
    a = {r[0]: float(r[4]) for r in klines("FDUSDUSDT", "1h", start, end)}
    b = {r[0]: float(r[4]) for r in klines("USDCUSDT", "1h", start, end)}
    rows = [(t, a[t] / b[t], a[t] / b[t]) for t in sorted(a) if t in b]
    dev_summary("FDUSD/USDC (FDUSDUSDT÷USDCUSDT の 1h 終値)", rows)
    # 月ごとの FDUSDUSDT 日足終値の平均
    k = klines("FDUSDUSDT", "1d", ms("2023-07-01 00:00"), end)
    by = {}
    for r in k:
        by.setdefault(ts(r[0])[:7], []).append(float(r[4]))
    print("FDUSDUSDT 月ごとの日足終値の平均 / 最小:")
    print("  " + " ".join(f"{m}:{statistics.mean(v):.4f}/{min(v):.4f}" for m, v in by.items()))


def event2504():
    for sym in ["FDUSDUSDT", "FDUSDUSDC"]:
        k = klines(sym, "1m", ms("2025-04-02 15:00"), ms("2025-04-03 06:00"))
        lo = min(k, key=lambda r: float(r[3]))
        first = next((r for r in k if float(r[4]) < 0.99), None)
        back = None
        if first:
            seen_low = False
            for r in k:
                if r[0] >= lo[0]:
                    seen_low = True
                if seen_low and float(r[4]) >= 0.99:
                    back = r
                    break
        vol = sum(float(r[7]) for r in k if ms("2025-04-02 15:30") <= r[0] < ms("2025-04-02 17:00"))
        print(f"{sym} 1m: 安値 {lo[3]} ({ts(lo[0])}) 終値が初めて 0.99 割れ {ts(first[0]) if first else '-'} "
              f"安値のあと 0.99 以上に戻った最初の終値 {ts(back[0]) if back else '-'} "
              f"15:30〜17:00 の代金 {vol/1e6:.0f} 百万")
    for iv in ["1h"]:
        k = klines("FDUSDUSDT", iv, ms("2025-04-02 12:00"), ms("2025-04-06 00:00"))
        print("FDUSDUSDT 1h:", " ".join(f"{ts(r[0])[5:]} L{float(r[3]):.4f} C{float(r[4]):.4f} V{float(r[7])/1e6:.0f}M" for r in k[:40]))
    k = klines("FDUSDUSDT", "1d", ms("2025-03-28 00:00"), ms("2025-04-15 00:00"))
    print("FDUSDUSDT 1d:", " ".join(f"{ts(r[0])[5:10]} L{float(r[3]):.4f} C{float(r[4]):.4f} V{float(r[7])/1e6:.0f}M" for r in k))
    # 同じ時間の BTC 建ての値差 (BTCFDUSD ÷ BTCUSDT)
    a = {r[0]: float(r[4]) for r in klines("BTCFDUSD", "1m", ms("2025-04-02 15:30"), ms("2025-04-02 16:30"))}
    b = {r[0]: float(r[4]) for r in klines("BTCUSDT", "1m", ms("2025-04-02 15:30"), ms("2025-04-02 16:30"))}
    r = [(t, a[t] / b[t]) for t in sorted(a) if t in b]
    mx = max(r, key=lambda x: x[1])
    print(f"BTCFDUSD÷BTCUSDT 1m 終値の最大 {mx[1]:.4f} ({ts(mx[0])})")


def events():
    """全期間の FDUSDUSDT 1h で、終値が 1% を超えてずれた日。"""
    k = klines("FDUSDUSDT", "1h", ms("2023-07-01 00:00"))
    days = {}
    for r in k:
        lo, c = float(r[3]), float(r[4])
        d = ts(r[0])[:10]
        if abs(c - 1) > 0.01 or lo < 0.98:
            x = days.setdefault(d, [9, 0, 0])
            x[0] = min(x[0], lo)
            x[1] += abs(c - 1) > 0.01
    print(f"FDUSDUSDT 1h 全期間 {ts(k[0][0])}〜{ts(k[-1][0])} n={len(k)}")
    for d, (lo, n, _) in days.items():
        print(f"  {d} 安値 {lo:.4f} 終値1%超の本数 {n}")


def minute():
    """FDUSD のほかの外れの 1 分足 (2024-03-05、2025-09-24、2026-12-03)。"""
    for sym, a, b in [("FDUSDUSDT", "2024-03-05 00:00", "2024-03-06 00:00"), ("FDUSDUSDT", "2025-09-24 00:00", "2025-09-25 00:00"),
                      ("FDUSDUSDT", "2026-12-02 12:00", "2026-12-06 00:00"), ("FDUSDUSDC", "2026-12-02 12:00", "2026-12-06 00:00")]:
        k = klines(sym, "1m", ms(a), ms(b))
        lo = min(k, key=lambda r: float(r[3]))
        below = [r for r in k if float(r[4]) < 0.99]
        print(f"{sym} {a[:10]}: 安値 {lo[3]} ({ts(lo[0])}) 足の代金 {float(lo[7])/1e3:.0f}k 終値が 0.99 未満の 1 分足 {len(below)} 本"
              + (f" ({ts(below[0][0])}〜{ts(below[-1][0])})" if below else ""))
    k = klines("FDUSDUSDT", "1h", ms("2026-11-25 00:00"), ms("2026-12-10 00:00"))
    print("FDUSDUSDT 1h 2026-11-25〜12-10 の終値の最小:", min(float(r[4]) for r in k), ts(min(k, key=lambda r: float(r[4]))[0]))


def depth():
    for sym in ["FDUSDUSDT", "FDUSDUSDC", "USDSUSDT", "USDCUSDT"]:
        d = get(f"{BN}/depth?symbol={sym}&limit=5000")
        bids = [(float(p), float(q)) for p, q in d["bids"]]
        asks = [(float(p), float(q)) for p, q in d["asks"]]
        mid = (bids[0][0] + asks[0][0]) / 2
        line = f"{sym}: 買い {bids[0][0]} / 売り {asks[0][0]} 中値 {mid:.5f}"
        for w in [0.001, 0.005, 0.01]:
            b = sum(p * q for p, q in bids if p >= mid * (1 - w))
            a = sum(p * q for p, q in asks if p <= mid * (1 + w))
            line += f" | ±{w*100:g}%: 買い {b/1e6:.2f}M 売り {a/1e6:.2f}M"
        print(line)


def listing():
    ei = get(f"{BN}/exchangeInfo?permissions=SPOT")["symbols"]
    f = [s for s in ei if s["quoteAsset"] == "FDUSD"]
    tr = [s["symbol"] for s in f if s["status"] == "TRADING"]
    print(f"FDUSD 建て: 載っている {len(f)} 取引中 {len(tr)} 止まった {len(f)-len(tr)}")
    print("  取引中:", " ".join(tr))
    print("  FDUSD が base:", [(s["symbol"], s["status"]) for s in ei if s["baseAsset"] == "FDUSD"])
    print("  DAI/USDS:", [(s["symbol"], s["status"]) for s in ei if s["baseAsset"] in ("DAI", "USDS") or s["quoteAsset"] in ("DAI", "USDS")])
    for s in ei:
        if s["symbol"] in ("FDUSDUSDT", "USDSUSDT"):
            fl = {x["filterType"]: x for x in s["filters"]}
            print(f"  {s['symbol']} tick {fl['PRICE_FILTER']['tickSize']} step {fl['LOT_SIZE']['stepSize']} min {fl.get('NOTIONAL', {}).get('minNotional')}")


def volume():
    """BTC の FDUSD 建てと USDT 建ての月の代金 (1M 足の quote volume)。"""
    a = {ts(r[0])[:7]: float(r[7]) for r in klines("BTCFDUSD", "1M")}
    b = {ts(r[0])[:7]: float(r[7]) for r in klines("BTCUSDT", "1M", ms("2023-07-01 00:00"))}
    print("BTC の月の代金 (億): FDUSD 建て / USDT 建て / FDUSD の割合")
    print("  " + " ".join(f"{m}:{a[m]/1e8:.0f}/{b.get(m,0)/1e8:.0f}/{a[m]/(a[m]+b.get(m,1))*100:.0f}%" for m in sorted(a)))
    t = get(f"{BN}/ticker/24hr?symbols=" + urllib.request.quote(json.dumps(["FDUSDUSDT", "FDUSDUSDC", "BTCFDUSD", "ETHFDUSD", "BTCUSDT", "USDSUSDT", "BTCUSDS", "USDSJPY", "FDUSDTRY"], separators=(",", ":"))))
    for x in t:
        print(f"  {x['symbol']}: 終値 {x['lastPrice']} 24h 代金 {float(x['quoteVolume'])/1e6:.2f}M 高 {x['highPrice']} 安 {x['lowPrice']}")


def supply():
    ids = {"FDUSD": 119, "USDS": 209, "DAI": 5}
    for name, i in ids.items():
        d = get(f"https://stablecoins.llama.fi/stablecoincharts/all?stablecoin={i}")
        pts = [(int(r["date"]), r["totalCirculating"]["peggedUSD"]) for r in d if r.get("totalCirculating")]
        last_t, last = pts[-1]
        def at(days):
            t = last_t - days * 86400
            return min(pts, key=lambda p: abs(p[0] - t))[1]
        pk = max(pts, key=lambda p: p[1])
        print(f"{name}: {datetime.fromtimestamp(last_t, timezone.utc):%Y-%m-%d} {last/1e8:.2f} 億 | 30日前 {at(30)/1e8:.2f} 90日前 {at(90)/1e8:.2f} "
              f"1年前 {at(365)/1e8:.2f} 2年前 {at(730)/1e8:.2f} | 最大 {pk[1]/1e8:.2f} ({datetime.fromtimestamp(pk[0], timezone.utc):%Y-%m-%d})")


def cg():
    for cid in ["first-digital-usd", "usds", "dai"]:
        d = get(f"https://api.coingecko.com/api/v3/coins/{cid}/market_chart?vs_currency=usd&days=90")
        p = d["prices"]
        c = [x[1] - 1 for x in p]
        mn = min(p, key=lambda x: x[1])
        print(f"CoinGecko {cid} 90d n={len(p)} 平均 {statistics.mean(c)*100:+.3f}% 最小 {mn[1]:.4f} ({ts(mn[0])}) 最大 {max(c)*100:+.3f}% "
              f"|ずれ|>0.5% {sum(abs(x) > 0.005 for x in c)} 点")
        time.sleep(8)


def coinbase():
    print("Coinbase DAI-USD:", {k: v for k, v in get("https://api.exchange.coinbase.com/products/DAI-USD").items() if k in ("status", "trading_disabled")})
    for prod in ["USDS-USD"]:
        end = int(time.time())
        rows = []
        for k in range(2):
            e = end - k * 300 * 21600
            s = e - 300 * 21600
            u = (f"https://api.exchange.coinbase.com/products/{prod}/candles?granularity=21600"
                 f"&start={datetime.fromtimestamp(s, timezone.utc).isoformat()}&end={datetime.fromtimestamp(e, timezone.utc).isoformat()}")
            try:
                rows += get(u)
            except Exception as e:  # noqa: BLE001
                print("  candles 失敗:", repr(e))
        rows = sorted({r[0]: r for r in rows}.values())
        rows = [r for r in rows if r[0] >= end - 90 * 86400]
        dev_summary(f"Coinbase {prod} 6h", [(r[0] * 1000, r[1], r[4]) for r in rows])
        st = get(f"https://api.exchange.coinbase.com/products/{prod}/stats")
        bk = get(f"https://api.exchange.coinbase.com/products/{prod}/book?level=2")
        bid, ask = float(bk["bids"][0][0]), float(bk["asks"][0][0])
        mid = (bid + ask) / 2
        b = sum(float(p) * float(q) for p, q, _ in bk["bids"] if float(p) >= mid * 0.995)
        a = sum(float(p) * float(q) for p, q, _ in bk["asks"] if float(p) <= mid * 1.005)
        print(f"  24h 量 {float(st['volume'])/1e6:.2f}M 枚 最良 {bid}/{ask} ±0.5% 買い {b/1e6:.2f}M 売り {a/1e6:.2f}M")


def kraken():
    d = get("https://api.kraken.com/0/public/Ticker?pair=DAIUSD,DAIUSDT,USDSUSD")
    for k, v in d["result"].items():
        print(f"Kraken {k}: 買い {v['b'][0]} 売り {v['a'][0]} 24h 量 {float(v['v'][1])/1e6:.3f}M 枚 安 {v['l'][1]} 高 {v['h'][1]}")
    print("Kraken error:", d.get("error"))


def call(to, data, tag="latest"):
    r = get(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": data}, tag]}).encode())
    return int(r["result"], 16)


def storage(to, slot):
    r = get(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_getStorageAt", "params": [to, slot, "latest"]}).encode())
    return r["result"]


def chain():
    # 関数の選択子は keccak256 の先頭 4 バイト (手で計算した値)
    USDS = "0xdC035D45d973E3EC169d2276DDab16f1e407384F"
    SUSDS = "0xa3931d71877C0E7a3148CB7Eb4463524FEc27fbD"
    DAI = "0x6B175474E89094C44Da98b954EedeAC495271d0F"
    SDAI = "0x83F20F44975D03b1b09e64809B757c47f942BEeA"
    POT = "0x197E90f9FAD81970bA7976f33CbD77088E5D7cf7"
    LITEPSM = "0xf6e72Db5454dd049d0788e411b06CfAF16853042"
    USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
    TS, SSR, DSR, CHI, TIN, TOUT, BUF, POCKET = "0x18160ddd", "0x03607ceb", "0x487bf082", "0xc92aecc4", "0x568d4b6f", "0xfae036d5", "0x15232515", "0xcccef9e2"
    yr = 365 * 86400
    print(f"USDS totalSupply {call(USDS, TS)/1e26:.2f} 億 / DAI {call(DAI, TS)/1e26:.2f} 億 / sUSDS {call(SUSDS, TS)/1e26:.2f} 億 / sDAI {call(SDAI, TS)/1e26:.2f} 億")
    ssr = call(SUSDS, SSR) / 1e27
    dsr = call(POT, DSR) / 1e27
    print(f"SSR (sUSDS.ssr) 年 {(ssr**yr-1)*100:.3f}% / DSR (Pot.dsr) 年 {(dsr**yr-1)*100:.3f}% / sUSDS.chi {call(SUSDS, CHI)/1e27:.6f} / Pot.chi {call(POT, CHI)/1e27:.6f}")
    pocket = "0x" + hex(call(LITEPSM, POCKET))[2:].rjust(40, "0")
    bal = call(USDC, "0x70a08231" + pocket[2:].rjust(64, "0")) / 1e6
    print(f"LitePSM tin {call(LITEPSM, TIN)} tout {call(LITEPSM, TOUT)} buf {call(LITEPSM, BUF)/1e18/1e8:.2f} 億 pocket {pocket} の USDC {bal/1e8:.2f} 億")
    impl = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
    for n, a in [("USDS", USDS), ("sUSDS", SUSDS), ("DAI", DAI), ("sDAI", SDAI)]:
        print(f"  {n} の EIP-1967 実装スロット: {storage(a, impl)}")
    print("  ブロック:", int(get(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber", "params": []}).encode())["result"], 16), datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))


def yields():
    pools = {"sUSDS (SSR)": "d8c4eff5-c8a9-46fc-a888-057c4c668e72", "sDAI (DSR)": "c8a24fee-ec00-4f38-86c0-9f6daebc4225"}
    for n, p in pools.items():
        d = get(f"https://yields.llama.fi/chart/{p}")["data"]
        prev = None
        out = []
        for r in d:
            a = round(r["apy"] or 0, 2)
            if a != prev:
                out.append(f"{r['timestamp'][:10]}:{a}")
            prev = a
        print(f"{n} DefiLlama yields の変化点 ({d[0]['timestamp'][:10]}〜): " + " ".join(out))


SECTIONS = {f.__name__: f for f in [binance90, event2504, events, minute, depth, listing, volume, supply, cg, coinbase, kraken, chain, yields]}

if __name__ == "__main__":
    print("取得:", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    for name in sys.argv[1:] or SECTIONS:
        print(f"\n== {name}")
        try:
            SECTIONS[name]()
        except Exception as e:  # noqa: BLE001
            print("  失敗:", repr(e))
