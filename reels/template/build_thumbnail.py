import sys
sys.path.insert(0,'/tmp/claude-0/s/357732916455/scratchpad/build')
from PIL import Image, ImageOps, ImageDraw, ImageFont
I="/tmp/claude-0/s/357732916455/scratchpad/img"; OUT="/home/user/tutorial/reels"
W,H=1080,1920; FD="/usr/local/share/fonts/pretendard/"
F=lambda w,s: ImageFont.truetype(FD+f"Pretendard-{w}.otf",s)
WHITE=(255,249,240); CORAL=(232,139,125)
def cover(name,fx,fy,zoom=1.0):
    im=ImageOps.exif_transpose(Image.open(f"{I}/p{name}.jpg")).convert("RGB")
    sc=max(W/im.width,H/im.height)*zoom
    im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    x=round((im.width-W)*fx); y=round((im.height-H)*fy); return im.crop((x,y,x+W,y+H))
def shade_top(im,a=170,end=0.42):
    m=Image.new("L",(1,H))
    for y in range(H): m.putpixel((0,y),int(a*max(0,(H*end-y)/(H*end))**1.3))
    return Image.composite(Image.new("RGB",(W,H)),im,m.resize((W,H)))
def line(d,y,parts,f,stroke=3):
    x=(W-sum(d.textlength(t,font=f) for t,_ in parts))/2
    for t,c in parts:
        d.text((x+3,y+4),t,font=f,fill=(0,0,0,90))
        d.text((x,y),t,font=f,fill=c,stroke_width=stroke,stroke_fill=(0,0,0,160)); x+=d.textlength(t,font=f)
def make(name,fx,fy,zoom,out):
    im=shade_top(cover(name,fx,fy,zoom)); d=ImageDraw.Draw(im,"RGBA")
    f=F("Bold",104)
    line(d,330,[("하루 종일 놀아도",WHITE)],f)
    line(d,470,[("부족했던",CORAL),(" 다낭 리조트",WHITE)],f)
    f2=F("SemiBold",44); t="GRANDVRIO OCEAN RESORT DANANG"
    line(d,630,[(t,WHITE)],f2,stroke=2)
    im.save(f"{OUT}/{out}",quality=94)
    g=im.crop((0,240,W,1680)).resize((270,360)); return im.resize((270,480)),g
a=make("152543",0.5,0.5,1.0,"grandvrio_cover.jpg")
b=make("hammock1",0.42,0.5,1.0,"grandvrio_cover_hammock.jpg")
sh=Image.new("RGB",(270*4+30,480),"white")
sh.paste(a[0],(0,0)); sh.paste(a[1],(275,60)); sh.paste(b[0],(560,0)); sh.paste(b[1],(835,60))
sh.save("/tmp/claude-0/s/357732916455/scratchpad/work/thumbcmp.jpg")
