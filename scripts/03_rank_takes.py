"""Objective take check: duration, pitch movement, and whether every word is intelligible.
usage: 03_rank_takes.py features|words"""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
ps = sorted(p for l in (sys.argv[2:] or ["*"]) for p in glob.glob(f"voices/{l}_take*.mp3"))
if sys.argv[1] == "features":
    import librosa
    for p in ps:
        y, sr = librosa.load(p, sr=16000); t, _ = librosa.effects.trim(y, top_db=38)
        f = librosa.yin(t, fmin=70, fmax=450, sr=sr); r = librosa.feature.rms(y=t)[0]
        n = min(len(f), len(r)); f = f[:n][r[:n] > r.max()*.15]
        print(f"{os.path.basename(p)[:-4]} {len(t)/sr:.2f}s f0={np.median(f):.0f} move={np.std(12*np.log2(f/np.median(f))):.1f} peak={abs(y).max():.2f}")
else:
    import librosa
    from faster_whisper import WhisperModel
    w = WhisperModel("base.en", compute_type="int8", cpu_threads=3)
    for p in ps:
        s = list(w.transcribe(librosa.load(p, sr=16000)[0], beam_size=1, word_timestamps=True)[0])
        print(os.path.basename(p)[:-4], round(float(np.mean([x.avg_logprob for x in s])), 2) if s else None, " ".join(f"{k.word.strip()}@{k.start:.2f}" for x in s for k in x.words), flush=True)
