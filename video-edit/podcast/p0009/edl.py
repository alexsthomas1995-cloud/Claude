# edl.py <words.json> <env.npy> <out_edl.json>
# Kel 12-5 raw 0009 as a long-form podcast: keep everything in order, drop false starts / stray fillers /
# the interviewer's restart, shrink long pauses. Cut points snap to the quietest 20 ms bin nearby.
import json, sys, numpy as np
W = json.load(open(sys.argv[1])); E = np.load(sys.argv[2]); HOP = 0.02
FPS = 24000 / 1001
END = 1008.30                      # after the final "Thank you." (1007.64) + breath
REMOVE = [                         # [from, to] source seconds: first removed word start -> next kept word start
    (113.14, 114.60),  # "it will always | it will always"
    (229.10, 229.72),  # "being | being ready"
    (378.00, 378.86),  # "I | I choose"
    (554.98, 560.14),  # interviewer restart "Well, I'm really curious about, yeah," (Alex)
    (633.18, 635.00),  # "husband I | I traveled"
    (650.24, 651.06),  # "Vishnu I | I was"
    # skipped (no clean pause to cut in): (678.42, 678.76),  # "I | I grew"
    (822.90, 823.20),  # "is | is more relaxed"
    (826.38, 827.84),  # "to | to do"
    (830.12, 831.32),  # "um"
    # skipped (no clean pause to cut in): (881.62, 882.80),  # "we are | we are getting"
    (886.12, 886.32),  # "we | we have"
    # skipped (no clean pause to cut in): (900.06, 900.66),  # "we can | we can just"
    (904.54, 905.30),  # "so so and and" -> "so and"
    # skipped (no clean pause to cut in): (908.48, 908.98),  # "preparation | preparation"
    # skipped (no clean pause to cut in): (915.70, 916.16),  # "I can | I can be"
    # skipped (no clean pause to cut in): (918.16, 918.42),  # "I | I'm getting"
    (923.60, 924.22),  # "uh"
    # skipped (no clean pause to cut in): (954.98, 956.14),  # "um"
    # skipped (no clean pause to cut in): (968.10, 969.04),  # "uh"
]
PAUSE, PRE, POST = 0.80, 0.25, 0.30   # gaps >= PAUSE keep POST after the last word and PRE before the next
SIL_DB, SIL_MIN, SIL_KEEP = -45.0, 1.0, 0.45   # silent runs inside kept speech get shrunk too

def snap(t, w=0.14):
    i0, i1 = max(0, int((t - w) / HOP)), min(len(E) - 1, int((t + w) / HOP))
    return (i0 + int(np.argmin(E[i0:i1 + 1]))) * HOP + HOP / 2

def removed(w):
    return any(a - 0.01 <= w["a"] < b - 0.01 for a, b in REMOVE)

keep_words = [w for w in W if not removed(w) and w["a"] < END]
out = [[0.0, None]]
for p, n in zip(keep_words, keep_words[1:]):
    rem = [r for r in REMOVE if p["b"] - 0.3 <= r[0] and r[1] <= n["a"] + 0.05]
    if rem:                                   # removal: cut tight at the removed words' edges
        out[-1][1] = snap(rem[0][0]); out.append([snap(rem[-1][1]), None])
    elif n["a"] - p["b"] >= PAUSE:            # long pause: keep a breath either side
        out[-1][1] = snap(p["b"] + POST); out.append([snap(n["a"] - PRE), None])
out[-1][1] = END
# shrink silent runs inside spans
final = []
for a, b in out:
    i0, i1 = int(a / HOP), int(b / HOP); q = E[i0:i1] < SIL_DB; cur = a; j = 0
    while j < len(q):
        if q[j]:
            k = j
            while k < len(q) and q[k]: k += 1
            if (k - j) * HOP >= SIL_MIN:
                s0 = (i0 + j) * HOP; s1 = (i0 + k) * HOP
                final.append([cur, s0 + SIL_KEEP / 2]); cur = s1 - SIL_KEEP / 2
            j = k
        else: j += 1
    final.append([cur, b])
# hand-checked points (denoised energy, 20 ms bins): move an IN earlier onto the start of sound / onto the dip,
# and join spans where the "pause" is actually continuous sound
FIX_IN = {114.57: 114.26, 149.32: 148.90, 992.20: 991.95}
NO_CUT = [(170.0, 171.6)]
for f in final:
    for k, v in FIX_IN.items():
        if abs(f[0] - k) < 0.05: f[0] = v
j = []
for f in final:
    if j and any(a <= j[-1][1] and f[0] <= b for a, b in NO_CUT): j[-1][1] = f[1]
    else: j.append(f)
final = j
# frame-align
fa = [[round(a * FPS) / FPS, round(b * FPS) / FPS] for a, b in final if b - a > 0.1]
dur = sum(b - a for a, b in fa)
json.dump({"keep": fa, "fps": FPS}, open(sys.argv[3], "w"), indent=0)
print("segments", len(fa), "duration", round(dur, 2), "from", round(END, 2))
for a, b in fa:
    for t, side in ((a, "in"), (b, "out")):
        v = E[min(len(E) - 1, int(t / HOP))]
        if v > -38 and 0 < t < END: print(f"  loud {side} {t:.2f} {v:.1f} dB")
