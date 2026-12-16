"""清算の履歴を公開 API (鍵なし・読み取りだけ) で数える。[[清算の比較]] 用。

標準ライブラリだけ。REST は直近 24 時間 (取れる範囲) の BTC の清算の件数、
WebSocket (Binance・Bybit) は決めた秒数だけ聞いて届いた件数を数える。

    python3 -I scripts/liquidation_compare.py [WS で聞く秒数 (既定 300)]
"""

import base64
import json
import os
import socket
import ssl
import struct
import sys
import time
import urllib.request

UA = {"User-Agent": "wiki-research/1.0"}
NOW = time.time()
DAY_AGO_MS = int((NOW - 86400) * 1000)


def get(url, data=None):
    body = json.dumps(data).encode() if data is not None else None
    headers = dict(UA)
    if body:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def okx():
    # 公開: GET /api/v5/public/liquidation-orders (state=filled)。1 回 100 件、after で遡る
    out, after = [], None
    for _ in range(300):
        url = ("https://www.okx.com/api/v5/public/liquidation-orders"
               "?instType=SWAP&instFamily=BTC-USDT&state=filled&limit=100")
        if after:
            url += f"&after={after}"
        d = get(url)["data"]
        rows = [y for x in d for y in x["details"]]
        if not rows:
            break
        out += rows
        oldest = min(int(y["ts"]) for y in rows)
        if oldest < DAY_AGO_MS:
            break
        after = oldest
        time.sleep(0.3)
    rows = [y for y in out if int(y["ts"]) >= DAY_AGO_MS]
    # 1 枚 = 0.01 BTC
    btc = sum(float(y["sz"]) for y in rows) * 0.01
    oldest = min((int(y["ts"]) for y in out), default=0)
    return {"件数_24h": len(rows), "BTC": round(btc, 2),
            "遡れた最古": time.strftime("%Y-%m-%d %H:%M", time.gmtime(oldest / 1000))}


def gate():
    # 公開: GET /futures/usdt/liq_orders。from/to (秒) で期間を指定、limit 最大 1000
    # from/to の幅は 1 時間までなので、1 時間ずつ 24 回
    d, per_hour = [], []
    for h in range(24):
        to = int(NOW) - h * 3600
        part = get("https://api.gateio.ws/api/v4/futures/usdt/liq_orders"
                   f"?contract=BTC_USDT&from={to - 3600}&to={to}&limit=1000")
        d += part
        per_hour.append(len(part))
        time.sleep(0.2)
    # 1 枚 = 0.0001 BTC (quanto_multiplier)
    btc = sum(abs(int(x["size"])) for x in d) * 0.0001
    return {"件数_24h": len(d), "BTC": round(btc, 2), "1 時間の最多 (1000 なら取りこぼし)": max(per_hour)}


def kraken():
    # 公開: GET /derivatives/api/v3/history。直近 100 件の約定に type (fill / liquidation など)
    d = get("https://futures.kraken.com/derivatives/api/v3/history?symbol=PF_XBTUSD")["history"]
    types = {}
    for x in d:
        types[x.get("type")] = types.get(x.get("type"), 0) + 1
    return {"直近の約定": len(d), "type の内訳": types,
            "範囲": f"{d[-1]['time'][:16]} 〜 {d[0]['time'][:16]}" if d else ""}


def deribit():
    # 公開: get_last_trades_by_instrument_and_time。清算の約定は liquidation 欄 (M / T / MT) が付く
    # 約定が多いので直近 6 時間だけ
    start = int((NOW - 6 * 3600) * 1000)
    end, liq, n, amt = int(NOW * 1000), 0, 0, 0.0
    for _ in range(1000):
        r = get("https://www.deribit.com/api/v2/public/get_last_trades_by_instrument_and_time"
                f"?instrument_name=BTC-PERPETUAL&start_timestamp={start}"
                f"&end_timestamp={end}&count=1000&sorting=desc")["result"]
        t = r["trades"]
        if not t:
            break
        n += len(t)
        for x in t:
            if x.get("liquidation"):
                liq += 1
                amt += x["amount"]
        end = t[-1]["timestamp"] - 1
        if not r.get("has_more"):
            break
        time.sleep(0.1)
    return {"約定_6h": n, "清算の約定": liq, "清算の金額 USD": amt,
            "遡れた最古": time.strftime("%Y-%m-%d %H:%M", time.gmtime(end / 1000))}


# --- 最小の WebSocket クライアント (読むだけ) ---
def ws_listen(host, path, subscribe, seconds, on_msg):
    ctx = ssl.create_default_context()
    s = ctx.wrap_socket(socket.create_connection((host, 443), timeout=10), server_hostname=host)
    key = base64.b64encode(os.urandom(16)).decode()
    s.send((f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n").encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        buf += s.recv(4096)
    buf = buf.split(b"\r\n\r\n", 1)[1]

    def send(text, opcode=1):
        p = text.encode() if isinstance(text, str) else text
        mask = os.urandom(4)
        hdr = bytes([0x80 | opcode])
        n = len(p)
        if n < 126:
            hdr += bytes([0x80 | n])
        elif n < 65536:
            hdr += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            hdr += bytes([0x80 | 127]) + struct.pack(">Q", n)
        s.send(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(p)))

    def need(k):
        nonlocal buf
        while len(buf) < k:
            c = s.recv(65536)
            if not c:
                raise ConnectionError
            buf += c

    if subscribe:
        send(json.dumps(subscribe))
    end = time.time() + seconds
    last_ping = time.time()
    s.settimeout(5)
    while time.time() < end:
        try:
            need(2)
            op, ln = buf[0] & 0x0F, buf[1] & 0x7F
            off = 2
            if ln == 126:
                need(4)
                ln, off = struct.unpack(">H", buf[2:4])[0], 4
            elif ln == 127:
                need(10)
                ln, off = struct.unpack(">Q", buf[2:10])[0], 10
            need(off + ln)
            payload, buf = buf[off:off + ln], buf[off + ln:]
            if op == 9:
                send(payload, opcode=10)
            elif op == 1:
                on_msg(json.loads(payload))
        except socket.timeout:
            pass
        if subscribe and time.time() - last_ping > 15:
            send(json.dumps({"op": "ping"}))
            last_ping = time.time()
    s.close()


def binance_ws(seconds):
    # 公開: !forceOrder@arr (全銘柄の清算。銘柄ごとに 1 秒に最新 1 件だけ流れる)
    # 2026-12-16 時点、旧い /ws/ の道はつながるが何も流れない。/market/ws/ を使う
    got = []
    ws_listen("fstream.binance.com", "/market/ws/!forceOrder@arr", None, seconds,
              lambda m: got.append(m["o"]["s"]) if m.get("e") == "forceOrder" else None)
    return {"秒": seconds, "全銘柄の件数": len(got), "BTCUSDT": got.count("BTCUSDT")}


def bybit_ws(seconds):
    # 公開: allLiquidation.{symbol} (v5 public linear)
    got = []

    def on(m):
        if str(m.get("topic", "")).startswith("allLiquidation"):
            got.extend(m.get("data", []))
    ws_listen("stream.bybit.com", "/v5/public/linear",
              {"op": "subscribe", "args": ["allLiquidation.BTCUSDT", "allLiquidation.ETHUSDT",
                                            "allLiquidation.SOLUSDT"]}, seconds, on)
    by = {}
    for x in got:
        by[x["s"]] = by.get(x["s"], 0) + 1
    return {"秒": seconds, "件数": len(got), "銘柄別": by}


def context():
    k = get("https://data-api.binance.vision/api/v3/ticker/24hr?symbol=BTCUSDT")
    return {"BTC": k["lastPrice"], "24h 騰落率 %": k["priceChangePercent"],
            "24h 高値": k["highPrice"], "24h 安値": k["lowPrice"]}


if __name__ == "__main__":
    secs = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    print("取得開始 (UTC):", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(NOW)))
    for name, f in [("相場", context), ("OKX BTC-USDT-SWAP", okx), ("Gate BTC_USDT", gate),
                    ("Kraken PF_XBTUSD", kraken), ("Deribit BTC-PERPETUAL", deribit),
                    ("Binance WS", lambda: binance_ws(secs)),
                    ("Bybit WS", lambda: bybit_ws(secs))]:
        try:
            print(name, json.dumps(f(), ensure_ascii=False))
        except Exception as e:  # 1 か所が落ちてもほかは続ける
            print(name, "失敗:", repr(e))
    print("取得終了 (UTC):", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
