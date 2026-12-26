"""After remix.sh astra_selected plan_astra.json, run with env.sh's Python."""
import half, sys, numpy as np, soundfile as sf
from studio import rd, sr, db, verb, hall, butter, sosfiltfilt
from steady import once
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
name='songs/astra_'+sys.argv[1]
lead=rd('songs/astra_selected_dry.wav')[:,0].copy()
n=len(lead)
band=rd('stems/cover_band.wav')[:n]
voc=rd('stems/cover_voc.wav')[:n]
keep=np.load('keep.npy')[:n]
def span(a,b,f=.03):
    s=slice(round(a*sr),round(b*sr))
    u=np.arange(s.stop-s.start)
    return s,np.minimum(1,np.minimum(u,u[::-1])/(sr*f))
def restore(a,b,level=1):
    s,w=span(a,b)
    keep[s]+=level*w*(1-keep[s])
def down(a,b,level=0,f=.03):
    s,w=span(a,b,f)
    lead[s]*=1-(1-level)*w
# Unaccompanied backing answers in the supplied vocal stem
for a,b in [(14.49,15.63),(23.2,23.97),(37.91,38.56),(46.25,47.15),
            (82.27,83.88),(173.82,174.09),(181.73,182.77)]:
    restore(a,b)
restore(91.48,92.43,.54)
down(23.2,23.93)
down(181.66,183.48,0,.025)
down(90.74,91.39,.43,.16)
down(175.62,179.97,.78,.45)
down(187.38,191.22,.72,.58)
down(17.49,19.12,.8,.32)
# Two identical spoken words in the supplied recording
down(198.9,203.98)
restore(199.21,204.1)
# Local stabilization on the sustained vowel
s,w=span(139.32,140.34,.065)
z=lead[138*sr:141*sr].astype(float)
y=once(z,sr,.7,0)[s.start-138*sr:s.stop-138*sr]
from scipy.ndimage import uniform_filter1d
env=np.sqrt(np.maximum(1e-8,uniform_filter1d(y*y,3001)))
target=np.interp(np.linspace(0,1,len(y)),[0,.5,.79,1],[.165,.14,.105,.035])
lead[s]+=w*(y*np.clip(target/env,.35,1.5)**.8-lead[s])
wet=verb(sosfiltfilt(butter(2,5000,fs=sr,output='sos'),lead),hall(1.7,11,300,7500,.03))*db(-18)
mix=band+voc*keep[:,None]+(lead[:,None]+wet)
pk=maximum_filter1d(np.abs(mix).max(1),2205)
g=gaussian_filter1d(np.minimum(1,.93/np.maximum(pk,1e-9)),882)
mix*=g[:,None]
mix*=min(1,.97/np.abs(mix).max())
dry=lead.copy()
s,w=span(199.21,204.1)
dry[s]+=voc[s].mean(1)*w
sf.write(name+'_dry.wav',dry,sr,subtype='FLOAT')
sf.write(name+'.wav',mix,sr,subtype='PCM_24')
