"""預かり額 (TVL) の少ない報酬付きプールを DefiLlama の公開 yields API から拾い、
「報酬 ÷ 残高」を 1 万ドル入れたときの薄まりこみで並べる。
- 候補: TVL 5 万〜200 万ドル、apyReward >= 20%、rewardTokens あり、outlier でない
- 上位 N 件 (既定 20、薄まり後の報酬 APY 順) について
  * APY の履歴 (https://yields.llama.fi/chart/<pool>): 記録日数、報酬 APY が 10% を超えていた日の割合、
    直近 30 日・90 日の報酬 APY 中央値、TVL の 30 日前比
  * 自分が 1 万ドル入れたときの報酬 APY = apyReward * TVL / (TVL + 10000)  (報酬の総額が一定と仮定)
  * 報酬トークンの売りやすさ: DexScreener 公開 API の DEX 流動性 (最大プールの liquidity.usd) と 24h 出来高
  * プロトコル: DefiLlama /protocols の audits (監査数)、listedAt (掲載日)
使い方: python3 -I reward_pools.py [N] [outlier]
(2 つ目に outlier を付けると、DefiLlama が外れ値の印を付けたプールも入れる)
読み取りだけ、鍵不要。"""
import json, sys, time, statistics as st, urllib.request, urllib.error

UA = {"user-agent": "research"}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
WITH_OUT = "outlier" in sys.argv[2:]
MIN_TVL, MAX_TVL, MIN_RWD, ME = 50_000, 2_000_000, 20.0, 10_000
CHAIN_DS = {"Ethereum": "ethereum", "Arbitrum": "arbitrum", "Base": "base", "Optimism": "optimism", "BSC": "bsc",
            "Polygon": "polygon", "Avalanche": "avalanche", "Sonic": "sonic", "Solana": "solana", "Linea": "linea",
            "Scroll": "scroll", "Mantle": "mantle", "Blast": "blast", "Fantom": "fantom", "Sui": "sui", "Aptos": "aptos",
            "Hyperliquid L1": "hyperevm", "Berachain": "berachain", "Unichain": "unichain", "Katana": "katana",
            "zkSync Era": "zksync", "Mode": "mode", "Celo": "celo", "Gnosis": "gnosis", "Plasma": "plasma",
            "Flare": "flare", "Kava": "kava", "Cronos": "cronos", "Abstract": "abstract", "Ink": "ink", "Soneium": "soneium"}


def get(url):
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (i + 1))
        except Exception:
            time.sleep(3 * (i + 1))
    return None


def token_liq(chain, addr):
    """DexScreener: そのトークンが入っている DEX プールのうち最大の流動性 (USD) と、全プールの 24h 出来高合計。"""
    if not addr or addr.startswith("0x0000000000000000000000000000000000000000"):
        return None, None, "?"
    d = get("https://api.dexscreener.com/latest/dex/tokens/" + addr)
    time.sleep(0.4)
    ps = [p for p in (d or {}).get("pairs") or [] if p.get("baseToken", {}).get("address", "").lower() == addr.lower()
          or p.get("quoteToken", {}).get("address", "").lower() == addr.lower()]
    if not ps:
        return 0.0, 0.0, "?"
    best = max(ps, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)
    sym = best["baseToken"]["symbol"] if best["baseToken"]["address"].lower() == addr.lower() else best["quoteToken"]["symbol"]
    return max((p.get("liquidity") or {}).get("usd") or 0 for p in ps), sum((p.get("volume") or {}).get("h24") or 0 for p in ps), sym


LL = {"Avalanche": "avax", "Hyperliquid L1": "hyperliquid", "Robinhood Chain": "robinhood", "Echelon Initia": "echelon_initia",
      "zkSync Era": "era", "Polygon": "polygon", "BSC": "bsc"}


def px_chg(chain, addr):
    """DefiLlama coins: 報酬トークンの 30 日前比 (%)。チェーン名の対応が取れないものは None。"""
    key = "%s:%s" % (LL.get(chain, chain.lower()), addr)
    d = get("https://coins.llama.fi/percentage/%s?period=30d" % urllib.request.quote(key, safe=":"))
    return ((d or {}).get("coins") or {}).get(key)


def main():
    t0 = time.strftime("%Y-%m-%d %H:%M %Z")
    pools = get("https://yields.llama.fi/pools")["data"]
    protos = {p.get("slug"): p for p in get("https://api.llama.fi/protocols") or []}
    cand = [p for p in pools if MIN_TVL <= (p.get("tvlUsd") or 0) <= MAX_TVL and (p.get("apyReward") or 0) >= MIN_RWD
            and p.get("rewardTokens") and (WITH_OUT or not p.get("outlier"))]
    print("取得 %s  全 %d プール, 候補 %d (TVL %d〜%d ドル, 報酬 APY >= %.0f%%)" % (t0, len(pools), len(cand), MIN_TVL, MAX_TVL, MIN_RWD))
    for p in cand:
        p["mine"] = p["apyReward"] * p["tvlUsd"] / (p["tvlUsd"] + ME)
    # 報酬 APY の分布 (候補全体)
    print("候補の報酬 APY 中央値 %.0f%%, 1 万ドル入れた後の中央値 %.0f%%" % (st.median(p["apyReward"] for p in cand), st.median(p["mine"] for p in cand)))
    by_chain = {}
    for p in cand:
        by_chain[p["chain"]] = by_chain.get(p["chain"], 0) + 1
    print("チェーン別:", ", ".join("%s %d" % kv for kv in sorted(by_chain.items(), key=lambda kv: -kv[1])[:12]))
    # 1 プロトコルが上位を独占しないよう、プロトコルごとに 2 件まで
    cand.sort(key=lambda p: -p["mine"])
    top, seen = [], {}
    for p in cand:
        if seen.get(p["project"], 0) >= 2:
            continue
        seen[p["project"]] = seen.get(p["project"], 0) + 1
        top.append(p)
        if len(top) >= N:
            break
    rows = []
    for p in top:
        ch = get("https://yields.llama.fi/chart/" + p["pool"])
        time.sleep(0.5)
        h = [r for r in (ch or {}).get("data") or []]
        rw = [r.get("apyReward") or 0 for r in h]
        days = len(h)
        frac10 = sum(1 for x in rw if x > 10) / days if days else 0
        m30 = st.median(rw[-30:]) if rw else 0
        m90 = st.median(rw[-90:]) if rw else 0
        tvl30 = h[-31]["tvlUsd"] if days > 31 else None
        first = h[0]["timestamp"][:10] if h else "?"
        tok = p["rewardTokens"][0]
        liq, vol, sym = token_liq(p["chain"], tok)
        pc = px_chg(p["chain"], tok)
        pr = protos.get(p["project"]) or {}
        aud = pr.get("audits")
        listed = time.strftime("%Y-%m", time.gmtime(pr["listedAt"])) if pr.get("listedAt") else "?"
        rows.append(dict(chain=p["chain"], project=p["project"], symbol=p["symbol"][:22] + (" *" if p.get("outlier") else ""), tvl=p["tvlUsd"], base=p.get("apyBase") or 0,
                         rwd=p["apyReward"], mine=p["mine"], days=days, first=first, frac10=frac10, m30=m30, m90=m90,
                         tvlchg=(p["tvlUsd"] / tvl30 - 1) if tvl30 else None, rtok=sym, ntok=len(p["rewardTokens"]),
                         liq=liq, vol=vol, aud=aud, listed=listed, pool=p["pool"],
                         earn=ME * p["mine"] / 100 / 365 * 30, pc=pc,
                         emit=p["apyReward"] / 100 * p["tvlUsd"] / 365))
    print()
    print("| チェーン | プロトコル | プール | TVL 万ドル | 報酬 APY | 1万ドル後 | 30日分の報酬 (ドル) | 記録日数 (開始) | 報酬>10% の日 | 報酬 中央値 30日/90日 | TVL 30日前比 | 報酬トークン | 報酬トークン 30日騰落 | プール全体の報酬 ドル/日 | 最大DEX流動性 万ドル | 24h出来高 万ドル | 監査 | 掲載 |")
    print("|" + "---|" * 18)
    f = lambda x: "?" if x is None else "%.1f" % (x / 1e4)
    for r in rows:
        print("| %s | %s | %s | %.0f | %.0f%% | %.0f%% | %.0f | %d (%s) | %.0f%% | %.0f%% / %.0f%% | %s | %s%s | %s | %s | %s | %s | %s | %s |" % (
            r["chain"], r["project"], r["symbol"], r["tvl"] / 1e4, r["rwd"], r["mine"], r["earn"], r["days"], r["first"],
            100 * r["frac10"], r["m30"], r["m90"], "?" if r["tvlchg"] is None else "%+.0f%%" % (100 * r["tvlchg"]),
            r["rtok"], "" if r["ntok"] == 1 else " 他%d" % (r["ntok"] - 1),
            "?" if r["pc"] is None else "%+.0f%%" % r["pc"], "%.0f" % r["emit"], f(r["liq"]), f(r["vol"]),
            "?" if r["aud"] is None else r["aud"], r["listed"]))
    print()
    print("pool id:")
    for r in rows:
        print(" ", r["project"], r["symbol"], r["pool"])


if __name__ == "__main__":
    main()
