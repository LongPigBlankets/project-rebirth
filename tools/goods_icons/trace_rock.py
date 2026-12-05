"""trace_rock.py [tone cuts as JSON] <out.json> [grow px] [icon] [hull or hull=N]: splits a 2D rock icon into its rocks (by the ink between
them) and each rock into flat tone regions and inner ink lines, as outlines in the icon's pixels, for `rb_rock`.
Used for Ferrochrome (RB_FERROCHROME_TRACE in parts/metal_pieces.py) and Silicon's rock."""
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage
SRC = sys.argv[4] if len(sys.argv) > 4 else '/Users/crisu/Documents/ChatGPT/Project Rebirth/Assets/Icons/WPA Drafts/ferrochrome.png'
im = np.array(Image.open(SRC).convert('RGBA')).astype(float)
rgb, a = im[..., :3], im[..., 3] > 128
luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
ink = a & (luma < 48)
inside = a & ~ink
inside = ndimage.binary_opening(inside, iterations=1)
lab, n = ndimage.label(inside); sizes = ndimage.sum(inside, lab, range(1, n + 1))
order = np.argsort(-sizes); keep = [int(i) + 1 for i in order if sizes[i] > 1500]
print('rocks', [int(sizes[k - 1]) for k in keep], file=sys.stderr)

def loops(mask):
    m = np.pad(mask, 1); H, W = m.shape; nxt = {}
    for y in range(H - 1):
        for x in range(W - 1):
            pass
    # directed edges with the inside on the left, between pixel corners
    ys, xs = np.nonzero(m)
    for y, x in zip(ys, xs):
        if not m[y - 1, x]: nxt[(x + 1, y)] = (x, y)          # top edge, going left
        if not m[y + 1, x]: nxt[(x, y + 1)] = (x + 1, y + 1)  # bottom, going right
        if not m[y, x - 1]: nxt[(x, y)] = (x, y + 1)          # left, going down
        if not m[y, x + 1]: nxt[(x + 1, y + 1)] = (x + 1, y)  # right, going up
    out = []
    while nxt:
        s = next(iter(nxt)); loop = [s]; p = nxt.pop(s)
        while p != s and p in nxt:
            loop.append(p); p = nxt.pop(p)
        out.append([(x - 1, y - 1) for x, y in loop])
    return out

def dp(pts, eps):
    pts = np.array(pts, float)
    def rec(a, b):
        if b <= a + 1: return [a]
        p, q = pts[a], pts[b]; d = q - p; L = np.hypot(*d) or 1e-9
        dist = np.abs(d[0] * (pts[a + 1:b, 1] - p[1]) - d[1] * (pts[a + 1:b, 0] - p[0])) / L; i = int(np.argmax(dist)) + a + 1
        return rec(a, i) + rec(i, b) if dist.max() > eps else [a]
    k = len(pts) // 2; idx = rec(0, k) + rec(k, len(pts) - 1) + [len(pts) - 1]
    return [tuple(round(v, 1) for v in pts[i]) for i in idx[:-1]]

def outline(mask, eps):
    ls = loops(mask)
    if not ls: return None
    L = max(ls, key=len)
    return dp(L, eps) if len(L) > 8 else None

smooth = ndimage.median_filter(luma, size=13)
cuts = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [92, 138, 190]
GROW = int(sys.argv[3]) if len(sys.argv) > 3 else 7
HULL = len(sys.argv) > 5 and sys.argv[5].startswith('hull')      # keep only one rock (the biggest, or 'hull=N' for the Nth biggest), filled where the others hid it
PICK = int(sys.argv[5].split('=')[1]) if HULL and '=' in sys.argv[5] else 0
names = ['shade', 'mid', 'lit', 'bright'] if len(cuts) == 3 else ['deep', 'shade', 'mid', 'lit', 'bright']
rocks = []
for k in (keep[PICK:PICK + 1] if HULL else keep):
    body = lab == k
    others = np.isin(lab, [j for j in keep if j != k])
    grown = ndimage.binary_fill_holes(ndimage.binary_dilation(body, iterations=GROW, mask=a & ~others) | body)       # reach into the ink round it, not into the other rocks
    if HULL:                                      # the other pieces are left out: fill where they hid it, out to its own convex outline
        from scipy.spatial import Delaunay, ConvexHull
        yy, xx = np.nonzero(grown); pts = np.c_[xx, yy]; hull = Delaunay(pts[ConvexHull(pts).vertices])
        gy, gx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; inside_hull = (hull.find_simplex(np.c_[gx.ravel(), gy.ravel()]) >= 0).reshape(a.shape)
        grown = grown | (inside_hull & a)
    ring = outline(grown, 1.6)
    near = ndimage.distance_transform_edt(~body, return_distances=False, return_indices=True)
    cls = np.digitize(smooth, cuts)[near[0], near[1]]              # 0 shade .. 3 bright; in the ink band, the tone of the nearest rock pixel
    faces = [('mid', ring)]
    mid_c = names.index('mid')
    for c in list(range(mid_c - 1, -1, -1)) + list(range(mid_c + 1, len(names))):      # darker ones nested in each other, then lighter ones
        reg = grown & (cls <= c) if c < mid_c else grown & (cls >= c)
        reg = ndimage.binary_opening(reg, iterations=1)
        rl, rn = ndimage.label(reg)
        for j in range(1, rn + 1):
            r = rl == j
            if r.sum() < 150: continue
            o = outline(ndimage.binary_dilation(r, iterations=1) & grown if c else r, 2.6)      # the darkest tone is not grown, as when Ferrochrome was traced
            if o and len(o) >= 3: faces.append((names[c], o))
    inner = ink & ndimage.binary_fill_holes(body) & ~ndimage.binary_dilation(~ndimage.binary_fill_holes(body), iterations=3)      # ink lines inside the rock, not its outline
    il, iN = ndimage.label(inner)
    for j in range(1, iN + 1):
        r = il == j
        if r.sum() < 25: continue
        o = outline(r, 1.0)
        if o and len(o) >= 3: faces.append(('line', o))
    ys, xs = np.nonzero(body)
    means = {nm: tuple(int(v) for v in rgb[body & (cls == c)].mean(0)) for c, nm in enumerate(names) if (body & (cls == c)).sum() > 20}
    rocks.append({'outline': ring, 'faces': faces, 'box': (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), 'means': means})
json.dump(rocks, open(sys.argv[2] if len(sys.argv) > 2 else '/dev/stdout', 'w'))
for r in rocks: print(r['box'], len(r['outline']), len(r['faces']), r['means'], file=sys.stderr)
