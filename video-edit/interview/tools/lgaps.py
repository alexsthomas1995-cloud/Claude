import sys, numpy as np
from scipy.ndimage import percentile_filter
D=np.load(sys.argv[1])['D']; loc=percentile_filter(D,10,size=300)
sil=(D<loc+8)|(D<-60); out=[]; i=0; n=len(D)
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if j-i>=12: out.append(f'{i/100:.2f}-{j/100:.2f}')
        i=j
    else: i+=1
print(' '.join(out))
