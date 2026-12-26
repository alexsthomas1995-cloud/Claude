"""plan.py: cut plan for the pickup talking head (source times, 24 fps grid, cut-gate legal).
Imported by build.py; run alone to print the plan."""
import json, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, "/home/user/Claude/video-edit/tools"); import cutgate as cg
FPS = 24
W = os.environ.get("W", "/tmp/claude-0/s/462456470915/scratchpad/th_gc")
x, SR = sf.read(f"{W}/a.wav"); x = cg._mono(x); D = cg._env(x, SR)
TH = float(np.percentile(D, 5)) + cg.OVER_FLOOR; N = len(D); Q = D < TH
TAIL, LEAD = 0.27, 0.04          # margins over the gate's 0.25 / 0.03
def g(t): return round(t * FPS) / FPS
def last_sound(t):
    k = min(int(t / .01), N - 1)
    while k > 0 and D[k] < TH: k -= 1
    return (k + 1) * .01
def first_sound(t):
    k = int(t / .01)
    while k < N and D[k] < TH: k += 1
    return k * .01
def out_after(t):                  # first grid frame >= t whose tail >= TAIL
    f = int(np.ceil(t * FPS - 1e-9))
    while f / FPS - last_sound(f / FPS) < TAIL: f += 1
    return f / FPS
def in_before(t):                  # last grid frame <= t whose lead >= LEAD
    f = int(np.floor(t * FPS + 1e-9))
    while first_sound(f / FPS) - f / FPS < LEAD: f -= 1
    return f / FPS
# kept paragraphs (approx source times from the brief; snapped to legal frames below)
PARAS = [
    (1.01, 43.85),     # 1 "There's a dark side ... all game for that."  (coaching dating said continuously: kept verbatim)
    (71.35, 87.16),    # 2 third take "that's when some of the guys ... it's all performance"
    (89.66, 114.13),   # 3 "So I tried this for a month ... I will never forget."  (2.3 s low noise before "so": no legal in-point after 89.66)
    (121.07, 131.61),  # 4 "He said he went down this road of pickup ... dead inside"
    (162.34, 176.94),  # 5 book, second take
    (226.96, 256.77),  # 6 apartment, third take
    (262.53, 274.49),  # 7 "It really set me deeper ... with women."
    (280.69, 332.40),  # 8 "And I share this ... show who you are"
    (338.32, 350.80),  # 9 "So for any man listening ... true confidence"
]
# stumbles removed inside paragraphs: (out after t_a, in before t_b)
STUMBLES = [
    (286.04, 287.76),  # "because [when you look up when you're] when you're a guy" ("because" is 285.71-286.04; QA 26 Dec)
]
MIN_GAP = 0.55       # pauses at least this long get trimmed
SPEECH = 6.0
_s = D >= TH + SPEECH
SP = _s & (np.roll(_s, 1) | np.roll(_s, -1)) & (np.roll(_s, 1) | np.roll(_s, 2) | np.roll(_s, -1) | np.roll(_s, -2))
def plan():
    cuts = []
    for A, B in PARAS:
        a, b = in_before(A), out_after(B)
        rem = [(out_after(s), in_before(e)) for s, e in STUMBLES if a < s < b]
        # pauses inside the paragraph: gaps with no speech-level sound (>= TH+SPEECH dB for >= 30 ms);
        # cut from the first legal out-point after the gap starts to the last legal in-point before it ends
        k = int(a / .01) + 1; kend = int(b / .01) - 1
        while k < kend:
            if not SP[k]:
                j = k
                while j < kend and not SP[j]: j += 1
                if (j - k) * .01 >= MIN_GAP:
                    o, i = out_after(k * .01), in_before(j * .01)
                    if i - o >= 0.15 and not any(r[0] - .01 <= o <= r[1] + .01 or r[0] - .01 <= i <= r[1] + .01 for r in rem): rem.append((o, i))
                k = j
            else: k += 1
        rem.sort(); t = a
        for o, i in rem:
            if o > t: cuts.append((t, o))
            t = max(t, i)
        cuts.append((t, b))
    return [(round(a * FPS) / FPS, round(b * FPS) / FPS) for a, b in cuts if b - a > 0.05]
if __name__ == "__main__":
    C = plan(); T = 0
    for a, b in C:
        print(f"{a:8.3f} {b:8.3f}  dur {b-a:6.3f}  out@{T:7.3f}  lead {first_sound(a)-a:.3f} tail {b-last_sound(b):.3f}")
        T += b - a
    print("total", round(T, 2), "cuts", len(C))
    ok, L = cg.edges(x, SR, C); print(L[-1])
