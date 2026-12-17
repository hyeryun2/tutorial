import sys, numpy as np
from PIL import Image, ImageOps, ImageDraw
from ultralytics import YOLO
m = YOLO('yolo/yolov8x-seg.pt')
for n in sys.argv[1:]:
    im = ImageOps.exif_transpose(Image.open(f'photos/{n}.jpg')).convert('RGB')
    r = m.predict(np.array(im)[:, :, ::-1], classes=[0], conf=0.12, imgsz=1600, retina_masks=True, verbose=False)[0]
    k = 0 if r.masks is None else len(r.masks)
    masks = r.masks.data.cpu().numpy() > 0.5 if k else np.zeros((0,) + im.size[::-1], bool)
    boxes = r.boxes.xyxy.cpu().numpy() if k else np.zeros((0, 4))
    np.savez_compressed(f'yolo/m_{n}.npz', masks=masks, boxes=boxes)
    # preview with ids
    pv = im.copy(); d = ImageDraw.Draw(pv)
    for i, (x1, y1, x2, y2) in enumerate(boxes):
        d.rectangle((x1, y1, x2, y2), outline=(255, 0, 0), width=max(3, im.width // 300))
        d.text((x1 + 6, y1 + 4), str(i), fill=(255, 255, 0), font_size=max(24, im.width // 25))
    pv.thumbnail((480, 640)); pv.save(f'yolo/pv_{n}.jpg')
    print(n, k, [int(mk.sum() / mk.size * 1000) for mk in masks])
