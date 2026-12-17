# ftx.py wav "a-b" ... : verbatim (filler-prompted) word transcription of each window, one line per window
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
sr = 16000
x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
for win in sys.argv[2:]:
    a, b = map(float, win.split("-"))
    seg = x[int(a*sr):int(b*sr)]
    segs, _ = m.transcribe(seg, language="en", word_timestamps=True, condition_on_previous_text=False, vad_filter=False,
        initial_prompt="Umm, uh, I, I mean, like, you know, so, uh, yeah. Hmm.")
    ws = [f"{w.word.strip()}[{a+w.start:.2f}]" for s in segs for w in s.words]
    print(f"{win}: " + " ".join(ws), flush=True)
