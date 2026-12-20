# mkspec.py out.json spec_base.json : spans -> cuts with internal pauses > GAP trimmed
import sys, json, numpy as np, soundfile as sf
spec = json.load(open(sys.argv[2])); x, sr = sf.read(spec['wav'], dtype='float64'); h = sr // 100
def db(a, b):
    s = x[int(a*sr):int(b*sr)]; n = len(s)//h
    return 20*np.log10(np.sqrt((s[:n*h].reshape(n, h)**2).mean(1))+1e-9)
GAP, TH, PRE, POST = 0.45, spec.get('th', -40), 0.12, 0.15
def split(a, b):
    d = db(a, b); on = d > TH; runs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            runs.append([a+i/100, a+j/100]); i = j
        else: i += 1
    segs = [[a, None]]
    for k in range(1, len(runs)):
        g0, g1 = runs[k-1][1], runs[k][0]
        if g1 - g0 >= GAP:
            segs[-1][1] = round(min(g0+POST, (g0+g1)/2), 2); segs.append([round(max(g1-PRE, (g0+g1)/2), 2), None])
    segs[-1][1] = b
    return segs
cuts = []
for sp in spec.pop('spans'):
    a, b, who = sp[:3]
    for s in (split(a, b) if who == 'G' else [[a, b]]): cuts.append([s[0], s[1], who] + list(sp[3:]))
spec['cuts'] = cuts; json.dump(spec, open(sys.argv[1], 'w'), indent=1)
print(len(cuts), round(sum(c[1]-c[0] for c in cuts), 1)); [print(c) for c in cuts]
