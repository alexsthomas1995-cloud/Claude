import json, re
from PIL import ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf',86)
MAXW=900
caps=json.load(open("work/captions.json")); ctc=json.load(open("work/ctc_df3.json"))
def norm(s): return re.sub(r"[^a-z]","",s.lower())
def find(word,t0,t1):
    n=norm(word)
    best=None
    for c in ctc:
        if t0-0.05<=c["s"]<t1 and (norm(c["w"])[:3]==n[:3] or (len(n)<=2 and norm(c["w"])==n)):
            return c["s"]-0.03
    return None
out=[]
for i,(seg,sp,txt,st) in enumerate(caps):
    if seg==0 or f.getlength(txt)<=MAXW: out.append([seg,sp,txt,st]); continue
    nxt=caps[i+1][3] if i+1<len(caps) and caps[i+1][0]==seg else st+2.0
    words=txt.split()
    # best split into two chunks, each >=2 words if possible, minimise max width
    best=None
    for k in range(1,len(words)):
        A=" ".join(words[:k]); Bt=" ".join(words[k:])
        wmax=max(f.getlength(A),f.getlength(Bt)); pen=(k<2)+(len(words)-k<2)
        cand=(pen,wmax,k,A,Bt)
        if best is None or cand<best: best=cand
    pen,wmax,k,A,Bt=best
    t=find(words[k],st+0.1,nxt)
    if t is None:
        t=st+(nxt-st)*len(A)/len(txt)
    out.append([seg,sp,A,st]); out.append([seg,sp,Bt,round(t,2)])
    print(f"{txt!r:38} -> {A!r} | {Bt!r} @ {t:.2f} {'(interp)' if find(words[k],st+0.1,nxt) is None else ''} maxw {wmax:.0f} {'1-WORD' if pen else ''}")
json.dump(out,open("work/captions_v2.json","w"),indent=0)
