"""Convex earmarkRewards の呼び出し報酬 (CRV) を誰が取っているか。直近 ~30 日。
CRV の Transfer(from=Booster) を tx ごとにまとめ、一番小さい送金 = 呼び出し者の取り分 とみなす (近似)。"""
import json, time, urllib.request, statistics as st, sys
from collections import defaultdict
RPCS=["https://ethereum-rpc.publicnode.com","https://eth.llamarpc.com","https://rpc.mevblocker.io"]
def rpc(method, params, url=None):
    for u in ([url] if url else RPCS):
        for i in range(3):
            try:
                r=json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(),headers={"content-type":"application/json","user-agent":"research"}),timeout=30))
                if "error" in r: err=r["error"]; break
                return r["result"]
            except Exception as e: err=e; time.sleep(1)
    raise RuntimeError(str(err)[:200])
CRV="0xD533a949740bb3306d119CC777fa900bA034cd52"; BOOSTER="0xF403C135812408BFbE8713b5A23a04b3D48AAE31"
T="0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
head=int(rpc("eth_blockNumber",[]),16); frm=head-7200*30; step=int(sys.argv[1]) if len(sys.argv)>1 else 20000
logs=[]; b=frm
while b<=head:
    e=min(b+step-1,head)
    logs+=rpc("eth_getLogs",[{"address":CRV,"fromBlock":hex(b),"toBlock":hex(e),"topics":[T,"0x"+"0"*24+BOOSTER[2:].lower()]}])
    b=e+1
print("Booster からの CRV 送金", len(logs), "件 / ブロック", frm, "〜", head)
tx=defaultdict(list)
for l in logs: tx[l["transactionHash"]].append(("0x"+l["topics"][2][26:], int(l["data"],16)/1e18, int(l["blockNumber"],16)))
px=float(json.load(urllib.request.urlopen("https://api.binance.com/api/v3/ticker/price?symbol=CRVUSDT"))["price"])
eth=float(json.load(urllib.request.urlopen("https://api.binance.com/api/v3/ticker/price?symbol=ETHUSDT"))["price"])
calls=[]
for h,ts in tx.items():
    if len(ts)<3: continue
    # 1 tx で複数プールを回す bot もあるので、宛先ごとに合計して最小の宛先を呼び出し者とみなす
    by=defaultdict(float)
    for to,a,_ in ts: by[to]+=a
    to,a=min(by.items(), key=lambda x:x[1])
    calls.append((h,to,a*px,ts[0][2]))
print("earmark とみられる tx", len(calls), " CRV=$%.3f ETH=$%.0f"%(px,eth))
who=defaultdict(lambda:[0,0.0])
for h,to,usd,_ in calls: who[to][0]+=1; who[to][1]+=usd
tot=sum(v[1] for v in who.values())
print("呼び出し報酬の合計 $%.0f / 30 日、受取人 %d"%(tot,len(who)))
for to,(n,usd) in sorted(who.items(), key=lambda x:-x[1][1])[:8]: print(f"  {to} {n:4d} 回 ${usd:8.0f} ({usd/tot:.0%}) 1 回平均 ${usd/n:.1f}")
us=sorted(c[2] for c in calls); print("1 回の報酬 中央値 $%.2f  10%%点 $%.2f 90%%点 $%.2f"%(st.median(us),us[len(us)//10],us[-len(us)//10-1]))
# ガス: 報酬の大きい順・小さい順から数件ずつ
samp=sorted(calls,key=lambda c:c[2]); samp=samp[:6]+samp[len(samp)//2-3:len(samp)//2+3]+samp[-6:]
print("サンプルの採算 (報酬 / ガス代 / ビルダーへの直接支払いは見ていない):")
for h,to,usd,_ in samp:
    try:
        r=rpc("eth_getTransactionReceipt",[h]); g=int(r["gasUsed"],16)*int(r["effectiveGasPrice"],16)/1e18*eth
        print(f"  報酬 ${usd:8.2f}  ガス ${g:6.2f}  差 ${usd-g:8.2f}  送信者 {r['from'][:10]} → {r['to'][:10]}")
    except Exception as e: print("  receipt err", str(e)[:80])
