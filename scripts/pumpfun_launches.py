"""pump.fun の 1 日の発行数と卒業 (PumpSwap への移行) の数を、Solana の公開 RPC で数える。

読み取りだけ・鍵なし・標準ライブラリだけ。
- 発行: pump の mint authority (PDA "mint-authority") が載った取引を数え、抜き取りで中身 (Create / CreateV2) を確かめる。
- 卒業: pump の withdraw authority (Global の withdraw_authority) が載った取引を数え、抜き取りで
  PumpSwap のプールを作った (CreatePool) ものの割合を掛ける。同じ曲線への空振りの Migrate も載るため。
卒業の割合は抜き取りなので幅がある (40 件なら ±15 ポイントほど)。
使い方: python3 -I pumpfun_launches.py [時間 (既定 24)] [抜き取り件数 (既定 40)]
"""
import json, urllib.request, time, sys, collections, random, base64, struct

URL = "https://api.mainnet-beta.solana.com"
MINT_AUTH = "TSLvdd1pWpHVjahSpsvCXUbgwsL3JAcvokwaKt1eokM"
WITHDRAW_AUTH = "39azUYFWPz3VHgKCf3VChUwbpURdCHRxjWVowf5jUJjg"
GLOBAL = "4wTV1YmiEkRvAtNtsSGPtUrqRYQMe5SKy2uB4Jjaxnjf"  # pump の Global (PDA "global")


def rpc(m, p):
    for i in range(10):
        try:
            r = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode(),
                                       {"Content-Type": "application/json"})
            j = json.load(urllib.request.urlopen(r, timeout=60))
            if "result" in j:
                return j["result"]
            print("  error", m, j.get("error"), file=sys.stderr)
        except Exception as e:
            print("  retry", m, e, file=sys.stderr)
        time.sleep(5 * (i + 1))
    raise SystemExit("rpc failed")


def sigs(addr, hours):
    cut = time.time() - hours * 3600
    out, before = [], None
    while True:
        p = {"limit": 1000}
        if before:
            p["before"] = before
        res = rpc("getSignaturesForAddress", [addr, p])
        if not res:
            break
        stop = False
        for s in res:
            if s.get("blockTime") and s["blockTime"] < cut:
                stop = True
                break
            out.append(s)
        if stop:
            break
        before = res[-1]["signature"]
        time.sleep(1)
    return out


def classify(sample):
    c = collections.Counter()
    for s in sample:
        tx = rpc("getTransaction", [s["signature"], {"maxSupportedTransactionVersion": 1, "encoding": "json"}])
        time.sleep(2)
        if not tx or not tx.get("meta"):
            c["取れず"] += 1
            continue
        ins = {l.split("Instruction: ")[1] for l in (tx["meta"]["logMessages"] or []) if "Instruction: " in l}
        if "CreatePool" in ins:
            c["CreatePool"] += 1
        elif ins & {"Create", "CreateV2"}:
            c["Create"] += 1
        elif ins & {"Migrate", "MigrateV2"}:
            c["Migrate のみ"] += 1
        else:
            c["その他:" + ",".join(sorted(ins))[:60]] += 1
    return c


def show_global():
    """Global の曲線の初期値・手数料 (bps)・block 0 の上乗せ (bps) を読む。"""
    d = base64.b64decode(rpc("getAccountInfo", [GLOBAL, {"encoding": "base64"}])["value"]["data"][0])
    vtok, vsol, rtok, supply, fee = struct.unpack_from("<QQQQQ", d, 8 + 1 + 32 + 32)
    tax = struct.unpack_from("<Q", d, 1096)[0] if len(d) >= 1104 else None
    print(f"Global: 仮想トークン {vtok/1e6:,.0f} / 仮想 SOL {vsol/1e9} / 曲線で売る量 {rtok/1e6:,.0f} / 総量 {supply/1e6:,.0f} / "
          f"手数料 {fee} bps / block0 {tax} bps")


def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 24
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    random.seed(0)
    now = time.time()
    print("取得", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now)), "直近", hours, "時間")
    show_global()
    for name, addr in (("発行 (mint authority)", MINT_AUTH), ("移行 (withdraw authority)", WITHDRAW_AUTH)):
        ss = sigs(addr, hours)
        ok = [s for s in ss if s["err"] is None]
        old = [s for s in ok if s.get("blockTime") and s["blockTime"] < now - 600]
        sample = random.sample(old, min(k, len(old)))
        c = classify(sample)
        print(f"{name}: 取引 {len(ss)} 件 (成功 {len(ok)})、抜き取り {len(sample)} 件の中身 {dict(c)}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
