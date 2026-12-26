"""Cut a small MP3 for a listening model. args: out.mp3 start end file [file2 ...]
Several files are played one after another (same passage, matched loudness, 0.8 s silence between) for A/B listening. Times in seconds."""
import sys,numpy as np,soundfile as sf
out,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); P=[]; R=None
for f in sys.argv[4:]:
    r=sf.info(f).samplerate; R=R or r; assert r==R,"files need the same sample rate"
    x,_=sf.read(f,start=int(a*r),stop=int(b*r),dtype="float32",always_2d=True); x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1)
    x=x*(.1/max(1e-6,np.sqrt((x**2).mean()))); x=x*min(1,.95/np.abs(x).max()); n=int(.02*r); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]
    print(f"{sum(map(len,P))/R:5.1f}s  {f} {a:g}-{b:g}s"); P+=[x,np.zeros((int(.8*r),2),"float32")]
sf.write(out,np.concatenate(P[:-1]),R,format="MP3",subtype="MPEG_LAYER_III")
import os; print(out,os.path.getsize(out)//1024,"KB")
