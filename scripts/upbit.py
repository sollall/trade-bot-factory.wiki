"""Upbit のウォン市場に上場した日 (月足の最初の日で近似) の後、Binance 無期限で同じ銘柄がどう動いたか。BTC 対比。"""
import json, time, urllib.request, statistics as st, datetime as dt
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent":"research","accept":"application/json"}), timeout=20))
        except Exception as e: err=e; time.sleep(1+2*i)
    raise err
mk=[m["market"] for m in get("https://api.upbit.com/v1/market/all") if m["market"].startswith("KRW-")]
perps={s["baseAsset"]:s["symbol"] for s in get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"] if s["quoteAsset"]=="USDT" and s["contractType"]=="PERPETUAL"}
first={}
for m in mk:
    try:
        r=get(f"https://api.upbit.com/v1/candles/months?market={m}&count=200")
        first[m[4:]]=r[-1]["first_day_of_period"]
    except Exception as e: print("skip",m,e)
    time.sleep(0.12)
lst=sorted((d,c) for c,d in first.items() if d>="2025-01-01" and d<="2026-11-20")
print("Upbit KRW 市場数",len(mk),"2025-01 以降の新規上場",len(lst))
def kl(sym, start):
    r=get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1d&startTime={start}&limit=40")
    return {x[0]:(float(x[1]),float(x[2]),float(x[4])) for x in r}
out=[]
for d,c in lst:
    sym=perps.get(c) or perps.get("1000"+c)
    if not sym: continue
    t0=int(dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc).timestamp()*1000)
    try: a=kl(sym,t0-86400_000); b=kl("BTCUSDT",t0-86400_000)
    except Exception: continue
    if t0 not in a or t0-86400_000 not in a: continue   # 上場日より前から perp があった銘柄だけ
    rec={"coin":c,"d":d,"day0":a[t0][2]/a[t0][0]-1,"peak":a[t0][1]/a[t0][0]-1}
    for h in (1,3,7,14):
        t=t0+h*86400_000
        if t in a and t in b: rec[f"r{h}"]=(a[t][2]/a[t0][2])/(b[t][2]/b[t0][2])-1
    out.append(rec); time.sleep(0.1)
json.dump(out,open("upbit.json","w"))
print("perp が先にあった銘柄 n=",len(out))
def rep(name, rows):
    if len(rows)<5: print(name,"n=",len(rows)); return
    s=f"{name} n={len(rows)} 上場日の値動き 中央値 {st.median(r['day0'] for r in rows)*100:+.1f}%"
    for h in (1,3,7,14):
        xs=[r[f'r{h}'] for r in rows if f'r{h}' in r]
        if xs: s+=f" | +{h}日 (BTC対比) 平均 {st.mean(xs)*100:+.1f}% 中央値 {st.median(xs)*100:+.1f}% 下落率 {sum(x<0 for x in xs)/len(xs):.0%} t={st.mean(xs)/(st.pstdev(xs)/len(xs)**.5):+.1f}"
    print(s)
rep("全部", out)
rep("上場日に +10% 以上", [r for r in out if r["day0"]>0.10])
rep("上場日に +10% 未満", [r for r in out if r["day0"]<=0.10])
rep("2025 年", [r for r in out if r["d"]<"2026"]); rep("2026 年", [r for r in out if r["d"]>="2026"])
xs=sorted(r["r7"] for r in out if "r7" in r); print("+7日の分布: 最小 %.0f%% 10%%点 %.0f%% 90%%点 %.0f%% 最大 %.0f%%" % (xs[0]*100, xs[len(xs)//10]*100, xs[-len(xs)//10-1]*100, xs[-1]*100))
