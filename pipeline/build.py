"""args: plan.json lead_out.wav amount cents. joins, removes hums before Tibo, reuses verse 2's opening for verse 1, gentle repair"""
import sys,subprocess,soundfile as sf,numpy as np
from human import repair
pl,o,am,ce=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); subprocess.run([sys.executable,"joinraw.py",pl,o],check=True)
x,sr=sf.read(o,dtype="float32"); H=441; T=lambda t:int(t*sr)
def dip(a,b): y=x[T(a):T(b)].mean(1); e=[np.mean(y[i:i+882]**2) for i in range(0,len(y)-882,H)]; return a+(int(np.argmin(e))+1)*H/sr
def gate(a,c): f=T(.03); x[T(a):T(c)-f]=0; x[T(c)-f:T(c)]*=np.linspace(0,1,f)[:,None]
g1,g2=dip(38.45,38.72),dip(174.15,174.45); gate(37.0,g1); gate(173.0,g2)
d=22.92; e=dip(40.25,40.55); p=x[T(38.4):T(e)].copy(); f=T(.03); p[-f:]*=np.linspace(1,0,f)[:,None]; c=max(e-d,dip(17.38,17.68)); g=T(.02); s=T(38.4-d); x[T(14.0):T(c)]=0; x[T(c):T(c)+g]*=np.linspace(0,1,g)[:,None]; x[s:s+len(p)]+=p
print("gates",round(g1,2),round(g2,2),"opening ends",round(e-d,2),"next",round(c,2)); 
i,j=T(46.2),T(dip(47.0,47.25)); r=T(.03); x[i:i+r]*=np.linspace(1,0,r)[:,None]; x[i+r:j]=0; x[j:j+r]*=np.linspace(0,1,r)[:,None]   # second yippee
# verse 3 opening: same phrase from another take of verse 2
q,_=sf.read("takes/V2_71_3.0_0.5r1m-lg16.wav",dtype="float32",always_2d=True); q=np.repeat(q.mean(1)[:,None],2,1); lv=lambda z:np.sqrt((z**2).mean()); D=45.3
def dq(a,b): y=q[T(a-38):T(b-38)].mean(1); e=[np.mean(y[i:i+882]**2) for i in range(0,len(y)-882,H)]; return a+(int(np.argmin(e))+1)*H/sr
a0,a1=dq(38.45,38.75),dq(40.2,40.55); w=q[T(a0-38):T(a1-38)].copy(); w*=lv(p)/lv(w)*.98; w[:r]*=np.linspace(0,1,r)[:,None]; w[-r:]*=np.linspace(1,0,r)[:,None]; c3=dip(85.6,86.05); x[T(81.9):T(c3)]=0; x[T(c3):T(c3)+r]*=np.linspace(0,1,r)[:,None]; s3=T(a0+D); x[s3:s3+len(w)]+=w; print("verse 3 opening",round(a0+D,2),round(a1+D,2),"next",round(c3,2))
# settle each phrase onto the cover singer's pitch as a whole (tiny speed nudge around the phrase middle, note shapes untouched)
import parselmouth
from scipy.ndimage import maximum_filter1d
m=x.mean(1); V=sf.read("stems/cover_voc.wav",dtype="float32")[0].mean(1); g=np.arange(0,len(m)/sr-.05,.01); f0=lambda z:np.nan_to_num(np.array([pp.get_value_at_time(t) for t in g])) if (pp:=parselmouth.Sound(z,sr).to_pitch_ac(time_step=.01,pitch_floor=100,pitch_ceiling=800)) else 0
A,B=f0(m),f0(V[:len(m)]); on=np.array([np.abs(m[T(t):T(t)+441]).max()>.003 for t in g]); on=maximum_filter1d(on.astype(int),15); ed=np.flatnonzero(np.diff(np.r_[0,on,0])); out=np.zeros_like(m); L=[]
for k0,k1 in zip(ed[::2],ed[1::2]):
    i0,i1=T(g[k0]),min(len(m),T(g[min(k1,len(g)-1)])+441); ok=(A[k0:k1]>0)&(B[k0:k1]>0); e=1200*np.log2(np.maximum(A[k0:k1],1)/np.maximum(B[k0:k1],1)); e=e[ok&(np.abs(e)<130)]; c=float(np.clip(-np.median(e),-35,35)) if len(e)>30 else 0; L.append((round(g[k0],1),round(c)))
    ra=2**(c/1200); n=i1-i0; mid=n/2; z=mid+(np.arange(n)-mid)*ra; seg=np.interp(np.clip(z,0,n-1),np.arange(n),m[i0:i1])
    if abs(c)>1:
        from scipy.interpolate import CubicSpline; seg=CubicSpline(np.arange(n),m[i0:i1])(np.clip(z,0,n-1))*((z>=0)&(z<=n-1)); fl=220; seg[:fl]*=np.linspace(0,1,fl); seg[-fl:]*=np.linspace(1,0,fl)
    out[i0:i1]=seg
print("nudges (time, cents)",L); x=np.stack([out,out],1).astype(np.float32); y=repair(x.mean(1),sr,am,ce) if am or ce else x.mean(1); sf.write(o,np.stack([y,y],1),sr,subtype="FLOAT")
