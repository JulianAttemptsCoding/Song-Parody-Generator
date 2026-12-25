"""Raspiness: fast loudness flutter (35-120 Hz) of the 1-5 kHz voice band, and energy halfway between harmonics (growl). Lower = smoother. arg: glob or file ; whole-song files are cut per verse"""
import sys,glob,json,numpy as np,soundfile as sf,parselmouth
from scipy.signal import butter,sosfiltfilt,hilbert,resample_poly
from joblib import Parallel,delayed
from segs import SEG
sr=44100
def rasp(x):
    p=parselmouth.Sound(x.astype(float),sr).to_pitch_ac(time_step=.01,pitch_floor=140,pitch_ceiling=750); t=p.xs(); h=p.selected_array["frequency"]; ok=h>0
    e=np.abs(hilbert(sosfiltfilt(butter(4,[1000,5000],"band",fs=sr,output="sos"),x))); e=resample_poly(e,1,40); r=sr/40; m=sosfiltfilt(butter(3,[35,120],"band",fs=r,output="sos"),e); b=sosfiltfilt(butter(2,20,fs=r,output="sos"),e)
    i=(t*r).astype(int); W=int(.03*r); F=[]; Gr=[]; w=np.hanning(4096)
    for k in np.flatnonzero(ok):
        if k<4 or k>len(ok)-5 or not ok[k-4:k+5].all(): continue
        a=i[k]; 
        if a<W or a+W>len(e): continue
        F.append(np.sqrt(np.mean(m[a-W:a+W]**2))/(np.mean(b[a-W:a+W])+1e-9))
        s=int(t[k]*sr)-2048
        if s>=0 and s+4096<=len(x) and k%2==0:
            Q=np.abs(np.fft.rfft(x[s:s+4096]*w))**2; f=np.fft.rfftfreq(4096,1/sr); c=f/h[k]; z=(f>200)&(f<3000); d=np.abs(c-np.round(c)); Gr.append(10*np.log10(Q[z&(d>.42)].mean()/Q[z&(d<.1)].mean()+1e-12))
    return np.median(F),np.percentile(F,85),np.median(Gr)
def one(n,x): return n,rasp(x)
if __name__=="__main__":
    J=[]
    for g in sys.argv[1:]:
        for f in sorted(glob.glob(g)):
            x=sf.read(f,dtype="float32",always_2d=True)[0].mean(1); s=f.replace("\\","/").split("/")[-1][:-4]
            if len(x)>100*sr: J+=[(f"{v}  {s}",x[int(a*sr):int(b*sr)]) for v,(a,b,_,_) in SEG.items()]
            else: J.append((s.replace("_3.0_0.5"," "),x))
    R=Parallel(6)(delayed(one)(*j) for j in J); json.dump({n:list(map(float,r)) for n,r in R},open("rasp.json","w"))
    for n,(a,b,c) in sorted(R): print(f"{n:26s} flutter {a:.3f}  worst {b:.3f}  growl {c:.1f}")
