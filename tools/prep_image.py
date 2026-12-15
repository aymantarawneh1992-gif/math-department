"""Prepare an evidence photo: resize (max 1400px), blur every face (YuNet detector,
run at 1x and 2x so small faces at the back of a class are caught), strip metadata, JPEG q72.
usage: python3 prep_image.py in.jpg out.jpg"""
import sys, os, cv2
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cascades', 'yunet.onnx')
img = cv2.imread(sys.argv[1])
h, w = img.shape[:2]; s = min(1.0, 1400 / max(h, w))
if s < 1: img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
H, W = img.shape[:2]; boxes = []
for sc in (1.0, 2.0, 3.0):
    im = cv2.resize(img, (int(W * sc), int(H * sc)), interpolation=cv2.INTER_CUBIC) if sc != 1 else img
    if max(im.shape[:2]) > 4000: continue
    d = cv2.FaceDetectorYN.create(M, '', (im.shape[1], im.shape[0]), 0.45, 0.3, 5000)
    _, f = d.detect(im)
    if f is not None:
        for r in f: boxes.append([v / sc for v in r[:4]])
for x, y, fw, fh in boxes:
    pad = .45; x0, y0 = int(max(0, x - fw * pad)), int(max(0, y - fh * pad)); x1, y1 = int(min(W, x + fw * (1 + pad))), int(min(H, y + fh * (1 + pad)))
    if x1 - x0 < 2 or y1 - y0 < 2: continue
    roi = img[y0:y1, x0:x1]; sm = cv2.resize(roi, (max(1, (x1 - x0) // 10), max(1, (y1 - y0) // 10)), interpolation=cv2.INTER_AREA)
    img[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(sm, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST), (0, 0), 6)
cv2.imwrite(sys.argv[2], img, [cv2.IMWRITE_JPEG_QUALITY, 72])
print('faces blurred:', len(boxes))
