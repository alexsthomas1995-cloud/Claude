import sys, json, re, subprocess, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly, butter, sosfiltfilt
cfg=json.load(open(sys.argv[1])); T=cfg['take']; D='v'; OUT=cfg['out']
A=f"{D}/a{T}.MP4"; B=f"{D}/b{cfg['camb']}.MOV"
def run(c): subprocess.run(c,shell=True,check=True)
run(f"ffmpeg -v error -y -i {A} -vn -c:a pcm_f32le {D}/A_{T}.wav"); run(f"ffmpeg -v error -y -i {B} -vn -c:a pcm_f32le {D}/B_{T}.wav")
a,sr=sf.read(f"{D}/A_{T}.wav"); b,_=sf.read(f"{D}/B_{T}.wav")
am,bm=a.mean(1),b.mean(1)
# coarse sync on 1 kHz envelopes, fine sync at 48k on a 20 s window
ea=np.abs(resample_poly(am,1,48)); eb=np.abs(resample_poly(bm,1,48))
lag=np.argmax(fftconvolve(eb,ea[::-1]))-(len(ea)-1)
s0=int(min(30,len(am)/sr/2)*sr); w=a[s0:s0+20*sr].mean(1); bs=s0+int(lag*48)
seg=bm[max(0,bs-2400):bs+20*sr+2400]; c=fftconvolve(seg,w[::-1],mode='valid')
fine=np.argmax(np.abs(c))-2400; off=(lag*48+fine)/sr   # B_time = A_time + off
print("sync offset camB-camA (s):",round(off,4))
# speech audio = camA ch0 (lav), envelope for cut snapping
x=a[:,0]; h=sr//100; n=len(x)//h; env=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-9)
floor=np.percentile(env,10)
W=[w for s in json.load(open(f"aud/w{T}.json")) for w in s['words']]
def snap_out(t):   # first point >=150ms after sound ends, before next word
    nxt=min([w['s'] for w in W if w['s']>t+0.05]+[t+1.0])
    k=int(t*100)
    while k<len(env) and env[k]>floor+10 and k<int(nxt*100): k+=1
    return min(k/100+0.15, nxt-0.03)
def snap_in(t):
    k=int(t*100)
    while k>0 and env[k-1]>floor+10 and k>int(t*100)-30: k-=1
    return max(0,k/100-0.08)
keep=[(snap_in(s),snap_out(e)) for s,e in cfg['keep']]
KQ=cfg.get('kelvin')
if KQ: keep=[(snap_in(KQ[0]),min(snap_out(KQ[1]),keep[0][0]-0.01) if keep[0][0]>KQ[1] else snap_out(KQ[1]))]+keep
FPS=25; keep=[(round(s*FPS)/FPS,round(e*FPS)/FPS) for s,e in keep]
print("keep",keep)
# audio: HPF, concat with fades, compress, normalise -14 LUFS
y=sosfiltfilt(butter(2,80,'hp',fs=sr,output='sos'),x)
import pyloudnorm as pyln
meter=pyln.Meter(sr)
if KQ:
    k0,k1=keep[0]; ks=y[int(k0*sr):int(k1*sr)]
    rest=np.concatenate([y[int(a*sr):int(b*sr)] for a,b in keep[1:]])
    try:
        gk=np.clip(meter.integrated_loudness(rest)-meter.integrated_loudness(ks)-1.5,-12,20)
    except Exception: gk=10
    f=int(0.02*sr); env_=np.ones(len(ks)); env_[:f]=np.linspace(1,1,f)
    y[int(k0*sr):int(k1*sr)]=ks*10**(gk/20); print('kelvin gain dB',round(float(gk),1))
for a,b in cfg.get('bleep',[]):
    i,j=int(a*sr),int(b*sr); rms=np.sqrt((y[i:j]**2).mean()); t_=np.arange(j-i)/sr
    tone=np.sin(2*np.pi*1000*t_)*rms*1.1; f=int(0.005*sr); tone[:f]*=np.linspace(0,1,f); tone[-f:]*=np.linspace(1,0,f); y[i:j]=tone
parts=[]; fd=int(0.01*sr)
for s,e in keep:
    p=y[int(round(s*sr)):int(round(s*sr))+round((e-s)*FPS)*sr//FPS].copy(); p[:fd]*=np.linspace(0,1,fd); p[-fd:]*=np.linspace(1,0,fd); parts.append(p)
sf.write(f"{D}/st_{T}.wav",np.concatenate(parts),sr,subtype='FLOAT')
def lufs(f):
    o=subprocess.run(f"ffmpeg -hide_banner -i {f} -af ebur128=peak=true -f null - 2>&1 | grep -E '^\\s+(I|Peak):' | tail -2",shell=True,capture_output=True,text=True).stdout
    v=re.findall(r"-?\d+\.\d",o); return float(v[0]),float(v[1])
I0,_=lufs(f"{D}/st_{T}.wav"); pre=-24-I0
def master(mk):
    run(f"ffmpeg -v error -y -i {D}/st_{T}.wav -af \"volume={pre:.2f}dB,acompressor=threshold=-26dB:ratio=3:attack=10:release=150:knee=6,acompressor=threshold=-16dB:ratio=4:attack=3:release=80:knee=4,volume={mk:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=1:release=50:level=false:asc=1,aresample=48000,pan=stereo|c0=c0|c1=c0\" -c:a pcm_s24le {D}/m_{T}.wav")
    return lufs(f"{D}/m_{T}.wav")
g=13.0
for _ in range(5):
    I,P=master(g)
    if abs(I+14)<0.25: break
    g+= -14-I
print("master LUFS",I,"peak",P,"makeup",round(g,2))
# shots: alternate cameras; split long segments at sentence ends (~every 5-9 s)
shots=[]; cam=0
for si,(s,e) in enumerate(keep):
    if KQ and si==0:
        shots.append((s,e,0)); cam=1; continue
    ends=[W[i]['e'] for i in range(len(W)-1) if s<W[i]['e']<e-1.2]
    strong=set(W[i]['e'] for i in range(len(W)-1) if s<W[i]['e']<e-1.2 and (W[i]['w'].strip()[-1:] in '.?!,' or W[i+1]['s']-W[i]['e']>=0.2))
    cur=s
    for t in ends:
        if t-cur>=2.4 and (t in strong or t-cur>=3.8):
            cut=round((t+0.06)*FPS)/FPS; shots.append((cur,cut,cam)); cam^=1; cur=cut
    shots.append((cur,e,cam)); cam^=1
open(f"{D}/list_{T}.txt","w").write("")
for i,(s,e,c) in enumerate(shots):
    nf=round((e-s)*FPS); src=A if c==0 else B; t0=s if c==0 else s+off; lut='lut/camA.cube' if c==0 else 'lut/camB.cube'
    z=1.0 if (i//2)%2==0 else (1.18 if c==0 else 1.15)
    cx,cy=(0.50,0.30) if c==0 else (0.47,0.28)
    crop=f"crop=iw/{z}:ih/{z}:max(0\\,min(iw-iw/{z}\\,iw*{cx}-iw/{z}/2)):max(0\\,min(ih-ih/{z}\\,ih*{cy}-ih/{z}*0.3))," if z>1 else ""
    vf=f"fps=25,{crop}scale=1080:1920:in_range=tv:in_color_matrix=bt709:flags=lanczos,format=gbrpf32le,lut3d={lut}:interp=tetrahedral,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p"
    run(f"ffmpeg -v error -y -ss {max(0,t0-1):.3f} -i {src} -ss {min(1,t0):.3f} -frames:v {nf} -an -vf \"{vf}\" -c:v libx264 -preset veryfast -crf 10 -threads 4 {D}/sh_{T}_{i:02d}.mp4")
    open(f"{D}/list_{T}.txt","a").write(f"file sh_{T}_{i:02d}.mp4\n")
# captions (v4 style): 1-3 words, centred, keyword highlight; question label top-left
marks=[]; acc=0
for s,e in keep: marks.append((s,e,acc)); acc+=e-s
def o(t):
    for s,e,m in marks:
        if s<=t<e: return m+t-s
    return None
fix=cfg.get('fix',{}); hl=set(cfg.get('highlight',[]))
words=[]
kq_end_out=(keep[0][1]-keep[0][0]) if KQ else 0
for w in W:
    if KQ and KQ[0]-0.3<=w['s']<=KQ[1]+0.1: continue
    if any(a-0.05<=w['s']<=b for a,b in cfg.get('bleep',[])):
        w=dict(w); core=w['w'].strip(); w['w']=' '+core[0]+'*'*max(2,len(core.strip('.,?!'))-1)+core[len(core.rstrip('.,?!')):]
    t=o(w['s']+0.01)
    if t is None: continue
    txt=w['w'].strip(); words.append([t,o(min(w['e'],w['s']+1.5)-0.01) or t+0.3,txt])
for k,v in fix.items():
    for ww in words:
        if ww[2].strip('.,?!').lower()==k.lower(): ww[2]=ww[2].replace(ww[2].strip('.,?!'),v)
groups=[]; cur=[]
for ww in words:
    cur.append(ww)
    if len(cur)>=3 or ww[2][-1:] in '.?!,' or len(' '.join(x[2] for x in cur))>14:
        groups.append(cur); cur=[]
if cur: groups.append(cur)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ev=[]
for i,gp in enumerate(groups):
    st=gp[0][0]; en=groups[i+1][0][0] if i+1<len(groups) else gp[-1][1]+0.3
    en=min(en,st+2.5)
    txt=' '.join((r"{\c&HF7C34F&}"+x[2]+r"{\c&HFFFFFF&}") if x[2].strip('.,?!').lower() in hl else x[2] for x in gp)
    ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},CAP,,0,0,0,,{{\\an5\\pos(540,1270)}}{txt}")
q=cfg['question']; dur=acc
lab_end=min(dur,(kq_end_out+2.0) if KQ else 4.0)
ev.append(f"Dialogue: 2,{ts(0)},{ts(lab_end)},LBLK,,0,0,0,,{{\\an7\\pos(250,330)}}KELVIN:")
ev.append(f"Dialogue: 2,{ts(0)},{ts(lab_end)},LBLQ,,0,0,0,,{{\\an7\\pos(232,370)}}{q}")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,Arimo,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: LBLK,Arimo,26,&H00FFFFFF,&H00FFFFFF,&H00000000,&HFF000000,0,0,0,0,100,100,2,0,3,10,0,7,0,0,0,1
Style: LBLQ,Arimo,50,&H003AFAFA,&H00FFFFFF,&H00000000,&HFF000000,0,-1,0,0,100,100,0,0,3,14,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f"{D}/cap_{T}.ass","w").write(hdr+"\n".join(ev)+"\n")
run(f"cd {D} && ffmpeg -v error -y -f concat -safe 0 -i list_{T}.txt -i m_{T}.wav -filter_complex \"[0:v]subtitles=cap_{T}.ass:fontsdir=/usr/share/fonts/truetype/croscore,format=yuv420p[v]\" -map \"[v]\" -map 1:a -c:v libx264 -preset slow -crf 19 -threads 4 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart -shortest_buf_duration 1 ../{OUT}")
print("DONE",OUT,"dur",round(acc,2),"shots",len(shots))
