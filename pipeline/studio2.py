"""Simple, clean mix: the cover's own band untouched + smooth voice + soft steady hall. args: lead_raw.wav out.wav   env CLEAN AIR HALL(dB) SEC LEAD WIDE"""
import half,sys,numpy as np,soundfile as sf
from studio import G,sr,db,rd,loud,clean,eq,comp,hall,verb
from scipy.ndimage import gaussian_filter1d,maximum_filter1d,uniform_filter1d
from scipy.signal import butter,sosfiltfilt
def soft_s(x):
    """tame only the sharp s/t bursts, slowly enough that it can't flutter"""
    b=sosfiltfilt(butter(3,[5000,12000],"band",fs=sr,output="sos"),x); e=np.sqrt(np.maximum(0,uniform_filter1d(b.astype(float)**2,882))); T=np.percentile(e[e>1e-5],95); return x-b*(1-gaussian_filter1d(np.minimum(1,(T/(e+1e-9))**.8),441))
def voice2(x):
    a=G("AIR",4); x=clean(x,G("CLEAN",8))
    x=eq(x,[(0,-60),(70,-30),(130,-1),(220,0),(350,-1.5),(700,0),(1800,1.2),(3000,4),(5000,3),(8000,a*.7),(12000,a),(22050,a)]); x=x/loud(x)*.1; x=soft_s(comp(x,-22,1.8,.02,.25)); return x/loud(x)*.1
if __name__=="__main__":
    band=rd("stems/cover_band.wav"); voc=rd("stems/cover_voc.wav"); keep=np.load("keep.npy"); x=rd(sys.argv[1]).mean(1); n=min(len(x),len(band),len(keep)); band,voc,keep,x=band[:n],voc[:n],keep[:n],x[:n]
    lead=voice2(x); h=hall(G("SEC",2.2),11,300,7500,.03); wet=verb(sosfiltfilt(butter(2,5000,fs=sr,output="sos"),lead),h)*db(G("HALL",-13))
    k=loud(voc.mean(1))/.1*db(G("LEAD",0)); vox=(np.stack([lead,lead],1)+wet)*k; B=band+voc*keep[:,None]
    sf.write(sys.argv[2][:-4]+"_dry.wav",(lead*k).astype(np.float32),sr,subtype="FLOAT"); sf.write(sys.argv[2][:-4]+"_lead.wav",vox.astype(np.float32),sr,subtype="FLOAT")
    mix=B+vox; pk=maximum_filter1d(np.abs(mix).max(1),2205); g=gaussian_filter1d(np.minimum(1,.93/pk),882); mix=mix*g[:,None]; mix*=min(1,.97/np.abs(mix).max()); sf.write(sys.argv[2],mix,sr,subtype="PCM_24"); print(f"done, limiter most {20*np.log10(g.min()):.1f} dB")
