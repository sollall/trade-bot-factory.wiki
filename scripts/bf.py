import json, urllib.request, statistics as st
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"user-agent":"research"}), timeout=20))
rows=[]; before=None
for _ in range(8):
    u="https://api.bitflyer.com/v1/getfundingratehistory?product_code=FX_BTC_JPY&count=500"+(f"&before={before}" if before else "")
    try: r=get(u)
    except Exception as e: print("err",e); break
    if not r: break
    rows+=r
    if "id" not in r[-1]: break
    before=r[-1]["id"]
print("件数",len(rows), rows[-1]["settlement_date"],"〜",rows[0]["settlement_date"], "keys",list(rows[0]))
x=[r["rate"] for r in rows]
n=len(x); days=n/3
print("平均/回 %.4f%%  年率 %.1f%%  正の割合 %.0f%%  最小 %.3f%% 最大 %.3f%%" % (st.mean(x)*100, st.mean(x)*3*365*100, sum(v>0 for v in x)/n*100, min(x)*100, max(x)*100))
print("正の回だけ受け取る(現物買い+CFD売り)年率 %.1f%% / 負の回だけ受け取る(CFD買い)年率 %.1f%%" % (sum(v for v in x if v>0)/days*365*100, -sum(v for v in x if v<0)/days*365*100))
by={}
for r in rows: by.setdefault(r["settlement_date"][:7],[]).append(r["rate"])
print("月ごとの年率%:", " ".join(f"{m[2:]}:{st.mean(v)*3*36500:+.0f}" for m,v in sorted(by.items())))
xs=x[::-1]; print("自己相関(1回前) %.2f" % st.correlation(xs[:-1],xs[1:]))
t=get("https://api.bitflyer.com/v1/ticker?product_code=FX_BTC_JPY"); s=get("https://api.bitflyer.com/v1/ticker?product_code=BTC_JPY")
print("CFD/現物 乖離 %.2f%%" % ((t["ltp"]/s["ltp"]-1)*100), "CFD 出来高(24h BTC)", t.get("volume_by_product"))
