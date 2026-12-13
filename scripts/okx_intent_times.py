import json,urllib.request,time,sys
NET={"eth":"https://rpc.mevblocker.io","base":"https://base-rpc.publicnode.com","arb":"https://arb1.arbitrum.io/rpc","bsc":"https://bsc-rpc.publicnode.com"}
def call(u,m,p):
    for i in range(6):
        try:
            req=urllib.request.Request(u,json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),{"content-type":"application/json","user-agent":"research"})
            r=json.load(urllib.request.urlopen(req,timeout=40))
            if r.get("result"): return r["result"]
        except Exception as e: pass
        time.sleep(1+i)
    return None
for net in sys.argv[1:]:
    tr=json.load(open(net+"_trades.json"));u=NET[net];T={}
    for b in sorted({x["b"] for x in tr}):
        r=call(u,"eth_getBlockByNumber",[hex(b),False]);T[b]=int(r["timestamp"],16) if r else None
    for x in tr:
        x["t"]=T[x["b"]];x["rem"]=x["validTo"]-x["t"] if x["t"] else None
    json.dump(tr,open(net+"_trades.json","w"))
    rem=sorted(x["rem"] for x in tr if x["rem"] is not None)
    import statistics
    print(net,len(rem),"残り秒 分位",[round(q) for q in statistics.quantiles(rem,n=10)],"最小",rem[0],"最大",rem[-1])
