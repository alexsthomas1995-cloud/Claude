#!/usr/bin/env python3
"""Alex selfie talking head 'The shady world of pickup artists' (IMG_9570, 26 Dec). Edit only, NO music (v1).
Structure copied from talking-head/warrior/build.py. Everything stays in the source's own HLG (HEVC 10-bit BT.2020 +
arib-std-b67): his pixels are only scaled/cut; photos and the book cover are converted INTO HLG (IMG2HLG).
usage: ~/.shorts-skill/bin/python build.py W OUT.mp4   (that python has faster-whisper for the gate's word check)
  W holds raw.mov, a.wav, t.json, broll/, cover/, phr.txt (the talking-head cuts are selected straight from raw.mov)
  Cut list: plan.py (retakes/operator talk/stumbles removed, pauses trimmed, every edge cut-gate legal).
"""
import json, os, subprocess, sys, wave
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
W, OUT = sys.argv[1], sys.argv[2]
os.environ["W"] = W
sys.path.insert(0, HERE); import plan as P
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools")); import cutgate
import hdrlib   # v4 (28 Dec): photo/cover -> HLG via hdrlib's 3D LUT (luminance OOTF); the zscale-only chain lost 9-23 % saturation
FPS = 24
RN = "/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn"
# v2 (27 Dec, Alex: "clean up the audio, it sounds a bit weird"): v1 used arnndn mix 0.8, whose artefacts are exposed with no music.
# Gentle spectral denoise + low cut + small low-mid dip + light 2:1 compression instead.
# v2 QA: nf=-45 sat at this room's real noise level and barely engaged -> nf=-30 nr=12, light de-esser, a -3 dB max
# expander for the pauses (v1's ~7 dB varying gating is what sounded weird), noise now ~27-30 dB under speech.
VOICE_AF = os.environ.get("VOICE_AF", "highpass=f=80,afftdn=nr=12:nf=-30:tn=1,equalizer=f=250:t=q:w=1:g=-2,deesser=i=0.4:f=0.55,agate=threshold=0.02:ratio=1.5:range=0.7:attack=10:release=300,acompressor=threshold=-24dB:ratio=2:attack=15:release=200")
TAG = "-color_primaries bt2020 -color_trc arib-std-b67 -colorspace bt2020nc"
IMG2HLG = "zscale=tin=709:min=470bg:pin=709:rin=pc:t=arib-std-b67:p=2020:m=2020_ncl:r=tv:npl=203"
FONT = "/root/.fonts/SourceSerif4.ttf"
TMP = f"{W}/build"; os.makedirs(TMP, exist_ok=True)
def run(c): subprocess.run(c, shell=True, check=True)

# ---------------------------------------------------------------- cut list + gate check 1
CUTS = P.plan()
GATE = f"{W}/cutgate.txt"
cutgate.pre_render(P.x, P.SR, CUTS, GATE, hp_edges=P.HP_EDGES, hp_note=P.HP_NOTE)   # 3 edges, Alex 28 Dec (see plan.py)
OUTT = []; t = 0.0
for a, b in CUTS: OUTT.append(t); t += b - a
D = t
def s2o(s):
    """source time -> output time (snaps into the nearest kept cut)"""
    best = None
    for (a, b), o in zip(CUTS, OUTT):
        if a <= s <= b: return o + s - a
        d = min(abs(s - a), abs(s - b)); v = o + (0 if s < a else b - a)
        if best is None or d < best[0]: best = (d, v)
    return best[1]

# ---------------------------------------------------------------- audio: exact cuts, 10 ms fades at each join
x, sr = sf.read(f"{W}/a.wav", dtype="float64"); x = cutgate._mono(x)
F = int(0.010 * sr); ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, F))
parts = []
for a, b in CUTS:
    y = x[round(a * sr):round(b * sr)].copy(); y[:F] *= ramp; y[-F:] *= ramp[::-1]; parts.append(y)
sf.write(f"{TMP}/cut.wav", np.concatenate(parts), sr, subtype="PCM_24")
run(f"ffmpeg -nostdin -v error -y -i {TMP}/cut.wav -af \"{VOICE_AF}\" -ar 48000 -ac 1 {W}/voice.wav")
# v4 QA (28 Dec): at the 0:55 join into "So" the tail of the closed-mouth hum starts hard (-51 -> -14 dBFS in ~10 ms, 125 Hz).
# Soften that onset only: on the cleaned voice, from the hum's onset after this in-point, a 38 ms raised-cosine fade-in
# (silence before it, back to the join). It ends ~75 ms before the /s/ of "So" (~55.31 s), so the word is untouched.
SOFT_IN = [(P.HP_PARA_IN[2], 0.038)]       # (source in-point, fade length s)
if SOFT_IN:
    v, vsr = sf.read(f"{W}/voice.wav", dtype="float64"); h4 = int(0.004 * vsr)
    for src_in, fl in SOFT_IN:
        o = s2o(src_in); k = int(o * vsr)
        while k + h4 < len(v) and 20 * np.log10(np.sqrt((v[k:k + h4] ** 2).mean()) + 1e-12) < -45: k += h4
        st = max(int(o * vsr), k - int(0.002 * vsr)); nf_ = int(fl * vsr)
        v[int(o * vsr):st] = 0.0
        v[st:st + nf_] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, nf_))
        print(f"soft onset at the join {o:.3f}: fade {st / vsr:.3f}-{(st + nf_) / vsr:.3f}")
    sf.write(f"{W}/voice.wav", v, vsr, subtype="PCM_24")

# ---------------------------------------------------------------- words in output time
# faster-whisper turbo words (t.json, source time) that overlap a kept cut, mapped to output time, with fixes checked by
# re-transcribing the snippets with large-v3 (twice where the models disagreed). Display text comes from phr.txt.
EDITS = [  # (source time of the turbo word, turbo word, replacement tokens)
    (21.32, "me", []),                    # "asking for $100" (large-v3 x2: no "me")
    (79.94, "teaches", ["teach", "these"]),  # "these coaches teach these often very manipulative tactics" (large-v3 x2)
    (175.82, "I'll", ["I'd"]),            # "I thought I'd give it a try" (large-v3 x2)
    (23.36, "they're", ["you're"]),       # "things that basically you're going to get rejected" (large-v3 x2)
    (112.94, "I", ["I'll"]), (113.02, "will", []),   # "something that I'll never forget" (large-v3 x3, one 0.1 s syllable)
    (285.86, "when", []),
    (39.60, "women", ["a", "woman"]),    # "was approach a woman" (v4 fresh review: large-v3 and turbo both, p 0.98)                 # turbo's "when@285.86" is the tail of "because" (285.71-286.04); the real "when" is in the cut stumble
]
def out_words():
    ws = [w for s in json.load(open(f"{W}/t.json")) for w in s["w"]]
    res = []
    for w in ws:
        t_, a, b = w["w"].strip(), w["a"], w["b"]
        ov = max((min(b, cb) - max(a, ca) for ca, cb in CUTS), default=0)
        if ov < 0.03: continue
        if t_.startswith("-") and res: res[-1][0] += t_; res[-1][2] = max(res[-1][2], s2o(b)); continue
        ed = [e for e in EDITS if abs(e[0] - a) < 0.05 and e[1] == t_]
        # a turbo word can stretch over a removed pause ("so@5.50-6.78"): keep only the kept piece that holds its speech
        # (most energy over TH+6 dB; ties go to the later piece, since Whisper stretches word starts back into pauses)
        pieces = [(max(a, ca), min(b, cb)) for ca, cb in CUTS if min(b, cb) - max(a, ca) > 0.005]
        score = lambda p: float(np.clip(P.D[int(p[0] / .01):int(p[1] / .01) + 1] - (P.TH + 6), 0, None).sum())
        pa, pb = max(enumerate(pieces), key=lambda kp: (round(score(kp[1]), 3), kp[0]))[1]
        oa, ob = s2o(pa), s2o(pb)
        if ob < oa + 0.05: ob = oa + 0.05
        if ed:
            rep = ed[0][2]
            for k, r in enumerate(rep):
                res.append([r, oa + (ob - oa) * k / len(rep), oa + (ob - oa) * (k + 1) / len(rep)])
            continue
        res.append([t_, oa, ob])
    return res
words = out_words()
json.dump(words, open(f"{W}/words_out.json", "w"))
if os.environ.get("STAGE") == "W": print("\n".join(f"{w[1]:7.2f} {w[0]}" for w in words)); sys.exit(0)

# ---------------------------------------------------------------- picture: talking head cuts (frame-exact select on raw.mov, autorotated, scaled to 1080x1920 10-bit)
if not os.path.exists(f"{TMP}/base.mp4") or os.environ.get("FORCE"):
    h = 0.5 / FPS
    sel = "+".join(f"between(t\\,{a - h:.4f}\\,{b - h:.4f})" for a, b in CUTS)
    open(f"{TMP}/sel.txt", "w").write(f"select='{sel}',setpts=N/{FPS}/TB,scale=1080:1920:flags=lanczos,format=yuv420p10le")
    run(f"ffmpeg -nostdin -v error -y -i {W}/raw.mov -filter_script:v {TMP}/sel.txt -an -r {FPS} "
        f"-c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p10le {TAG} {TMP}/base.mp4")
nf = int(subprocess.run(f"ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 {TMP}/base.mp4",
                        shell=True, capture_output=True, text=True).stdout)
print(f"base frames {nf} expected {round(D * FPS)}")
assert abs(nf - round(D * FPS)) <= 1, "frame count drift"

# ---------------------------------------------------------------- b-roll + pop-up timing (SOURCE times; mapped to output)
# Alex: Grand Central stills at the meetup/challenges/all-guys/approach-women lines, Ethan photo at "friend named Ethan ... bar",
# Models cover pop-up at "the book called Models by Mark Manson" with a highlighter on the subtitle at "attracting women through honesty".
BROLL = [  # (src_a, src_b, image, zoom0, zoom1, cx, cy)  cx/cy = crop centre (0..1) of the photo when filling 9:16
    (14.10, 18.94, "marc_gc", 1.00, 1.08, 0.50, 0.25),    # "Basically, I met up with some people in New York City and we did challenges together" (QA 26 Dec)
    (34.79, 37.30, "shot",    1.00, 1.06, 0.50, 0.45),    # "Pretty quickly, the group was just all guys."
    (37.30, 42.40, "img0479", 1.00, 1.08, 0.50, 0.22),    # "And all the guys wanted to do was approach women. And I also wanted to be better with women too"
    (97.20, 105.80, "ethan",  1.00, 1.07, 0.42, 0.35),    # "a friend named Ethan. He was a friend of a friend and I go to meet him at a bar."
]
POP_IN, HL_AT, HL2_AT, POP_OUT = 163.50, 168.42, 169.58, 170.55   # "the book called Models" / "attracting" (line 1) / "through" (line 2) / after "honesty"

# ---------------------------------------------------------------- captions (clean style, playbook 17 Dec)
toks = [(w, a, b) for w, a, b in words]
groups = []; i = 0
for line in open(f"{W}/phr.txt"):
    line = line.strip()
    if not line or line.startswith("#"): continue
    n = len(line.split()); g = toks[i:i + n]; i += n
    assert len(g) == n, line
    groups.append((line, g[0][1], g[-1][2], g))
assert i == len(toks), (i, len(toks), toks[i:i + 5])
def ts(v): v = max(0, v); return f"{int(v // 3600)}:{int(v % 3600 // 60):02d}:{v % 60:05.2f}"
def wrap(s):
    if len(s) <= 20: return s
    ws = s.split(); best = None
    for k in range(1, len(ws)):
        l1, l2 = " ".join(ws[:k]), " ".join(ws[k:]); d = abs(len(l1) - len(l2))
        if best is None or d < best[0]: best = (d, l1 + "\\N" + l2)
    return best[1]
ev = []
for k, (s, a, b, g) in enumerate(groups):
    a = max(0, a - 0.05)
    e = D if k + 1 == len(groups) else min(b + 0.25, groups[k + 1][1] - 0.05)
    ev.append(f"Dialogue: 1,{ts(a)},{ts(e)},CAPC,,0,0,0,,{{\\3a&H70&\\blur8}}{wrap(s)}")
open(f"{W}/cap.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAPC,Source Serif 4,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,0,0,1,7,0,2,90,90,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
open(f"{W}/captions.txt", "w").write("\n".join(f"{ts(a)}  {s}" for s, a, b, g in groups) + "\n")

# ---------------------------------------------------------------- headline box (first 10 s, fade 0.3 s), HLG reference-white box, black text
HL_TEXT = ["The shady world of", "pickup artists"]
HL_Y = int(os.environ.get("HL_Y", "232"))             # top of the box: his face fills y ~250-1360 and the captions sit on his chin, so the box goes at the top of the safe zone (over his hair, never his face)
def headline():
    f = ImageFont.truetype(FONT, 58); f.set_variation_by_name("SemiBold")
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lh = 70; ws = [d.textlength(l, font=f) for l in HL_TEXT]
    bw = int(max(ws) + 2 * 40); bh = lh * len(HL_TEXT) + 2 * 22
    x0 = (1080 - bw) // 2
    d.rounded_rectangle([x0, HL_Y, x0 + bw, HL_Y + bh], radius=24, fill=(200, 200, 200, 255))
    for k, l in enumerate(HL_TEXT):
        d.text((540, HL_Y + 22 + lh * k + lh / 2), l, font=f, fill=(0, 0, 0, 255), anchor="mm")
    im.save(f"{TMP}/headline.png"); return (x0, HL_Y, x0 + bw, HL_Y + bh)
HL_BOX = headline()

# ---------------------------------------------------------------- full-screen stills with slow Ken Burns, converted INTO HLG
def still(name, n, z0, z1, cx, cy, fn):
    """portrait photos fill 9:16 (crop centred at cx); the small landscape group screenshot is fitted to the width over a
    blurred copy of itself (filling from 374 px tall would be 5x mush). Slow push toward (cx, cy) of the frame."""
    im = ImageOps.exif_transpose(Image.open(f"{W}/broll/{name}")).convert("RGB")
    tw, th_ = 2160, 3840
    def fill(img):
        s = max(tw / img.width, th_ / img.height); img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
        l = min(max(0, round(cx * img.width - tw / 2)), img.width - tw); u = (img.height - th_) // 2
        return img.crop((l, u, l + tw, u + th_))
    if im.width > im.height:
        bg = fill(im).filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.55))
        fg = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
        bg.paste(fg, (0, round(th_ * 0.45 - fg.height / 2))); canvas = bg; px, py = 0.5, 0.45
    else:
        canvas = fill(im); px, py = 0.5, cy
    canvas.save(f"{TMP}/{name}_fill.png")
    run(f"ffmpeg -nostdin -v error -y -loop 1 -i {TMP}/{name}_fill.png -vf \"format=gbrp,zoompan=z='{z0}+({z1}-{z0})*on/{n}':"
        f"x='(iw-iw/zoom)*{px}':y='(ih-ih/zoom)*{py}':d={n}:s=1080x1920:fps={FPS},{hdrlib.IMG2HLG_VF}\" "
        f"-frames:v {n} -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p10le {TAG} {fn}")

# ---------------------------------------------------------------- Models cover pop-up (scale-pop, shadow, highlighter wipe)
COVER_W, COVER_X, COVER_Y, PAD = 360, 660, 230, 60   # top-right, keeps his mouth/nose/right eye clear (QA 26 Dec)
def popup(t_in, t_hl, t_hl2, t_out):
    cov = Image.open(f"{W}/cover/models.jpg").convert("RGB")
    sc = COVER_W / cov.width; ch = round(cov.height * sc)
    big = cov.resize((COVER_W, ch), Image.LANCZOS)
    lines = [(19, 231, 218, 246), (19, 261, 246, 276)]        # subtitle lines in source-cover pixels
    n_in, n_out, n_wipe = 5, 5, (6, 7)                          # 0.2 s in, 0.2 s out; wipes 0.25 s (line 1) and 0.3 s (line 2)
    n = round((t_out - t_in) * FPS) + n_out; f_hls = (round((t_hl - t_in) * FPS), round((t_hl2 - t_in) * FPS))
    cw, chh = COVER_W + 2 * PAD, ch + 2 * PAD
    os.makedirs(f"{TMP}/pop", exist_ok=True)
    for k in range(n):
        im = big.copy().convert("RGBA")
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for j, (x0, y0, x1, y1) in enumerate(lines):
            p = min(1, max(0, (k - f_hls[j] + 1) / n_wipe[j]))
            if p <= 0: continue
            X0, X1 = (x0 - 4) * sc, (x1 + 5) * sc; Y0, Y1 = (y0 - 4) * sc, (y1 + 4) * sc
            d.rectangle([X0, Y0, X0 + (X1 - X0) * p, Y1], fill=(255, 221, 0, 115))   # yellow ~45 %
        im = Image.alpha_composite(im, ov)
        if k < n_in: q = (k + 1) / n_in; s = 0.85 + 0.15 * (1 - (1 - q) ** 3); al = q
        elif k >= n - n_out: q = (n - k - 1) / n_out; s = 0.92 + 0.08 * q; al = q
        else: s, al = 1.0, 1.0
        cvs = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        w2, h2 = round(COVER_W * s), round(ch * s); ci = im.resize((w2, h2), Image.LANCZOS)
        sh = Image.new("RGBA", (cw, chh), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle(
            [(cw - w2) // 2 + 6, (chh - h2) // 2 + 14, (cw - w2) // 2 + 6 + w2, (chh - h2) // 2 + 14 + h2], fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        cvs = Image.alpha_composite(cvs, sh); cvs.alpha_composite(ci, ((cw - w2) // 2, (chh - h2) // 2))
        a = np.array(cvs); a[..., 3] = (a[..., 3] * al).astype(np.uint8)
        Image.fromarray(a).save(f"{TMP}/pop/p{k:04d}.png")
    # colour INTO HLG, keep alpha -> ProRes 4444
    run(f"ffmpeg -nostdin -v error -y -framerate {FPS} -i {TMP}/pop/p%04d.png -filter_complex "
        f"\"[0:v]format=rgba,split[c][a];[c]{hdrlib.IMG2HLG_VF444}[cc];"
        f"[a]alphaextract,format=gray10le[aa];[cc][aa]alphamerge,format=yuva444p10le\" -c:v prores_ks -profile:v 4444 "
        f"-pix_fmt yuva444p10le {TAG} {TMP}/popup.mov")
    return n

if os.environ.get("STAGE") == "A":
    print("stage A done", f"{D:.2f}s"); sys.exit(0)

if not os.environ.get("GATE_ONLY"):   # GATE_ONLY=1: re-run gate check 2 on an existing render of this exact cut
    # ---------------------------------------------------------------- assets
    BRO = []
    for (a, b, name, z0, z1, cx, cy) in BROLL:
        oa, ob = round(s2o(a) * FPS) / FPS, round(s2o(b) * FPS) / FPS; n = round((ob - oa) * FPS)
        fn = f"{TMP}/br_{name}.mp4"; still(name, n, z0, z1, cx, cy, fn); BRO.append((oa, ob, fn))
    p_in, p_hl, p_hl2, p_out = (round(s2o(v) * FPS) / FPS for v in (POP_IN, HL_AT, HL2_AT, POP_OUT))
    n_pop = popup(p_in, p_hl, p_hl2, p_out)
    json.dump({"cuts": CUTS, "out": OUTT, "D": D, "broll": [(a, b, os.path.basename(f)) for a, b, f in BRO],
               "popup": [p_in, p_hl, p_in + n_pop / FPS], "hl2": p_hl2, "headline_box": HL_BOX}, open(f"{W}/timeline.json", "w"), indent=1)

    # ---------------------------------------------------------------- audio master -14 LUFS / <= -1.5 dBTP (no music on v1)
    j = subprocess.run(f"ffmpeg -nostdin -hide_banner -i {W}/voice.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",
                       shell=True, capture_output=True, text=True).stderr
    m = json.loads(j[j.rfind("{"):])
    run(f"ffmpeg -nostdin -v error -y -i {W}/voice.wav -af \"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.84:level=0\" "
        f"-ar 48000 -ac 2 {TMP}/mix0.wav")
    # loudnorm's linear pass landed at -14.6 (v1): trim the gain to -14.0 LUFS while true peak stays <= -1.5 dBTP
    e = subprocess.run(f"ffmpeg -nostdin -hide_banner -i {TMP}/mix0.wav -af ebur128=peak=true -f null -", shell=True, capture_output=True, text=True).stderr
    e = e[e.rfind("Summary:"):]; I0 = float(e.split("I:")[1].split()[0]); TP0 = float(e.split("Peak:")[1].split()[0])
    gain = min(-14.0 - I0, -1.5 - TP0)
    run(f"ffmpeg -nostdin -v error -y -i {TMP}/mix0.wav -af volume={gain:.2f}dB -ar 48000 -ac 2 {W}/mix.wav")
    print(f"master audio: {I0:.1f} LUFS / {TP0:.1f} dBTP, trim {gain:+.2f} dB")

    # ---------------------------------------------------------------- final: overlays + captions, libx265 10-bit HLG
    ins = f"-i {TMP}/base.mp4 -i {W}/mix.wav "
    fc = []; last = "0:v"; k = 2
    for a, b, fn in BRO:
        ins += f"-itsoffset {a:.4f} -i {fn} "
        fc.append(f"[{last}][{k}:v]overlay=format=yuv420p10:eof_action=pass:enable='between(t,{a - 0.001:.4f},{b - 0.02:.4f})'[v{k}]"); last = f"v{k}"; k += 1
    ins += f"-itsoffset {p_in:.4f} -i {TMP}/popup.mov "
    fc.append(f"[{k}:v]format=yuva420p10le[pp];[{last}][pp]overlay=x={COVER_X - PAD}:y={COVER_Y - PAD}:format=yuv420p10:eof_action=pass:"
              f"enable='between(t,{p_in - 0.001:.4f},{p_in + n_pop / FPS - 0.02:.4f})'[v{k}]"); last = f"v{k}"; k += 1
    ins += f"-loop 1 -t 10.5 -framerate {FPS} -i {TMP}/headline.png "
    fc.append(f"[{k}:v]format=rgba,fade=t=out:st=9.7:d=0.3:alpha=1,format=yuva420p10le[hh];[{last}][hh]overlay=format=yuv420p10:eof_action=pass[v{k}]"); last = f"v{k}"; k += 1
    fc.append(f"[{last}]ass={W}/cap.ass,format=yuv420p10le[vo]")
    open(f"{TMP}/fc.txt", "w").write(";".join(fc))
    run(f"ffmpeg -nostdin -v error -y {ins} -filter_complex_script {TMP}/fc.txt -map \"[vo]\" -map 1:a -t {D:.4f} "
        f"-c:v libx265 -preset medium -crf 18 -pix_fmt yuv420p10le -tag:v hvc1 "
        f"-x265-params colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:log-level=error {TAG} "
        f"-c:a aac -b:a 192k -movflags +faststart \"{OUT}\"")
    print("done", OUT, f"{D:.2f}s")

# ---------------------------------------------------------------- gate check 2: each cut transcribed on its own vs its captions
exp = []
for (a, b), o in zip(CUTS, OUTT):
    ws = [disp for s, ga, gb, g in groups for disp, w in zip(s.split(), g) if o <= (w[1] + w[2]) / 2 < o + b - a]
    exp.append(" ".join(ws) or None)
cutgate.post_render(OUT, f"{W}/voice.wav", [(o, o + b - a) for (a, b), o in zip(CUTS, OUTT)], exp, GATE)
