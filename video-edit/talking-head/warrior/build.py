#!/usr/bin/env python3
"""Alex selfie talking head 'ayahuasca / true masculine energy' (20 Dec).
One continuous take: trim head/tail pauses, clean captions, b-roll per Alex, ElevenLabs music.
usage: build.py workdir out.mp4   (workdir holds th.mp4, base.mov, a.wav, t.json, music.mp3, img2.jpg, img6.jpg)
"""
import json, os, subprocess, sys
W, OUT = sys.argv[1], sys.argv[2]
IN, END = 0.60, 87.55              # first word 0.68; 'others.' sound ends ~87.27 -> cutgate needs >=250 ms tail
FPS = 30
RN = "/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn"
TM = "scale=in_color_matrix=bt2020:out_color_matrix=bt709,eq=saturation=1.12,format=yuv420p"  # HLG shown as-is: tonemap turned skin orange (20 Dec)
# Alex 20 Dec (twice): "keep original color of me" / "its whiter". Any SDR conversion of the iPhone HLG selfie changes his skin,
# so v3 stays in the source's own HDR format (HEVC 10-bit, BT.2020 + HLG): his pixels are untouched (only flip/scale).
# The SDR photos are converted INTO HLG (SDR white -> HLG reference white, 203 nits).
TAG = "-color_primaries bt2020 -color_trc arib-std-b67 -colorspace bt2020nc"
IMG2HLG = "zscale=tin=709:min=470bg:pin=709:rin=pc:t=arib-std-b67:p=2020:m=2020_ncl:r=tv:npl=203,format=yuv420p10le"
# b-roll spans in SOURCE time of the talking head: (a, b, kind, arg)
BROLL = [
    (IN,    7.21, "base", 0.0),     # line 1 over the basement walk-through (Alex)
    (14.95, 19.75, "img6", None),   # "...like a warrior ready for battle" -> meditation photo (Alex)
    (24.15, 29.00, "base", 9.0),    # "2 a.m. I'm in a dark basement ... cup after cup" -> basement (Jesus pan + wide)
    (36.20, 43.25, "jesus", None),  # "instead of resisting it I face it ... where it hurts the most" -> close crop next to Jesus
]
def run(c): subprocess.run(c, shell=True, check=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools")); import cutgate
import wave, numpy as _np
_w = wave.open(f"{W}/a.wav"); _sr = _w.getframerate(); _x = _np.frombuffer(_w.readframes(_w.getnframes()), _np.int16) / 32768.0; GATE = f"{W}/cutgate.txt"
cutgate.pre_render(_x, _sr, [(IN, END)], GATE)   # cut-off-word gate, check 1 (Alex 20 Dec)
D = END - IN
os.makedirs(f"{W}/seg", exist_ok=True)
# ---------- video segments
segs = []; t = IN
for a, b, k, arg in BROLL:
    if a > t: segs.append((t, a, "th", None))
    segs.append((a, b, k, arg)); t = b
segs.append((t, END, "th", None))
# punch-ins (1.15x) on key lines, cut at sentence starts (review 20 Dec): "And I realize... warrior." and the last sentence
PUNCH = [(57.70, 63.60), (78.50, END)]
out = []
for a, b, k, arg in segs:
    if k != "th": out.append((a, b, k, arg)); continue
    cuts = sorted({a, b} | {x for p in PUNCH for x in p if a < x < b})
    for x, y in zip(cuts, cuts[1:]):
        out.append((x, y, "th", any(p[0] <= x and y <= p[1] for p in PUNCH)))
segs = out
files = []
for i, (a, b, k, arg) in enumerate(segs):
    n = round((b - IN) * FPS) - round((a - IN) * FPS); fn = f"{W}/seg/s{i}.mp4"; files.append(fn)
    enc = f"-frames:v {n} -r {FPS} -an -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p10le {TAG}"
    if k == "th":
        pz = ",crop=iw/1.15:ih/1.15:(iw-iw/1.15)/2:(ih-ih/1.15)*0.38" if arg else ""
        run(f"ffmpeg -nostdin -v error -y -ss {a:.3f} -i {W}/th.mp4 -vf \"hflip{pz},scale=1080:1920:flags=lanczos,format=yuv420p10le,fps={FPS}\" {enc} {fn}")
    elif k == "base":
        run(f"ffmpeg -nostdin -v error -y -ss {arg:.3f} -i {W}/base.mov -vf \"scale=1080:1920,format=yuv420p10le,fps={FPS}\" {enc} {fn}")
    else:
        # img6: drift in toward him (left) + altar; jesus: tight crop of photo 2, push in toward him, losing the blanket at the bottom
        img, z0, z1, cx, cy = (f"{W}/img6.jpg", 1.15, 1.32, 0.0, 0.6) if k == "img6" else (f"{W}/jesus.jpg", 1.05, 1.13, 0.3, 0.35)
        run(f"ffmpeg -nostdin -v error -y -loop 1 -i {img} -vf \"scale=2160:3840:flags=lanczos,"
            f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d={n}:s=1080x1920:fps={FPS},{IMG2HLG}\" {enc} {fn}")
open(f"{W}/seg/list.txt", "w").write("".join(f"file '{f}'\n" for f in files))
run(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {W}/seg/list.txt -c copy {W}/v.mp4")
# ---------- captions (clean style, playbook 17 Dec)
words = [w for s in json.load(open(f"{W}/t.json")) for w in s["w"]]
# phrases: one caption per line of phr.txt, consumed word by word from the transcript (display text = the line)
toks = []
for w in words:
    t_ = w["w"].strip()
    if t_ == ".m." and toks: toks[-1] = (toks[-1][0] + ".m.", toks[-1][1], w["b"]); continue
    toks.append((t_, w["a"], w["b"]))
groups = []; i = 0
for line in open(f"{W}/phr.txt"):
    line = line.strip()
    if not line: continue
    n = len(line.split()); g = toks[i:i+n]; i += n
    assert len(g) == n, line
    groups.append([(line, g[0][1], g[-1][2])])
assert i == len(toks), (i, len(toks), toks[i:])
def ts(x): x = max(0, x - IN); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
def wrap(s):
    if len(s) <= 20: return s
    ws = s.split(); best = None
    for i in range(1, len(ws)):
        l1, l2 = " ".join(ws[:i]), " ".join(ws[i:]); d = abs(len(l1) - len(l2))
        if best is None or d < best[0]: best = (d, l1 + "\\N" + l2)
    return best[1]
ev = []
for k, g in enumerate(groups):
    a = g[0][1]; b = min(g[-1][2] + 0.25, groups[k+1][0][1] if k + 1 < len(groups) else END)
    s = g[0][0]
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},CAPC,,0,0,0,,{{\\3a&H70&\\blur8}}{wrap(s)}")
open(f"{W}/cap.ass", "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAPC,Source Serif 4,68,&H00C8C8C8,&H00C8C8C8,&H00000000,&H8C000000,0,0,0,0,100,100,0,0,1,7,0,2,90,90,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
open(f"{W}/captions.txt", "w").write("\n".join(f"{ts(g[0][1])}  " + " ".join(x[0] for x in g) for g in groups) + "\n")
# ---------- audio: voice = RNN 80/20 + HP 80, music ducked under it, master -14 LUFS / -1.5 dBTP
run(f"ffmpeg -nostdin -v error -y -ss {IN} -t {D:.3f} -i {W}/a.wav -af \"arnndn=m={RN}:mix=0.8,highpass=f=80,"
    f"afade=t=in:d=0.02,afade=t=out:st={D-0.08:.3f}:d=0.08\" -ar 48000 -ac 1 {W}/voice.wav")
MUSIC_DB = float(os.environ.get("MUSIC_DB", "-8"))  # Alex 20 Dec "wheres the music?" (-21 inaudible) and 21 Dec "a bit more louder" (-13 too quiet): -8 = ~9 dB under voice
run(f"ffmpeg -nostdin -v error -y -i {W}/voice.wav -i {os.environ.get("MUSIC", W + "/music.mp3")} -filter_complex \""
    f"[0:a]loudnorm=I=-16:TP=-3:LRA=11,aresample=48000,asplit=2[v][sc];"
    f"[1:a]atrim=0:{D+1.5:.3f},aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-16:TP=-3,aresample=48000,volume={MUSIC_DB}dB,afade=t=in:d=0.8,afade=t=out:st={D-1.8:.3f}:d=1.8[m];"
    f"[m][sc]sidechaincompress=threshold=0.06:ratio=2:attack=60:release=600[md];"
    f"[v][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{D:.3f}[mix]\" -map \"[mix]\" -ar 48000 {W}/mix0.wav")
j = subprocess.run(f"ffmpeg -nostdin -hide_banner -i {W}/mix0.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",
                   shell=True, capture_output=True, text=True).stderr
m = json.loads(j[j.rfind("{"):])
run(f"ffmpeg -nostdin -v error -y -i {W}/mix0.wav -af \"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
    f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,volume=0.5dB,alimiter=limit=0.84:level=0\" -ar 48000 -ac 2 {W}/mix.wav")
# ---------- final
run(f"ffmpeg -nostdin -v error -y -i {W}/v.mp4 -i {W}/mix.wav -vf \"ass={W}/cap.ass,format=yuv420p10le\" -c:v libx265 -preset medium -crf 18 -pix_fmt yuv420p10le -tag:v hvc1 "
    f"-x265-params colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:log-level=error {TAG} -c:a aac -b:a 192k -shortest -movflags +faststart {OUT}")
print("done", OUT, f"{D:.2f}s")
cutgate.post_render(OUT, f"{W}/voice.wav", [(0, D)], [" ".join(l.strip() for l in open(f"{W}/phr.txt") if l.strip())], GATE)
