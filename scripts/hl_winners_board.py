import json,sys,statistics as st
rows=json.load(open(sys.argv[1]))['leaderboardRows']
R=[]
for r in rows:
    w={k:{a:float(b) for a,b in v.items()} for k,v in r['windowPerformances']}
    R.append(dict(a=r['ethAddress'],av=float(r['accountValue']),n=r.get('displayName'),**{f'{k}_{m}':w[k][m] for k in w for m in ('pnl','roi','vlm')}))
print('n',len(R))
for k in ('day','week','month','allTime'):
    p=[x[k+'_pnl'] for x in R]
    print(k,'plus%',round(100*sum(v>0 for v in p)/len(p),1),'sum',round(sum(p)/1e6,1),'M','median',round(st.median(p)))
# consistent winners
C=[x for x in R if x['allTime_pnl']>1e6 and x['month_pnl']>0 and x['week_pnl']>0 and x['av']>1e5]
print('allTime>1M & month>0 & week>0:',len(C), ' allTime>1M:',sum(x['allTime_pnl']>1e6 for x in R))
def show(L,t):
    print('\n##',t)
    for x in L:
        print(x['a'],(x['n'] or '')[:14].ljust(14),'av %8.2fM'%(x['av']/1e6),'all %8.2fM'%(x['allTime_pnl']/1e6),'mo %7.2fM roi %6.1f%%'%(x['month_pnl']/1e6,100*x['month_roi']),'wk %6.2fM'%(x['week_pnl']/1e6),'moVlm/av %8.0f'%(x['month_vlm']/max(x['av'],1)))
show(sorted(R,key=lambda x:-x['allTime_pnl'])[:25],'allTime pnl top25')
show(sorted(R,key=lambda x:-x['month_pnl'])[:25],'month pnl top25')
# low-turnover skilled: month roi high, av>=200k, alltime>500k
L=[x for x in C if x['month_vlm']/x['av']<30]
show(sorted(L,key=lambda x:-x['month_roi'])[:25],'consistent, low turnover, by month roi')
H=[x for x in C if x['month_vlm']/x['av']>=300]
show(sorted(H,key=lambda x:-x['month_pnl'])[:15],'consistent, high turnover (MM/HFT-like)')
json.dump(R,open(sys.argv[2],'w'))
