import sys, json, torch, soundfile as sf
from torchaudio.pipelines import WAV2VEC2_ASR_LARGE_LV60K_960H as B
import torchaudio.functional as AF
model=B.get_model().eval(); L=B.get_labels()
x,sr=sf.read(sys.argv[1],dtype="float32"); x=x.mean(1) if x.ndim>1 else x
w=AF.resample(torch.from_numpy(x)[None],sr,B.sample_rate)
outs=[]
with torch.inference_mode():
    for i in range(0,w.shape[1],B.sample_rate*20):
        e,_=model(w[:,i:i+B.sample_rate*20]); outs.append(e)
E=torch.cat(outs,1)[0]; fr=w.shape[1]/B.sample_rate/E.shape[0]
ids=E.argmax(-1).tolist(); words=[]; cur=""; cs=ce=None; prev=None
for i,k in enumerate(ids):
    if k!=0 and L[k]!="|":
        if not cur: cs=i
        if k!=prev: cur+=L[k]
        ce=i
    elif L[k]=="|" and cur:
        words.append({"w":cur.lower(),"s":round(cs*fr,3),"e":round((ce+1)*fr,3)}); cur=""
    prev=k
if cur: words.append({"w":cur.lower(),"s":round(cs*fr,3),"e":round((ce+1)*fr,3)})
json.dump(words,open(sys.argv[2],"w"))
