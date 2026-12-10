from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src=Image.open('../smile/final/cover_smile_12.jpg').convert('RGB')       # 1080x1920 original frame
FONT='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
WHITE=(255,255,255); WARM=(255,196,120)
def text(img,lines,x,y,size,anchor_x='l',gap=0.92):
    d=ImageDraw.Draw(img); f=ImageFont.truetype(FONT,size); out=[]
    for i,(s,col) in enumerate(lines):
        w=d.textlength(s,font=f); xx=x if anchor_x=='l' else x-w/2; yy=y+i*size*gap
        sh=Image.new('L',img.size,0); ImageDraw.Draw(sh).text((xx+size*0.03,yy+size*0.05),s,font=f,fill=200)
        img.paste((0,0,0),mask=sh.filter(ImageFilter.GaussianBlur(size*0.06)))
        d.text((xx,yy),s,font=f,fill=col); out.append(w)
    return out
# --- YouTube 1280x720: photo right, text left ---
yt=Image.new('RGB',(1280,720))
bg=src.crop((0,200,1080,808)).resize((1280,720),Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
yt.paste(ImageEnhance.Brightness(bg).enhance(0.55))
ph=src.crop((150,300,950,1100)).resize((720,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
m=Image.new('L',(720,720),255); md=ImageDraw.Draw(m)
for i in range(160): md.line([(i,0),(i,720)],fill=int(255*i/160))   # soft left edge
yt.paste(ph,(560,0),m)
text(yt,[('LETTING',WHITE),('LOVE IN',WARM)],40,190,150)
yt.save('v3/youtube_thumbnail_1280x720.jpg',quality=92,subsampling=0)
# --- Podcast 3000x3000 square: face top, text bottom ---
import sys; sys.exit(0)
sq=src.crop((0,280,1080,1360)).resize((3000,3000),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,70,2))
g=Image.new('L',(3000,3000),0); gd=ImageDraw.Draw(g)
for y in range(1850,3000): gd.line([(0,y),(3000,y)],fill=int(min(1,(y-1850)/700)*200))
sq.paste((0,0,0),mask=g)
text(sq,[('LETTING',WHITE),('LOVE IN',WARM)],1500,2020,440,anchor_x='c')
sq.save('podcast_cover_3000x3000.jpg',quality=90,subsampling=0)
