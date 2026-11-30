"""Trace a printed symbol out of an existing 2D icon so the 3D kit reuses the same mark.

    python3 trace_symbol.py <icon.png> <x0,y0,x1,y1 search box> <out.json> [--min-luma 170]

Writes a closed outline in units of the symbol's height (x centred, y up from its base).
"""
import sys, json, argparse
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def moore(mask):
    """Boundary of one 4-connected blob, as an ordered pixel loop (Moore neighbour tracing)."""
    m = np.pad(mask, 1); ys, xs = np.nonzero(m); start = (ys.min(), xs[ys == ys.min()].min())
    nb = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]
    cur, back, loop = start, 0, [start]
    for _ in range(mask.size * 4):
        for k in range(8):
            d = (back + 1 + k) % 8; p = (cur[0] + nb[d][0], cur[1] + nb[d][1])
            if m[p]:
                back = (d + 4) % 8; cur = p; break
        if cur == start: break
        loop.append(cur)
    return np.array([(x - 1, y - 1) for y, x in loop], float)

ap = argparse.ArgumentParser(); ap.add_argument('icon'); ap.add_argument('box'); ap.add_argument('out')
ap.add_argument('--min-luma', type=float, default=170); ap.add_argument('--points', type=int, default=160)
a = ap.parse_args()
x0, y0, x1, y1 = map(int, a.box.split(','))
img = np.asarray(Image.open(a.icon).convert('RGBA')).astype(float)
up = 4                                                    # trace at 4x so the loop is smooth
sub = Image.fromarray((img[y0:y1, x0:x1, :3].mean(-1)).astype(np.uint8)).resize(((x1 - x0) * up, (y1 - y0) * up), Image.BICUBIC)
mask = ndi.gaussian_filter(np.asarray(sub).astype(float), up * 0.8) > a.min_luma
lab, n = ndi.label(mask); mask = lab == 1 + int(np.argmax(ndi.sum(mask, lab, range(1, n + 1))))
loop = moore(mask) / up
# resample evenly, then smooth the closed loop
d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[loop, loop[:1]], axis=0), axis=1))]
t = np.linspace(0, d[-1], a.points, endpoint=False)
closed = np.r_[loop, loop[:1]]
pts = np.c_[np.interp(t, d, closed[:, 0]), np.interp(t, d, closed[:, 1])]
pts = ndi.gaussian_filter1d(pts, 1.0, axis=0, mode='wrap')
h = pts[:, 1].max() - pts[:, 1].min(); cx = (pts[:, 0].min() + pts[:, 0].max()) / 2; base = pts[:, 1].max()
out = [[round(float((x - cx) / h), 4), round(float((base - y) / h), 4)] for x, y in pts]
json.dump({'source': a.icon.split('/')[-1], 'box': [x0, y0, x1, y1], 'width_over_height': round(float((pts[:, 0].max() - pts[:, 0].min()) / h), 4),
           'height_px_at_source': round(float(h), 1), 'outline': out}, open(a.out, 'w'))
print('points', len(out), 'w/h', (pts[:, 0].max() - pts[:, 0].min()) / h, 'height px', h)
