import json,sys,time,urllib.request,os
rows=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
S=[x for x in rows if x['allTime_pnl']>1e6 and x['month_pnl']>0 and x['month_vlm']>0 and x['av']>1e5]
S.sort(key=lambda x:-x['allTime_pnl']); S=S[:400]
print(len(S),flush=True)
def post(b):
    for i in range(5):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            return json.load(urllib.request.urlopen(rq,timeout=30))
        except Exception as e:
            time.sleep(5*(i+1)); err=e
    print('fail',b,err,flush=True); return None
for i,x in enumerate(S):
    f=f"{out}/{x['a']}.json"
    if os.path.exists(f): continue
    d={}
    for t in ('portfolio','clearinghouseState','userFills'):
        d[t]=post({'type':t,'user':x['a']}); time.sleep(1.1)
    json.dump(d,open(f,'w'))
    if i%25==0: print(i,flush=True)
print('done')
