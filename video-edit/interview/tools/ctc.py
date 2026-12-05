import sys, json, re, torch, torchaudio, soundfile as sf, numpy as np
from torchaudio.pipelines import WAV2VEC2_ASR_LARGE_LV60K_960H as B
import torchaudio.functional as AF
model = B.get_model().eval(); labels = B.get_labels()  # ('-','|','E',...)
def load(p):
    x, sr = sf.read(p, dtype="float32")
    if x.ndim>1: x=x.mean(1)
    t = torch.from_numpy(x)[None]
    return AF.resample(t, sr, B.sample_rate)
def emis(w):
    outs=[]; step=B.sample_rate*20
    with torch.inference_mode():
        for i in range(0, w.shape[1], step):
            e,_ = model(w[:, i:i+step]); outs.append(torch.log_softmax(e,-1))
    return torch.cat(outs,1)[0]
mode=sys.argv[1]
w = load(sys.argv[2]); E = emis(w); fr = w.shape[1]/B.sample_rate/E.shape[0]
if mode=="greedy":
    ids = E.argmax(-1).tolist(); out=[]; prev=None; t0=None
    words=[]; cur=""; cs=None
    for i,k in enumerate(ids):
        if k!=prev and k!=0:
            c=labels[k]
            if c=="|":
                if cur: words.append((cs*fr,cur)); cur=""
            else:
                if not cur: cs=i
                cur+=c
        prev=k
    if cur: words.append((cs*fr,cur))
    line=[];last=-99
    for t,wd in words:
        if t-last>8 or len(line)>18: 
            if line: print(" ".join(line))
            line=[f"[{t:6.2f}]"]
        line.append(wd.lower()); last=t if len(line)==2 else last
    print(" ".join(line))
else:
    txt=open(sys.argv[3]).read().upper()
    txt=re.sub(r"[^A-Z' ]"," ",txt).split()
    d={c:i for i,c in enumerate(labels)}
    toks=[]; 
    for j,wd in enumerate(txt):
        toks += [d[c] for c in wd if c in d] + ([d["|"]] if j<len(txt)-1 else [])
    al, sc = AF.forced_align(E[None], torch.tensor([toks]), blank=0)
    spans = AF.merge_tokens(al[0], sc[0].exp())
    res=[]; wi=0; cur=[]
    for s in spans:
        if labels[s.token]=="|":
            res.append(cur); cur=[]
        else: cur.append(s)
    res.append(cur)
    out=[{"w":txt[i].lower(),"s":r[0].start*fr,"e":r[-1].end*fr,"score":float(np.mean([x.score for x in r]))} for i,r in enumerate(res)]
    json.dump(out, open(sys.argv[4],"w"), indent=0)
    for o in out: print(f"{o['w']}[{o['s']:.2f}-{o['e']:.2f}|{o['score']:.2f}]", end=" ")
