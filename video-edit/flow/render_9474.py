# render_9474.py <workdir>  — IMG_9474 (selfie, clothing store, 12-14 flow). Pause cuts + jump-cut zooms + word-pop captions + b-roll.
# workdir holds: sdr1440.mov (HLG->SDR 1440x2560 24p), words.json (faster-whisper large-v3 words), br/px<id>.mp4 (Pixabay).
# Writes: out_nomusic.mp4, voice.wav; music is added after with ../talking-head/add_music.py.
import json, subprocess, sys, os, re
W = sys.argv[1]; os.chdir(W)
FPS = 24
# speech islands from silero-vad (threshold .5, pad 60 ms); gaps > 0.3 s cut (incl. the 16.0-23.7 silent pause)
SEGS = [[0.12, 16.0], [23.5, 32.6], [33.0, 39.9], [41.1, 42.5], [43.0, 58.0], [58.8, 61.4], [62.1, 65.2], [65.9, 68.3], [68.9, 71.1]]
ZOOM = [1.00, 1.12, 1.00, 1.14, 1.04, 1.16, 1.02, 1.14, 1.04]   # alternate framing on every jump cut
PUSH = 0.006                                                    # slow push-in per second inside a segment
CX, CY = 0.47, 0.36                                             # face centre (fraction of frame)
# b-roll in ORIGINAL seconds: [orig_start, file, dur, clip_start]
BROLL = [[4.30, "px391388", 3.2, 0.0],    # "buy luxury things, buy new clothing"
         [28.20, "px30703", 3.2, 0.5],    # "if I'm buying material things"
         [45.10, "px254349", 3.4, 2.0],   # "unconditional acceptance, then I feel freedom"
         [62.74, "px170258", 3.2, 1.0]]   # "this process, to see where it goes"
HOOK = ["THAT JUDGMENT…", "IS MY OWN PROJECTION"]; HOOK_END = 3.4
KEY = {"judgment", "luxury", "material", "projection", "pain", "enough", "wrong", "conditions", "love", "unconditional",
       "acceptance", "freedom", "allowed", "explore", "excited", "deeper", "simple", "clothing", "resistance"}

def o(t):  # original -> output time
    acc = 0.0
    for a, b in SEGS:
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a
    return acc
TOT = sum(b - a for a, b in SEGS)

# ---- picture + voice: trim, per-segment zoom (zoompan from 1440x2560), concat
fc = []; n = len(SEGS)
for i, (a, b) in enumerate(SEGS):
    z0 = ZOOM[i]; fr = round((b - a) * FPS)
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},zoompan=z='{z0}+{PUSH/FPS:.6f}*on':d=1:s=1080x1920:fps={FPS}"
              f":x='(iw-iw/zoom)*{CX}':y='(ih-ih/zoom)*{CY}',trim=end_frame={fr},setsar=1[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append("[ac]highpass=f=80,afftdn=nr=10:nf=-40,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", "sdr1440.mov", "-filter_complex", ";".join(fc),
                "-map", "[vc]", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "base.mp4",
                "-map", "[voice]", "-c:a", "pcm_s16le", "voice.wav"], check=True)

# ---- captions (ASS): 1-3 word groups, active word yellow, keywords bigger, pop-in
def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
words = []
for w in json.load(open("words.json")):
    t = w["w"].strip(); a = o(w["a"])
    if not t: continue
    words.append(dict(t=t, a=a, raw=w))
for i, w in enumerate(words):  # end = next word start (inside a segment) else +0.4
    w["b"] = min(words[i+1]["a"], w["a"] + 1.0) if i + 1 < len(words) else TOT
groups, g = [], []
for i, w in enumerate(words):
    g.append(w)
    end_punct = re.search(r"[.,?!]$", w["t"]); gap = i + 1 < len(words) and words[i+1]["a"] - w["b"] > 0.25
    if len(g) == 3 or end_punct or gap or (i + 1 < len(words) and len(" ".join(x["t"] for x in g + [words[i+1]])) > 18):
        groups.append(g); g = []
if g: groups.append(g)
def clean(t):
    t = re.sub(r"[.,!]", "", t); t = re.sub(r"^i('m)?$", lambda m: "I" + (m.group(1) or ""), t)
    return t.upper()
ev = []
for g in groups:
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
hook = (f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},HOOK,,0,0,0,,{{\\fad(0,150)\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}"
        + HOOK[0] + r"\N{\fs92}" + HOOK[1])
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Inter Display Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
Style: HOOK,Inter Display Black,72,&H0047D6FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,8,3,8,60,60,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{hook}
""" + "\n".join(ev) + "\n"
open("cap.ass", "w").write(ass)

# ---- b-roll overlays (hard cuts) + captions burned on top
inputs = ["-i", "base.mp4"]; fc = []; last = "0:v"
for i, (t, f, du, cs) in enumerate(BROLL):
    s = o(t); inputs += ["-i", f"br/{f}.mp4"]
    fc.append(f"[{i+1}:v]trim={cs}:{cs+du},setpts=PTS-STARTPTS+{s:.3f}/TB,fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,"
              f"crop=1080:1920,setsar=1,format=yuv420p[b{i}]")
    fc.append(f"[{last}][b{i}]overlay=enable='between(t,{s:.3f},{s+du:.3f})':eof_action=pass[o{i}]"); last = f"o{i}"
fc.append(f"[{last}]subtitles=cap.ass[vf]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-i", "voice.wav", "-filter_complex", ";".join(fc),
                "-map", "[vf]", "-map", f"{len(BROLL)+1}:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-t", f"{TOT:.3f}", "-movflags", "+faststart", "out_nomusic.mp4"], check=True)
print("total", round(TOT, 2), "s;", len(groups), "caption groups; b-roll at", [round(o(b[0]), 2) for b in BROLL])
