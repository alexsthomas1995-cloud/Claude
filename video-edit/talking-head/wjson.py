# wjson.py <A.wav (camA, 48k)> <out.json> [model] -> renderer word format, RØDE ch0, merges "90 %" -> "90%"
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
a,sr=sf.read(sys.argv[1],dtype='float32'); x=resample_poly(a[:,0],1,3).astype('float32'); W0=float(sys.argv[4]) if len(sys.argv)>4 else 0; W1=float(sys.argv[5]) if len(sys.argv)>5 else len(x)/16000; x=x[int(W0*16000):int(W1*16000)]
m=WhisperModel(sys.argv[3] if len(sys.argv)>3 else 'medium.en',device='cpu',compute_type='int8',cpu_threads=4)
ss,_=m.transcribe(x,word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
out=[]
for s in ss:
    ws=[]
    for w in s.words:
        t=w.word.strip()
        if t.startswith('%') and ws: ws[-1]['w']+=t; ws[-1]['e']=round(w.end+W0,2); continue
        ws.append({'s':round(w.start+W0,2),'e':round(w.end+W0,2),'w':' '+t})
    out.append({'words':ws}); print(' '.join(w['w'].strip() for w in ws),flush=True)
json.dump(out,open(sys.argv[2],'w'))
