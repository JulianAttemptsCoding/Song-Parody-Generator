"""Gentle repair with no vocoder. args: in out [amount 0-1] [cents]
1) hoarse: on steady voiced moments, blend each instant with the pitch cycle before and after it, which keeps the tone and averages away rasp
2) autotune: a tiny slow vibrato + drift on long flat notes, made by moving the playback point (no resynthesis)"""
import half,sys,numpy as np,soundfile as sf,parselmouth
from scipy.ndimage import gaussian_filter1d,minimum_filter1d
def repair(x,sr,amt=.6,cents=14):
    n=len(x); p=parselmouth.Sound(x,sr).to_pitch_ac(time_step=.005,pitch_floor=100,pitch_ceiling=800); h=p.selected_array["frequency"]; t=p.xs(); v=(h>0).astype(float)
    c=1200*np.log2(np.maximum(h,1)/110); d=np.abs(np.gradient(gaussian_filter1d(np.where(h>0,c,0),2))/.005); st=((v>0)&(d<900)).astype(float); st=gaussian_filter1d(minimum_filter1d(st,5),3)
    T=np.arange(n)/sr; hf=np.interp(T,t[h>0],h[h>0]); w=np.interp(T,t,st)*amt; per=sr/hf; i=np.arange(n,dtype=float)
    def at(z): z=np.clip(z,0,n-2); k=z.astype(int); f=z-k; a,b,c_,e=(x[np.clip(k+q,0,n-1)] for q in (-1,0,1,2)); return b+.5*f*(c_-a+f*(2*a-5*b+4*c_-e+f*(3*(b-c_)+e-a)))
    y=x*(1-w/2)+(at(i-per)+at(i+per))*w/4
    if cents:
        r=np.random.default_rng(5); flat=np.zeros(len(h)); a=0
        while a<len(h):
            if not v[a]: a+=1; continue
            b=a
            while b<len(h) and v[b] and (b==a or abs(c[b]-c[b-1])<60): b+=1
            L=b-a
            if L>50: u=np.arange(L)*.005; amp=np.clip((u-.12)/.25,0,1)*np.clip((u[-1]-u)/.08,0,1); flat[a:b]=amp*(np.sin(2*np.pi*np.cumsum(5.4+gaussian_filter1d(r.standard_normal(L),40)*4)*.005)+gaussian_filter1d(r.standard_normal(L),25)*5)
            a=max(b,a+1)
        dev=np.interp(T,t,gaussian_filter1d(flat,3))*cents*np.log(2)/1200; off=np.cumsum(dev); k=int(sr*.5); base=gaussian_filter1d(off[::441],60); off-=np.interp(i,np.arange(len(base))*441,base); x2=x; x=y; y=at(i+off)
    return y.astype(np.float32)
if __name__=="__main__":
    a,o=sys.argv[1:3]; x,sr=sf.read(a,always_2d=True); y=repair(x.mean(1),sr,float(sys.argv[3]) if len(sys.argv)>3 else .6,float(sys.argv[4]) if len(sys.argv)>4 else 14); sf.write(o,y,sr,subtype="FLOAT")
