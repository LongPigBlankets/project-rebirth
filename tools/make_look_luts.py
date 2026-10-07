#!/usr/bin/env python3
"""Generate the colour-grading LUTs for docs/asset-roadmap/10-look-setups.md.

Writes 32x32x32 lookup cubes as 1024x32 PNG strips (32 horizontal slices, slice = blue,
x = red, y = green) into assets/looks/, imported by Godot as Texture3D for
Environment.adjustment_color_correction. Grades are defined in OKLab so that saturation
and split-toning stay perceptual. Pure Python + Pillow; deterministic.

Day grades: black lift, S-curve, chroma multiplier that depends on the pixel's own chroma
(protects strong hues), split-tone offsets for shadows and highlights.
Night grade (moonlight): hue-aware. Warm, lit pixels (fire, lamps, fire-lit brick) keep their
chroma and get warm highlights; everything else loses chroma (more so when dark) and shifts
blue in shadows, mids and highlights. Dusk cubes are OKLab blends between a day cube and the
night cube so the game can step through them at sunset without a visible pop.
"""
import math, os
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

def ramp(lo, hi, c0, c1):
    """Chroma multiplier: lo below c0, hi above c1, smooth between (protects strong hues)."""
    return lambda C: lo + (hi - lo) * smoothstep(c0, c1, C)

def grade_day(L, a, b, p):
    C = math.hypot(a, b)
    L = p['lift'] + L * (1 - p['lift'])
    L = L + p['contrast'] * (smoothstep(0, 1, L) - L) * 2.0
    mult = p['chroma'](C)
    a, b = a * mult, b * mult
    ws = 1 - smoothstep(0.25, 0.55, L)
    wh = smoothstep(0.55, 0.85, L)
    a += p['shadow'][0] * ws + p['high'][0] * wh
    b += p['shadow'][1] * ws + p['high'][1] * wh
    # Optionally turn yellow-greens a few degrees toward green (a sunlit meadow otherwise
    # reads as straw under a warm sun).
    turn = p.get('green_turn', 0.0)
    if turn:
        C = math.hypot(a, b)
        h = math.degrees(math.atan2(b, a)) % 360
        w = smoothstep(85, 105, h) * (1 - smoothstep(135, 155, h)) * smoothstep(0.02, 0.05, C)
        r = math.radians(turn * w)
        a, b = a * math.cos(r) - b * math.sin(r), a * math.sin(r) + b * math.cos(r)
    return L, a, b

def warm_weight(L, a, b):
    """1 for lit warm hues (red through yellow: fire, lamps, fire-lit brick and timber), 0 otherwise."""
    C = math.hypot(a, b)
    if C < 0.02: return 0.0
    h = math.degrees(math.atan2(b, a)) % 360
    hue = smoothstep(5, 25, h) * (1 - smoothstep(95, 115, h))
    return hue * smoothstep(p_night_lit[0], p_night_lit[1], L)

p_night_lit = (0.35, 0.65)  # lightness range over which a warm pixel counts as lit

def grade_night(L, a, b, p):
    w = warm_weight(L, a, b)
    L = L + p['contrast'] * (smoothstep(0, 1, L) - L) * 2.0
    # Purkinje-like loss of colour: cool pixels lose chroma, more so when dark; lit warm pixels keep it.
    cool = p['cool_chroma'] * (0.8 + 0.2 * smoothstep(0.2, 0.6, L))
    mult = cool * (1 - w) + p['warm_chroma'] * w
    a, b = a * mult, b * mult
    ws = 1 - smoothstep(0.25, 0.55, L)
    wh = smoothstep(0.55, 0.85, L)
    wm = max(0.0, 1 - ws - wh)
    ha = p['cool_high'][0] * (1 - w) + p['warm_high'][0] * w
    hb = p['cool_high'][1] * (1 - w) + p['warm_high'][1] * w
    a += p['cool_shadow'][0] * ws + p['cool_mid'][0] * wm + ha * wh
    b += p['cool_shadow'][1] * ws + p['cool_mid'][1] * wm + hb * wh
    return L, a, b

DAY = {
    # 1. Control: readable, sunny, slightly crisp. Captain-of-Industry-adjacent.
    'clean':     dict(contrast=0.06, lift=0.00, chroma=ramp(1.04, 1.06, 0.02, 0.10), shadow=(0.0, 0.0),       high=(0.0, 0.0)),
    # 2. Nature reclaiming: cool green-teal shadows, amber highlights, gentle midtone desaturation.
    'overgrown': dict(contrast=0.05, lift=0.02, chroma=ramp(0.88, 1.00, 0.04, 0.12), shadow=(-0.020, -0.006), high=(0.012, 0.030)),
    # 3. Dust and bone: selective desaturation, faded blacks, warm highlights.
    'bleached':  dict(contrast=0.12, lift=0.03, chroma=ramp(0.50, 1.00, 0.03, 0.13), shadow=(0.004, -0.004),  high=(0.008, 0.018)),
    # 4. Hearth: cool blue shadows against warm highlights; chroma nearly untouched.
    'hearth':    dict(contrast=0.05, lift=0.00, chroma=ramp(0.96, 1.00, 0.04, 0.12), shadow=(-0.006, -0.030), high=(0.010, 0.026)),
    # 6. Second pass, owner feedback: overgrown and hearth combined for the day.
    'reclaimed': dict(contrast=0.05, lift=0.01, chroma=ramp(0.92, 1.00, 0.04, 0.12), shadow=(-0.013, -0.018), high=(0.011, 0.028)),
    # 7. Pristine (photorealism pass): a photographic curve. Shadows stay olive: pushed
    # blue, the sky's blue fill on green grass read teal and stones in shade lavender (a
    # CG tell). Sunlit highlights warm; muted greys stay muted while flowers and water keep
    # their hue; yellow-greens turn 5 degrees toward green.
    'pristine':  dict(contrast=0.16, lift=0.00, chroma=ramp(0.97, 1.06, 0.03, 0.12), shadow=(0.0, 0.006), high=(0.004, 0.010), green_turn=5.0),
}
NIGHT = {
    # Second pass: darker, bluer moonlight; fires and lit warm surfaces stay warm and saturated.
    'moonlight': dict(contrast=0.06, cool_chroma=0.60, warm_chroma=1.08, cool_shadow=(-0.006, -0.040), cool_mid=(-0.004, -0.020), cool_high=(-0.004, -0.014), warm_high=(0.012, 0.030)),
}
DUSK = [(day, 'moonlight', t) for day in ('overgrown', 'reclaimed', 'pristine') for t in (0.25, 0.50, 0.75)]

def cube(fn):
    img = Image.new('RGB', (N * N, N)); px = img.load()
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                lab = rgb_to_oklab(srgb_to_linear(ri / (N - 1)), srgb_to_linear(gi / (N - 1)), srgb_to_linear(bi / (N - 1)))
                rr, gg, b2 = oklab_to_rgb(*fn(*lab))
                px[bi * N + ri, gi] = tuple(int(round(linear_to_srgb(v) * 255)) for v in (rr, gg, b2))
    return img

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

def save(name, img):
    path = os.path.join(OUT, f'lut_{name}.png')
    img.save(path, optimize=True)
    if not os.path.exists(path + '.import'): open(path + '.import', 'w').write(IMPORT.format(name=name))
    print('wrote', os.path.relpath(path), os.path.getsize(path), 'bytes')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    save('identity', cube(lambda L, a, b: (L, a, b)))
    for name, p in DAY.items(): save(name, cube(lambda L, a, b, p=p: grade_day(L, a, b, p)))
    for name, p in NIGHT.items(): save(name, cube(lambda L, a, b, p=p: grade_night(L, a, b, p)))
    for day, night, t in DUSK:
        def blend(L, a, b, d=DAY[day], n=NIGHT[night], t=t):
            x, y = grade_day(L, a, b, d), grade_night(L, a, b, n)
            return tuple(x[i] * (1 - t) + y[i] * t for i in range(3))
        save(f'dusk_{day}_{int(t * 100)}', cube(blend))
