import json,collections,statistics,sys
TR="0xd65443291bb59863c3ddfe64892356e9f0c3888a4c99efd97df5c028cb5db267";ST="0xbddcc4ab73b8e971706360fbdcce2f609328e78217649695ee3ab811ab52d162"
STB={"eth":{"0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48":6,"0xdac17f958d2ee523a2206206994597c13d831ec7":6},
"base":{"0x833589fcd6edb6e08f4c7c32d4f71b54bda02913":6},
"arb":{"0xaf88d065e77c8cc2239327c5edb3a432268e5831":6,"0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9":6},
"bsc":{"0x55d398326f99059ff775485246999027b3197955":18,"0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d":18}}
for net in sys.argv[1:]:
    f=open(net+".jsonl");meta=json.loads(f.readline());rows=[json.loads(l) for l in f]
    t=lambda b:meta["t_head"]-(meta["head"]-b)*meta["sec"]
    kinds=collections.Counter(r[3][0][:10] for r in rows)
    solver={r[2]:"0x"+r[3][1][-40:] for r in rows if r[3][0]==ST}
    tr=[]
    for b,li,tx,top,d in rows:
        if top[0]!=TR: continue
        w=lambda i:int(d[2+64*i:66+64*i],16)
        uid=d[2+64*4:2+64*4+112]
        tr.append(dict(b=b,tx=tx,owner="0x"+top[1][-40:],frm="0x"+top[2][-40:],to="0x"+top[3][-40:],fa=w(0),ta=w(1),uid=uid,validTo=int(uid[-8:],16),rem=int(uid[-8:],16)-t(b)))
    st=STB[net];usd=[]
    for x in tr:
        x["usd"]=x["fa"]/10**st[x["frm"]] if x["frm"] in st else x["ta"]/10**st[x["to"]] if x["to"] in st else None
        if x["usd"] is not None: usd.append(x["usd"])
    days=(meta["head"]-meta["frm"])*meta["sec"]/86400
    print(f"\n== {net}: {days:.1f} 日, 記録 {len(rows)}, 約定 {len(tr)} ({len(tr)/days:.0f}/日), 決済 tx {len(solver)}, 注文主 {len({x['owner'] for x in tr})}, ソルバー {collections.Counter(solver.values()).most_common(6)}")
    if not tr: continue
    print(" 相手がステーブルの約定",len(usd),"件 合計 $%.0f"%sum(usd),"中央値 $%.0f"%statistics.median(usd) if usd else "", "分布",[round(q) for q in statistics.quantiles(usd,n=10)] if len(usd)>10 else usd)
    rem=sorted(x["rem"] for x in tr)
    print(" 期限までの残り秒 (約定の時点): 分位",[round(q) for q in statistics.quantiles(rem,n=10)],"最小",round(rem[0]),"最大",round(rem[-1]))
    print(" 残り <120 秒:",sum(r<120 for r in rem)," <60:",sum(r<60 for r in rem)," >300:",sum(r>300 for r in rem))
    print(" 上位の注文主",collections.Counter(x["owner"] for x in tr).most_common(5))
    print(" 上位の組",collections.Counter((x["frm"][:8],x["to"][:8]) for x in tr).most_common(8))
    print(" 1 つの決済 tx に入った約定の数",collections.Counter(collections.Counter(x["tx"] for x in tr).values()).most_common(5))
    json.dump(tr,open(net+"_trades.json","w"))
