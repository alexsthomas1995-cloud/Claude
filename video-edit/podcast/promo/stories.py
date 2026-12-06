from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; BOLD='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
WHITE=(255,255,255); WARM=(255,196,120); INK=(40,24,12)
src=Image.open('../thumb/src_frame.png').convert('RGB')
def shadow_text(img,xy,s,font,fill,anchor='mm',blur=0.06):
    sh=Image.new('L',img.size,0); ImageDraw.Draw(sh).text((xy[0]+font.size*0.03,xy[1]+font.size*0.05),s,font=font,fill=200,anchor=anchor)
    img.paste((0,0,0),mask=sh.filter(ImageFilter.GaussianBlur(font.size*blur))); ImageDraw.Draw(img).text(xy,s,font=font,fill=fill,anchor=anchor)
def pill(img,cx,cy,s,font,bg,fg,padx=44,pady=26):
    d=ImageDraw.Draw(img); w=d.textlength(s,font=font); h=font.size
    d.rounded_rectangle([cx-w/2-padx,cy-h/2-pady,cx+w/2+padx,cy+h/2+pady],radius=h/2+pady,fill=bg); d.text((cx,cy),s,font=font,fill=fg,anchor='mm')
def grad(img,y0,y1,a=210):
    g=Image.new('L',img.size,0); gd=ImageDraw.Draw(g)
    for y in range(y0,img.size[1]): gd.line([(0,y),(img.size[0],y)],fill=int(min(1,(y-y0)/(y1-y0))*a))
    img.paste((0,0,0),mask=g)
# Story 1: thumbnail art + "New episode out now" + "Link in bio"
s1=src.copy().filter(ImageFilter.UnsharpMask(2,50,2)); grad(s1,1050,1500)
pill(s1,540,330,'NEW EPISODE OUT NOW',ImageFont.truetype(BOLD,52),WARM,INK)
f=ImageFont.truetype(BLACK,190); shadow_text(s1,(540,1330),'LETTING',f,WHITE); shadow_text(s1,(540,1505),'LOVE IN',f,WARM)
pill(s1,540,1680,'Link in bio',ImageFont.truetype(BOLD,58),WHITE,INK)
s1.save('Story1_new-episode.jpg',quality=92,subsampling=0)
# Story 3: text frame on a warm blurred background
bg=ImageEnhance.Brightness(src.filter(ImageFilter.GaussianBlur(40))).enhance(0.45)
f=ImageFont.truetype(BLACK,150)
for i,l in enumerate(['WHICH PART','HIT','HARDEST?']): shadow_text(bg,(540,700+i*160),l,f,WHITE if i<2 else WARM)
shadow_text(bg,(540,1240),'Full episode,',ImageFont.truetype(BOLD,70),WHITE)
pill(bg,540,1370,'Link in bio',ImageFont.truetype(BOLD,62),WARM,INK)
bg.save('Story3_which-part-hit-hardest.jpg',quality=92,subsampling=0)
