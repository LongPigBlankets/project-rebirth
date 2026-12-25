"""Five tileable finishes for machines made from salvaged parts: chipped factory paint, galvanised sheet, rust, leather and old
brickwork. The brick covers 5 m and has its own seed; name finishes after the folder to draw only those.

python3 tools/blender/salvage_textures.py assets/materials/salvage
The paint is near white: a model's vertex colour gives it its hue, and the chips stay dark. One tile covers 2.5 m, and
"down" in the picture is down on the machine, so stains run the right way.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

N = 1024
rng = np.random.default_rng(1972)
fy, fx = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.fftfreq(N)*N, indexing='ij')


def cloud(lo, hi, slope=1., sx=1., sy=1.):
    """Noise that repeats at the edges, holding only features between N/hi and N/lo pixels wide. Mean 0, spread 1."""
    f = np.hypot(fx*sx, fy*sy); keep = np.where((f >= lo) & (f <= hi), 1/np.maximum(f, 1)**slope, 0)
    a = np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N)))*keep).real; return (a-a.mean())/a.std()
def step(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def mix(a, b, t): return a*(1-t[..., None])+np.asarray(b)*t[..., None]
def flat(c): return np.ones((N, N, 3))*np.asarray(c)
def runs(mask, length):
    """What washes down from the marks in `mask`."""
    k = np.exp(-np.arange(N)/length); k /= k.sum()*.25; return np.clip(np.fft.ifft(np.fft.fft(mask, axis=0)*np.fft.fft(k)[:, None], axis=0).real, 0, 1)
def save(folder, name, colour, height, rough, strength, small=512):
    Image.fromarray((np.clip(colour, 0, 1)*255).astype(np.uint8)).save(folder/f'salvage_{name}_color.png', optimize=True)
    dx, dy = [(np.roll(height, -1, k)-np.roll(height, 1, k))*strength for k in (1, 0)]
    n = np.dstack([-dx, dy, np.ones_like(dx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).resize((small, small), Image.LANCZOS).save(folder/f'salvage_{name}_normal.png', optimize=True)
    g = (np.clip(rough, 0, 1)*255).astype(np.uint8); Image.fromarray(np.dstack([np.full_like(g, 255), g, np.full_like(g, 255)])).resize((small//2, small//2), Image.LANCZOS).save(folder/f'salvage_{name}_roughness.png', optimize=True)


def paint():
    where = cloud(2, 7); edge = cloud(9, 130, 1.35); chip = step(.8*edge+.95*where, 2.25, 2.42)
    scratch = step(cloud(20, 400, .7, .12, 1.)+.4*where, 3.0, 3.3)*.8+step(cloud(20, 400, .7, 1., .14), 3.2, 3.5)*.7
    bare = np.clip(chip+scratch, 0, 1); rim = np.clip(step(.8*edge+.95*where, 2.0, 2.2)-chip, 0, 1)
    c = flat((.90, .90, .89))*(1+.035*cloud(1, 6)+.018*cloud(60, 400, .4))[..., None]
    c = mix(c, (.70, .66, .60), .34*step(cloud(2, 14, 1.2), .2, 1.9)); c = mix(c, (.60, .40, .25), np.clip(runs(chip, 70), 0, .62)); c = mix(c, (.66, .50, .40), rim*.75)
    c = mix(c, flat((.27, .17, .12))*(1+.22*cloud(30, 300, .5))[..., None], bare); return c, 1-bare*.8+.015*cloud(40, 300, .5), .60+.30*bare+.05*cloud(4, 40), 3.
def zinc():
    p = rng.random((520, 2))*N; best = np.full((N, N), 1e9); cell = np.zeros((N, N)); yy, xx = np.mgrid[:N, :N]; shade = rng.uniform(-1, 1, len(p))
    for (py, px), s in zip(p, shade):
        dy, dx = np.abs(yy-py), np.abs(xx-px); d = np.minimum(dy, N-dy)**2+np.minimum(dx, N-dx)**2; m = d < best; best[m] = d[m]; cell[m] = s
    rust = step(cloud(3, 120, 1.25), 1.35, 2.2); c = flat((.52, .54, .54))*(1+.035*cell+.05*cloud(1, 8))[..., None]
    c = mix(c, (.66, .67, .65), .40*step(cloud(3, 60, 1.1), .5, 2.)); c = mix(c, (.35, .36, .35), .45*step(cloud(4, 30, 1., 2.2, .4), .6, 2.2)); c = mix(c, (.52, .36, .24), np.clip(runs(rust, 90), 0, .55))
    c = mix(c, flat((.40, .24, .15))*(1+.2*cloud(20, 300, .6))[..., None], rust*.9); return c, .03*cell+.05*cloud(30, 300, .6)-rust*.25, .50+.35*rust+.05*cell, 1.6
def rust():
    a, b = cloud(2, 40, 1.1), cloud(20, 400, .7); c = flat((.34, .245, .19)); c = mix(c, (.43, .30, .215), step(a, .1, 1.6)*.9); c = mix(c, (.21, .165, .145), step(-a+.4*b, .4, 1.8)*.9)
    c = c*(1+.11*b)[..., None]; c = mix(c, (.52, .39, .29), step(b+.5*a, 1.9, 2.8)*.6); c = mix(c, (.30, .22, .18), .5*step(cloud(4, 60, 1., 2.6, .3), .7, 2.)); return c, .10*b+.06*a, .86+.05*b, 2.2

def leather():
    a, b = cloud(2, 12, 1.1), cloud(50, 300, .3); crease = step(1-np.abs(cloud(6, 60, .9, 1., .5)), .86, 1.); c = flat((.44, .28, .18))*(1+.09*a+.05*b)[..., None]
    c = mix(c, (.24, .15, .10), crease*.55); c = mix(c, (.58, .41, .28), .5*step(b+.6*a, 1.3, 2.6)); return c, .10*b-.35*crease, .62+.12*crease-.05*a, 2.0


def brick():
    """Sixteen bricks by forty courses, each brick its own colour, size and wear, in pale mortar: fired red, brown, burnt, bleached."""
    global N, rng, fx, fy
    N, rng = 2048, np.random.default_rng(1968); fy, fx = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.fftfreq(N)*N, indexing='ij')
    yy, xx = np.mgrid[:N, :N].astype(float); w, h = N/16, N/40; X, Y = xx+1.5*cloud(10, 90, 1.1), yy+1.4*cloud(8, 90, 1.1)
    row = np.floor(Y/h).astype(int) % 40; lean = np.where(row < 4, 0, rng.uniform(-.06, .06, 40)[row]); along = X/w+.5*(row % 2)+lean; col = np.floor(along).astype(int) % 16; u, v = (along % 1)*w, (Y % h)
    a, b = [rng.uniform(4.0, 8.5, (40, 16))[row, col] for _ in (0, 1)]; c, d = [rng.uniform(3.4, 6.6, (40, 16))[row, col] for _ in (0, 1)]
    inside = np.minimum(np.minimum(u-a, w-b-u), np.minimum(v-c, h-d-v))+.7*cloud(20, 160, .8); body = step(inside, -1.5, 2.5); round_ = step(inside, -1., 11.)
    kinds = np.array([(.60, .385, .305), (.645, .425, .335), (.555, .365, .30), (.50, .355, .30), (.43, .325, .285), (.34, .285, .26), (.68, .56, .465), (.61, .465, .385)]); pick = rng.choice(len(kinds), (40, 16), p=(.29, .23, .20, .12, .06, .01, .02, .07))
    skin = (kinds*(.84, .765, .70))[pick][row, col]*rng.uniform(.86, 1.12, (40, 16))[row, col][..., None]*(1+.085*cloud(20, 200, .8)+.05*cloud(200, 900, .3))[..., None]
    pits = step(cloud(90, 500, .5), 1.7, 2.6); skin = mix(skin, (.24, .18, .16), pits*.55); skin = mix(skin, (.62, .555, .49), .55*step(cloud(12, 200, 1.1), 1.2, 2.6)); skin = mix(skin, (.23, .20, .19), .55*step(cloud(3, 60, 1.1), 1.1, 2.4))
    mortar = flat((.47, .425, .375))*(1+.07*cloud(60, 700, .4))[..., None]; mortar = mix(mortar, (.33, .29, .26), .7*step(cloud(3, 40, 1.1), .1, 1.6))
    out = rng.uniform(-.22, .22, (40, 16))[row, col]; return mix(mortar, skin, body), body*(.75+out)*(.35+.65*round_)-.30*pits*body+.05*cloud(60, 700, .4), .93-.05*body, 3.4, 1024


if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for make in (paint, zinc, rust, leather, brick):
        if len(sys.argv) < 3 or make.__name__ in sys.argv[2:]: save(out, make.__name__, *make())
