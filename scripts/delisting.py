"""Binance 上場廃止の告知後の値動き (Gate の現物 1 時間足、BTC 対比) と Gate perp の有無・資金調達率。
標準ライブラリだけ、鍵不要、読み取りだけ。python3 -I scripts/delisting.py > out.json
"""
import json, re, sys, time, urllib.request, statistics
from datetime import datetime, timezone

UA = {"User-Agent": "research"}

def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(5 * (i + 1)); continue
            if e.code in (400, 404):
                return None
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None

def announcements(since_ms):
    out = []
    for page in range(1, 30):
        d = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo={page}&pageSize=50")
        arts = d["data"]["catalogs"][0]["articles"] if d else []
        if not arts: break
        for a in arts:
            m = re.match(r"Binance Will Delist (.+?) on (\d{4}-\d{2}-\d{2})", a["title"])
            if m:
                syms = [s.strip() for s in re.split(r",| and ", m.group(1)) if s.strip()]
                out.append({"t": a["releaseDate"], "title": a["title"], "syms": syms, "delist": m.group(2)})
        if arts[-1]["releaseDate"] < since_ms: break
        time.sleep(0.5)
    return [a for a in out if a["t"] >= since_ms]

def gate_spot(pair, frm, to):
    d = get(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={pair}&interval=1h&from={frm}&to={to}")
    return {int(r[0]): float(r[2]) for r in d} if isinstance(d, list) else {}  # ts -> close

def price_at(c, ts):  # 最初の足の close (ts 以降)
    for k in sorted(c):
        if k >= ts: return c[k]
    return None

def main():
    now = time.time()
    anns = announcements(int((now - 730 * 86400) * 1000))
    rows = []
    for a in anns:
        t0 = a["t"] // 1000
        h0 = t0 - t0 % 3600 + 3600  # 告知直後の足の終わりの次 = 次の正時から始まる足
        dl = int(datetime.strptime(a["delist"], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()) + 3 * 3600  # 03:00 UTC が通例
        end = min(max(dl, h0 + 8 * 86400), h0 + 40 * 86400)
        btc = gate_spot("BTC_USDT", h0 - 3600, end)
        for s in a["syms"]:
            c = gate_spot(f"{s}_USDT", h0 - 3600, end); time.sleep(0.3)
            if not c: rows.append({"sym": s, "ann": t0, "gate": False}); continue
            # 告知の時点の価格 = 告知を含む足の close (告知直後に売れる一番早い値の近似)
            p0, b0 = price_at(c, h0 - 3600), price_at(btc, h0 - 3600)
            r = {"sym": s, "ann": t0, "delist": a["delist"], "gate": True}
            for name, dt in (("h1", 3600), ("d1", 86400), ("d7", 7 * 86400), ("dl", dl - (h0 - 3600))):
                ts = h0 - 3600 + dt
                p, b = price_at(c, ts), price_at(btc, ts)
                if p and p0 and b and b0 and ts <= max(c):
                    r[name] = (p / p0 - 1) - (b / b0 - 1)
            # Gate perp と資金調達率
            f = get(f"https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract={s}_USDT&from={h0-3600}&to={dl}&limit=1000")
            if isinstance(f, list) and f:
                r["perp"] = True
                r["fund_sum"] = sum(float(x["r"]) for x in f)
                r["fund_n"] = len(f)
            else:
                r["perp"] = False
            time.sleep(0.3)
            rows.append(r)
            print(json.dumps(r), file=sys.stderr)
    json.dump({"anns": anns, "rows": rows}, sys.stdout)

if __name__ == "__main__":
    main()
