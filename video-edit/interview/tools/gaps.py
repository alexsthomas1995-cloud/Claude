import sys, numpy as np, soundfile as sf
x,sr=sf.read(sys.argv[1],dtype="float32"); x=x.mean(1) if x.ndim>1 else x
h=int(sr*0.01); n=len(x)//h
rms=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-12); db=20*np.log10(rms)
floor=np.percentile(db,10); thr=floor+float(sys.argv[2])
print(f"floor {floor:.1f} thr {thr:.1f}")
sil=db<thr; i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if (j-i)>=12: print(f"gap {i/100:7.2f}-{j/100:7.2f} ({(j-i)*10}ms)")
        i=j
    else: i+=1
np.save(sys.argv[3],db)
