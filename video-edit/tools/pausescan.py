#!/usr/bin/env python3
"""pausescan.py: find held pauses in a finished talking-head video, on the picture AND the sound
(Alex, 28 Dec, pickup artists v3: "second 28 theres pause, remove, there was another, make sure you are looking for
visual pauses to find the pauses.").

usage: ~/.shorts-skill/bin/python pausescan.py <video> [--audio dialogue.wav] [--face-box auto|x,y,w,h] [--min 0.35] [--csv out.csv]
  Scan the NO-MUSIC master (or pass its dialogue stem with --audio): music fills the pauses and hides them.
  --face-box auto (default): OpenCV Haar face box per 6 frames (smoothed); x,y,w,h = fixed box in 540x960 frame pixels.

Sound: the video's own audio, 10 ms RMS, high-passed at 300 Hz (low rumble / closed-mouth hum isn't speech), floor =
5th percentile; "speech" = over max(floor + 12 dB, median - 14 dB) for >= 30 ms. A pause = a run without speech >= --min s.
Picture: mean frame difference in the mouth box (lower face) minus 0.6 x the upper-face difference (head motion),
relative to its median while he is speaking ("mouth 1.0x" = like speech, < 0.6x = still).
Also lists still-mouth runs >= 0.4 s that the sound pass missed (breath / hum over the pause).
Verdict: PAUSE (cut it, or name it on the review card) = >= 1.0 s; or >= 0.6 s unless the mouth keeps moving (>= 0.9x);
or >= 0.35 s with the mouth still (< 0.6x). rhythm = short gap with the mouth moving, normal phrasing.
Mouth numbers are meaningless over full-screen b-roll (no face): those rows say "no face".
"""
import argparse, subprocess, sys
import numpy as np

def audio_env(fn, hp=300):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", fn, "-ac", "1", "-ar", "48000", "-af", f"highpass=f={hp}:poles=2,highpass=f={hp}:poles=2",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); h = 480; n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)

def mouth_motion(fn, face_box="auto", fps=24):
    import cv2
    Wd, Hd = 540, 960
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", fn, "-vf", f"scale={Wd}:{Hd},format=gray", "-r", str(fps),
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    fixed = None if face_box == "auto" else np.array([float(v) for v in face_box.split(",")])
    prev = None; box = fixed; rows = []; k = 0; seen = 0
    while True:
        b = p.stdout.read(Wd * Hd)
        if len(b) < Wd * Hd: break
        f = np.frombuffer(b, np.uint8).reshape(Hd, Wd)
        if fixed is None and k % 6 == 0:
            fs = cas.detectMultiScale(f[:800], 1.15, 5, minSize=(150, 150))
            if len(fs):
                nb = np.array(max(fs, key=lambda r: r[2] * r[3]), float); box = nb if box is None else 0.5 * box + 0.5 * nb; seen = k
            elif k - seen > 12: box = None          # no face for 0.5 s (b-roll): stop measuring
        fl = f.astype(np.float32); md = ud = np.nan
        if box is not None and prev is not None:
            x, y, w, h = box
            m = (slice(int(y + .70 * h), int(y + .98 * h)), slice(int(x + .28 * w), int(x + .72 * w)))
            u = (slice(int(y + .25 * h), int(y + .55 * h)), slice(int(x + .2 * w), int(x + .8 * w)))
            md = float(np.abs(fl[m] - prev[m]).mean()); ud = float(np.abs(fl[u] - prev[u]).mean())
        rows.append((md, ud)); prev = fl; k += 1
    a = np.array(rows, float)
    return a[:, 0] - 0.6 * a[:, 1]

def scan(fn, face_box="auto", min_len=0.35, fps=24, audio=None):
    E = audio_env(audio or fn); floor = float(np.percentile(E, 5)); TH = max(floor + 12, float(np.median(E)) - 14)
    s = E >= TH; SP = s & (np.roll(s, 1) | np.roll(s, -1)) & (np.roll(s, 1) | np.roll(s, 2) | np.roll(s, -1) | np.roll(s, -2))
    rel = mouth_motion(fn, face_box, fps)
    spk = [int(i * fps / 100) for i in np.nonzero(SP)[0] if int(i * fps / 100) < len(rel)]
    med = float(np.nanmedian(rel[spk])) if spk else float(np.nanmedian(rel))
    r = rel / med
    out = []
    def mouth(a, b):
        fr = r[int(np.ceil(a * fps)):min(int(b * fps), len(r))]
        return float(np.nanmean(fr)) if len(fr) and np.isfinite(fr).any() else np.nan
    k, n = 0, len(SP)
    while k < n:
        if SP[k]: k += 1; continue
        j = k
        while j < n and not SP[j]: j += 1
        a, b = k * .01, j * .01
        if b - a >= min_len and k > 0 and j < n:          # skip lead-in / tail of the file
            mo = mouth(a, b); quiet = float(np.mean(E[k:j] < floor + 10))
            still = np.isfinite(mo) and mo < 0.6
            v = "PAUSE" if (b - a >= 1.0 or (b - a >= 0.6 and not (np.isfinite(mo) and mo >= 0.9)) or still) else "rhythm"
            out.append(("sound", a, b, quiet, mo, v))
        k = j
    # still-mouth runs the sound pass missed
    rs = np.convolve(np.nan_to_num(r, nan=9), np.ones(5) / 5, "same"); st = rs < 0.55
    k, n = 0, len(st)
    while k < n:
        if not st[k]: k += 1; continue
        j = k
        while j < n and st[j]: j += 1
        a, b = k / fps, j / fps
        if b - a >= 0.4 and not any(x[1] - 0.15 <= a and b <= x[2] + 0.15 for x in out):
            ka, kb = int(a / .01), int(b / .01)
            out.append(("picture", a, b, float(np.mean(E[ka:kb] < floor + 10)), float(rs[k:j].mean()),
                        "PAUSE?" if np.mean(SP[ka:kb]) < 0.5 else "check (sound over still mouth)"))
        k = j
    return sorted(out, key=lambda t: t[1]), floor

def fmt(t): return f"{int(t // 60)}:{t % 60:05.2f}"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--audio"); ap.add_argument("--face-box", default="auto")
    ap.add_argument("--min", type=float, default=0.35); ap.add_argument("--csv")
    A = ap.parse_args()
    rows, floor = scan(A.video, A.face_box, A.min, audio=A.audio)
    print(f"pausescan {A.video}  (sound >300 Hz from {A.audio or 'the video'}, floor {floor:.0f} dB; mouth relative to speech)")
    print(f"{'from':>8} {'to':>8} {'len':>5}  {'found by':8} {'quiet':>5} {'mouth':>6}  verdict")
    for src, a, b, q, mo, v in rows:
        print(f"{fmt(a):>8} {fmt(b):>8} {b - a:5.2f}  {src:8} {q:5.2f} {('no face' if not np.isfinite(mo) else f'{mo:4.2f}x'):>6}  {v}")
    n = sum(1 for r in rows if r[5].startswith("PAUSE"))
    print(f"{n} pause(s) to cut or explain on the review card")
    if A.csv:
        with open(A.csv, "w") as f:
            f.write("found_by,from,to,len,quiet,mouth,verdict\n")
            for src, a, b, q, mo, v in rows: f.write(f"{src},{a:.2f},{b:.2f},{b - a:.2f},{q:.2f},{mo:.2f},{v}\n")
