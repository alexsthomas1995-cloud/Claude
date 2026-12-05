import json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt, resample_poly
SR=48000
raw,_=sf.read("k05/raw48.wav",dtype="float64"); df,_=sf.read("k05/df3_48.wav",dtype="float64")
n=min(len(raw),len(df)); raw=raw[:n]; df=df[:n]
hp=butter(2,90,'hp',fs=SR,output='sos')
guest=sosfiltfilt(hp,0.8*df+0.2*raw)
alex=sosfiltfilt(hp,raw)
ALEX=[(4.55,7.80),(61.64,64.45),(84.48,86.45),(126.48,128.98)]
meter=pyln.Meter(SR)
def L(x,spans): return meter.integrated_loudness(np.concatenate([x[int(a*SR):int(b*SR)] for a,b in spans]))
GSP=[(57.2,61.2),(64.9,80.5),(89.6,93.4),(101.5,110.4),(139.5,144.6),(147.8,152.1)]
lg=L(guest,GSP); la=L(alex,ALEX)
ga=10**((lg-1.5-la)/20)
print(f"guest {lg:.1f} LUFS, alex raw {la:.1f} LUFS, alex gain {20*np.log10(ga):+.1f} dB")
m=np.zeros(n)  # 1 = alex
for a,b in ALEX: m[int(a*SR):int(b*SR)]=1
k=int(0.04*SR); m=np.convolve(m,np.ones(k)/k,'same')
mix=guest*(1-m)+alex*ga*m
cuts=json.load(open("k05/cuts.json"))
f=int(0.008*SR); out=[]; marks=[]; t=0
rng=np.random.default_rng(7)
for c in cuts:
    L=int(round(c["out"]*SR))-int(round(c["in"]*SR))
    if c.get("fill"):
        donor=mix[int(152.2*SR):int(153.1*SR)]  # 800 ms silent room tone (same blend)
        spec=np.abs(np.fft.rfft(donor,n=L)); ph=np.exp(2j*np.pi*rng.random(len(spec)))
        seg=np.fft.irfft(spec*ph,n=L); seg*=np.sqrt((donor**2).mean()/((seg**2).mean()+1e-20))
        ff=int(0.03*SR); seg[:ff]*=np.linspace(0,1,ff); seg[-ff:]*=np.linspace(1,0,ff)
    else:
        seg=mix[int(round(c["in"]*SR)):int(round(c["out"]*SR))].copy()
        fo=int(0.025*SR) if "word-boundary" in c["txt"] else f
        seg[:f]*=np.linspace(0,1,f); seg[-fo:]*=np.linspace(1,0,fo)
    out.append(seg); marks.append(t); t+=len(seg)/SR
y=np.concatenate(out)
sf.write("k05/dialog_stem.wav",y,SR,subtype="FLOAT")
lu=meter.integrated_loudness(y); y=y*10**((-14-lu)/20)
tp=lambda z:20*np.log10(np.abs(resample_poly(z,4,1)).max())
print("pre TP",round(tp(y),2))
# peak control only if needed: soft knee on transient peaks, then re-normalise linearly
it=0
while tp(y)>-1.6 and it<6:
    thr=10**(-3.0/20)*np.abs(y).max()
    g=np.ones_like(y); a=np.abs(y); o=a>thr; g[o]=(thr+(a[o]-thr)*0.3)/a[o]
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g=uniform_filter1d(minimum_filter1d(g,240),240)
    y=y*g; lu=meter.integrated_loudness(y); y=y*10**((-14-lu)/20); it+=1
print(f"master: {meter.integrated_loudness(y):.2f} LUFS, TP {tp(y):.2f} dBTP, limiter passes {it}, dur {len(y)/SR:.2f}s")
sf.write("k05/master_unused.wav",np.stack([y,y],1),SR,subtype="PCM_24")
json.dump(marks,open("k05/marks.json","w"))
