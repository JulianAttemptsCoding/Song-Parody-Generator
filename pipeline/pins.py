"""Turn the cover's word times + syllabified lyrics into phrase pins and syllable targets."""
import json,statistics as st
from syl import LY,syls,plain
D=[json.load(open(f"fa_old_{m}.json")) for m in("small.en","base.en","small")]; ONS=json.load(open("onsets.json"))
# read off the actual notes where the word aligner was vague
FIX={('BR1',3):[76.45,77.42,77.71,78.43,79.0,79.72,80.57,81.0],('BR2',0):[152.28,152.62,152.99,154.06,154.75,155.04,155.45]}
PIN={}; TGT={}
for v,L in LY.items():
    ws=[st.median(d[v][i][1] for d in D) for i in range(len(D[0][v]))]; k=0; PIN[v]=[]; TGT[v]=[]
    counts=[o for o,_ in L]; starts=[]
    for li,c in enumerate(counts):
        starts.append([ONS[v][li]]+ws[k+1:k+len(c)]); k+=len(c)
    for s in starts:
        if len(s)>1 and s[0]>s[1]-.12: s[0]=s[1]-.3
    for li,(o,n) in enumerate(L):
        s=starts[li]; end=starts[li+1][0] if li+1<len(L) else s[-1]+.9
        T=[]
        for i,(t,c) in enumerate(zip(s,counts[li])):
            nx=s[i+1] if i+1<len(s) else min(end,t+.42*c)
            T+=[t+(nx-t)*j/c for j in range(c)]
        if (v,li) in FIX: T=FIX[v,li]
        assert all(b>a for a,b in zip(T,T[1:])),(v,o,T)
        j=0; parts=n.split("/")
        for q,ph in enumerate(parts): PIN[v].append((round(T[j],2),plain(ph),q==len(parts)-1)); j+=len(syls(ph))
        j=0
        for w in n.replace("/"," ").split(): TGT[v].append((w.replace("-",""),round(T[j],2))); j+=len(w.split("-"))
json.dump(PIN,open("pins.json","w")); json.dump(TGT,open("targets.json","w"))
for v in PIN: print(v," | ".join(f"{t} {p}" for t,p,_ in PIN[v]))
