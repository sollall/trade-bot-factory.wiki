"""Extended の板 (WebSocket) の最良気配を記録する。websocket-client が要る。 python3 newdex_lag_ext_ws.py <出力.jsonl> <分>"""
import json, sys, threading, time
import websocket

COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "HYPE", "SUI", "ADA", "LINK", "ENA", "ZEC", "AAVE"]
out, stop, lock = open(sys.argv[1], "a"), time.time() + float(sys.argv[2]) * 60, threading.Lock()


def run(coin):
    url = f"wss://api.starknet.extended.exchange/stream.extended.exchange/v1/orderbooks/{coin}-USD?depth=1"
    while time.time() < stop:
        try:
            ws = websocket.create_connection(url, timeout=20, header=["User-Agent: research-script"])
            while time.time() < stop:
                m = json.loads(ws.recv())
                d = m.get("data") or {}
                b, a = d.get("b") or [], d.get("a") or []
                if b and a:
                    with lock:
                        out.write(json.dumps([round(time.time(), 3), "extended_ws", coin, float(b[0]["p"]), float(a[0]["p"])]) + "\n")
                        out.flush()
        except Exception as e:  # noqa: BLE001
            print(coin, repr(e)[:150], flush=True)
            time.sleep(5)


for c in COINS:
    threading.Thread(target=run, args=(c,), daemon=True).start()
while time.time() < stop:
    time.sleep(2)
