"""Split songs into singer + band. args: scratchpad, then in.wav=outprefix ...  -> <outprefix>_voc.wav, <outprefix>_band.wav (44.1k stereo float)"""
import half
import sys,os,time,yaml,numpy as np,torch,soundfile as sf,torchaudio
S=sys.argv[1]; sys.path.insert(0,f"{S}/ying/src/third_party/MusicSourceSeparationTraining")
from models.bs_roformer.mel_band_roformer import MelBandRoformer
class L(yaml.SafeLoader): pass
L.add_constructor("tag:yaml.org,2002:python/tuple",lambda l,n:tuple(l.construct_sequence(n)))
C=yaml.load(open(f"{S}/yck/ckpts/config_vocals_mel_band_roformer_kj.yaml"),L)
m=MelBandRoformer(**C["model"]); sd=torch.load(f"{S}/yck/ckpts/MelBandRoformer.ckpt",map_location="cpu",weights_only=True)
for k in ("state","state_dict","model_state_dict"): sd=sd.get(k,sd) if isinstance(sd,dict) else sd
print("weights:",m.load_state_dict(sd)); m=m.cuda().eval()
N=C["audio"]["chunk_size"]; H=N//4; w=torch.hann_window(N,periodic=True)+1e-4
for a in sys.argv[2:]:
    half.cool(); f,o=a.split("="); t0=time.time(); x,r=sf.read(f,dtype="float32",always_2d=True); x=torch.from_numpy(x.T.copy()); x=x[:1].repeat(2,1) if x.shape[0]==1 else x[:2]
    if r!=44100: x=torchaudio.functional.resample(x,r,44100)
    T=x.shape[1]; p=torch.nn.functional.pad(x,(N-H,N)); y=torch.zeros_like(p); c=torch.zeros(p.shape[1])
    with torch.inference_mode():
        for i in range(0,p.shape[1]-N+1,H):
            with half.work(): v=m(p[:,i:i+N][None].cuda())[0].float().cpu()
            y[:,i:i+N]+=v*w; c[i:i+N]+=w
    v=(y/c.clamp(min=1e-3))[:,N-H:N-H+T]; assert torch.isfinite(v).all(); os.makedirs(os.path.dirname(o) or ".",exist_ok=True)
    sf.write(o+"_voc.wav",v.T.numpy(),44100,subtype="FLOAT"); sf.write(o+"_band.wav",(x-v).T.numpy(),44100,subtype="FLOAT"); print(o,f"{T/44100:.1f}s vocal rms {v.pow(2).mean().sqrt():.4f} band rms {(x-v).pow(2).mean().sqrt():.4f} in {time.time()-t0:.0f}s",flush=True)
