import json,sys,time,urllib.request,collections,statistics as st
a='0x1081e214bd6f0137234b92432d9b6033b88965b7'
def post(b):
    for i in range(4):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(rq,timeout=40)); time.sleep(0.6); return r
        except Exception as e: err=e; time.sleep(4*(i+1))
    return None
D=json.load(open('/tmp/hlw/mm_meta.json'))
dv=D['fees']['dailyUserVlm']; print('daily vlm days',len(dv),dv[0]['date'])
wk=collections.defaultdict(lambda:[0,0,0])
for x in dv:
    k=x['date'][:8]+('a' if int(x['date'][8:])<=15 else 'b'); wk[k][0]+=float(x['userCross']);wk[k][1]+=float(x['userAdd']);wk[k][2]+=float(x['exchange'])
print('half-month: taker M / maker M / exchange total B:',[(k,round(v[0]/1e6,1),round(v[1]/1e6,1),round(v[2]/1e9,1)) for k,v in sorted(wk.items())])
F={q['tid']:q for q in json.load(open(f'/tmp/hlw/s/{a}.json'))['fills']}
for q in json.load(open(f'/tmp/hlw/w/{a}.json'))['userFills']: F[q['tid']]=q
F=sorted(F.values(),key=lambda q:q['time'])
for q in F: q['n']=float(q['px'])*float(q['sz'])
tot=sum(q['n'] for q in F)
cc=collections.defaultdict(lambda:dict(n=0,mk=0,pnl=0,fee=0,k=0))
for q in F:
    c=cc[q['coin']];c['n']+=q['n'];c['mk']+=q['n']*(not q['crossed']);c['pnl']+=float(q['closedPnl']);c['fee']+=float(q['fee']);c['k']+=1
dexv=collections.Counter()
for k,v in cc.items(): dexv[k.split(':')[0]]+=v['n']
print('volume by dex',{k:f'{v/tot:.0%}' for k,v in dexv.most_common()},' taker share overall %.0f%%'%(100*(1-sum(c['mk'] for c in cc.values())/tot)))
top=sorted(cc.items(),key=lambda z:-z[1]['n'])[:10]
t0=F[0]['time'];t1=F[-1]['time']
print('\ncoin         myVol  share_of_mkt  maker  fee_bp  spread_bp  top5depth_k  markout(maker fills, bp, +=good) 1m / 10m / 60m   taker markout 10m   avg fill $')
for coin,c in top:
    cd=post({'type':'candleSnapshot','req':{'coin':coin,'interval':'1d','startTime':t0-86400000,'endTime':t1}}) or []
    mv=sum(float(x['v'])*float(x['c']) for x in cd if x['t']>=t0//86400000*86400000)
    bk=post({'type':'l2Book','coin':coin}); sp=dep=float('nan')
    if bk and bk['levels'][0] and bk['levels'][1]:
        b=bk['levels'][0];s=bk['levels'][1]; mid=(float(b[0]['px'])+float(s[0]['px']))/2; sp=1e4*(float(s[0]['px'])-float(b[0]['px']))/mid
        dep=sum(float(x['px'])*float(x['sz']) for x in b[:5]+s[:5])/2e3
    m1=post({'type':'candleSnapshot','req':{'coin':coin,'interval':'1m','startTime':t0,'endTime':t1+3600000}}) or []
    C={x['t']:float(x['c']) for x in m1}
    mo={1:[],10:[],60:[]};tk=[]
    for q in F:
        if q['coin']!=coin: continue
        m=q['time']//60000*60000; s=1 if q['side']=='B' else -1; px=float(q['px'])
        for d in mo:
            if m+d*60000 in C:
                v=(C[m+d*60000]/px-1)*s*1e4
                if not q['crossed']: mo[d].append((v,q['n']))
                elif d==10: tk.append((v,q['n']))
    w=lambda L: (sum(x*y for x,y in L)/sum(y for _,y in L)) if L else float('nan')
    print(f"{coin:12s} {c['n']/1e3:6.0f}k  {c['n']/2/mv if mv else float('nan'):6.1%}      {c['mk']/c['n']:.0%}   {1e4*c['fee']/c['n']:5.2f}   {sp:6.1f}    {dep:7.0f}      {w(mo[1]):6.1f} / {w(mo[10]):6.1f} / {w(mo[60]):6.1f}  (n={len(mo[1])})      {w(tk):6.1f}        {c['n']/c['k']:.0f}")
# open order placement relative to mid
print('\nopen orders: distance from mid (bp) per level and size')
for dx,oo in D.get('open',{}).items():
    byc=collections.defaultdict(list)
    for o in oo: byc[o['coin']].append(o)
    for coin,L in list(byc.items())[:3]:
        bk=post({'type':'l2Book','coin':coin}); b=bk['levels'][0];s=bk['levels'][1]
        if not b or not s: continue
        mid=(float(b[0]['px'])+float(s[0]['px']))/2
        print(' ',coin,'mkt spread %.1fbp'%(1e4*(float(s[0]['px'])-float(b[0]['px']))/mid),sorted((round(1e4*(float(o['limitPx'])/mid-1)),round(float(o['limitPx'])*float(o['sz']))) for o in L))
# net exposure by underlying
st_=D['state'];und=collections.defaultdict(float);LEV={'MUU':2,'NVDL':2,'SOXL':3,'SOXS':-3}
for dx,s in st_.items():
    for q in s['assetPositions']:
        p=q['position'];nm=p['coin'].split(':')[-1];v=float(p['positionValue'])*(1 if float(p['szi'])>0 else -1)
        und[nm]+=v
print('\nnet by ticker across dexes',{k:round(v/1e3,1) for k,v in sorted(und.items(),key=lambda z:-abs(z[1]))})
tv=sum(float(q['position']['positionValue']) for s in st_.values() for q in s['assetPositions']); print('gross %.0fk net %.0fk'%(tv/1e3,sum(und.values())/1e3))
