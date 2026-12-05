import json
cuts=json.load(open("k4/cuts_v2.json")); marks=json.load(open("k4/marks.json"))
caps=json.load(open("k4/captions_v2.json"))
from PIL import ImageFont
PF=ImageFont.truetype("/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf",86)
def fsz(t):
    w=max(PF.getlength(l) for l in t.split("\\N"))
    return 88 if w<=790 else max(76,int(88*790/w))
def ts(t):
    t=max(0,t); h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
def o(seg,t): return marks[seg]+t-cuts[seg]["in"]
END=marks[-1]+cuts[-1]["out"]-cuts[-1]["in"]
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: G,Arimo,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,60,180,0,1
Style: A,Arimo,88,&H003AFAFA,&H003AFAFA,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,60,180,0,1
Style: SH,Arimo,88,&H48000000,&H70000000,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,60,180,0,1
Style: WM,Arimo,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,3,0,1,0,0,7,0,0,0,1
Style: BUB,Arimo,46,&H00202020,&H00202020,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: BOX,Arimo,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
# positions: Alex higher (y=1060 baseline), guest lower (y=1300 baseline); x centred in safe zone (60-900 -> 480)
POS={"A":(540,1080),"G":(540,1320)}
for i,(seg,sp,txt,st) in enumerate(caps):
    nxt=[c for c in caps[i+1:] if c[0]==seg]
    en = nxt[0][3] if nxt else (cuts[seg]["out"] - (0.0 if seg<len(cuts)-1 else 0.45))
    first=not any(c[0]==seg for c in caps[:i])
    a=o(seg,cuts[seg]["in"] if (first and st-cuts[seg]["in"]<0.3) else max(st,cuts[seg]["in"])); b=o(seg,min(en,cuts[seg]["out"]))
    x,y=POS[sp]
    fs=fsz(txt)
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},SH,,0,0,0,,{{\\an2\\pos({x+3},{y+5})\\blur5\\fs{fs}}}{txt}")
    ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},{sp},,0,0,0,,{{\\an2\\pos({x},{y})\\fs{fs}}}{txt}")
# wordmark, whole video
ev.append(f"Dialogue: 3,{ts(0)},{ts(END+1)},SH,,0,0,0,,{{\\an7\\pos(62,232)\\fs46\\fsp3\\blur4}}THE\\NCONNECTION\\NLAB")
ev.append(f"Dialogue: 4,{ts(0)},{ts(END+1)},WM,,0,0,0,,{{\\an7\\pos(60,230)}}THE\\NCONNECTION\\NLAB")
# CTA bubble at ~7.0s for 3.2s + fades (fully readable for 3.2 s)
s0,s1=7.0,7.0+3.2+0.3
def rr(x0,y0,x1,y1,r):
    return (f"m {x0+r} {y0} l {x1-r} {y0} b {x1} {y0} {x1} {y0} {x1} {y0+r} l {x1} {y1-r} b {x1} {y1} {x1} {y1} {x1-r} {y1} "
            f"l {x0+r+120} {y1} l {x0+90} {y1+34} l {x0+100} {y1} l {x0+r} {y1} b {x0} {y1} {x0} {y1} {x0} {y1-r} l {x0} {y0+r} b {x0} {y0} {x0} {y0} {x0+r} {y0}")
ev.append(f"Dialogue: 5,{ts(s0-0.15)},{ts(s1)},BOX,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\1c&HFFFFFF&\\1a&H08&\\fad(150,150)\\shad0\\4a&HFF&}}{rr(170,960,910,1110,36)}{{\\p0}}")
ev.append(f"Dialogue: 6,{ts(s0-0.15)},{ts(s1)},BUB,,0,0,0,,{{\\an5\\pos(540,1035)\\fad(150,150)}}This question came from\\Nour card game.")
open("k4/captions.ass","w").write(hdr+"\n".join(ev)+"\n")
print("end",END)
