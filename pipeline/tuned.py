"""Autotune + hoarseness signs, per file. Compare with real singing. args: files
wobble = pitch movement inside held notes (cents, natural 15-40); snap = share of held-note time within 10 cents of one flat line; glide = median note-change time (ms, autotune = short)
HNR = clean tone vs breath/noise (dB, higher = clearer) split by low/high notes; sub = energy halfway between harmonics (dB, hoarse = high)"""
import half,sys,numpy as np,soundfile as sf,parselmouth
from scipy.ndimage import median_filter,gaussian_filter1d
def go(f,a=0,b=None):
    x,sr=sf.read(f,always_2d=True); x=x.mean(1)[int(a*sr):int(b*sr) if b else None]; s=parselmouth.Sound(x,sr)
    p=s.to_pitch_ac(time_step=.005,pitch_floor=100,pitch_ceiling=800,very_accurate=False); h=p.selected_array["frequency"]; t=p.xs(); v=h>0; c=np.where(v,1200*np.log2(np.maximum(h,1)/110),np.nan)
    H=s.to_harmonicity_cc(time_step=.005,minimum_pitch=100); hn=np.array([H.get_value(z) or np.nan for z in t]); hn[hn<-50]=np.nan
    wob=[];snap=[];gl=[];i=0;n=len(c)
    while i<n:
        if not v[i]: i+=1; continue
        j=i
        while j<n and v[j] and (j==i or abs(c[j]-c[j-1])<120): j+=1
        q=c[i:j]
        if len(q)>30:
            m=median_filter(q,31); d=np.abs(np.gradient(gaussian_filter1d(q,2))/.005); st=d<400
            for k in range(0,len(q)-40,20):
                w=q[k:k+40]; w=w-np.polyval(np.polyfit(np.arange(40),w,1),np.arange(40))
                if np.ptp(m[k:k+40])<70: wob.append(w.std()); snap.append(np.mean(np.abs(q[k:k+40]-np.median(q[k:k+40]))<10))
            mv=np.r_[False,d>700,False]; e=np.flatnonzero(np.diff(mv.astype(int))); gl+=[(z-y)*5 for y,z in zip(e[::2],e[1::2]) if abs(q[min(z,len(q)-1)]-q[y])>80]
        i=j
    lo=v&(h<200); mi=v&(h>=200)&(h<280); hi=v&(h>=280); med=lambda m: f"{np.nanmedian(hn[m]):5.1f} ({100*m.sum()/v.sum():2.0f}%)" if m.sum()>50 else "   -       "
    print(f"{f.split('/')[-1][:26]:26} pitch {np.percentile(h[v],10):3.0f}/{np.median(h[v]):3.0f}/{np.percentile(h[v],90):3.0f}  wobble {np.median(wob):5.1f}  snap {np.mean(snap):.2f}  glide {np.median(gl) if gl else 0:3.0f}ms n{len(gl)}  HNR <200Hz {med(lo)}  200-280 {med(mi)}  >280 {med(hi)}",flush=True)
if __name__=="__main__":
    for f in sys.argv[1:]: go(f)
