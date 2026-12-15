import json,sys,os,time,collections,statistics as st,urllib.request
S=sys.argv[1];W=sys.argv[2];CD=sys.argv[3];os.makedirs(CD,exist_ok=True)
M={m['a']:m for m in json.load(open(sys.argv[4]))}
def post(b):
    for i in range(4):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(rq,timeout=40)); time.sleep(1.0); return r
        except Exception as e: time.sleep(5*(i+1))
    return []
def candles(coin,t0,t1):
    f=f"{CD}/{coin.replace(':','_').replace('/','_')}_{t0//864e5:.0f}_{t1//864e5:.0f}.json"
    if os.path.exists(f): return json.load(open(f))
    iv=3600000; out={}
    s=t0-3*86400000
    while s<t1+2*86400000:
        r=post({'type':'candleSnapshot','req':{'coin':coin,'interval':'1h','startTime':int(s),'endTime':int(min(s+4900*iv,t1+2*86400000))}})
        if not r: break
        for c in r: out[c['t']]=float(c['o'])
        s=r[-1]['t']+iv
        if len(r)<100: break
    json.dump(out,open(f,'w')); return out
def med(v): return st.median(v) if v else float('nan')
def pct(v,p):
    v=sorted(v); return v[min(len(v)-1,int(p*len(v)))] if v else float('nan')
g=lambda t:time.strftime('%y-%m-%d',time.gmtime(t/1000))
for f in sorted(os.listdir(S)):
    a=f[:-5]; d=json.load(open(f'{S}/{f}')); m=M[a]
    F={q['tid']:q for q in d['fills']}
    for q in json.load(open(f'{W}/{f}'))['userFills']: F[q['tid']]=q
    F=sorted(F.values(),key=lambda q:(q['time'],q['tid']))
    for q in F: q['n']=float(q['px'])*float(q['sz']); q['pnl']=float(q['closedPnl']); q['f']=float(q['fee']) if q['feeToken'] in('USDC','USDH','USDT0','USDE') else float(q['fee'])*float(q['px'])
    tot=sum(q['n'] for q in F); days=len({q['time']//86400000 for q in F})
    print(f"\n===== {a} [{m['style']}] 通算 {m['all']/1e6:.1f}M 残高 {m['av']/1e6:.1f}M  {m['name'] or ''}")
    print(f" fills {len(F)} {g(F[0]['time'])}..{g(F[-1]['time'])} active_days {days} vol {tot/1e6:.1f}M  maker {sum(q['n'] for q in F if not q['crossed'])/tot:.2f}  fee {1e4*sum(q['f'] for q in F)/tot:.2f}bp  net {1e4*sum(q['pnl']-q['f'] for q in F)/tot:.1f}bp of vol  pnl_in_sample {sum(q['pnl']-q['f'] for q in F)/1e3:.0f}k")
    cc=collections.defaultdict(lambda:[0,0,0])
    for q in F: c=cc[q['coin']]; c[0]+=q['n']; c[1]+=q['pnl']-q['f']; c[2]+=1
    top=sorted(cc.items(),key=lambda z:-z[1][0])
    print(' coins',len(cc),' '.join(f"{k}:{v[0]/tot:.0%}/{v[1]/1e3:.0f}k" for k,v in top[:7]))
    dp=collections.Counter()
    for q in F:
        if q['pnl']: dp[q['dir']]+=q['pnl']
    print(' pnl by close dir',{k:round(v/1e3) for k,v in dp.most_common(5)})
    hrs=collections.Counter(time.gmtime(q['time']/1000).tm_hour for q in F); wd=collections.Counter(time.gmtime(q['time']/1000).tm_wday for q in F)
    print(' hours(UTC) share by 4h block',[round(sum(hrs[h] for h in range(b,b+4))/len(F),2) for b in range(0,24,4)],'weekend share',round((wd[5]+wd[6])/len(F),2))
    # round trips on perps
    T=[];cur={}
    for q in F:
        if q['coin'].startswith('@') or '/' in q['coin']: continue
        sp=float(q['startPosition']); sz=float(q['sz'])*(1 if q['side']=='B' else -1); k=q['coin']; px=float(q['px'])
        if abs(sp)<1e-12 or k not in cur:
            if abs(sp)>1e-12: continue
            cur[k]=dict(c=k,t0=q['time'],side=1 if sz>0 else -1,nf=0,pnl=0,maxn=0,adds=0,adds_against=0,cost=0,qty=0,in_mk=0,in_n=0,out_mk=0,out_n=0,px0=px,oids=set())
        t=cur[k]; t['nf']+=1; t['pnl']+=q['pnl']-q['f']; t['oids'].add(q['oid'])
        if sz*t['side']>0:
            if t['qty']>0:
                avg=t['cost']/t['qty']; t['adds']+=q['n']
                if (px-avg)*t['side']<0: t['adds_against']+=q['n']
            t['cost']+=px*abs(sz); t['qty']+=abs(sz); t['in_n']+=q['n']; t['in_mk']+=q['n']*(not q['crossed'])
        else:
            t['out_n']+=q['n']; t['out_mk']+=q['n']*(not q['crossed'])
        t['maxn']=max(t['maxn'],abs(sp+sz)*px)
        if abs(sp+sz)<1e-9*max(1,abs(sp)):
            t['t1']=q['time']; t['px1']=px; T.append(cur.pop(k))
        elif (sp+sz)*t['side']<0:  # flipped
            t['t1']=q['time']; t['px1']=px; T.append(cur.pop(k))
    if T:
        dur=[(t['t1']-t['t0'])/36e5 for t in T]; w=[t['pnl'] for t in T if t['pnl']>0]; l=[-t['pnl'] for t in T if t['pnl']<0]
        dw=[(t['t1']-t['t0'])/36e5 for t in T if t['pnl']>0]; dl=[(t['t1']-t['t0'])/36e5 for t in T if t['pnl']<0]
        mv=[1e4*(t['px1']/t['px0']-1)*t['side'] for t in T]
        an=sum(t['adds'] for t in T); 
        print(f" trips {len(T)} long {sum(t['side']>0 for t in T)/len(T):.0%}  dur_h med {med(dur):.2f} p90 {pct(dur,.9):.1f}  win {len(w)/len(T):.0%}  avgW {st.mean(w) if w else 0:.0f} avgL {st.mean(l) if l else 0:.0f} maxL {max(l) if l else 0:.0f}  dur win/loss med {med(dw):.2f}/{med(dl):.2f}")
        print(f"  size med {med([t['maxn'] for t in T])/1e3:.1f}k p90 {pct([t['maxn'] for t in T],.9)/1e3:.0f}k max {max(t['maxn'] for t in T)/1e3:.0f}k  fills/trip med {med([t['nf'] for t in T])}  orders/trip med {med([len(t['oids']) for t in T])}  adds_against {sum(t['adds_against'] for t in T)/an if an else 0:.0%} of adds  entry maker {sum(t['in_mk'] for t in T)/max(1,sum(t['in_n'] for t in T)):.0%} exit maker {sum(t['out_mk'] for t in T)/max(1,sum(t['out_n'] for t in T)):.0%}")
        print(f"  first-entry→exit move bp: med {med(mv):.0f} p10 {pct(mv,.1):.0f} p90 {pct(mv,.9):.0f}  pnl long {sum(t['pnl'] for t in T if t['side']>0)/1e3:.0f}k short {sum(t['pnl'] for t in T if t['side']<0)/1e3:.0f}k  top5 trips share of pnl {sum(sorted([t['pnl'] for t in T])[-5:])/max(1,sum(t['pnl'] for t in T)):.0%}")
        # concurrency
        ev=sorted([(t['t0'],1,t['side']) for t in T]+[(t['t1'],-1,t['side']) for t in T]); L=Sh=0;both=anyt=0;prev=ev[0][0];mx=0
        for tt,dlt,sd in ev:
            if L+Sh>0: anyt+=tt-prev
            if L>0 and Sh>0: both+=tt-prev
            prev=tt
            if sd>0: L+=dlt
            else: Sh+=dlt
            mx=max(mx,L+Sh)
        print(f"  time with long&short both open {both/max(1,anyt):.0%} of in-market time; max concurrent {mx}; in-market {anyt/max(1,(F[-1]['time']-F[0]['time'])):.0%} of span")
        # entry context via candles for top coins
        tc=collections.Counter(t['c'] for t in T).most_common(4); ctx=[]
        for c,_ in tc:
            tt=[t for t in T if t['c']==c]
            C=candles(c,min(t['t0'] for t in tt),max(t['t0'] for t in tt))
            C={int(k):v for k,v in C.items()}
            for t in tt:
                h=t['t0']//3600000*3600000
                if h in C and h-86400000 in C and h-4*3600000 in C:
                    r={'p24':(C[h]/C[h-86400000]-1)*t['side'],'p4':(t['px0']/C[h-4*3600000]-1)*t['side']}
                    for k,dh in (('f4',4),('f24',24)):
                        if h+dh*3600000+3600000 in C: r[k]=(C[h+dh*3600000+3600000]/t['px0']-1)*t['side']
                    ctx.append(r)
        if ctx:
            def s(k):
                v=[r[k] for r in ctx if k in r]; return f"{k} mean {1e4*st.mean(v):.0f}bp with-trend {sum(x>0 for x in v)/len(v):.0%}" if v else ''
            print('  entry context (n=%d, sign-adjusted to trade side):'%len(ctx),s('p24'),'|',s('p4'),'|| after:',s('f4'),'|',s('f24'))
    # orders
    H=[h for h in (d['hist'] or [])]
    if H:
        stt=collections.Counter(h['status'] for h in H); ot=collections.Counter((h['order']['orderType'],h['order']['tif']) for h in H)
        ro=sum(h['order']['reduceOnly'] for h in H)/len(H); tr=sum(h['order']['isTrigger'] for h in H)/len(H)
        life=[(h['statusTimestamp']-h['order']['timestamp'])/1000 for h in H if h['status']=='canceled']
        print(' orders',len(H),dict(stt.most_common(4)),dict(ot.most_common(5)),f'reduceOnly {ro:.0%} trigger {tr:.0%} cancel_life_s med {med(life):.1f}')
    O=d['open'] or []
    if O: print(' open orders',len(O),collections.Counter((o['coin'],o['orderType'],o['side']) for o in O).most_common(6))
    fu=d['funding'] or []
    if fu: print(f" funding 30d(≤500 rows from {g(fu[0]['time'])}): {sum(float(x['delta']['usdc']) for x in fu)/1e3:.1f}k  (month pnl {m['mo']/1e3:.0f}k)")
    sb=[(b['coin'],float(b['total'])) for b in (d['spot'] or {}).get('balances',[]) if float(b['total'])>0]
    print(' positions now',[(c,round(v/1e3)) for c,v in m['pos']],' spot',sorted(sb,key=lambda z:-z[1])[:4],' lev',round(m['lev'],1))
    lg=collections.Counter(x['delta']['type'] for x in (d['ledger'] or []))
    print(' ledger 90d',dict(lg))
