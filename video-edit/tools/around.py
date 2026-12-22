# around.py spec.json t0 t1 : words and gate-quiet runs (>=0.25 s) between t0 and t1
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cutgate as cg
spec = json.load(open(sys.argv[1])); t0, t1 = float(sys.argv[2]), float(sys.argv[3])
x, sr = sf.read(spec["wav"]); x = cg._mono(x); D = cg._env(x, sr); TH = float(np.percentile(D, 5)) + cg.OVER_FLOOR; q = D < TH
print(" ".join(f'{w["w"].strip()}@{w["a"]:.2f}-{w["b"]:.2f}' for s in json.load(open(spec["words"])) for w in s["w"] if t0 <= w["a"] <= t1))
k, runs = int(t0 / .01), []
while k < int(t1 / .01):
    if q[k]:
        j = k
        while j < len(q) and q[j]: j += 1
        if j - k >= 25: runs.append(f"{k/100:.2f}-{j/100:.2f}")
        k = j
    else: k += 1
print("quiet:", " ".join(runs))
