"""ラップトークン (包んだ暗号資産) を横に並べて測る。[[ラップトークンの比較]] の数字の元。

公開 API だけ。鍵不要・読み取りだけ・標準ライブラリだけ。python3 -I wrapped_compare.py [日数=90]

測るもの
 1. 板のある取引所の日足終値で「ラップ ÷ 元」の比率 (直接の組、または同じ場のドル建て 2 本の割り算)
 2. DefiLlama の日次価格で同じ比率 (取引所に組が無いもの。集計値なので粗い)
 3. 値段が増える型 (wstETH・rETH・cbETH・weETH) は、コントラクトの交換比率を過去のブロックで読み、
    「市場の比率 ÷ コントラクトの比率 − 1」(= 本当の割引・上乗せ) を出す
 4. 発行量 (各チェーンの totalSupply / Solana の getTokenSupply)、いまの交換比率
 5. Lido の引き出し待ち、止める関数 (paused) の有無
 6. CoinGecko の流通量、7. 過去の大きなずれ (2022 WBTC・stETH、2025-10-10 Binance)
 8. CoinGecko の日次価格 (vs BTC・ETH・SOL)。取引所にも DefiLlama にも点が無いもの (tBTC・LBTC など) 用。集計値なので粗い
 9. 止める・凍結の関数と、押せる役のアドレス (バイトコードの関数セレクタと、pauser() などの読み取り。Safe なら何人中何人か)

騰落率は普通の騰落率 (終値 ÷ 前の終値 − 1)。時刻はすべて UTC。
"""
import calendar, json, sys, time, urllib.request, statistics as st

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
NOW = int(time.time())
END = NOW // 86400 * 86400          # 今日の UTC 0 時 (= 最後に閉じた日足の終わり)
START = END - (DAYS + 1) * 86400    # 終値を DAYS+1 本


def get(url, data=None, tries=5):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"content-type": "application/json", "user-agent": "research"})
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            err = e
            time.sleep(8 if "429" in str(e) else 1.5 + 1.5 * i)
    raise err


def day(ts):
    return time.strftime("%Y-%m-%d", time.gmtime(ts))


# ---------- keccak-256 (関数セレクタ用。標準ライブラリの sha3 は別物なので自前) ----------
_RC = [0x1, 0x8082, 0x800000000000808A, 0x8000000080008000, 0x808B, 0x80000001, 0x8000000080008081,
       0x8000000000008009, 0x8A, 0x88, 0x80008009, 0x8000000A, 0x8000808B, 0x800000000000008B,
       0x8000000000008089, 0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x800A,
       0x800000008000000A, 0x8000000080008081, 0x8000000000008080, 0x80000001, 0x8000000080008008]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1


def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & _M if n else x


def keccak(b):
    b = bytearray(b) + b"\x01"
    while len(b) % 136:
        b += b"\x00"
    b[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for off in range(0, len(b), 136):
        for i in range(17):
            A[i % 5][i // 5] ^= int.from_bytes(b[off + 8 * i:off + 8 * i + 8], "little")
        for rc in _RC:
            C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
            D = [C[(x - 1) % 5] ^ _rol(C[(x + 1) % 5], 1) for x in range(5)]
            A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
            B = [[0] * 5 for _ in range(5)]
            for x in range(5):
                for y in range(5):
                    B[y][(2 * x + 3 * y) % 5] = _rol(A[x][y], _ROT[x][y])
            A = [[B[x][y] ^ ((~B[(x + 1) % 5][y]) & B[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
            A[0][0] ^= rc
    return b"".join(A[i % 5][i // 5].to_bytes(8, "little") for i in range(4))


assert keccak(b"totalSupply()")[:4].hex() == "18160ddd"


def sel(sig):
    return "0x" + keccak(sig.encode())[:4].hex()


RPC = {
    "ethereum": "https://gateway.tenderly.co/public/mainnet",
    "base": "https://mainnet.base.org",
    "arbitrum": "https://arb1.arbitrum.io/rpc",
    "optimism": "https://mainnet.optimism.io",
    "polygon": "https://polygon-bor-rpc.publicnode.com",
    "bsc": "https://bsc-dataseed.binance.org",
    "hyperevm": "https://rpc.hyperliquid.xyz/evm",
}


def call(chain, to, sig, arg="", block="latest"):
    r = get(RPC[chain], {"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                         "params": [{"to": to, "data": sel(sig) + arg}, block]})
    if "result" not in r or r["result"] in ("0x", None):
        raise RuntimeError(str(r)[:120])
    return int(r["result"], 16)


# ---------- 日足 ----------
def binance(sym):
    rows = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={START * 1000}&endTime={END * 1000 - 1}&limit=500")
    return {r[0] // 1000 + 86400: float(r[4]) for r in rows}   # キー = 足が閉じた時刻


def coinbase(sym):
    rows = get(f"https://api.exchange.coinbase.com/products/{sym}/candles?granularity=86400&start={START}&end={END - 1}")
    return {r[0] + 86400: float(r[4]) for r in rows}


def okx(sym):
    out, after = {}, END * 1000
    while True:
        rows = get(f"https://www.okx.com/api/v5/market/history-candles?instId={sym}&bar=1Dutc&after={after}&limit=100")["data"]
        for r in rows:
            if int(r[0]) // 1000 >= START:
                out[int(r[0]) // 1000 + 86400] = float(r[4])
        if len(rows) < 100 or int(rows[-1][0]) // 1000 < START:
            return out
        after = int(rows[-1][0])


def bybit(sym):
    rows = get(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={sym}&interval=D&start={START * 1000}&end={END * 1000 - 1}&limit=200")["result"]["list"]
    return {int(r[0]) // 1000 + 86400: float(r[4]) for r in rows}


def hl(coin):
    rows = get("https://api.hyperliquid.xyz/info", {"type": "candleSnapshot", "req": {
        "coin": coin, "interval": "1d", "startTime": START * 1000, "endTime": END * 1000 - 1}})
    return {r["t"] // 1000 + 86400: float(r["c"]) for r in rows}


def llama(ids):
    """DefiLlama の日次価格。{id: {日付: (時刻, 価格)}}"""
    out = {}
    j = get(f"https://coins.llama.fi/chart/{','.join(ids)}?start={START + 86400}&span={DAYS + 1}&period=1d")["coins"]
    for k, v in j.items():
        out[k] = {day(p["timestamp"]): (p["timestamp"], p["price"]) for p in v["prices"]}
    return out


def ratio(a, b):
    return {t: a[t] / b[t] for t in sorted(a) if t in b and b[t]}


def show(name, r, peg=True, keyfmt=day):
    """r: {キー: 比率}。peg=True なら 1 からのずれ、False なら比率そのものの動き。"""
    ks = sorted(r)
    if len(ks) < 5:
        print(f"{name:34s} データ不足 ({len(ks)} 本)")
        return
    v = [r[k] for k in ks]
    ch = [v[i] / v[i - 1] - 1 for i in range(1, len(v))]
    kf = (lambda k: k) if isinstance(ks[0], str) else (lambda k: keyfmt(k - 86400))
    imin, imax = v.index(min(v)), v.index(max(v))
    ich = max(range(len(ch)), key=lambda i: abs(ch[i]))
    if peg:
        print(f"{name:34s} n={len(v):3d} {kf(ks[0])}〜{kf(ks[-1])} 平均{(st.mean(v) - 1) * 100:+.3f}% "
              f"最小{(v[imin] - 1) * 100:+.3f}% ({kf(ks[imin])}) 最大{(v[imax] - 1) * 100:+.3f}% ({kf(ks[imax])}) "
              f"最後{(v[-1] - 1) * 100:+.3f}% 日次の動き最大{ch[ich] * 100:+.3f}% ({kf(ks[ich + 1])}) 標準偏差{st.pstdev(ch) * 100:.3f}%")
    else:
        yrs = (len(v) - 1) / 365
        print(f"{name:34s} n={len(v):3d} {kf(ks[0])}〜{kf(ks[-1])} 始{v[0]:.5f} 終{v[-1]:.5f} "
              f"期間{(v[-1] / v[0] - 1) * 100:+.3f}% (年率{((v[-1] / v[0]) ** (1 / yrs) - 1) * 100:+.2f}%) "
              f"日次の動き最大{ch[ich] * 100:+.3f}% ({kf(ks[ich + 1])}) 標準偏差{st.pstdev(ch) * 100:.3f}%")


def safe(label, fn):
    try:
        return fn()
    except Exception as e:
        print(f"!! {label}: 取れず ({str(e)[:100]})")
        return None


print(f"取得: {time.strftime('%Y-%m-%d %H:%M', time.gmtime(NOW))} UTC / 日足 {day(START)}〜{day(END - 86400)} ({DAYS + 1} 本)")

# ---------- 1. 取引所の日足 ----------
print("\n== 1. 取引所の日足終値 (ラップ ÷ 元) ==")
print("-- 1 対 1 のはずのもの (1 からのずれ) --")
for name, fn in [
    ("WBTC/BTC Binance 直接", lambda: binance("WBTCBTC")),
    ("WBTC/BTC Bybit 直接", lambda: bybit("WBTCBTC")),
    ("stETH/ETH OKX 直接", lambda: okx("STETH-ETH")),
    ("stETH/ETH Bybit (USDT 2 本)", lambda: ratio(bybit("STETHUSDT"), bybit("ETHUSDT"))),
    ("UBTC/USDC HL ÷ BTC-USD Coinbase", lambda: ratio(hl("@142"), coinbase("BTC-USD"))),
    ("UBTC/USDC HL ÷ BTCUSDC Binance", lambda: ratio(hl("@142"), binance("BTCUSDC"))),
    ("UETH/USDC HL ÷ ETHUSDC Binance", lambda: ratio(hl("@151"), binance("ETHUSDC"))),
    ("USOL/USDC HL ÷ SOLUSDC Binance", lambda: ratio(hl("@156"), binance("SOLUSDC"))),
    ("USDT0/USDC HL ÷ (1/USDCUSDT Binance)", lambda: ratio(hl("@166"), {t: 1 / p for t, p in binance("USDCUSDT").items()})),
    ("USDT0/USDC HL (そのまま)", lambda: hl("@166")),
]:
    r = safe(name, fn)
    if r:
        show(name, r, peg=True)
print("-- 値段が増える型 (比率そのものの動き) --")
CEX_ACC = {}
for name, fn in [
    ("WBETH/ETH Binance 直接", lambda: binance("WBETHETH")),
    ("mETH/ETH Bybit 直接", lambda: bybit("METHETH")),
    ("cbETH/ETH Coinbase 直接", lambda: coinbase("CBETH-ETH")),
    ("BNSOL/SOL Binance 直接", lambda: binance("BNSOLSOL")),
    ("bbSOL/SOL Bybit 直接", lambda: bybit("BBSOLSOL")),
    ("jitoSOL/SOL Coinbase (USD 2 本)", lambda: ratio(coinbase("JITOSOL-USD"), coinbase("SOL-USD"))),
]:
    r = safe(name, fn)
    if r:
        CEX_ACC[name] = r
        show(name, r, peg=False)

# ---------- 2. DefiLlama の日次価格 ----------
print("\n== 2. DefiLlama の日次価格 (集計値。粗い) ==")
E = "ethereum:"
LL = {  # 名前: (id, 元, 1 対 1 か)
    "WBTC": (E + "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "BTC", True),
    "cbBTC": (E + "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf", "BTC", True),
    "tBTC": (E + "0x18084fbA666a33d37592fA2633fD49a74DD93a88", "BTC", True),
    "LBTC": (E + "0x8236a87084f8B84306f72007F36F2618A5634494", "BTC", False),
    "FBTC": (E + "0xC96dE26018A54D51c097160568752c4E3BD6C364", "BTC", True),
    "SolvBTC": (E + "0x7A56E1C57C7475CCf742a1832B028F0456652F97", "BTC", True),
    "BTCB": ("bsc:0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c", "BTC", True),
    "UBTC": ("coingecko:unit-bitcoin", "BTC", True),
    "stETH": (E + "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84", "ETH", True),
    "wstETH": (E + "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0", "ETH", False),
    "weETH": (E + "0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee", "ETH", False),
    "rETH": (E + "0xae78736Cd615f374D3085123A210448E74Fc6393", "ETH", False),
    "cbETH": (E + "0xBe9895146f7AF43049ca1c1AE358B0541Ea49704", "ETH", False),
    "rsETH": (E + "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7", "ETH", False),
    "ezETH": (E + "0xbf5495Efe5DB9ce00f80364C8B423567e58d2110", "ETH", False),
    "jitoSOL": ("solana:J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn", "SOL", False),
    "mSOL": ("solana:mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So", "SOL", False),
    "jupSOL": ("solana:jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v", "SOL", False),
    "sUSDe": (E + "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497", "USD", False),
    "sUSDS": (E + "0xa3931d71877C0E7a3148CB7Eb4463524FEc27fbD", "USD", False),
    "USDe": (E + "0x4c9EDD5852cd905f086C759E8383e09bff1E68B3", "USD", True),
    "USDC.e (Arbitrum)": ("arbitrum:0xFF970A61A04b1cA14834A43f5dE4533eBDDB5CC8", "USDC", True),
    "USDC.e (Polygon)": ("polygon:0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", "USDC", True),
    "USDT0 (HyperEVM)": ("hyperliquid:0xB8CE59FC3717ada4C02eaDF9682A9e934F625ebb", "USDT", True),
}
BASE = {"BTC": "coingecko:bitcoin", "ETH": "coingecko:ethereum", "SOL": "coingecko:solana",
        "USDC": "coingecko:usd-coin", "USDT": "coingecko:tether"}
P = {}
ids = [v[0] for v in LL.values()] + list(BASE.values())
for i in range(0, len(ids), 4):   # 1 回の点数に上限があるので 4 個ずつ
    got = safe("llama " + ids[i][:30], lambda: llama(ids[i:i + 4]))
    if got:
        P.update({k.lower(): v for k, v in got.items()})
    time.sleep(1)
LL_RATIO = {}
for name, (tid, base, peg) in LL.items():
    a = P.get(tid.lower())
    if not a:
        print(f"{name:34s} DefiLlama に価格なし")
        continue
    if base == "USD":
        r = {d: p for d, (_, p) in a.items()}
    else:
        b = P.get(BASE[base], {})
        # 同じ日でも記録時刻が 30 分以上ずれた点は捨てる (値動きが混ざるため)
        r = {d: p / b[d][1] for d, (t, p) in a.items() if d in b and abs(b[d][0] - t) <= 1800}
    LL_RATIO[name] = (r, {d: t for d, (t, _) in a.items()})
    show(f"{name}/{base} DefiLlama", r, peg=peg)

# ---------- 3. コントラクトの交換比率と比べる ----------
print("\n== 3. 市場の比率 ÷ コントラクトの交換比率 − 1 (値段が増える型の本当の割引・上乗せ) ==")
ADDR = {
    "wstETH": "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0", "rETH": "0xae78736Cd615f374D3085123A210448E74Fc6393",
    "cbETH": "0xBe9895146f7AF43049ca1c1AE358B0541Ea49704", "weETH": "0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee",
}
RATE_SIG = {"wstETH": "stEthPerToken()", "rETH": "getExchangeRate()", "cbETH": "exchangeRate()", "weETH": "getRate()"}
_blk = {}


def block_at(ts):
    if ts not in _blk:
        _blk[ts] = get(f"https://coins.llama.fi/block/ethereum/{ts}")["height"]
    return _blk[ts]


def onchain_rate(tok, ts):
    return call("ethereum", ADDR[tok], RATE_SIG[tok], block=hex(block_at(ts))) / 1e18


def premium(tok, market, ts_of):
    out, rates = {}, {}
    for k in sorted(market):
        try:
            rates[k] = onchain_rate(tok, ts_of(k))
            out[k] = market[k] / rates[k]
        except Exception as e:
            print(f"   {tok} {k}: 比率を読めず ({str(e)[:60]})")
    ks = sorted(rates)
    if len(ks) > 1:
        g = rates[ks[-1]] / rates[ks[0]]
        print(f"   {tok} コントラクトの比率 {rates[ks[0]]:.6f} → {rates[ks[-1]]:.6f} ({(g - 1) * 100:+.3f}% / {len(ks) - 1} 日、"
              f"年率 {(g ** (365 / (len(ks) - 1)) - 1) * 100:.2f}%)")
    return out


for tok in ["wstETH", "rETH", "weETH", "cbETH"]:
    if tok in LL_RATIO:
        r, ts = LL_RATIO[tok]
        pr = safe(tok, lambda: premium(tok, r, lambda d: ts[d]))
        if pr:
            show(f"{tok} (市場=DefiLlama)", pr, peg=True)
if "cbETH/ETH Coinbase 直接" in CEX_ACC:
    pr = safe("cbETH", lambda: premium("cbETH", CEX_ACC["cbETH/ETH Coinbase 直接"], lambda t: t))
    if pr:
        show("cbETH (市場=Coinbase CBETH-ETH)", pr, peg=True)

# ---------- 4. 発行量といまの交換比率 ----------
print("\n== 4. 発行量 (totalSupply、いま) ==")
SUP = [  # 名前, チェーン, アドレス, 小数
    ("WBTC", "ethereum", "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", 8),
    ("cbBTC", "ethereum", "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf", 8),
    ("cbBTC", "base", "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf", 8),
    ("cbBTC", "arbitrum", "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf", 8),
    ("tBTC", "ethereum", "0x18084fbA666a33d37592fA2633fD49a74DD93a88", 18),
    ("LBTC", "ethereum", "0x8236a87084f8B84306f72007F36F2618A5634494", 8),
    ("FBTC", "ethereum", "0xC96dE26018A54D51c097160568752c4E3BD6C364", 8),
    ("SolvBTC", "ethereum", "0x7A56E1C57C7475CCf742a1832B028F0456652F97", 18),
    ("SolvBTC", "bsc", "0x4aae823a6a0b376De6A78e74eCC5b079d38cBCf7", 18),
    ("BTCB", "bsc", "0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c", 18),
    ("WETH", "ethereum", "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", 18),
    ("stETH", "ethereum", "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84", 18),
    ("wstETH", "ethereum", "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0", 18),
    ("weETH", "ethereum", "0xCd5fE23C85820F7B72D0926FC9b05b43E359b7ee", 18),
    ("eETH", "ethereum", "0x35fA164735182de50811E8e2E824cFb9B6118ac2", 18),
    ("rETH", "ethereum", "0xae78736Cd615f374D3085123A210448E74Fc6393", 18),
    ("cbETH", "ethereum", "0xBe9895146f7AF43049ca1c1AE358B0541Ea49704", 18),
    ("rsETH", "ethereum", "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7", 18),
    ("ezETH", "ethereum", "0xbf5495Efe5DB9ce00f80364C8B423567e58d2110", 18),
    ("mETH", "ethereum", "0xd5F7838F5C461fefF7FE49ea5ebaF7728bB0ADfa", 18),
    ("WBETH", "ethereum", "0xa2E3356610840701BDf5611a53974510Ae27E2e1", 18),
    ("WBETH", "bsc", "0xa2E3356610840701BDf5611a53974510Ae27E2e1", 18),
    ("sUSDe", "ethereum", "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497", 18),
    ("USDe", "ethereum", "0x4c9EDD5852cd905f086C759E8383e09bff1E68B3", 18),
    ("sUSDS", "ethereum", "0xa3931d71877C0E7a3148CB7Eb4463524FEc27fbD", 18),
    ("USDC (native)", "arbitrum", "0xaf88d065e77c8cC2239327C5EDb3A432268e5831", 6),
    ("USDC.e", "arbitrum", "0xFF970A61A04b1cA14834A43f5dE4533eBDDB5CC8", 6),
    ("USDC (native)", "optimism", "0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85", 6),
    ("USDC.e", "optimism", "0x7F5c764cBc14f9669B88837ca1490cCa17c31607", 6),
    ("USDC (native)", "polygon", "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359", 6),
    ("USDC.e", "polygon", "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", 6),
    ("USDT0 (旧 USDT)", "arbitrum", "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9", 6),
    ("USDT0", "hyperevm", "0xB8CE59FC3717ada4C02eaDF9682A9e934F625ebb", 6),
]
for name, chain, addr, dec in SUP:
    v = safe(f"{name} {chain}", lambda: call(chain, addr, "totalSupply()") / 10 ** dec)
    if v is not None:
        print(f"{name:18s} {chain:9s} {v:>20,.2f}")
    time.sleep(0.2)

print("-- Solana (getTokenSupply) --")
for name, mint in [("jitoSOL", "J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn"), ("mSOL", "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So"),
                   ("jupSOL", "jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v"), ("bnSOL", "BNso1VUJnh4zcfpZa6986Ea66P6TCp59hvtNJ8b1X85"),
                   ("bbSOL", "Bybit2vBJGhPF52GBdNaQfUJ6ZpThSgHBobjWZpLPb4B"), ("dSOL", "Dso1bDeDjCQxTrWHqUUi63oBvV7Mdm6WaobLbQ7gnPQ"),
                   ("cbBTC (Solana)", "cbbtcf3aa214zXHbiAZQwf4122FBYbraNdFqgw4iMij")]:
    v = safe(name, lambda: get("https://api.mainnet-beta.solana.com", {"jsonrpc": "2.0", "id": 1, "method": "getTokenSupply",
                                                                      "params": [mint]})["result"]["value"]["uiAmount"])
    if v is not None:
        print(f"{name:24s} {v:>20,.2f}")
    time.sleep(0.5)

print("\n-- いまの交換比率 (コントラクト) --")
ONE = f"{10 ** 18:064x}"
for name, fn in [
    ("wstETH → stETH (stEthPerToken)", lambda: call("ethereum", ADDR["wstETH"], "stEthPerToken()") / 1e18),
    ("rETH → ETH (getExchangeRate)", lambda: call("ethereum", ADDR["rETH"], "getExchangeRate()") / 1e18),
    ("cbETH → ETH (exchangeRate)", lambda: call("ethereum", ADDR["cbETH"], "exchangeRate()") / 1e18),
    ("weETH → eETH (getRate)", lambda: call("ethereum", ADDR["weETH"], "getRate()") / 1e18),
    ("WBETH → ETH (exchangeRate)", lambda: call("ethereum", "0xa2E3356610840701BDf5611a53974510Ae27E2e1", "exchangeRate()") / 1e18),
    ("rsETH → ETH (LRTOracle.rsETHPrice)", lambda: call("ethereum", "0x349A73444b1a310BAe67ef67973022020d70020d", "rsETHPrice()") / 1e18),
    ("mETH → ETH (Staking.mETHToETH)", lambda: call("ethereum", "0xe3cBd06D7dadB3F4e6557bAb7EdD924CD1489E8f", "mETHToETH(uint256)", ONE) / 1e18),
    ("sUSDe → USDe (convertToAssets)", lambda: call("ethereum", "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497", "convertToAssets(uint256)", ONE) / 1e18),
    ("sUSDS → USDS (convertToAssets)", lambda: call("ethereum", "0xa3931d71877C0E7a3148CB7Eb4463524FEc27fbD", "convertToAssets(uint256)", ONE) / 1e18),
    ("LBTC → BTC (getRate)", lambda: call("ethereum", "0x8236a87084f8B84306f72007F36F2618A5634494", "getRate()") / 1e18),
]:
    v = safe(name, fn)
    if v is not None:
        print(f"{name:38s} {v:.6f}")

# ---------- 5. 退出待ち ----------
print("\n== 5. 退出待ち ==")
# ETH 全体の退出待ち (beaconcha.in の API) は鍵が要るようになったので読んでいない
WQ = "0x889edC2eDab5f40e902b864aD4d7AdE8E412F9B1"
v = safe("Lido unfinalizedStETH", lambda: call("ethereum", WQ, "unfinalizedStETH()") / 1e18)
if v is not None:
    print(f"Lido 引き出し待ちの stETH (WithdrawalQueue.unfinalizedStETH): {v:,.0f}")
for name, addr in [("WBTC", "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599"), ("cbBTC", "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf"),
                   ("LBTC", "0x8236a87084f8B84306f72007F36F2618A5634494"), ("cbETH", ADDR["cbETH"]), ("weETH", ADDR["weETH"]),
                   ("rsETH", "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7")]:
    v = safe(f"{name} paused()", lambda: call("ethereum", addr, "paused()"))
    if v is not None:
        print(f"{name} の paused(): {bool(v)} (関数がある = 止める仕組みがある)")
v = safe("sUSDe cooldownDuration", lambda: call("ethereum", "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497", "cooldownDuration()"))
if v is not None:
    print(f"sUSDe の cooldownDuration(): {v} 秒 ({v / 86400:.2f} 日。0 なら待ち無しで戻せる)")
v = safe("LBTC getRedeemForBtcMinAmount", lambda: call("ethereum", "0x8236a87084f8B84306f72007F36F2618A5634494", "getRedeemForBtcMinAmount()"))
if v is not None:
    print(f"LBTC の戻す最小 (getRedeemForBtcMinAmount): {v / 1e8:.8f} LBTC (手数料は別)")

# ---------- 6. CoinGecko の流通量 (チェーンをまたいだ合計の目安。UBTC などコントラクトから読めないもの用) ----------
print("\n== 6. CoinGecko の流通量 (全チェーン合計の目安) ==")
CG = ["wrapped-bitcoin", "coinbase-wrapped-btc", "tbtc", "lombard-staked-btc", "unit-bitcoin", "solv-btc", "ignition-fbtc",
      "binance-bitcoin", "kraken-wrapped-bitcoin", "staked-ether", "wrapped-steth", "wrapped-eeth", "rocket-pool-eth",
      "coinbase-wrapped-staked-eth", "kelp-dao-restaked-eth", "wrapped-beacon-eth", "jito-staked-sol", "msol",
      "binance-staked-sol", "jupiter-staked-sol", "usdt0", "ethena-staked-usde", "susds", "unit-ethereum", "unit-solana"]
rows = safe("CoinGecko", lambda: get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=" + ",".join(CG)))
for x in rows or []:
    print(f"{x['id']:30s} {x['symbol']:8s} 流通 {x['circulating_supply'] or 0:>18,.2f}  時価 {(x['market_cap'] or 0) / 1e6:>10,.1f} 百万ドル  価格 {x['current_price']}")

# ---------- 7. 過去の大きなずれを同じやり方で測り直す ----------
print("\n== 7. 過去のずれ (日足の安値・終値) ==")


def bn_range(sym, d0, d1, interval="1d"):
    t0 = calendar.timegm(time.strptime(d0, "%Y-%m-%d"))
    t1 = calendar.timegm(time.strptime(d1, "%Y-%m-%d"))
    return get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval={interval}&startTime={t0 * 1000}&endTime={t1 * 1000}&limit=1000")


def past(label, rows, fair=None):
    """fair: 比率が 1 でないとき、基準にする値 (期間の最初の終値)"""
    if not rows:
        return
    base = fair or 1.0
    lo = min(rows, key=lambda r: float(r[3]))
    cl = min(rows, key=lambda r: float(r[4]))
    print(f"{label}: 安値の最小 {float(lo[3]):.5f} ({(float(lo[3]) / base - 1) * 100:+.2f}%, {day(lo[0] // 1000)}) / "
          f"終値の最小 {float(cl[4]):.5f} ({(float(cl[4]) / base - 1) * 100:+.2f}%, {day(cl[0] // 1000)}) / 基準 {base:.5f}")
    for r in rows:
        if abs(float(r[4]) / base - 1) > 0.004 or abs(float(r[3]) / base - 1) > 0.02:
            print(f"   {day(r[0] // 1000)} 安値 {(float(r[3]) / base - 1) * 100:+.2f}% 終値 {(float(r[4]) / base - 1) * 100:+.2f}%")


r = safe("WBTCBTC 2022", lambda: bn_range("WBTCBTC", "2022-11-01", "2023-01-31"))
past("WBTC/BTC Binance 2022-11-01〜2023-01-31", r)
for sym in ["WBETHETH", "BNSOLSOL"]:
    r = safe(sym, lambda: bn_range(sym, "2025-10-05", "2025-10-15"))
    if r:
        past(f"{sym} Binance 2025-10-05〜10-15", r, fair=float(r[0][4]))
# 2025-10-10 の急落は 21 時台 (UTC)。1 分足は 1 回 1000 本までなので 20:00〜翌 12:00 を取る
T0, T1 = calendar.timegm((2025, 10, 10, 20, 0, 0)), calendar.timegm((2025, 10, 11, 12, 0, 0))


def bn_1m(sym):
    rows = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1m&startTime={T0 * 1000}&endTime={T1 * 1000}&limit=1000")
    return {r[0] // 1000: (float(r[3]), float(r[4])) for r in rows}


for sym, base in [("WBETHUSDT", "ETHUSDT"), ("BNSOLUSDT", "SOLUSDT"), ("USDEUSDT", None)]:
    a = safe(sym, lambda: bn_1m(sym))
    b = safe(base, lambda: bn_1m(base)) if base else None
    if not a:
        continue
    t0 = min(a)
    fair = a[t0][1] / b[t0][1] if b else 1.0          # 20:00 の比率を基準にする
    rr = {t: (a[t][0] / b[t][1] if b else a[t][0], a[t][1] / b[t][1] if b else a[t][1]) for t in sorted(a) if not b or t in b}
    tlo = min(rr, key=lambda t: rr[t][0])
    back = next((t for t in sorted(rr) if t > tlo and abs(rr[t][1] / fair - 1) < 0.01), None)
    hm = lambda t: time.strftime("%m-%d %H:%M", time.gmtime(t))
    print(f"{sym}{' ÷ ' + base if base else ''} 1 分足 2025-10-10 20:00〜10-11 12:00: 基準 {fair:.5f} → 安値 {rr[tlo][0]:.5f} "
          f"({(rr[tlo][0] / fair - 1) * 100:+.1f}%, {hm(tlo)} UTC) / 終値が基準の 1% 内に戻った最初 {hm(back) if back else 'なし'} UTC")


def llama_hist(a, b, d0, n):
    t0 = calendar.timegm(time.strptime(d0, "%Y-%m-%d"))
    j = get(f"https://coins.llama.fi/chart/{a},{b}?start={t0}&span={n}&period=1d")["coins"]
    pa = {day(p["timestamp"]): p for p in j[a]["prices"]}
    pb = {day(p["timestamp"]): p for p in j[b]["prices"]}
    # 記録時刻が 30 分以上ずれた日は捨てる (捨てないと ±15% の見かけのずれが出る)
    return {d: pa[d]["price"] / pb[d]["price"] for d in sorted(pa)
            if d in pb and abs(pa[d]["timestamp"] - pb[d]["timestamp"]) <= 1800}


for label, d0 in [("2022-05〜2022-12", "2022-05-01"), ("2023-01〜2023-08", "2023-01-01")]:
    r = safe("stETH " + label, lambda: llama_hist("coingecko:staked-ether", "coingecko:ethereum", d0, 240))
    if r:
        show(f"stETH/ETH DefiLlama {label}", r, peg=True)
        under = [d for d in r if r[d] < 0.99]
        if under:
            print(f"   1% 超の割引だった日: {len(under)} 日 (最初 {under[0]}、最後 {under[-1]})")
        under = [d for d in r if r[d] < 0.97]
        if under:
            print(f"   3% 超の割引だった日: {len(under)} 日 (最初 {under[0]}、最後 {under[-1]})")


# ---------- 8. CoinGecko の日次価格 (vs BTC・ETH・SOL) ----------
print("\n== 8. CoinGecko の日次価格 (ラップ ÷ 元。集計値なので粗い) ==")
for cid, vs, peg in [("tbtc", "btc", True), ("lombard-staked-btc", "btc", False), ("solv-btc", "btc", True),
                     ("ignition-fbtc", "btc", True), ("binance-bitcoin", "btc", True), ("coinbase-wrapped-btc", "btc", True),
                     ("unit-bitcoin", "btc", True), ("kelp-dao-restaked-eth", "eth", False), ("rocket-pool-eth", "eth", False),
                     ("wrapped-eeth", "eth", False), ("msol", "sol", False), ("jupiter-staked-sol", "sol", False)]:
    j = safe(cid, lambda: get(f"https://api.coingecko.com/api/v3/coins/{cid}/market_chart?vs_currency={vs}&days={DAYS}&interval=daily"))
    if j:
        # 最後の点は「いま」の値なので落とし、UTC 0 時の点だけ使う
        r = {t // 1000 + 86400: p for t, p in j["prices"] if (t // 1000) % 86400 == 0}
        # 注意: 2026-12-12 の時点で ignition-fbtc と unit-bitcoin はまったく同じ値段の列を返した (独自の値段ではない)
        show(f"{cid}/{vs.upper()} CoinGecko", r, peg=peg)
    time.sleep(6)   # 鍵なしは 1 分に数回まで

# ---------- 9. 止める・凍結の関数と、押せる役 ----------
print("\n== 9. 止める・凍結の関数 (バイトコードに関数セレクタがあるか) と押せる役 ==")
SL_IMPL = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"       # EIP-1967 の実装
SL_ZOS = "0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3"       # 古い zeppelinos の実装 (cbBTC・cbETH・WBETH)
SL_BEACON = "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"    # EIP-1967 の beacon (SolvBTC)
FUNCS = ["pause()", "blacklist(address)", "addBlacklist(address)", "addToBlacklist(address,bool)", "lockUser(address)",
         "redistributeLockedAmount(address,address)", "mint(address,uint256)", "upgradeTo(address)", "upgradeToAndCall(address,bytes)"]
ROLES = ["owner()", "pauser()", "blacklister()", "masterMinter()", "blacklistManager()"]


def rpc_raw(chain, method, params):
    return get(RPC[chain], {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).get("result")


def raw_call(chain, to, sig):
    try:
        r = rpc_raw(chain, "eth_call", [{"to": to, "data": sel(sig)}, "latest"])
        return r if r and r != "0x" else None
    except Exception:
        return None


def who(chain, a):
    """アドレスの種類: Safe なら何人中何人か、コードが無ければ EOA (鍵 1 つ)"""
    t, o = raw_call(chain, a, "getThreshold()"), raw_call(chain, a, "getOwners()")
    if t and o and len(o) > 130:
        return f"Safe {int(t, 16)}/{int(o[66:130], 16)}"
    req = raw_call(chain, a, "required()")        # 古い Gnosis MultiSigWallet
    if req and o and len(o) > 130:
        return f"複数署名 {int(req, 16)}/{int(o[66:130], 16)}"
    code = rpc_raw(chain, "eth_getCode", [a, "latest"])
    return "EOA" if code in ("0x", None) else "コントラクト"


def codes(chain, a):
    """本体と、プロキシなら実装のバイトコード"""
    out = [rpc_raw(chain, "eth_getCode", [a, "latest"]) or ""]
    for slot in (SL_IMPL, SL_ZOS):
        v = rpc_raw(chain, "eth_getStorageAt", [a, slot, "latest"])
        if v and int(v, 16):
            out.append(rpc_raw(chain, "eth_getCode", ["0x" + v[-40:], "latest"]) or "")
    v = rpc_raw(chain, "eth_getStorageAt", [a, SL_BEACON, "latest"])
    if v and int(v, 16):
        imp = raw_call(chain, "0x" + v[-40:], "implementation()")
        if imp:
            out.append(rpc_raw(chain, "eth_getCode", ["0x" + imp[-40:], "latest"]) or "")
    return "".join(out).lower()


for name, chain, a in [("WBTC", "ethereum", "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599"),
                       ("WBTC の Controller", "ethereum", "0xCA06411bd7a7296d7dbdd0050DFc846E95fEBEb7"),
                       ("cbBTC", "ethereum", "0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf"),
                       ("tBTC", "ethereum", "0x18084fbA666a33d37592fA2633fD49a74DD93a88"),
                       ("LBTC", "ethereum", "0x8236a87084f8B84306f72007F36F2618A5634494"),
                       ("FBTC", "ethereum", "0xC96dE26018A54D51c097160568752c4E3BD6C364"),
                       ("SolvBTC", "ethereum", "0x7A56E1C57C7475CCf742a1832B028F0456652F97"),
                       ("BTCB", "bsc", "0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c"),
                       ("WETH", "ethereum", "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"),
                       ("rETH", "ethereum", ADDR["rETH"]), ("cbETH", "ethereum", ADDR["cbETH"]),
                       ("weETH", "ethereum", ADDR["weETH"]), ("rsETH", "ethereum", "0xA1290d69c65A6Fe4DF752f95823fae25cB99e5A7"),
                       ("mETH", "ethereum", "0xd5F7838F5C461fefF7FE49ea5ebaF7728bB0ADfa"),
                       ("WBETH", "ethereum", "0xa2E3356610840701BDf5611a53974510Ae27E2e1"),
                       ("sUSDe", "ethereum", "0x9D39A5DE30e57443BfF2A8307A4256c8797A3497"),
                       ("sUSDS", "ethereum", "0xa3931d71877C0E7a3148CB7Eb4463524FEc27fbD")]:
    c = safe(name, lambda: codes(chain, a))
    if c is None:
        continue
    has = [f for f in FUNCS if "63" + sel(f)[2:] in c]       # PUSH4 <セレクタ> を探す (見つからない = その名前の関数は無いはず)
    roles = []
    for r in ROLES:
        v = raw_call(chain, a, r)
        if v and len(v) == 66 and int(v, 16) and int(v, 16) < 2 ** 160:
            roles.append(f"{r[:-2]}={'0x' + v[-40:]} ({who(chain, '0x' + v[-40:])})")
    print(f"{name:20s} 関数: {', '.join(has) or 'なし'}")
    if roles:
        print(f"{'':20s} 役: {'; '.join(roles)}")
    time.sleep(0.3)
