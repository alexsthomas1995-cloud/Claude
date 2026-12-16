# build_cod6.py <workdir> <bed.mp3> <bed_offset> <out.mp4> -- POV COD v6x: v5 with a swappable second bed (BED, from 'It's funny how' to the raw ending).
# v5: v4 but calm reflective bed (m1) under the VO; action track only on hook + raw ending.
# v4: v3 with a plain sans-serif header (Inter SemiBold, white, no effects). REUSE=1 skips straight to captions.
# v3: v2 minus repeated 'Nerf bullets' line, +2 raw natural moments, ElevenLabs action music bed.
import json, subprocess, sys, os
os.chdir(sys.argv[1]); BED, BED_OFF = sys.argv[2], float(sys.argv[3]); BED_VOL = float(os.environ.get('BED_VOL', '0.3'))
RN = "/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn"; FPS = 30
GRADE = "eq=contrast=1.14:saturation=0.85:brightness=-0.015:gamma=0.97,vignette=PI/4.5"
def run(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
MEMO_IN, MEMO_OUT = 0.7, 21.25          # memo span used
HOOK = ("9489", 0.5, 3.2)              # natural audio full
VO_CLIPS = [("9489", 8.0, 3.8), ("9488", 0.0, 2.5), ("9492", 12.0, 3.7), ("9491", 18.0, 4.0),
            ("9492", 40.0, 3.8), ("9490", 2.2, 2.75, "shake")]
RAW = [("9489", 20.6, 1.6), ("9492", 2.9, 1.7)]  # natural-audio moments after the VO
TAIL = ("9492", 8.3, 3.4)
VO_LEN = MEMO_OUT - MEMO_IN
assert abs(sum(c[2] for c in VO_CLIPS) - VO_LEN) < 0.05, sum(c[2] for c in VO_CLIPS)
segs = [(HOOK, 1.0)] + [(c, 0.16) for c in VO_CLIPS] + [(c, 1.0) for c in RAW] + [(TAIL, 1.0)]
parts = []
REUSE = os.environ.get('REUSE') == '1'
for k, (c, gain) in enumerate(segs):
    src, st, du = c[:3]; shake = len(c) > 3
    if shake:
        env = "(between(t,0.05,0.5)*(1-(t-0.05)/0.45)+between(t,1.05,1.7)*(1-(t-1.05)/0.65))"
        geo = f"scale=1188:2112:flags=lanczos,crop=1080:1920:x='54+40*{env}*sin(t*71)':y='96+48*{env}*cos(t*83)'"
    else: geo = "scale=1080:1920:flags=lanczos"
    p = f"c2_{k}.mov"
    if REUSE: parts.append(p); continue
    run("-ss", str(st), "-t", str(du), "-i", f"{src}.mov", "-filter_complex",
        f"[0:v]fps={FPS},{geo},{GRADE},setsar=1,format=yuv420p[v];[0:a]highpass=f=60,volume={gain}[a]",
        "-map", "[v]", "-map", "[a]", "-t", str(du), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p)
    parts.append(p)
open("c2_list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
if not REUSE: run("-f", "concat", "-safe", "0", "-i", "c2_list.txt", "-c", "copy", "c2_cat.mov")
T0 = HOOK[2]; ms = int(T0 * 1000)
RAWLEN = sum(c[2] for c in RAW); TOT = T0 + VO_LEN + RAWLEN + TAIL[2]; MUS_OFF = 16
run("-i", "c2_cat.mov", "-i", "memo.m4a", "-i", "music_cod.mp3", "-i", BED, "-filter_complex",
    f"[1:a]atrim={MEMO_IN}:{MEMO_OUT},asetpts=PTS-STARTPTS,highpass=f=90,arnndn=m={RN}:mix=0.7,"
    f"acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=2.0,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[vo];"
    f"[2:a]atrim={MUS_OFF},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume='0.45*(1-between(t,{T0+0.25},{T0+VO_LEN-0.25}))+0.45*clip(({T0+0.25}-t)/0.25,0,1)*between(t,{T0},{T0+0.25})+0.45*clip((t-{T0+VO_LEN-0.25})/0.25,0,1)*between(t,{T0+VO_LEN-0.25},{T0+VO_LEN})':eval=frame,afade=t=in:d=0.3,afade=t=out:st={TOT-0.8:.2f}:d=0.8[m];"
    f"[3:a]atrim={BED_OFF},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,atrim=0:{VO_LEN+0.6},afade=t=in:d=0.4,afade=t=out:st={VO_LEN-0.2:.2f}:d=0.6,volume={BED_VOL},adelay={int((T0-0.1)*1000)}|{int((T0-0.1)*1000)}[cm];"
    "[0:a][vo][m][cm]amix=inputs=4:normalize=0:duration=first[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s16le", "c2_mix.mov")
# ---- captions
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
def W(n, a, b, off): return [dict(w=x["w"], a=x["a"] - a + off, b=x["b"] - a + off) for x in json.load(open(f"w{n}.json")) if a <= x["a"] < b]
words = W("9489", HOOK[1], HOOK[1] + HOOK[2], 0) + W("memo", MEMO_IN, MEMO_OUT, T0)
o = T0 + VO_LEN
for c in RAW + [TAIL]: words += W(c[0], c[1] - 0.15, c[1] + c[2], o - 0.15); o += c[2]
for w in words:
    w["w"] = w["w"].replace("Shit", "Sh*t").replace("shit", "sh*t")
groups, g = [], []
for i, w in enumerate(words):
    g.append(w)
    if len(g) == 3 or w["w"].strip()[-1] in ".,!?" or (i + 1 < len(words) and words[i + 1]["a"] - w["b"] > 0.3):
        groups.append(g); g = []
if g: groups.append(g)
KEY = {"NERF", "ADRENALINE", "REAL", "WAR", "ZERO", "DANGER", "FEAR", "BULLETS", "THREAT", "REJECTED", "STRANGER"}
ev = []
for gi, g in enumerate(groups):
    end = min(groups[gi + 1][0]["a"], g[-1]["b"] + 0.5) if gi + 1 < len(groups) else min(TOT, g[-1]["b"] + 0.5)
    for j, w in enumerate(g):
        s = w["a"]; e = g[j + 1]["a"] if j + 1 < len(g) else end
        def tok(k, x):
            t = x["w"].strip().upper().rstrip(".,"); kw = t.strip("!?'") in KEY
            return ("{\\c&H0035D6FF&}" if k == j else "{\\c&H00FFFFFF&}") + ("{\\fs98}" if kw else "{\\fs82}") + t
        pop = "{\\fscx85\\fscy85\\t(0,80,\\fscx100\\fscy100)}" if j == 0 else ""
        ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},CAP,,0,0,0,,{pop}" + " ".join(tok(k, x) for k, x in enumerate(g)))
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Inter Display Black,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,80,80,540,1
Style: HOOK,Inter Display SemiBold,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,2,8,90,90,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(4.6)},HOOK,,0,0,0,,{{\\fad(150,200)\\blur0.6}}POV: you're in real\\NCall of Duty
""" + "\n".join(ev) + "\n"
open("c2_cap.ass", "w").write(ass)
run("-i", "c2_mix.mov", "-vf", "subtitles=c2_cap.ass", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart", sys.argv[4])
print("total", round(TOT, 2))
