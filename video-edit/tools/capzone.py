# capzone.py <video.mp4> <captions.ass>: for each caption event, grab a mid frame and measure caption ink extent (x) in y 900-1500.
import sys, re, subprocess, numpy as np
v, ass = sys.argv[1], sys.argv[2]
def ts(s): h,m,x=s.split(':'); return int(h)*3600+int(m)*60+float(x)
bad=0
for l in open(ass):
    if not l.startswith('Dialogue'): continue
    p=l.split(',',9); a,b=ts(p[1]),ts(p[2]); txt=re.sub(r'\{[^}]*\}','',p[9]).strip()
    if p[3] not in ('A','G') or not txt: continue
    t=(a+b)/2
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',v,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    f=np.frombuffer(raw,np.uint8).reshape(1920,1080,3).astype(int)
    m=re.search(r'\\pos\((\d+),(\d+)\)',p[9]); y=int(m.group(2)) if m else 1370
    band=f[max(0,y-260):min(1920,y+40)]
    r,g,bb=band[...,0],band[...,1],band[...,2]
    ink=((r>235)&(g>235)&(bb>235))|((r>215)&(g>195)&(bb<80))
    cols=np.where(ink.sum(0)>=3)[0]
    if len(cols)==0: continue
    x0,x1=cols.min(),cols.max(); ok=x0>=60 and x1<=1020
    if x1-x0>840: ok=False
    bad+= not ok
    print(f"{'OK ' if ok else 'BAD'} {a:6.2f} {p[3]} x {x0}-{x1} w {x1-x0}  {txt[:60]}")
print("BAD", bad)
