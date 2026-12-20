# endcard.py <reel.mp4> <out.mp4>: appends a 3 s CTA end card (blurred last frame) to the reel
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src,out=sys.argv[1:3]
dur=float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {src}",shell=True,capture_output=True,text=True).stdout)
subprocess.run(f"ffmpeg -v error -y -sseof -0.1 -i {src} -frames:v 1 last.png",shell=True,check=True)
BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; BOLD='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
img=ImageEnhance.Brightness(Image.open('last.png').convert('RGB').filter(ImageFilter.GaussianBlur(36))).enhance(0.42)
d=ImageDraw.Draw(img); W=(255,255,255); WARM=(255,196,120); INK=(40,24,12)
fb=ImageFont.truetype(BOLD,66); fk=ImageFont.truetype(BLACK,118)
d.text((540,640),'Watch the full episode on',font=fb,fill=W,anchor='mm')
sz=150
while d.textlength('THE CONNECTION',font=ImageFont.truetype(BLACK,sz))>940: sz-=2
fk=ImageFont.truetype(BLACK,sz)
for i,l in enumerate(['THE CONNECTION','LAB PODCAST']): d.text((540,790+i*sz*1.05),l,font=fk,fill=WARM,anchor='mm')
d.text((540,790+2*sz*1.05+10),'w/ Alex T',font=ImageFont.truetype(BLACK,int(sz*0.62)),fill=W,anchor='mm')
f=ImageFont.truetype(BOLD,64); t='Link in bio'; w=d.textlength(t,font=f)
Y=790+2*sz*1.05+10+150
d.rounded_rectangle([540-w/2-56,Y-32-30,540+w/2+56,Y+32+30],radius=62,fill=W); d.text((540,Y),t,font=f,fill=INK,anchor='mm')
img.save('endcard.png')
subprocess.run(f"""ffmpeg -v error -y -i {src} -loop 1 -t 3 -framerate 24000/1001 -i endcard.png -f lavfi -t 3 -i anullsrc=r=48000:cl=stereo -filter_complex "[0:a]afade=t=out:st={dur-0.25:.3f}:d=0.25[a0];[1:v]fps=24000/1001,format=yuv420p,setsar=1[v1];[0:v][a0][v1][2:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart {out}""",shell=True,check=True)
print(out, round(dur+3,2))
