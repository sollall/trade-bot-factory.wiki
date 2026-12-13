"""BTC・ETH が急落し、建玉も急減した (投げ売りの清算) あとに買うとどうなるか。Bybit の先物の 1 時間足と建玉 (2020-07〜)。
標準ライブラリだけ・鍵不要・読むだけ。  python3 -I oi_flush.py fetch oi.json BTCUSDT ETHUSDT  →  python3 -I oi_flush.py study oi.json"""
import sys
MODE = sys.argv.pop(1)
if MODE == "fetch":
    import json,sys,time,urllib.request,urllib.parse
    def get(url,**q):
        for i in range(6):
            try: return json.load(urllib.request.urlopen(urllib.request.Request(url+"?"+urllib.parse.urlencode(q),headers={"User-Agent":"research-script"}),timeout=40))
            except Exception as e: err=e; time.sleep(2+4*i)
        raise RuntimeError(err)
    H=3600000
    out={}
    for sym in sys.argv[2:]:
        oi={}; cur=""; n=0
        while True:
            q=dict(category="linear",symbol=sym,intervalTime="1h",limit=200)
            if cur: q["cursor"]=cur
            r=get("https://api.bybit.com/v5/market/open-interest",**q)["result"]
            for x in r["list"]: oi[int(x["timestamp"])]=float(x["openInterest"])
            cur=r.get("nextPageCursor"); n+=1
            if not cur or not r["list"] or n>330: break
            time.sleep(0.12)
        px={}; end=int(time.time()*1000); start=min(oi)
        while end>start:
            rows=get("https://api.bybit.com/v5/market/kline",category="linear",symbol=sym,interval=60,end=end,limit=1000).get("result",{}).get("list") or get("https://api.bybit.com/v5/market/kline",category="linear",symbol=sym,interval=60,end=end,limit=1000)["result"]["list"]
            if not rows: break
            for r in rows: px[int(r[0])]=[float(r[1]),float(r[2]),float(r[3]),float(r[4])]
            end=int(rows[-1][0])-1; time.sleep(0.12)
        out[sym]={"oi":sorted(oi.items()),"px":sorted(px.items())}
        print(sym,len(oi),time.strftime("%Y-%m-%d",time.gmtime(min(oi)/1000)),len(px),flush=True)
    json.dump(out,open(sys.argv[1],"w"))
else:
    import json,random,statistics as st,time,sys
    H=3600000
    D=json.load(open(sys.argv[1]))
    random.seed(1)
    for sym in D:
        oi=dict(D[sym]["oi"]); px={t:v for t,v in D[sym]["px"]}
        ts=sorted(set(oi)&set(px))
        print("\n#####",sym,time.strftime("%Y-%m-%d",time.gmtime(ts[0]/1000)),"->",time.strftime("%Y-%m-%d",time.gmtime(ts[-1]/1000)),len(ts))
        def fwd(t,h):
            a,b=t+H,t+H+h*H
            return (px[b][0]/px[a][0]-1)*100 if a in px and b in px else None
        yr=lambda t:time.gmtime(t/1000).tm_year
        base={h:[v for v in (fwd(t,h) for t in ts[::6]) if v is not None] for h in (24,72,168)}
        byyear={}
        for t in ts[::6]:
            v=fwd(t,168)
            if v is not None: byyear.setdefault(yr(t),[]).append(v)
        print("いつでも買う: +24h %+.2f  +72h %+.2f  +7d %+.2f"%tuple(st.mean(base[h]) for h in (24,72,168)))
        for w,p,o,mode in ((4,-4,-5,"both"),(4,-4,-8,"both"),(4,-6,-8,"both"),(24,-8,-10,"both"),(24,-8,-15,"both"),(4,-4,0,"priceonly"),(24,-8,0,"priceonly"),(4,-4,-5,"oi_up"),(24,0,-12,"oionly")):
            ev=[];last=-1e18
            for t in ts:
                if t-w*H not in px or t-w*H not in oi: continue
                r=(px[t][3]/px[t-w*H][3]-1)*100; do=(oi[t]/oi[t-w*H]-1)*100
                ok={"both":r<=p and do<=o,"priceonly":r<=p and do>-3,"oi_up":r<=p and do>=0,"oionly":do<=o and r>-3}[mode]
                if ok and t-last>=72*H:
                    last=t
                    f=[fwd(t,h) for h in (24,72,168)]
                    if None not in f: ev.append((t,f,r,do))
            if len(ev)<5: print("w=%dh price<=%d oi<=%d %s: n=%d"%(w,p,o,mode,len(ev))); continue
            f7=[e[1][2] for e in ev]
            # 同じ年の中のでたらめとの比較
            sims=[]
            for _ in range(2000): sims.append(st.mean(random.choice(byyear[yr(e[0])]) for e in ev))
            pct=sum(s<st.mean(f7) for s in sims)/len(sims)*100
            top3=sorted(f7)[:-3]
            ys={}
            for e in ev: ys.setdefault(yr(e[0]),[]).append(e[1][2])
            print("w=%dh 値<=%d%% 建玉<=%d%% [%s]: n=%d | +24h %+.2f (勝%d) | +72h %+.2f | +7d 平均 %+.2f 中央 %+.2f 勝 %d/%d 最悪 %+.1f | 上位3除く %+.2f | 同じ年のでたらめの %.0f%% の位置 | 年別 %s"%(w,p,o,mode,len(ev),st.mean(e[1][0] for e in ev),sum(e[1][0]>0 for e in ev),st.mean(e[1][1] for e in ev),st.mean(f7),st.median(f7),sum(v>0 for v in f7),len(f7),min(f7),st.mean(top3),pct," ".join("%d:%+.1f(%d)"%(y,st.mean(v),len(v)) for y,v in sorted(ys.items()))))
