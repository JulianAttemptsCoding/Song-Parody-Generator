"""Real line starts from the separated singer -> onsets.json (run once)"""
import half
import json,numpy as np
from qa_all import ld,level
from segs import SEG
v=20*np.log10(level(ld("stems/cover_voc.wav"))+1e-5); on=v>np.percentile(v,95)-24; O={}
for s,(a,b,o,n) in SEG.items():
    t=[x for x,_ in o]+[b]; O[s]=[]
    for k,x in enumerate(t[:-1]):
        i=int(x*100); r=i
        if not on[i:i+35].all():                       # voice not already going: move to where it really comes in
            c=[p for p in range(max(1,i-10),int(t[k+1]*100)-20) if on[p] and not on[p-1] and on[p:p+8].all()]
            if c and c[0]-i<170: r=c[0]
        O[s].append(round(r/100,2))
    print(s," ".join(f"{x}->{y}" for x,y in zip(t,O[s])))
json.dump(O,open("onsets.json","w"))
