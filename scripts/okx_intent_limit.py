import json,urllib.request,time,statistics,collections,bisect,os,datetime
u="https://rpc.mevblocker.io";POOL="0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640";V3="0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
STB={"0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48","0xdac17f958d2ee523a2206206994597c13d831ec7"};ETH={"0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee","0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"}
def call(m,p):
    for i in range(6):
        try:
            req=urllib.request.Request(u,json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),{"content-type":"application/json","user-agent":"research"})
            r=json.load(urllib.request.urlopen(req,timeout=40))
            if "result" in r: return r["result"]
        except Exception: pass
        time.sleep(1+i)
tr=json.load(open("eth_trades.json"));dec=json.load(open("eth_dec.json"))
rows=[];miss=0
for x in tr:
    d=dec.get(x["tx"])
    m=[t for t in (d or {}).get("trades",[]) if t["owner"]==x["owner"] and t["validTo"]==x["validTo"] and d["tokens"][t["fi"]]==x["frm"] and d["tokens"][t["ti"]]==x["to"]]
    if not m or x.get("t") is None: miss+=1;continue
    t=m[0];x.update(minta=int(t["ta"]),sfa=int(t["fa"]),thr=int(t["thr"]),flags=t["flags"],surplus=x["ta"]/int(t["ta"])-1,wait=180-x["rem"],day=datetime.datetime.utcfromtimestamp(x["t"]).strftime("%m-%d"));rows.append(x)
print("約定",len(tr),"照合できた",len(rows),"できない",miss)
sp=[x["surplus"] for x in rows]
print("受け取った量 ÷ 署名の最低受取量 − 1 (%): 分位",[round(100*q,2) for q in statistics.quantiles(sp,n=10)],"最小",round(100*min(sp),3),"最大",round(100*max(sp),1))
print(" ほぼ指値ちょうど (<0.02%):",sum(s<0.0002 for s in sp)," <0.1%:",sum(s<0.001 for s in sp)," 負:",sum(s<0 for s in sp))
print("thresholdPercent",collections.Counter(x["thr"] for x in rows).most_common(6),"flags",collections.Counter(x["flags"] for x in rows).most_common(4))
print("待ち秒 (期限 180 秒と仮定): <0",sum(x["wait"]<0 for x in rows),"<30",sum(0<=x["wait"]<30 for x in rows),"30-60",sum(30<=x["wait"]<60 for x in rows),"60-120",sum(60<=x["wait"]<120 for x in rows),">=120",sum(x["wait"]>=120 for x in rows))
print("日ごとの約定",sorted(collections.Counter(x["day"] for x in rows).items()))
E=[x for x in rows if (x["frm"] in STB and x["to"] in ETH) or (x["frm"] in ETH and x["to"] in STB)]
lo,hi=min(x["b"] for x in E)-80,max(x["b"] for x in E)
if os.path.exists("pool.json"): S=json.load(open("pool.json"))
else:
    S=[];a=lo
    while a<=hi:
        b=min(hi,a+999)
        for lg in call("eth_getLogs",[{"address":POOL,"topics":[V3],"fromBlock":hex(a),"toBlock":hex(b)}]):
            S.append((int(lg["blockNumber"],16),int(lg["logIndex"],16),1e12/((int(lg["data"][2+128:2+192],16)/2**96)**2)))
        a=b+1
    S.sort();json.dump(S,open("pool.json","w"))
B=[s[0] for s in S]
ref=lambda b:S[max(0,bisect.bisect_right(B,b)-1)][2]
for x in E:
    buy=x["frm"] in STB;x["buy"]=buy
    x["usd"]=x["fa"]/1e6 if buy else x["ta"]/1e6
    lim=(x["sfa"]/1e6)/(x["minta"]/1e18) if buy else (x["minta"]/1e6)/(x["sfa"]/1e18)
    px=(x["fa"]/1e6)/(x["ta"]/1e18) if buy else (x["ta"]/1e6)/(x["fa"]/1e18)
    bc=x["b"]-max(1,round(x["wait"]/12.05))
    rc,rf=ref(bc),ref(x["b"]-1)
    x["away"]=(1-lim/rc) if buy else (lim/rc-1)        # 出した時点の相場より、どれだけ有利な値段を求めたか (+ なら離した指値)
    x["adv"]=(rf/px-1) if buy else (px/rf-1)           # 約定の直前の相場より、どれだけ有利に約定したか
    x["advc"]=(rc/px-1) if buy else (px/rc-1)          # 出した時点の相場より、どれだけ有利に約定したか
aw=[x["away"] for x in E]
print("\nETH⇔USDC/USDT",len(E),"件")
print(" 指値の離れ (出した時点の相場比, %): 分位",[round(100*q,2) for q in statistics.quantiles(aw,n=10)],"最小",round(100*min(aw),2),"最大",round(100*max(aw),2))
print(" 相場より有利な指値 (>0):",sum(a>0 for a in aw)," >0.3%:",sum(a>0.003 for a in aw)," >1%:",sum(a>0.01 for a in aw))
adv=[x["adv"] for x in E];print(" 約定の有利さ (直前の相場比, %): 分位",[round(100*q,2) for q in statistics.quantiles(adv,n=10)],"最大",round(100*max(adv),2)," >0.3%:",sum(a>0.003 for a in adv))
for lab,days in (("急落の 3 日 (12-03〜05)",("12-03","12-04","12-05")),("ほかの日",None)):
    g=[x for x in E if (x["day"] in days if days else x["day"] not in ("12-03","12-04","12-05"))]
    if g: print(" ",lab,len(g),"件  離れの中央値 %.2f%% 最大 %.2f%%"%(100*statistics.median(x["away"] for x in g),100*max(x["away"] for x in g)),"  有利さの中央値 %.2f%% 最大 %.2f%%"%(100*statistics.median(x["adv"] for x in g),100*max(x["adv"] for x in g)))
print(" 離れの大きい順:")
for x in sorted(E,key=lambda x:-x["away"])[:10]: print("   ",x["day"],x["b"],"買い" if x["buy"] else "売り","$%.0f"%x["usd"],"離れ %.2f%%"%(100*x["away"]),"約定の有利さ(直前) %.2f%% (出した時点比 %.2f%%)"%(100*x["adv"],100*x["advc"]),"待ち",x["wait"],"秒 余り %.2f%%"%(100*x["surplus"]),x["owner"][:10])
json.dump(rows,open("eth_rows.json","w"))
