"""Score every take line by line, averaged over the models. args: name filter. prints best takes per line"""
import json,glob,sys,re,numpy as np
from syl import LY,plain
FA=[json.load(open(f"fa_old_{m}.json")) for m in("small.en","base.en")]
D=[json.load(open(f)) for f in sorted(glob.glob("sq_*.json"))]
def lines(v,f):
    """per line: words heard, repeats/extra, timing error vs the cover measured by the same aligner"""
    out=[]; rs=[d[f] for d in D if f in d and "got" in d[f]]
    if not rs: return None
    from strictnorm import norm
    k=kw=0
    for li,(o,n) in enumerate(LY[v]):
        nw=len(norm(plain(n))); raw=len(plain(n).split()); g=np.mean([np.mean(r["got"][k:k+nw]) for r in rs]); last=li==len(LY[v])-1
        x=np.mean([sum(max(1,len(w)) for i,w in r["ins"] if k<i<=k+nw or (i==k==0)) for r in rs]); late=[]
        for r in rs:
            if r["late"]: late.append([t for _,t in r["late"][kw+1:kw+raw]])
        tm=float(np.median(np.abs(np.median(late,0)))) if late and len(late[0]) else 0.; pr=np.mean([np.mean(r["pr"][kw:kw+raw]) for r in rs if r["late"]] or [0])
        out.append((g,x,tm,float(pr))); k+=nw; kw+=raw
    return out
def value(t): g,x,tm,pr=t; return g*1.0+.35*pr-.35*min(x,2)-.5*max(0,tm-.1)
if __name__=="__main__":
    flt=sys.argv[1:]; fs=sorted({f for d in D for f in d if "@" not in f and (not flt or any(z in f for z in flt))})
    for v in LY:
        S={f.split("/")[-1][len(v)+1:-4]:lines(v,f) for f in fs if f.split("/")[-1].startswith(v+"_")}; S={a:b for a,b in S.items() if b}
        for li,(o,n) in enumerate(LY[v]):
            b=sorted(S,key=lambda a:-value(S[a][li]))[:4]; print(f"{v}.{li} {plain(n)[:44]:44s}"," | ".join(f"{a.replace('_3.0_0.5','')} {S[a][li][0]:.0%} x{S[a][li][1]:.1f} {S[a][li][2]:.2f}s p{S[a][li][3]:.2f}" for a in b))
        T=sorted(S,key=lambda a:-sum(value(z) for z in S[a]))[:3]; print("   whole:"," | ".join(f"{a.replace('_3.0_0.5','')} {np.mean([value(z) for z in S[a]]):.2f}" for a in T))
