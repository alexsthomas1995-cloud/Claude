import json, numpy as np, soundfile as sf, subprocess
FPS=50
gaps=[(a,b) for a,b,_,_ in json.load(open('gapcheck.json')) if b-a>=2.0 and a<2760][:39]
START,END=10.75,2753.65
removed=[(830.70,889.20,"Kelvin writing questions + Grokbot cue/long pause"),(1676.20,1696.45,"'What else? I think it's a projection' + 15s pause"),(2709.15,2717.40,"false start 'It's already two, I think it's here'")]
def overlaps(a,b): return any(not(b<=x or a>=y) for x,y,_ in removed)
trims=[]
for a,b in gaps:
    if a<START or b>END or overlaps(a,b): continue
    trims.append((round(a+0.25,2),round(b-0.25,2),a,b))
cuts=sorted([(x,y) for x,y,_ in removed]+[(t[0],t[1]) for t in trims])
keep=[]; cur=START
for x,y in cuts:
    keep.append((cur,x)); cur=y
keep.append((cur,END))
snap=lambda t: round(t*FPS)/FPS
keep=[(snap(a),snap(b)) for a,b in keep if b-a>0.05]
json.dump({"keep":keep,"trims":trims,"removed":removed},open('edl.json','w'),indent=1)
nfr=sum(round((b-a)*FPS) for a,b in keep); print("segments",len(keep),"frames",nfr,"dur",nfr/FPS,"trims",len(trims))
# audio
x,sr=sf.read('a48.wav',dtype='float64')
for a,b in [(225.88,226.14),(2145.59,2145.83)]:
    i,j=int(a*sr),int(b*sr); seg=x[i:j]; rms=np.sqrt((seg**2).mean())
    t=np.arange(j-i)/sr; tone=np.sin(2*np.pi*1000*t)*rms*1.2
    f=int(0.005*sr); env=np.ones(j-i); env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    x[i:j]=(tone*env)[:,None]*np.ones((1,x.shape[1]))
out=[]; fd=int(0.008*sr)
for a,b in keep:
    n=round((b-a)*FPS)*sr//FPS; s=x[int(round(a*sr)):int(round(a*sr))+n].copy()
    s[:fd]*=np.linspace(0,1,fd)[:,None]; s[-fd:]*=np.linspace(1,0,fd)[:,None]; out.append(s)
y=np.concatenate(out); sf.write('cut_audio.wav',y,sr,subtype='PCM_24'); print("audio dur",len(y)/sr)
expr='+'.join(f'gte(t,{a-0.001:.3f})*lt(t,{b-0.001:.3f})' for a,b in keep)
open('select.txt','w').write(expr)
