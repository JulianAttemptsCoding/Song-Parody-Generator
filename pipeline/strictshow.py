"""args: filter... -> average over models"""
import json,sys,numpy as np,glob
D={m:json.load(open(m)) for m in glob.glob("sq_*.json")}; fs=sorted({f for d in D.values() for f in d if any(a in f for a in sys.argv[1:])})
first={"Teebo"}
for f in fs:
    r=[d[f] for d in D.values() if f in d]; L=[x["late"] for x in r if x["late"]]
    z=[(L[0][i][0],float(np.median([l[i][1] for l in L]))) for i in range(len(L[0]))] if L else []; off=np.array([abs(t) for _,t in z]) if z else np.array([9.])
    print(f"{f.split('/')[-1]:30s} words {np.mean([x['words'] for x in r]):.0%} conf {np.mean([x['conf'] for x in r]):.2f} timing med {np.median(off):.2f}s off>.25s: {[(w,round(t,2)) for w,t in z if abs(t)>.25]} REPEATS {[x['rep'] for x in r if x['rep']]}")
    if "-v" in sys.argv: print("     ",*[[(" ".join(a),"->"," ".join(b)) for a,b in x["ops"]] for x in r],sep="\n      ")
