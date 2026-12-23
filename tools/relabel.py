"""Rewrite the number + name label in the bottom-left of a desktop wallpaper.

usage: relabel.py SRC DST NUMBER NAME [--hue DEGREES]
Erases the old label (smooth background fit), optionally hue-shifts the art,
and draws the new label in SF Pro Bold as 26.5% white, matching the
original wallpapers. Built for the 3456x2234 wallpapers in wallpapers/.
Needs: pip install numpy opencv-python pillow
"""
import argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/SFNS.ttf"  # SF Pro, Bold instance
ALPHA = 0.265
NUM_SIZE, WORD_SIZE = 927, 309
LEFT, BASELINE, GAP = 178, 2113, 119
# x0, y0, x1, y1: the number, then the word row (kept low so the app art above is untouched)
BOXES = [(100, 1380, 1250, 2220), (650, 1870, 2900, 2220)]

def erase(img):
    for box in BOXES:
        _erase_box(img, box)
    return img

def _erase_box(img, box):
    x0, y0, x1, y1 = box
    reg = img[y0:y1, x0:x1].astype(np.float64)
    blur = cv2.GaussianBlur(reg.astype(np.uint8), (0, 0), 60).astype(np.float64)
    text = ((reg - blur).sum(2) > 25).astype(np.uint8)
    text = cv2.dilate(text, np.ones((25, 25), np.uint8))
    h, w = text.shape
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = xx / w, yy / h
    terms = [X**i * Y**j for i in range(5) for j in range(5 - i)]
    A = np.stack([t.ravel() for t in terms], 1)
    keep = text.ravel() == 0
    fill = np.empty_like(reg)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A[keep][::7], reg[..., c].ravel()[keep][::7], rcond=None)
        fill[..., c] = (A @ coef).reshape(h, w)
    soft = cv2.GaussianBlur(text.astype(np.float64), (0, 0), 6)[..., None]
    soft = np.clip(soft * 1.5, 0, 1)
    out = reg * (1 - soft) + fill * soft
    img[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)

def hue_shift(img, deg):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[..., 0] = ((hsv[..., 0].astype(int) + int(round(deg / 2))) % 180).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def _ink(text, font):
    """Render text alone; return its mask cropped to the ink and the ink rows above the baseline."""
    m = Image.new("L", (int(font.size * len(text) * 1.2) + 200, int(font.size * 1.6)), 0)
    base = int(font.size * 1.2)
    ImageDraw.Draw(m).text((100, base), text, font=font, fill=255, anchor="ls")
    a = np.asarray(m)
    ys, xs = np.nonzero(a)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], base - ys.min()

NUM_TRACKING = -60  # px between digits: the originals set numbers tighter than SF's default

def _ink_tracked(text, font, tracking):
    """Like _ink, but places each character by its own ink with fixed spacing."""
    parts = [_ink(ch, font) for ch in text]
    above = max(p[1] for p in parts)
    below = max(p[0].shape[0] - p[1] for p in parts)
    gap = int(font.size * 0.08) + tracking
    w = sum(p[0].shape[1] for p in parts) + gap * (len(parts) - 1)
    out = np.zeros((above + below, w), np.uint8)
    x = 0
    for a, ab in parts:
        t = above - ab
        out[t:t + a.shape[0], x:x + a.shape[1]] = np.maximum(out[t:t + a.shape[0], x:x + a.shape[1]], a)
        x += a.shape[1] + gap
    return out, above

def draw(img, number, name):
    fn = ImageFont.truetype(FONT, NUM_SIZE); fn.set_variation_by_name("Bold")
    fw = ImageFont.truetype(FONT, WORD_SIZE); fw.set_variation_by_name("Bold")
    mask = np.zeros(img.shape[:2], np.float64)
    x = LEFT
    for i, (text, font) in enumerate(((number, fn), (name, fw))):
        # above = rows from ink top to baseline
        a, above = _ink_tracked(text, font, NUM_TRACKING) if i == 0 else _ink(text, font)
        top = BASELINE - above
        h, w = a.shape
        mask[top:top + h, x:x + w] = np.maximum(mask[top:top + h, x:x + w], a)
        x += w + GAP
    al = mask[..., None] / 255 * ALPHA
    out = img.astype(np.float64) * (1 - al) + 255 * al
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("src"); p.add_argument("dst"); p.add_argument("number"); p.add_argument("name")
    p.add_argument("--hue", type=float, default=0)
    a = p.parse_args()
    img = cv2.imread(a.src)
    img = erase(img)
    if a.hue:
        img = hue_shift(img, a.hue)
    cv2.imwrite(a.dst, draw(img, a.number, a.name))
