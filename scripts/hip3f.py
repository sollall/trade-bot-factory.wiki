import json, time, urllib.request, statistics as st, datetime as dt
def post(d):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(d).encode(), headers={"content-type":"application/json"}), timeout=25))
        except Exception as e: err=e; time.sleep(2+2*i)
    raise err
meta, ctx = post({"type":"metaAndAssetCtxs","dex":"xyz"})
uni=sorted([(u["name"], float(c["dayNtlVlm"])) for u,c in zip(meta["universe"],ctx) if not u.get("isDelisted")], key=lambda x:-x[1])[:30]
now=int(time.time()*1000); start=now-120*86400_000
print("銘柄        日数  全体年率  平日(月-金 14-21UTC)  時間外平日  週末   月別年率")
tot=[]
for name,v in uni:
    rows=[]; t=start
    while t<now:
        r=post({"type":"fundingHistory","coin":name,"startTime":t,"endTime":now})
        if not r: break
        rows+=r
        if len(r)<500: break
        t=r[-1]["time"]+1; time.sleep(0.15)
    if len(rows)<24*30: continue
    def cls(ts):
        d=dt.datetime.utcfromtimestamp(ts/1000)
        if d.weekday()>=5 or (d.weekday()==4 and d.hour>=21): return "we"
        return "rth" if 14<=d.hour<21 else "off"
    g={"rth":[],"off":[],"we":[]}; by={}
    for r in rows:
        f=float(r["fundingRate"]); g[cls(r["time"])].append(f); by.setdefault(dt.datetime.utcfromtimestamp(r["time"]/1000).strftime("%m"),[]).append(f)
    A=lambda xs: st.mean(xs)*24*36500 if xs else float("nan")
    allf=[float(r["fundingRate"]) for r in rows]
    tot.append((name,A(allf)))
    print(f"{name:12s} {len(rows)/24:4.0f} {A(allf):8.1f}% {A(g['rth']):8.1f}% {A(g['off']):8.1f}% {A(g['we']):8.1f}%   "+" ".join(f"{m}:{A(v):+.0f}" for m,v in sorted(by.items())))
print("全体年率の中央値 %.1f%%" % st.median(x for _,x in tot))
