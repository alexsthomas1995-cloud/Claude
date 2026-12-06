# reel.py <spec.json>: {"out":..., "segs":[[m0,m1],...] (master seconds), "words":"tx.json", "fix":{}, "hl":[...]}
import sys, json, subprocess, numpy as np, soundfile as sf
P='/tmp/claude-0/s/721306574645/scratchpad'
sp=json.load(open(sys.argv[1])); OUT=sp['out']
x,sr=sf.read('mono.wav'); h=sr//100; n=len(x)//h
env=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
W=json.load(open(sp['words']))
def quiet(k): return env[k]<-26
def snap_in(t):   # back to the start of the sound run (not past the previous word), 60 ms lead
    prev=max([w['e'] for w in W if w['e']<=t-0.05]+[t-0.4]); lim=max(int(t*100)-40,int((prev+0.03)*100))
    k=int(t*100)
    while k>0 and not all(quiet(j) for j in range(k-8,k)) and k>lim: k-=1
    return max(k/100-0.06,prev+0.03)
def snap_out(t):  # 150 ms after sound ends, but before the next word
    nxt=min([w['s'] for w in W if w['s']>=t+0.05]+[t+1.0])
    k=int(t*100)
    while k<n and not all(quiet(j) for j in range(k,k+6)) and k<int((nxt-0.03)*100): k+=1
    return min(k/100+0.15,nxt-0.03)
segs=[(round(snap_in(g[0]) if not (len(g)>2 and 'i' in g[2]) else g[0],2),round(snap_out(g[1]) if not (len(g)>2 and 'o' in g[2]) else g[1],2)) for g in sp['segs']]   # 3rd elem 'i'/'o'/'io' = exact edge
# master -> source time via EDL (master t=0 is cut t=1.12)
keep=json.load(open(f'{P}/pod/edl.json'))['keep']; marks=[]; acc=0
for a,b in keep: d=round((b-a)*50)/50; marks.append((acc,acc+d,a)); acc+=d
def m2s(t):
    c=t+1.12
    for c0,c1,a in marks:
        if c0<=c<c1: return a+c-c0,(c1-1.12)
    raise ValueError(t)
spans=[]
for a,b in segs:
    t=a
    while t<b-0.02:
        s,mend=m2s(t); e=min(b,mend); spans.append((t,e,s)); t=e
FPS=30; spans=[(a,b,s) for a,b,s in spans]
print('segments (master)',segs)
# audio
parts=[]; fd=int(0.01*48000)
y,_=sf.read(f'{P}/pod/full_master.wav')
for a,b,s in spans:
    nf=round((b-a)*FPS); p=y[int(a*48000):int(a*48000)+nf*48000//FPS].copy(); p[:fd]*=np.linspace(0,1,fd)[:,None]; p[-fd:]*=np.linspace(1,0,fd)[:,None]; parts.append(p)
A=np.concatenate(parts); import pyloudnorm as pyln
G=-14-pyln.Meter(48000).integrated_loudness(A); A=A*10**(G/20); print('gain dB',round(G,2))
sf.write('a.wav',A,48000,subtype='FLOAT')
# video shots (alternate 1.00 / 1.12 punch-in at each cut)
open('list.txt','w').write('')
for i,(a,b,s) in enumerate(spans):
    nf=round((b-a)*FPS); z=1.0 if i%2==0 else 1.12
    crop=f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:ih*0.22-ih/{z}*0.22," if z>1 else ""
    subprocess.run(f"ffmpeg -v error -y -ss {max(0,s-1):.3f} -i {P}/pod/src.mp4 -ss {min(1,s):.3f} -frames:v {nf} -an -vf \"fps={FPS},{crop}scale=1080:1920:flags=lanczos,format=yuv420p\" -c:v libx264 -preset veryfast -crf 12 sh{i:02d}.mp4",shell=True,check=True)
    open('list.txt','a').write(f"file sh{i:02d}.mp4\n")
# captions: words inside spans, mapped to output time
om=[]; acc=0
for a,b,s in spans: om.append((a,b,acc)); acc+=round((b-a)*FPS)/FPS
def o(t):
    for a,b,m in om:
        if a<=t<b-0.1: return m+t-a
    for a,b,m in om:   # word stamped just before a cut-in that starts on it
        if a-0.1<=t<a: return m
def seg(t):
    for i,(a,b,m) in enumerate(om):
        if m<=t<m+(b-a)+1e-6: return i
fix=sp.get('fix',{}); hl=set(sp.get('hl',[])); words=[]
for w in W:
    t=o(w['s']+0.02)
    if t is None: continue
    txt=fix.get(w['w'].strip(),w['w'].strip()); words.append([t,txt])
words.sort(); groups=[]; cur=[]
for i,(t,txt) in enumerate(words):
    if cur and seg(t)!=seg(cur[-1][0]): groups.append(cur); cur=[]
    cur.append((t,txt))
    if len(cur)>=3 or txt[-1:] in '.?!,' or len(' '.join(c[1] for c in cur))>13: groups.append(cur); cur=[]
if cur: groups.append(cur)
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
ev=[]
for i,g in enumerate(groups):
    st=g[0][0]; en=min(groups[i+1][0][0] if i+1<len(groups) else acc, st+2.2)
    txt=' '.join((r"{\c&H78C4FF&}"+c+r"{\c&HFFFFFF&}") if c.strip('.,?!').lower() in hl else c for _,c in g)
    ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},CAP,,0,0,0,,{{\\an5\\pos(540,1440)}}{txt}")
hdr=open('hdr.ass').read()
open('cap.ass','w').write(hdr+"\n".join(ev)+"\n")
open(OUT.replace('.mp4','.srt'),'w').write("\n".join(f"{i+1}\n{ts(g[0][0]).replace('.',',')}0 --> {ts(min(groups[i+1][0][0] if i+1<len(groups) else acc,g[0][0]+2.2)).replace('.',',')}0\n{' '.join(c for _,c in g)}\n" for i,g in enumerate(groups)))
subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i list.txt -i a.wav -filter_complex \"[0:v]subtitles=cap.ass:fontsdir=/usr/share/fonts/truetype/croscore,format=yuv420p[v];[1:a]alimiter=limit=0.84:level=false,aresample=48000[a]\" -map \"[v]\" -map \"[a]\" -c:v libx264 -preset slow -crf 19 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart {OUT}",shell=True,check=True)
print('DONE',OUT,round(acc,2),'s; spans (master a,b -> src s):',[(round(a,2),round(b,2),round(s,2)) for a,b,s in spans])
