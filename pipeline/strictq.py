"""Strict check of vocal takes. args: model out.json file... (files named <verse>_...wav, or verse@file for a window of a full song)
For each: free hearing (no lyrics shown) -> repeats/extra/missing words; forced alignment of the intended words -> timing error against the cover's notes."""
import half,sys,json,re,os,difflib,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from segs import SEG
from syl import LY,plain
TG=json.load(open("targets.json"))
SUB=[(r"\b(tebow|teebow|tibo|tivo|tee bow|t bow|t bone|tebo|thibaut|tee bo|t bo|tea bow|tee-bo|teabow|tibbo|tiebo)\b","teebo"),(r"\bcodecs\b","codex"),(r"\bopen ai\b","openai"),(r"\bcode x\b|\bcode ex\b|\bkodex\b","codex"),(r"\balt man\b","altman"),(r"\bstar gate\b","stargate"),(r"\bun shipped\b","unshipped"),(r"\bclawed\b|\bclod\b","claude"),(r"\bre set\b","reset"),(r"\byip ee\b|\byippie\b","yippee"),(r"\bdaario\b|\bdari o\b|\bdarrio\b","dario"),(r"\bcute y\b","cutie"),(r"\b20\b","twenty"),(r"\bgoing to\b","gonna"),(r"\b1\b","one")]
def norm(t):
    t=re.sub(r"[^a-z0-9' ]"," ",t.lower().replace("-"," ")); t=re.sub(r"\s+"," ",t)
    for a,b in SUB: t=re.sub(a,b,t)
    return t.replace("'","").split()
def main():
    m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",cpu_threads=int(os.environ.get("TH","3"))); tk=Tokenizer(m.hf_tokenizer,m.model.is_multilingual,task="transcribe",language="en")
    R=json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
    for f in sys.argv[3:]:
        if f in R and "@" not in f: continue
        v,p=f.split("@") if "@" in f else (os.path.basename(f).split("_")[0],f); a,b=SEG[v][:2]; x,sr=sf.read(p,always_2d=True); x=x.mean(1)
        if "@" in f: x=x[int(a*sr):int(b*sr)]
        c=resample_poly(x,16000,sr).astype(np.float32); c=np.r_[np.zeros(4800,np.float32),c,np.zeros(4800,np.float32)]; a-=.3
        ws=[(w.word,float(w.start)+a) for s in m.transcribe(c,language="en",word_timestamps=True,condition_on_previous_text=False,beam_size=5)[0] for w in s.words]
        h=norm(" ".join(w for w,_ in ws)); want=norm(" ".join(plain(n) for _,n in LY[v])); sm=difflib.SequenceMatcher(None,want,h,autojunk=False)
        ops=[(want[i:j],h[k:l]) for t,i,j,k,l in sm.get_opcodes() if t!="equal"]; hit=sum(x.size for x in sm.get_matching_blocks())
        got=[0]*len(want)
        for M in sm.get_matching_blocks():
            for q in range(M.size): got[M.a+q]=1
        ins=[(i,h[k:l]) for t,i,j,k,l in sm.get_opcodes() if t!='equal' and (l-k)>(j-i)]; extra=max(0,len(h)-len(want)); rep=[w for w,u in zip(h,h[1:]) if w==u and w!="hurry"]
        F=m.feature_extractor(c); n=F.shape[-1]; enc=m.encode(np.pad(F[:,:3000],((0,0),(0,max(0,3000-n))))); T=TG[v]
        W=[w for w in m.find_alignment(tk,[tk.encode(" "+" ".join(w.replace("Teebo","Tebow") for w,_ in T))],enc,min(n,3000))[0] if w["word"].strip()]
        t=[(w0,round(float(w["start"])+a-t0,2)) for (w0,t0),w in zip(T,W)] if len(W)==len(T) else []
        R[f]=dict(got=got,ins=ins,want=want,pr=[round(float(w['probability']),2) for w in W],words=hit/len(want),extra=extra,rep=rep,ops=ops,late=t,conf=float(np.mean([w["probability"] for w in W])))
        json.dump(R,open(sys.argv[2],"w"))
main()
