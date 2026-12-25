"""Re-sing verses with new lyrics on the cover's own vocal melody.
args: scratchpad outdir  verse:seed:cfg:shift[:mode] ...   (reads stems/cover_voc.wav)  -> outdir/<verse>_<seed>_<cfg>_<shift>.wav, cut to the verse window"""
import half
import psutil,threading,ctypes,os as _o,time as _t
class _MS(ctypes.Structure): _fields_=[("l",ctypes.c_ulong),("p",ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in "abcdefg"]
def freemb():
    m=_MS(); m.l=ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.d//2**20   # commit still available
def _watch():
    low=0
    while True:
        low=low+1 if freemb()<1200 else 0
        if low>=2: print(f"LOWMEM stopping myself at {freemb()} MB",flush=True); _o._exit(75)
        _t.sleep(3)
import sys,os,time,numpy as np,torch,soundfile as sf
S,OUT=sys.argv[1],os.path.abspath(sys.argv[2]); HERE=os.getcwd(); sys.path.insert(0,HERE); os.makedirs(OUT,exist_ok=True)
from segs import SEG
VOC=os.path.abspath("stems/cover_voc.wav"); Y=f"{S}/ying"; os.chdir(Y); sys.path.insert(0,Y)
import espeakng_loader; from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(espeakng_loader.get_library_path()); os.environ["ESPEAK_DATA_PATH"]=espeakng_loader.get_data_path()
import src.YingMusicSinger.infer.YingMusicSinger as Q
from src.YingMusicSinger.utils.lrc_align import align_lrc_sentence_level
t0=time.time(); threading.Thread(target=_watch,daemon=True).start(); M=Q.YingMusicSinger.from_pretrained(f"{S}/yck").eval()
if sys.argv[3]=="encode": M.model=torch.nn.Identity()
M=M.cuda(); print(f"model loaded {time.time()-t0:.0f}s, {torch.cuda.memory_allocated()/1e9:.2f} GB",flush=True)
x,sr=sf.read(VOC,dtype="float32",always_2d=True); FR=44100/2048
MUTE={"BR1":(81.42,82.0)}   # stray extra note after "list": otherwise it gets a second "script"
xm=x.copy()
for _a,_b in MUTE.values(): xm[int(_a*sr):int(_b*sr)]=0
if sys.argv[3]!="encode": half.throttle(M.model.transformer)
G=torch.cuda.max_memory_allocated
def staged(obj,name):   # free cached memory around each stage and log its peak
    f=getattr(obj,name)
    def g(*a,**k):
        torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats(); t=time.time(); r=f(*a,**k); torch.cuda.synchronize()
        print(f"   {name}: {time.time()-t:.0f}s peak {G()/1e9:.2f} GB",flush=True); torch.cuda.empty_cache(); return r
    object.__setattr__(obj,name,g)
for o,n in ((M.vae,"encode_audio"),(M.model,"sample"),(M.vae,"decode_audio")):
    if hasattr(o,n): staged(o,n)
ENC=os.path.join(HERE,"latents"); os.makedirs(ENC,exist_ok=True); CUR=[None]; _enc=M.vae.encode_audio
def enc(w,in_sr):   # encodings are made once by the "encode" stage and reused from disk
    who=CUR[1].pop(0) if len(CUR)>1 and CUR[1] else CUR[0]   # voice sample first, then melody
    p=f"{ENC}/{who}_{w.shape[-1]}.pt"
    if not os.path.exists(p): r=_enc(w,in_sr=in_sr).detach().cpu(); assert torch.isfinite(r).all(); torch.save(r,p)
    return torch.load(p,weights_only=True).cuda()
object.__setattr__(M.vae,"encode_audio",enc)
SAY=[("unshipped","un shipped"),("Codex","code ex"),("who's gonna","who's going to")]   # spelling fed to the singer in mode b; same words
import re,json; IPA=json.load(open(HERE+"/ipa.json",encoding="utf8")); _te=M.cnen_tokenizer.encode
def tenc(t):   # [k oʊ _ d ɛ k s] = exact sounds; everything else goes through the normal dictionary
    out=[]
    for part in re.split(r"(\[[^\]]*\])",t):
        if not part.strip(): continue
        if out: out.append(M.cnen_tokenizer.phone2id["_"])
        out+=[M.cnen_tokenizer.phone2id[p] for p in part[1:-1].split()] if part[0]=="[" else _te(part.strip())
    return out
M.cnen_tokenizer.encode=tenc
def say(l,mode):
    if mode in IPA:
        for w,p in IPA[mode].items(): l=re.sub(rf"\b{w}\b",f"[{p}]",l)
        return l
    if mode=="b":
        for p,q in SAY: l=l.replace(p,q)
    return l
import json; ONS=json.load(open(HERE+"/onsets.json")) if os.path.exists(HERE+"/onsets.json") else {}
def sing(seg,seed,cfg,shift,nfe=32,mode='a'):
    CUR[0]=seg; a,b,ref,new=SEG[seg]; mode,_,vn=mode.partition('-'); var=mode
    if mode in IPA: mode={"d":"d","m":"m","w":"w"}.get(mode[-1],"e")   # d = voice sample from the same section, e = from another section
    if mode in "dDeEmw": o=ONS[seg]; ref=[(t,l) for t,(_,l) in zip(o,ref)]; new=[(t,l) for t,(_,l) in zip(o,new)]
    mode_say=var if var in IPA else "b" if mode in "bCDE" else "a"; new=[(t,say(l,mode_say)) for t,l in new]
    if mode=="w": PW=[(t,say(l,mode_say),e) for t,l,e in json.load(open(HERE+"/pins.json"))[seg]]
    clip=xm[int(a*sr):int(b*sr)]; tmp=f"{OUT}/_clip_{seg}.wav"; sf.write(tmp,clip,sr)
    rs,ra,rtmp=seg,a,tmp
    if mode in "eE":   # voice sample from a section with a different tune, so old words can't be copied along
        rs="V1" if seg.startswith("BR") else "BR1"; ra,rb,ro,_=SEG[rs]; ref=[(t,l) for t,(_,l) in zip(ONS[rs],ro)]; rtmp=f"{OUT}/_ref_{seg}.wav"; sf.write(rtmp,x[int(ra*sr):int(rb*sr)],sr)
    if mode in "mw":   # one voice sample for the whole song: middle of a verse, no "Santa" in it
        w="V4" if seg=="V1" else "V1"; rs="MID"+w; ra=ONS[w][1]-.25; rb=ONS[w][4]-.12; ref=[(t,l) for t,(_,l) in list(zip(ONS[w],SEG[w][2]))[1:4]]; rtmp=f"{OUT}/_ref_{seg}.wav"; c=x[int(ra*sr):int(rb*sr)].copy(); c[-2205:]*=np.linspace(1,0,2205)[:,None]; sf.write(rtmp,c,sr)
    if vn:   # a separate clean singer as the voice sample: voices.json = {name:[wav,[[start,line],...]]}
        if rtmp!=tmp: os.remove(rtmp)
        vf,vl=json.load(open(HERE+"/voices.json"))[vn]; rtmp=f"{OUT}/_ref_{seg}.wav"; c,_=sf.read(HERE+"/"+vf,dtype="float32",always_2d=True); sf.write(rtmp,c,sr); ref=[tuple(q) for q in vl]; ra=0; rs="VOICE"+vn
    CUR[:]=[seg,[rs,seg+('mute' if seg in MUTE else '')]]
    def align(tokenizer,lrc_start_times,lrc_lines,total_lens,vae_frame_rate):   # one start time per line, for the original and the new words
        R=lrc_start_times[1]
        if mode=="w":   # every phrase sits on its own note; the end mark only comes after whole lines
            tok=np.zeros(total_lens,dtype=np.int64); p=0
            for t,l,e in [(t-ra,l,True) for t,l in ref]+[(R+t-a,l,e) for t,l,e in PW]:
                z=tokenizer.encode(l)+([tokenizer.phone2id["<SEP>"]] if e else [tokenizer.phone2id["_"]]); i=max(int(max(0,t)*vae_frame_rate),p); assert i+len(z)<=total_lens
                if i>int(max(0,t)*vae_frame_rate)+2: print("   late",l,i-int(t*vae_frame_rate),flush=True)
                tok[i:i+len(z)]=z; p=i+len(z)
            return tok,""
        if mode in "cC": return align_lrc_sentence_level(tokenizer,[0.,R],[" ".join(l for _,l in ref)," ".join(l for _,l in new)],total_lens,vae_frame_rate)   # the author's own layout
        st=[t-ra for t,_ in ref]+[R+t-a for t,_ in new]; return align_lrc_sentence_level(tokenizer,[max(0,s) for s in st],[l for _,l in ref]+[l for _,l in new],total_lens,vae_frame_rate)
    Q.align_lrc_sentence_level=align
    with torch.no_grad(): y,r=M(ref_audio_path=rtmp,melody_audio_path=tmp,ref_text="x",target_text="y",sil_len_to_end=.5,t_shift=shift,nfe_step=nfe,cfg_strength=cfg,seed=seed)
    os.remove(tmp); rtmp!=tmp and os.remove(rtmp); return y.numpy().T[:len(clip)]
NFE=int(os.environ.get("NFE","32")); SUF="" if NFE==32 else f"n{NFE}"
if __name__=="__main__":
    if sys.argv[3]=="encode":
        import torchaudio
        for vn,(vf,_) in (json.load(open(HERE+"/voices.json")) if os.path.exists(HERE+"/voices.json") else {}).items():
            CUR[0]="VOICE"+vn; c,_=sf.read(HERE+"/"+vf,dtype="float32",always_2d=True); w=torch.from_numpy(c.T.copy()); w=w if w.shape[0]==2 else w.repeat(2,1)
            with torch.no_grad(): enc(torch.cat([w,torch.zeros(2,int(sr*.5))],1),sr)
            print("ENCODED",vn,flush=True)
        for v,(a,b,_,_) in SEG.items():
            CUR[0]=v+('mute' if v in MUTE else ''); w=torch.from_numpy(xm[int(a*sr):int(b*sr)].T.copy())
            for sec in (.5,M.rear_silent_time):
                with torch.no_grad(): enc(torch.cat([w,torch.zeros(w.shape[0],int(sr*sec))],1),sr)
            print("ENCODED",v,flush=True)
        sys.exit()
    for sp in sys.argv[3:]:
        half.cool(); seg,seed,cfg,shift=sp.split(":")[:4]; mode=(sp.split(':')+['a'])[4]
        if os.path.exists(f"{OUT}/{seg}_{seed}_{cfg}_{shift}{'' if mode=='a' else mode}{SUF}.wav"): continue
        t=time.time(); y=sing(seg,int(seed),float(cfg),float(shift),nfe=NFE,mode=mode); assert np.isfinite(y).all()
        sf.write(f"{OUT}/{seg}_{seed}_{cfg}_{shift}{"" if mode=="a" else mode}{SUF}.wav",y,44100,subtype="FLOAT"); print(f"OK {sp} {len(y)/44100:.1f}s audio in {time.time()-t:.0f}s peak {torch.cuda.max_memory_allocated()/1e9:.2f} GB",flush=True)
