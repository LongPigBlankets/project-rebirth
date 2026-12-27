"""Mountains beyond the map: one seamless square of peaks, repeated past every land border.

It knows nothing about the map itself, so the map can change without baking it again.
Usage: python3 -B tools/terrain/border.py <folder>, then
godot --headless --path . --script tools/terrain/pack_border.gd -- <folder>
"""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from relief import ramp

SIZE = 1024
STEP = 5
SPAN = SIZE*STEP
rng = np.random.default_rng(51203)


def noise(cells, u, v):
    """Smooth noise in -1..1 with a whole number of cells per square, so it repeats without a seam."""
    grid = rng.uniform(-1, 1, (cells, cells)).astype('f')
    return map_coordinates(grid, (v/SPAN*cells, u/SPAN*cells), order=3, mode='grid-wrap')


def slope(height):
    dz = (np.roll(height, -1, 0)-np.roll(height, 1, 0))/(2*STEP)
    dx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))/(2*STEP)
    return dx, dz


def ranges():
    """Crests that branch at every scale, standing on high ground."""
    v, u = np.mgrid[0:SPAN:STEP, 0:SPAN:STEP].astype('f')
    a = u+150*noise(9, u, v)+45*noise(31, u, v)
    b = v+150*noise(9, u, v)+45*noise(31, u, v)
    total = np.zeros_like(u)
    weight = np.ones_like(u)
    for cells, share in ((8, .54), (17, .27), (37, .13), (79, .06)):
        # Tent-shaped crests with straight flanks. Rounding off the very top keeps them from thinning into walls.
        fold = np.sqrt((1.25*noise(cells, a, b))**2+.0036)
        crest = (1.06-fold).clip(0, 1)
        total += share*crest*weight
        weight = (1.25*crest).clip(.3, 1)
    lift = noise(5, u, v)
    return 235*ramp(.08, .98, total)**.9*(1+.2*lift)+80+14*lift, u, v


def sculpt():
    height, u, v = ranges()
    smooth = gaussian_filter(height, 6, mode='wrap')
    dx, dz = slope(smooth)
    # The same downhill spurs, ribs and tilted beds as the ranges inside the map (relief.py).
    reach = np.clip(height-102, -80, 106)*.68/np.maximum(.6, dx**2+dz**2)
    warp = noise(60, u, v)
    a = u-reach*dx+11*warp
    b = v-reach*dz+8*noise(80, u, v)
    spur = noise(79, a, b)
    rib = noise(190, a, b)
    split = noise(320, u, v)
    summit = ramp(130, 240, height)
    relief = (27*spur+13*rib-22*ramp(.37, .80, -spur-.4*rib)
              + 11*(.44-np.abs(split))+6*warp
              + summit*(30*(.43-np.abs(rib+.24*split))+9*split))
    beds = noise(30, u, v)
    tilt = 74*np.round(np.array([.12, -.08])*SPAN/74)/SPAN
    phase = (height+relief+33*beds+tilt[0]*u+tilt[1]*v+11*warp+5*split)/74
    frac = phase-np.floor(phase)
    ledge = 74*(ramp(.28, .58, frac)-frac)
    ledge *= (.34+.66*ramp(-.74, .42, warp+.44*beds))*(1.-.88*summit)
    height = height+np.clip(relief+.76*ledge, -64, 63.5)*ramp(40, 90, height)
    pocket = gaussian_filter(height, 2, mode='wrap')-height
    basin = gaussian_filter(height, 6, mode='wrap')-height
    shade = .56*ramp(.3, 8, pocket)+.44*ramp(2, 21, basin)
    return height, shade


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    height, shade = sculpt()
    print('height %.0f to %.0f m, middle %.0f m' % (height.min(), height.max(), np.median(height)))
    level = np.rint(height*100+1600).clip(0, 65535).astype('<u2')
    packed = np.dstack((level & 255, level >> 8, np.rint(shade*255))).astype('u1')
    packed.tofile(folder/'border.bin')
