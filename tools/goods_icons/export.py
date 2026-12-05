"""2D export for Rebirth goods icons: Rebirth's fading two-level stipple, then the kit's
two-weight ink, at the standard's canvas, margin, ink colour and line weights. Worked at
several times the final size and reduced once at the end (see RB_SUPERSAMPLE).

    python3 tools/goods_icons/export.py <out_dir>/<good>_raw.png <out.png> [--outer 4.5 --inner 2.5] [--size 512]
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / 'kit')]
import rebirth_standard as RB
import icon_export, standard_lines


def stipple(rgba, lit, pitch, dot_r, strength, labels=None, config=None):
    """Dots that fade in. `lit` is 0.5 + 0.5 * cos(angle to the light) per pixel. Each level
    owns a staggered lattice; a dot's radius is read at its own centre and grows from zero at
    the level's start to `dot_r` over the level's range, so dots appear small and swell as the
    surface turns away. The second level's lattice sits between the first's dots and doubles the
    density in deep shade. Ink dots on light materials, pale dots on dark ones."""
    h, w = lit.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    region = np.zeros((h, w), bool)
    for group in config['groups']:
        region |= np.isin(labels, group['labels'])
    region &= rgba[..., 3] >= 200
    graded = lit                                          # what the first two levels read
    if 'unlit_below' in config:
        # None of their dots may be centred in an unlit face, or they spill over its edge. Nor in the
        # few blended pixels between an unlit face and one with no dots, which would count as shade.
        dark = lit < config['unlit_below']
        blended = ndimage.binary_dilation(dark, iterations=4) & (ndimage.maximum_filter(lit, size=11) > 0.95)
        graded = np.where(dark | blended, 1.0, lit)
    lattices = [((0.0, 0.0), (pitch / 2, pitch / 2)), ((pitch / 2, 0.0), (0.0, pitch / 2))]
    cover = np.zeros((h, w), np.float32)
    for (start, span), offsets in zip(config['levels'], lattices):
        for ox, oy in offsets:
            cx = np.round((xx - ox) / pitch) * pitch + ox; cy = np.round((yy - oy) / pitch) * pitch + oy
            ix = np.clip(cx, 0, w - 1).astype(int); iy = np.clip(cy, 0, h - 1).astype(int)
            radius = dot_r * np.clip((start - graded[iy, ix]) / span, 0.0, 1.0)
            radius[~region[iy, ix]] = 0.0
            dot = np.clip(radius - np.hypot(xx - cx, yy - cy) + 0.5, 0.0, 1.0)
            dot[radius < 0.6] = 0.0                       # below about a pixel the dot is gone
            cover = np.maximum(cover, dot)
    cover[~region] = 0.0
    solid = np.zeros_like(cover)
    if 'unlit_below' in config:                           # the third level, for goods that ask for it
        U = RB.RB_STIPPLE_UNLIT; unlit = region & (lit < config['unlit_below']); cover[unlit] = 0.0
        r3 = dot_r * U['dot_radius_fraction'] / RB.RB_STIPPLE['dot_radius_fraction']
        inside = ndimage.distance_transform_edt(unlit); room = r3 + U['edge_gap_px'] * w / RB.RB_CANVAS
        for offsets in lattices:
            for ox, oy in offsets:
                cx = np.round((xx - ox) / pitch) * pitch + ox; cy = np.round((yy - oy) / pitch) * pitch + oy
                ix = np.clip(cx, 0, w - 1).astype(int); iy = np.clip(cy, 0, h - 1).astype(int)
                radius = np.where(inside[iy, ix] >= room, r3, 0.0)
                solid = np.maximum(solid, np.where(radius > 0, np.clip(radius - np.hypot(xx - cx, yy - cy) + 0.5, 0.0, 1.0), 0.0))
    base = rgba[..., :3].astype(np.float32); d = RB.RB_STIPPLE_ON_DARK
    dark = (0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]) < config.get('dark_below', d['below_luma'])
    colour = np.where(dark[..., None], np.array(d['rgb'], np.float32), np.array(icon_export.INK, np.float32))
    amount = (cover * np.where(dark, d['strength'], strength))[..., None]
    out = rgba.copy()
    shaded = base * (1 - amount) + colour * amount
    if solid.any():
        deep = (solid * RB.RB_STIPPLE_UNLIT['strength'])[..., None]
        shaded = shaded * (1 - deep) + np.array(icon_export.INK, np.float32) * deep
    out[..., :3] = np.clip(shaded, 0, 255).astype(np.uint8)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('out')
    ap.add_argument('--size', type=int, default=RB.RB_CANVAS)
    ap.add_argument('--outer', type=float, default=None, help='outer line, px on the 512 canvas')
    ap.add_argument('--inner', type=float, default=None, help='interior line, px on the 512 canvas')
    a = ap.parse_args()
    outline = json.loads(Path(a.raw[:-4] + '_outline.json').read_text())
    for key, value in (('outer', a.outer), ('inner', a.inner)):
        if value is not None:
            outline['standard_weights'][key] = value * 800.0 / RB.RB_CANVAS
    icon_export.INK = tuple(outline.get('ink_rgb', RB.RB_INK_RGB))
    # Stipple and ink at RB_SUPERSAMPLE times the final size, then one reduction in
    # premultiplied alpha, so the mask-drawn lines come out smooth and edges carry no fringe.
    big = str(Path(a.out).with_name(Path(a.out).stem + '_super.png'))
    standard_lines.standard_export(a.raw, big, a.size * RB.RB_SUPERSAMPLE, RB.RB_MARGIN, 1.0, outline, stipple, icon_export.vibrance)
    from PIL import Image
    Image.open(big).convert('RGBa').resize((a.size, a.size), Image.Resampling.LANCZOS).convert('RGBA').save(a.out)
    solid = np.array(Image.open(a.out).convert('RGBA'))[..., 3] > 128; ys, xs = np.where(solid); n = solid.shape[0]
    gaps = [float(q) * RB.RB_FILL['shown_at'] / n for q in (xs.min(), ys.min(), n - 1 - xs.max(), n - 1 - ys.max())]
    big_at, big_gap = RB.RB_FILL.get('also', (RB.RB_FILL['shown_at'], RB.RB_FILL['max_gap'])); worst = max(gaps)
    fits = worst <= RB.RB_FILL['max_gap'] and worst * big_at / RB.RB_FILL['shown_at'] <= big_gap
    print('gaps at %d px (left, top, right, bottom):' % RB.RB_FILL['shown_at'], [round(g, 2) for g in gaps], 'ok' if fits else 'TOO SMALL: more than %.0f px at %d, or %.0f px at %d' % (RB.RB_FILL['max_gap'], RB.RB_FILL['shown_at'], big_gap, big_at))
    print('exported', a.out, {k: round(v * RB.RB_CANVAS / 800.0, 2) for k, v in outline['standard_weights'].items()})
