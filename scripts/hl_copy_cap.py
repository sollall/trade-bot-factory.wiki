import json,sys,time,urllib.request,os,collections,statistics as st
F=json.load(open(sys.argv[1])); KD=sys.argv[2]; HC=sys.argv[3]
F=[q for q in F if not (q['coin'].startswith('@') or '/' in q['coin'])]; F.sort(key=lambda q:(q['time'],q['tid']))
SYM={'kPEPE':'1000PEPEUSDT','kBONK':'1000BONKUSDT','kSHIB':'1000SHIBUSDT'}
vol=collections.Counter()
for q in F: vol[q['coin']]+=float(q['px'])*float(q['sz'])
tot=sum(vol.values())
# copier price (1m delay) as in hl_copy_sim
by=collections.defaultdict(list)
for q in F: by[(q['coin'],q['time']//86400000)].append(q)
for (coin,day),L in by.items():
    f=f'{KD}/{coin}_{day}.json'; K=json.load(open(f)) if os.path.exists(f) else None; basis=None
    if K:
        rs=[float(q['px'])/(sum(K[str(q['time']//60000)][1:])/3) for q in L if str(q['time']//60000) in K]; basis=st.median(rs) if rs else None
    for q in L:
        s=1 if q['side']=='B' else -1; px=float(q['px']); k=K.get(str(q['time']//60000+1)) if K and basis else None
        q['cp']=k[0]*basis*(1+s*1e-4) if k else px*(1+s*5e-4)
# hourly closes
t0=F[0]['time']//3600000*3600000; t1=F[-1]['time']
if os.path.exists(HC): H=json.load(open(HC))
else:
    H={}
    for c in vol:
        if ':' in c: continue
        d={};s=t0
        try:
            while s<t1:
                r=json.load(urllib.request.urlopen(f'https://fapi.binance.com/fapi/v1/klines?symbol={SYM.get(c,c+"USDT")}&interval=1h&startTime={s}&limit=1500',timeout=30)); time.sleep(0.2)
                if not r: break
                for k in r: d[str(k[0])]=float(k[4])
                s=r[-1][0]+3600000
            H[c]=d
        except Exception: pass
    json.dump(H,open(HC,'w'))
g=lambda t:time.strftime('%Y-%m-%d',time.gmtime(t/1000))
def run(k,cap,C=1.0,label=''):
    # k: copier size per leader unit (in units of C per leader $). cap: max gross / C (None = no cap)
    lp={};cpos={};cash=0;last={};i=0;h=t0;pk=-1e18;dd=0;mineq=0;maxg=0;v=0;skipped=0;opened=0;ddt=None;liq=None;gsum=0;n=0
    monthly={}
    while h<=t1+3600000:
        while i<len(F) and F[i]['time']<h+3600000:
            q=F[i];i+=1;c=q['coin'];px=float(q['px']);sz=float(q['sz'])*(1 if q['side']=='B' else -1)
            if c not in lp: lp[c]=float(q['startPosition']); cpos[c]=0.0   # copier starts flat
            last[c]=px; before=lp[c]; after=before+sz; lp[c]=after; p=q['cp']; d=0.0
            # closing part
            if before*sz<0:
                frac=min(1.0,abs(sz)/abs(before)); d-=cpos[c]*frac
                rem=abs(sz)-abs(before)
                open_sz=(rem if rem>0 else 0)*(1 if sz>0 else -1)
            else: open_sz=sz
            if open_sz:
                want=open_sz*k; opened+=abs(want)*p
                if cap is not None:
                    gross=sum(abs(cpos[x]+(d if x==c else 0))*last[x] for x in cpos); room=max(0.0,cap*C-gross)
                    if abs(want)*p>room: skipped+=abs(want)*p-room; want=room/p*(1 if want>0 else -1)
                d+=want
            cash-=d*p+abs(d)*p*4.5e-4; cpos[c]+=d; v+=abs(d)*p
        for c in cpos:
            if c in H and str(h) in H[c]: last[c]=H[c][str(h)]
        e=cash+sum(cpos[c]*last[c] for c in cpos); gr=sum(abs(cpos[c])*last[c] for c in cpos)
        maxg=max(maxg,gr); gsum+=gr;n+=1
        if e>pk: pk=e;pkh=h
        if pk-e>dd: dd=pk-e;ddt=(pkh,h)
        mineq=min(mineq,e); monthly[time.strftime('%Y-%m',time.gmtime(h/1000))]=e
        # margin check: equity (C+e) vs 5% maintenance of gross (rough)
        if liq is None and C+e<0.05*gr: liq=h
        h+=3600000
    yrs=(t1-t0)/31557600000
    neg=0;prev=0
    for m in sorted(monthly):
        if monthly[m]-prev<0: neg+=1
        prev=monthly[m]
    print(f"{label:46s} 損益 {100*e/C:+6.1f}% (年率 {100*e/C/yrs:+5.1f}%)  最大の下げ {100*dd/C:5.1f}% ({g(ddt[0])}→{g(ddt[1])})  いちばん低い時 {100*mineq/C:+6.1f}%  建玉 平均 {gsum/n/C:.2f}倍 最大 {maxg/C:.2f}倍  見送り {100*skipped/max(1,opened):.0f}%  マイナスの月 {neg}/{len(monthly)}  {'★証拠金割れ '+g(liq) if liq else ''}")
MAXG=2.82e6
print('years %.2f'%((t1-t0)/31557600000))
run(1/MAXG,None,label='A 比例・最大でも 1 倍 (相手の最大建玉=自分の資金)')
run(1/1.44e6,1.0,label='B 相手の建玉 144 万ドル=資金、1 倍で頭打ち')
run(1/0.85e6,1.0,label='C 相手の残高 85 万ドル=資金、1 倍で頭打ち')
run(1/0.51e6,1.0,label='D 相手の建玉の中央値 51 万ドル=資金、1 倍で頭打ち')
run(1/0.85e6,None,label='E 相手の残高と同じ比率、上限なし (参考)')
run(1/0.85e6,2.0,label='F 同じ比率、2 倍で頭打ち (参考)')
