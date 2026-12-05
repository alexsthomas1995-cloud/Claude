import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
def env(p):
    x,sr=sf.read(p,dtype="float32"); x=x.mean(1) if x.ndim>1 else x
    hf=sosfilt(butter(4,3000,'hp',fs=sr,output='sos'),x)
    h=sr//100; n=len(x)//h
    f=lambda y:20*np.log10(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-9)
    return f(x),f(hf)
D,Dh=env("work/df3_48.wav"); R,Rh=env("work/raw48.wav")
np.savez("work/env.npz",D=D,Dh=Dh,R=R,Rh=Rh)
for a in sys.argv[1:]:
    a,b=map(float,a.split("-")); i,j=int(a*100),int(b*100)
    print(f"--- {a}-{b}  (cols: t  DF3  DF3hf  RAW  RAWhf)")
    for k in range(i,j):
        print(f"{k/100:7.2f} {D[k]:6.1f} {Dh[k]:6.1f} {R[k]:6.1f} {Rh[k]:6.1f}  "+"#"*max(0,int((D[k]+80)/3)))
