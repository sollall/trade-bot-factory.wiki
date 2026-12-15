import json,sys,time,urllib.request,collections
a='0x1081e214bd6f0137234b92432d9b6033b88965b7'
def post(b):
    for i in range(4):
        try:
            rq=urllib.request.Request('https://api.hyperliquid.xyz/info',json.dumps(b).encode(),{'Content-Type':'application/json'})
            r=json.load(urllib.request.urlopen(rq,timeout=40)); time.sleep(0.8); return r
        except Exception as e: err=e; time.sleep(4*(i+1))
    print('fail',b,err); return None
g=lambda t:time.strftime('%m-%d %H:%M',time.gmtime(t/1000))
D={}
D['dexs']=post({'type':'perpDexs'})
print('dexs',[ (x or {}).get('name') for x in D['dexs']])
D['port']=post({'type':'portfolio','user':a})
p=dict(D['port'])
for k in ('day','week','month','allTime'):
    h=p[k]['pnlHistory']; av=p[k]['accountValueHistory']; print(k,'pnl',round(float(h[-1][1])),'vlm %.1fM'%(float(p[k]['vlm'])/1e6),'av',round(float(av[0][1])),'→',round(float(av[-1][1])),'n',len(h))
h=p['allTime']['pnlHistory']; print('allTime curve:',[(g(t)[:5],round(float(v)/1e3)) for t,v in h][::7])
h=p['month']['pnlHistory']; print('month curve:',[(g(t)[:5],round(float(v)/1e3)) for t,v in h][::3])
D['state']={}
for dx in ['']+[x['name'] for x in D['dexs'] if x]:
    s=post({'type':'clearinghouseState','user':a,'dex':dx}); 
    if not s: continue
    ps=s['assetPositions']; av=float(s['marginSummary']['accountValue'])
    if ps or av>1: print('dex',dx or 'main','av',round(av),'ntl',round(float(s['marginSummary']['totalNtlPos'])),[(q['position']['coin'],round(float(q['position']['positionValue'])*(1 if float(q['position']['szi'])>0 else -1))) for q in ps])
    D['state'][dx]=s
    oo=post({'type':'frontendOpenOrders','user':a,'dex':dx}) or []
    if oo:
        c=collections.Counter(o['coin'] for o in oo); print('  open orders',len(oo),c.most_common(12)); D.setdefault('open',{})[dx]=oo
D['fees']=post({'type':'userFees','user':a})
f=D['fees']; print('fees',{k:f[k] for k in f if k in('userCrossRate','userAddRate','activeReferralDiscount','activeStakingDiscount')}, 'daily vlm tail',[(x['date'],round(float(x['userCross'])/1e3),round(float(x['userAdd'])/1e3)) for x in f['dailyUserVlm'][-15:]])
D['sub']=post({'type':'subAccounts','user':a}); print('subaccounts',D['sub'] and len(D['sub']))
D['role']=post({'type':'userRole','user':a}); print('role',D['role'])
json.dump(D,open('/tmp/hlw/mm_meta.json','w'))
