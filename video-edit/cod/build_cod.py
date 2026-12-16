# build_cod.py <workdir>  -- "POV you're in real call of duty" Nerf POV reel.
# Visuals: IMG_9490 (creep 15-21, door standoff 21-24.6, action 0-5.4). VO only: IMG_9494 (rules), IMG_9493 (heartbeat).
import json, subprocess, sys, os
W = sys.argv[1]; os.chdir(W)
RN = "/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn"
FPS = 30
GRADE = "eq=contrast=1.14:saturation=0.82:brightness=-0.015:gamma=0.97,vignette=PI/4.5"
def run(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
# segments: (src, start, dur, vo_file, vo_start, shake)
SEG = [("9490.mov", 15.0, 6.2, "9494.mov", 0.0, False),
       ("9490.mov", 21.0, 3.6, "9493.mov", 0.0, False),
       ("9490.mov", 0.0, 5.4, None, 0, True)]
parts = []
for k, (src, st, du, vo, vs, shake) in enumerate(SEG):
    if shake:  # handheld hit-shake on the "Oh! / Boom!" moments (2.3-3.9 s)
        env = "(between(t,2.25,2.7)*(1-(t-2.25)/0.45)+between(t,3.25,3.9)*(1-(t-3.25)/0.65))"
        geo = f"scale=1188:2112:flags=lanczos,crop=1080:1920:x='54+40*{env}*sin(t*71)':y='96+48*{env}*cos(t*83)'"
    else:
        geo = "scale=1080:1920:flags=lanczos"
    v = f"[0:v]fps={FPS},{geo},{GRADE},setsar=1,format=yuv420p[v]"
    if vo:
        a = (f"[0:a]volume=0.22,highpass=f=80[amb];[1:a]atrim={vs}:{vs+du},asetpts=PTS-STARTPTS,highpass=f=90,arnndn=m={RN}:mix=0.85,"
             f"acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=2.2[vo];[amb][vo]amix=inputs=2:normalize=0:duration=first[a]")
        ins = ["-ss", str(st), "-t", str(du), "-i", src, "-i", vo]
    else:
        a = "[0:a]highpass=f=60,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=150,volume=1.4[a]"
        ins = ["-ss", str(st), "-t", str(du), "-i", src]
    p = f"cod_s{k}.mp4"
    run(*ins, "-filter_complex", v + ";" + a, "-map", "[v]", "-map", "[a]", "-t", str(du), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p.replace(".mp4", ".mov"))
    parts.append(p.replace(".mp4", ".mov"))
open("cod_list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
run("-f", "concat", "-safe", "0", "-i", "cod_list.txt", "-c", "copy", "cod_cat.mov")
# ---- captions (word groups, bold) + hook
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
words = []
off = 0
for k, (src, st, du, vo, vs, shake) in enumerate(SEG):
    if vo: ws = json.load(open("w" + vo[:4] + ".json")); ws = [dict(w=x["w"], a=x["a"] - vs + off, b=x["b"] - vs + off) for x in ws if vs <= x["a"] < vs + du]
    else: ws = [dict(w=w, a=a + off, b=b + off) for w, a, b in [("All", .08, .42), ("right,", .42, .52), ("guys,", .52, .66), ("sh*t", .7, .86),
                ("might", .86, 1.0), ("get", 1.0, 1.14), ("crazy.", 1.14, 1.6), ("OH!", 2.28, 2.9), ("BOOM!", 3.28, 4.2)]]
    words += ws; off += du
TOT = off
groups, g = [], []
for i, w in enumerate(words):
    g.append(w)
    if len(g) == 3 or w["w"].strip()[-1] in ".,!?" or (i + 1 < len(words) and words[i + 1]["a"] - w["b"] > 0.3):
        groups.append(g); g = []
if g: groups.append(g)
ev = []
for gi, g in enumerate(groups):
    end = min(groups[gi + 1][0]["a"], g[-1]["b"] + 0.5) if gi + 1 < len(groups) else g[-1]["b"] + 0.4
    for j, w in enumerate(g):
        s = w["a"]; e = g[j + 1]["a"] if j + 1 < len(g) else end
        txt = " ".join(("{\\c&H0035D6FF&}" if k == j else "{\\c&H00FFFFFF&}") + x["w"].strip().upper().rstrip(".,") for k, x in enumerate(g))
        pop = "{\\fscx85\\fscy85\\t(0,80,\\fscx100\\fscy100)}" if j == 0 else ""
        ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},CAP,,0,0,0,,{pop}{txt}")
HOOK_END = 4.2
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Inter Display Black,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,80,80,540,1
Style: HOOK,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,2,0,1,6,4,8,90,90,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(HOOK_END)},HOOK,,0,0,0,,{{\\fad(0,200)\\fs64\\c&H0035D6FF&\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}POV:\\N{{\\fs104\\c&H00FFFFFF&}}YOU'RE IN REAL\\N{{\\fs122\\c&H0035D6FF&}}CALL OF DUTY
""" + "\n".join(ev) + "\n"
open("cod_cap.ass", "w").write(ass)
run("-i", "cod_cat.mov", "-vf", "subtitles=cod_cap.ass", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "cod_pov_v1.mp4")
print("total", round(TOT, 2))
