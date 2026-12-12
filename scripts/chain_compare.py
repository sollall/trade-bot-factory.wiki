"""チェーンの比較ページ用の実測 (標準ライブラリだけ・鍵不要・読むだけ)。

  python3 chain_compare.py            # 全部測って JSON を標準出力に出す
  python3 chain_compare.py evm        # EVM のチェーンだけ
  python3 chain_compare.py other      # Solana / Tron / Sui / TON / HyperCore
  python3 chain_compare.py llama      # DefiLlama (ステーブルコインの量・DEX の出来高)

測るもの
  EVM     直近 N ブロックの平均間隔、base fee、優先手数料 (eth_feeHistory の 10/50/90 パーセンタイル)、
          "safe" / "finalized" が最新から何秒遅れているか、送金 (21,000 gas) と交換 (16 万 gas と仮定) のドル建ての目安。
          OP Stack は GasPriceOracle.getL1FeeUpperBound、Arbitrum は NodeInterface.gasEstimateL1Component で L1 に書く分も見る。
          さらに、直近のブロックで実際に通った「交換を含む取引」(Uniswap V2 / V3 型の Swap イベントを出した取引) の
          レシートを最大 25 件読み、払った手数料 (L2 は L1 に書く分も込み) の中央値を出す。
  Solana  スロットの間隔、processed と finalized の差、直近の優先手数料、Raydium の SOL/USDC プールを触った取引が払った手数料
  Tron    ブロックの間隔、エネルギー・帯域の単価 (getchainparameters)
  Sui     チェックポイントの間隔、reference gas price、Cetus の交換が払った手数料 (公開の GraphQL。JSON-RPC は公開ノードで廃止済み)
  TON     マスターチェーンのブロックの間隔
  DefiLlama  チェーンごとのステーブルコインの量、DEX の出来高 (24 時間・7 日・30 日) と上位の DEX

ドル建ては coins.llama.fi の現在値を使う。交換のガス量 16 万は仮定 (Uniswap V3 型の 1 プールの交換の目安) で、実際は DEX と経路で変わる。
"""
import datetime, json, sys, time, urllib.request

UA = {"content-type": "application/json", "accept": "application/json", "user-agent": "research"}
SWAP_GAS = 160_000
XFER_GAS = 21_000

# 公開 RPC (どれも鍵なし)。coin は coins.llama.fi のキー。
EVM = {
    # Ethereum の公開 RPC はアドレス無しの eth_getLogs を断るので、Uniswap V3 の WETH/USDC (0.05%・0.3%) と WETH/USDT (0.05%・0.3%) に絞る
    "Ethereum": dict(rpc="https://ethereum-rpc.publicnode.com", coin="coingecko:ethereum", n=300,
                     pools=["0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640", "0x8ad599c3a0ff1de082011efddc58f1908eb6e6d8",
                            "0x11b815efb8f581194ae79006d24e0d814b7697f6", "0x4e68ccd3e89f51c3074ca5072bbac773960dfa36"]),
    "Arbitrum": dict(rpc="https://arb1.arbitrum.io/rpc", coin="coingecko:ethereum", n=2000, l1="arb"),
    # Base の公式の公開 RPC は続けて読むと 429 になるので、ログとレシートは別の公開 RPC で、WETH/USDC の 2 プール (Uniswap V3 0.05%・Aerodrome Slipstream) に絞る
    "Base": dict(rpc="https://mainnet.base.org", coin="coingecko:ethereum", n=2000, l1="op",
                 logs_rpc="https://base-rpc.publicnode.com",
                 pools=["0xd0b53d9277642d899df5c87a3966a349a798f224", "0xb2cc224c1c9fee385f8ad6a55b4d94e92359dc59"]),
    "OP Mainnet": dict(rpc="https://mainnet.optimism.io", coin="coingecko:ethereum", n=1000, l1="op"),
    "Unichain": dict(rpc="https://mainnet.unichain.org", coin="coingecko:ethereum", n=1000, l1="op"),
    # BNB Chain の公開 RPC は eth_getLogs を断る (limit exceeded) ので、ログだけ別の公開 RPC で、PancakeSwap V3 の WBNB/USDT 2 プールに絞る
    "BNB Chain": dict(rpc="https://bsc-dataseed.bnbchain.org", coin="coingecko:binancecoin", n=1000,
                      logs_rpc="https://bsc-rpc.publicnode.com",
                      pools=["0x172fcd41e0913e95784454622d1c3724f546f849", "0x36696169c63e42cd08ce11f5deebbcebae652050"]),
    "Avalanche C": dict(rpc="https://api.avax.network/ext/bc/C/rpc", coin="coingecko:avalanche-2", n=1000),
    "HyperEVM": dict(rpc="https://rpc.hyperliquid.xyz/evm", coin="coingecko:hyperliquid", n=1000),
    "Monad": dict(rpc="https://rpc.monad.xyz", coin="coingecko:monad", n=1000),
    "MegaETH": dict(rpc="https://mainnet.megaeth.com/rpc", coin="coingecko:ethereum", n=2000),
}
OTHER_COINS = ["coingecko:solana", "coingecko:tron", "coingecko:sui", "coingecko:the-open-network"]
LLAMA_CHAINS = {  # 表の名前 -> (stablecoinchains の名前, overview/dexs の名前)
    "Ethereum": ("Ethereum", "Ethereum"), "Arbitrum": ("Arbitrum", "Arbitrum"), "Base": ("Base", "Base"),
    "OP Mainnet": ("OP Mainnet", "OP Mainnet"), "Solana": ("Solana", "Solana"), "BNB Chain": ("BSC", "BSC"),
    "Avalanche C": ("Avalanche", "Avalanche"), "Hyperliquid": ("Hyperliquid L1", "Hyperliquid L1"),
    "Tron": ("Tron", "Tron"), "Sui": ("Sui", "Sui"), "Unichain": ("Unichain", "Unichain"),
    "MegaETH": ("MegaETH", "MegaETH"), "Monad": ("Monad", "Monad"), "TON": ("TON", "TON"),
}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def http(url, body=None, tries=4, timeout=40):
    err = None
    for i in range(tries):
        try:
            data = json.dumps(body).encode() if body is not None else None
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data, UA), timeout=timeout))
        except Exception as e:  # 公開 RPC は 429 や時間切れが普通に返る
            err = e
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{url}: {err}")


def rpc(url, method, params=None):
    res = http(url, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []})
    if "error" in res:
        raise RuntimeError(f"{method}: {res['error']}")
    return res["result"]


def rpc_batch(url, calls):
    """[(method, params), ...] を 1 回で送る。同じ瞬間の状態を比べたいとき用。失敗した項目は None。"""
    res = http(url, [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(calls)])
    by = {r["id"]: r.get("result") for r in res}
    return [by.get(i) for i in range(len(calls))]


SWAP_TOPICS = ["0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67",  # Uniswap V3 型
               "0x19b47279256b2a23a1665c810c8d55a1758940ee09377d4f8d26497a3577dc83",  # PancakeSwap V3
               "0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822"]  # Uniswap V2 型


def swap_receipts(u, num, p, addrs=None, want=25):
    """直近のブロックから Swap を含む取引を拾い、実際に払った手数料 (ドル) を並べる。
    公開 RPC はブロックの幅や件数を絞っているので、5 ブロックから始めて足りなければ広げる。"""
    seen, hi, span = [], num, 5
    for _ in range(14):  # 幅 5 → 20 → 80 ブロックと広げ、断られたら幅を戻して後ろへ進む
        lo = hi - span + 1
        f = {"fromBlock": hex(lo), "toBlock": hex(hi), "topics": [SWAP_TOPICS]}
        if addrs:
            f["address"] = addrs
        try:
            logs = rpc(u, "eth_getLogs", [f])
        except Exception:
            if span == 5:
                raise
            span = max(5, span // 4)
            continue
        seen = list(dict.fromkeys([x["transactionHash"] for x in reversed(logs)])) if not seen else \
            list(dict.fromkeys(seen + [x["transactionHash"] for x in reversed(logs)]))
        hi = lo - 1
        if len(seen) >= want:
            break
        span = min(span * 4, 80)
        time.sleep(0.2)
    lo = hi + 1
    rows = []
    for tx in seen[:want]:
        time.sleep(0.25)
        r = rpc(u, "eth_getTransactionReceipt", [tx])
        if not r or r.get("status") != "0x1":
            continue
        gas, price = h(r["gasUsed"]), h(r["effectiveGasPrice"])
        l1 = h(r["l1Fee"]) if r.get("l1Fee") else 0  # OP Stack は別建て。Arbitrum は gasUsed に含まれる
        rows.append(dict(gas=gas, gwei=price / 1e9, usd=(gas * price + l1) / 1e18 * p, l1_usd=l1 / 1e18 * p))
    if not rows:
        return {"n": 0, "blocks_scanned": num - lo}
    return {"n": len(rows), "blocks_scanned": num - lo, "only_these_pools": bool(addrs),
            "gas_used_p50": pct([x["gas"] for x in rows], .5),
            "gas_price_gwei_p50": pct([x["gwei"] for x in rows], .5),
            "fee_usd_p10_p50_p90": [pct([x["usd"] for x in rows], q) for q in (.1, .5, .9)],
            "l1_part_usd_p50": pct([x["l1_usd"] for x in rows], .5)}


def prices():
    keys = sorted({c["coin"] for c in EVM.values()} | set(OTHER_COINS))
    d = http("https://coins.llama.fi/prices/current/" + ",".join(keys))["coins"]
    return {k: v["price"] for k, v in d.items()}


def h(x):
    return int(x, 16)


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * q))] if xs else None


def evm_one(name, c, px):
    u = c["rpc"]
    out = {"rpc": u, "at": now()}
    try:  # 3 つを同じ瞬間に読む (別々に読むと、速いチェーンでは順番が入れ替わる)
        latest, safe, fin = rpc_batch(u, [("eth_getBlockByNumber", [t, False]) for t in ("latest", "safe", "finalized")])
    except Exception:
        latest, safe, fin = None, None, None
    if not latest:
        latest = rpc(u, "eth_getBlockByNumber", ["latest", False])
    num, ts = h(latest["number"]), h(latest["timestamp"])
    old = rpc(u, "eth_getBlockByNumber", [hex(num - c["n"]), False])
    out["block"] = num
    out["block_sec_avg"] = round((ts - h(old["timestamp"])) / c["n"], 4)
    out["blocks_sampled"] = c["n"]
    out["gas_used"], out["gas_limit"] = h(latest["gasUsed"]), h(latest["gasLimit"])
    out["tx_in_latest_block"] = len(latest["transactions"])
    base = h(latest["baseFeePerGas"]) if latest.get("baseFeePerGas") else None
    out["base_fee_gwei"] = base / 1e9 if base is not None else None
    out["eth_gasPrice_gwei"] = h(rpc(u, "eth_gasPrice")) / 1e9
    for tag, b in (("safe", safe), ("finalized", fin)):  # 最新のブロックから何秒遅れているか
        if b:
            out[tag + "_lag_sec"] = ts - h(b["timestamp"])
            out[tag + "_lag_blocks"] = num - h(b["number"])
        else:
            out[tag + "_lag_sec"] = "取れず"
    tips = {}
    try:  # 直近 100 ブロックの、ブロック内 10/50/90 パーセンタイルの優先手数料。その中央値を取る
        fh = rpc(u, "eth_feeHistory", [hex(100), "latest", [10, 50, 90]])
        rw = [r for r in fh.get("reward") or [] if r]
        for i, q in enumerate(("p10", "p50", "p90")):
            tips[q] = pct([h(r[i]) for r in rw], 0.5) / 1e9
        bf = [h(x) for x in fh["baseFeePerGas"]]
        out["base_fee_gwei_100blk_min_max"] = [min(bf) / 1e9, max(bf) / 1e9]
    except Exception as e:
        tips["error"] = str(e)[:80]
    out["priority_fee_gwei_median_of_100blk"] = tips
    p = px[c["coin"]]
    out["native_usd"] = p
    gp = (base if base is not None else h(rpc(u, "eth_gasPrice"))) / 1e9 + (tips.get("p50") or 0)
    out["assumed_gwei_base_plus_p50_tip"] = gp
    out["transfer_usd_l2_or_l1_exec"] = gp * 1e-9 * XFER_GAS * p
    out["swap_usd_exec_160k_gas"] = gp * 1e-9 * SWAP_GAS * p
    if c.get("l1") == "op":  # OP Stack: L1 に書く分の上限の見積もり (取引の大きさ 110 バイト=送金、500 バイト=交換と仮定)
        try:
            for label, size in (("transfer", 110), ("swap", 500)):
                r = rpc(u, "eth_call", [{"to": "0x420000000000000000000000000000000000000F",
                                          "data": "0xf1c7a58b" + hex(size)[2:].rjust(64, "0")}, "latest"])
                out[f"l1_fee_upper_usd_{label}"] = h(r) / 1e18 * p
        except Exception as e:
            out["l1_fee_upper_usd"] = f"取れず ({str(e)[:60]})"
    if c.get("l1") == "arb":  # Arbitrum: NodeInterface.gasEstimateL1Component(to, false, data)。L1 分を L2 の gas 量に直した値が返る
        try:
            for label, size in (("transfer", 0), ("swap", 400)):
                data = ("0x77d488a2" + "00" * 12 + "11" * 20 + "0" * 64 + hex(96)[2:].rjust(64, "0")
                        + hex(size)[2:].rjust(64, "0") + "ab" * size + "00" * ((32 - size % 32) % 32))
                r = rpc(u, "eth_call", [{"to": "0x00000000000000000000000000000000000000C8", "data": data}, "latest"])
                gas_l1 = h(r[:66])
                out[f"l1_gas_units_{label}"] = gas_l1
                out[f"l1_fee_usd_{label}"] = gas_l1 * (base or 0) / 1e18 * p
        except Exception as e:
            out["l1_fee_usd"] = f"取れず ({str(e)[:60]})"
    try:
        out["real_swap_txs"] = swap_receipts(c.get("logs_rpc", u), num - 2, p, c.get("pools"))
    except Exception as e:
        out["real_swap_txs"] = {"error": str(e)[:120]}
    return out


def solana(px):
    u = "https://api.mainnet-beta.solana.com"
    out = {"rpc": u, "at": now()}
    s = rpc(u, "getRecentPerformanceSamples", [60])
    slots, secs, txs = sum(x["numSlots"] for x in s), sum(x["samplePeriodSecs"] for x in s), sum(x["numTransactions"] for x in s)
    out["slot_sec_avg"] = round(secs / slots, 4)
    out["sample_minutes"] = round(secs / 60)
    out["tx_per_sec_incl_votes"] = round(txs / secs)
    lags = []
    for _ in range(5):  # 同じ瞬間の 3 つを 1 回で読む。5 回くり返す
        p_, c_, f_ = rpc_batch(u, [("getSlot", [{"commitment": k}]) for k in ("processed", "confirmed", "finalized")])
        lags.append((p_ - c_, p_ - f_))
        time.sleep(1)
    out["confirmed_lag_slots_5samples"] = [x[0] for x in lags]
    out["finalized_lag_slots_5samples"] = [x[1] for x in lags]
    out["finalized_lag_sec_est_max"] = round(max(x[1] for x in lags) * out["slot_sec_avg"], 2)
    fees = [x["prioritizationFee"] for x in rpc(u, "getRecentPrioritizationFees", [])]
    out["prio_fee_microlamports_per_cu_global_min_p50_p90_max"] = [min(fees), pct(fees, .5), pct(fees, .9), max(fees)]
    # Raydium の SOL/USDC プール (CLMM ではなく AMM v4) を書き込む取引の優先手数料 = 人気プールを触るときの下限の目安
    pool = "58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2"
    fees = [x["prioritizationFee"] for x in rpc(u, "getRecentPrioritizationFees", [[pool]])]
    out["prio_fee_microlamports_per_cu_raydium_sol_usdc_min_p50_p90_max"] = [min(fees), pct(fees, .5), pct(fees, .9), max(fees)]
    p = px["coingecko:solana"]
    out["native_usd"] = p
    out["base_fee_usd_per_signature"] = 5000 / 1e9 * p
    # そのプールを触った直近の取引が実際に払った手数料 (基本料 + 優先料。Jito などへのチップは入らない)
    rows, failed = [], 0
    try:
        sigs = rpc(u, "getSignaturesForAddress", [pool, {"limit": 40}])
        for x in sigs[:25]:
            time.sleep(0.4)
            try:
                t = rpc(u, "getTransaction", [x["signature"], {"maxSupportedTransactionVersion": 1, "encoding": "json"}])
            except Exception:
                t = None  # 新しい版の取引を公開 RPC が返さないことがある。飛ばす
            if not t:
                continue
            failed += 1 if t["meta"]["err"] else 0
            rows.append(t["meta"]["fee"])
        out["real_pool_txs"] = {"n": len(rows), "failed": failed,
                                "fee_lamports_p10_p50_p90": [pct(rows, q) for q in (.1, .5, .9)],
                                "fee_usd_p10_p50_p90": [pct(rows, q) / 1e9 * p for q in (.1, .5, .9)]}
    except Exception as e:
        out["real_pool_txs"] = {"error": str(e)[:120], "n": len(rows)}
    return out


def tron(px):
    u = "https://api.trongrid.io"
    out = {"api": u, "at": now()}
    params = {x["key"]: x.get("value") for x in http(u + "/wallet/getchainparameters")["chainParameter"]}
    for k in ("getEnergyFee", "getTransactionFee", "getCreateAccountFee", "getCreateNewAccountFeeInSystemContract",
              "getMaintenanceTimeInterval", "getTotalEnergyCurrentLimit", "getMemoFee"):
        out[k] = params.get(k)
    b = http(u + "/wallet/getnowblock", {})["block_header"]["raw_data"]
    o = http(u + "/wallet/getblockbynum", {"num": b["number"] - 1000})["block_header"]["raw_data"]
    out["block"] = b["number"]
    out["block_sec_avg"] = (b["timestamp"] - o["timestamp"]) / 1000 / 1000
    p = px["coingecko:tron"]
    out["native_usd"] = p
    sun_e, sun_b = out["getEnergyFee"], out["getTransactionFee"]
    out["trx_transfer_usd_if_no_free_bandwidth_270bytes"] = 270 * sun_b / 1e6 * p
    # USDT (TRC-20) の送金: エネルギー 約 65,000 (相手が USDT を持っている) / 約 130,000 (持っていない)、帯域 約 345 バイト。エネルギー量は仮定
    for label, e in (("usdt_transfer_65k_energy", 65_000), ("usdt_transfer_130k_energy", 130_000), ("swap_200k_energy_assumed", 200_000)):
        out[label + "_usd_if_burning_trx"] = (e * sun_e + 345 * sun_b) / 1e6 * p
    return out


def sui(px):
    u = "https://graphql.mainnet.sui.io/graphql"
    out = {"api": u, "at": now()}

    def gql(q):
        r = http(u, {"query": q})
        if r.get("errors"):
            raise RuntimeError(str(r["errors"])[:200])
        return r["data"]

    def ms(t):
        return datetime.datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp()

    d = gql("{ epoch { epochId referenceGasPrice } checkpoint { sequenceNumber timestamp networkTotalTransactions } }")
    a = d["checkpoint"]
    b = gql("{ checkpoint(sequenceNumber: %d) { timestamp networkTotalTransactions } }" % (a["sequenceNumber"] - 1000))["checkpoint"]
    dt = ms(a["timestamp"]) - ms(b["timestamp"])
    out["checkpoint"] = a["sequenceNumber"]
    out["checkpoint_sec_avg"] = round(dt / 1000, 4)
    out["tx_per_sec_over_1000_checkpoints"] = round((a["networkTotalTransactions"] - b["networkTotalTransactions"]) / dt, 1)
    g = int(d["epoch"]["referenceGasPrice"])
    p = px["coingecko:sui"]
    out["reference_gas_price_mist"] = g
    out["native_usd"] = p
    # 計算の料金は段階制で、いちばん小さい段が 1,000 単位。保管料 (storage fee) は別で、消すと大半が戻る
    out["min_computation_fee_usd_1000_units"] = 1000 * g / 1e9 * p
    # Cetus (CLMM) の pool::swap を呼んだ直近の取引が払った額 = 計算 + 保管 − 払い戻し
    try:
        fn = "0x1eabed72c53feb3805120a081dc15963c204dc8d091542592abaf7a35689b2fb::pool::swap"
        q = ('{ transactions(last: 25, filter:{function:"%s"}) { nodes { effects { gasEffects { gasSummary '
             '{ computationCost storageCost storageRebate } } } gasInput { gasPrice } } } }' % fn)
        net, gp = [], []
        for n in gql(q)["transactions"]["nodes"]:
            gs = n["effects"]["gasEffects"]["gasSummary"]
            net.append(int(gs["computationCost"]) + int(gs["storageCost"]) - int(gs["storageRebate"]))
            gp.append(int(n["gasInput"]["gasPrice"]))
        out["real_cetus_swaps"] = {"n": len(net), "gas_price_mist_p10_p50_p90": [pct(gp, q) for q in (.1, .5, .9)],
                                   "net_fee_usd_p10_p50_p90": [pct(net, q) / 1e9 * p for q in (.1, .5, .9)]}
    except Exception as e:
        out["real_cetus_swaps"] = {"error": str(e)[:160]}
    return out


def ton(px):
    u = "https://toncenter.com/api/v2"
    out = {"api": u, "at": now()}
    last = http(u + "/getMasterchainInfo")["result"]["last"]["seqno"]
    time.sleep(1.2)  # 鍵なしは 1 秒 1 回
    a = http(u + f"/getBlockHeader?workchain=-1&shard=-9223372036854775808&seqno={last}")["result"]["gen_utime"]
    time.sleep(1.2)
    b = http(u + f"/getBlockHeader?workchain=-1&shard=-9223372036854775808&seqno={last - 500}")["result"]["gen_utime"]
    out["masterchain_seqno"] = last
    out["masterchain_block_sec_avg"] = (a - b) / 500
    out["native_usd"] = px["coingecko:the-open-network"]
    return out


def hypercore():
    # HyperCore のブロックは公開の info API からは直接読めない。板の時刻が進んでいることだけ確かめる
    out = {"api": "https://api.hyperliquid.xyz/info", "at": now()}
    t = http("https://api.hyperliquid.xyz/info", {"type": "l2Book", "coin": "BTC"})["time"]
    out["l2book_time_lag_ms"] = int(time.time() * 1000) - t
    return out


def llama():
    out = {"at": now()}
    st = {x["name"]: x["totalCirculatingUSD"].get("peggedUSD", 0) for x in http("https://stablecoins.llama.fi/stablecoinchains")}
    out["stablecoins_total_usd"] = sum(st.values())
    q = "?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true"
    allv = http("https://api.llama.fi/overview/dexs" + q)
    out["dex_all_chains"] = {k: allv.get(k) for k in ("total24h", "total7d", "total30d")}
    for name, (sname, dname) in LLAMA_CHAINS.items():
        row = {"stablecoins_usd": st.get(sname)}
        try:
            d = http("https://api.llama.fi/overview/dexs/" + urllib.request.quote(dname) + q)
            row.update({k: d.get(k) for k in ("total24h", "total7d", "total30d")})
            top = sorted(d["protocols"], key=lambda x: -(x.get("total30d") or 0))[:5]
            row["top_dex_30d"] = [(x.get("displayName") or x["name"], round((x.get("total30d") or 0) / 1e6)) for x in top]
        except Exception as e:
            row["dex_error"] = str(e)[:80]
        out[name] = row
        time.sleep(0.3)
    return out


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    res = {"started": now()}
    px = prices()
    res["prices_usd"] = px
    if what in ("all", "evm"):
        for name, c in EVM.items():
            try:
                res[name] = evm_one(name, c, px)
            except Exception as e:
                res[name] = {"error": str(e)[:200], "rpc": c["rpc"]}
    if what in ("all", "other"):
        for name, fn in (("Solana", solana), ("Tron", tron), ("Sui", sui), ("TON", ton)):
            try:
                res[name] = fn(px)
            except Exception as e:
                res[name] = {"error": str(e)[:200]}
        try:
            res["HyperCore"] = hypercore()
        except Exception as e:
            res["HyperCore"] = {"error": str(e)[:200]}
    if what in ("all", "llama"):
        res["DefiLlama"] = llama()
    json.dump(res, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
