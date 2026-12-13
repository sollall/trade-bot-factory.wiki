"""原油の perp (Hyperliquid xyz:CL・Binance CLUSDT・OKX CL-USDT-SWAP) の 1 時間足の始値を比べる。乗り換えの前後に場どうしの差が開くか。
標準ライブラリだけ・鍵不要・読むだけ。  python3 -I oil_perp_spread.py  (カレントに oil.json を作る)"""
import json, sys, time, urllib.request
H=3600000
def hl(body):
    for i in range(5):
        try:
            r=urllib.request.Request("https://api.hyperliquid.xyz/info",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
            return json.load(urllib.request.urlopen(r,timeout=40))
        except Exception as e:
            err=e; time.sleep(2+3*i)
    raise RuntimeError(err)
def candles(coin, interval="1h", step=H, start=None):
    now=int(time.time()*1000); out={}
    end=now
    start = start or now-5000*step
    s=start
    while s<now:
        rows=hl({"type":"candleSnapshot","req":{"coin":coin,"interval":interval,"startTime":s,"endTime":min(now,s+4900*step)}})
        for r in rows: out[r["t"]]=[float(r["o"]),float(r["h"]),float(r["l"]),float(r["c"]),float(r["v"])]
        s+=4900*step; time.sleep(0.3)
    return sorted([k]+v for k,v in out.items())
import statistics as st, urllib.parse, os
def get(url,**q):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url+"?"+urllib.parse.urlencode(q),headers={"User-Agent":"research-script"}),timeout=40))
        except Exception as e: err=e; time.sleep(2+3*i)
    raise RuntimeError(err)
if not os.path.exists("oil.json"):
    now=int(time.time()*1000); s0=now-5000*H; D={}
    D["hl"]={r[0]:r[1] for r in candles("xyz:CL")}
    D["hlb"]={r[0]:r[1] for r in candles("xyz:BRENTOIL")}
    b={}; s=s0
    while s<now:
        rows=get("https://fapi.binance.com/fapi/v1/klines",symbol="CLUSDT",interval="1h",startTime=s,limit=1000)
        if not rows: break
        for r in rows: b[r[0]]=float(r[1])
        s=rows[-1][0]+H; time.sleep(0.3)
    D["bn"]=b
    o={}; after=""
    while True:
        q=dict(instId="CL-USDT-SWAP",bar="1H",limit=100)
        if after: q["after"]=after
        rows=get("https://www.okx.com/api/v5/market/history-candles",**q)["data"]
        if not rows: break
        for r in rows: o[int(r[0])]=float(r[1])
        after=rows[-1][0]
        if int(after)<s0: break
        time.sleep(0.15)
    D["okx"]=o
    f={}
    for name,coin in (("hl","xyz:CL"),):
        s=s0; rows=[]
        while True:
            r=hl({"type":"fundingHistory","coin":coin,"startTime":s}); rows+=[[x["time"],float(x["fundingRate"])] for x in r]
            if len(r)<500: break
            s=r[-1]["time"]+1; time.sleep(0.25)
        f[name]=rows
    rows=[];s=s0
    while True:
        r=get("https://fapi.binance.com/fapi/v1/fundingRate",symbol="CLUSDT",startTime=s,limit=1000); rows+=[[x["fundingTime"],float(x["fundingRate"])] for x in r]
        if len(r)<1000: break
        s=r[-1]["fundingTime"]+1
    f["bn"]=rows
    D["f"]=f
    json.dump(D,open("oil.json","w"))
D=json.load(open("oil.json"))
P={k:{int(t):v for t,v in D[k].items()} for k in ("hl","bn","okx","hlb")}
for k in P: print(k,len(P[k]),time.strftime("%Y-%m-%d",time.gmtime(min(P[k])/1000)) if P[k] else None)
day=lambda t:time.strftime("%Y-%m-%d",time.gmtime(t/1000))
for a,b in (("hl","bn"),("hl","okx"),("bn","okx")):
    ts=sorted(set(P[a])&set(P[b])); 
    if not ts: continue
    sp={t:(P[a][t]/P[b][t]-1)*100 for t in ts}
    v=list(sp.values()); av=sorted(abs(x) for x in v)
    print("\n== %s/%s -1 (%%): n=%d mean %+.3f med|.| %.3f p90 %.3f p99 %.3f max %.2f"%(a,b,len(v),st.mean(v),av[len(av)//2],av[int(.9*len(av))],av[int(.99*len(av))],av[-1]))
    byd={}
    for t in ts: byd.setdefault(day(t),[]).append(sp[t])
    big=[(d,st.median(x),max(x,key=abs)) for d,x in sorted(byd.items()) if abs(st.median(x))>0.25]
    print("日ごとの中央値が 0.25% 超の日:",len(big),"/",len(byd)); print("  "+" ".join("%s:%+.2f(%+.2f)"%(d[5:],m,mx) for d,m,mx in big))
for k,rows in D["f"].items():
    bym={}
    for t,r in rows: bym.setdefault(day(t)[:7],[]).append(r)
    print("funding",k," ".join("%s:%+.1f%%/月"%(m,sum(v)*100) for m,v in sorted(bym.items())))
