# regate.py in_spec.json out_spec.json : recut an approved spec on gate-quiet pauses, same story.
# Moves each in-point back / out-point forward (max 1.5 s) to the nearest point the cut gate accepts,
# then lists transcript words the new edges add or drop, so meaning changes are caught before rendering.
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cutgate as cg
spec = json.load(open(sys.argv[1])); x, sr = sf.read(spec["wav"]); x = cg._mono(x)
D = cg._env(x, sr); n = len(D); TH = float(np.percentile(D, 5)) + cg.OVER_FLOOR; F = cg.FRAME; q = D < TH
T = int(round(0.27 / F)); L = int(round(0.05 / F)); MAX = int(1.5 / F)
def out_pt(b):
    k0 = int(round(b / F))
    for k in range(k0, min(n, k0 + MAX)):
        if k >= T and q[k - T:k].all(): return round(k * F, 2)
def in_pt(a):
    k0 = int(round(a / F))
    for k in range(k0, max(0, k0 - MAX), -1):
        if q[k:k + L].all(): return round(k * F, 2)
words = [w for s in json.load(open(spec["words"])) for w in s["w"]] if spec.get("words") else []
inside = lambda w, a, b: a <= (w["a"] + w["b"]) / 2 < b
new, bad = [], []
for i, c in enumerate(spec["cuts"]):
    a, b = in_pt(c[0]), out_pt(c[1])
    if a is None or b is None: bad.append(f"cut {i} {c[0]}-{c[1]}: no gate-quiet point within 1.5 s"); new.append(list(c)); continue
    if new and new[-1][0] <= a < new[-1][1]: a = new[-1][1]   # never overlap the previous cut (chronological neighbours only)
    add = [w["w"].strip() for w in words if inside(w, a, b) and not inside(w, c[0], c[1])]
    drop = [w["w"].strip() for w in words if inside(w, c[0], c[1]) and not inside(w, a, b)]
    print(f"cut {i}: {c[0]:.2f}-{c[1]:.2f} -> {a:.2f}-{b:.2f}" + (f"  ADDS {add}" if add else "") + (f"  DROPS {drop}" if drop else ""))
    new.append([a, b] + list(c[2:]))
spec["cuts"] = new; json.dump(spec, open(sys.argv[2], "w"), indent=1)
for l in bad: print("PROBLEM", l)
print("total", round(sum(c[1] - c[0] for c in new), 2), "s, was", round(sum(c[1] - c[0] for c in json.load(open(sys.argv[1]))["cuts"]), 2))
