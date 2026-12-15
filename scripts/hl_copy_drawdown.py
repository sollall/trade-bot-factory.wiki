import json,sys,time,urllib.request,collections
F=json.load(open(sys.argv[1])); F=[q for q in F if not (q['coin'].startswith('@') or '/' in q['coin'])]
vol=collections.Counter()
for q in F: vol[q['coin']]+=float(q['px'])*float(q['sz'])
SYM={'kPEPE':'1000PEPEUSDT','kBONK':'1000BONKUSDT','kSHIB':'1000SHIBUSDT'}
t0=F[0]['time']//3600000*3600000; t1=F[-1]['time']
H={}
for c in vol:
    if ':' in c: continue
    d={};s=t0
    try:
        while s<t1:
            r=json.load(urllib.request.urlopen(f'https://fapi.binance.com/fapi/v1/klines?symbol={SYM.get(c,c+"USDT")}&interval=1h&startTime={s}&limit=1500',timeout=30)); time.sleep(0.2)
            if not r: break
            for k in r: d[k[0]]=float(k[4])
            s=r[-1][0]+3600000
        H[c]=d
    except Exception as e: pass
pos={};cash=0;last={};i=0;eq=[];g=lambda t:time.strftime('%Y-%m-%d %H',time.gmtime(t/1000))
h=t0
while h<=t1+3600000:
    while i<len(F) and F[i]['time']<h+3600000:
        q=F[i];c=q['coin'];px=float(q['px']);sz=float(q['sz'])*(1 if q['side']=='B' else -1)
        if c not in pos: pos[c]=float(q['startPosition']); cash-=pos[c]*px
        cash-=sz*px+float(q['fee']); pos[c]+=sz; last[c]=px; i+=1
    for c in pos:
        if c in H and h in H[c]: last[c]=H[c][h]
    e=cash+sum(pos[c]*last[c] for c in pos); gross=sum(abs(pos[c]*last[c]) for c in pos); net=sum(pos[c]*last[c] for c in pos)
    eq.append((h,e,gross,net,max(pos,key=lambda c:abs(pos[c]*last[c])) if pos else '')); h+=3600000
pk=-1e18;dd=0;ddt=None;pkt=None
for h,e,gr,nt,tc in eq:
    if e>pk: pk=e;pkh=h
    if pk-e>dd: dd=pk-e;ddt=(pkh,h,gr,nt,tc)
print('final %.0fk'%(eq[-1][1]/1e3),'max drawdown %.0fk'%(dd/1e3),'peak',g(ddt[0]),'trough',g(ddt[1]),'gross at trough %.0fk net %.0fk top coin %s'%(ddt[2]/1e3,ddt[3]/1e3,ddt[4]))
gs=sorted(x[2] for x in eq); print('gross exposure: median %.0fk p90 %.0fk p99 %.0fk max %.0fk'%tuple(gs[int(len(gs)*p)]/1e3 for p in (.5,.9,.99,.9999)))
# list drawdowns > 50k episodes
pk=-1e18;inq=False
for h,e,gr,nt,tc in eq:
    if e>=pk:
        if inq and worst>50e3: print(' dd episode %s → trough %s → recovered %s  depth %.0fk  gross %.0fk top %s'%(g(st),g(wt),g(h),worst/1e3,wg/1e3,wc))
        pk=e;st=h;inq=False;worst=0
    else:
        inq=True
        if pk-e>worst: worst=pk-e;wt=h;wg=gr;wc=tc
if inq and worst>50e3: print(' dd episode %s → trough %s → not recovered  depth %.0fk gross %.0fk top %s'%(g(st),g(wt),worst/1e3,wg/1e3,wc))
p=dict(json.load(open(sys.argv[2]))['portfolio'])['allTime']['accountValueHistory']
print('account value history (perp+spot?) samples:',[(g(t)[:10],round(float(v)/1e3)) for t,v in p if t>t0][::6])
