"""Studio treatment. args: lead_raw.wav dblL.wav dblR.wav out.wav   env: CLEAN(dB) AIR(dB) DBL(dB) HALL(dB) CHOIR(dB) LEAD(dB)"""
import half,os,sys,numpy as np,soundfile as sf,parselmouth,librosa
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d,uniform_filter1d,maximum_filter1d
G=lambda k,d: float(os.environ.get(k,d)); sr=44100; db=lambda d:10**(d/20); rd=lambda f: sf.read(f,dtype="float32",always_2d=True)[0]
N,H=2048,512; fr=np.fft.rfftfreq(N,1/sr)
def loud(x): e=np.sqrt(np.mean(x[:len(x)//441*441].reshape(-1,441)**2,1)); return np.sqrt(np.mean(e[e>e.max()*.1]**2))
def clean(x,depth):
    """pull down the fuzz between the voice's harmonics (only while a note is sung, only above 900 Hz); consonants stay untouched"""
    X=librosa.stft(x,n_fft=N,hop_length=H); p=parselmouth.Sound(x.astype(float),sr).to_pitch_ac(time_step=H/sr,pitch_floor=140,pitch_ceiling=750); t=np.arange(X.shape[1])*H/sr; f=p.selected_array["frequency"]; v=np.interp(t,p.xs(),(f>0).astype(float)); g=np.where(f>0,f,np.nan); ok=np.isfinite(g); h=np.interp(t,p.xs()[ok],g[ok])
    v=gaussian_filter1d((v>.9).astype(float),1.5)
    d=np.abs(fr[:,None]/h-np.round(fr[:,None]/h))*h          # Hz away from the nearest harmonic
    w=25+.006*fr[:,None]; m=np.clip((d-w)/(.5*h-w).clip(20),0,1)   # 0 on a harmonic, 1 halfway between
    hi=np.clip((fr[:,None]-900)/600,0,1)*np.clip((9000-fr[:,None])/3000,.35,1)
    P=np.abs(X)**2; hiE=P[(fr>4500)].sum(0)/(P.sum(0)+1e-12); v=v*(gaussian_filter1d((hiE<.12).astype(float),1.0))   # "s" and "t" keep everything
    return librosa.istft(X*10**(-depth*m*hi*v/20),hop_length=H,length=len(x))
def eq(x,pts):
    f=np.array([a for a,_ in pts]); g=np.array([b for _,b in pts]); F=np.interp(np.log(fr+1),np.log(f+1),g); return librosa.istft(librosa.stft(x,n_fft=N,hop_length=H)*10**(F/20)[:,None],hop_length=H,length=len(x))
def comp(x,th,ratio,at=.006,rel=.12):
    e=20*np.log10(np.sqrt(np.maximum(0,uniform_filter1d(x.astype(float)**2,441)))+1e-6)[::64]; o=np.maximum(0,e-th)*(1-1/ratio); y=np.zeros_like(o); s=0; a,b=np.exp(-64/sr/at),np.exp(-64/sr/rel)
    for i,z in enumerate(o): s=(a if z>s else b)*s+(1-(a if z>s else b))*z; y[i]=s
    return x*10**(-np.interp(np.arange(len(x)),np.arange(len(y))*64,y)/20)
def deess(x,lim):
    b=sosfiltfilt(butter(4,[5200,11000],"band",fs=sr,output="sos"),x); e=np.sqrt(np.maximum(0,uniform_filter1d(b.astype(float)**2,300))); r=e[e>1e-5]; T=np.percentile(e[np.abs(e)>1e-4],lim); g=np.minimum(1,(T/(e+1e-9))**.7); return x-b*(1-gaussian_filter1d(g,60))
def excite(x,a):
    """new clean overtones on top, made from the voice's own 2.5-6 kHz"""
    b=sosfiltfilt(butter(4,[2500,6000],"band",fs=sr,output="sos"),x); k=np.sqrt(np.maximum(0,uniform_filter1d(b.astype(float)**2,2205)))+1e-4; y=np.tanh(1.5*b/k)*k; y=y**2/(k)+y*.3; return x+a*sosfiltfilt(butter(4,[6500,16000],"band",fs=sr,output="sos"),y)
def hall(sec,seed,lo,hi,pre):
    r=np.random.default_rng(seed); n=int(sec*1.2*sr); t=np.arange(n)/sr; o=[]
    for c in range(2):
        z=r.standard_normal(n); lowp=sosfilt(butter(1,2500,fs=sr,output="sos"),z); h=z*10**(-3*t/(sec*.55))+lowp*1.6*10**(-3*t/sec); h*=1-np.exp(-t/.03); h=sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),h); o.append(np.r_[np.zeros(int(pre*sr)),h/np.sqrt((h**2).sum())])
    return o
def verb(x,h): return np.stack([fftconvolve(x,k)[:len(x)] for k in h],1)
def up(x,semi):
    s=parselmouth.Sound(x.astype(float),sr); y=parselmouth.praat.call(s,"Change gender",140,750,1.06,0,2**(semi/12),1.0) if False else None; return librosa.effects.pitch_shift(x,sr=sr,n_steps=semi,n_fft=4096)
def voice(x,main=True):
    x=clean(x,G("CLEAN",11)); a=G("AIR",8)
    x=eq(x,[(0,-60),(70,-30),(130,-1),(220,0),(320,-2.5),(480,-2.5),(800,0),(1800,1),(3200,4),(5000,1.5),(7000,-.5),(9500,a*.1),(12000,a),(16000,a),(22050,a)])
    L=loud(x); x=comp(x/L*.1,-24,2.6); x=deess(x,G("ESS",93)); x=excite(x,.12 if main else .05); return x/loud(x)*.1
def pan(x,p): return np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],1)*np.sqrt(2)
if __name__=="__main__":
    from joblib import Parallel,delayed
    R=[rd(f).mean(1) for f in sys.argv[1:4]]; n=min(map(len,R)); R=[r[:n] for r in R]
    A=Parallel(3)(delayed(voice)(r,i==0) for i,r in enumerate(R)); lead,dl,dr=A
    dl=np.roll(dl,int(.011*sr)); dr=np.roll(dr,int(.017*sr)); lo=butter(2,260,"high",fs=sr,output="sos"); dl,dr=[sosfilt(lo,z) for z in (dl,dr)]
    ch=Parallel(2)(delayed(up)(z,12) for z in (dl,dr)); ch=[sosfilt(butter(2,[500,9000],"band",fs=sr,output="sos"),z) for z in ch]
    dbl=(pan(dl,-.75)+pan(dr,.75))*db(G("DBL",-13)); wet=verb(lead,hall(2.4,1,350,11000,.035))*db(G("HALL",-14)); choir=np.stack([verb(ch[0],hall(3.6,2,500,12000,.05))[:,0],verb(ch[1],hall(3.6,5,500,12000,.05))[:,1]],1)*db(G("CHOIR",-19))
    # echo and choir step back while a word is sung and bloom in the gaps
    e=20*np.log10(np.sqrt(np.maximum(0,uniform_filter1d(lead.astype(float)**2,2205)))+1e-5); on=np.clip((e+42)/14,0,1)[::441]; y=np.zeros_like(on); z=0
    for i,q in enumerate(on): z+=(q-z)*(.35 if q>z else .035); y[i]=z
    duck=10**(-G("DUCK",7)*np.interp(np.arange(n),np.arange(len(y))*441,y)/20)[:,None]
    vox=pan(lead,0)+dbl+(wet+choir)*duck
    band=rd("stems/cover_band.wav")[:n]; voc=rd("stems/cover_voc.wav")[:n]; keep=np.load("keep.npy")[:n]; Lc=loud(voc.mean(1)); vox*=Lc/.1*db(G("LEAD",0))
    # band: gentle lift of the highs and real stereo width (mono sum unchanged)
    from scipy.signal import lfilter
    b=band+voc*keep[:,None]; m=eq(b.mean(1),[(0,-20),(35,0),(250,-1),(450,-1),(1500,0),(4000,1.5),(8000,3.5),(12000,5),(22050,5)]); s=sosfilt(butter(2,300,"high",fs=sr,output="sos"),m); q=np.random.default_rng(8)
    k=q.standard_normal(int(.03*sr))*np.exp(-np.arange(int(.03*sr))/(.008*sr)); k/=np.sqrt((k**2).sum()); s=np.r_[np.zeros(300),fftconvolve(s,k)[:n-300]]*db(-9)
    B=np.stack([m+s,m-s],1); mix=B+vox; sf.write(sys.argv[4][:-4]+"_lead.wav",vox.astype(np.float32),sr,subtype="FLOAT"); sf.write(sys.argv[4][:-4]+"_band.wav",B.astype(np.float32),sr,subtype="FLOAT")
    # level: same loudness as the cover, soft limiter so nothing clips
    ref=rd(__import__("os").environ["COVER"]).mean(1); mix*=loud(ref)/loud(mix.mean(1))*db(1.5); pk=maximum_filter1d(np.abs(mix).max(1),441); g=gaussian_filter1d(np.minimum(1,.93/pk),120); mix=np.clip(mix*g[:,None],-.95,.95)
    sf.write(sys.argv[4],mix,sr,subtype="PCM_24"); print(f"done {n/sr:.1f}s, limiter most {20*np.log10(g.min()):.1f} dB")
