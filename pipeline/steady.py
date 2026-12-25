"""Calm a wavy voice without resynthesis. args: in out pitch_amount loud_amount  (0-1)
pitch: moves the playback point to cancel part of the 3-9 Hz wobble on held notes; loudness: evens out part of the 3-9 Hz pulsing there"""
import half,sys,numpy as np,soundfile as sf,parselmouth
from scipy.ndimage import gaussian_filter1d,binary_erosion
from scipy.signal import butter,sosfiltfilt
from scipy.interpolate import CubicSpline
def once(x,sr,pa,la):
    n=len(x); p=parselmouth.Sound(x,sr).to_pitch_ac(time_step=.005,pitch_floor=100,pitch_ceiling=800); h=p.selected_array["frequency"]; t=p.xs(); c=1200*np.log2(np.maximum(h,1)/110); dev=np.zeros(len(h)); W=np.zeros(len(h)); i=0; bp=butter(2,[2.8,10],"band",fs=200,output="sos")
    while i<len(h):
        if h[i]<=0: i+=1; continue
        j=i
        while j<len(h) and h[j]>0 and (j==i or abs(c[j]-c[j-1])<60): j+=1
        if j-i>40:
            q=c[i:j]; k=60; w=sosfiltfilt(bp,np.pad(q,k,mode="reflect",reflect_type="odd"))[k:-k] if j-i>k else sosfiltfilt(bp,np.pad(q,k,mode="edge"))[k:-k]
            g=np.abs(np.gradient(gaussian_filter1d(q,14)))*200; m=gaussian_filter1d(((g<260)).astype(float),6); e=np.clip(np.minimum(np.arange(j-i),np.arange(j-i)[::-1])/12,0,1); dev[i:j]=np.clip(w,-45,45)*m*e; W[i:j]=m*e
        i=max(j,i+1)
    T=np.arange(n)/sr; s=-np.interp(T,t,dev)*pa*np.log(2)/1200; off=np.cumsum(s); u=off[::441]; off-=np.interp(np.arange(n),np.arange(len(u))*441,gaussian_filter1d(u,60)); y=CubicSpline(np.arange(n),x)(np.clip(np.arange(n)+off,0,n-1)) if pa else x.copy()
    if la:
        H=220; m=n//H; L=10*np.log10(gaussian_filter1d((y[:m*H].reshape(m,H)**2).mean(1),2)+1e-9); f=sr/H; w=sosfiltfilt(butter(2,[2.8,10],"band",fs=f,output="sos"),L); g=-np.clip(w,-5,5)*la*np.interp(np.arange(m)/f,t,W); y*=10**(np.interp(np.arange(n),np.arange(m)*H+H/2,g)/20)
    return y
if __name__=="__main__":
    a,o,pa,la=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); x,sr=sf.read(a,always_2d=True); y=once(x.mean(1),sr,pa,la); sf.write(o,np.stack([y,y],1).astype(np.float32),sr,subtype="FLOAT")
