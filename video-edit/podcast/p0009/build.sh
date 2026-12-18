#!/usr/bin/env bash
# build.sh <src.mp4> <edl.json> <workdir> <out_master.mp4>
# Kel 12-5 raw 0009 long-form podcast: EDL cut (frame-exact, 8 ms audio fades), clean audio
# (RNNoise 85 % + EQ + de-ess + comp, -14 LUFS / -1 dBTP), 16:9 1920x1080 with the guest framed head-to-waist
# (crop 1728x1900 @ y 480 of the 1728x3072 source, scaled to 1080 high) over a blurred fill of the same footage.
set -euo pipefail
SRC=$1; EDL=$2; W=$3; OUT=$4
RNN=/tmp/claude-0/s/462456470915/scratchpad/rnn/bd.rnnn
mkdir -p "$W"; cd "$W"
ffmpeg -nostdin -v error -y -i "$SRC" -vn -ac 2 -c:a pcm_f32le a48.wav
python3 -I - "$EDL" <<'PY'
import json, sys, numpy as np, soundfile as sf
E = json.load(open(sys.argv[1])); keep = E["keep"]; FPS = E["fps"]
x, sr = sf.read("a48.wav", dtype="float64"); x = x.mean(1)          # dual-mono lav -> mono
out = []; fd = int(0.008 * sr)
sel = []
for a, b in keep:                                   # slice audio and video on the SAME frame grid (no A/V drift)
    i0 = int(round(a * FPS)); nf = int(round((b - a) * FPS)); sel.append(f"between(n,{i0},{i0 + nf - 1})")
    st = int(round(i0 * sr / FPS)); n = int(round((i0 + nf) * sr / FPS)) - st; s = x[st:st + n].copy()
    s[:fd] *= np.linspace(0, 1, fd); s[-fd:] *= np.linspace(1, 0, fd); out.append(s)
y = np.concatenate(out); sf.write("cut.wav", y, sr, subtype="FLOAT"); print("audio", round(len(y) / sr, 2))
expr = "+".join(sel)
open("select.txt", "w").write(expr)
PY
ffmpeg -nostdin -v error -y -i cut.wav -af "highpass=f=80,arnndn=m=$RNN:mix=0.85,equalizer=f=250:t=o:w=1.2:g=-3,equalizer=f=3500:t=o:w=1.5:g=2,highshelf=f=10000:g=1.5,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:knee=6,loudnorm=I=-14:TP=-1.5:LRA=8" -ar 48000 -c:a pcm_f32le m1.wav
python3 -I - <<'PY'
import subprocess, re
o = subprocess.run("ffmpeg -hide_banner -i m1.wav -af ebur128=peak=true -f null - 2>&1", shell=True, capture_output=True, text=True).stdout
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", o)[-1]); P = float(re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", o)[-1])
g = min(-14 - I, -1.0 - P)
subprocess.run(f"ffmpeg -nostdin -v error -y -i m1.wav -af volume={g:.2f}dB,alimiter=limit=0.89:level=false -ac 2 -c:a pcm_s24le master.wav", shell=True, check=True)
print("I", I, "peak", P, "gain", round(g, 2))
PY
ffmpeg -hide_banner -i master.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
nice -n 5 ffmpeg -nostdin -v error -y -i "$SRC" -i master.wav -filter_complex \
 "[0:v]select='$(cat select.txt)',setpts=N/(24000/1001)/TB,split[a][b];[a]scale=480:-2,crop=480:270:0:(ih-270)*0.45,boxblur=12:2,eq=brightness=-0.06,scale=1920:1080:flags=bicubic,setsar=1[bg];[b]crop=1728:1900:0:480,scale=-2:1080:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]" \
 -map "[v]" -map 1:a -r 24000/1001 -c:v libx264 -preset medium -crf 18 -threads 4 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"
echo BUILD-DONE
