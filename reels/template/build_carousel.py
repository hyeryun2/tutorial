from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/s/357732916455/scratchpad"; I=f"{S}/img"; OUT="/home/user/tutorial/reels/carousel"
W,H=1080,1350
FD="/usr/local/share/fonts/pretendard/"
def F(w,s): return ImageFont.truetype(FD+f"Pretendard-{w}.otf",s)
WHITE=(255,249,240); CORAL=(232,139,125); DARK=(0,0,0)
def cover(name,fx=0.5,fy=0.5,zoom=1.0):
    im=ImageOps.exif_transpose(Image.open(f"{I}/p{name}.jpg")).convert("RGB")
    sc=max(W/im.width,H/im.height)*zoom
    im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    x=round((im.width-W)*fx); y=round((im.height-H)*fy)
    return im.crop((x,y,x+W,y+H))
def shade(im,top=False,bottom=True,a=150):
    g=Image.new("L",(1,H))
    for y in range(H):
        v=0
        if bottom and y>H*0.55: v=max(v,int(a*((y-H*0.55)/(H*0.45))**1.4))
        if top and y<H*0.35: v=max(v,int(a*((H*0.35-y)/(H*0.35))**1.4))
        g.putpixel((0,y),v)
    m=g.resize((W,H)); return Image.composite(Image.new("RGB",(W,H),(0,0,0)),im,m)
def rich(d,cy,parts_lines,font,anchor_center=True,stroke=2,spacing=1.25):
    # parts_lines: list of lines, each a list of (text,color)
    lh=font.size*spacing; y=cy
    for parts in parts_lines:
        tw=sum(d.textlength(t,font=font) for t,_ in parts); x=(W-tw)/2
        for t,c in parts:
            d.text((x+2,y+3),t,font=font,fill=(0,0,0,90))
            d.text((x,y),t,font=font,fill=c,stroke_width=stroke,stroke_fill=(0,0,0,170))
            x+=d.textlength(t,font=font)
        y+=lh
    return y
def parse(s):  # "[word]" -> coral
    out=[]
    for line in s.split("\n"):
        parts=[];buf="";hi=False
        for ch in line:
            if ch in "[]":
                if buf: parts.append((buf,CORAL if hi else WHITE)); buf=""
                hi=(ch=="[")
            else: buf+=ch
        if buf: parts.append((buf,CORAL if hi else WHITE))
        out.append(parts)
    return out
def page(n,total,d):
    f=F("Regular",30); t=f"{n:02d} / {total:02d}"
    d.text((W-60-d.textlength(t,font=f),56),t,font=f,fill=WHITE,stroke_width=1,stroke_fill=(0,0,0,140))
slides=[
 ("152543",0.5,0.45,1.0,"cover"),
 ("152313",0.35,0.5,1.0,"야자수 둘러싼 [수영장]에서\n하루 종일 수영하고","Swimming all day in the palm-lined pool."),
 ("banana",0.45,0.5,1.0,"프라이빗 비치에서\n[바나나보트]도 타고","Riding a banana boat at the private beach."),
 ("hammock1",0.40,0.5,1.0,"하얀 모래사장 [해먹]에서\n낮잠도 자고","Napping in a hammock on the white sand."),
 ("aodaibeach",0.95,1.0,1.5,"아오자이 입고\n[인생사진]도 남기고","Taking our best photos in áo dài."),
 ("cabana",0.36,1.0,1.2,"야자수 그늘 아래\n[카바나]에서 쉬고","Resting in a cabana under the palms."),
 ("dolphin",0.55,0.5,1.0,"리조트 밖에\n[한 번도] 안 나갔는데","We never even left the resort."),
 ("mompalm",0.8,0.5,1.0,"하루가\n[너무 짧더라고요]","Yet the day flew by."),
 ("redbeach",0.88,0.9,1.0,"end"),
]
N=len(slides)
for i,s in enumerate(slides,1):
    name,fx,fy,z=s[:4]; im=cover(name,fx,fy,z)
    if s[4]=="cover":
        im=shade(im,top=True,bottom=True,a=170)
        d=ImageDraw.Draw(im,"RGBA")
        y=rich(d,150,parse("하루 종일 놀아도\n[부족했던] 다낭 리조트"),F("Bold",92),stroke=3)
        f2=F("SemiBold",40); t="GRANDVRIO OCEAN RESORT DANANG"
        d.text(((W-d.textlength(t,font=f2))/2,y+20),t,font=f2,fill=CORAL,stroke_width=2,stroke_fill=(0,0,0,150))
        f3=F("SemiBold",38); t="엄마 · 동생과 함께한 가족여행  →"
        d.text(((W-d.textlength(t,font=f3))/2,H-130),t,font=f3,fill=WHITE,stroke_width=2,stroke_fill=(0,0,0,150))
    elif s[4]=="end":
        im=im.filter(ImageFilter.GaussianBlur(3)); im=shade(im,top=True,bottom=True,a=190)
        im=Image.blend(im,Image.new("RGB",(W,H),(0,0,0)),0.25)
        d=ImageDraw.Draw(im,"RGBA")
        f=F("Bold",132); t="GRANDVRIO"; d.text(((W-d.textlength(t,font=f))/2,330),t,font=f,fill=WHITE,stroke_width=3,stroke_fill=(0,0,0,160))
        f=F("SemiBold",52); t="OCEAN RESORT DANANG"; d.text(((W-d.textlength(t,font=f))/2,490),t,font=f,fill=CORAL,stroke_width=2,stroke_fill=(0,0,0,150))
        y=rich(d,650,parse("다낭 가족여행을 준비하신다면\n여기는 [꼭 저장]해 두세요"),F("SemiBold",56),stroke=2)
        f=F("Regular",38); t="Save this for your next family trip to Da Nang."
        d.text(((W-d.textlength(t,font=f))/2,y+10),t,font=f,fill=WHITE,stroke_width=1,stroke_fill=(0,0,0,140))
        y=rich(d,1080,parse("좋아하는 세계가 넓어지는 순간"),F("SemiBold",44),stroke=2)
        f=F("Regular",36); t="Travel to find more to love."
        d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=WHITE,stroke_width=1,stroke_fill=(0,0,0,140))
    else:
        im=shade(im,bottom=True,a=165)
        d=ImageDraw.Draw(im,"RGBA")
        y=rich(d,1000,parse(s[4]),F("SemiBold",66),stroke=2)
        f=F("Regular",38); t=s[5]
        d.text(((W-d.textlength(t,font=f))/2,y+8),t,font=f,fill=WHITE,stroke_width=1,stroke_fill=(0,0,0,140))
    page(i,N,ImageDraw.Draw(im,"RGBA"))
    im.save(f"{OUT}/grandvrio_carousel_{i:02d}.jpg",quality=93)
# contact sheet
ims=[Image.open(f"{OUT}/grandvrio_carousel_{i:02d}.jpg").resize((270,338)) for i in range(1,N+1)]
sh=Image.new("RGB",(270*5,338*2),"white")
for k,m in enumerate(ims): sh.paste(m,((k%5)*270,(k//5)*338))
sh.save(f"{S}/work/carousel_sheet.jpg",quality=90)
print("ok",N)
