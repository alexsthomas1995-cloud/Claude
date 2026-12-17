# fixtail.py spec.json [write]: move each out to last_sound+0.20 s when the next sound allows (>=40ms gap kept)
import sys, json, numpy as np, soundfile as sf
f=sys.argv[1]; s=json.load(open(f)); x,sr=sf.read(s["wav"],dtype="float64")
h=int(0.01*sr); n=len(x)//h
D=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
TH=np.percentile(D,5)+20
def lb(t):
    k=int(round(t*100))
    while k>0 and D[k]<TH: k-=1
    return (k+1)/100
def fa(t):
    k=int(round(t*100))
    while k<n and D[k]<TH: k+=1
    return k/100
cuts=s["cuts"]
for i,c in enumerate(cuts):
    a,b=c[0],c[1]; ls=lb(b); ns=fa(b+0.0)
    if D[int(round(b*100))]>=TH: ns=b  # out lands in sound
    # next cut in timeline must not overlap
    lim=cuts[i+1][0] if i+1<len(cuts) and cuts[i+1][0]>b else 1e9
    want=ls+0.20
    nb=min(want, ns-0.04 if ns>b else b, lim-0.02)
    st="ok" if b-ls>=0.15 else ("fixed" if nb-ls>=0.15 else ("partial" if nb>b else "NOROOM"))
    print(f"{a:8.2f}-{b:8.2f} last {ls:.2f} next {ns:.2f} -> {max(nb,b):.2f} tail {(max(nb,b)-ls)*1000:.0f}ms {st}")
    c[1]=round(max(nb,b),2)
if len(sys.argv)>2: json.dump(s,open(f,"w"),indent=0)
