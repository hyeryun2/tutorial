import sys
from PIL import Image, ImageOps, ImageDraw, ImageFilter, ImageEnhance, ImageFont
S='/tmp/claude-0/s/301121844829/scratchpad'
W,H=1080,1920; RED=(232,32,42); WHITE=(255,255,255)
def font(w,s): return ImageFont.truetype(f'{S}/fonts/Pretendard-{w}.otf', s)
im=ImageOps.exif_transpose(Image.open(f'{S}/photos/5466.jpg')).convert('RGB')
iw,ih=im.size; cw=int(ih*W/H); x0=int((iw-cw)*0.25)
im=im.crop((x0,0,x0+cw,ih)).resize((W,H),Image.LANCZOS)
im=ImageEnhance.Color(im).enhance(1.12); im=ImageEnhance.Contrast(im).enhance(1.06)
fr=im.convert('RGBA')
# soft dark gradient behind title
g=Image.new('L',(1,H))
for y in range(H):
    v = 150*max(0,1-abs(y-560)/520)
    g.putpixel((0,y),int(v))
fr.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[g.resize((W,H))]))
def text_c(lay, y, segs, f, stroke=3, sh=True):
    tw=sum(f.getlength(s) for s,_ in segs); x=(W-tw)/2
    d=ImageDraw.Draw(lay)
    if sh:
        s_l=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(s_l); xx=x
        for s,_ in segs:
            ds.text((xx+3,y+6),s,font=f,fill=(0,0,0,190),stroke_width=stroke+2,stroke_fill=(0,0,0,190)); xx+=f.getlength(s)
        lay.alpha_composite(s_l.filter(ImageFilter.GaussianBlur(6)))
    for s,red in segs:
        d.text((x,y),s,font=f,fill=RED if red else WHITE,stroke_width=stroke,stroke_fill=(10,10,10,235)); x+=f.getlength(s)
lay=Image.new('RGBA',(W,H),(0,0,0,0))
# pill
pf=font('Bold',36); t='SOLO TRIP  ·  DISNEYLAND PARIS'; tw=pf.getlength(t)
pw,ph=int(tw+120),70; px=(W-pw)//2; py=330
d=ImageDraw.Draw(lay)
d.rounded_rectangle((px,py,px+pw,py+ph),ph//2,fill=(255,255,255,235))
d.ellipse((px+34,py+ph//2-9,px+52,py+ph//2+9),fill=RED)
d.text((px+70,py+14),t,font=pf,fill=(20,20,20))
text_c(lay,440,[('혼자',True),(' 간',False)],font('Black',150),stroke=4)
text_c(lay,620,[('파리 디즈니랜드',False)],font('Black',130),stroke=4)
text_c(lay,800,[('Disneyland Paris, ',False),('alone',True)],font('Bold',64),stroke=3)
fr.alpha_composite(lay)
fr.convert('RGB').save(sys.argv[1],quality=95)
