"""OP・CRV・USDe のページの検証用 (2026-12-14)。pages8.py / pages9.py とは別に書いた取り直し。

標準ライブラリだけ、鍵なし、読み取りだけ。実行: python3 -I scripts/verify_pages8_9.py [daily|events|funding|peg|chain|all]
ASOF (UTC) を書いた人の取得時刻に合わせると、funding の窓が同じになる。

計算:
- ボラ = 対数収益率の標準偏差 (n-1) × √365
- 相関・ベータ = 普通の騰落率 (終値 ÷ 前の終値 − 1)
- funding の年率 = 窓の中の率の合計 ÷ 日数 × 365
- ドルからのずれ = 値段 ÷ 1 − 1
"""
import datetime as dt
import json
import math
import statistics as st
import sys
import time
import urllib.request

UA = {"User-Agent": "research"}
SPOT = "https://data-api.binance.vision/api/v3"
FUT = "https://fapi.binance.com/fapi/v1"
HL = "https://api.hyperliquid.xyz/info"
RPC = "https://ethereum-rpc.publicnode.com"  # 書いた人 (tenderly) とは別のゲートウェイ
ASOF = dt.datetime(2026, 12, 13, 15, 41, tzinfo=dt.timezone.utc)


def get(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=40) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001
            if i == 3:
                raise
            time.sleep(5 * (i + 1))


def ms(s):
    return int(dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def iso(m):
    return dt.datetime.fromtimestamp(m / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def kl(sym, interval, start, end, base=SPOT):
    out, t = [], start
    while t < end:
        k = get(f"{base}/klines?symbol={sym}&interval={interval}&startTime={t}&endTime={end - 1}&limit=1000")
        if not k:
            break
        out += k
        t = k[-1][6] + 1
    return out


def pearson(x, y):
    mx, my = st.fmean(x), st.fmean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy), sxy / syy


def daily(coin, first="2025-12-12 00:00", last="2026-12-13 00:00"):
    """日足 (first〜last の前日まで)。"""
    a = kl(coin + "USDT", "1d", ms(first), ms(last))
    b = {r[0]: float(r[4]) for r in kl("BTCUSDT", "1d", ms(first), ms(last))}
    a = [r for r in a if r[0] in b]
    c = [float(r[4]) for r in a]
    cb = [b[r[0]] for r in a]
    print(f"== {coin} 日足 {iso(a[0][0])[:10]}〜{iso(a[-1][0])[:10]} {len(a)} 本")
    ret = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    rb = [cb[i] / cb[i - 1] - 1 for i in range(1, len(c))]
    lg = [math.log(1 + r) for r in ret]
    for n in (30, 90, 365):
        co, be = pearson(ret[-n:], rb[-n:])
        print(f"  {n}日: ボラ {st.stdev(lg[-n:]) * math.sqrt(365):.1%} 5%超 {sum(abs(r) > 0.05 for r in ret[-n:])} 相関 {co:.2f} ベータ {be:.2f}")
    hi = max(a, key=lambda r: float(r[2]))
    lo = min(a, key=lambda r: float(r[3]))
    print(f"  高値 {hi[2]} {iso(hi[0])[:10]} 安値 {lo[3]} {iso(lo[0])[:10]} 始 {c[0]} 終 {c[-1]} 騰落率 {c[-1] / c[0] - 1:+.2%}")
    srt = sorted(range(len(ret)), key=lambda i: ret[i])
    for i in srt[:4] + srt[-4:]:
        print(f"    {iso(a[i + 1][0])[:10]} {ret[i]:+.1%} BTC {rb[i]:+.1%} 安値 {float(a[i + 1][3]) / c[i] - 1:+.1%}")
    print(f"  30日の平均代金 {st.fmean(float(r[7]) for r in a[-30:]):,.0f}")
    wk, we = [], []
    for i in range(len(a) - 90, len(a)):
        d = dt.datetime.fromtimestamp(a[i][0] / 1000, dt.timezone.utc)
        (we if d.weekday() >= 5 else wk).append((float(a[i][7]), abs(ret[i - 1])))
    for lab, g in (("平日", wk), ("土日", we)):
        print(f"  90日 {lab} {len(g)}日: 代金 {st.fmean(v for v, _ in g):,.0f} |騰落| {st.fmean(x for _, x in g):.2%}")
    return a, b


def days(coin, lst):
    """各日の終値の騰落率と安値 (前日終値比)、BTC の同じ日。"""
    for d in lst:
        s = ms(d + " 00:00")
        out = []
        for sym in (coin + "USDT", "BTCUSDT"):
            k = kl(sym, "1d", s - 86400000, s + 86400000)
            if len(k) < 2:
                out.append(f"{sym} 無し")
                continue
            p = float(k[0][4])
            out.append(f"{sym} 前終 {k[0][4]} 終 {k[1][4]} {float(k[1][4]) / p - 1:+.1%} 安 {k[1][3]} {float(k[1][3]) / p - 1:+.1%}")
        print(f"  {d}: " + " | ".join(out))


def span(coin, d0, d1):
    """d0 の前日の終値 → d1 の終値。"""
    out = []
    for sym in (coin + "USDT", "BTCUSDT"):
        k = kl(sym, "1d", ms(d0 + " 00:00") - 86400000, ms(d1 + " 00:00") + 86400000)
        p = float(k[0][4])
        lo = min(k[1:], key=lambda r: float(r[3]))
        out.append(f"{sym} {p}→{k[-1][4]} {float(k[-1][4]) / p - 1:+.1%} 最安 {lo[3]} ({iso(lo[0])[:10]}, {float(lo[3]) / p - 1:+.1%})")
    print(f"  {d0}〜{d1}: " + " | ".join(out))


def years(coin):
    a = kl(coin + "USDT", "1d", ms("2020-08-01 00:00"), ms("2026-12-13 00:00"))
    b = {r[0]: float(r[4]) for r in kl("BTCUSDT", "1d", ms("2020-08-01 00:00"), ms("2026-12-13 00:00"))}
    hi = max(a, key=lambda r: float(r[2]))
    lo = min(a, key=lambda r: float(r[3]))
    print(f"  全期間 {iso(a[0][0])[:10]}〜 {len(a)} 本 高値 {hi[2]} {iso(hi[0])[:10]} 安値 {lo[3]} {iso(lo[0])[:10]}")
    for y in range(2021, 2027):
        idx = [i for i in range(1, len(a)) if iso(a[i][0])[:4] == str(y)]
        ret = [float(a[i][4]) / float(a[i - 1][4]) - 1 for i in idx]
        rb = [b[a[i][0]] / b[a[i - 1][0]] - 1 for i in idx]
        co, be = pearson(ret, rb)
        p0, p1 = float(a[idx[0] - 1][4]), float(a[idx[-1]][4])
        print(f"  {y}: {len(idx)}日 ボラ {st.stdev(math.log(1 + r) for r in ret) * math.sqrt(365):.1%} 5%超 {sum(abs(r) > 0.05 for r in ret)}"
              f" 相関 {co:.2f} ベータ {be:.2f} 年 {p1 / p0 - 1:+.1%} BTC {b[a[idx[-1]][0]] / b[a[idx[0] - 1][0]] - 1:+.1%}")


def fsum(lab, rows, end):
    for n in (90, 30, 7):
        x = [r for t, r in rows if end - n * 86400000 <= t <= end]
        if x:
            print(f"  {lab} {n}日: {len(x)} 回 平均 {st.fmean(x):.6%} 年率 {sum(x) / n * 365:+.1%} マイナス {sum(v < 0 for v in x) / len(x):.0%}"
                  f" 最大 {max(x):.5%} 最小 {min(x):.5%}")


def funding(coin, hl=True, bybit=True, binance=True):
    end = int(ASOF.timestamp() * 1000)
    start = end - 90 * 86400000
    print(f"== {coin} funding (窓の終わり {iso(end)} UTC)")
    if hl:
        rows, s = [], start
        while s < end:
            r = get(HL, {"type": "fundingHistory", "coin": coin, "startTime": s, "endTime": end})
            if not r:
                break
            rows += [(x["time"], float(x["fundingRate"])) for x in r]
            s = r[-1]["time"] + 1
            if len(r) < 500:
                break
            time.sleep(2)
        print(f"  HL {iso(rows[0][0])}〜{iso(rows[-1][0])} {len(rows)} 回 金利分ちょうど {sum(abs(v - 1.25e-5) < 1e-12 for _, v in rows) / len(rows):.0%}")
        fsum("HL", rows, end)
    if binance:
        rows, s = [], start
        while True:
            r = get(f"{FUT}/fundingRate?symbol={coin}USDT&startTime={s}&endTime={end}&limit=200")
            rows += [(x["fundingTime"], float(x["fundingRate"])) for x in r]
            if len(r) < 200:
                break
            s = r[-1]["fundingTime"] + 1
        print(f"  Binance {iso(rows[0][0])}〜{iso(rows[-1][0])} {len(rows)} 回", [x for x in get(f"{FUT}/fundingInfo") if x["symbol"] == coin + "USDT"])
        fsum("Binance", rows, end)
    if bybit:
        rows, e = [], end
        while True:
            r = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={coin}USDT&startTime={start}&endTime={e}&limit=200")["result"]["list"]
            if not r:
                break
            rows += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in r]
            e = int(r[-1]["fundingRateTimestamp"]) - 1
            if len(r) < 200:
                break
        rows.sort()
        i = get(f"https://api.bybit.com/v5/market/instruments-info?category=linear&symbol={coin}USDT")["result"]["list"][0]
        print(f"  Bybit {iso(rows[0][0])}〜{iso(rows[-1][0])} {len(rows)} 回 上下限 {i.get('upperFundingRate')}/{i.get('lowerFundingRate')} 間隔 {i.get('fundingInterval')} 開始 {iso(int(i['launchTime']))}")
        fsum("Bybit", rows, end)


# ---------- ずれ (USDe) ----------
def bybit_1m(sym, s, e):
    out, end = [], e
    while end > s:
        r = get(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={sym}&interval=1&start={s}&end={end}&limit=1000")["result"]["list"]
        if not r:
            break
        out += [[int(x[0]), x[1], x[2], x[3], x[4], x[5], int(x[0]) + 59999, x[6]] for x in r]
        end = int(r[-1][0]) - 1
        if len(r) < 1000:
            break
    return sorted(out)


def dip(lab, k, band=0.01):
    """最安値、安値が帯を初めて割った足、最安値のあと終値が帯の中に戻った最初の足、安値が帯の外の足の数。"""
    if not k:
        print(f"  {lab}: 無し")
        return
    lo = min(k, key=lambda r: float(r[3]))
    first = next((r for r in k if float(r[3]) < 1 - band), None)
    back = next((r for r in k if r[0] > lo[0] and abs(float(r[4]) - 1) <= band), None)
    last_out = max((r[0] for r in k if float(r[3]) < 1 - band), default=None)
    n = sum(float(r[3]) < 1 - band for r in k)
    print(f"  {lab} 帯 {band:.0%}: 最安 {lo[3]} ({iso(lo[0])}) 初めて割った {iso(first[0]) if first else '—'} 最安値のあと終値が戻った {iso(back[0]) if back else '—'}"
          f" 安値が外の足 {n} 本 (最後 {iso(last_out) if last_out else '—'}) 代金 {sum(float(r[7]) for r in k) / 1e6:,.1f}M")


def peg():
    end = ms("2026-12-13 15:00")
    for sym in ("USDEUSDT", "USDEUSDC", "USDCUSDT"):
        k = kl(sym, "1h", end - 90 * 86400000, end)
        c = [float(r[4]) - 1 for r in k]
        lo = min(k, key=lambda r: float(r[3]))
        print(f"== {sym} 1h {len(k)} 本 {iso(k[0][0])}〜{iso(k[-1][0])}: 終値 平均 {st.fmean(c):+.3%} 範囲 {min(c):+.3%}〜{max(c):+.3%} 安値 {lo[3]} ({iso(lo[0])})"
              f" 安値<0.995 {sum(float(r[3]) < 0.995 for r in k)} |終値|>0.5% {sum(abs(x) > 0.005 for x in c)} 1日の代金 {sum(float(r[7]) for r in k) / 90 / 1e6:.2f}M")
        k30 = k[-720:]
        c = [float(r[4]) - 1 for r in k30]
        print(f"   30日: 終値 {min(c):+.3%}〜{max(c):+.3%} 安値の最小 {min(float(r[3]) for r in k30)}")
    d = kl("USDEUSDT", "1d", ms("2024-09-01 00:00"), ms("2026-12-13 00:00"))
    c = [float(r[4]) - 1 for r in d]
    print(f"== USDEUSDT 日足 {iso(d[0][0])[:10]}〜{iso(d[-1][0])[:10]} {len(d)} 本。安値<0.99:", [(iso(r[0])[:10], r[3], r[4]) for r in d if float(r[3]) < 0.99],
          f"終値 {min(c):+.3%}〜{max(c):+.3%} |終値|>0.3% {sum(abs(x) > 0.003 for x in c)}")
    d = kl("USDEUSDC", "1d", ms("2024-09-01 00:00"), ms("2026-12-13 00:00"))
    print(f"   USDEUSDC 日足 {iso(d[0][0])[:10]}〜 {len(d)} 本。安値<0.99:", [(iso(r[0])[:10], r[3], r[4]) for r in d if float(r[3]) < 0.99])
    w = (ms("2025-10-10 20:00"), ms("2025-10-11 04:00"))
    for lab, k in (("Binance USDEUSDT 2025-10-10", kl("USDEUSDT", "1m", *w)), ("Binance USDEUSDC 2025-10-10", kl("USDEUSDC", "1m", *w)),
                   ("Bybit USDEUSDT 2025-10-10", bybit_1m("USDEUSDT", *w)), ("Bybit USDEUSDC 2025-10-10", bybit_1m("USDEUSDC", *w))):
        dip(lab, k)
        dip(lab, k, 0.05)
    for day in ("2025-09-21", "2026-07-11", "2026-08-19", "2026-09-22", "2026-10-30"):
        w = (ms(day + " 00:00"), ms(day + " 00:00") + 86400000)
        dip("Binance USDEUSDT " + day, kl("USDEUSDT", "1m", *w))
        dip("Bybit USDEUSDT " + day, bybit_1m("USDEUSDT", *w))
    k = kl("USDEUSDT", "1m", ms("2026-12-03 00:00"), ms("2026-12-05 00:00"))
    print("  2026-12-03〜04 Binance USDEUSDT 1 分足の安値", min(float(r[3]) for r in k), "本数", len(k))
    k = bybit_1m("USDEUSDT", ms("2026-12-03 00:00"), ms("2026-12-05 00:00"))
    print("  2026-12-03〜04 Bybit USDEUSDT 1 分足の安値", min(float(r[3]) for r in k), "本数", len(k))


# ---------- コントラクト ----------
SEL = {  # 関数セレクタ (api.openchain.xyz の signature-database で確かめた定数。keccak を自前で持たないため)
    "totalSupply()": "18160ddd", "rate()": "2c4e722e", "start_epoch_time()": "7375be26", "supply()": "047fc9aa",
    "totalAssets()": "01e1d114", "convertToAssets(uint256)": "07a2d13a", "cooldownDuration()": "35269315",
    "available_supply()": "24f92a25", "total_debt()": "31dc3ca8", "debt()": "0dca59c1", "get_debt()": "0b576c96",
    "mintedAmount()": "2d380242", "globalConfig()": "a7c1abe0", "stablesDeltaLimit()": "be4088ee", "minter()": "07546172",
}


def call(to, sig, arg="", block="latest", rpc=RPC):
    r = get(rpc, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": "0x" + SEL[sig] + arg}, block]})
    return int(r["result"], 16)


def chain():
    crv, ve = "0xD533a949740bb3306d119CC777fa900bA034cd52", "0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2"
    rate, t0, tot = call(crv, "rate()") / 1e18, call(crv, "start_epoch_time()"), call(crv, "totalSupply()") / 1e18
    av = call(crv, "available_supply()") / 1e18
    print(f"== CRV rate {rate:.6f}/秒 = {rate * 86400:,.0f}/日 = {rate * 86400 * 365:,.0f}/年、開始 {iso(t0 * 1000)}"
          f" 次 {iso((t0 + 365 * 86400) * 1000)} 次の年 {rate / 2 ** 0.25 * 86400 * 365:,.0f} totalSupply {tot:,.0f} available_supply {av:,.0f}")
    lk, vs = call(ve, "supply()") / 1e18, call(ve, "totalSupply()") / 1e18
    print(f"   veCRV supply {lk:,.0f} ({lk / tot:.2%} of totalSupply, {lk / av:.2%} of available) veCRV {vs:,.0f} 平均 {vs / lk * 4:.2f} 年")
    usde, sus = "0x4c9EDD5852cd905f086C759E8383e09bff1E68B3", "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497"
    one = f"{10 ** 18:064x}"
    now = call(sus, "convertToAssets(uint256)", one) / 1e18
    ts_, ta = call(usde, "totalSupply()") / 1e18, call(sus, "totalAssets()") / 1e18
    print(f"== USDe totalSupply {ts_:,.0f} sUSDe totalAssets {ta:,.0f} ({ta / ts_:.1%}) 比率 {now:.6f} cooldown {call(sus, 'cooldownDuration()')}")
    mint = "0xe3490297a08d6fC8Da46Edb7B6142E4F461b62D3"  # 公式文書の Mint and Redeem Contract V2
    g = get(RPC, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": mint, "data": "0x" + SEL["globalConfig()"]}, "latest"]})["result"][2:]
    print(f"   USDe.minter() = 0x{call(usde, 'minter()'):040x}、1 ブロックの上限 発行 {int(g[:64], 16) / 1e18:,.0f} / 償還 {int(g[64:128], 16) / 1e18:,.0f} USDe、"
          f"stablesDeltaLimit {call(mint, 'stablesDeltaLimit()')}")
    arch = "https://gateway.tenderly.co/public/mainnet"  # 過去のブロックは archive が要る
    head = get(arch, {"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByNumber", "params": ["latest", False]})["result"]
    hn, ht = int(head["number"], 16), int(head["timestamp"], 16)
    nowa = call(sus, "convertToAssets(uint256)", one, hex(hn), arch) / 1e18
    for n in (7, 30, 90, 365):
        blk = hn - n * 7200
        b = get(arch, {"jsonrpc": "2.0", "id": 1, "method": "eth_getBlockByNumber", "params": [hex(blk), False]})["result"]
        el = (ht - int(b["timestamp"], 16)) / 86400
        old = call(sus, "convertToAssets(uint256)", one, hex(blk), arch) / 1e18
        print(f"   {el:.2f} 日前 {old:.6f} → {nowa:.6f} 年率 (単純) {(nowa / old - 1) / el * 365:.2%} 複利 {(nowa / old) ** (365 / el) - 1:.2%}")
    op = get("https://mainnet.optimism.io", {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                                              "params": [{"to": "0x4200000000000000000000000000000000000042", "data": "0x18160ddd"}, "latest"]})
    print(f"== OP totalSupply {int(op['result'], 16) / 1e18:,.0f}")


def crvusd():
    """crvUSD の発行量が Curve の API と DefiLlama で違う理由。DefiLlama の数え方 (peggedassets-server の crvusd/index.ts) の
    部品をコントラクトから読み、Curve の API (curve-api の getCrvusdTotalSupplyNumber.js) と比べる。アドレスは DefiLlama の一覧。"""
    mint = call("0xC9332fdCB1C491Dcc683bAe86Fe3cb70360738BC", "total_debt()") / 1e18
    pk = sum(call(a, "debt()") for a in ("0x9201da0d97caaaff53f01b2fb56767c7072de340", "0xfb726f57d251ab5c731e5c64ed4f5f94351ef9f3",
                                         "0x3fa20eaa107de08b38a8734063d605d5842fe09c", "0x338cb2d827112d989a861cde87cd9ffd913a1f9d",
                                         "0x53876b157decf04389eed66c7c29d73863f8c50b")) / 1e18
    yb = sum(call(a, "get_debt()") for a in (
        "0xB42e34Bf1f8627189e099ABDB069B9D73B521E4F", "0xb0faaBE84076c6330A9642a6400e87CE4cAec9d4", "0xa25306937dbA98378c32F167588F5Dc17A95c94b",
        "0xDC90F6B111DF0c26e349d3cC8d3C357b191e109a", "0x61ED017468C8A3bE3Bac972b54fdae6eAfcbcd79", "0x10B663da78055bDA0c7c26712CE1A0613AF0Ae66",
        "0x35095d94E0f1F4a78386B7eB74BB64768A2341e4", "0x49F51d7e279252F3C9a09678fdC65B4dBd5CB196", "0x0e357Af536592F275C6Aa07b8AC2CA6EB3d0cF5a",
        "0x7b9817eb5C49A99875138A5d52bF64a8B2cFFFFE", "0x5f8D24F33Cc5a1D5D1bf012261E6A2214C92233c")) / 1e18
    lend = call("0x21862cA8d044c104ac9EB728c86Bc38B8625BeCD", "mintedAmount()") / 1e18
    api = float(get("https://api.curve.finance/v1/getCrvusdTotalSupply")["data"]["crvusdTotalSupply"])
    ll = sum(v.get("peggedUSD", 0) for v in get("https://stablecoins.llama.fi/stablecoin/110")["currentChainBalances"].values())
    raw = call("0xf939E0A03FB07F59A73314E73794Be0E57ac1b4E", "totalSupply()") / 1e18
    print(f"== crvUSD: 借りて発行 {mint:,.0f} + PegKeeper {pk:,.0f} + YieldBasis {yb:,.0f} = {mint + pk + yb:,.0f} (Curve API {api:,.0f})")
    print(f"   + LlamaLend の貸し手役 (sreUSD 市場) {lend:,.0f} = {mint + pk + yb + lend:,.0f} (DefiLlama {ll:,.0f})。コントラクトの totalSupply {raw:,.0f}")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    print("実行", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    if what in ("daily", "all"):
        daily("OP")
        daily("CRV")
        years("CRV")
    if what in ("events", "all"):
        print("== OP の出来事の日")
        days("OP", ["2025-10-10", "2026-01-08", "2026-01-28", "2026-02-05", "2026-02-18", "2026-02-19", "2026-02-20", "2026-09-18",
                    "2026-10-09", "2026-10-13", "2026-10-14", "2026-10-29", "2026-10-30", "2026-12-03", "2026-12-04"])
        days("ARB", ["2026-09-18"])
        span("OP", "2026-02-18", "2026-02-20")
        span("OP", "2026-10-09", "2026-10-13")
        print("== CRV の出来事の日")
        days("CRV", ["2023-07-30", "2023-07-31", "2023-08-01", "2024-06-13", "2024-12-18", "2024-12-19", "2025-10-10", "2026-11-10",
                     "2026-12-03", "2026-12-04", "2026-10-08", "2026-06-11", "2026-08-21", "2026-08-31", "2026-02-05"])
        span("CRV", "2023-07-30", "2023-08-01")
        span("CRV", "2023-07-30", "2023-08-31")
        span("CRV", "2024-06-13", "2024-06-30")
    if what in ("funding", "all"):
        funding("OP")
        funding("CRV")
        for c in ("BTC", "ETH", "SOL"):
            funding(c, hl=False, bybit=False)
        funding("USDE", hl=False, binance=False)
    if what in ("peg", "all"):
        peg()
    if what in ("chain", "all"):
        chain()
        crvusd()
