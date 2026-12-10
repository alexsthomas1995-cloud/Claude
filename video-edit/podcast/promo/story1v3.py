from PIL import Image, ImageDraw, ImageFont, ImageFilter
BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; BOLD='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
WHITE=(255,255,255); WARM=(255,196,120); INK=(40,24,12)
src=Image.open('../smile/final/cover_smile_12.jpg').convert('RGB')
def shadow_text(img,xy,s,font,fill):
    sh=Image.new('L',img.size,0); ImageDraw.Draw(sh).text((xy[0]+font.size*0.03,xy[1]+font.size*0.05),s,font=font,fill=200,anchor='mm')
    img.paste((0,0,0),mask=sh.filter(ImageFilter.GaussianBlur(font.size*0.06))); ImageDraw.Draw(img).text(xy,s,font=font,fill=fill,anchor='mm')
def pill(img,cx,cy,s,font,bg,fg,padx=44,pady=26):
    d=ImageDraw.Draw(img); w=d.textlength(s,font=font); h=font.size
    d.rounded_rectangle([cx-w/2-padx,cy-h/2-pady,cx+w/2+padx,cy+h/2+pady],radius=h/2+pady,fill=bg); d.text((cx,cy),s,font=font,fill=fg,anchor='mm')
img=src.filter(ImageFilter.UnsharpMask(2,50,2))
g=Image.new('L',img.size,0); gd=ImageDraw.Draw(g)
for y in range(1000,1920): gd.line([(0,y),(1080,y)],fill=int(min(1,(y-1000)/420)*215))
img.paste((0,0,0),mask=g)
shadow_text(img,(540,250),'THE CONNECTION LAB PODCAST',ImageFont.truetype(BLACK,54),WHITE)
pill(img,540,360,'NEW EPISODE OUT NOW',ImageFont.truetype(BOLD,50),WARM,INK)
lines=[("I'M IN A",WHITE),('RELATIONSHIP',WARM),('AFTER 3 YEARS',WHITE)]
d=ImageDraw.Draw(img); sz=170
while max(d.textlength(l,font=ImageFont.truetype(BLACK,sz)) for l,_ in lines)>960: sz-=2
f=ImageFont.truetype(BLACK,sz)
for i,(l,c) in enumerate(lines): shadow_text(img,(540,1260+i*sz*1.0),l,f,c)
pill(img,540,1260+3*sz*1.0+40,'Link in bio',ImageFont.truetype(BOLD,58),WHITE,INK)
img.save('v3/Story1_v2_new-episode.jpg',quality=92,subsampling=0); print('font',sz)
