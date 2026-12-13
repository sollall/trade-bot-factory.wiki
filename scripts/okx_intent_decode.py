import json,urllib.request,time,sys,os
from eth_abi import decode
u="https://rpc.mevblocker.io"
TR="(uint256,uint256,address,address,uint256,uint256,uint32,bytes32,uint256,uint256,uint256,(uint256,address,uint256)[],bytes,(uint256,address,uint256))"
TYPES=["uint256","address[]","uint256[]",TR+"[]","(address,uint256,bytes)[][3]","(uint256,address,uint256)"]
T_OLD="(uint256,address[],uint256[],(uint256,uint256,address,address,uint256,uint256,uint32,bytes32,uint256,uint256,uint256,(uint256,address,uint256)[],bytes,(uint256,address,uint256))[],(address,uint256,bytes)[][3],(uint256,address,uint256))"
def call(m,p):
    for i in range(6):
        try:
            req=urllib.request.Request(u,json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),{"content-type":"application/json","user-agent":"research"})
            r=json.load(urllib.request.urlopen(req,timeout=40))
            if r.get("result"): return r["result"]
        except Exception: pass
        time.sleep(1+i)
f=open("eth.jsonl");f.readline()
txs=[];seen=set()
for l in f:
    r=json.loads(l)
    if r[2] not in seen: seen.add(r[2]);txs.append(r[2])
lim=int(sys.argv[1]) if len(sys.argv)>1 else len(txs)
out={};bad=0
if os.path.exists("eth_dec.json"): out=json.load(open("eth_dec.json"))
for n,tx in enumerate(txs[:lim]):
    if tx in out: continue
    r=call("eth_getTransactionByHash",[tx])
    try:
        inp=bytes.fromhex(r["input"][2:])
        sid,tokens,prices,trades,inter,sf=decode(TYPES,inp[4:])
        out[tx]=dict(sel=r["input"][:10],to=r["to"],tokens=[t.lower() for t in tokens],trades=[dict(fi=t[0],ti=t[1],owner=t[2].lower(),fa=str(t[4]),ta=str(t[5]),validTo=t[6],flags=hex(t[8]),exe=str(t[9]),thr=str(t[10]),ncomm=len(t[11]),sfee=str(t[13][0])) for t in trades],ninter=[len(x) for x in inter])
    except Exception as e:
        bad+=1;out[tx]=dict(err=str(e)[:80],sel=r["input"][:10] if r else None,to=r["to"] if r else None)
    if n%200==0: json.dump(out,open("eth_dec.json","w"));print(n,bad,flush=True)
json.dump(out,open("eth_dec.json","w"));print("done",len(out),"bad",bad)
