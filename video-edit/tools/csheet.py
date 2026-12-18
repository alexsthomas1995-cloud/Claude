# csheet.py <video> <out_prefix> [spec.json]  -> contact sheets of ~12 stills (timestamped), first/last frame,
# every cut start (+0.15 s) and each cut's middle when a kel_cut spec is given, else 24 evenly spaced stills.
import sys, json, subprocess
from PIL import Image, ImageDraw
V, P = sys.argv[1], sys.argv[2]
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V],capture_output=True,text=True).stdout)
if len(sys.argv) > 3:
    cuts = json.load(open(sys.argv[3]))["cuts"]; t = 0; T = [0.05]
    for c in cuts:
        d = c[1] - c[0]; T += [t + 0.15, t + d / 2]; t += d
    T.append(dur - 0.1)
else:
    T = [0.05] + [dur * i / 23 for i in range(1, 23)] + [dur - 0.1]
T = sorted(set(round(x, 2) for x in T if x < dur))
ims = []
for x in T:
    o = subprocess.run(["ffmpeg","-v","error","-ss",str(x),"-i",V,"-frames:v","1","-vf","scale=-2:400","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout
    import io; im = Image.open(io.BytesIO(o)).convert("RGB"); d = ImageDraw.Draw(im)
    d.rectangle([0,0,90,22],fill=(0,0,0)); d.text((4,4),f"{int(x//60)}:{x%60:05.2f}",fill=(255,255,0)); ims.append(im)
w, h = ims[0].size
for k in range(0, len(ims), 12):
    grp = ims[k:k+12]; S = Image.new("RGB",(w*min(6,len(grp)), h*((len(grp)+5)//6)),(30,30,30))
    for i, im in enumerate(grp): S.paste(im,((i%6)*w,(i//6)*h))
    S.save(f"{P}_{k//12+1}.jpg", quality=80); print(f"{P}_{k//12+1}.jpg")
