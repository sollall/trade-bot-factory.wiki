import json,sys,glob,os,statistics as st,collections
rows={x['a']:x for x in json.load(open(sys.argv[1]))}
out=[]
for f in glob.glob(sys.argv[2]+'/*.json'):
    a=os.path.basename(f)[:-5]; d=json.load(open(f)); x=rows[a]
    if not all(d.get(k) is not None for k in ('portfolio','clearinghouseState','userFills')): continue
    p=dict(d['portfolio']); m=dict(a=a,name=x['n'],av=x['av'],all=x['allTime_pnl'],mo=x['month_pnl'],mo_roi=x['month_roi'],wk=x['week_pnl'],mo_vlm=x['month_vlm'],turn=x['month_vlm']/x['av'])
    h=[(t,float(v)) for t,v in p['allTime']['pnlHistory']]
    m['age_d']=(h[-1][0]-h[0][0])/864e5
    inc=[h[i+1][1]-h[i][1] for i in range(len(h)-1)]
    pk=-1e18;dd=0
    for t,v in h:
        pk=max(pk,v);dd=max(dd,pk-v)
    fin=h[-1][1]
    m['dd_ratio']=dd/fin if fin>0 else 9
    m['pos_inc']=sum(i>0 for i in inc)/max(1,sum(i!=0 for i in inc))
    m['top_inc']=max(inc)/fin if fin>0 else 9
    m['perp_share']=float(p['perpAllTime']['pnlHistory'][-1][1])/fin if fin else 0
    c=d['clearinghouseState']; ps=[q['position'] for q in c['assetPositions']]
    av=float(c['marginSummary']['accountValue']) or 1
    ntl=[(q['coin'],float(q['positionValue'])*(1 if float(q['szi'])>0 else -1)) for q in ps]
    g=sum(abs(v) for _,v in ntl); m['lev']=g/av; m['npos']=len(ntl); m['net']=sum(v for _,v in ntl)/g if g else 0
    m['perp_av']=av
    m['top_pos']=max(ntl,key=lambda z:abs(z[1]))[0] if ntl else ''
    m['pos']=sorted(ntl,key=lambda z:-abs(z[1]))[:5]
    F=d['userFills']; m['nf']=len(F)
    if F:
        ts=[q['time'] for q in F]; span=(max(ts)-min(ts))/864e5; m['span_d']=span; m['last_d']=(c['time']-max(ts))/864e5
        m['fpd']=len(F)/max(span,1/24)
        nt=[float(q['px'])*float(q['sz']) for q in F]; tot=sum(nt) or 1
        m['maker']=sum(n for n,q in zip(nt,F) if not q['crossed'])/tot
        cc=collections.Counter()
        for n,q in zip(nt,F): cc[q['coin']]+=n
        m['ncoin']=len(cc); m['top_coin'],v=cc.most_common(1)[0]; m['top_share']=v/tot
        m['coins']=[k for k,_ in cc.most_common(4)]
        m['spot']=sum(v for k,v in cc.items() if k.startswith('@') or '/' in k)/tot
        m['hip3']=sum(v for k,v in cc.items() if ':' in k)/tot
        m['majors']=sum(v for k,v in cc.items() if k in('BTC','ETH','SOL','HYPE'))/tot
        m['med_ntl']=st.median(nt)
        # group by order id to count orders, closes
        cl=collections.defaultdict(float)
        for q in F:
            if float(q['closedPnl'])!=0: cl[q['oid']]+=float(q['closedPnl'])-float(q['fee'])
        m['ncl']=len(cl); m['win']=sum(v>0 for v in cl.values())/len(cl) if cl else None
        w=[v for v in cl.values() if v>0]; l=[-v for v in cl.values() if v<0]
        m['payoff']=(st.mean(w)/st.mean(l)) if w and l else None
        m['cpnl']=sum(float(q['closedPnl']) for q in F); m['fee']=sum(float(q['fee']) for q in F if q['feeToken']=='USDC')
        m['fee_bps']=1e4*m['fee']/tot; m['edge_bps']=1e4*(m['cpnl']-m['fee'])/tot
        op=collections.Counter(q['dir'] for q in F)
        lo=sum(n for n,q in zip(nt,F) if q['dir']=='Open Long'); sh=sum(n for n,q in zip(nt,F) if q['dir']=='Open Short')
        m['long_open']=lo/(lo+sh) if lo+sh else None
        # holding time: per coin, flat->flat round trips
        hold=[];start={}
        for q in sorted(F,key=lambda q:q['time']):
            if q['coin'].startswith('@') or '/' in q['coin']: continue
            sp=float(q['startPosition']); sz=float(q['sz'])*(1 if q['side']=='B' else -1); k=q['coin']
            if abs(sp)<1e-12: start[k]=q['time']
            if abs(sp+sz)<1e-9*max(1,abs(sp)) and k in start: hold.append((q['time']-start.pop(k))/36e5)
        m['hold_h']=st.median(hold) if hold else None; m['ntrip']=len(hold)
        m['twap']=sum(1 for q in F if q.get('twapId'))/len(F)
    out.append(m)
json.dump(out,open(sys.argv[3],'w'))
print(len(out))
