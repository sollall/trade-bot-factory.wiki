import json,sys,time,urllib.request,os
A=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
def post(b):
    for i in range(5):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(rq,timeout=40)); time.sleep(1.2); return r
        except Exception as e:
            time.sleep(6*(i+1)); err=e
    print('fail',b,err,flush=True); return None
now=int(time.time()*1000)
for a in A:
    f=f'{out}/{a}.json'
    if os.path.exists(f): continue
    d={}
    # newest-first walk backwards using endTime
    F=[];end=now;seen=set()
    for _ in range(8):
        r=post({'type':'userFillsByTime','user':a,'startTime':0,'endTime':end}) or []
        # API returns oldest-first from startTime; detect
        new=[q for q in r if q['tid'] not in seen]
        for q in new: seen.add(q['tid'])
        F+=new
        if len(r)<2000 or not new: break
        d['order']='asc' if r[0]['time']<=r[-1]['time'] else 'desc'
        break
    # asc pagination from startTime
    if len(F)>=2000:
        st=max(q['time'] for q in F)+1
        for _ in range(10):
            r=post({'type':'userFillsByTime','user':a,'startTime':st,'endTime':now}) or []
            new=[q for q in r if q['tid'] not in seen]
            for q in new: seen.add(q['tid'])
            F+=new
            if len(r)<2000 or not new: break
            st=max(q['time'] for q in r)+1
    d['fills']=F
    d['open']=post({'type':'frontendOpenOrders','user':a})
    d['hist']=post({'type':'historicalOrders','user':a})
    d['funding']=post({'type':'userFunding','user':a,'startTime':now-30*86400000})
    d['spot']=post({'type':'spotClearinghouseState','user':a})
    d['ledger']=post({'type':'userNonFundingLedgerUpdates','user':a,'startTime':now-90*86400000})
    json.dump(d,open(f,'w')); print(a,len(F),len(d['hist'] or []),len(d['funding'] or []),flush=True)
