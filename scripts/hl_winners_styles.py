import json,sys,statistics as st,collections
M=json.load(open(sys.argv[1]))
def style(m):
    if m['nf']==0: return '0 約定なし'
    if m.get('spot',0)>0.5: return '5 現物中心'
    if m['fpd']>=1000 and m['maker']>=0.6: return '1 高頻度・指値 (MM型)'
    if m['fpd']>=1000: return '2 高頻度・成行 (裁定/アルゴ型)'
    if m['fpd']>=50: return '3 中頻度'
    return '4 低頻度 (裁量/スイング型)'
G=collections.defaultdict(list)
for m in M: m['style']=style(m); G[m['style']].append(m)
def med(L,k):
    v=[m[k] for m in L if m.get(k) is not None]
    return st.median(v) if v else float('nan')
print('n',len(M))
print('style'.ljust(26),'n   sumAll  sumMo  av(med) age_d dd/pnl top_inc lev  maker majors hip3 ncoin win  payoff long% fee_bps')
for k in sorted(G):
    L=G[k]
    print(k.ljust(26),'%3d %7.0fM %5.0fM %6.1fM %5.0f %5.2f %5.2f %5.1f %5.2f %5.2f %5.2f %4.0f %5.2f %5.2f %5.2f %5.2f'%(len(L),sum(m['all'] for m in L)/1e6,sum(m['mo'] for m in L)/1e6,med(L,'av')/1e6,med(L,'age_d'),med(L,'dd_ratio'),med(L,'top_inc'),med(L,'lev'),med(L,'maker'),med(L,'majors'),med(L,'hip3'),med(L,'ncoin'),med(L,'win'),med(L,'payoff'),med(L,'long_open'),med(L,'fee_bps')))
# overall
print('\nmaker share buckets:',collections.Counter(round(m['maker'],1) for m in M if m['nf']).most_common())
print('net direction now (wallets with positions):')
P=[m for m in M if m['npos']]
print(' n',len(P),'net long>0.3',sum(m['net']>0.3 for m in P),'net short<-0.3',sum(m['net']<-0.3 for m in P),'neutral',sum(abs(m['net'])<=0.3 for m in P))
tot=collections.Counter();cnt=collections.Counter()
for m in M:
    for c,v in m['pos']: tot[c]+=v;cnt[c]+=1
print(' net notional by coin (top-5 positions per wallet):')
for c,_ in cnt.most_common(15): print('  ',c.ljust(14),'wallets %3d'%cnt[c],'net %8.1fM'%(tot[c]/1e6))
print(' lev buckets:',[(a,sum(a<=m['lev']<b for m in P)) for a,b in((0,1),(1,3),(3,10),(10,1e9))])
print('steady (dd/pnl<0.15 & top_inc<0.15):',sum(m['dd_ratio']<0.15 and m['top_inc']<0.15 for m in M),' one-shot (top_inc>0.5):',sum(m['top_inc']>0.5 for m in M))
tc=collections.Counter()
for m in M:
    for c in m.get('coins',[])[:4]: tc[c]+=1
print('most traded coins:',tc.most_common(25))
print('hip3>0.5:',sum(m.get('hip3',0)>0.5 for m in M),'hip3>0.1:',sum(m.get('hip3',0)>0.1 for m in M))
print('hold_h median by style:',{k:(round(med(L,'hold_h'),1),sum(m.get('hold_h') is not None for m in L)) for k,L in G.items()})
print('\n## steady winners: dd/pnl<0.2, top_inc<0.2, age>180d')
S=[m for m in M if m['dd_ratio']<0.2 and m['top_inc']<0.2 and m['age_d']>180]
for m in sorted(S,key=lambda m:-m['all'])[:40]:
    print(m['a'],m['style'][:1],'all %6.1fM mo %5.2fM av %6.1fM dd %.2f top %.2f lev %4.1f net %+.2f mk %.2f fpd %6.0f hip3 %.2f spot %.2f'%(m['all']/1e6,m['mo']/1e6,m['av']/1e6,m['dd_ratio'],m['top_inc'],m['lev'],m['net'],m.get('maker',0),m.get('fpd',0),m.get('hip3',0),m.get('spot',0)),m.get('coins'),'win',m.get('win') and round(m['win'],2),'hold',m.get('hold_h') and round(m['hold_h'],1))
json.dump(M,open(sys.argv[1],'w'))
