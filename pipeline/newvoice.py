"""Generate clean singers to use as the voice sample. args: ace_root outdir seed:style ..."""
import half,sys,time,shutil
from pathlib import Path
from acestep.handler import AceStepHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
from acestep import gpu_config
gpu_config.cuda_supports_bfloat16=lambda *a,**k:True
root,out=sys.argv[1],Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
ST={"angel":"a cappella solo, angelic pure female vocal, crystal clear soft soprano, smooth legato, gentle, close-mic studio recording, pristine high fidelity, no instruments",
"lounge":"a cappella solo, sweet clear warm female mezzo voice, 1950s jazz ballad singer, smooth legato, dry close-mic studio recording, no reverb, high fidelity, no instruments",
"pop":"a cappella solo, bright silky clear female pop singer, smooth clean tone, low to mid range, dry close-mic studio recording, no reverb, high fidelity, no instruments"}
LY="[Verse]\nMorning light is on the water\nsoft and gold and warm and clear\nevery star is fading slowly\nI can feel you standing near\n"
dit=AceStepHandler(); print("DIT",dit.initialize_service(project_root=root,config_path="acestep-v15-turbo",device="cuda",offload_to_cpu=True,offload_dit_to_cpu=True)[1],flush=True)
for sp in sys.argv[3:]:
    s,k=sp.split(":"); half.cool(); t=time.time()
    p=GenerationParams(task_type="text2music",caption=ST[k],lyrics=LY,vocal_language="en",duration=28,bpm=76,timesignature="4",inference_steps=8,shift=3.0,seed=int(s),thinking=False)
    r=generate_music(dit,None,p,GenerationConfig(batch_size=1,use_random_seed=False,seeds=[int(s)],audio_format="wav"),save_dir=str(out/"raw"))
    if not r.success: print("FAILED",sp,r.error,flush=True); continue
    shutil.move(r.audios[0]["path"],out/f"{k}_{s}.wav"); print("OK",sp,f"{time.time()-t:.0f}s",flush=True)
