# render_short.py <workdir> <cfg.json> — the IMG_9474 style for any single-camera vertical take:
# VAD pause cuts, alternating jump-cut zoom + slow push, word-pop captions (active word yellow, keywords bigger),
# hook text only at the start, full-screen Pixabay b-roll with hard cuts. cfg keys:
#   src, words, out, fps, segs [[a,b]...] (orig s), zoom [per seg], push, cx, cy, broll [[orig_t, file, dur, clip_start, crop_x]],
#   hook [line1, line2], hook_end, keys [...], fixes {"wrong":"Right"}
# Writes <out>_nomusic.mp4 and <out>_voice.wav; music goes on with ../talking-head/add_music.py.
import json, subprocess, sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import cutgate
W = sys.argv[1]; os.chdir(W); C = json.load(open(sys.argv[2]))
FPS = C.get("fps", 25); SRC = C["src"]; OUT = C["out"]; FIX = {k.lower(): v for k, v in C.get("fixes", {}).items()}
SEGS = C["segs"]; ZOOM = C["zoom"]; PUSH = C.get("push", 0.006); CX, CY = C["cx"], C["cy"]
BROLL = C.get("broll", []); HOOK = C.get("hook"); HOOK_END = C.get("hook_end", 0); CLEAN = C.get("captions") == "clean"; KEY = set(C.get("keys", []))

def o(t):  # original -> output time
    acc = 0.0
    for a, b in SEGS:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return acc
TOT = sum(b - a for a, b in SEGS)

# ---- cut gate, check 1 (20 Dec): every cut out >= 250 ms after the last sound, in before the first sound. FAIL stops here.
import soundfile as _sf
GATE = f"{OUT}_gate.txt"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", SRC, "-vn", "-ac", "1", "-ar", "48000", f"{OUT}_src.wav"], check=True)
_x, _sr = _sf.read(f"{OUT}_src.wav", dtype="float64")
cutgate.pre_render(_x, _sr, [tuple(s) for s in SEGS], GATE); del _x

# ---- picture + voice: one ffmpeg per segment (input seek; keeps memory low), then concat
# cfg base_from: reuse another render's <base>_base.mp4 / _voice.wav (header-only variants)
BASE = C.get("base_from", OUT)
parts = []
for i, (a, b) in enumerate([] if "base_from" in C else SEGS):
    PZ = "".join(f"+{e}*clip((on/{FPS}+{a}-{p0})/{p1-p0},0,1)" for p0, p1, e in C.get("pushes", []) if p0 < b and p1 > a)
    z0 = ZOOM[i]; fr = round((b - a) * FPS); p = f"{OUT}_seg{i:02d}.mkv"; parts.append(p)
    vf = (f"fps={FPS},crop=iw/{z0}:ih/{z0}:'min(max(0,iw*{CX}-ow/2),iw-ow)':'min(max(0,ih*{CY + (0.5 - C.get("face_y", 0.5)) / z0:.4f}-oh/2),ih-oh)',"
          f"scale=1080:1920:flags=lanczos,zoompan=z='1+{PUSH/FPS:.6f}*on{PZ}':d=1:s=1080x1920:fps={FPS}"
          f":x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.4',trim=end_frame={fr},setsar=1,format=yuv420p")
    af = f"afade=t=in:d={C.get('head_fade', 0.012) if i == 0 else 0.012},afade=t=out:st={b-a-0.015:.3f}:d=0.015,aresample=48000"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", SRC, "-vf", vf, "-af", af,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-c:a", "pcm_s16le", "-ac", "1", p], check=True)
if "base_from" not in C:
    ins = sum((["-i", p] for p in parts), [])
    fc = "".join(f"[{i}:v][{i}:a]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[vc][ac];"
    fc += "[ac]highpass=f=80," + (f"arnndn=m={C['rnn']}:mix=0.85," if C.get("rnn") else "") + ("afftdn=nr=10:nf=-40," if C.get("denoise", True) else "") + "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", fc,
                    "-map", "[vc]", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", f"{OUT}_base.mp4",
                    "-map", "[voice]", "-c:a", "pcm_s16le", f"{OUT}_voice.wav"], check=True)
    for p in parts: os.remove(p)

# ---- captions (ASS): 1-3 word groups, active word yellow, keywords bigger, pop-in
def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
words = []
for w in json.load(open(C["words"])):
    t = w["w"].strip(); a = o(w["a"])
    if not t: continue
    words.append(dict(t=t, a=a, raw=w))
for i, w in enumerate(words):  # end = next word start (inside a segment) else +0.4
    w["b"] = min(words[i+1]["a"], w["a"] + 1.0) if i + 1 < len(words) else TOT
    if C.get("cap_clamp_seg"):  # never let a caption run past the cut that ends its segment
        acc = 0.0
        for a, b in SEGS:
            if a <= w["raw"]["a"] <= b or w["a"] < acc + b - a: w["b"] = min(w["b"], acc + b - a); break
            acc += b - a
groups, g = [], []
for i, w in enumerate(words):
    g.append(w)
    end_punct = re.search(r"[.,?!]$", w["t"]); gap = i + 1 < len(words) and words[i+1]["a"] - w["b"] > 0.25
    mx, mc = tuple(C["cap_max"]) if C.get("cap_max") else (4, 24) if CLEAN else (3, 18)
    if len(g) == mx or end_punct or gap or (i + 1 < len(words) and len(" ".join(x["t"] for x in g + [words[i+1]])) > mc):
        groups.append(g); g = []
if g: groups.append(g)
if C.get("cap_no_orphan"):  # a lone word borrows the previous group's last word (same sentence, no cut between)
    for k in range(1, len(groups)):
        p, q = groups[k-1], groups[k]
        if len(q) == 1 and len(p) >= 3 and not re.search(r"[.,?!]$", p[-1]["t"]) and q[0]["a"] - p[-1]["b"] < 0.05:
            q.insert(0, p.pop())
def clean(t):
    t = re.sub(r"[.,!]", "", t); t = FIX.get(t.lower(), t); t = re.sub(r"^i('m)?$", lambda m: "I" + (m.group(1) or ""), t)
    return t if CLEAN else t.upper()
ev = []
if CLEAN:  # simple clean captions: whole group, white, sentence case, no colour/size/pop
    prev_end = True
    for g in groups:
        txt = [clean(x["t"]) for x in g]
        if prev_end and txt[0]: txt[0] = txt[0][0].upper() + txt[0][1:]
        prev_end = bool(re.search(r"[.?!]$", g[-1]["t"]))
        if C.get("cap_wrap") and len(" ".join(txt)) > C["cap_wrap"] and len(txt) > 1:  # balanced 2-line wrap
            k = min(range(1, len(txt)), key=lambda k: abs(len(" ".join(txt[:k])) - len(" ".join(txt[k:]))))
            txt = txt[:k] + ["\\N" + txt[k]] + txt[k+1:]
        ev.append(f"Dialogue: 1,{ts(g[0]['a'])},{ts(g[-1]['b'])},CAPC,,0,0,0,," + C.get("cap_tag", "") + " ".join(txt))
for g in ([] if CLEAN else groups):
    for j, w in enumerate(g):
        parts = []
        for k, x in enumerate(g):
            kw = re.sub(r"[^a-z]", "", x["t"].lower()) in KEY
            col = r"\c&H0000E6FF&" if k == j else r"\c&H00FFFFFF&"
            sz = r"\fs104" if kw else r"\fs86"
            parts.append("{" + col + sz + "}" + clean(x["t"]))
        pop = r"{\fscx82\fscy82\t(0,90,\fscx100\fscy100)}" if j == 0 else ""
        st, en = w["a"], (g[j+1]["a"] if j + 1 < len(g) else w["b"])
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},CAP,,0,0,0,,{pop}" + " ".join(parts))
hook = "\n".join(C["hook_events"]) if C.get("hook_events") else "" if not HOOK else (f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},HOOK,,0,0,0,,{{\\fad(0,150)\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}"
        + HOOK[0] + r"\N{\fs92}" + HOOK[1])
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Inter Display Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
{C.get("capc_style", "Style: CAPC,Inter Display,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3.5,1.5,2,90,90,520,1")}
{C.get("hook_style", "Style: HOOK,Inter Display Black,72,&H0047D6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,3,8,60,60,180,1")}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{hook}
""" + "\n".join(ev) + "\n"
open(f"{OUT}_cap.ass", "w").write(ass)

# ---- b-roll overlays (hard cuts) + captions burned on top
inputs = ["-i", f"{BASE}_base.mp4"]; fc = []; last = "0:v"; BF = C.get("broll_fade", 0); KB = C.get("broll_kb", 0)
for i, br in enumerate(BROLL):
    t, f, du, cs = br[:4]; bx = br[4] if len(br) > 4 else 0.5
    s = o(t); inputs += ["-i", f"br/{f}.mp4"]
    fc.append(f"[{i+1}:v]trim={cs}:{cs+du},setpts=PTS-STARTPTS+{s:.3f}/TB,fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,"
              f"crop=1080:1920:'(iw-1080)*{bx}':0,"
              + (f"scale=w='2*trunc(540*if(gte(t-{s:.3f},0),1+{KB}*min((t-{s:.3f})/{du},1),1))':h='2*trunc(960*if(gte(t-{s:.3f},0),1+{KB}*min((t-{s:.3f})/{du},1),1))':eval=frame:flags=bicubic,crop=1080:1920," if KB else "")
              + "setsar=1,"
              + (f"format=yuva420p,fade=in:st={s:.3f}:d={BF}:alpha=1,fade=out:st={s+du-BF:.3f}:d={BF}:alpha=1[b{i}]" if BF else "format=yuv420p[b{i}]"))
    fc.append(f"[{last}][b{i}]overlay=enable='between(t,{s:.3f},{s+du:.3f})':eof_action=pass[o{i}]"); last = f"o{i}"
fc.append(f"[{last}]subtitles={OUT}_cap.ass[vf]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-i", f"{BASE}_voice.wav", "-filter_complex", ";".join(fc),
                "-map", "[vf]", "-map", f"{len(BROLL)+1}:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-t", f"{TOT:.3f}", "-movflags", "+faststart", f"{OUT}_nomusic.mp4"], check=True)
print("total", round(TOT, 2), "s;", len(groups), "caption groups; b-roll at", [round(o(b[0]), 2) for b in BROLL])
# ---- cut gate, check 2: each cut of the finished voice transcribed on its own vs its words. PASS registers for upload.
_W = json.load(open(C["words"])); _sp = []; _ex = []; _acc = 0.0
for a, b in SEGS:
    _sp.append((_acc, _acc + b - a)); _acc += b - a
    _ex.append(" ".join(w["w"].strip() for w in _W if a <= (w["a"] + w.get("b", w["a"])) / 2 < b) or None)
cutgate.post_render(f"{OUT}_nomusic.mp4", f"{BASE}_voice.wav", _sp, _ex, GATE)
