# tx.py <wav> <out.json>: faster-whisper large-v3 word timestamps
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, info = m.transcribe(sys.argv[1], word_timestamps=True, vad_filter=False, condition_on_previous_text=False, language="en")
out = []
for s in segs:
    out.append(dict(a=s.start, b=s.end, t=s.text, w=[dict(w=w.word, a=w.start, b=w.end, p=w.probability) for w in s.words]))
json.dump(out, open(sys.argv[2], "w"))
print("TX", sys.argv[1], len(out))
