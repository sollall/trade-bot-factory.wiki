import json,sys,time,urllib.request
a='0xf97ad6704baec104d00b88e0c157e2b7b3a1ddd1'
def post(b):
    for i in range(5):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(rq,timeout=40)); time.sleep(1.2); return r
        except Exception as e: time.sleep(6*(i+1))
    return []
F={q['tid']:q for q in json.load(open(f'/tmp/hlw/s/{a}.json'))['fills']}
for q in json.load(open(f'/tmp/hlw/w/{a}.json'))['userFills']: F[q['tid']]=q
st=max(q['time'] for q in json.load(open(f'/tmp/hlw/s/{a}.json'))['fills'])+1; now=int(time.time()*1000)
for _ in range(40):
    r=post({'type':'userFillsByTime','user':a,'startTime':st,'endTime':now})
    n0=len(F)
    for q in r: F[q['tid']]=q
    print(len(r),len(F),flush=True)
    if len(r)<2000: break
    st=max(q['time'] for q in r)+1
F=sorted(F.values(),key=lambda q:(q['time'],q['tid']))
json.dump(F,open('/tmp/hlw/loco_fills.json','w'))
g=lambda t:time.strftime('%Y-%m-%d',time.gmtime(t/1000)); print(len(F),g(F[0]['time']),g(F[-1]['time']))
