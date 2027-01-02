# kel_cut.py <spec.json> <workdir> <out.mp4>
# Street-interview cut straight from a DJI source (local path or Drive URL; ffmpeg seeks with HTTP ranges).
# spec: {"src": url|path, "wav": "a0004.wav" (48k mono of src), "words": "t0004.json" (tx.py output),
#        "cuts": [[a, b, "A"|"G"], ...]  (A = Kel's question / follow-up, yellow; G = guest, white),
#        "fix": {"wrong": "right"}, "cta": 7.0 (card-game bubble start, null = none), "hold": 1.0,
#        "music": "bed.mp3", "music_off": 0, "zoom_alt": true}
# Style = Dec 1-3 kel_N0xxx cuts: opens on the question, wordmark top-left, captions centred inside x 170-910,
# sentence-complete cuts (choose a/b in pauses), quiet music bed ducked under the voice, -14 LUFS.
import sys, json, subprocess, re, os, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt
from PIL import ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); import cutgate
spec = json.load(open(sys.argv[1])); W = sys.argv[2]; OUT = sys.argv[3]
os.makedirs(f"{W}/segs", exist_ok=True)
FPS = 24000 / 1001; SR = 48000; RN = "/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn"
def run(c): subprocess.run(c, shell=True, check=True)
cuts = spec["cuts"]; HOLD = spec.get("hold", 0.0)   # 26 Dec: no end hold by default (frozen or live holds looked like a glitch)
FREEZE = spec.get("hold_freeze", False)   # hold on a frozen copy of the last frame (cut ends exactly at b, then tpad clone)
CAPTAIL = spec.get("cap_tail", 0)   # last caption holds to the clip end (playbook QA lesson 26 Dec); >0 ends it that early
# ---------- frame-exact plan + alternating punch-in on consecutive guest cuts
plan = []; z = 1.0; gprev = False
for i, c in enumerate(cuts):
    a, b, sp = c[:3]; n = round((b - a) * FPS)
    if sp == "G":
        z = (1.10 if z == 1.0 else 1.0) if gprev else 1.0; gprev = True
    else:
        z = 1.0; gprev = False
    plan.append(dict(a=a, n=n, sp=sp, z=z, cap=c[3] if len(c) > 3 else None, fd=c[4] if len(c) > 4 else [0.008, 0.008]))
# ---------- cut gate, check 1 (20 Dec): every out-point >= 250 ms after the last sound, in-point before the first sound.
# Runs on the exact frame-rounded cut ends. A FAIL stops here, before anything is rendered.
raw, sr = sf.read(spec["wav"], dtype="float64"); assert sr == SR
if raw.ndim > 1: raw = raw.mean(1)
GATE = f"{W}/gate.txt"
cutgate.pre_render(raw, SR, [(p["a"], p["a"] + p["n"] / FPS) for p in plan], GATE)
SRC = spec["src"]
for i, p in enumerate(plan):
    fn = f"{W}/segs/n{i}.mp4"
    if os.path.exists(fn) and spec.get("reuse"): continue
    vf = "scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709"
    ZS = spec.get("zooms")   # optional per-cut close-ups: [zoom, face_cx, face_cy] (fractions of the source frame) or null
    if ZS and ZS[i] and isinstance(ZS[i][0], list):   # several framings inside one cut: [[t_abs, zoom, cx, cy], ...] (video only)
        ks = ZS[i]; last = i == len(plan) - 1; pieces = []
        bnd = [round((k[0] - p["a"]) * FPS) for k in ks] + [p["n"]]; bnd[0] = 0
        for j, k in enumerate(ks):
            _, zz, fx, fy = k; nf = bnd[j + 1] - bnd[j] + (round(HOLD * FPS) if last and j == len(ks) - 1 else 0)
            v2 = (f"crop=iw/{zz}:ih/{zz}:'min(max(0,iw*{fx}-iw/{zz}/2),iw-iw/{zz})':'min(max(0,ih*{fy}-ih/{zz}*0.36),ih-ih/{zz})',"
                  "scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709")
            if last and j == len(ks) - 1 and HOLD > 0: v2 += f",tpad=stop_mode=clone:stop_duration={HOLD}"
            te = f":end_frame={bnd[j + 1]}" if FREEZE and last and j == len(ks) - 1 else ""   # stop live frames at b
            pf = f"{W}/segs/n{i}_{j}.mp4"; pieces.append(pf)
            # same seek as an unsplit cut, then pick frames by number: splits are frame-exact (no repeated/skipped frame)
            run(f"ffmpeg -nostdin -v error -y -ss {p['a']:.4f} -i \"{SRC}\" -an -frames:v {nf} "
                f"-vf \"fps=24000/1001,trim=start_frame={bnd[j]}{te},setpts=PTS-STARTPTS,{v2},format=yuv420p\" -r 24000/1001 -c:v libx264 -preset veryfast -crf 12 "
                f"-colorspace bt709 -color_primaries bt709 -color_trc bt709 {pf}")
        open(f"{W}/segs/k{i}.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in pieces))
        run(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {W}/segs/k{i}.txt -c copy {fn}")
        continue
    if ZS and ZS[i]:         # crop around the speaker's face, face kept at 36 % of the frame height
        zz, fx, fy = ZS[i]
        vf = (f"crop=iw/{zz}:ih/{zz}:'min(max(0,iw*{fx}-iw/{zz}/2),iw-iw/{zz})':'min(max(0,ih*{fy}-ih/{zz}*0.36),ih-ih/{zz})',"
              "scale=1080:1920:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709")
    elif p["z"] != 1.0:
        zz = p["z"]; vf += f",crop=iw/{zz}:ih/{zz}:(iw-iw/{zz})/2:(ih-ih/{zz})*0.30,scale=1080:1920:flags=lanczos"
    if i == len(plan) - 1 and HOLD > 0:
        if FREEZE: vf += f",fps=24000/1001,trim=end_frame={p['n']},setpts=PTS-STARTPTS"   # no live frames after b
        vf += f",tpad=stop_mode=clone:stop_duration={HOLD}"
    run(f"ffmpeg -nostdin -v error -y -ss {p['a']:.4f} -i \"{SRC}\" -an -frames:v {p['n'] + (round(HOLD*FPS) if i == len(plan)-1 else 0)} "
        f"-vf \"{vf},fps=24000/1001,format=yuv420p\" -r 24000/1001 -c:v libx264 -preset veryfast -crf 12 "
        f"-colorspace bt709 -color_primaries bt709 -color_trc bt709 {fn}")
open(f"{W}/segs/list.txt", "w").write("".join(f"file 'n{i}.mp4'\n" for i in range(len(plan))))
# ---------- audio: guest = RNN-denoised 80/20, Kel raw ~1.5 LU under guest
dn = f"{W}/dn.wav"
if not os.path.exists(dn):
    run(f"ffmpeg -nostdin -v error -y -i {spec['wav']} -af arnndn=m={RN}:mix=0.8 -ar 48000 -ac 1 {dn}")
den, _ = sf.read(dn, dtype="float64"); n = min(len(raw), len(den)); raw = raw[:n]; den = den[:n]
if spec.get("denoise", True) is False: den = raw.copy()   # podcast: Alex prefers the raw sound (19 Dec)
hp = butter(2, 90, 'hp', fs=SR, output='sos'); guest = sosfiltfilt(hp, den); alex = sosfiltfilt(hp, raw)
meter = pyln.Meter(SR)
def L(x, spans): return meter.integrated_loudness(np.concatenate([x[int(a*SR):int(b*SR)] for a, b in spans]))
AS = [(p["a"], p["a"] + p["n"]/FPS) for p in plan if p["sp"] == "A"]
GS = [(p["a"], p["a"] + p["n"]/FPS) for p in plan if p["sp"] == "G"]
ga = 10 ** ((L(guest, GS) - 1.5 - L(alex, AS)) / 20) if AS and GS else 1.0
f = int(0.008 * SR); parts = []; marks = []; t = 0
for p in plan:
    a = int(round(p["a"] * SR)); m = int(round(p["n"] / FPS * SR))
    seg = (alex * ga if p["sp"] == "A" else guest)[a:a+m].copy()
    fi = max(f, int(p["fd"][0] * SR)); fo = max(f, int(p["fd"][1] * SR))  # per-cut fades: cut[4] = [in_s, out_s]
    seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
    parts.append(seg); marks.append(t); t += p["n"] / FPS
parts.append(np.zeros(int(round(HOLD * SR)))); y = np.concatenate(parts); END = t + HOLD
sf.write(f"{W}/dialog_stem.wav", y, SR, subtype="FLOAT")
def lufs(fn):
    o = subprocess.run(f"ffmpeg -hide_banner -i {fn} -af ebur128=peak=true -f null - 2>&1 | grep -E '^\\s+(I|Peak):' | tail -2",
                       shell=True, capture_output=True, text=True).stdout
    v = re.findall(r"-?\d+\.\d", o); return float(v[0]), float(v[1])
I0, _ = lufs(f"{W}/dialog_stem.wav"); pre = -24 - I0
mus = spec.get("music"); mvol = spec.get("music_db", -27)
def master(mk):
    chain = (f"[0:a]volume={pre:.2f}dB,acompressor=threshold=-26dB:ratio=3:attack=10:release=150:knee=6,"
             f"acompressor=threshold=-16dB:ratio=4:attack=3:release=80:knee=4,volume={mk:.2f}dB,asplit=2[v][sc];")
    if mus:
        chain += (f"[1:a]atrim={spec.get('music_off',0)},asetpts=PTS-STARTPTS,aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,"
                  f"atrim=0:{END:.3f},afade=t=in:d=0.8,afade=t=out:st={END-1.2:.3f}:d=1.2,volume={mvol}dB[m0];"
                  f"[m0][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=400:makeup=1[m];"
                  f"[v][m]amix=inputs=2:normalize=0:duration=first[mx];")
    else:
        chain += "[sc]anullsink;[v]anull[mx];"
    chain += "[mx]aresample=192000,alimiter=limit=0.75:attack=1:release=50:level=false:asc=1,aresample=48000,pan=stereo|c0=c0|c1=c0[o]"
    ins = f"-i {W}/dialog_stem.wav" + (f" -i {mus}" if mus else "")
    run(f"ffmpeg -nostdin -v error -y {ins} -filter_complex \"{chain}\" -map \"[o]\" -c:a pcm_s24le {W}/master.wav")
    return lufs(f"{W}/master.wav")
mk = 10.0
for _ in range(6):
    I, P = master(mk)
    if abs(I + 14) < 0.3: break
    mk += (-14 - I)
print("master", I, P)
# ---------- captions from transcript words inside each cut (verbatim), phrases that fit x 170-910
words = [w for s in json.load(open(spec["words"])) for w in s["w"]]
FX = spec.get("fix", {})
PF = ImageFont.truetype("/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf", 86); MAXW = 740
def width(s, fs=86): return PF.getlength(s) * fs / 86
def ts(x): x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
def clean(s):
    for k, v in FX.items(): s = s.replace(k, v)
    return s
def phrases(ws):
    out = []; cur = []
    for k, w in enumerate(ws):
        cur.append(w); txt = clean("".join(x["w"] for x in cur).strip())
        nxt = ws[k+1] if k + 1 < len(ws) else None
        brk = (nxt is None or txt[-1] in ".,?!;:" or len(cur) >= 5 or
               width(clean("".join(x["w"] for x in cur + [nxt]).strip())) > MAXW or (nxt and nxt["a"] - w["b"] > 0.35))
        if brk and (len(cur) >= 2 or nxt is None or txt[-1] in ".,?!" or (nxt and nxt["a"] - w["b"] > 0.35)):
            out.append((txt, cur[0]["a"], cur[-1]["b"])); cur = []
    if cur: out.append((clean("".join(x["w"] for x in cur).strip()), cur[0]["a"], cur[-1]["b"]))
    return out
def wrap2(s):
    if width(s) <= MAXW: return s
    ws = s.split(); best = None
    for k in range(1, len(ws)):
        l1, l2 = " ".join(ws[:k]), " ".join(ws[k:]); m = max(width(l1), width(l2))
        if best is None or m < best[0]: best = (m, l1 + "\\N" + l2)
    return best[1]
hdr = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "k05/captions.ass")).read().split("[Events]")[0] + \
      "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
POS = {"A": (540, 1080), "G": (540, 1320)}
ev = []; txtlog = []; captxt = {}   # captxt: caption words per cut, for the gate's word check
def fsz(t):
    w = max(width(l) for l in t.split("\\N")); return 86 if w <= MAXW else max(66, int(86 * MAXW / w))
NEW = spec.get("style") == "dec17"   # 17 Dec playbook: BIG 1-2-word opening question, small low answer captions, no bubble
if NEW: CY = spec.get("cap_y", 1370); POS = {"A": (540, CY), "G": (540, CY)}   # cap_y: lower the answer captions when a face sits at 1370 (e.g. close-ups with a child on a lap)
BIGG = NEW and spec.get("g_big", True); BFS = spec.get("g_fs", 100)   # big interviewee captions: DEFAULT for dec17 street interviews (Alex approved 19 Dec); "g_big": false turns them off
QY = spec.get("q_y", 960)   # opening-question centre y; move it when a face sits at mid-frame
WEAK = set("a an the of to in on at for with and but or so as my your our their his her its I how what which who when where is are was".split())
def align(toks, ws, a0, b0):
    """start time of each caption token, taken from the transcript word it matches (char-level alignment); gaps interpolated"""
    import difflib
    nz = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    tc, ti = "", []
    for k, t in enumerate(toks): n = nz(t); tc += n; ti += [k] * len(n)
    wc, wt = "", []
    for w in ws: n = nz(w["w"]); wc += n; wt += [w["a"]] * len(n)
    out = [None] * len(toks)
    for bl in difflib.SequenceMatcher(None, tc, wc, autojunk=False).get_matching_blocks():
        for d in range(bl.size):
            k = ti[bl.a + d]
            if out[k] is None and (bl.a + d == 0 or ti[bl.a + d - 1] != k): out[k] = wt[bl.b + d]
    known = [(k, t) for k, t in enumerate(out) if t is not None]
    if not known: return [a0 + (b0 - a0) * k / max(1, len(toks)) for k in range(len(toks))]
    for k in range(len(toks)):
        if out[k] is None:
            lo = max([q for q in known if q[0] < k], default=None, key=lambda q: q[0]); hi = min([q for q in known if q[0] > k], default=None, key=lambda q: q[0])
            if lo and hi: out[k] = lo[1] + (hi[1] - lo[1]) * (k - lo[0]) / (hi[0] - lo[0])
            else: out[k] = (lo or hi)[1]
    for k in range(1, len(out)): out[k] = max(out[k], out[k-1])
    return out
def chunks(toks):
    """split one caption phrase into 1-3-word lines: few lines, no 1-word orphans, never end a line on a weak word"""
    T = len(toks); best = {T: (0, [])}
    for j in range(T - 1, -1, -1):
        cands = []
        for n in (1, 2, 3):
            if j + n > T: break
            s = " ".join(toks[j:j + n]); last = toks[j + n - 1]; c = 1 + best[j + n][0]
            if n == 1 and T > 1: c += 0.5 if len(last) >= 8 else 2.5
            if j + n < T and nz0(last) in WEAK: c += 3
            if j + n < T and any(t[-1] in ",.?!" for t in toks[j:j + n - 1]): c += 2
            if width(s, 80) > MAXW: c += 100
            cands.append((c, [n] + best[j + n][1]))
        best[j] = min(cands)
    return best[0][1]
nz0 = lambda x: re.sub(r"[^A-Za-z']", "", x).lower() if re.sub(r"[^A-Za-z']", "", x) != "I" else "I"
def bigq(p, ws, s_out, e_out):
    """opening question as BIG centred yellow text, 1-2 words at a time, timed to the spoken words"""
    toks = (" ".join(t.lstrip("!") for t, _ in p["cap"]).replace("\\N", " ") if p["cap"] else clean("".join(w["w"] for w in ws))).split()
    t0 = align(toks, ws, p["a"], p["a"] + p["n"] / FPS)
    if p["cap"]:   # "!text" entry: its words start no earlier than the spec time (Whisper stretched a word back over a pause; k1227)
        q = 0
        for t, st in p["cap"]:
            m = len(t.lstrip("!").replace("\\N", " ").split())
            if t.startswith("!"): t0[q:q + m] = [max(v, st) for v in t0[q:q + m]]
            q += m
    grp = []; k = 0
    while k < len(toks):
        n = 1 if len(toks[k]) >= 7 or k + 1 == len(toks) or len(toks[k + 1]) >= 8 else 2
        grp.append((" ".join(toks[k:k + n]), t0[k])); k += n
    for j, (txt, a) in enumerate(grp):
        st = s_out if j == 0 else s_out + max(0, a - p["a"])
        en = s_out + grp[j + 1][1] - p["a"] if j + 1 < len(grp) else e_out
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},SH,,0,0,0,,{{\\an5\\pos(543,{QY+5})\\blur8\\fs116}}{txt}")
        ev.append(f"Dialogue: 2,{ts(st)},{ts(en)},A,,0,0,0,,{{\\an5\\pos(540,{QY})\\fs116}}{txt}")
    return " ".join(t for t, _ in grp)
PINFIRST = spec.get("pin_first", False); LASTCAP = None   # see the caption loop below
for i, p in enumerate(plan):
    s_out = marks[i]; dur = p["n"] / FPS; e_out = s_out + dur + (HOLD if i == len(plan) - 1 else 0)
    if NEW and p["sp"] == "A" and (i == 0 or spec.get("bigq_all") or i in spec.get("bigq_idx", [])):   # bigq_all: every question cut in big yellow (promo reels); bigq_idx: extra cut indices in big yellow (an opening question split at a pause, k1227)
        ws0 = [w for w in words if p["a"] - 0.05 <= (w["a"] + w["b"]) / 2 < p["a"] + dur]
        # "G|text" entries in the question's caption list = the guest's reaction inside the same cut (no gate-quiet pause
        # between question and reaction): shown as big white guest captions, not as part of the yellow question (k1218)
        gc = [c for c in (p["cap"] or []) if c[0].startswith("G|")]
        if not gc:
            txtlog.append(("A", bigq(p, ws0, s_out, e_out))); captxt[i] = txtlog[-1][1]; continue
        qt = bigq(dict(p, cap=[c for c in p["cap"] if not c[0].startswith("G|")]), [w for w in ws0 if w["a"] < gc[0][1]],
                  s_out, s_out + gc[0][1] - p["a"])
        txtlog.append(("A", qt)); big = []
        for k, (t, st) in enumerate(gc):   # same 1-3-word lines as the guest cuts, timed to the transcript words
            toks = t[2:].split(); nb = gc[k + 1][1] if k + 1 < len(gc) else p["a"] + dur
            tms = align(toks, [w for w in ws0 if st - 0.3 <= w["a"] < nb], st, nb); q = 0
            for nn in chunks(toks):
                big.append((" ".join(toks[q:q + nn]), st if q == 0 else max(st, tms[q]))); q += nn
        for k, (t, st) in enumerate(big):
            st0 = s_out + st - p["a"]
            en = s_out + big[k + 1][1] - p["a"] if k + 1 < len(big) else e_out - (CAPTAIL if i == len(plan) - 1 else 0)
            fs = min(BFS, int(BFS * MAXW / max(1, width(t, BFS)))); x, yy = POS["G"]
            ev.append(f"Dialogue: 1,{ts(st0)},{ts(en)},SH,,0,0,0,,{{\\an2\\pos({x+2},{yy+3})\\blur4\\fs{fs}}}{t}")
            ev.append(f"Dialogue: 2,{ts(st0)},{ts(en)},G,,0,0,0,,{{\\an2\\pos({x},{yy})\\fs{fs}\\bord5\\3c&H000000&}}{t}")
        txtlog.append(("G", " ".join(c[0][2:] for c in gc))); captxt[i] = qt + " " + txtlog[-1][1]; continue
    ws = [w for w in words if p["a"] - 0.05 <= (w["a"] + w["b"]) / 2 < p["a"] + dur]; PIN = set()
    if p["cap"]:   # explicit captions: [[text, src_time], ...] (text may hold \\N)
        PIN = {t.lstrip("!") for t, _ in p["cap"] if t.startswith("!")}   # "!text": keep the spec time (Whisper start was wrong)
        caps = [(wrap2(t.lstrip("!")) if "\\N" not in t else t.lstrip("!"), max(p["a"], st), 0) for t, st in p["cap"]]
    elif not ws: continue
    elif p["sp"] == "A":   # whole question on one screen (up to 2 lines), held for the segment
        caps = [(wrap2(clean("".join(w["w"] for w in ws).strip())), ws[0]["a"], ws[-1]["b"])]
    elif not p["cap"]:
        caps = phrases(ws)
    if NEW and p["sp"] == "A" and len(caps) == 1 and "\\N" in caps[0][0]:
        # follow-up questions: one short line at a time (safe zone x 60-900), timed by length over the cut
        ls = caps[0][0].split("\\N"); tot = sum(len(l) for l in ls); t0 = p["a"]; span = p["n"] / FPS - 0.2; caps = []
        for l in ls: caps.append((l, t0, 0)); t0 += span * len(l) / tot
    txtlog.append((p["sp"], " ".join(c[0].replace("\\N", " ") for c in caps).replace("~", " "))); captxt[i] = txtlog[-1][1]   # "~" = keep two words on one caption line
    if BIGG and p["sp"] == "G":   # 19 Dec (Alex): interviewee captions much bigger, 1-3 words per line, word-timed
        seg_end = p["a"] + dur; big = []
        alltok = [(k, t) for k, (txt, _, _) in enumerate(caps) for t in txt.replace("\\N", " ").split()]
        tt = align([t for _, t in alltok], ws, p["a"], seg_end); j = 0
        for k, (txt, a, _) in enumerate(caps):
            toks = txt.replace("\\N", " ").split(); tms = tt[j:j + len(toks)]; j += len(toks); q = 0
            for n in chunks(toks):
                big.append((" ".join(toks[q:q + n]).replace("~", " "), max(a, tms[q]) if q == 0 and txt.replace("\\N", " ") in PIN else tms[q], 0)); q += n
        caps = big
    for k, (txt, a, b) in enumerate(caps):
        st = s_out if k == 0 else s_out + max(0, a - p["a"])
        if k == 0 and PINFIRST and p["cap"] and p["cap"][0][0].startswith("!") and a > p["a"]:
            # pin_first (k1227 ego v5, default off): a "!"-pinned FIRST caption of a cut starts at its spec time; the
            # previous caption is held until then if it ended at this cut's start, else the screen is blank until then
            st = s_out + (a - p["a"])
            if LASTCAP and abs(LASTCAP[0] - s_out) < 1e-6:
                for j in LASTCAP[1]: f = ev[j].split(",", 3); f[2] = ts(st); ev[j] = ",".join(f)
        en = (s_out + caps[k+1][1] - p["a"]) if k + 1 < len(caps) else e_out - (CAPTAIL if i == len(plan) - 1 else 0)
        x, yy = POS[p["sp"]]; fs = 58 if NEW else fsz(txt)
        if BIGG and p["sp"] == "G": fs = min(BFS, int(BFS * MAXW / max(1, width(txt, BFS))))
        if NEW: txt = txt.replace("\\N", " ")
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},SH,,0,0,0,,{{\\an2\\pos({x+2},{yy+3})\\blur{4 if NEW else 5}\\fs{fs}}}{txt}")
        ol = "\\bord5\\3c&H000000&" if BIGG and p["sp"] == "G" else ""
        ev.append(f"Dialogue: 2,{ts(st)},{ts(en)},{p['sp']},,0,0,0,,{{\\an2\\pos({x},{yy})\\fs{fs}{ol}}}{txt}")
        if PINFIRST: LASTCAP = (en, (len(ev) - 2, len(ev) - 1))
ev.append(f"Dialogue: 3,{ts(0)},{ts(END+1)},SH,,0,0,0,,{{\\an7\\pos(62,232)\\fs46\\fsp3\\blur4}}THE\\NCONNECTION\\NLAB")
ev.append(f"Dialogue: 4,{ts(0)},{ts(END+1)},WM,,0,0,0,,{{\\an7\\pos(60,230)}}THE\\NCONNECTION\\NLAB")
if spec.get("cta") is not None and not NEW:
    s0 = spec["cta"]; s1 = s0 + 3.2 + 0.15
    def rr(x0, y0, x1, y1, r):
        return (f"m {x0+r} {y0} l {x1-r} {y0} b {x1} {y0} {x1} {y0} {x1} {y0+r} l {x1} {y1-r} b {x1} {y1} {x1} {y1} {x1-r} {y1} "
                f"l {x0+r+120} {y1} l {x0+90} {y1+34} l {x0+100} {y1} l {x0+r} {y1} b {x0} {y1} {x0} {y1} {x0} {y1-r} l {x0} {y0+r} b {x0} {y0} {x0} {y0} {x0+r} {y0}")
    ev.append(f"Dialogue: 5,{ts(s0-0.15)},{ts(s1)},BOX,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\1c&HFFFFFF&\\1a&H08&\\fad(150,150)\\shad0\\4a&HFF&}}{rr(170,960,910,1110,36)}{{\\p0}}")
    ev.append(f"Dialogue: 6,{ts(s0-0.15)},{ts(s1)},BUB,,0,0,0,,{{\\an5\\pos(540,1035)\\fad(150,150)}}This question came from\\Nour card game.")
open(f"{W}/captions.ass", "w").write(hdr + "\n".join(e.replace("~", " ") for e in ev) + "\n")   # "~" join never shows, in any caption path
open(f"{W}/caption_text.txt", "w").write("\n".join(f"[{s}] {t}" for s, t in txtlog) + "\n")
run(f"cd {W} && ffmpeg -nostdin -v error -y -f concat -safe 0 -i segs/list.txt -i master.wav -filter_complex "
    f"\"[0:v]subtitles=captions.ass:fontsdir=/usr/share/fonts/truetype/croscore,format=yuv420p[v]\" -map \"[v]\" -map 1:a "
    f"-t {END:.3f} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 "
    f"-color_range tv -c:a aac -b:a 256k -movflags +faststart \"{OUT}\"")
d = subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 \"{OUT}\"", shell=True, capture_output=True, text=True).stdout.strip()
print("DONE", OUT, "dur", d, "cuts", len(plan), "END", round(END, 2))
# ---------- cut gate, check 2: each cut of the finished dialogue transcribed on its own vs its captions.
# PASS registers the file for upload; FAIL renames it "... GATE-FAIL.mp4" and exits 3.
cutgate.post_render(OUT, f"{W}/dialog_stem.wav", [(marks[i], marks[i] + p["n"] / FPS) for i, p in enumerate(plan)],
                    [captxt.get(i) for i in range(len(plan))], GATE)
