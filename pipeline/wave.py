"""Waviness on steady notes, vs real singing. args: files
pitch 4-7Hz = vibrato depth (cents rms) ; regular = share of 1-10 Hz pitch movement in one narrow peak (mechanical = high)
loud = loudness pulsing 3-9 Hz (dB rms) ; tone = tone colour moving 1-9 Hz per band, average (dB rms; phaser/underwater = high)"""
import half,sys,numpy as np,soundfile as sf,parselmouth
from scipy.signal import butter,sosfiltfilt,stft
def go(f):
    x,sr=sf.read(f,always_2d=True); x=x.mean(1); p=parselmouth.Sound(x,sr).to_pitch_ac(time_step=.01,pitch_floor=100,pitch_ceiling=800); h=p.selected_array["frequency"]; t0=p.xs()[0]
    F,T,Z=stft(x,sr,nperseg=2048,noverlap=2048-441); E=np.abs(Z)**2; ed=[250,500,1000,2000,3000,4500,7000]; B=np.array([10*np.log10(E[(F>=a)&(F<b)].sum(0)+1e-9) for a,b in zip(ed,ed[1:])]); L=10*np.log10(E.sum(0)+1e-9); o=int(round(t0*100))
    bp=lambda y,a,b:sosfiltfilt(butter(2,[a,b],"band",fs=100,output="sos"),y,axis=-1); R=[[],[],[],[]]; c=np.where(h>0,1200*np.log2(np.maximum(h,1)/110),np.nan); i=0
    while i<len(c):
        if not h[i]>0: i+=1; continue
        j=i
        while j<len(c) and h[j]>0 and (j==i or abs(c[j]-c[j-1])<50): j+=1
        if j-i>=32 and np.ptp(c[i+5:j-5])<150 and j+o<B.shape[1]:
            q=c[i:j]-np.polyval(np.polyfit(np.arange(j-i),c[i:j],2),np.arange(j-i)); R[0].append(bp(q,4,7).std()); s=np.abs(np.fft.rfft(q*np.hanning(len(q)),512))**2; fr=np.fft.rfftfreq(512,.01); m=(fr>1)&(fr<10); k=fr[m][s[m].argmax()]; R[1].append(s[m&(abs(fr-k)<.8)].sum()/s[m].sum())
            l=L[i+o:j+o]; b=B[:,i+o:j+o]; R[2].append(bp(l-l.mean(),3,9)[5:-5].std()); d=b-l; R[3].append(bp(d-d.mean(1,keepdims=True),1,9)[:,5:-5].std(1).mean())
        i=max(j,i+1)
    print(f"{f.split('/')[-1][:24]:24} notes {len(R[0]):3}  pitch {np.mean(R[0]):4.1f}  regular {np.mean(R[1]):.2f}  loud {np.mean(R[2]):.2f}  tone {np.mean(R[3]):.2f}",flush=True)
for f in sys.argv[1:]: go(f)
