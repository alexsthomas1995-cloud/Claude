# edge.py wav t1 t2 ...: 20 ms RMS dB from t-0.3 to t+0.3 ('|' marks t)
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1], dtype='float64')
for t in map(float, sys.argv[2:]):
    s = []
    for k in range(-15, 15):
        a = int((t + k*0.02) * sr); seg = x[a:a+int(0.02*sr)]
        db = 20*np.log10(np.sqrt(np.mean(seg**2)) + 1e-9)
        s.append(("|" if k == 0 else "") + f"{db:.0f}")
    print(f"{t:8.2f}: " + " ".join(s))
