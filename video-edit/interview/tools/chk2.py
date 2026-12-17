# chk2.py spec.json : per cut, out-tail (time from last sound to out) and in-lead; OK if tail>=150ms & quiet at out
import sys, json, numpy as np, soundfile as sf
s=json.load(open(sys.argv[1])); x,sr=sf.read(s["wav"],dtype="float64")
h=int(0.01*sr); n=len(x)//h
D=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
fl=np.percentile(D,5); TH=fl+float(sys.argv[2]) if len(sys.argv)>2 else fl+20
def last_before(t):
    k=int(t*100)
    while k>0 and D[k]<TH: k-=1
    return (k+1)/100
def first_after(t):
    k=int(t*100)
    while k<n and D[k]<TH: k+=1
    return k/100
bad=0
for c in s["cuts"]:
    a,b=c[0],c[1]
    tail=b-last_before(b); lead=first_after(a)-a
    ok=tail>=0.15 and lead>=0.03
    bad+=not ok
    print(f"{a:8.2f}-{b:8.2f} {c[2]} lead {lead*1000:5.0f}ms tail {tail*1000:5.0f}ms {'OK' if ok else 'FAIL'} | {c[3][0][0][:30] if len(c)>3 and c[3] else ''}")
print(f"floor {fl:.0f} dB, TH {TH:.0f}; FAIL {bad}")
