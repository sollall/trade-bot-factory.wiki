"""オンチェーンの貸し借りの比較 ([[レンディングの比較]]) の数字を、公開 API と公開 RPC で読む。
標準ライブラリだけ、鍵なし、読み取りだけ (eth_call と GET/POST の照会だけ)。

読むもの
  1. DefiLlama (api.llama.fi/protocols): 各プロトコルの TVL (= 預かりのうち貸し出されていない分) と借入額
  2. Aave v3 系 (Aave v3 Ethereum Core・SparkLend・HyperLend・HypurrFi Pooled): 資産ごとの
     担保にできる上限 (LTV)・清算の閾値・清算ボーナス・清算ボーナスのうち運営の取り分・凍結・停止
  2b. HyperLend・HypurrFi の WHYPE の値の出どころ (業者) と最後の更新時刻
  3. Compound v3 (Ethereum の cUSDCv3): 担保ごとの清算の閾値・清算の罰金 (liquidationFactor)・
     担保の売り値の割引 (storeFrontPriceFactor)・停止の状態
  4. Liquity v2 (Ethereum): 担保ごとの MCR・CCR・SCR・清算の罰金、店じまい (shutdown) の有無
  5. Morpho Blue: 預かりの大きい市場の LLTV (Morpho の公開 API)
使い方: python3 -I lending_compare.py
"""
import json, time, urllib.request

UA = {"content-type": "application/json", "user-agent": "research"}
RPC = {
    1: ["https://mainnet.gateway.tenderly.co", "https://ethereum-rpc.publicnode.com"],
    999: ["https://rpc.hyperliquid.xyz/evm", "https://hyperliquid.drpc.org"],
}

# ---- keccak256 (関数の selector を作るため。標準ライブラリに無いので自前) ----
_RC = [0x1, 0x8082, 0x800000000000808A, 0x8000000080008000, 0x808B, 0x80000001, 0x8000000080008081,
       0x8000000000008009, 0x8A, 0x88, 0x80008009, 0x8000000A, 0x8000808B, 0x800000000000008B,
       0x8000000000008089, 0x8000000000008003, 0x8000000000008002, 0x8000000000000080, 0x800A,
       0x800000008000000A, 0x8000000080008081, 0x8000000000008080, 0x80000001, 0x8000000080008008]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1

def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & _M if n else x

def _f(A):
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
    return A

def keccak(data):
    r = 136
    p = bytearray(data) + b"\x01"
    while len(p) % r:
        p += b"\x00"
    p[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for i in range(0, len(p), r):
        for j in range(r // 8):
            A[j % 5][j // 5] ^= int.from_bytes(p[i + 8 * j:i + 8 * j + 8], "little")
        A = _f(A)
    return b"".join(A[j % 5][j // 5].to_bytes(8, "little") for j in range(4))

def sel(sig):
    return "0x" + keccak(sig.encode())[:4].hex()

# ---- 通信 ----
def post(url, body, timeout=30):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))

def get(url, timeout=60):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout))

def call(chain, to, sig, *args):
    data = sel(sig) + "".join(a.lower().replace("0x", "").rjust(64, "0") if isinstance(a, str) else hex(a)[2:].rjust(64, "0") for a in args)
    err = None
    for k in range(6):
        u = RPC[chain][k % len(RPC[chain])]
        try:
            r = post(u, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": to, "data": data}, "latest"]})
            if "error" in r:
                err = r["error"]; time.sleep(0.5 * (k + 1)); continue
            return bytes.fromhex(r["result"][2:])
        except Exception as e:
            err = e; time.sleep(0.5 * (k + 1))
    raise RuntimeError(f"{sig} @ {to}: {str(err)[:120]}")

def words(b):
    return [int.from_bytes(b[i:i + 32], "big") for i in range(0, len(b), 32)]

def addr(w):
    return "0x" + hex(w)[2:].rjust(40, "0")

def dyn_string(b, off):
    n = int.from_bytes(b[off:off + 32], "big")
    return b[off + 32:off + 32 + n].decode(errors="replace")

# ---- 1. DefiLlama ----
LLAMA = ["aave-v3", "aave-v4", "morpho-blue", "sparklend", "compound-v3", "kamino-lend", "jupiter-lend",
         "hyperlend-pooled", "hypurrfi-pooled", "liquity-v2", "felix-cdp", "felix-vaults", "euler-v2", "fluid-lending"]

def llama():
    d = get("https://api.llama.fi/protocols")
    print("\n== DefiLlama (TVL = 預かりのうち貸し出されていない分。単位 100 万ドル) ==")
    print("slug | TVL | 借入 | TVL+借入 | 主なチェーン")
    for s in LLAMA:
        p = next((x for x in d if x["slug"] == s), None)
        if not p:
            print(s, "見つからず"); continue
        ct = p.get("chainTvls", {})
        bor = ct.get("borrowed", 0) or 0
        top = sorted([(k, v) for k, v in ct.items() if "-" not in k and k not in ("borrowed", "staking", "pool2", "vesting")], key=lambda x: -x[1])[:3]
        print(f"{s} | {p['tvl']/1e6:,.0f} | {bor/1e6:,.0f} | {(p['tvl']+bor)/1e6:,.0f} | " + ", ".join(f"{k} {v/1e6:,.0f}" for k, v in top))

# ---- 2. Aave v3 系 ----
AAVE_LIKE = {  # 名前: (chain, PoolDataProvider または PoolAddressesProvider, 種類)
    "Aave v3 Ethereum Core": (1, "0x0a16f2FCC0D44FaE41cc54e079281D84A363bECD", "dp"),   # bgd-labs/aave-address-book
    "SparkLend (Ethereum)": (1, "0xFc21d6d146E6086B8359705C8b28512a983db0cb", "dp"),   # sparkdotfi/spark-address-registry
    "HyperLend Core": (999, "0x4f4d4cA1e0a8A21FE0B460613bEbe917f2eb4326", "dp"),       # docs.hyperlend.finance
    "HypurrFi Pooled": (999, "0xA73ff12D177D8F1Ec938c3ba0e87D33524dD5594", "ap"),      # explorer の名札 (公式文書では未確認)
}

def aave_like():
    for name, (ch, a, kind) in AAVE_LIKE.items():
        print(f"\n== {name} ==")
        try:
            if kind == "ap":
                a = addr(words(call(ch, a, "getPoolDataProvider()"))[0])
                print("PoolDataProvider:", a)
            raw = call(ch, a, "getAllReservesTokens()")
            w = words(raw)
            n = int.from_bytes(raw[w[0]:w[0] + 32], "big")
            base = w[0] + 32
            toks = []
            for i in range(n):
                eo = base + int.from_bytes(raw[base + 32 * i:base + 32 * i + 32], "big")
                so = int.from_bytes(raw[eo:eo + 32], "big")
                sym = dyn_string(raw, eo + so)
                t = addr(int.from_bytes(raw[eo + 32:eo + 64], "big"))
                toks.append((sym, t))
            print("資産 | LTV | 清算の閾値 | 清算ボーナス | 運営の取り分(ボーナスのうち) | 担保可 | 凍結 | 停止")
            for sym, t in toks:
                c = words(call(ch, a, "getReserveConfigurationData(address)", t))
                ltv, lt, lb = c[1] / 100, c[2] / 100, (c[3] - 10000) / 100 if c[3] else 0
                try:
                    paused = words(call(ch, a, "getPaused(address)", t))[0]
                except Exception:
                    paused = "?"
                try:
                    fee = words(call(ch, a, "getLiquidationProtocolFee(address)", t))[0] / 100
                except Exception:
                    fee = "?"
                print(f"{sym} | {ltv:g}% | {lt:g}% | {lb:g}% | {fee}% | {bool(c[5])} | {bool(c[9])} | {paused}")
        except Exception as e:
            print("読めず:", e)

def hyperevm_oracles():
    """HyperLend と HypurrFi の WHYPE の値の出どころ (どのオラクルを使うか) だけを出す。"""
    print("\n== HyperEVM: WHYPE の値の出どころ (Aave 系のオラクルの getSourceOfAsset) ==")
    whype = "0x5555555555555555555555555555555555555555"
    oracles = {"HyperLend": "0xC9Fb4fbE842d57EAc1dF3e641a281827493A630e",
               "HypurrFi": addr(words(call(999, "0xA73ff12D177D8F1Ec938c3ba0e87D33524dD5594", "getPriceOracle()"))[0])}
    for name, o in oracles.items():
        src = addr(words(call(999, o, "getSourceOfAsset(address)", whype))[0])
        b = call(999, src, "description()")
        desc = dyn_string(b, words(b)[0])
        print(f"{name}: {src} 「{desc}」")

# ---- 3. Compound v3 ----
COMET = "0xc3d688B66703497DAA19211EEdff47f25384cdc3"  # cUSDCv3 (Ethereum)

def compound():
    print("\n== Compound v3 cUSDCv3 (Ethereum) ==")
    n = words(call(1, COMET, "numAssets()"))[0]
    sfpf = words(call(1, COMET, "storeFrontPriceFactor()"))[0] / 1e18
    print(f"storeFrontPriceFactor = {sfpf:g} (担保の売り値の割引 = この値 x (1 - liquidationFactor))")
    for f in ["isAbsorbPaused()", "isBuyPaused()", "isSupplyPaused()", "isWithdrawPaused()", "isTransferPaused()"]:
        print(f, bool(words(call(1, COMET, f))[0]))
    print("pauseGuardian", addr(words(call(1, COMET, "pauseGuardian()"))[0]), "governor", addr(words(call(1, COMET, "governor()"))[0]))
    print("担保 | 借りられる上限 | 清算の閾値 | 清算の罰金 (1-liquidationFactor) | 売り値の割引")
    for i in range(n):
        w = words(call(1, COMET, "getAssetInfo(uint8)", i))
        asset = addr(w[1])
        try:
            s = call(1, asset, "symbol()")
            sym = dyn_string(s, words(s)[0]) if len(s) > 64 else s.rstrip(b"\x00").decode()
        except Exception:
            sym = asset
        bcf, lcf, lf = w[4] / 1e18, w[5] / 1e18, w[6] / 1e18
        print(f"{sym} | {bcf*100:g}% | {lcf*100:g}% | {(1-lf)*100:g}% | {sfpf*(1-lf)*100:g}%")

# ---- 4. Liquity v2 ----
LIQUITY = {  # addresses/1.json (liquity/bold)
    "WETH": ("0x20f7c9ad66983f6523a0881d0f82406541417526", "0x7bcb64b2c9206a5b699ed43363f6f98d4776cf5a"),
    "wstETH": ("0x8d733f7ea7c23cbea7c613b6ebd845d46d3aac54", "0xa2895d6a3bf110561dfe4b71ca539d84e1928b22"),
    "rETH": (None, "0xb2b2abeb5c357a234363ff5d180912d319e3e19e"),
}

def liquity():
    print("\n== Liquity v2 (Ethereum) ==")
    for sym, (reg, tm) in LIQUITY.items():
        out = [sym]
        if reg:
            for f in ["MCR()", "CCR()", "SCR()", "LIQUIDATION_PENALTY_SP()", "LIQUIDATION_PENALTY_REDISTRIBUTION()"]:
                try:
                    out.append(f"{f[:-2]}={words(call(1, reg, f))[0]/1e16:g}%")
                except Exception:
                    out.append(f"{f[:-2]}=?")
        try:
            out.append(f"shutdownTime={words(call(1, tm, 'shutdownTime()'))[0]}")
        except Exception:
            out.append("shutdownTime=?")
        print(" ".join(out))

# ---- 5. Morpho Blue ----
def morpho():
    # listed:true を付けないと、値の付け方のおかしい市場 (預かり 600 億ドルなど) が上に来る (2026-12-16 確認)
    print("\n== Morpho Blue: 預かりの大きい市場 (公開 API、Morpho のアプリに載っている市場だけ) ==")
    q = ('{ markets(first: 15, orderBy: SupplyAssetsUsd, orderDirection: Desc, where: {listed: true}) { items { lltv '
         'loanAsset { symbol } collateralAsset { symbol } morphoBlue { chain { id } } '
         'state { supplyAssetsUsd borrowAssetsUsd } } } }')
    d = post("https://blue-api.morpho.org/graphql", {"query": q}, 60)
    for m in d["data"]["markets"]["items"]:
        c = (m.get("collateralAsset") or {}).get("symbol")
        print(f"chain {m['morphoBlue']['chain']['id']} | {c} / {m['loanAsset']['symbol']} | LLTV {int(m['lltv'])/1e16:g}% | "
              f"預かり {m['state']['supplyAssetsUsd']/1e6:,.0f} | 借入 {m['state']['borrowAssetsUsd']/1e6:,.0f} (100 万ドル)")

if __name__ == "__main__":
    print("取得:", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    for f in (llama, aave_like, hyperevm_oracles, compound, liquity, morpho):
        try:
            f()
        except Exception as e:
            print(f.__name__, "失敗:", e)
