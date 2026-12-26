"""Six tileable finishes for Tech Level 3 to 5 machines: woven carbon composite, ceramic composite, satin alloy, clean paint, and for the Machine
Tools a smooth enamel and turned steel.

python3 tools/blender/advanced_textures.py assets/materials/advanced
Drawn like salvage_textures.py: near white, so that a model's vertex colour gives the hue; one tile covers 2.5 m; "down" in the picture
is down on the machine. Name finishes after the folder to draw only those.
"""
import sys
from pathlib import Path
import numpy as np
import salvage_textures as s
from salvage_textures import N, cloud, step, mix, flat, runs

yy, xx = np.mgrid[:N, :N]


def carbon():
    """A twill of flat tows 4 cm wide, each over two and under two, under clear resin that has gone dull with dust."""
    w = 16; i, j = yy//w, xx//w; over = ((i+j) % 4) < 2; u, v = (xx % w+.5)/w, (yy % w+.5)/w
    tow = np.where(over, np.sin(np.pi*v), np.sin(np.pi*u))**.5; grain = np.where(over, np.sin(yy*2.1), np.sin(xx*2.1))
    c = flat((.80, .81, .82))*(np.where(over, 1.06, .84)*(.80+.24*tow)+.02*grain+.03*cloud(1, 6))[..., None]
    c = mix(c, (.98, .95, .90), .22*step(cloud(2, 20, 1.2), .3, 2.)); c = mix(c, (.52, .50, .48), .30*step(cloud(4, 40, 1., 2.4, .3), .9, 2.4))
    return c, .10*tow+.02*np.where(over, 1, 0), .50+.10*(1-tow)+.05*cloud(2, 20), 1.5
def ceramic():
    """Pressed white panels: a fine speckle, heat clouds, soft washed-down soot and a few hairline crazes."""
    speck = cloud(150, 500, .2); craze = step(1-np.abs(cloud(3, 40, 1.)), .985, 1.)*step(cloud(2, 8), .9, 1.8); soot = step(cloud(3, 120, 1.4), 1.5, 3.4)
    c = flat((.93, .92, .90))*(1+.018*speck+.022*cloud(1, 6))[..., None]; c = mix(c, (.80, .78, .73), .16*step(cloud(2, 7, 1.2), .3, 2.1)); c = mix(c, (.42, .38, .35), np.clip(runs(soot, 60)*.30, 0, .09))
    c = mix(c, (.40, .36, .33), craze*.40); c = mix(c, (.70, .66, .60), step(speck, 2.3, 3.)*.4); return c, .035*speck-.20*craze, .58+.03*speck+.012*cloud(2, 8), 1.1
def alloy():
    """Rolled and brushed plate, satin, with water marks and a touch of heat colour."""
    brush = cloud(30, 260, .4, .05, 1.); wide = cloud(3, 40, .9, .12, 1.); c = flat((.80, .81, .82))*(1+.020*brush+.030*wide+.02*cloud(1, 5))[..., None]
    c = mix(c, (.66, .66, .65), .40*step(cloud(3, 30, 1.1), .6, 2.2)); c = mix(c, (.74, .64, .52), .26*step(cloud(1, 6, 1.), .8, 2.2)); c = mix(c, (.52, .52, .52), .5*step(cloud(8, 60, 1., .3, 2.6), 1.7, 2.6))
    return c, .018*brush, .44+.03*brush+.07*wide, 1.0
def coat():
    """Sprayed two-coat paint: even, matt, a little dust, a few scuffs down to grey primer. No rust."""
    peel = cloud(80, 400, .3); scuff = step(cloud(20, 300, .8, .14, 1.)+.6*cloud(2, 7), 2.7, 3.1); c = flat((.92, .92, .91))*(1+.012*peel+.022*cloud(1, 6))[..., None]
    c = mix(c, (.76, .72, .66), .34*step(cloud(2, 16, 1.2), .3, 2.)); c = mix(c, (.55, .52, .48), .32*step(cloud(4, 40, 1., 2.6, .3), 1.0, 2.5)); c = mix(c, (.52, .53, .54), scuff*.75)
    return c, .03*peel-.10*scuff, .62+.03*peel+.12*scuff, 1.0

def enamel():
    """Satin machine enamel: smooth and even, so that the shape of a machine shows; faint washed-down dust and a few small chips."""
    peel = cloud(90, 420, .25); chip = step(cloud(40, 240, .9), 3.3, 3.6); dust = np.clip(runs(step(cloud(4, 140, 1.4), 1.9, 3.5), 90)*.25, 0, .09)
    c = flat((.91, .91, .905))*(1+.006*peel+.012*cloud(1, 4))[..., None]; c = mix(c, (.66, .63, .58), dust); c = mix(c, (.50, .51, .52), chip*.7)
    return c, .05*peel-.10*chip, .46+.015*peel+.010*cloud(2, 8)+.25*chip, 1.6
def turned():
    """Steel fresh from the cutter: very fine lines one way, almost no colour of its own."""
    brush = cloud(140, 500, .1, .02, 1.); wide = cloud(6, 60, .8, .04, 1.); c = flat((.80, .81, .825))*(1+.022*brush+.030*wide)[..., None]
    c = mix(c, (.70, .68, .64), .16*step(cloud(1, 6, 1.), .8, 2.2)); return c, .02*brush, .36+.03*brush+.04*wide, .8

def stainless():
    """Brushed stainless sheet: pale, clean, with fine even lines one way."""
    brush = cloud(160, 500, .1, .02, 1.); wide = cloud(2, 9, 1.); c = flat((.885, .893, .902))*(1+.011*brush+.012*wide)[..., None]
    return c, .012*brush, .46+.03*brush+.035*wide, .7


if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); s.rng = np.random.default_rng(2031)
    for make in (carbon, ceramic, alloy, coat, enamel, turned, stainless):
        if len(sys.argv) < 3 or make.__name__ in sys.argv[2:]: s.save(out, make.__name__, *make())
    for f in out.glob('salvage_*'): f.rename(out/f.name.replace('salvage_', 'advanced_', 1))
