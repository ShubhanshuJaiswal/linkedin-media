import sys, json
sys.path.insert(0, '/home/claude/work')
from PIL import Image, ImageDraw, ImageFont
import script
B = script.BLOG   # {"title","subtitle","before":"label","after":"label"} ; frames f_old.png / f_new.png made by stills_clean.py
T='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(sz,w=b'ExtraBold'):
    f=ImageFont.truetype(T,sz); f.set_variation_by_name(w); return f
W,H=1080,1350
im=Image.new('RGB',(W,H),(9,13,28)); d=ImageDraw.Draw(im)
def crop(p): return Image.open(p).convert('RGB').crop((20,150,1260,640)).resize((1080,427))
im.paste(crop('/home/claude/work/f_old.png'),(0,290)); im.paste(crop('/home/claude/work/f_new.png'),(0,862))
f1=font(66 if len(B["title"])<=22 else 54); f2=font(36,b'Bold'); f3=font(30)
d.text((W//2,80),B["title"],font=f1,fill='white',anchor='mm')
d.text((W//2,150),B["subtitle"],font=f2,fill=(245,185,66),anchor='mm')
def pill(t,x,y,bg,fg):
    w=d.textlength(t,font=f3)+40; d.rounded_rectangle((x,y,x+w,y+54),12,fill=bg); d.text((x+20,y+28),t,font=f3,fill=fg,anchor='lm')
d.line((0,745,W,745),fill=(255,255,255),width=4)
pill(B["before"],30,220,(255,90,78),'white'); pill(B["after"],30,790,(25,195,166),(4,32,27))
if B.get('credit'): d.text((W-24,H-22),B['credit'],font=font(22,b'SemiBold'),fill=(190,198,215),anchor='rs')
im.save('/home/claude/work/final/blog_image.jpg',quality=90)
print('blog image ok')
