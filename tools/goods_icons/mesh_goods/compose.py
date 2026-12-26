"""The 2D half of a goods icon made of generated meshes (see build_scene.py).

Two steps, both run by make.py:

    python3 compose.py maps <good.json> <work_dir>
    python3 compose.py icon <good.json> <work_dir> <out.png>

`maps` writes <piece>_control.png for the .blend's live materials. `icon` draws the icon from the
passes: each piece is painted per pixel from its own material map and toned by its own normals,
and the pieces are stacked back to front in the order the spec lists them. Then come the
standard's fading dots and its two ink weights. It writes <out.png> (512 px) and
<out>_super.png (2048 px), and checks the stacking order against what the 3D camera sees.

The spec (<good>.json):
  pieces        back to front: name, mesh, view (yaw, elevation, roll the mesh is seen from),
                bbox (its place on the reference, px), classes (material index per reference px),
                and optionally
    self_lines  false: no ink inside the piece
    min_tone    the lightest tone the piece may take
    edge        {line, class, above, below_min, rim}: inks a fold between two faces. line is a
                smooth curve, left to right; that class takes tone `above` over it and
                `below_min` or darker under it; rim {class, polygon} carries a border material
                down to the line
    marks       {map, class, colours, dots}: flat painted marks over that class, in place of
                tones, and of dots unless `dots` is true. The map is at 4x, an index into
                colours, 255 for none. Instead of a map, `areas` names the colours in order
                and `shapes` draws them: [area, points] pairs, each over the last, in
                reference px (no points: the whole piece; a third entry, "smooth": a curve
                through them)
    solid       {outline, peak, depth} or {outline, ground}: in place of mesh, bbox and classes,
                a rock or a ground patch built from its outline (build_scene.py); one class
    cubes       {items, panels, cuts, cracks}: interlocked cubes, joined, with boxes cut out of
                them and flat reflections and fracture lines on their faces
                (build_scene.py); one tone per face and ink on every edge
    crystals    {items, streak}: crystals, shards and rocks from numbers (crystals.py), each face
                with its own palette class; a class may have a fifth tone, for fine lines.
                plain: classes that take no dots. settle: true shades the pixels where two classes
                meet like those just inside their own class
    planes      {map, classes, rim, unlit_snap}: the mesh is split into crystals and flat faces by
                a map made from a trace (facet_map.py), with each face's palette class. Every
                face takes one tone from the way the mesh turns there, and ink runs only between
                crystals. steps [cosines, tones]: finer
                tones between the palette's four. rim {width, faces, smallest}: a highlight along the edge nearest the
                light, on the largest lit faces, except classes listed in `skip` and face numbers (from 0) in `not_on`; with `inside`, never
                along a crystal's outline. plain: classes that
                take no dots. ridges [{points,
                tone}]: bold ridges drawn on lit faces, in thousandths of the bbox's width;
                with `face`, a reflection on that face only, left out if it is not lit
                A face is unlit when that share of it is
    reduce      {faces, planar_deg}: draw the mesh as a few flat planes (build_scene.py)
  palette       four tones per class, lightest first; tone_steps: cosine to the light where the
                first three begin
  depth         optional shading over the flat paint: {soft, soft_px, ledge, ledge_px, contact,
                contact_px, relief_steps,
                relief_min_px, relief_thin_px, amplify, shade, unlit,
                no_ledge} (depth_factor and deepen). A piece's `relief`
                (bake_relief.py; with `relief_local`, less each painted area's
                own middle value) is a map at 4x of how far a surface turns to the light: (value + 0.5) x 255
  trace_light   true: find where no direct light arrives (turned away, or blocked by any piece).
                Those parts take the third level of dots and no reflections; cubes take their
                darkest tone there and painted pieces darken by depth's `unlit`
                A piece's own `unlit` map (bake_relief.py) is used instead where it has one
  unlit_clean, unlit_snap, unlit_fill   tidy the traced map (tidy_unlit)
  unlit_whole_dots   true: keep dots whole and shrink them toward the edge of the unlit part
                (rounded goods), instead of cutting them along it (flat faces)
  dots_on_dark  {rgb, strength, unlit, on_itself}: the dots on dark paint, in place of the
                standard's pale ones: the ore's accent colour, or black if it has only white or
                grey. With `unlit` they also replace the navy dots where no light arrives.
                `on_itself`: the dots on paint too like `rgb` for them to show.
                `keep_in`: true cuts dots off where dark paint meets light. `by_paint`
                [[paint, dots], ...]: other dots on dark paint close to a given colour
  dots          {class: {rgb, strength, unlit_rgb, unlit}}: a class's own dots on all its tones
                (an accent colour), and where no light arrives
  extra_tones   colours after the four, for panels and cracks only (tone 4 and up)
  *_px          lengths on the 512 px canvas
"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import splprep, splev

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import rebirth_standard as RB

LIGHT = np.array(RB.RB_LIGHT_CAM); LIGHT = LIGHT / np.linalg.norm(LIGHT)
INK, CANVAS, MARGIN, K = RB.RB_INK_RGB, RB.RB_CANVAS, RB.RB_MARGIN, RB.RB_SUPERSAMPLE


def disc(radius):
    r = int(np.ceil(radius)); y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= radius * radius


def deepen(paint, factor, clean, amplify, shade=None):
    """Darken or lighten paint by a factor. Colours are strengthened by `amplify`, and shadows a
    little more, so they go deeper and not greyer. Cream (`clean`) takes a quarter of the change.
    `shade` tints shadows by channel, for a colour that darkens to the wrong hue (yellow to olive)."""
    factor = np.where(clean, 1 + (factor - 1) * 0.25, factor)[..., None]
    grey = (np.einsum('...c,c->...', paint, np.array([0.299, 0.587, 0.114], np.float32)))[..., None]
    strength = np.where(clean[..., None], 1.0, amplify + 0.6 * np.maximum(0.0, 1 - factor))
    out = (grey + (paint - grey) * strength) * factor
    if shade is not None:
        out = out * (1 - np.maximum(0.0, 1 - factor) * (1 - np.array(shade, np.float32)))
    return np.clip(out, 0, 255).astype(np.float32)


def depth_factor(d, alpha, cos, clean, host, relief, joined, areas=None):
    """How much to darken or lighten each pixel of a piece; every step is a fixed rule.
    soft [lighter, darker]: toward the light and away from it, over each piece (or cube face).
    ledge_px: a crisp shadow just below and right of each cream shape, except on `joined` areas
    (`no_ledge`), which carry on from the cream.
    relief: flat steps where a relief map turns toward the light or away from it. Given `areas`, it
    is compared with each painted area's own middle value, and a step must be at least
    `relief_thin_px` wide inside its area: a map a pixel or two out leaves slivers along the paint."""
    h, w = alpha.shape; f = np.ones((h, w), np.float32); up, down = d['soft']
    yy, xx = np.mgrid[0:h, 0:w]
    if host is not None:
        along = xx * 0.67 + yy * 0.74                         # down and to the right, away from the light
        for k in np.unique(host[alpha]):
            sel = alpha & (host == k); lo, hi = along[sel].min(), along[sel].max()
            turn = 1 - 2 * (along[sel] - lo) / max(hi - lo, 1); f[sel] += np.where(turn > 0, up, down) * turn
    else:
        wide = ndi.gaussian_filter(np.where(alpha, cos, 0.0), d['soft_px'] * K) / np.maximum(ndi.gaussian_filter(alpha.astype(np.float32), d['soft_px'] * K), 1e-3)
        lo, mid, hi = np.percentile(wide[alpha], [2, 50, 98])
        turn = np.clip(np.where(wide > mid, (wide - mid) / max(hi - mid, 1e-3), (wide - mid) / max(mid - lo, 1e-3)), -1, 1)
        f += np.where(turn > 0, up, down) * turn
    if relief is not None:
        r = ndi.gaussian_filter(relief, 0.8 * K)
        if areas is not None:
            kinds = np.unique(areas[alpha])
            for m in kinds:
                sel = alpha & (areas == m); r = np.where(areas == m, r - np.median(r[sel]), r)
        for edge, amount in d['relief_steps']:
            step = ((r < edge) if edge < 0 else (r > edge)) & alpha
            if areas is not None:
                wide = np.zeros_like(step); radius = d['relief_thin_px'] * K / 2
                for m in kinds:
                    part = step & (areas == m)
                    core = ndi.distance_transform_edt(part) > radius
                    if core.any():
                        wide |= part & (ndi.distance_transform_edt(~core) <= radius)
                step = wide
            lab, count = ndi.label(step)
            if count:                                         # leave out patches too small to read as a surface
                area = ndi.sum(lab > 0, lab, range(1, count + 1))
                f[np.isin(lab, 1 + np.nonzero(area >= d['relief_min_px'] * K * K)[0])] *= amount
    if d.get('ledge_px') and clean.any():
        n = int(round(d['ledge_px'] * K)); below = np.zeros_like(clean)
        for k in range(1, n + 1):
            below |= np.roll(clean, (k, k // 2), (0, 1))
        f[below & ~clean & ~joined] *= d['ledge']
    return f


def tidy_unlit(unlit, alpha, marks, areas, clean, snap, fill=None):
    """Make a traced unlit map readable. clean {blur_px, thin_px, min_px}: smooth it, then drop
    parts too narrow or too small to read (bumps on a generated surface), then what is too narrow
    inside its own painted area (slivers along the paint). snap: a painted face is
    one flat plane, so each is all unlit or not at all, by the share of it that is (0..1). fill:
    a painted face with at least this share unlit is unlit all over; the others are left as traced."""
    m = unlit & alpha
    if clean:
        near = np.maximum(ndi.gaussian_filter(alpha.astype(np.float32), clean['blur_px'] * K), 1e-3)
        m = (ndi.gaussian_filter(m.astype(np.float32), clean['blur_px'] * K) / near > 0.5) & alpha
        for keep in (True, False):                            # the dark parts, then holes in them
            part = m if keep else alpha & ~m
            core = ndi.distance_transform_edt(part) > clean['thin_px'] * K / 2
            part = part & (ndi.distance_transform_edt(~core) <= clean['thin_px'] * K / 2) if core.any() else np.zeros_like(part)
            lab, count = ndi.label(part)
            if count:
                area = ndi.sum(part, lab, range(1, count + 1)); part = np.isin(lab, 1 + np.nonzero(area >= clean['min_px'] * K * K)[0])
            m = part if keep else alpha & ~part
        wide = np.zeros_like(m)
        for k in np.unique(areas[alpha]):
            part = m & (areas == k); core = ndi.distance_transform_edt(part) > clean['thin_px'] * K / 2
            if core.any():
                wide |= part & (ndi.distance_transform_edt(~core) <= clean['thin_px'] * K / 2)
        m = wide
    if snap or fill:
        out = np.zeros_like(m) if snap else m.copy()
        for k in np.unique(marks[alpha]):
            lab, count = ndi.label(alpha & (marks == k))
            if count:
                share = ndi.mean(m, lab, range(1, count + 1)); out |= np.isin(lab, 1 + np.nonzero(np.atleast_1d(share) >= (snap or fill))[0])
        m = out
    return m


def stipple(rgb, lit, region, pitch, dot_r, under=None, unlit=None, unlit_r=0.0, whole=False, on_dark=None, own=None, kinds=None):
    """The standard's dots: two staggered lattices whose dots grow as a surface turns away.
    on_dark {rgb, strength, unlit, on_itself}: other dots for dark paint. `unlit` is their strength at the
    third level (without it, that level stays navy); `on_itself` is the colour on paint too like `rgb`;
    `keep_in` cuts dots where dark paint meets light, so none spills over in the other colour;
    `by_paint` [[paint, dots], ...] gives dark paint close to a colour its own dots.
    own {class: {rgb, strength, unlit_rgb, unlit}}: a class's own dots, whatever its tone, by `kinds`."""
    d = {**RB.RB_STIPPLE_ON_DARK, **(on_dark or {})}; under = rgb if under is None else under       # dot colour follows the flat paint, not its shadows
    dark = (0.299 * under[..., 0] + 0.587 * under[..., 1] + 0.114 * under[..., 2]) < d['below_luma']
    h, w = lit.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lattices = [((0.0, 0.0), (pitch / 2, pitch / 2)), ((pitch / 2, 0.0), (0.0, pitch / 2))]
    cover = np.zeros((h, w), np.float32)
    for (start, span), offsets in zip(RB.RB_STIPPLE['levels'], lattices):
        for ox, oy in offsets:
            cx = np.round((xx - ox) / pitch) * pitch + ox; cy = np.round((yy - oy) / pitch) * pitch + oy
            ix = np.clip(cx, 0, w - 1).astype(int); iy = np.clip(cy, 0, h - 1).astype(int)
            radius = dot_r * np.clip((start - lit[iy, ix]) / span, 0.0, 1.0)
            radius[~region[iy, ix]] = 0.0
            dot = np.clip(radius - np.hypot(xx - cx, yy - cy) + 0.5, 0.0, 1.0); dot[radius < 0.6] = 0.0
            if d.get('keep_in'):
                dot[dark != dark[iy, ix]] = 0.0
            cover = np.maximum(cover, dot)
    cover[~region] = 0.0
    if unlit is not None and unlit.any():                     # third level: every position, nearly touching, always ink
        solid = np.zeros((h, w), np.float32)
        # whole dots shrink toward the edge of the unlit part, so a rounded shadow has no steps
        fade = np.clip(ndi.distance_transform_edt(unlit) / (0.45 * pitch), 0.0, 1.0) if whole else np.ones((h, w))
        for offsets in lattices:
            for ox, oy in offsets:
                cx = np.round((xx - ox) / pitch) * pitch + ox; cy = np.round((yy - oy) / pitch) * pitch + oy
                ix = np.clip(cx, 0, w - 1).astype(int); iy = np.clip(cy, 0, h - 1).astype(int)
                solid = np.maximum(solid, np.where((unlit & region)[iy, ix], np.clip(unlit_r * fade[iy, ix] - np.hypot(xx - cx, yy - cy) + 0.5, 0.0, 1.0), 0.0))
        solid[~region if whole else ~(unlit & region)] = 0.0; cover[unlit | (solid > 0)] = 0.0
        ink, strength = np.array(INK, np.float32), RB.RB_STIPPLE_UNLIT['strength']
        if 'unlit' in d:
            ink = np.where(dark[..., None], np.array(d['rgb'], np.float32), ink); strength = np.where(dark, d['unlit'], strength)
        if own:
            ink = np.array(np.broadcast_to(ink, (h, w, 3))); strength = np.array(np.broadcast_to(strength, (h, w)), np.float32)
            for k, o in own.items():
                ink[kinds == int(k)] = o['unlit_rgb']; strength[kinds == int(k)] = o['unlit']
        amount = (solid * strength)[..., None]
        rgb = rgb * (1 - amount) + ink * amount
    colour = np.where(dark[..., None], np.array(d['rgb'], np.float32), np.array(INK, np.float32))
    if 'on_itself' in d:                                      # an accent's dots would not show on the accent
        alike = dark & (np.linalg.norm(under - np.array(d['rgb'], np.float32), axis=-1) < 60)
        colour = np.where(alike[..., None], np.array(d['on_itself'], np.float32), colour)
    for paint, dots in d.get('by_paint', []):
        close = dark & (np.linalg.norm(under - np.array(paint, np.float32), axis=-1) < 20)
        colour = np.where(close[..., None], np.array(dots, np.float32), colour)
    strength = np.where(dark, d['strength'], RB.RB_STIPPLE['strength'])
    for k, o in (own or {}).items():
        colour[kinds == int(k)] = o['rgb']; strength[kinds == int(k)] = o['strength']
    amount = (cover * strength)[..., None]
    return np.clip(rgb * (1 - amount) + colour * amount, 0, 255)


def closed_curve(points, steps=6):
    """A closed Catmull-Rom curve through the points; list a point twice for a sharp corner."""
    q = [np.array(v, float) for v in points]; n = len(q); out = []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        if np.allclose(b, c):
            continue
        for k in range(steps):
            s = k / steps
            v = 0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3)
            out.append((float(v[0]), float(v[1])))
    return out


class Piece:
    """One piece's material map and the rules that hold its tones, at the working size."""

    def __init__(self, spec, root, p):
        self.size = B = spec['reference_size'] * K; self.p = p
        cmap = np.asarray(Image.open(root / p['classes'])).astype(int) if 'classes' in p else np.zeros((spec['reference_size'],) * 2, int)
        # each class's coverage is enlarged smoothly and the strongest wins: no stair-steps
        best = None
        for c in sorted(int(k) for k in spec['palette']):
            cover = Image.fromarray((cmap == c).astype(np.float32)).resize((B, B), Image.BICUBIC)
            cover = ndi.gaussian_filter(np.asarray(cover), K * spec['class_smooth_px'])
            if best is None:
                best, self.klass = cover, np.full((B, B), c)
            else:
                self.klass = np.where(cover > best, c, self.klass); best = np.maximum(best, cover)
        self.low = np.full((B, B), p.get('min_tone', 0)); self.high = np.full((B, B), 3); self.line = np.zeros((B, B), bool)
        edge = p.get('edge')
        if edge:
            tck, _ = splprep(np.array(edge['line'], float).T, s=0, k=3)
            curve = [(float(x) * K, float(y) * K) for x, y in zip(*splev(np.linspace(0, 1, 600), tck))]
            im = Image.new('L', (B, B), 0); ImageDraw.Draw(im).line(curve, fill=255, width=2); self.line = np.asarray(im) > 0
            under = self.polygon([(0, B), (0, curve[0][1])] + curve + [(B, curve[-1][1]), (B, B)], 1)
            if edge.get('rim'):
                self.klass = np.where(self.polygon(edge['rim']['polygon']) & ~under, edge['rim']['class'], self.klass)
            fold = self.klass == edge['class']
            self.low = np.where(fold & under, np.maximum(self.low, edge['below_min']), np.where(fold, edge['above'], self.low))
            self.high = np.where(fold & ~under, edge['above'], self.high)
        self.marks = np.full((B, B), -1)
        if p.get('marks'):
            if 'shapes' in p['marks']:
                m = np.full((B, B), 255)
                for area, points, *smooth in p['marks']['shapes']:
                    if smooth:
                        points = closed_curve(points)
                    m[self.polygon(points) if points else slice(None)] = p['marks']['areas'].index(area)
            else:
                m = np.asarray(Image.open(root / p['marks']['map'])).astype(int)
            assert m.shape == (B, B), 'the marks map must be made at 4x the reference'
            self.marks = np.where((m != 255) & (self.klass == p['marks']['class']), m, -1)

    def polygon(self, points, scale=K):
        im = Image.new('L', (self.size, self.size), 0)
        ImageDraw.Draw(im).polygon([(x * scale, y * scale) for x, y in points], fill=255)
        return np.asarray(im) > 0


def planes_at(root, p, size):
    """A piece's crystal and face numbers at the working size (its map covers its bbox)."""
    m = np.asarray(Image.open(root / p['planes']['map'])).astype(int); x0, y0, x1, y1 = [v * K for v in (p['bbox'][0], p['bbox'][1], p['bbox'][2] + 1, p['bbox'][3] + 1)]
    yy, xx = np.mgrid[0:size, 0:size] + 0.5
    ix = np.clip((xx - x0) / (x1 - x0) * m.shape[1], 0, m.shape[1] - 1).astype(int); iy = np.clip((yy - y0) / (y1 - y0) * m.shape[0], 0, m.shape[0] - 1).astype(int)
    return m[iy, ix, 0] - 1, m[iy, ix, 1] + 256 * m[iy, ix, 2] - 1


def rims(face, alpha, cos, lit_enough, r, classes, border):
    """A sliver along the light side of the largest lit faces, narrowing along its length. With
    `inside`, only where the next face is on the same crystal: none runs along a crystal's outline."""
    owner = np.where(alpha, border, -1)
    out = np.zeros_like(alpha); ids = np.unique(face[alpha]); area = ndi.sum(alpha, face, ids); level = ndi.mean(cos, face, ids)
    chosen = [i for a, i, c in sorted(zip(-area, ids, level)) if c > lit_enough and -a > r['smallest'] * K * K and classes[i] not in r.get('skip', []) and i not in r.get('not_on', [])][:r['faces']]
    steps = int(np.ceil(r['width'] * K)); yy, xx = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]; across = xx * 0.74 - yy * 0.67
    for i in chosen:
        part = alpha & (face == i); reach = np.full(alpha.shape, steps + 1.0)      # how far the face goes on toward the light
        same = np.ones_like(alpha)
        for s in range(steps, 0, -1):
            shift = (round(s * 0.74), round(s * 0.67)); gone = part & ~np.roll(part, shift, (0, 1)); reach[gone] = s
            same[gone] = (np.roll(owner, shift, (0, 1)) == owner)[gone]
        lo, hi = np.percentile(across[part], [2, 98]); sliver = part & (reach <= steps * np.clip(1.0 - 0.75 * (across - lo) / max(hi - lo, 1), 0.2, 1.0))
        if r.get('inside'):
            sliver &= same; lab, count = ndi.label(sliver, structure=np.ones((3, 3)))
            if count:                                         # what is left at a corner is too short to be a highlight
                sliver = np.isin(lab, 1 + np.nonzero(ndi.sum(sliver, lab, range(1, count + 1)) >= 10 * K * K)[0])
        out |= sliver
    return out


def maps(spec, root, work):
    # palette rows: the classes, then each set of mark colours (pieces painted alike share theirs)
    starts, rows = {}, len(spec['palette'])
    for p in spec['pieces']:
        colours = p.get('marks', {}).get('colours', [])
        if colours and str(colours) not in starts:
            starts[str(colours)] = rows; rows += len(colours)
        assert rows <= 16, 'the control map holds 16 palette rows'
        q = Piece(spec, root, p)
        if 'planes' in p:
            q.klass = np.array(p['planes']['classes'])[np.clip(planes_at(root, p, q.size)[1], 0, None)]
        index = np.where(q.marks >= 0, starts.get(str(colours), 0) + q.marks, q.klass)
        # whole numbers in steps of 16, so the shader can round them back exactly
        Image.fromarray((np.stack([index, q.low, q.high], -1) * 16).astype(np.uint8)).save(work / f"{p['name']}_control.png")
        print('control map', p['name'])


def icon(spec, root, work, out):
    B = spec['reference_size'] * K
    depth = spec.get('depth'); under = np.zeros((B, B, 3), np.float32)
    rgb = np.zeros((B, B, 3), np.float32); lit = np.zeros((B, B), np.float32)
    kinds = np.full((B, B), -1); owner = np.full((B, B), -1); ink = np.zeros((B, B), bool); no_dots = np.zeros((B, B), bool)
    a, b, c = spec['tone_steps']
    traced = np.zeros((B, B), bool); shadow = np.zeros((B, B), bool)
    if spec.get('trace_light'):                               # traced at half size in 3D (build_scene.py)
        dark = np.load(work / 'unlit.npy')
        traced = ndi.gaussian_filter(np.asarray(Image.fromarray(dark).resize((B, B), Image.BILINEAR)), 0.5 * K) > 0.5
    for index, p in enumerate(spec['pieces']):
        q = Piece(spec, root, p)
        unlit = np.asarray(Image.open(root / p['unlit'])) > 127 if 'unlit' in p else traced
        nrm = np.load(work / f"{p['name']}_normal.npy"); dep = np.load(work / f"{p['name']}_depth.npy")[..., 0]
        solid = nrm[..., 3] > 0.5; n = nrm[..., :3] * 2 - 1
        # generated surfaces are slightly lumpy; averaged normals keep the tone steps clean
        sigma = spec['normal_blur_px'] * K; weight = np.maximum(ndi.gaussian_filter(solid.astype(np.float32), sigma), 1e-6)
        n = np.stack([ndi.gaussian_filter(n[..., ch] * solid, sigma) / weight for ch in range(3)], -1)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        alpha = ndi.gaussian_filter(solid.astype(np.float32), spec['edge_smooth_px'] * K) > 0.5
        if spec.get('unlit_clean') or spec.get('unlit_snap') or spec.get('unlit_fill'):
            unlit = tidy_unlit(unlit, alpha, q.marks, np.where(q.marks >= 0, 100 + q.marks, q.klass), spec.get('unlit_clean'), spec.get('unlit_snap'),
                               spec.get('unlit_fill'))
        if 'cream' in p.get('marks', {}).get('areas', []):    # a highlight is by definition lit
            unlit = unlit & (q.marks != p['marks']['areas'].index('cream'))
        cos = (n * LIGHT).sum(-1)
        tone = np.where(cos > a, 0, np.where(cos > b, 1, np.where(cos > c, 2, 3)))
        tone = np.minimum(np.maximum(tone, q.low), q.high)
        host = None; border = None
        if 'planes' in p:
            border, host = planes_at(root, p, B); ids = np.unique(host[alpha]); last = host.max() + 1; panel = np.full((B, B), -1)
            mean = np.zeros((last, 3)); share = np.zeros(last)
            for ch in range(3):
                mean[ids, ch] = ndi.mean(n[..., ch], np.where(alpha, host, -1), ids)
            mean /= np.maximum(np.linalg.norm(mean, axis=-1, keepdims=True), 1e-6); share[ids] = ndi.mean(unlit, np.where(alpha, host, -1), ids)
            safe = np.clip(host, 0, last - 1); cos = (mean * LIGHT).sum(-1)[safe]; unlit = (share >= p['planes']['unlit_snap'])[safe]
            q.klass = np.array(p['planes']['classes'])[safe]
            tone = np.where(unlit, 3, np.where(cos > a, 0, np.where(cos > b, 1, np.where(cos > c, 2, 3))))
            if 'rim' in p['planes']:
                panel[rims(host, alpha & ~unlit, cos, b, p['planes']['rim'], p['planes']['classes'], border)] = 0; tone = np.where(panel == 0, 0, tone)
            for ridge in p['planes'].get('ridges', []):
                scale = (p['bbox'][2] + 1 - p['bbox'][0]) / 1000
                on = q.polygon([(p['bbox'][0] + x * scale, p['bbox'][1] + y * scale) for x, y in ridge['points']]) & alpha & ~unlit & (panel < 0)
                if 'face' in ridge:                           # a reflection: on that face only, and only if it is lit
                    on &= (host == ridge['face']) & (cos > b)
                    print('reflection on face', ridge['face'], 'cosine to the light %.2f' % cos[host == ridge['face']].mean(), 'drawn' if on.any() else 'LEFT OUT')
                panel[on] = 0 if 'face' in ridge else ridge['tone'] + 8; tone = np.where(on, ridge['tone'], tone)      # 0: a clean reflection
        if 'cubes' in p or 'crystals' in p:
            faces = np.load(work / f"{p['name']}_faces.npy")
            host = np.rint(faces[..., 0] * (1024 if 'crystals' in p else 128)).astype(int); panel = np.rint(faces[..., 1] * 16).astype(int) - 1       # a tone, or a crack's tone + 8
            near = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)      # out to the smoothed edge
            host, panel, flat = host[near[0], near[1]], panel[near[0], near[1]], tone[near[0], near[1]]
            if 'crystals' in p:
                q.klass = np.rint(faces[..., 2] * 64).astype(int)[near[0], near[1]]
                if p['crystals'].get('settle'):               # a pixel between two classes mixes both faces' light: take it from just inside its own
                    for k in np.unique(q.klass[alpha]):
                        part = alpha & (q.klass == k); core = ndi.binary_erosion(part, iterations=2)
                        far, at = ndi.distance_transform_edt(~core, return_indices=True); mixed = part & ~core & (far <= 4); src = at[0][mixed], at[1][mixed]
                        cos[mixed], flat[mixed], unlit[mixed] = cos[src], flat[src], unlit[src]
            tone = np.where(panel >= 0, panel % 8, np.where(unlit, 3, flat))
            # out of the light there is nothing to reflect: streaks and bright crack edges go, cracks darken
            tone = np.where(unlit & ((panel == 0) | (panel == 8) | (panel == 9)), 3, np.where(unlit & (panel >= 10), 4, tone))
            panel = np.where(unlit & (panel == 0), -1, panel)
        paint = np.zeros((B, B, 3), np.float32)
        for k, ramp in spec['palette'].items():
            sel = alpha & (q.klass == int(k)); paint[sel] = np.array(ramp + spec.get('extra_tones', []), np.float32)[tone[sel]]
            if 'planes' in p and 'steps' in p['planes']:      # faces nearly alike still part: quarter tones
                between = np.round(np.interp(cos, *p['planes']['steps']) * 4) / 4; low = np.floor(between).astype(int); part = (between - low)[..., None]
                fine = sel & (panel < 0) & ~unlit; r = np.array(ramp, np.float32)
                paint[fine] = (r[low] * (1 - part) + r[np.minimum(low + 1, 3)] * part)[fine]
        marked = alpha & (q.marks >= 0)
        if marked.any():
            paint[marked] = np.array(p['marks']['colours'], np.float32)[q.marks[marked]]
        flat_paint = paint
        if depth:
            names = p.get('marks', {}).get('areas', [])
            clean = alpha & (q.marks == names.index('cream')) if 'cream' in names else np.zeros((B, B), bool)
            if host is not None:
                clean = alpha & (panel == 0)                  # bright reflections, not cracks or broken patches
            relief = np.asarray(Image.open(root / p['relief'])).astype(np.float32) / 255 - 0.5 if 'relief' in p else None
            joined = np.isin(q.marks, [names.index(n) for n in depth.get('no_ledge', []) if n in names])
            paint = deepen(paint, depth_factor(depth, alpha, cos, clean, host, relief, joined, q.marks if p.get('relief_local') else None),
                           clean, depth['amplify'], depth.get('shade'))
            if host is None:                                  # a cube already took its darkest tone
                paint[unlit & alpha] *= depth.get('unlit', 1.0)
            if (owner >= 0).any():                            # a contact shadow on whatever is already behind
                gap = ndi.distance_transform_edt(~alpha) / K
                shade = 1 - (1 - depth['contact']) * np.clip(1 - gap / depth['contact_px'], 0, 1)
                behind = (owner >= 0) & ~alpha; rgb[behind] *= shade[behind][:, None]
        own = np.zeros((B, B), bool)
        if p.get('self_lines', True):
            dd = np.where(solid, dep, 0.0)
            for ax in (0, 1):
                own |= np.abs(np.roll(dd, 1, ax) + np.roll(dd, -1, ax) - 2 * dd) > spec['depth_jump']
            own &= ndi.binary_erosion(solid, iterations=3)
        if host is not None:                                  # every cube edge, and wherever two cubes meet
            for ax in (0, 1):
                own |= (host if border is None else border) != np.roll(host if border is None else border, 1, ax)
        own = (own | q.line) & alpha
        kinds[alpha] = q.klass[alpha]; rgb[alpha] = paint[alpha]; under[alpha] = flat_paint[alpha]; shadow[alpha] = unlit[alpha]; lit[alpha] = 0.5 + 0.5 * cos[alpha]; owner[alpha] = index
        plain = marked & (not p.get('marks', {}).get('dots', False))
        if host is not None:
            plain = plain | np.isin(q.klass, p.get('planes', {}).get('plain', []) + p.get('crystals', {}).get('plain', []))
            plain = plain | (panel == 0) | (panel >= 8)       # reflections and cracks carry no dots; broken patches do
        no_dots[alpha] = plain[alpha]; ink[alpha] = own[alpha]

    union = owner >= 0
    # the order the spec lists must be the order the 3D camera sees
    seen = np.rint(np.load(work / 'visible.npy')[..., 0] * 16).astype(int) - 1
    inner = ndi.binary_erosion(union, iterations=8) & (seen >= 0); agree = float((seen == owner)[inner].mean())
    lab, count = ndi.label(ink, structure=np.ones((3, 3)))
    if count:
        sizes = ndi.sum(ink, lab, range(1, count + 1))
        ink = np.isin(lab, 1 + np.nonzero(sizes >= spec['min_line_px'] * B / CANVAS)[0])
    for ax in (0, 1):
        other = np.roll(owner, 1, ax); ink |= union & (other >= 0) & (other != owner)
    ys, xs = np.nonzero(union); long_side = max(xs.max() - xs.min(), ys.max() - ys.min()) + 1
    k = long_side / (CANVAS * (1 - 2 * MARGIN))
    clear = (spec['inner_px'] / 2 + RB.RB_STIPPLE_UNLIT['edge_gap_px']) * k
    edge_gap = shadow & (ndi.distance_transform_edt(~ink) < clear) if ink.any() else np.zeros_like(shadow)
    rgb = stipple(rgb, lit, union & ~no_dots & ~edge_gap, RB.RB_STIPPLE['pitch_fraction'] * long_side, RB.RB_STIPPLE['dot_radius_fraction'] * long_side, under,
                  shadow, RB.RB_STIPPLE_UNLIT['dot_radius_fraction'] * long_side, spec.get('unlit_whole_dots', False), spec.get('dots_on_dark'), spec.get('dots'), kinds)
    outer_w = spec['outer_px'] * k
    inked = ndi.binary_dilation(ink, structure=disc(spec['inner_px'] * k / 2)) & union
    inked |= ndi.binary_dilation(union, structure=disc(outer_w * 0.6)) & ~ndi.binary_erosion(union, structure=disc(outer_w * 0.4))
    img = np.zeros((B, B, 4), np.float32); img[union, :3] = rgb[union]; img[union, 3] = 255
    img[inked, :3] = INK; img[inked, 3] = 255
    ys, xs = np.nonzero(img[..., 3] > 0)
    crop = Image.fromarray(img[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8))
    big = CANVAS * K; s = big * (1 - 2 * MARGIN) / max(crop.size)
    crop = crop.convert('RGBa').resize((round(crop.width * s), round(crop.height * s)), Image.LANCZOS)
    canvas = Image.new('RGBa', (big, big), (0, 0, 0, 0)); canvas.paste(crop, ((big - crop.width) // 2, (big - crop.height) // 2))
    out = Path(out)
    canvas.convert('RGBA').save(out.with_name(out.stem + '_super.png'))
    canvas.resize((CANVAS, CANVAS), Image.LANCZOS).convert('RGBA').save(out)
    print('icon', out.name, 'stacking agrees with the 3D camera on %.2f%% of pixels' % (100 * agree))
    return agree


if __name__ == '__main__':
    step, spec_path, work = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    spec = json.loads(spec_path.read_text())
    if step == 'maps':
        maps(spec, spec_path.parent, work)
    else:
        agree = icon(spec, spec_path.parent, work, sys.argv[4])
        (work / 'agree.json').write_text(json.dumps({'stacking_agreement': round(agree, 5)}))
