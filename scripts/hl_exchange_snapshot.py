"""Hyperliquid のページ用の読み取り (公開 API、鍵なし、標準ライブラリだけ)。

測るもの:
- 本体 (validator が運営する先物) の銘柄数、上場廃止の数、最大倍率の分布、建玉と 24 時間の出来高
- HIP-3 の場 (perpDexs) ごとの銘柄数・建玉・出来高・最大倍率・funding の設定 (倍率・金利・上限)
- 現物 (spotMetaAndAssetCtxs) のペア数と出来高
- 取得時点の funding の分布 (金利分ちょうど +0.00125%/h の割合、上限 0.5%/h に届いている数)
- --history N を付けると、本体の取引中の全銘柄について直近 N 日の fundingHistory を取り、
  金利分ちょうどの割合と上限に届いた回数を数える (重みがかさむので、ゆっくり取る)

python3 -I scripts/hl_exchange_snapshot.py
python3 -I scripts/hl_exchange_snapshot.py --history 30
"""
import collections
import datetime
import json
import statistics
import sys
import time
import urllib.request

URL = "https://api.hyperliquid.xyz/info"
PIN = 0.0000125  # 金利分 (8 時間 0.01% の 1/8)
CAP = 0.005      # 公式文書の上限 1 時間 0.5%


def post(body):
    err = None
    for i in range(6):
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 + 5 * i)
    raise err


def usd(x):
    return f"{x / 1e6:,.1f}M"


def dex_summary(dex):
    body = {"type": "metaAndAssetCtxs"}
    if dex:
        body["dex"] = dex
    meta, ctxs = post(body)
    live, rows = [], []
    delisted = 0
    for u, c in zip(meta["universe"], ctxs):
        if u.get("isDelisted"):
            delisted += 1
            continue
        oi = float(c["openInterest"]) * float(c["markPx"] or 0)
        rows.append((u["name"], u["maxLeverage"], oi, float(c["dayNtlVlm"]), float(c["funding"]),
                     u.get("onlyIsolated", False), u.get("growthMode"), u.get("deployerFeeScale")))
        live.append(u)
    return rows, delisted


def show(name, rows, delisted):
    oi = sum(r[2] for r in rows)
    vol = sum(r[3] for r in rows)
    lev = collections.Counter(r[1] for r in rows)
    iso = sum(1 for r in rows if r[5])
    growth = sum(1 for r in rows if r[6] == "enabled")
    print(f"[{name}] 取引中 {len(rows)} / 廃止 {delisted} / 分離のみ {iso} / growth mode {growth}"
          f" / 建玉 {usd(oi)} / 24h 出来高 {usd(vol)}")
    print("   最大倍率:", ", ".join(f"{k}x:{v}" for k, v in sorted(lev.items(), reverse=True)))
    top = sorted(rows, key=lambda r: -r[2])[:5]
    print("   建玉上位:", ", ".join(f"{r[0]} {usd(r[2])}" for r in top))
    fs = [r[4] for r in rows]
    if fs:
        pin = sum(1 for f in fs if abs(f - PIN) < 1e-12)
        capn = sum(1 for f in fs if abs(f) >= CAP * 0.999)
        print(f"   funding 今: 金利分ちょうど {pin}/{len(fs)}, 上限 0.5%/h に届く {capn},"
              f" 中央値 {statistics.median(fs) * 100:+.5f}%/h, 最大 {max(fs) * 100:+.4f}% 最小 {min(fs) * 100:+.4f}%")
    return oi, vol


def history(days):
    meta, _ = post({"type": "metaAndAssetCtxs"})
    coins = [u["name"] for u in meta["universe"] if not u.get("isDelisted")]
    end = int(time.time() * 1000)
    start = end - days * 86400_000
    total = pin = cap = 0
    per = []
    for coin in coins:
        t = start
        vals = []
        while True:
            rows = post({"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": end})
            if not rows:
                break
            vals += [float(r["fundingRate"]) for r in rows]
            if len(rows) < 500:
                break
            t = rows[-1]["time"] + 1
            time.sleep(1.5)
        time.sleep(1.5)
        if not vals:
            continue
        p = sum(1 for v in vals if abs(v - PIN) < 1e-12)
        c = sum(1 for v in vals if abs(v) >= CAP * 0.999)
        total += len(vals)
        pin += p
        cap += c
        per.append((coin, len(vals), p / len(vals), c, max(vals), min(vals), sum(vals) / len(vals)))
    print(f"\n[fundingHistory 直近 {days} 日] 銘柄 {len(per)} / 回数 {total}")
    print(f"   金利分ちょうどの割合 (全体) {pin / total * 100:.1f}%, 上限に届いた回 {cap}")
    shares = sorted(x[2] for x in per)
    print(f"   銘柄ごとの張り付き割合: 中央値 {statistics.median(shares) * 100:.1f}%,"
          f" 50% 以上の銘柄 {sum(1 for s in shares if s >= 0.5)}, 10% 未満 {sum(1 for s in shares if s < 0.1)}")
    print("   最大の上位:", ", ".join(f"{x[0]} {x[4] * 100:+.3f}%" for x in sorted(per, key=lambda x: -x[4])[:8]))
    print("   最小の下位:", ", ".join(f"{x[0]} {x[5] * 100:+.3f}%" for x in sorted(per, key=lambda x: x[5])[:8]))
    for coin in ("BTC", "ETH", "SOL", "HYPE"):
        for x in per:
            if x[0] == coin:
                print(f"   {coin}: 張り付き {x[2] * 100:.1f}%, 平均 {x[6] * 100:+.5f}%/h (年率 {x[6] * 24 * 365 * 100:+.1f}%)")


def main():
    print("取得:", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    dexs = post({"type": "perpDexs"})
    rows, dl = dex_summary(None)
    oi0, vol0 = show("本体", rows, dl)
    tot_oi = tot_vol = 0
    for d in dexs[1:]:
        r, dl = dex_summary(d["name"])
        oi, vol = show(f"{d['name']} ({d['fullName']})", r, dl)
        tot_oi += oi
        tot_vol += vol
        mult = collections.Counter(v for _, v in d.get("assetToFundingMultiplier") or [])
        ir = collections.Counter(v for _, v in d.get("assetToFundingInterestRate") or [])
        clamp = collections.Counter(v for _, v in d.get("assetToFundingClamp") or [])
        caps = [float(v) for _, v in d.get("assetToStreamingOiCap") or []]
        print(f"   funding 設定: 倍率 {dict(mult)} 金利 {dict(ir)} clamp {dict(clamp)}"
              f" / 建玉の上限 (streaming OI cap) {usd(min(caps)) if caps else '-'}〜{usd(max(caps)) if caps else '-'}")
        time.sleep(1)
    print(f"\nHIP-3 合計: 場 {len(dexs) - 1} / 建玉 {usd(tot_oi)} (本体の {tot_oi / oi0 * 100:.1f}%)"
          f" / 24h 出来高 {usd(tot_vol)} (本体の {tot_vol / vol0 * 100:.1f}%)")
    smeta, sctx = post({"type": "spotMetaAndAssetCtxs"})
    # 応答の ctx の並びは universe の並びと一致しないことがある。ctx の "coin" (= ペアの name) で突き合わせる
    vol_by = {c["coin"]: float(c["dayNtlVlm"]) for c in sctx}
    tok = {t["index"]: t["name"] for t in smeta["tokens"]}
    named = sorted((("/".join(tok.get(i, "?") for i in p["tokens"]), vol_by.get(p["name"], 0.0))
                    for p in smeta["universe"]), key=lambda x: -x[1])
    print(f"\n現物: ペア {len(smeta['universe'])} / トークン {len(smeta['tokens'])} / 24h 出来高 {usd(sum(x[1] for x in named))}"
          f" / 出来高 10 万ドル以上のペア {sum(1 for x in named if x[1] >= 1e5)}")
    print("   上位:", ", ".join(f"{n} {usd(v)}" for n, v in named[:6]))
    if "--history" in sys.argv:
        history(int(sys.argv[sys.argv.index("--history") + 1]))


if __name__ == "__main__":
    main()
