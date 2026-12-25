import sys,glob,numpy as np
from qa_all import ld,f0,pitch,mask
from segs import SEG
c=f0(ld("stems/cover_voc.wav")); m=mask(len(c))
for p in sys.argv[1:]:
    for f in sorted(glob.glob(p)):
        v=f.replace("\\","/").split("/")[-1].split("_")[0]; a=round(SEG[v][0]*100); b=f0(ld(f)); n=min(len(b),len(c)-a); r=pitch(c[a:a+n],b[:n],m[a:a+n]); print(f[-22:],"notes %.2f both %.2f"%r[:2])
