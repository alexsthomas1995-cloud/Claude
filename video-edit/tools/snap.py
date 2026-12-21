# snap.py spec.json wav : move each cut's in/out to the nearest real pause by cutgate's measure; merge overlaps
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import cutgate as cg
spec = json.load(open(sys.argv[1])); x, sr = sf.read(sys.argv[2]); x = cg._mono(x)
D = cg._env(x, sr); n = len(D); TH = float(np.percentile(D, 5)) + cg.OVER_FLOOR; F = cg.FRAME
q = D < TH; T = int(round(0.27 / F)); L = int(round(0.05 / F))
def out_pt(b):
    k0 = int(round(b / F))
    for k in range(k0, min(n, k0 + int(2.0 / F))):
        if q[k - T:k].all(): return round(k * F, 2)
    return None
def in_pt(a):
    k0 = int(round(a / F))
    for k in range(k0, max(0, k0 - int(2.0 / F)), -1):
        if q[k:k + L].all(): return round(k * F, 2)
    return None
new = []
for c in spec["cuts"]:
    a, b = in_pt(c[0]), out_pt(c[1])
    print(c[0], c[1], "->", a, b)
    if a is None or b is None: sys.exit("no pause near cut %s" % c[:2])
    c = [a, b] + c[2:]
    if new and a <= new[-1][1] and new[-1][2] == c[2] and len(new[-1]) == 3 and len(c) == 3: new[-1][1] = b
    else: new.append(c)
spec["cuts"] = new; json.dump(spec, open(sys.argv[1], "w"), indent=1)
print(len(new), "cuts", round(sum(c[1] - c[0] for c in new), 1), "s")
