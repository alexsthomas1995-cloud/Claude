# snap.py spec.json : snap each cut edge to the quietest 30 ms window within +-win (default 0.15 s); rewrites spec, prints report
import sys, json, numpy as np, soundfile as sf
sp = json.load(open(sys.argv[1])); x, sr = sf.read(sp["wav"], dtype="float64")
win = sp.get("snap_win", 0.15); hop = int(0.005*sr); L = int(0.03*sr)
def rms(a): s = x[a:a+L]; return 20*np.log10(np.sqrt(np.mean(s**2))+1e-9)
def snap(t):
    best = None
    for a in range(int((t-win)*sr), int((t+win)*sr), hop):
        d = rms(a)
        if best is None or d < best[0] - 0.5 or (abs(d-best[0]) <= 0.5 and abs(a/sr+0.015-t) < abs(best[1]-t)): best = (d, a/sr + 0.015)
    return best
floor = np.percentile([rms(a) for a in range(0, len(x)-L, int(0.05*sr))], 5)
print(f"noise floor ~{floor:.0f} dB")
for c in sp["cuts"]:
    for k in (0, 1):
        d, t = snap(c[k]); flag = "  <-- LOUD" if d > floor + 12 else ""
        print(f"{c[2]} {'in ' if k==0 else 'out'} {c[k]:8.2f} -> {t:8.3f}  {d:5.0f} dB{flag}")
        c[k] = round(t, 3)
json.dump(sp, open(sys.argv[1], "w"), indent=1)
