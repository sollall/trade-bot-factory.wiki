"""ETH・SOL・LINK の供給とチェーンのいま (2026-12-15 追記用)。公開 API、鍵なし、標準ライブラリだけ、読み取りだけ。

python3 -I scripts/chain_eth_sol_link.py > out.json

ETH:
- ultrasound.money の公開 API (`/api/v2/fees/...`): 総量の推移、burn の合計、発行と burn の年率、ビーコンの残高の合計、
  バリデータの利回り。
- Ethereum の公開 RPC (publicnode): `eth_feeHistory` で直近 1,024 ブロックの基本料 (base fee) と埋まり具合。
- ビーコンの公開 API (publicnode): 入金待ち (`pending_deposits`)、抜ける途中のバリデータ (`validators?status=active_exiting`)。
- DefiLlama: チェーンの TVL、ステーブルコインの残高、流動性ステーキングの大手の TVL。
SOL:
- Solana の公開 RPC: `getSupply`、`getInflationRate`、`getEpochInfo`、`getVoteAccounts`、`getRecentPerformanceSamples`、
  `getRecentPrioritizationFees`。
- DefiLlama: チェーンの手数料 (`/summary/fees/solana`) と burn (`dataType=dailyRevenue`)、Solana の流動性ステーキング。
LINK:
- Ethereum の公開 RPC: LINK のコントラクトの `totalSupply()`。
- DefiLlama: `chainlink-staking` の預け入れ、アンロックの記録 (`defillama-datasets.llama.fi/emissions/chainlink`)。
- CoinGecko: 流通量 (二次情報)。
"""
import datetime as dt
import json
import statistics
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "research", "Content-Type": "application/json"}
ETH_RPC = "https://ethereum-rpc.publicnode.com"
BEACON = "https://ethereum-beacon-api.publicnode.com"
SOL_RPC = "https://api.mainnet-beta.solana.com"
US = "https://ultrasound.money/api/v2/fees"
LINK = "0x514910771AF9Ca656af840dff83E8264EcF986CA"


def get(url, body=None, tries=4, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout) as r:
                return json.loads(r.read())
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
            time.sleep(3 + 3 * i)


def rpc(url, method, params=None):
    return get(url, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []})["result"]


def safe(fn):
    try:
        return fn()
    except Exception as e:
        return {"error": repr(e)[:200]}


def eth():
    o = {}
    o["burn_sums"] = {k: v["sum"]["eth"] for k, v in get(f"{US}/burn-sums").items()}
    o["gauge"] = {k: {"burn_yr": v["burn_rate_yearly"]["eth"], "issue_yr": v["issuance_rate_yearly"]["eth"],
                      "growth_yr": v["supply_growth_rate_yearly"]} for k, v in get(f"{US}/gauge-rates").items()}
    sot = get(f"{US}/supply-over-time")
    o["supply_now"] = sot["d1"][-1]
    o["supply_30d_ago"] = sot["d30"][0]
    sm = sot["since_merge"]
    o["supply_merge"] = sm[0]

    def at(day):
        return min(sm, key=lambda p: abs(dt.datetime.fromisoformat(p["timestamp"].replace("Z", "+00:00")).timestamp() - day))
    for d in ("2025-12-15", "2026-06-15", "2026-12-06"):
        o[f"supply_{d}"] = at(dt.datetime.fromisoformat(d + "T00:00:00+00:00").timestamp())
    o["supply_burn_start"] = sot["since_burn"][0]
    parts = get(f"{US}/eth-supply-parts")
    o["beacon_balances_eth"] = int(parts["beaconBalancesSum"]) / 1e9
    o["beacon_deposits_eth"] = int(parts["beaconDepositsSum"]) / 1e9
    o["validator_rewards"] = get(f"{US}/validator-rewards")
    o["base_fee_now_gwei"] = get(f"{US}/base-fee-per-gas")["wei"] / 1e9
    fh = rpc(ETH_RPC, "eth_feeHistory", ["0x400", "latest", [50]])
    bf = [int(x, 16) / 1e9 for x in fh["baseFeePerGas"]]
    blk = rpc(ETH_RPC, "eth_getBlockByNumber", ["latest", False])
    o["fee_history_1024"] = {"oldest_block": int(fh["oldestBlock"], 16), "base_fee_median_gwei": statistics.median(bf),
                             "base_fee_max_gwei": max(bf), "base_fee_min_gwei": min(bf),
                             "gas_used_ratio_mean": statistics.mean(fh["gasUsedRatio"]),
                             "prio_p50_median_gwei": statistics.median(int(r[0], 16) / 1e9 for r in fh["reward"]),
                             "gas_limit": int(blk["gasLimit"], 16), "block": int(blk["number"], 16),
                             "block_time": dt.datetime.utcfromtimestamp(int(blk["timestamp"], 16)).isoformat()}

    def queues():
        head_slot = int(get(f"{BEACON}/eth/v1/beacon/headers/head")["data"]["header"]["message"]["slot"])
        pd = get(f"{BEACON}/eth/v1/beacon/states/head/pending_deposits", timeout=180)["data"]
        ex = get(f"{BEACON}/eth/v1/beacon/states/head/validators?status=active_exiting", timeout=300)["data"]
        pw = get(f"{BEACON}/eth/v1/beacon/states/head/pending_partial_withdrawals", timeout=180)["data"]
        cur_epoch = head_slot // 32
        max_exit = max(int(v["validator"]["exit_epoch"]) for v in ex) if ex else cur_epoch
        # slot が 0 のものは新しい入金ではない (列の途中に混ざる)。いちばん古い 0 以外の slot で待ち日数を見る
        oldest = min((int(x["slot"]) for x in pd if int(x["slot"]) > 0), default=head_slot)
        return {"head_slot": head_slot, "pending_deposits_n": len(pd),
                "pending_deposits_eth": sum(int(x["amount"]) for x in pd) / 1e9,
                "oldest_pending_deposit_age_days": (head_slot - oldest) * 12 / 86400,
                "exiting_n": len(ex), "exiting_eth": sum(int(v["validator"]["effective_balance"]) for v in ex) / 1e9,
                "last_exit_epoch_in_days": (max_exit - cur_epoch) * 32 * 12 / 86400,
                "pending_partial_withdrawals_n": len(pw),
                "pending_partial_withdrawals_eth": sum(int(x["amount"]) for x in pw) / 1e9}
    o["beacon_queues"] = safe(queues)
    return o


def llama():
    o = {}
    chains = get("https://api.llama.fi/v2/chains")
    chains.sort(key=lambda c: -(c.get("tvl") or 0))
    o["chain_tvl_top"] = [(i + 1, c["name"], c["tvl"]) for i, c in enumerate(chains[:8])]
    st = get("https://stablecoins.llama.fi/stablecoinchains")
    st.sort(key=lambda c: -c["totalCirculatingUSD"].get("peggedUSD", 0))
    o["stables_top"] = [(i + 1, c["name"], c["totalCirculatingUSD"].get("peggedUSD", 0)) for i, c in enumerate(st[:8])]
    protos = {p["slug"]: p for p in get("https://api.llama.fi/protocols")}
    o["lst"] = {s: {"tvl": protos[s].get("tvl"), "chains": protos[s].get("chains")} for s in (
        "lido-liquid-staking", "binance-staked-eth", "ether.fi-stake", "coinbase-wrapped-staked-eth",
        "jito-liquid-staking", "sanctum-validator-lsts", "marinade-liquid-staking") if s in protos}
    for chain in ("solana", "ethereum"):
        f = get(f"https://api.llama.fi/summary/fees/{chain}?dataType=dailyFees")
        r = get(f"https://api.llama.fi/summary/fees/{chain}?dataType=dailyRevenue")
        o[f"fees_{chain}"] = {"fees": {k: f.get(k) for k in ("total24h", "total7d", "total30d")},
                              "revenue_burn": {k: r.get(k) for k in ("total24h", "total7d", "total30d")},
                              "fees_last_days": f.get("totalDataChart", [])[-3:], "methodology": r.get("methodology")}
    return o


def sol():
    o = {}
    s = rpc(SOL_RPC, "getSupply", [{"excludeNonCirculatingAccountsList": True}])["value"]
    o["supply"] = {k: s[k] / 1e9 for k in ("total", "circulating", "nonCirculating")}
    o["inflation"] = rpc(SOL_RPC, "getInflationRate")
    o["governor"] = rpc(SOL_RPC, "getInflationGovernor")
    o["epoch"] = rpc(SOL_RPC, "getEpochInfo")
    va = rpc(SOL_RPC, "getVoteAccounts")
    cur = [int(v["activatedStake"]) for v in va["current"]]
    dl = [int(v["activatedStake"]) for v in va["delinquent"]]
    tot = sum(cur) + sum(dl)
    acc, n33 = 0, 0
    for i, x in enumerate(sorted(cur + dl, reverse=True)):
        acc += x
        if acc > tot / 3:
            n33 = i + 1
            break
    o["stake"] = {"active_sol": tot / 1e9, "validators": len(cur), "delinquent": len(dl), "delinquent_sol": sum(dl) / 1e9,
                  "n_for_one_third": n33, "commission_median": statistics.median(v["commission"] for v in va["current"]),
                  "share_of_total": tot / 1e9 / o["supply"]["total"]}
    o["stake"]["gross_apr_est"] = o["inflation"]["validator"] / o["stake"]["share_of_total"]
    ps = rpc(SOL_RPC, "getRecentPerformanceSamples", [30])
    o["perf"] = {"tx_per_s": statistics.mean(p["numTransactions"] / p["samplePeriodSecs"] for p in ps),
                 "nonvote_per_s": statistics.mean(p["numNonVoteTransactions"] / p["samplePeriodSecs"] for p in ps),
                 "slot_ms": statistics.mean(p["samplePeriodSecs"] * 1000 / p["numSlots"] for p in ps), "samples": len(ps)}
    pf = [x["prioritizationFee"] for x in rpc(SOL_RPC, "getRecentPrioritizationFees")]
    o["prio_fees"] = {"n": len(pf), "median": statistics.median(pf) if pf else None, "max": max(pf) if pf else None}
    return o


def link():
    o = {}
    ts = rpc(ETH_RPC, "eth_call", [{"to": LINK, "data": "0x18160ddd"}, "latest"])
    o["total_supply_onchain"] = int(ts, 16) / 1e18
    p = get("https://api.llama.fi/protocol/chainlink-staking")
    o["staking_tokens"] = p["chainTvls"]["staking"]["tokens"][-1]
    o["staking_usd"] = p["chainTvls"]["staking"]["tvl"][-1]
    em = get("https://defillama-datasets.llama.fi/emissions/chainlink")
    o["emission_supply"] = em.get("supplyMetrics")
    o["emission_notes"] = em["metadata"].get("notes")
    o["unlock_events_since_2023"] = [(dt.datetime.utcfromtimestamp(e["timestamp"]).date().isoformat(),
                                      sum(a["amount"] for a in e["cliffAllocations"]))
                                     for e in em["metadata"]["unlockEvents"] if e["timestamp"] >= 1672531200]
    # 放出の日の前後の値動き (Binance 現物の日足終値、BTC との差)。前日終値 → 7 日後の終値、前 7 日の終値 → 前日終値
    def closes(sym):
        out, start = {}, 1672531200000 - 30 * 86400000
        while True:
            k = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={start}&limit=1000")
            out.update({dt.datetime.utcfromtimestamp(r[0] / 1000).date(): float(r[4]) for r in k})
            if len(k) < 1000:
                return out
            start = k[-1][0] + 86400000
    lc, bc = closes("LINKUSDT"), closes("BTCUSDT")
    ev = []
    for d, amt in o["unlock_events_since_2023"]:
        d0 = dt.date.fromisoformat(d)
        pre, before, after = d0 - dt.timedelta(days=8), d0 - dt.timedelta(days=1), d0 + dt.timedelta(days=7)
        if all(x in lc and x in bc for x in (pre, before, after)):
            ev.append({"date": d, "amount": amt,
                       "pre7_link": (lc[before] / lc[pre] - 1) * 100, "pre7_btc": (bc[before] / bc[pre] - 1) * 100,
                       "post7_link": (lc[after] / lc[before] - 1) * 100, "post7_btc": (bc[after] / bc[before] - 1) * 100})
    o["unlock_price_moves"] = ev
    cg = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=ethereum,solana,chainlink")
    o["coingecko"] = {c["id"]: {k: c[k] for k in ("current_price", "market_cap", "market_cap_rank", "circulating_supply",
                                                    "total_supply", "max_supply", "last_updated")} for c in cg}
    return o


def main():
    out = {"fetched_utc": dt.datetime.utcnow().isoformat(timespec="seconds")}
    out["eth"] = safe(eth)
    out["sol"] = safe(sol)
    out["link"] = safe(link)
    out["llama"] = safe(llama)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
