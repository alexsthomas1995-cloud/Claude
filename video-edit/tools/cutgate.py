#!/usr/bin/env python3
"""cutgate.py: the cut-off-word gate (Alex, 20 Dec: "words getting cut off, it's been happening often").

The render scripts run it themselves, so a clip with a clipped word can't reach the review page or Drive.
  Check 1 (before render): edges on the SOURCE audio. Every cut's out-point must sit >= 250 ms after the
           last sound (sound = 10 dB over the noise floor, so soft /s/ /t/ endings and breaths count), and
           the in-point must sit before the first sound. FAIL blocks the render.
  Check 2 (after render): words on the FINISHED dialogue. Each cut is transcribed on its own (no
           neighbouring audio for Whisper to "read through"), then compared with that cut's caption words.
           A caption word at the start or end of a cut that isn't heard = FAIL. A mismatch in the middle =
           WARN (could be a Whisper error; check it with edge.py / by ear).
  Pass: the rendered file's sha256 goes into the gate registry. tools/up.sh and drive_upload.sh refuse any
        video whose sha256 isn't there. Derived files (music mix, PREVIEW) are registered with
        `cutgate.py derive <passed> <derived>` (add_music.py and preview.sh do this themselves).

No waivers. When there is no 250 ms pause at the cut, move the cut to the next real pause or keep the
whole sentence (playbook rule, 20 Dec). Never fade over a word.

CLI:
  cutgate.py edges <wav> <a-b> [<a-b> ...]          check 1 only (quick check while building a spec)
  cutgate.py derive <passed.mp4> <derived.mp4>       register a re-encode / music mix of a passed file
  cutgate.py endcard <passed.mp4> <with_card.mp4>    register a passed file + appended silent end card (<= 3.5 s)
  cutgate.py ok <video>                              exit 0 if the file passed the gate
"""
import sys, os, re, json, hashlib, subprocess, difflib, time
import numpy as np

TAIL_MIN = 0.25      # s of quiet after the last sound before the out-point
LEAD_MIN = 0.03      # s of quiet before the first sound after the in-point
OVER_FLOOR = 10.0    # dB over the noise floor that counts as sound
FRAME = 0.01         # 10 ms energy frames
DB = os.environ.get("CUTGATE_DB", os.path.expanduser("~/.cutgate/passed.tsv"))
MODEL = os.environ.get("CUTGATE_MODEL", "large-v3")


# ---------------------------------------------------------------- helpers
def _mono(x):
    x = np.asarray(x, dtype="float64")
    return x.mean(1) if x.ndim > 1 else x

def _env(x, sr):
    h = int(FRAME * sr); n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)

def _norm(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"[^a-z0-9']", "", w).strip("'")
    return {"gonna": "going", "wanna": "want", "ok": "okay", "cause": "because"}.get(w, w)

def _tokens(s):
    s = re.sub(r"\{[^}]*\}", "", re.sub(r"\\N", " ", s or ""))          # drop ASS tags / line breaks
    return [t for t in (_norm(x) for x in s.split() if "*" not in x) if t]   # bleeped words (f***) aren't heard

def sha256(fn):
    h = hashlib.sha256()
    with open(fn, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def _register(fn, label):
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with open(DB, "a") as f: f.write(f"{sha256(fn)}\t{label}\t{time.strftime('%Y-%m-%d %H:%M')}\n")

def passed(fn):
    if not os.path.exists(DB): return None
    s = sha256(fn)
    for line in open(DB):
        p = line.rstrip("\n").split("\t")
        if p and p[0] == s: return p[1] if len(p) > 1 else "?"
    return None


# ---------------------------------------------------------------- check 1: edges on the source audio
def edges(x, sr, cuts):
    """cuts: [(a, b), ...] in source seconds. Returns (ok, lines)."""
    x = _mono(x); D = _env(x, sr); n = len(D)
    floor = float(np.percentile(D, 5)); TH = floor + OVER_FLOOR
    def last_sound_before(t):
        k = min(int(t / FRAME), n - 1)
        while k > 0 and D[k] < TH: k -= 1
        return (k + 1) * FRAME
    def first_sound_after(t):
        k = max(int(t / FRAME), 0)
        while k < n and D[k] < TH: k += 1
        return k * FRAME
    lines = [f"edges: floor {floor:.0f} dB, sound = over {TH:.0f} dB, need tail >= {TAIL_MIN*1000:.0f} ms, lead >= {LEAD_MIN*1000:.0f} ms"]
    bad = 0
    for i, (a, b) in enumerate(cuts):
        tail = b - last_sound_before(b); lead = first_sound_after(a) - a
        ok = tail >= TAIL_MIN - 1e-6 and lead >= LEAD_MIN - 1e-6
        why = []
        if tail < TAIL_MIN - 1e-6: why.append("OUT inside/too close to a word: move the out-point to the next real pause")
        if lead < LEAD_MIN - 1e-6: why.append("IN after speech starts: move the in-point earlier")
        bad += not ok
        lines.append(f"  cut {i:2d} {a:8.2f}-{b:8.2f}  lead {lead*1000:5.0f} ms  tail {tail*1000:5.0f} ms  {'OK' if ok else 'FAIL'}"
                     + (f"  ({'; '.join(why)})" if why else ""))
    lines.append(f"edges: {'OK' if not bad else f'FAIL {bad} cut(s)'}")
    return bad == 0, lines


# ---------------------------------------------------------------- check 2: words on the finished dialogue
_model = None
def _transcribe(seg16):
    """seg16: float32 mono at 16 kHz -> list of words (strings)."""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    pad = np.zeros(int(0.3 * 16000), np.float32)
    segs, _ = _model.transcribe(np.concatenate([pad, seg16.astype(np.float32), pad]), language="en", word_timestamps=True,
                                condition_on_previous_text=False, vad_filter=False, beam_size=5)
    return [w.word for s in segs for w in s.words]

def _load16(fn):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", fn, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)

def words(stem, spans, expected, transcribe=None):
    """stem: finished dialogue audio (file); spans: [(t0, t1), ...] of each cut on the OUTPUT timeline;
    expected: caption text per cut (str or None to skip, e.g. a cut with no speech). Returns (ok, lines)."""
    transcribe = transcribe or _transcribe
    lines = ["words: each cut transcribed on its own vs its captions"]
    try:
        x = _load16(stem)
    except Exception as e:
        return False, lines + [f"words: FAIL could not read the dialogue audio ({e})"]
    bad = 0
    for i, ((t0, t1), exp) in enumerate(zip(spans, expected)):
        E = _tokens(exp)
        if not E: continue
        try:
            H = [t for t in (_norm(w) for w in transcribe(x[int(t0 * 16000):int(t1 * 16000)])) if t]
        except Exception as e:
            return False, lines + [f"words: FAIL the word check could not run ({type(e).__name__}: {e}). "
                                   "Install faster-whisper and the model; the gate never passes without this check."]
        sm = difflib.SequenceMatcher(None, E, H, autojunk=False)
        hit = [False] * len(E)
        for bl in sm.get_matching_blocks():
            for d in range(bl.size): hit[bl.a + d] = True
        # fuzzy second chance for near-misses (Whisper spelling), not for edge words that are clearly absent
        # (26 Dec fix: an edge word may only be matched against the heard words at that same end of the cut;
        #  before, "because" at a cut's end passed because "because" was heard earlier in the cut)
        edge_idx = {0, len(E) - 1} | ({len(E) - 2} if len(E) >= 4 else set())
        for k, e in enumerate(E):
            if hit[k]: continue
            pool = H if k not in edge_idx else (H[:3] if k == 0 else H[-3:])
            if any(difflib.SequenceMatcher(None, e, h).ratio() >= 0.8 for h in pool): hit[k] = True
        # 27 Dec: a long cut can be misheard as a whole ("words and tactics" -> "words than the tactics").
        # Before failing an edge word, transcribe just the last (or first) 4 s of the cut and look for it among the
        # words at that same end. A word that is really cut off is not heard there either, so it still FAILs.
        recheck = []
        for k in sorted(edge_idx):
            if hit[k]: continue
            first = (k == 0)
            a, b = (t0, min(t1, t0 + 4.0)) if first else (max(t0, t1 - 4.0), t1)
            try:
                Hw = [t for t in (_norm(w) for w in transcribe(x[int(a * 16000):int(b * 16000)])) if t]
            except Exception:
                continue
            pool = Hw[:4] if first else Hw[-4:]
            if any(difflib.SequenceMatcher(None, E[k], h).ratio() >= 0.8 for h in pool):
                hit[k] = True; recheck.append(f"{E[k]} (heard in the {b - a:.1f} s at the cut {'start' if first else 'end'}: {' '.join(pool)})")
        miss_edge = [E[k] for k in sorted(edge_idx) if not hit[k]]
        miss_mid = [E[k] for k in range(len(E)) if not hit[k] and k not in edge_idx]
        if recheck and not miss_edge:
            lines.append(f"  cut {i:2d} {t0:7.2f}-{t1:7.2f}  edge re-check OK: {'; '.join(recheck)}")
        if miss_edge:
            bad += 1
            lines.append(f"  cut {i:2d} {t0:7.2f}-{t1:7.2f}  FAIL not heard at the cut edge: {' '.join(miss_edge)}"
                         f"  | caption: {' '.join(E)}  | heard: {' '.join(H)}")
        elif miss_mid:
            lines.append(f"  cut {i:2d} {t0:7.2f}-{t1:7.2f}  WARN check by ear: {' '.join(miss_mid)}  | heard: {' '.join(H)}")
        else:
            lines.append(f"  cut {i:2d} {t0:7.2f}-{t1:7.2f}  OK")
    lines.append(f"words: {'OK' if not bad else f'FAIL {bad} cut(s)'}")
    return bad == 0, lines


# ---------------------------------------------------------------- glue used by the render scripts
def pre_render(x, sr, cuts, report):
    """Run check 1; write the report; stop the render on FAIL (exit 3)."""
    ok, L = edges(x, sr, cuts)
    _write(report, L, append=False)
    print("\n".join(l for l in L if "FAIL" in l or l.startswith("edges: ")))
    if not ok:
        print(f"CUTGATE: render stopped, a cut would clip a word. Fix the cut list. Report: {report}")
        sys.exit(3)

def post_render(video, stem, spans, expected, report):
    """Run check 2 on the finished file; register it on pass; on FAIL rename the video so it can't be posted."""
    ok, L = words(stem, spans, expected)
    _write(report, L, append=True)
    print("\n".join(l for l in L if "FAIL" in l or "WARN" in l or l.startswith("words: ")))
    if ok:
        _register(video, os.path.basename(video))
        print(f"CUTGATE: PASS {os.path.basename(video)}")
        return True
    root, ext = os.path.splitext(video); bad = f"{root} GATE-FAIL{ext}"
    os.replace(video, bad)
    print(f"CUTGATE: FAIL, renamed to {os.path.basename(bad)}; it can't be uploaded. Report: {report}")
    sys.exit(3)

def derive(src, dst, tol=0.15):
    """Register dst (music mix / preview / audio swap of src) if src passed and the durations match."""
    if not passed(src):
        print(f"CUTGATE: {os.path.basename(src)} has not passed the gate; {os.path.basename(dst)} not registered"); return False
    dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                         capture_output=True, text=True).stdout.strip() or 0)
    if abs(dur(src) - dur(dst)) > tol:
        print(f"CUTGATE: duration changed ({dur(src):.2f} -> {dur(dst):.2f} s); re-render and gate it instead"); return False
    _register(dst, f"{os.path.basename(dst)} <- {os.path.basename(src)}"); return True

def endcard(src, dst, max_card=3.5):
    """Register dst = passed src + an appended end card, only if the added part is at most max_card s and silent."""
    if not passed(src):
        print(f"CUTGATE: {os.path.basename(src)} has not passed the gate; {os.path.basename(dst)} not registered"); return False
    dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                         capture_output=True, text=True).stdout.strip() or 0)
    d0, d1 = dur(src), dur(dst)
    if not (0 < d1 - d0 <= max_card + 0.15):
        print(f"CUTGATE: {d0:.2f} -> {d1:.2f} s is not a short end card; re-render and gate it instead"); return False
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{d0 + 0.05:.3f}", "-i", dst, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[0-9.]+|-inf) dB", r)
    if m and m.group(1) != "-inf" and float(m.group(1)) > -60:
        print(f"CUTGATE: the end card has sound (max {m.group(1)} dB); not registered"); return False
    _register(dst, f"{os.path.basename(dst)} <- {os.path.basename(src)} + silent end card"); return True

def _write(fn, L, append):
    with open(fn, "a" if append else "w") as f: f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    if a[0] == "edges":
        import soundfile as sf
        x, sr = sf.read(a[1], dtype="float64")
        ok, L = edges(x, sr, [tuple(map(float, s.split("-"))) for s in a[2:]]); print("\n".join(L)); sys.exit(0 if ok else 3)
    if a[0] == "derive": sys.exit(0 if derive(a[1], a[2]) else 3)
    if a[0] == "endcard": sys.exit(0 if endcard(a[1], a[2]) else 3)
    if a[0] == "ok":
        p = passed(a[1]); print("PASS" if p else "NOT PASSED"); sys.exit(0 if p else 3)
    print(__doc__); sys.exit(1)
