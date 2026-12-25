"""Background noise added on top of the cover. Sections with NO singing: any extra energy there is ours. Also steadiness (hiss) and buzz (mains-like lines)."""
import sys,numpy as np,soundfile as sf,librosa
from segs import SEG
sr=44100; w=sorted((a,b) for a,b,_,_ in SEG.values()); gaps=[(1,w[0][0]-.3)]+[(a[1]+.1,b[0]-.1) for a,b in zip(w,w[1:]) if b[0]-a[1]>1.2]
E=[(60,250),(250,1000),(1000,2500),(2500,5000),(5000,8000),(8000,12000),(12000,16000)]
print("no-singing parts:",[(round(a,1),round(b,1)) for a,b in gaps]); print("quietest 10% of moments per band, then average level (dB)"); print(" "*30," ".join(f"{b/1000:>5g}" for _,b in E))
for f in sys.argv[1:]:
    x=sf.read(f,dtype="float32",always_2d=True)[0]; 
    for nm,z in(("mid",x.mean(1)),("side",(x[:,0]-x[:,-1])/2)):
        S=np.concatenate([np.abs(librosa.stft(z[int(a*sr):int(b*sr)],n_fft=2048,hop_length=512))**2 for a,b in gaps],1); fr=librosa.fft_frequencies(sr=sr,n_fft=2048)
        B=[10*np.log10(S[(fr>=a)&(fr<b)].sum(0)+1e-9) for a,b in E]; print(f.split("/")[-1][-24:].ljust(25)+nm.ljust(5)," ".join(f"{np.percentile(b,10):5.0f}" for b in B)," | "," ".join(f"{10*np.log10(np.mean(10**(b/10))):5.0f}" for b in B))
