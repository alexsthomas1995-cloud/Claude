"""Trims/tightens the chosen takes, places everything on the clock, mixes audio.
Writes episode/timeline.js (drives the animation) and output/mix.wav."""
import json, subprocess, io, numpy as np, librosa, soundfile as sf, pyloudnorm as pyln
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; SR = 44100
# line: take, tempo, pitch ratio, longest allowed inner pause, gap before the line
DP = 1.16
PICK = {"g1": (1, 1.10, 1, .07), "d1": (2, 1.2, DP, .10), "d2": (2, 1.08, DP, .1), "d3": (2, 1.05, DP, .1),
        "d4": (1, 1.12, DP, .16), "g2": (1, 1.0, 1, .26), "d5": (2, 1.08, DP, .22), "d6": (2, .96, 1.1, .1),
        "a1": (3, 1.05, 1, .1), "d7": (2, 1.1, DP, .07), "a2": (3, 1.05, 1, .1), "d8": (2, 1.08, DP, .12), "a3": (1, 1.1, 1, .12)}
def load(p): return librosa.load(p, sr=SR)[0]
def rms(y, h=441): return librosa.feature.rms(y=y, frame_length=1764, hop_length=h)[0]
def process(k):
    take, tempo, pitch, maxgap = PICK[k]
    y = load(ROOT/f"voices/{k}_take{take}.mp3"); a = json.loads((ROOT/f"voices/{k}_take{take}.json").read_text())["alignment"]
    r = rms(y); on = r > r.max()*.035; idx = np.where(on)[0]
    keep, i = [], idx[0]
    runs = np.split(idx, np.where(np.diff(idx) > 1)[0]+1)
    half = maxgap/2; segs = []
    for q in runs:
        s, e = q[0]*.01, (q[-1]+1)*.01
        if segs and s-segs[-1][1] <= maxgap: segs[-1][1] = e
        else: segs.append([s, e])
    segs = [[max(0, s-(half if n else .02)), e+(half if n < len(segs)-1 else .06)] for n, (s, e) in enumerate(segs)]
    out, mp, t = [], [], 0
    for s, e in segs:
        c = y[int(s*SR):int(e*SR)].copy(); f = min(220, len(c)//4); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f)
        out.append(c); mp.append((s, e, t)); t += len(c)/SR
    def m(x):
        for s, e, o in mp:
            if x < s: return o/tempo
            if x <= e: return (o+x-s)/tempo
        return t/tempo
    tmp = ROOT/"output/_a.wav"; tm2 = ROOT/"output/_b.wav"; sf.write(tmp, np.concatenate(out), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"rubberband=tempo={tempo}:pitch={pitch}", "-ar", str(SR), tm2], check=True)
    z = sf.read(tm2)[0]; tmp.unlink(); tm2.unlink()
    txt = a["characters"]; start = "".join(txt).index("]")+2
    chars = [[c, m(s), m(e)] for c, s, e in zip(txt, a["character_start_times_seconds"], a["character_end_times_seconds"])][start:]
    words, w = [], None
    for c, s, e in chars:
        if c == " ": w = None; continue
        if w is None: w = {"w": "", "s": s}; words.append(w)
        w["w"] += c; w["e"] = e
    target = -23 if k == "d6" else -17
    z = z*10**((target-pyln.Meter(SR, block_size=.3).integrated_loudness(z))/20)
    r = rms(z); r = r/np.percentile(r, 95)
    return z, chars, words, r
L = {k: process(k) for k in PICK}; D = {k: len(v[0])/SR for k, v in L.items()}
at, ev = {}, {}
at["g1"] = .03
ev["buzz"] = at["g1"]+L["g1"][2][4]["s"]-.02   # phone goes off on "talk to her"
ev["poof"] = at["g1"]+D["g1"]+.12
at["d1"] = ev["poof"]+.2
at["d2"] = at["d1"]+D["d1"]+.08
ev["smash"] = at["d2"]+D["d2"]+.06
at["d3"] = ev["smash"]+.8
ev["shoulder"] = at["d3"]+D["d3"]+.12
at["d4"] = ev["shoulder"]+.1
W = lambda k, n: at[k]+L[k][2][n]["s"]
ev["phone"] = W("d4", 2)
ev["insert"] = W("d4", 5)-.05
ev["insert_end"] = W("d4", 11)-.05
ev["dream"] = at["d4"]+D["d4"]+.12
at["g2"] = ev["dream"]+.2
ev["pin"] = at["g2"]+D["g2"]+.12
at["d5"] = ev["pin"]+.3
ev["susp"] = at["d5"]+D["d5"]+.1      # will he / won't he
ev["dart"] = ev["susp"]+.7
ev["step"] = ev["dart"]+1.6
ev["buzz2"] = ev["step"]+.65
ev["bed"] = ev["buzz2"]+.6
ev["sigh"] = ev["bed"]+.25
ev["toss"] = ev["sigh"]+1.05
ev["bin"] = ev["toss"]+.5
ev["covers"] = ev["bin"]+.4
ev["hold"] = ev["covers"]+.5
ev["peek"] = ev["hold"]+1.2
at["d6"] = ev["peek"]+.25
ev["angel"] = at["d6"]+D["d6"]+.15
at["a1"] = ev["angel"]+.3
at["d7"] = at["a1"]+D["a1"]-.08
at["a2"] = at["d7"]+D["d7"]+.05
at["d8"] = at["a2"]+D["a2"]-.05
at["a3"] = at["d8"]+D["d8"]+.03
ev["flip"] = at["a3"]+L["a3"][2][3]["s"]+.1   # he flips it on "detox"
ev["gone"] = max(ev["flip"]+.4, at["a3"]+D["a3"]-.1)
ev["cta"] = ev["gone"]+.55
ev["card2"] = ev["cta"]+.6
END = round(ev["cta"]+2.8, 2)
N = int(END*SR); vo, mu, fx = np.zeros(N), np.zeros(N), np.zeros(N)
def put(b, y, t, g=1):
    i = int(t*SR); n = min(len(y), N-i); b[i:i+n] += y[:n]*g
for k in L: put(vo, L[k][0], at[k])
def S(name, t, db, maxlen=None, trim=True):
    y = load(ROOT/f"assets/audio/{name}.mp3")
    if trim: y = librosa.effects.trim(y, top_db=30)[0]
    if maxlen: y = y[:int(maxlen*SR)]; f = int(.05*SR); y[-f:] *= np.linspace(1, 0, f)
    put(fx, y/abs(y).max(), t, 10**(db/20))
S("poof", ev["poof"], -9, .6); S("pop", ev["poof"], -13)
S("scratch", ev["smash"]-.03, -13, .5); S("crowd", ev["smash"]+.35, -27, 1.0)
S("whoosh", ev["shoulder"]-.1, -17); S("buzz", ev["buzz"], -11); S("buzz", ev["phone"], -18); S("whoosh", ev["insert"]-.1, -20)
sw = [ev["insert"]+.15+.5*i for i in range(20) if ev["insert"]+.15+.5*i < ev["insert_end"]-.2]
for s in sw: S("swipe", s, -20, .3)
S("sparkle", ev["dream"], -19)
S("heart", ev["susp"], -9, ev["bed"]-ev["susp"]); S("roll", ev["dart"], -17, ev["bed"]-ev["dart"])
S("buzz", ev["dart"]+.5, -13, .5); S("buzz", ev["buzz2"], -8, .4); S("pop", ev["pin"], -7)
y = load(ROOT/"voices/sigh_take3.mp3"); y = y[:int(1.05*SR)]; y[-int(.4*SR):] *= np.linspace(1, 0, int(.4*SR)); put(fx, y/abs(y).max(), ev["sigh"], 10**(-13/20))
S("toss", ev["toss"]+.1, -16); S("bin", ev["bin"], -12); S("covers", ev["covers"], -19, .7)
S("boing", ev["peek"]+.02, -25); S("chime", ev["angel"], -13); S("pop", at["d7"]-.05, -17); S("slurp", at["d7"]+D["d7"]*.55, -19); S("flip", ev["flip"], -8); S("poof", ev["gone"], -9, .6); S("pop", ev["gone"], -13); S("pop", ev["card2"], -14); S("whoosh", ev["cta"]-.02, -15); S("pop", ev["cta"]+.4, -17)
def M(name, t0, t1, db, src=0, fi=.01, fo=.05):
    y = load(ROOT/f"assets/audio/{name}.mp3"); y = y*10**((-23-pyln.Meter(SR).integrated_loudness(y))/20)
    y = y[int(src*SR):int((src+t1-t0)*SR)].copy(); a, b = int(fi*SR), int(fo*SR)
    y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b); put(mu, y, t0, 10**(db/20))
M("m_park", 0, ev["poof"], 0, .0)
M("m_devil", ev["poof"], ev["smash"], 0)
M("m_devil", ev["shoulder"], ev["dream"], 0, ev["smash"]-ev["poof"])
M("m_park", ev["dream"], ev["pin"], -1, 4, .2, .02)
M("m_devil", ev["pin"]+.25, ev["susp"], 0, 12)
M("m_angel", ev["angel"]+.1, ev["cta"], 0, 0, .1, .1); M("m_end", ev["cta"], END, 2, 0, .01, .3)
# duck music under the voice
env = np.repeat(np.clip(rms(vo)/.03, 0, 1), 441)[:N]; env = np.pad(env, (0, N-len(env)))
k = np.hanning(int(.16*SR)); env = np.convolve(env, k/k.sum(), "same"); mu *= 10**(-6*env/20)
# bedroom: barely-there room tone
rng = np.random.default_rng(1); br = np.cumsum(rng.normal(size=N)); br -= np.convolve(br, np.ones(2000)/2000, "same"); br /= abs(br).max()
i, j = int(ev["bed"]*SR), int(ev["angel"]*SR); fx[i:j] += br[i:j]*10**(-44/20)
mix = vo+mu+fx; meter = pyln.Meter(SR)
sp = np.concatenate([vo[int(at[k]*SR):int((at[k]+D[k])*SR)] for k in L if k != "d6"]); mm = np.concatenate([mu[int(at[k]*SR):int((at[k]+D[k])*SR)] for k in L if k not in("d6","d3")])
print("voice %.1f LUFS, music under voice %.1f LUFS" % (meter.integrated_loudness(sp), meter.integrated_loudness(mm)))
wav = ROOT/"output/mix.wav"
g = -14-meter.integrated_loudness(mix)
for _ in range(4):
    sf.write(ROOT/"output/_m.wav", np.stack([mix*10**(g/20)]*2, 1), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ROOT/"output/_m.wav", "-af", "aresample=176400,alimiter=limit=0.82:attack=3:release=60:level=0,aresample=44100", wav], check=True)
    l = meter.integrated_loudness(sf.read(wav)[0]); g += -14-l
(ROOT/"output/_m.wav").unlink(); print("mix %.2f LUFS" % l)
lines = {k: {"at": at[k], "dur": D[k], "chars": [[c, round(s+at[k], 3), round(e+at[k], 3)] for c, s, e in L[k][1]],
  "words": [{"w": w["w"], "s": round(w["s"]+at[k], 3), "e": round(w["e"]+at[k], 3)} for w in L[k][2]], "rms": [round(float(x), 2) for x in L[k][3]]} for k in L}
(ROOT/"episode").mkdir(exist_ok=True)
(ROOT/"episode/timeline.js").write_text("window.TL = "+json.dumps({"end": END, "ev": ev, "swipes": sw, "lines": lines})+";\n")
print("END", END); [print(f"{a:10s}{b:6.2f}") for a, b in sorted({**ev, **{k: v for k, v in at.items()}}.items(), key=lambda x: x[1])]; print({k: round(v, 2) for k, v in D.items()})
