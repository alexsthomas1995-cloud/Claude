import sys, json, subprocess, re, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfiltfilt
from PIL import ImageFont
spec=json.load(open(sys.argv[1])); K=spec['k']; ROOT=sys.argv[2]; OUT=sys.argv[3]
W=f"{ROOT}/{K}"; R=f"{ROOT}/rc/{K}"; subprocess.run(f"mkdir -p {R}/segs",shell=True,check=True)
FPS=24000/1001; SR=48000
def run(c): subprocess.run(c,shell=True,check=True)
old=json.load(open(f"{W}/cuts.json"))
cuts=spec['cuts']
# ---------- frame-exact plan
plan=[]
for i,(a,b,sp,caps) in enumerate(cuts):
    j=[k for k,o in enumerate(old) if o['in']-1e-3<=a and b<=o['out']+1e-3]
    assert j, f"cut {i} {a}-{b} not inside an old segment"
    j=j[0]; f0=round((a-old[j]['in'])*FPS); n=round((b-a)*FPS)
    plan.append(dict(j=j,f0=f0,n=n,src_in=old[j]['in']+f0/FPS,sp=sp,caps=caps))
# zoom: alternate punch-in on consecutive guest cuts to hide jump cuts
z=1.0; g_prev=False
for p in plan:
    if p['sp']=='G':
        z = (1.10 if z==1.0 else 1.0) if g_prev else 1.0
        g_prev=True
    else:
        g_prev=False; z=1.0
    p['z']=z
for i,p in enumerate(plan):
    vf=f"trim=start_frame={p['f0']}:end_frame={p['f0']+p['n']},setpts=PTS-STARTPTS"
    if p['z']!=1.0:
        zz=p['z']; vf+=f",crop=iw/{zz}:ih/{zz}:(iw-iw/{zz})/2:(ih-ih/{zz})*0.30,scale=1080:1920:flags=lanczos"
    if i==len(plan)-1 and spec.get('hold',0)>0:
        vf+=f",tpad=stop_mode=clone:stop_duration={spec['hold']}"
    run(f"ffmpeg -v error -y -i {W}/segs/s{p['j']}.mp4 -an -vf \"{vf},format=yuv420p\" -r 24000/1001 -c:v libx264 -preset veryfast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {R}/segs/n{i}.mp4")
open(f"{R}/segs/list.txt","w").write("".join(f"file 'n{i}.mp4'\n" for i in range(len(plan))))
# ---------- audio
raw,_=sf.read(f"{W}/raw48.wav",dtype="float64"); df,_=sf.read(f"{W}/df3_48.wav",dtype="float64")
n=min(len(raw),len(df)); raw=raw[:n]; df=df[:n]
if raw.ndim>1: raw=raw.mean(1)
if df.ndim>1: df=df.mean(1)
hp=butter(2,90,'hp',fs=SR,output='sos')
guest=sosfiltfilt(hp,0.8*df+0.2*raw); alex=sosfiltfilt(hp,raw)
meter=pyln.Meter(SR)
def L(x,sp): return meter.integrated_loudness(np.concatenate([x[int(a*SR):int(b*SR)] for a,b in sp]))
AS=[(p['src_in'],p['src_in']+p['n']/FPS) for p in plan if p['sp']=='A']
GS=[(p['src_in'],p['src_in']+p['n']/FPS) for p in plan if p['sp']=='G']
ga=10**((L(guest,GS)-1.5-L(alex,AS))/20)
f=int(0.008*SR); parts=[]; marks=[]; t=0
for p in plan:
    a=int(round(p['src_in']*SR)); m=int(round(p['n']/FPS*SR))
    seg=(alex*ga if p['sp']=='A' else guest)[a:a+m].copy()
    seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    parts.append(seg); marks.append(t); t+=p['n']/FPS
if spec.get('hold',0)>0:
    parts.append(np.zeros(int(round(spec['hold']*SR))));
y=np.concatenate(parts); END=t+spec.get('hold',0)
sf.write(f"{R}/dialog_stem.wav",y,SR,subtype="FLOAT")
def lufs(fn):
    o=subprocess.run(f"ffmpeg -hide_banner -i {fn} -af ebur128=peak=true -f null - 2>&1 | grep -E '^\\s+(I|Peak):' | tail -2",shell=True,capture_output=True,text=True).stdout
    v=re.findall(r"-?\d+\.\d",o); return float(v[0]),float(v[1])
I0,_=lufs(f"{R}/dialog_stem.wav"); pre=-24-I0
def master(mk):
    run(f"ffmpeg -v error -y -i {R}/dialog_stem.wav -af \"volume={pre:.2f}dB,acompressor=threshold=-26dB:ratio=3:attack=10:release=150:knee=6,acompressor=threshold=-16dB:ratio=4:attack=3:release=80:knee=4,volume={mk:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=1:release=50:level=false:asc=1,aresample=48000,pan=stereo|c0=c0|c1=c0\" -c:a pcm_s24le {R}/master.wav")
    return lufs(f"{R}/master.wav")
mk=10.0
for _ in range(6):
    I,P=master(mk)
    if abs(I+14)<0.25: break
    mk+=(-14-I)
print("master",I,P)
# ---------- captions
PF=ImageFont.truetype("/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf",86)
def fsz(t):
    w=max(PF.getlength(l) for l in t.split("\\N")); return 88 if w<=790 else max(72,int(88*790/w))
def ts(t):
    t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr=open(f"{W}/captions.ass").read().split("[Events]")[0]+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
POS={"A":(540,1080),"G":(540,1320)}
ev=[]
for i,p in enumerate(plan):
    s_out=marks[i]; e_out=marks[i]+p['n']/FPS + (spec.get('hold',0) if i==len(plan)-1 else 0)
    for k,(txt,st) in enumerate(p['caps']):
        a=s_out if k==0 else s_out+max(0,st-p['src_in'])
        b=(s_out+p['caps'][k+1][1]-p['src_in']) if k+1<len(p['caps']) else e_out-(0.45 if i==len(plan)-1 else 0)
        x,yy=POS[p['sp']]; fs=fsz(txt)
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},SH,,0,0,0,,{{\\an2\\pos({x+3},{yy+5})\\blur5\\fs{fs}}}{txt}")
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},{p['sp']},,0,0,0,,{{\\an2\\pos({x},{yy})\\fs{fs}}}{txt}")
ev.append(f"Dialogue: 3,{ts(0)},{ts(END+1)},SH,,0,0,0,,{{\\an7\\pos(62,232)\\fs46\\fsp3\\blur4}}THE\\NCONNECTION\\NLAB")
ev.append(f"Dialogue: 4,{ts(0)},{ts(END+1)},WM,,0,0,0,,{{\\an7\\pos(60,230)}}THE\\NCONNECTION\\NLAB")
s0=spec['cta']; s1=s0+3.2+0.15
def rr(x0,y0,x1,y1,r):
    return (f"m {x0+r} {y0} l {x1-r} {y0} b {x1} {y0} {x1} {y0} {x1} {y0+r} l {x1} {y1-r} b {x1} {y1} {x1} {y1} {x1-r} {y1} "
            f"l {x0+r+120} {y1} l {x0+90} {y1+34} l {x0+100} {y1} l {x0+r} {y1} b {x0} {y1} {x0} {y1} {x0} {y1-r} l {x0} {y0+r} b {x0} {y0} {x0} {y0} {x0+r} {y0}")
ev.append(f"Dialogue: 5,{ts(s0-0.15)},{ts(s1)},BOX,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\1c&HFFFFFF&\\1a&H08&\\fad(150,150)\\shad0\\4a&HFF&}}{rr(170,960,910,1110,36)}{{\\p0}}")
ev.append(f"Dialogue: 6,{ts(s0-0.15)},{ts(s1)},BUB,,0,0,0,,{{\\an5\\pos(540,1035)\\fad(150,150)}}This question came from\\Nour card game.")
open(f"{R}/captions.ass","w").write(hdr+"\n".join(ev)+"\n")
run(f"cd {R} && ffmpeg -v error -y -f concat -safe 0 -i segs/list.txt -i master.wav -filter_complex \"[0:v]subtitles=captions.ass:fontsdir=/usr/share/fonts/truetype/croscore,format=yuv420p[v]\" -map \"[v]\" -map 1:a -shortest -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -movflags +faststart {OUT}")
d=subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {OUT}",shell=True,capture_output=True,text=True).stdout.strip()
print("DONE",OUT,"dur",d,"cuts",len(plan),"END",round(END,2))
