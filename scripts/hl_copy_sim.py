import json,sys,time,urllib.request,os,collections,statistics as st
F=json.load(open(sys.argv[1])); KD=sys.argv[2]; os.makedirs(KD,exist_ok=True)
F=[q for q in F if not (q['coin'].startswith('@') or '/' in q['coin'])]
for q in F: q['n']=float(q['px'])*float(q['sz'])
tot=sum(q['n'] for q in F); vol=collections.Counter()
for q in F: vol[q['coin']]+=q['n']
SYM={'kPEPE':'1000PEPEUSDT','kBONK':'1000BONKUSDT','kSHIB':'1000SHIBUSDT'}
bad=set()
def kl(coin,day):
    if ':' in coin or coin in bad: return None
    f=f'{KD}/{coin}_{day}.json'
    if os.path.exists(f): return json.load(open(f))
    s=SYM.get(coin,coin+'USDT')
    try:
        r=json.load(urllib.request.urlopen(f'https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1m&startTime={day*86400000}&limit=1500',timeout=30)); time.sleep(0.25)
    except Exception as e:
        bad.add(coin); return None
    d={str(k[0]//60000):[float(k[1]),float(k[2]),float(k[3]),float(k[4])] for k in r}
    json.dump(d,open(f,'w')); return d
# basis per coin/day
by=collections.defaultdict(list)
for q in F: by[(q['coin'],q['time']//86400000)].append(q)
res=[]  # per fill: coin, time, signed sz, leader px, copy px by delay, covered
DEL=(1,5,30)
for (coin,day),L in sorted(by.items(),key=lambda z:z[0][1]):
    K=kl(coin,day) if vol[coin]/tot>0.002 else None
    basis=None
    if K:
        rs=[float(q['px'])/(sum(K[str(q['time']//60000)][1:])/3) for q in L if str(q['time']//60000) in K]
        basis=st.median(rs) if rs else None
    for q in L:
        m=q['time']//60000; sz=float(q['sz'])*(1 if q['side']=='B' else -1); px=float(q['px']); cp={}
        if K and basis:
            for d in DEL:
                k=K.get(str(m+d))
                if k: cp[d]=k[0]*basis
        res.append(dict(c=coin,t=q['time'],sz=sz,px=px,cp=cp,fee=float(q['fee']),sp=float(q['startPosition']),cpnl=float(q['closedPnl']),mk=not q['crossed']))
res.sort(key=lambda r:r['t'])
print('fills',len(res),'vol %.1fM'%(tot/1e6),'not on Binance:',sorted(bad))
cov=sum(abs(r['sz'])*r['px'] for r in res if 1 in r['cp'])/tot; print('covered by 1m data: %.0f%% of volume'%(100*cov))
# slippage stats: copier px vs leader px, signed (positive = copier worse)
for d in DEL:
    v=[(r['cp'][d]/r['px']-1)*(1 if r['sz']>0 else -1)*1e4 for r in res if d in r['cp']]; w=[abs(r['sz'])*r['px'] for r in res if d in r['cp']]
    for nm,flt in (('all',lambda r:True),('opening/adding',lambda r:r['sp']*r['sz']>=0),('closing',lambda r:r['sp']*r['sz']<0)):
        vv=[(x,y) for x,y,r in zip(v,w,[r for r in res if d in r['cp']]) if flt(r)]
        print(f' delay {d}m {nm}: copier worse by vol-weighted {sum(x*y for x,y in vv)/sum(y for _,y in vv):.1f}bp, median {st.median(x for x,_ in vv):.1f}bp')
def sim(d,fee_bp,slip_bp,unc_bp,only_cov=False):
    cash=collections.defaultdict(float);pos={};last={};lead=collections.defaultdict(float);mon=collections.defaultdict(lambda:[0,0]);v=0
    for r in res:
        cv=d in r['cp']
        if only_cov and not cv: continue
        c=r['c']; s=1 if r['sz']>0 else -1
        p=(r['cp'][d]*(1+s*slip_bp/1e4)) if cv else r['px']*(1+s*unc_bp/1e4)
        if c not in pos:
            pos[c]=r['sp']; cash[c]-=r['sp']*r['px']; lead[c]-=r['sp']*r['px']
        n=abs(r['sz'])*p
        k=time.strftime('%Y-%m',time.gmtime(r['t']/1000))
        # monthly: realized-ish via cash delta marked at leader px
        before_c=cash[c]+pos[c]*r['px']; before_l=lead[c]+pos[c]*r['px']
        cash[c]-=r['sz']*p+n*fee_bp/1e4; lead[c]-=r['sz']*r['px']+r['fee']; pos[c]+=r['sz']; last[c]=r['px']; v+=n
        mon[k][0]=sum(lead[x]+pos[x]*last[x] for x in pos) if False else mon[k][0]
        M[k]=(sum(cash[x]+pos[x]*last[x] for x in pos),sum(lead[x]+pos[x]*last[x] for x in pos))
    cp=sum(cash[x]+pos[x]*last[x] for x in pos); lp=sum(lead[x]+pos[x]*last[x] for x in pos)
    return cp,lp,v
print('leader closedPnl-fee sum (perps): %.0fk'%(sum(r['cpnl']-r['fee'] for r in res)/1e3))
for name,(d,fee,slip,unc,oc) in {'copy at leader px, taker fee 4.5bp (upper bound)':(0,4.5,0,0,False),'delay 1m, fee 4.5, spread 1bp; uncovered +5bp':(1,4.5,1,5,False),'delay 1m, fee 4.5, spread 3bp; uncovered +10bp':(1,4.5,3,10,False),'delay 5m, fee 4.5, spread 1bp; uncovered +5bp':(5,4.5,1,5,False),'delay 30m, fee 4.5, spread 1bp':(30,4.5,1,5,False),'delay 1m, covered coins only':(1,4.5,1,5,True)}.items():
    M={}
    if d==0:
        for r in res: r['cp'][0]=r['px']
    cp,lp,v=sim(d,fee,slip,unc,oc)
    print(f'{name}: copier {cp/1e3:.0f}k vs leader {lp/1e3:.0f}k  ({cp/lp:.0%})  copier {1e4*cp/v:.1f}bp of vol')
    if name.startswith('delay 1m, fee 4.5, spread 1bp'):
        prev=(0,0)
        for k in sorted(M):
            print('   ',k,'copier %6.0fk leader %6.0fk'%((M[k][0]-prev[0])/1e3,(M[k][1]-prev[1])/1e3)); prev=M[k]
