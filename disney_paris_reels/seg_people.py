import sys, numpy as np
from PIL import Image
from ultralytics import YOLO
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
m = YOLO('yolov8x-seg.pt')
r = m.predict(np.array(im)[:, :, ::-1], classes=[0], conf=0.12, imgsz=1920, retina_masks=True, verbose=False)[0]
H, W = im.size[1], im.size[0]
masks = r.masks.data.cpu().numpy() if r.masks is not None else np.zeros((0, H, W))
boxes = r.boxes.xyxy.cpu().numpy()
areas = [mk.sum() for mk in masks]
me = int(np.argmax(areas))
print(len(masks), 'people; me =', me, boxes[me])
np.save(out, np.stack([masks[i] for i in range(len(masks)) if i != me]).any(0) if len(masks) > 1 else np.zeros((H, W), bool))
np.save(out.replace('.npy', '_me.npy'), masks[me] > 0.5)
np.save(out.replace('.npy','_boxes.npy'), np.array([boxes[i] for i in range(len(boxes)) if i != me]))
