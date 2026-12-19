"""Write data/present_provinces.txt: province IDs from map_data/definition.csv that have pixels in provinces.png."""
import os
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

col = {}
for line in open(os.path.join(ROOT, 'map_data', 'definition.csv'), encoding='utf-8-sig', errors='replace'):
    p = line.strip().split(';')
    if len(p) > 3 and p[0].isdigit():
        col[(int(p[1]) << 16) | (int(p[2]) << 8) | int(p[3])] = int(p[0])
im = np.asarray(Image.open(os.path.join(ROOT, 'map_data', 'provinces.png')).convert('RGB')).astype(np.int32)
keys = np.unique((im[..., 0] << 16) | (im[..., 1] << 8) | im[..., 2])
present = sorted({col[int(k)] for k in keys if int(k) in col})
os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
open(os.path.join(HERE, 'data', 'present_provinces.txt'), 'w').write(' '.join(map(str, present)))
print(f'defined {len(col)}, with pixels {len(present)}, without pixels {len(col) - len(present)}, map {im.shape[1]}x{im.shape[0]}')
