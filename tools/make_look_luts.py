#!/usr/bin/env python3
"""Generate the first-attempt colour-grading LUTs for docs/asset-roadmap/10-look-setups.md.

Writes 32x32x32 lookup cubes as 1024x32 PNG strips (32 horizontal slices, slice = blue,
x = red, y = green) into assets/looks/, imported by Godot as Texture3D for
Environment.adjustment_color_correction. Grades are defined in OKLab so that saturation
and split-toning stay perceptual. Pure Python + Pillow; deterministic.
"""
import math, os, sys
from PIL import Image

N = 32
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'looks')

def srgb_to_linear(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def linear_to_srgb(c):
    c = min(max(c, 0.0), 1.0)
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
def cbrt(x): return math.copysign(abs(x) ** (1 / 3), x)

def rgb_to_oklab(r, g, b):
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = cbrt(l), cbrt(m), cbrt(s)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)

def oklab_to_rgb(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

def smoothstep(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)

def grade(L, a, b, p):
    """p: contrast (S-curve strength), lift (black lift), chroma(C)->multiplier, shadow/high tints (da, db)."""
    C = math.hypot(a, b)
    # Luminance: black lift then S-curve around mid grey.
    L = p['lift'] + L * (1 - p['lift'])
    L = L + p['contrast'] * (smoothstep(0, 1, L) - L) * 2.0
    # Chroma: selective multiplier (protects strong hues when the setup asks for it).
    mult = p['chroma'](C)
    a, b = a * mult, b * mult
    # Split toning: shadows and highlights get a small OKLab offset.
    ws = 1 - smoothstep(0.25, 0.55, L)
    wh = smoothstep(0.55, 0.85, L)
    a += p['shadow'][0] * ws + p['high'][0] * wh
    b += p['shadow'][1] * ws + p['high'][1] * wh
    return L, a, b

def ramp(lo, hi, c0, c1):
    """Chroma multiplier: lo below c0, hi above c1, smooth between (protects strong hues)."""
    return lambda C: lo + (hi - lo) * smoothstep(c0, c1, C)

SETUPS = {
    # 1. Control: readable, sunny, slightly crisp. Captain-of-Industry-adjacent.
    'clean':      dict(contrast=0.06, lift=0.00, chroma=ramp(1.04, 1.06, 0.02, 0.10), shadow=(0.0, 0.0),    high=(0.0, 0.0)),
    # 2. Nature reclaiming: cool green-teal shadows, amber highlights, gentle midtone desaturation.
    'overgrown':  dict(contrast=0.05, lift=0.02, chroma=ramp(0.88, 1.00, 0.04, 0.12), shadow=(-0.020, -0.006), high=(0.012, 0.030)),
    # 3. Dust and bone: selective desaturation (low-chroma greys/browns collapse, strong hues survive), faded blacks, warm highlights.
    'bleached':   dict(contrast=0.12, lift=0.03, chroma=ramp(0.50, 1.00, 0.03, 0.13), shadow=(0.004, -0.004), high=(0.008, 0.018)),
    # 4. Hearth: cool blue shadows against warm highlights; chroma nearly untouched so paint and fire stay honest.
    'hearth':     dict(contrast=0.05, lift=0.00, chroma=ramp(0.96, 1.00, 0.04, 0.12), shadow=(-0.006, -0.030), high=(0.010, 0.026)),
    # Identity for pipeline verification.
    'identity':   dict(contrast=0.00, lift=0.00, chroma=lambda C: 1.0, shadow=(0.0, 0.0), high=(0.0, 0.0)),
}

def build(name, p):
    img = Image.new('RGB', (N * N, N))
    px = img.load()
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                r, g, b = ri / (N - 1), gi / (N - 1), bi / (N - 1)
                L, a, bb = rgb_to_oklab(srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b))
                if name != 'identity': L, a, bb = grade(L, a, bb, p)
                rr, gg, b2 = oklab_to_rgb(L, a, bb)
                px[bi * N + ri, gi] = tuple(int(round(linear_to_srgb(v) * 255)) for v in (rr, gg, b2))
    path = os.path.join(OUT, f'lut_{name}.png')
    img.save(path, optimize=True)
    return path

IMPORT = """[remap]

importer="3d_texture"
type="CompressedTexture3D"

[deps]

source_file="res://assets/looks/lut_{name}.png"

[params]

compress/mode=0
compress/high_quality=false
compress/hdr_compression=1
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
slices/horizontal=32
slices/vertical=1
"""

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, p in SETUPS.items():
        path = build(name, p)
        imp = path + '.import'
        if not os.path.exists(imp):
            open(imp, 'w').write(IMPORT.format(name=name))
        print('wrote', os.path.relpath(path), os.path.getsize(path), 'bytes')
