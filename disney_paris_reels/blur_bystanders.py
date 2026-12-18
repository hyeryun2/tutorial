import numpy as np, os, shutil
from PIL import Image, ImageOps, ImageFilter, ImageDraw
KEEP = {  # detection ids that are the traveller herself, characters, or her own hand
 '5466':[0,3,9], '5444':[5], 'u1':[3,4], 'u5':[0,1,2,3], 'u4':[0,5], 'u2':[1,12], '5424':[1], '5358':[],
 '5368':[3], '5379':[], 'u9':[2,6,8], 'u8':[4,5,6], '5506':[3,5,6,7,8], '5493':[3],
}
EXTRA = {'u9': [(300, 440, 408, 760), (0, 640, 270, 810)]}  # missed bystanders, pixel boxes
os.makedirs('photos_bi', exist_ok=True)
for f in os.listdir('photos'):
    if not os.path.exists('photos_bi/' + f): shutil.copy('photos/' + f, 'photos_bi/' + f)
for n, keep in KEEP.items():
    im = ImageOps.exif_transpose(Image.open(f'photos/{n}.jpg')).convert('RGB'); W, H = im.size
    z = np.load(f'yolo/m_{n}.npz'); masks, boxes = z['masks'], z['boxes']
    M = Image.new('L', (W, H), 0); d = ImageDraw.Draw(M)
    others = np.zeros((H, W), bool)
    for i, (mk, (x1, y1, x2, y2)) in enumerate(zip(masks, boxes)):
        if i in keep: continue
        p = 0.15 * (x2 - x1) + W * 0.004
        d.rounded_rectangle((x1 - p, y1 - p, x2 + p, y2 + p), int(W * 0.01), fill=255)
    M = M.filter(ImageFilter.GaussianBlur(W * 0.006))
    km = np.zeros((H, W), bool)
    for i in keep: km |= masks[i]
    K = Image.fromarray((km * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    M = Image.fromarray(np.clip(np.array(M, int) - np.array(K, int), 0, 255).astype('uint8'))
    if n in EXTRA:
        E = Image.new('L', (W, H), 0); de = ImageDraw.Draw(E)
        for b in EXTRA[n]: de.rounded_rectangle(b, int(W * 0.02), fill=255)
        M = Image.fromarray(np.maximum(np.array(M), np.array(E.filter(ImageFilter.GaussianBlur(W * 0.008)))))
    out = Image.composite(im.filter(ImageFilter.GaussianBlur(W * 0.012)), im, M)
    out.save(f'photos_bi/{n}.jpg', quality=95)
    pv = out.copy(); pv.thumbnail((480, 640)); pv.save(f'yolo/bv_{n}.jpg')
    print(n, 'done')
