"""Every check on a finished song, compared with your cover. Works on the SEPARATED singer and band, not the whole mix.
args: name mixfile   (needs stems/<name>_voc.wav, stems/<name>_band.wav and stems/cover_*)"""
import half
import sys,json,numpy as np,soundfile as sf,parselmouth
from scipy.signal import resample_poly
from scipy.ndimage import gaussian_filter1d,median_filter
from timeline import T
from verses import V
R=22050
def ld(f):
    x,r=sf.read(f,dtype="float32",always_2d=True); x=x.mean(1)
    return resample_poly(x,1,2) if r==44100 else resample_poly(x,147,320) if r==48000 else x
def f0(x):
    s=parselmouth.Sound(x.astype(float),R); p=s.to_pitch_ac(time_step=.01,pitch_floor=140,pitch_ceiling=750,voicing_threshold=.5,octave_jump_cost=.6); t=p.xs(); h=p.selected_array["frequency"]
    o=np.full(int(len(x)/R*100)+1,np.nan); i=np.round(t*100).astype(int); k=(h>0)&(i<len(o)); o[i[k]]=69+12*np.log2(h[k]/440); return o
def level(x): n=R//100; m=len(x)//n; return np.sqrt((x[:m*n].reshape(m,n)**2).mean(1)+1e-12)
def pitch(a,b,m,tol=.6):
    """share of the cover's sung frames where the new singer is on the same note (40 ms leeway)"""
    n=min(len(a),len(b),len(m)); a,b,m=a[:n],b[:n],m[:n]; ref=m&~np.isnan(a); best=np.full(n,99.)
    for s in range(-4,5):
        d=np.abs(np.roll(b,s)-a); best=np.fmin(best,np.where(np.isnan(d),99,d))
    both=ref&~np.isnan(b); oc=np.abs((np.nan_to_num(b-a)+6)%12-6)
    return (best[ref]<=tol).mean(),(best[both]<=tol).mean(),(oc[both]<=tol).mean()
def chroma(x):
    N=4096;H=2205; w=np.hanning(N); S=np.abs(np.stack([np.fft.rfft(x[i:i+N]*w) for i in range(0,len(x)-N,H)])); f=np.fft.rfftfreq(N,1/R); k=(f>60)&(f<2000); pc=(np.round(69+12*np.log2(f[k]/440))%12).astype(int)
    C=np.stack([S[:,k][:,pc==i].sum(1) for i in range(12)],1); C=np.log1p(C); C-=C.mean(1,keepdims=True); on=np.maximum(np.diff(np.log1p(S),axis=0),0).mean(1); return C,on
def mask(L):
    m=np.zeros(L,bool)
    for s,e in T: m[int(float(s.split()[0])*100):int(e*100)]=True
    return m
def main(name,mix):
    cv,nv,cb,nb=[ld(f"stems/{q}.wav") for q in ("cover_voc",name+"_voc","cover_band",name+"_band")]; out={}
    a,b=f0(cv),f0(nv); m=mask(len(a)); p=pitch(a,b,m); out["melody_notes_right"],out["melody_when_both_sing"],out["melody_ignoring_octave"]=map(float,p)
    out["melody_by_verse"]={v:round(float(pitch(a,b,m&(np.arange(len(m))>=x*100)&(np.arange(len(m))<y*100))[0]),2) for v,x,y,_ in V}
    out["melody_chance"]=float(pitch(np.roll(a,3700),b,np.roll(m,3700))[0])
    la,lb=[gaussian_filter1d(20*np.log10(level(q)+1e-4),6) for q in (cv,nv)]; n=min(len(la),len(lb),len(m)); out["phrasing_match"]=float(np.corrcoef(la[:n][m[:n]|(np.roll(m,60)[:n])],lb[:n][m[:n]|(np.roll(m,60)[:n])])[0,1])
    (c1,o1),(c2,o2)=chroma(cb),chroma(nb); n=min(len(c1),len(c2)); out["band_chords"]=float(((c1[:n]*c2[:n]).sum(1)/(np.linalg.norm(c1[:n],axis=1)*np.linalg.norm(c2[:n],axis=1)+1e-9)).mean()); out["band_rhythm"]=float(np.corrcoef(o1[:n-1],o2[:n-1])[0,1])
    M=m[:min(len(m),len(cv)//220,len(nv)//220)]; q=lambda v,d:20*np.log10(np.sqrt((v**2).mean())/np.sqrt((d**2).mean())); idx=np.repeat(M,220); g=lambda z:z[:len(idx)][idx[:len(z)]]
    out["singer_vs_band_dB"],out["cover_singer_vs_band_dB"]=float(q(g(nv),g(nb))),float(q(g(cv),g(cb)))
    x,r=sf.read(mix,always_2d=True); out["seconds"]=len(x)/r; out["peak"]=float(np.abs(x).max()); out["clipped"]=int((np.abs(x)>=.999).sum())
    json.dump(out,open(f"stems/{name}_qa.json","w"),indent=1); print(name,json.dumps({k:round(v,3) if isinstance(v,float) else v for k,v in out.items()}),flush=True)
if __name__=="__main__":
    for i in range(1,len(sys.argv),2): main(sys.argv[i],sys.argv[i+1])
