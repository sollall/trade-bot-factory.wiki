import json,urllib.request,time,statistics,collections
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
tr=[x for x in json.load(open("eth_trades.json")) if (x["frm"] in STB and x["to"] in ETH) or (x["frm"] in ETH and x["to"] in STB)]
lo,hi=min(x["b"] for x in tr)-60,max(x["b"] for x in tr)
S=[];a=lo
while a<=hi:
    b=min(hi,a+999)
    for lg in call("eth_getLogs",[{"address":POOL,"topics":[V3],"fromBlock":hex(a),"toBlock":hex(b)}]):
        S.append((int(lg["blockNumber"],16),int(lg["logIndex"],16),1e12/((int(lg["data"][2+128:2+192],16)/2**96)**2)))
    a=b+1
S.sort();import bisect;B=[s[0] for s in S]
out=[]
for x in tr:
    buy=x["frm"] in STB
    px=(x["fa"]/1e6)/(x["ta"]/1e18) if buy else (x["ta"]/1e6)/(x["fa"]/1e18)
    i=bisect.bisect_left(B,x["b"])-1          # 前のブロックまでの最後の値段
    ref=S[i][2]
    j=bisect.bisect_left(B,x["b"]-25);win=[s[2] for s in S[j:bisect.bisect_right(B,x["b"])]] or [ref]
    adv=(ref/px-1) if buy else (px/ref-1)
    beat=(min(win)/px-1) if buy else (px/max(win)-1)   # 直近 5 分のプールの一番良い値段より、さらに良かった分
    out.append(dict(x,buy=buy,px=px,ref=ref,adv=adv,beat=beat,usd=x["fa"]/1e6 if buy else x["ta"]/1e6,wait=180-x["rem"]))
json.dump(out,open("eth_px.json","w"))
adv=[o["adv"] for o in out]
print(len(out),"件 ETH⇔USDC/USDT。プールの直前の値段より有利だった分: 分位(%)",[round(100*q,2) for q in statistics.quantiles(adv,n=10)],"最小",round(100*min(adv),2),"最大",round(100*max(adv),2))
print("有利 >0.3%:",sum(a>0.003 for a in adv)," >1%:",sum(a>0.01 for a in adv)," 不利 <-0.3%:",sum(a<-0.003 for a in adv))
print("直近 5 分のプールの最良値よりも良い約定:",sum(o["beat"]>0 for o in out),"  うち >0.2%:",sum(o["beat"]>0.002 for o in out))
for lab,f in (("待ち <30 秒",lambda o:o["wait"]<30),("30〜60",lambda o:30<=o["wait"]<60),("60〜120",lambda o:60<=o["wait"]<120),("120 秒以上",lambda o:o["wait"]>=120)):
    g=[o for o in out if f(o)]
    if g: print(lab,len(g),"件  有利さの中央値 %.2f%%"%(100*statistics.median(o["adv"] for o in g)),"額の中央値 $%.0f"%statistics.median(o["usd"] for o in g))
print("有利さの大きい順:")
for o in sorted(out,key=lambda o:-o["adv"])[:8]: print("  ",o["b"],"買い" if o["buy"] else "売り","$%.0f"%o["usd"],"有利 %.2f%%"%(100*o["adv"]),"5分最良比 %.2f%%"%(100*o["beat"]),"待ち",o["wait"],"秒",o["owner"][:10])
