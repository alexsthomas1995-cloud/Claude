import sys, torch, soundfile as sf, re
from torchaudio.pipelines import WAV2VEC2_ASR_LARGE_LV60K_960H as B
import torchaudio.functional as AF
model=B.get_model().eval(); L=B.get_labels(); d={c:i for i,c in enumerate(L)}
def em(path,a,b):
    x,sr=sf.read(path,dtype="float32",start=int(a*48000),stop=int(b*48000)); x=x.mean(1) if x.ndim>1 else x
    w=AF.resample(torch.from_numpy(x)[None],sr,B.sample_rate)
    with torch.inference_mode(): e,_=model(w)
    return torch.log_softmax(e,-1)
for job in sys.argv[1:]:
    a,b,*cands=job.split("|"); a=float(a); b=float(b)
    for path in ["work/raw48.wav","work/df3_48.wav"]:
        E=em(path,a,b); res=[]
        for c in cands:
            t=re.sub(r"[^A-Z' ]"," ",c.upper()).split()
            toks=[]
            for j,wd in enumerate(t): toks+= [d[ch] for ch in wd]+([d["|"]] if j<len(t)-1 else [])
            al,sc=AF.forced_align(E,torch.tensor([toks]),blank=0)
            res.append((float(sc.sum()),c))
        print(path.split('/')[-1], f"{a}-{b}", " || ".join(f"{s:8.1f} {c}" for s,c in sorted(res,reverse=True)))
