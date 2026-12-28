#!/usr/bin/env python3
"""Lay the custom ElevenLabs score under the finished pickup-artists cut (27 Dec, Alex: "make the custom music now too").
usage: ~/.shorts-skill/bin/python mix_music.py W SRC.mp4 MUSIC.mp3 OUT.mp4
  W/voice.wav is the cleaned voice that build.py wrote for SRC. The picture is copied as-is (HLG untouched);
  only the audio is replaced, so the cut gate registers OUT as derived from SRC (same duration).
Mix (playbook, ayahuasca v3): music loudnorm -16, MUSIC_DB -8 (~9 dB under the voice), sidechain ratio 2, master -14 LUFS / -1.5 dBTP.
The score was composed to the v3 SECTION MAP; the 'dead inside' beat (v3 80.6-91.5 s, v4 73.8-84.8 s) is dipped a further 6 dB here.
v4: the three cut pauses are spliced out of the score too (REMOVE_V3 below), so the sections still land on the v4 cut.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools")); import cutgate
W, SRC, MUSIC, OUT = sys.argv[1:5]
TMP = f"{W}/build"; os.makedirs(TMP, exist_ok=True)
def run(c): subprocess.run(c, shell=True, check=True)
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                         capture_output=True, text=True).stdout)
MUSIC_DB = float(os.environ.get("MUSIC_DB", "-5"))      # v2 QA: -8 measured 13.5 dB under the voice; -5 -> ~10 dB
DELAY = float(os.environ.get("MUSIC_DELAY", "2.0"))     # v2 QA: the score resolves ~2 s early; start it 2 s in so it lands on "true confidence."
DIPS = [(80.63 - 2.0, 91.54 - 2.0, -6.0)]   # in score time (score is delayed by MUSIC_DELAY = 2.0 s)          # (start, end, dB) on the output timeline, 1 s ramps

run(f"ffmpeg -nostdin -v error -y -i \"{MUSIC}\" -ac 1 -ar 48000 {TMP}/music48.wav")
m, sr = sf.read(f"{TMP}/music48.wav", dtype="float64")
t = np.arange(len(m)) / sr; g = np.zeros_like(t)
for a, b, db in DIPS:
    up = np.clip((t - (a - 0.5)) / 1.0, 0, 1); down = np.clip(((b + 0.5) - t) / 1.0, 0, 1)
    g += db * np.minimum(up, down)
m = m * 10 ** (g / 20)

# v4 (28 Dec): the three held pauses were cut out of the picture (v3 output 27.00-29.00, 41.00-43.17, 59.33-61.96).
# Cut the same spans out of the score (score time = v3 output time - DELAY) so every later section, the dip and the final
# chord stay on their beats. Each splice removes exactly the same length; its position may slide by up to SLIDE s to land
# where the two sides sound most alike (spectral match, low onset energy), joined by an equal-power crossfade of XF s.
REMOVE_V3 = [(27.0000, 29.0000), (41.0000, 43.1667), (59.3333, 61.9583)]   # v3 output time (= v4 removed pauses)
XF, SLIDE = float(os.environ.get("MUSIC_XF", "0.25")), 0.30
def _spec(c):
    h = int(0.25 * sr); seg = m[max(0, c - h // 2):c + h // 2] * np.hanning(h)[:len(m[max(0, c - h // 2):c + h // 2])]
    S = np.abs(np.fft.rfft(seg, 8192))[:1400]; return np.log(S + 1e-6)
SPLICES = []
for a3, b3 in sorted(REMOVE_V3, reverse=True):   # last first, so earlier positions don't move
    a, b = a3 - DELAY, b3 - DELAY; best = None
    for d in np.arange(-SLIDE, SLIDE + 1e-9, 0.02):
        ia, ib = int((a + d) * sr), int((b + d) * sr)
        cost = float(np.mean((_spec(ia) - _spec(ib)) ** 2))
        if best is None or cost < best[0]: best = (cost, d)
    d = best[1]; ia, ib = int((a + d) * sr), int((b + d) * sr); n = int(XF * sr); hn = n // 2
    w = np.linspace(0, np.pi / 2, n); fo, fi = np.cos(w), np.sin(w)
    mid = m[ia - hn:ia - hn + n] * fo + m[ib - hn:ib - hn + n] * fi
    m = np.concatenate([m[:ia - hn], mid, m[ib - hn + n:]])
    SPLICES.append((a3, b3, round(float(d), 2)))
print("music splices (v3 out a, b, slide s):", sorted(SPLICES))
sf.write(f"{TMP}/music_shaped.wav", m, sr, subtype="PCM_24")

run(f"ffmpeg -nostdin -v error -y -i {W}/voice.wav -i {TMP}/music_shaped.wav -filter_complex \""
    f"[0:a]loudnorm=I=-16:TP=-3:LRA=11,aresample=48000,asplit=2[v][sc];"
    f"[1:a]adelay={int(DELAY*1000)},atrim=0:{D + 1.5:.3f},loudnorm=I=-16:TP=-3,aresample=48000,volume={MUSIC_DB}dB,afade=t=in:st={DELAY:.2f}:d=0.8,afade=t=out:st={D - 1.8:.3f}:d=1.8[m];"
    f"[m][sc]sidechaincompress=threshold=0.06:ratio=2:attack=60:release=600[md];"
    f"[v][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{D:.3f}[mix]\" -map \"[mix]\" -ar 48000 {TMP}/mmix0.wav")
j = subprocess.run(f"ffmpeg -nostdin -hide_banner -i {TMP}/mmix0.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -",
                   shell=True, capture_output=True, text=True).stderr
q = json.loads(j[j.rfind("{"):])
run(f"ffmpeg -nostdin -v error -y -i {TMP}/mmix0.wav -af \"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:"
    f"measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true,alimiter=limit=0.84:level=0\" "
    f"-ar 48000 -ac 2 {TMP}/mmix.wav")
run(f"ffmpeg -nostdin -v error -y -i \"{SRC}\" -i {TMP}/mmix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t {D:.4f} "
    f"-movflags +faststart \"{OUT}\"")
e = subprocess.run(f"ffmpeg -nostdin -hide_banner -i \"{OUT}\" -af ebur128=peak=true -f null -", shell=True, capture_output=True, text=True).stderr
print([l.strip() for l in e.splitlines() if l.strip().startswith(("I:", "Peak:"))][-2:])
cutgate.derive(SRC, OUT)
