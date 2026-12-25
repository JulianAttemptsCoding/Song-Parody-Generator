"""Power limits (user: up to 4/5): import first. 80% of CPU cores, below-normal priority, GPU rests 1/5 of the time."""
import os,time
n=max(1,int((os.cpu_count() or 4)*.8))
for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]=str(n)
import psutil,torch
torch.set_num_threads(n); p=psutil.Process()
try: p.cpu_affinity(list(range(n))); p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
except Exception as e: print("limit warning:",e)
class work:
    """with work(): GPU chunk  -> then sleeps for the same time"""
    def __enter__(s): s.t=time.time()
    def __exit__(s,*a):
        if torch.cuda.is_available(): torch.cuda.synchronize()
        time.sleep(min((time.time()-s.t)/4,30))
def throttle(module):
    """pause after every forward pass of a module"""
    def pre(m,i): m._t0=time.time()
    def post(m,i,o): torch.cuda.synchronize(); time.sleep(min((time.time()-m._t0)/4,5))
    module.register_forward_pre_hook(pre); module.register_forward_hook(post)
import subprocess
def cool(limit=74,resume=66):
    """wait while the GPU is hot, whoever is using it"""
    g=lambda:int(subprocess.check_output(["nvidia-smi","--query-gpu=temperature.gpu","--format=csv,noheader"]))
    if g()>=limit:
        t=time.time()
        while g()>resume and time.time()-t<180: time.sleep(5)
