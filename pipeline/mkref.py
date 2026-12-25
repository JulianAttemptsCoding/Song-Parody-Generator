"""args: name wav t0 t1 'start line|start line' -> mono voice sample + voices.json entry (times are absolute in the wav)"""
import sys,json,os,numpy as np,soundfile as sf
n,f,a,b,l=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
x,r=sf.read(f,dtype="float32",always_2d=True); m=x.mean(1)[int(a*r):int(b*r)].copy(); m[-2205:]*=np.linspace(1,0,2205); m[:441]*=np.linspace(0,1,441)
c=sf.read("stems/cover_voc.wav",dtype="float32")[0].mean(1)[int(17.44*44100):int(27.2*44100)]; rms=lambda z:np.sqrt(np.mean(z[np.abs(z)>.01]**2)); m*=rms(c)/rms(m); m*=min(1,.95/np.abs(m).max()); o=f"voices/ref_{n}.wav"; sf.write(o,np.stack([m,m],1),r,subtype="FLOAT")
d=json.load(open("voices.json")) if os.path.exists("voices.json") else {}; d[n]=[o,[[round(max(0,float(p.split(" ",1)[0])-a),2),p.split(" ",1)[1]] for p in l.split("|")]]; json.dump(d,open("voices.json","w"),indent=1); print(n,d[n],len(m)/r)
