import json,sys,statistics as st
M={m['a']:m for m in json.load(open(sys.argv[1]))}
def curve(h):
    v=[float(x[1]) for x in h]; inc=[v[i+1]-v[i] for i in range(len(v)-1)]; nz=[i for i in inc if i!=0]
    pk=-1e18;dd=0
    for x in v: pk=max(pk,x);dd=max(dd,pk-x)
    fin=v[-1]-v[0]
    sd=st.pstdev(nz) if len(nz)>2 else 0
    return dict(pos=sum(i>0 for i in nz)/len(nz) if nz else 0,n=len(nz),dd=dd/fin if fin>0 else 9,top=max(inc)/fin if fin>0 and inc else 9,sh=(st.mean(nz)/sd) if sd else 0,fin=fin)
out=[]
for a,m in M.items():
    p=dict(json.load(open(f'{sys.argv[2]}/{a}.json'))['portfolio'])
    A=curve(p['allTime']['pnlHistory']);Mo=curve(p['month']['pnlHistory']);W=curve(p['week']['pnlHistory'])
    # halves of alltime
    h=p['allTime']['pnlHistory'];v=[float(x[1]) for x in h];q=len(v)//4
    quarters=[v[min(len(v)-1,(i+1)*q)]-v[i*q] for i in range(4)]; quarters[-1]=v[-1]-v[3*q]
    m.update(A=A,Mo=Mo,W=W,qpos=sum(x>0 for x in quarters),qmin=min(quarters)/A['fin'] if A['fin']>0 else -9)
    out.append(m)
S=[m for m in out if m['age_d']>180 and m['A']['n']>=30 and m['qpos']==4 and m['A']['pos']>=0.6 and m['A']['dd']<0.3 and m['A']['top']<0.3 and m['wk']>=0]
print('pass',len(S),'of',len(out))
import collections
print(collections.Counter(m['style'] for m in S))
for m in sorted(S,key=lambda m:-m['A']['sh']):
    print(m['a'],m['style'][:1],'all %6.1fM mo %5.2fM wk %5.2fM av %5.1fM age %4.0fd | all: pos %.2f dd %.2f top %.2f sh %.2f | mo: pos %.2f dd %.2f | lev %4.1f net %+.2f mk %.2f fpd %6.0f hip3 %.2f spot %.2f perp%% %.2f'%(m['all']/1e6,m['mo']/1e6,m['wk']/1e6,m['av']/1e6,m['age_d'],m['A']['pos'],m['A']['dd'],m['A']['top'],m['A']['sh'],m['Mo']['pos'],m['Mo']['dd'],m['lev'],m['net'],m.get('maker',0),m.get('fpd',0),m.get('hip3',0),m.get('spot',0),m['perp_share']),m.get('coins'),'win',m.get('win') and round(m['win'],2),'hold',m.get('hold_h') and round(m['hold_h'],1),m['name'] or '')


json.dump([m['a'] for m in S],open(sys.argv[3],'w'))
