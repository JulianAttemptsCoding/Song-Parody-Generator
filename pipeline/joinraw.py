"""Join chosen takes line by line over the cover's real band. args: plan.json out.wav [t0 t1]
plan: {"V1":["take name for line 0", ...], ...}. Cuts at the quietest moment around each line start; every take is levelled to the cover's singer first."""
import half
import sys,json,numpy as np,soundfile as sf
from segs import SEG
P=json.load(open(sys.argv[1])); ONS=json.load(open("onsets.json")); rd=lambda f: sf.read(f,dtype="float32",always_2d=True)
band,sr=rd("stems/cover_band.wav"); voc,_=rd("stems/cover_voc.wav"); n=min(len(band),len(voc)); band,voc=band[:n],voc[:n]; lead=np.zeros_like(band); keep=np.ones(n,np.float32); H=441
def env(x): m=len(x)//H; return np.sqrt(np.mean(x[:m*H].reshape(m,H,-1)**2,axis=(1,2)))+1e-6
def loud(x): e=env(x); return np.sqrt(np.mean(e[e>e.max()*.1]**2))
def fade(x,a,b): x=x.copy(); a and x[:a].__imul__(np.linspace(0,1,a)[:,None]); b and x[-b:].__imul__(np.linspace(1,0,b)[:,None]); return x
rep=[]
for v,names in P.items():
    a,b=SEG[v][:2]; i=int(a*sr); T={}
    for t in set(names):
        y,_=rd(f"takes/{t}.wav"); y=np.repeat(y,2,1) if y.shape[1]==1 else y; T[t]=y*(loud(voc[i:i+len(y)])/loud(y))
    q=min(min(map(len,T.values())),n-i); cut=[0]
    for k in range(1,len(names)):
        A,B=T[names[k-1]],T[names[k]]; c=int(({("BR2",1):156.55}.get((v,k),ONS[v][k])-a)*100); lo,hi=max(cut[-1]//H+20,c-55),min(q//H-1,c+25); e=np.maximum(env(A[:q]),env(B[:q]))[lo:hi]
        j=lo+int(e.argmin()); cut.append(j*H)
        if names[k]!=names[k-1]: rep.append(f"{v}.{k} cut {a+j/100:.2f}s level {20*np.log10(e.min()/loud(voc[i:i+q])):.0f} dB")
    cut.append(q); out=np.zeros((q,2),np.float32); X=1102; s=0
    while s<len(names):                          # one run of lines from the same take = one untouched piece
        r=s
        while r+1<len(names) and names[r+1]==names[s]: r+=1
        p0=max(0,cut[s]-X//2) if s else 0; p1=min(q,cut[r+1]+X//2) if r+1<len(names) else q
        out[p0:p1]+=fade(T[names[s]][p0:p1],X,X); s=r+1
    lead[i:i+q]+=out; F=1323; keep[i:i+q]=0; keep[max(0,i-F):i]*=np.linspace(1,0,min(F,i)); e=min(n,i+q+F); keep[i+q:e]*=np.linspace(0,1,F)[:e-i-q]
sf.write(sys.argv[2],lead,sr,subtype="FLOAT"); np.save("keep.npy",keep); print("\n".join(rep))
