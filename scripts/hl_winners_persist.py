import json,sys,statistics as st
R=json.load(open(sys.argv[1]))
A=[x for x in R if x['month_vlm']>0]
print('active this month',len(A),'min av',min(x['av'] for x in R), 'av<1k',sum(x['av']<1000 for x in R))
def grp(name,L,key='month'):
    if not L: return
    p=[x[key+'_pnl'] for x in L]; r=[x[key+'_roi'] for x in L]
    print(name.ljust(28),'n %5d'%len(L),'plus %4.1f%%'%(100*sum(v>0 for v in p)/len(p)),'sum %8.1fM'%(sum(p)/1e6),'median roi %6.2f%%'%(100*st.median(r)))
for key in ('month','week'):
    print('--',key,'pnl by prior (allTime minus this window) pnl')
    for lo,hi in ((-1e18,-1e6),(-1e6,-1e5),(-1e5,-1e4),(-1e4,1e4),(1e4,1e5),(1e5,1e6),(1e6,1e7),(1e7,1e18)):
        grp(f'{lo:.0e}..{hi:.0e}',[x for x in A if lo<=x['allTime_pnl']-x[key+'_pnl']<hi and x[key+'_vlm']>0],key)
print('-- week by (month minus week) pnl')
for lo,hi in ((-1e18,-1e6),(-1e6,-1e5),(-1e5,0),(0,1e5),(1e5,1e6),(1e6,1e18)):
    grp(f'{lo:.0e}..{hi:.0e}',[x for x in A if lo<=x['month_pnl']-x['week_pnl']<hi and x['week_vlm']>0],'week')
print('-- month by turnover (month vlm/av), prior>1M only')
P=[x for x in A if x['allTime_pnl']-x['month_pnl']>1e6 and x['av']>1e4]
for lo,hi in ((0,1),(1,10),(10,100),(100,1000),(1000,1e18)):
    grp(f'turn {lo}..{hi}',[x for x in P if lo<=x['month_vlm']/x['av']<hi])
