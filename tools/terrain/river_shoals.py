"""Regional river stones and the foam and silt downstream of each outcrop."""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import minimum_filter
from scipy.spatial import cKDTree

import geography as geo
from trails import sample, smooth

BLOCK = 32
DENSITY = 2  # samples per metre, with a shared row and column on block edges
SIDE = BLOCK*DENSITY+1
ORIGIN = np.array([-5000, -10000])


def clusters(field, current):
    rng = np.random.default_rng([geo.SEED, 3208])
    # Bias towards the shallows, leaving long open reaches between bars.
    bank = field[..., 2].astype(float)-128.
    clear = minimum_filter(field[..., 3], 5) >= 128
    z, x = np.nonzero((bank < -2.) & clear & (np.linalg.norm(current, axis=2) > .78))
    centres = np.column_stack((x, z))*10.+ORIGIN
    centres += rng.uniform(-4., 4., centres.shape)
    inland = centres[:, 1]-geo.coast(centres[:, 0])
    probability = (.009+.039*smooth(-32, -6, bank[z, x]))*smooth(50, 605, inland)
    reaches = sample(rng.normal(size=(130, 60)), centres, 180)
    mask = (rng.random(len(x)) < probability*(.16+1.48*smooth(-.83, .6, reaches)))
    mask &= (centres[:, 1] < 9560) & (inland > 75)
    centres = rng.permutation(centres[mask])
    # Keep each formation distinct, even where rivers fork.
    pairs = cKDTree(centres).query_pairs(26., output_type='ndarray')
    spaced = np.ones(len(centres), bool)
    spaced[pairs[:, 1]] = False
    centres = centres[spaced]
    data = []
    scatter = np.random.default_rng([geo.SEED, 901])
    for centre in centres:
        # Diagonal trains of exposed boulders, cobbles and finer material
        # downstream. Vary the sizes and the extent of each gravel tail.
        angle = rng.uniform(0., 2*np.pi)
        axis = np.array([np.cos(angle), np.sin(angle)])
        scale = rng.uniform(.65, 1.26)
        count = rng.integers(3, 10)
        sizes = rng.uniform(.62, 1.76, count)*scale
        sizes[0] = rng.uniform(1.6, 2.95)*scale
        along = np.cumsum(sizes+np.roll(sizes, 1)+rng.uniform(.12, 2., count))
        along[::2] *= -1
        along[1:] *= .62
        along[0] = 0.
        rocks = centre+axis*along[:, None]+rng.normal(0., 1.35, (count, 2))
        # Broken bars, crescent-shaped spits and loose fans. Leave the
        # first stone anchored, then disrupt the line of smaller stones.
        spread = scatter.uniform(.12, .58)
        bow = scatter.uniform(-.55, .55)
        drift = scatter.normal(0, spread, count)*np.sqrt(abs(along))*1.8+abs(along)*bow
        rocks += drift[:, None]*axis[::-1]*[1, -1]
        # Coarse stones cluster at the heads of bars. Include a mix of
        # isolated edges and patches of small, nearly submerged pebbles.
        n = rng.integers(35, 96)
        parent = rng.integers(0, count, n)
        radius = .069+.62*rng.random(n)**2.9
        delta = rng.normal(0., 1., (n, 2))
        delta *= (sizes[parent]+radius+rng.exponential(1.65, n))[:, None]/np.linalg.norm(delta, axis=1)[:, None]
        # Gravel falls out in the gaps behind the larger boulders.
        gravel = rocks[scatter.integers(count, size=36)]+scatter.normal(0., 1.95, (36, 2))
        data.append(np.column_stack((gravel, scatter.uniform(.085, .36, len(gravel)))))
        data.append(np.column_stack((np.vstack((rocks, rocks[parent]+delta)), np.r_[sizes, radius])))
    deposits = np.vstack(data)
    p, radius = deposits[:, :2], deposits[:, 2]
    inside = sample(bank, p, 10) < -1.1*radius-.32
    inside &= (sample(clear, p, 10) > .99) & (p[:, 1] < 9560.)
    inside &= p[:, 1]-geo.coast(p[:, 0]) > 48.
    # At tight bends two opposing currents can cancel. Check each
    # satellite stone as well as the centre of its gravel bar.
    flow = [sample(current[..., k], p, 10) for k in (0, 1)]
    inside &= np.hypot(*flow) > .62
    p, radius = p[inside], radius[inside]
    # Cull smaller stones swallowed by the larger ones.
    i, j = cKDTree(p).query_pairs(6., output_type='ndarray').T
    overlap = np.linalg.norm(p[i]-p[j], axis=1) < .75*(radius[i]+radius[j])
    keep = np.ones(len(p), bool)
    keep[np.where(radius[i]<radius[j], i, j)[overlap]] = False
    p, radius = p[keep], radius[keep]
    height = (field[..., 0]+256.*field[..., 1])*.01-16.
    return np.column_stack((p[:, 0], sample(height, p, 10), p[:, 1], radius)).astype('<f4')


def wakes(folder, stones, current):
    # Sparse half-metre field, only at the boulders. Red is the breaking
    # bow and whitewater either side. Green widens into suspended sediment.
    blocks = {}
    rocks = stones[stones[:, 3] >= .65].astype(float)
    points = rocks[:, [0, 2]]
    flow = np.stack([sample(current[..., k], points, 10) for k in (0, 1)], axis=1)
    flow /= np.maximum(.01, np.linalg.norm(flow, axis=1)[:, None])
    weather = np.random.default_rng([geo.SEED, 795])
    for centre, radius, direction in zip(points, rocks[:, 3], flow):
        centre = centre-ORIGIN
        tail = centre + 10*radius*direction
        low = np.floor((np.minimum(centre, tail)-radius*3.8)*DENSITY).astype(int)
        high = np.ceil((np.maximum(centre, tail)+radius*3.8)*DENSITY).astype(int)
        x = (np.arange(low[0], high[0]+1)/DENSITY-centre[0])/radius
        z = (np.arange(low[1], high[1]+1)[:, None]/DENSITY-centre[1])/radius
        s = x*direction[0]+z*direction[1]
        cross = x*direction[1]-z*direction[0]
        rim = 1-smooth(.045, .61, abs(np.hypot(s, cross)-.94))
        bend = weather.uniform(0, 2*np.pi)
        cross += .12*np.maximum(0, s)*np.sin(.87*s+bend)
        lee = (1-smooth(1., 6.2, s))*smooth(-.5, .8, s)
        sides = np.exp(-((abs(cross)-.93-.085*s)/(.38+.065*np.maximum(s,0)))**2)
        foam = np.maximum(rim, lee*(.81*sides+.26*np.exp(-cross**2)))
        foam *= weather.uniform(.55, 1.0)
        plume = np.exp(-(cross/(1.14+.18*np.maximum(s,0)))**2)*smooth(-2., .3, s)*(1-smooth(.8, 10., s))
        envelope = 1-smooth(2.7, 3.7, abs(x*direction[1]-z*direction[0]))
        patch = np.rint(255*np.stack((foam, plume*envelope), axis=2).clip(0, 1)).astype('u1')
        for bx in range(low[0]//(SIDE-1), high[0]//(SIDE-1)+1):
            for bz in range(low[1]//(SIDE-1), high[1]//(SIDE-1)+1):
                a, b = bx*(SIDE-1), bz*(SIDE-1)
                x0, z0 = max(a,low[0]), max(b,low[1])
                x1, z1 = min(a+SIDE,high[0]+1), min(b+SIDE,high[1]+1)
                src = patch[z0-low[1]:z1-low[1], x0-low[0]:x1-low[0]]
                if not src.any(): continue
                if (bx,bz) not in blocks:
                    blocks[bx,bz] = np.zeros((SIDE, SIDE, 2), 'u1')
                dst = blocks[bx,bz][z0-b:z1-b, x0-a:x1-a]
                np.maximum(src, dst, out=dst)
    # Tile zero is transparent, also used by the empty lookup entries.
    cols = int(np.ceil(np.sqrt(len(blocks)+1)))
    assert cols*SIDE <= 8192
    atlas = np.zeros((cols*SIDE, cols*SIDE, 2), 'u1')
    table = np.zeros((707, 313, 2), 'u1')
    for i, ((x, z), values) in enumerate(blocks.items(), 1):
        u, v = i%cols, i//cols
        table[z, x] = u, v
        atlas[v*SIDE:(v+1)*SIDE, u*SIDE:(u+1)*SIDE] = values
    atlas.tofile(folder/'river_wakes.bin')
    table.tofile(folder/'river_lookup.bin')
    print(len(rocks), 'foam sources,', len(blocks), 'wake tiles, atlas', len(atlas))


def bake_shoals(folder):
    field = np.fromfile(folder/'world.bin', 'u1').reshape(-1, 1001, 4)[1:]
    banks = np.fromfile(folder/'river_banks.bin', 'u1').reshape(-1, 1001)
    field[:len(banks), :, 2] = banks
    current = (np.fromfile(folder/'river_flow.bin', 'u1').reshape(*field.shape[:2], 2).astype(float)-128)/127.
    stones = clusters(field, current)
    stones.tofile(folder/'river_stones.bin')
    print(len(stones), 'river stones')
    wakes(folder, stones, current)


if __name__ == '__main__':
    bake_shoals(Path(sys.argv[1]))
