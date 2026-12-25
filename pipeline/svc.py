"""Seed-VC singing conversion. args: seedvc_dir  job ...   job = src.wav|ref.wav|out.wav|calm|cfg|steps|t0|t1  (calm 0-1: how much 3-9 Hz pitch wobble to remove; t0/t1 seconds or 0 0)"""
import half,sys,os,argparse,numpy as np,soundfile as sf
HERE=os.getcwd(); D=sys.argv[1]; J=[j.split("|") for j in sys.argv[2:]]; os.chdir(D); sys.path.insert(0,D)
import torch,librosa,torchaudio
import hf_utils
from huggingface_hub import hf_hub_download
def load(repo_id,model_filename="pytorch_model.bin",config_filename=None):
    g=lambda f:hf_hub_download(repo_id=repo_id,filename=f,cache_dir="./checkpoints/hf_cache"); return g(model_filename) if config_filename is None else (g(model_filename),g(config_filename))
hf_utils.load_custom_model_from_hf=load
import inference as I
I.load_custom_model_from_hf=load
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter,sosfiltfilt
torch.manual_seed(7)
model,sem,f0fn,voc,camp,melfn,ma=I.load_models(argparse.Namespace(f0_condition=True,checkpoint=None,config=None,fp16=True)); sr=ma["sampling_rate"]; dev=I.device; print("loaded",round(torch.cuda.memory_allocated()/1e9,2),"GB",flush=True)
ab=lambda p:p if os.path.isabs(p) else os.path.join(HERE,p)
def calm_f0(f,amt):
    if amt<=0: return f
    f=f.copy(); v=f>1; e=np.flatnonzero(np.diff(np.r_[0,v.astype(int),0]))
    for a,b in zip(e[::2],e[1::2]):
        if b-a<30: continue
        c=np.log(f[a:b]); s=sosfiltfilt(butter(2,3.0,fs=100,output="sos"),np.pad(c,30,mode="edge"))[30:-30]; g=np.abs(np.gradient(gaussian_filter1d(c,3)))*1200/np.log(2)*100; w=gaussian_filter1d((g<250).astype(float),4)*amt; f[a:b]=np.exp(c*(1-w)+s*w)
    return f
@torch.no_grad()
def conv(x,ref,calm,cfg,steps):
    src=torch.tensor(x)[None].float().to(dev); r=torch.tensor(ref[:sr*12])[None].float().to(dev); w16=torchaudio.functional.resample(src,sr,16000); r16=torchaudio.functional.resample(r,sr,16000); S_=sem(w16); So=sem(r16); mel,mel2=melfn(src),melfn(r)
    fe=torchaudio.compliance.kaldi.fbank(r16,num_mel_bins=80,dither=0,sample_frequency=16000); st=camp((fe-fe.mean(0,keepdim=True))[None])
    F=lambda w:f0fn(w[0],thred=0.03); fo=torch.from_numpy(F(r16)).to(dev)[None].float(); fa=torch.from_numpy(calm_f0(F(w16),calm)).to(dev)[None].float()
    c=model.length_regulator(S_,ylens=torch.LongTensor([mel.size(2)]).to(dev),n_quantizers=3,f0=fa)[0]; pc=model.length_regulator(So,ylens=torch.LongTensor([mel2.size(2)]).to(dev),n_quantizers=3,f0=fo)[0]; cc=torch.cat([pc,c],1)
    with torch.autocast("cuda",dtype=torch.float16): y=model.cfm.inference(cc,torch.LongTensor([cc.size(1)]).to(dev),mel2,st,None,steps,inference_cfg_rate=cfg)[:,:,mel2.size(-1):]
    return voc(y.float()).squeeze().cpu().numpy()
for s,rf,o,calm,cfg,steps,t0,t1 in J:
    half.cool(); x=librosa.load(ab(s),sr=sr)[0]; ref=librosa.load(ab(rf),sr=sr)[0]; t0,t1=float(t0),float(t1); x=x[int(t0*sr):int(t1*sr)] if t1 else x
    # split in silences so no phrase is cut and each piece is under 17 s
    H=441; e=np.sqrt(np.convolve(x**2,np.ones(H*8)/(H*8),"same"))[::H]; q=e<e.max()*.004; out=np.zeros(len(x),np.float32); a=0
    while a<len(x):
        b=min(len(x),a+17*sr)
        if b<len(x):
            k=np.arange((a+5*sr)//H,b//H); b=int(k[e[k].argmin()])*H
        z=x[a:b]
        if np.abs(z).max()>.004:
            y=conv(np.r_[z,np.zeros(sr//2,np.float32)],ref,float(calm),float(cfg),int(steps))[:b-a]; f=220; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); out[a:a+len(y)]=y
        a=b
    out*=np.sqrt((x**2).mean()/((out**2).mean()+1e-12)); sf.write(ab(o),np.stack([out,out],1),sr,subtype="FLOAT"); print("OK",o,round(len(x)/sr,1),"s peak",round(torch.cuda.max_memory_allocated()/1e9,2),"GB",flush=True)
