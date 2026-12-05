import json,sys,numpy as np
e=np.load("work/env.npz"); D=e["D"]; Dh=e["Dh"]
TH=-60
segs=json.load(open(sys.argv[1]))
def last_sound_before(t):
    k=int(t*100)
    while k>0 and D[k]<TH: k-=1
    return (k+1)/100
def next_sound_after(t):
    k=int(t*100)
    while k<len(D) and D[k]<TH: k+=1
    return k/100
for s in segs:
    a,b=s["in"],s["out"]
    ls=last_sound_before(b); ns=next_sound_after(b); nsa=next_sound_after(a); lsa=last_sound_before(a)
    tail=b-ls
    flag="OK" if tail>=0.15 and ns>b else "FAIL"
    print(f"{a:7.2f}-{b:7.2f} | in: prev sound ends {lsa:.2f}, level@in {D[int(a*100)]:.0f}dB, next sound {nsa:.2f} | out: last sound {ls:.2f} tail {tail*1000:.0f}ms next {ns:.2f} {flag} | {s.get('txt','')[:50]}")
