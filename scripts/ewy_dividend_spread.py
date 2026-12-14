"""株・ETF の perp (既定は EWY = 韓国 ETF) を場どうしで比べる。配当落ちの前に、値段と資金調達率がどう動いたか。
Bybit・Binance・Hyperliquid (xyz) の 15 分足の終値、指数、資金調達率、上限。
標準ライブラリだけ・鍵不要・読むだけ。  python3 -I ewy_dividend_spread.py [日数=10] [銘柄=EWYUSDT]"""
import json, sys, time, urllib.parse, urllib.request
M15 = 900000
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
SYM = sys.argv[2] if len(sys.argv) > 2 else "EWYUSDT"
HLC = "xyz:" + SYM.replace("STOCKUSDT", "").replace("USDT", "")
NOW = int(time.time() * 1000)
START = NOW - DAYS * 86400000


def get(url, body=None, **q):
    err = None
    for i in range(5):
        try:
            u = url + ("?" + urllib.parse.urlencode(q) if q else "")
            data = json.dumps(body).encode() if body is not None else None
            h = {"User-Agent": "research-script", "Content-Type": "application/json"}
            return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=h), timeout=40))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 3 * i)
    raise RuntimeError(err)


def bybit_kline(path, sym=None):
    out, end = {}, NOW
    while end > START:
        rows = get("https://api.bybit.com/v5/market/" + path, category="linear", symbol=sym or SYM, interval="15", end=end, limit=1000)["result"]["list"]
        if not rows:
            break
        for r in rows:
            out[int(r[0])] = float(r[4])
        end = int(rows[-1][0]) - 1
        time.sleep(0.2)
    return out


def binance_kline(path, key, sym=None):
    out, s = {}, START
    while s < NOW:
        rows = get("https://fapi.binance.com/fapi/v1/" + path, **{key: sym or SYM, "interval": "15m", "startTime": s, "limit": 1000})
        if not rows:
            break
        for r in rows:
            out[int(r[0])] = float(r[4])
        s = int(rows[-1][0]) + M15
        time.sleep(0.2)
    return out


def hl_kline(coin=None):
    rows = get("https://api.hyperliquid.xyz/info", body={"type": "candleSnapshot", "req": {"coin": coin or HLC, "interval": "15m", "startTime": START, "endTime": NOW}})
    return {int(r["t"]): float(r["c"]) for r in rows}


def ts(t):
    return time.strftime("%m-%d %H:%M", time.gmtime(t / 1000))


by = bybit_kline("kline")
by_idx = bybit_kline("index-price-kline")
try:
    bn = binance_kline("klines", "symbol")
    bn_idx = binance_kline("indexPriceKlines", "pair")
except Exception as e:  # noqa: BLE001  Binance に無い銘柄は Bybit の値で埋めて、差を 0 と表示する
    bn, bn_idx = dict(by), dict(by_idx)
    print("Binance 取得できず (この銘柄は無い)", e)
try:
    hl = hl_kline()
except Exception as e:  # noqa: BLE001
    hl = {}
    print("HL 取得できず", e)

print("== 上限 (いまの値) ==")
i = get("https://api.bybit.com/v5/market/instruments-info", category="linear", symbol=SYM)["result"]["list"][0]
print("Bybit  上限", i["upperFundingRate"], "下限", i["lowerFundingRate"], "間隔(分)", i["fundingInterval"])
for x in get("https://fapi.binance.com/fapi/v1/fundingInfo"):
    if x["symbol"] == SYM:
        print("Binance 上限", x["adjustedFundingRateCap"], "下限", x["adjustedFundingRateFloor"], "間隔(時)", x["fundingIntervalHours"], "更新", ts(x["updateTime"]))

print("== 資金調達率 (1 回あたり %, UTC) ==")
fb = get("https://api.bybit.com/v5/market/funding/history", category="linear", symbol=SYM, startTime=START, endTime=NOW, limit=200)["result"]["list"]
try:
    fn = get("https://fapi.binance.com/fapi/v1/fundingRate", symbol=SYM, startTime=START, limit=200)
except Exception:  # noqa: BLE001
    fn = []
fbd = {int(r["fundingRateTimestamp"]) // 60000 * 60000: float(r["fundingRate"]) for r in fb}
fnd = {int(r["fundingTime"]) // 60000 * 60000: float(r["fundingRate"]) for r in fn}
fh = {}
try:
    for r in get("https://api.hyperliquid.xyz/info", body={"type": "fundingHistory", "coin": HLC, "startTime": START}):
        fh[int(r["time"]) // 3600000 * 3600000] = float(r["fundingRate"])
except Exception as e:  # noqa: BLE001
    print("HL funding 取得できず", e)
sb = sn = 0.0
for t in sorted(set(fbd) | set(fnd)):
    h8 = sum(v for k, v in fh.items() if t - 8 * 3600000 < k <= t)
    sb += fbd.get(t, 0)
    sn += fnd.get(t, 0)
    print(ts(t), "Bybit %+.4f" % (100 * fbd.get(t, float("nan"))), "Binance %+.4f" % (100 * fnd.get(t, float("nan"))), "HL(8h計) %+.4f" % (100 * h8))
print("期間の合計 %%: Bybit %+.3f  Binance %+.3f  HL %+.3f" % (100 * sb, 100 * sn, 100 * sum(fh.values())))

print("== 値段 (15 分足の終値。2 時間おき + 差が 0.5% 以上動いた足) ==")
print("時刻(UTC)   Bybit  Binance  HL     指数(Bybit) 指数(Binance) | Binance−Bybit bps  Bybit−指数 bps  Binance−指数 bps  HL−Bybit指数 bps")
prev = None
for t in sorted(set(by) & set(bn)):
    sp = (bn[t] / by[t] - 1) * 1e4
    jump = prev is not None and abs(sp - prev) >= 50
    if t % (8 * M15) == 0 or jump:
        bi, ni = by_idx.get(t), bn_idx.get(t)
        print(ts(t), "%7.2f %7.2f %7s %9s %9s | %+7.0f %+7s %+7s %+7s%s" % (
            by[t], bn[t], "%.2f" % hl[t] if t in hl else "-", "%.2f" % bi if bi else "-", "%.2f" % ni if ni else "-", sp,
            "%.0f" % ((by[t] / bi - 1) * 1e4) if bi else "-", "%.0f" % ((bn[t] / ni - 1) * 1e4) if ni else "-",
            "%.0f" % ((hl[t] / bi - 1) * 1e4) if (bi and t in hl) else "-", "  <- 急変" if jump else ""))
    prev = sp
