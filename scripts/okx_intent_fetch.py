import json,urllib.request,time,sys
A=["0x25ed72c3f671b626810a6db597dcfd50f215a423","0xc75d2ce9d0a2c67b606a7b325c16e8a1b7c15a4a"]
NET={"eth":("https://rpc.mevblocker.io",5000),"base":("https://base-rpc.publicnode.com",40000),"arb":("https://arb1.arbitrum.io/rpc",200000),"bsc":("https://bsc-rpc.publicnode.com",40000)}
net,days=sys.argv[1],float(sys.argv[2]);u,step=NET[net]
def call(m,p):
    for i in range(6):
        try:
            req=urllib.request.Request(u,json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),{"content-type":"application/json","user-agent":"research"})
            r=json.load(urllib.request.urlopen(req,timeout=60))
            if "result" in r: return r["result"]
            err=r.get("error")
            if m=="eth_getLogs": raise ValueError(err)
        except ValueError: raise
        except Exception as e: err=e
        time.sleep(1+2*i)
    raise RuntimeError(err)
h=int(call("eth_blockNumber",[]),16)-3
ts=lambda b:int(call("eth_getBlockByNumber",[hex(b),False])["timestamp"],16)
th=ts(h);sec=(th-ts(h-50000))/50000;frm=h-int(days*86400/sec)
out=open(f"{net}.jsonl","w");out.write(json.dumps({"head":h,"t_head":th,"sec":sec,"frm":frm})+"\n")
a=frm;n=0
while a<=h:
    b=min(h,a+step-1)
    try: got=call("eth_getLogs",[{"address":A,"fromBlock":hex(a),"toBlock":hex(b)}])
    except ValueError as e:
        if step<=50: raise
        step//=2;continue
    for lg in got:
        out.write(json.dumps([int(lg["blockNumber"],16),int(lg["logIndex"],16),lg["transactionHash"],lg["topics"],lg["data"]])+"\n");n+=1
    a=b+1
print(net,"logs",n,"sec",round(sec,3))
