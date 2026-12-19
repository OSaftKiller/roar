"""Recolor pixels in provinces.png whose color is not in definition.csv.

1.21 turns every undefined color into a titleless 'ghost' province
("has no associated title ... Game will probably crash"). Each stray pixel
gets the most common defined color among its 8 neighbours (repeated until
none are left).
"""
import sys
from collections import Counter
import numpy as np
from PIL import Image

png = sys.argv[1] if len(sys.argv) > 1 else 'map_data/provinces.png'
img = Image.open(png)
mode = img.mode
im = np.array(img.convert('RGB'))
flat = (im[:, :, 0].astype(np.int64) << 16) | (im[:, :, 1].astype(np.int64) << 8) | im[:, :, 2]
defs = set()
for l in open('map_data/definition.csv', encoding='utf-8-sig', errors='replace'):
    p = l.split(';')
    if len(p) > 4 and p[0].isdigit():
        defs.add((int(p[1]) << 16) | (int(p[2]) << 8) | int(p[3]))
H, W = flat.shape
bad = ~np.isin(flat, np.array(sorted(defs)))
total = int(bad.sum())
while bad.any():
    changed = 0
    for y, x in zip(*np.nonzero(bad)):
        c = Counter()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = y + dy, (x + dx) % W
                if (dy or dx) and 0 <= yy < H and not bad[yy, xx]:
                    c[int(flat[yy, xx])] += 1
        if c:
            flat[y, x] = c.most_common(1)[0][0]
            bad[y, x] = False
            changed += 1
    if not changed:
        break
out = np.stack([(flat >> 16) & 255, (flat >> 8) & 255, flat & 255], axis=2).astype(np.uint8)
Image.fromarray(out, 'RGB').save(png, optimize=False)
print('recolored', total, 'pixels; left', int(bad.sum()), '; original mode', mode)
