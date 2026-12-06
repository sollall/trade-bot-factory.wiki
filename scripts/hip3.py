"""HIP-3 (xyz) の週末: 金曜の米国引け(21:00UTC) → 日曜 22:00UTC の動きは、月曜の米国引けまでに続くか戻るか。資金調達率の水準も。"""
import json, time, urllib.request, statistics as st, datetime as dt
def post(d):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(d).encode(), headers={"content-type":"application/json"}), timeout=25))
        except Exception as e: err=e; time.sleep(2+2*i)
    raise err
meta, ctx = post({"type":"metaAndAssetCtxs","dex":"xyz"})
uni=[(u["name"], float(c["dayNtlVlm"]), float(c["funding"]), float(c["openInterest"])*float(c["markPx"])) for u,c in zip(meta["universe"],ctx) if not u.get("isDelisted")]
uni.sort(key=lambda x:-x[1])
print("xyz 銘柄数",len(uni)); print("出来高上位:", ", ".join(f"{n}({v/1e6:.0f}M, f={f*24*36500:+.0f}%/y)" for n,v,f,_ in uni[:25]))
fs=[f*24*36500 for n,v,f,_ in uni if v>1e6]
print("今の資金調達率 年率: 中央値 %.1f%%, 10-90%%点 %.1f〜%.1f, n=%d" % (st.median(fs), sorted(fs)[len(fs)//10], sorted(fs)[-len(fs)//10-1], len(fs)))
now=int(time.time()*1000)
allrows=[]
for name,v,_,_ in uni[:30]:
    c=post({"type":"candleSnapshot","req":{"coin":name,"interval":"1h","startTime":now-208*86400_000,"endTime":now}})
    px={x["t"]:(float(x["o"]),float(x["c"])) for x in c}
    if len(px)<1000: continue
    def at(d,h):  # その時刻の足の始値
        return px.get(int(dt.datetime(d.year,d.month,d.day,h,tzinfo=dt.timezone.utc).timestamp()*1000),(None,))[0]
    d0=dt.datetime.utcfromtimestamp(min(px)/1000).date()
    d=d0
    while d<dt.date.today():
        if d.weekday()==4:
            fri=at(d,21); sun=at(d+dt.timedelta(2),22); mon_open=at(d+dt.timedelta(3),14); mon=at(d+dt.timedelta(3),21)
            if all((fri,sun,mon_open,mon)):
                allrows.append((name,d.isoformat(),sun/fri-1,mon_open/sun-1,mon/sun-1))
        d+=dt.timedelta(1)
    time.sleep(0.2)
json.dump(allrows,open("hip3.json","w"))
print("銘柄×週末 n=",len(allrows))
w=[r[2] for r in allrows]; a=[r[3] for r in allrows]; b=[r[4] for r in allrows]
print("週末の動き |平均| %.2f%%  corr(週末, 日曜夜→月曜14UTC) %.3f  corr(週末, 日曜夜→月曜引け) %.3f" % (st.mean(abs(x) for x in w)*100, st.correlation(w,a), st.correlation(w,b)))
for th in (0.005,0.01,0.02):
    big=[r for r in allrows if abs(r[2])>th]
    if len(big)<5: continue
    # 逆張り: 週末に上げたら売り
    pnl=[-(1 if r[2]>0 else -1)*r[4] for r in big]; pnl2=[-(1 if r[2]>0 else -1)*r[3] for r in big]
    wk={}
    for r,p in zip(big,pnl): wk.setdefault(r[1],[]).append(p)
    wkm=[st.mean(v) for v in wk.values()]
    print(f" 週末の動き>{th:.1%}: n={len(big)} 週数={len(wk)} 逆張り 平均 {st.mean(pnl)*100:+.2f}% (月曜引けまで) / {st.mean(pnl2)*100:+.2f}% (月曜14UTCまで) 勝率 {sum(p>0 for p in pnl)/len(pnl):.0%}  週単位 t={st.mean(wkm)/(st.pstdev(wkm)/len(wkm)**.5):+.2f}")
