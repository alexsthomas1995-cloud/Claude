# gsplit.py base.json out.json wav : spans -> cuts, trimming only pauses the gate calls quiet (>= MINQ s)
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import cutgate as cg
b = json.load(open(sys.argv[1])); x, sr = sf.read(sys.argv[3]); x = cg._mono(x)
D = cg._env(x, sr); n = len(D); TH = float(np.percentile(D, 5)) + cg.OVER_FLOOR; F = cg.FRAME; q = D < TH
MINQ = float(b.get("minq", 0.6)); cuts = []
for sp in b.pop("spans"):
    a, e, who = sp[:3]; extra = sp[3:]
    ka, ke = int(round(a / F)), int(round(e / F))
    if not q[ka:ka + 5].all(): sys.exit(f"span {a} starts in sound")
    if not q[ke - 27:ke].all(): sys.exit(f"span {e} ends in sound")
    segs = [[a, None]]; k = ka + 5
    while k < ke - 27:
        if q[k]:
            j = k
            while j < ke and q[j]: j += 1
            if (j - k) * F >= MINQ and j < ke - 27:
                segs[-1][1] = round((k + 27) * F, 2); segs.append([round((j - 5) * F, 2), None])
            k = j
        else: k += 1
    segs[-1][1] = e
    for s in segs: cuts.append(s + [who] + extra)
b["cuts"] = cuts; json.dump(b, open(sys.argv[2], "w"), indent=1)
print(len(cuts), round(sum(c[1] - c[0] for c in cuts), 1)); [print(c[:3]) for c in cuts]
