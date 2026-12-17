import numpy as np, sys
from PIL import Image, ImageFilter, ImageDraw
b=Image.open(sys.argv[1]); W,H=b.size
me=np.load('yolo/others_me.npy'); bx=np.load('yolo/others_boxes.npy')
M=Image.new('L',(W,H),0); d=ImageDraw.Draw(M)
for x1,y1,x2,y2 in bx:
    p=0.12*(x2-x1)+6; d.rounded_rectangle((x1-p,y1-p,x2+p,y2+p),12,fill=255)
B=Image.new('L',(W,H),0); ImageDraw.Draw(B).rectangle((0,1380,W,1500),fill=255)
ImageDraw.Draw(B).rectangle((610,1540,672,1670),fill=255)
B=B.filter(ImageFilter.GaussianBlur(22))
M=Image.fromarray(np.maximum(np.array(M.filter(ImageFilter.GaussianBlur(8))),np.array(B)))
mm=Image.fromarray((me*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
M=Image.fromarray(np.clip(np.array(M).astype(int)-np.array(mm).astype(int),0,255).astype('uint8'))
out=Image.composite(b.filter(ImageFilter.GaussianBlur(16)),b,M); out.save(sys.argv[2])
