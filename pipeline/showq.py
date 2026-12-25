import json,glob,sys
D={}
for f in glob.glob("sq_*.json")+glob.glob("held_*.json"): D.setdefault(f[:-5].split("_1")[0],{}).update(json.load(open(f)))
for q in sys.argv[1:]:
    for m,d in sorted(D.items()):
        R={k:r for k,r in d.items() if q in k}; n=sum(len(r["want"]) for r in R.values())
        if n: print("\n==",q,m,round(sum(sum(r["got"]) for r in R.values())/n,3),"repeats",[r["rep"] for r in R.values() if r["rep"]],"\n  ",[(k.split("@")[0]," ".join(a),"->"," ".join(b)) for k,r in R.items() for a,b in r["ops"]])
