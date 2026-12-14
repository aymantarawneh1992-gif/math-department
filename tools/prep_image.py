"""Prepare an evidence photo: resize (max 1400px), blur faces, strip metadata, JPEG q72.
usage: python3 prep_image.py in.jpg out.jpg"""
import sys, cv2
img = cv2.imread(sys.argv[1])
h, w = img.shape[:2]; s = min(1.0, 1400 / max(h, w))
if s < 1: img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
found = 0
for name in ('haarcascade_frontalface_default.xml', 'haarcascade_profileface.xml'):
    cc = cv2.CascadeClassifier(cv2.data.haarcascades + name)
    for (x, y, fw, fh) in cc.detectMultiScale(g, 1.1, 5, minSize=(30, 30)):
        pad = int(fw * .25); x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(img.shape[1], x + fw + pad), min(img.shape[0], y + fh + pad)
        roi = img[y0:y1, x0:x1]; k = max(31, (fw // 2) * 2 + 1)
        img[y0:y1, x0:x1] = cv2.GaussianBlur(roi, (k, k), 30); found += 1
cv2.imwrite(sys.argv[2], img, [cv2.IMWRITE_JPEG_QUALITY, 72])
print('faces blurred:', found)
