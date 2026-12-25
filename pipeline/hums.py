"""Where does a take make sound while the cover's singer is silent (stray 'mmm's)? args: takes"""
import sys,numpy as np,soundfile as sf
from segs import SEG
c=sf.read("stems/cover_voc.wav",dtype="float32")[0].mean(1); sr=44100; H=882
L=lambda x:20*np.log10(np.sqrt(np.mean(x[:len(x)//H*H].reshape(-1,H)**2,1))+1e-6)
for f in sys.argv[1:]:
    v=f.split("/")[-1].split("_")[0]; a=SEG[v][0]; x=sf.read(f,dtype="float32",always_2d=True)[0].mean(1); y=c[int(a*sr):int(a*sr)+len(x)]; A,B=L(x),L(y); A-=np.percentile(A,95); B-=np.percentile(B,95); o=(A>-24)&(B<-34); r=[]; s=None
    for i,q in enumerate(np.r_[o,False]):
        if q and s is None: s=i
        if not q and s is not None:
            if i-s>=6: r.append((round(a+s*.02,2),round(a+i*.02,2)))
            s=None
    print(f.split("/")[-1][:-4],r)
