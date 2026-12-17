import sys
from PIL import Image, ImageOps, ImageDraw, ImageFilter, ImageEnhance, ImageFont
S='/tmp/claude-0/s/301121844829/scratchpad'
W,H=1080,1920; RED=(186,48,51); CREAM=(250,243,227)
def font(w,s): return ImageFont.truetype(f'{S}/fonts/Pretendard-{w}.otf', s)
n, fx = sys.argv[2], float(sys.argv[3])
im=ImageOps.exif_transpose(Image.open(f'{S}/photos/{n}.jpg')).convert('RGB')
iw,ih=im.size
if iw/ih > W/H:
    cw=int(ih*W/H); x0=int((iw-cw)*fx); im=im.crop((x0,0,x0+cw,ih))
im=im.resize((W,H),Image.LANCZOS)
if len(sys.argv) > 4: im=Image.open(sys.argv[4]).convert('RGB')  # pre-cropped, bystanders blurred
im=ImageEnhance.Color(im).enhance(1.1); im=ImageEnhance.Contrast(im).enhance(1.05)
fr=im.convert('RGBA')
# subtle left-top shade so cream text reads on bright sky
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
d.ellipse((-420,300,700,1150),fill=120)
fr.alpha_composite(Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[sh.filter(ImageFilter.GaussianBlur(160))]))
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
X=80
d.rectangle((X,500,X+63,508),fill=RED)
f=font('Medium',24); x=X
for c in 'TRAVEL_RIAN':
    d.text((x,528),c,font=f,fill=CREAM); x+=f.getlength(c)+8
ft=font('Bold',76); y=590
for line in ['혼자 떠난','파리','디즈니랜드']:
    d.text((X,y),line,font=ft,fill=CREAM); y+=92
fe=font('Regular',34); y+=38
for line in ['Disneyland Paris,','all by myself']:
    d.text((X,y),line,font=fe,fill=CREAM); y+=44
shadow=Image.new('RGBA',(W,H),(0,0,0,0)); shadow.paste((0,0,0,110),mask=lay.split()[3])
fr.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
fr.alpha_composite(lay)
fr.convert('RGB').save(sys.argv[1],quality=95)
