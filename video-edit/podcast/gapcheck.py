import numpy as np, soundfile as sf, json
from faster_whisper import WhisperModel
db=np.load('db100.npy'); sil=db<-25; gaps=[]; i=0
while i<len(db):
    if sil[i]:
        j=i
        while j<len(db) and sil[j]: j+=1
        if j-i>=20: gaps.append((i/10,j/10))
        i=j
    else: i+=1
x,sr=sf.read('a16.wav',dtype='float32')
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
out=[]
extra=[(2099.5,2104.5,'check'),(1676,1700,'check'),(1196,1216,'check'),(1727,1748,'check'),(2072,2077,'check')]
for a,b,*tag in [(a,b) for a,b in gaps]+extra:
    seg=x[int(a*sr):int(b*sr)]
    ss,_=m.transcribe(seg,language='en',vad_filter=False,condition_on_previous_text=False,no_speech_threshold=0.9)
    t=' | '.join(f'{s.start+a:.1f}-{s.end+a:.1f}:{s.text.strip()}' for s in ss)
    peak=float(db[int(a*10):int(b*10)].max())
    out.append((a,b,peak,t)); print(f'{a:.1f}-{b:.1f} ({b-a:.1f}s) peak{peak:.0f}dB {tag} :: {t}',flush=True)
json.dump(out,open('gapcheck.json','w'))
