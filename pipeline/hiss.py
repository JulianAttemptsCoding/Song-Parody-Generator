"""How much of each band is clean tone vs noise while singing: harmonic share measured by comb around the sung pitch. args file[:offset]"""
import sys,numpy as np,soundfile as sf,parselmouth
B=[(300,1000),(1000,2000),(2000,4000),(4000,6000),(6000,9000)]
print(" "*30," ".join(f"{a/1000:g}-{b/1000:g}k" for a,b in B))
for f in sys.argv[1:]:
    x,sr=sf.read(f,dtype="float32",always_2d=True); x=x.mean(1); 
    if len(x)>60*sr: x=x[38*sr:57*sr]
    p=parselmouth.Sound(x.astype(float),sr).to_pitch_ac(time_step=.02,pitch_floor=140,pitch_ceiling=700); R=[[] for _ in B]; w=np.hanning(4096); e=[]
    for t,h in zip(p.xs(),p.selected_array["frequency"]):
        i=int(t*sr)-2048
        if h<=0 or i<0 or i+4096>len(x): continue
        S=np.abs(np.fft.rfft(x[i:i+4096]*w))**2; fr=np.fft.rfftfreq(4096,1/sr); ph=np.abs(fr/h-np.round(fr/h))
        for k,(a,b) in enumerate(B):
            m=(fr>=a)&(fr<b); R[k].append(10*np.log10((S[m&(ph<.15)].mean()+1e-12)/(S[m&(ph>.35)].mean()+1e-12)))
    print(f.split("/")[-1].ljust(30)," ".join(f"{np.median(r):5.1f}" for r in R))
