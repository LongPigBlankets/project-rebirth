"""Shape the ground around the Hillside mine: an open cut in a wooded hill,
the haul roads, the paths in the yard and the trees.

Everything here runs after the regional survey with its own seed. The rest of
the map keeps its exact heights, roads and trees when these numbers change.
Coordinates are metres east and south of the middle of the yard.
"""
import json

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter
from scipy.spatial import cKDTree

import geography as geo
from trails import sample, smooth

CENTRE = np.array(geo.YARDS["mine"][:2])
SEED = 8384
WEST, NORTH, EAST, SOUTH = -260, -184, 300, 246
GRID = np.stack(np.meshgrid(np.arange(WEST, EAST+1), np.arange(NORTH, SOUTH+1)), -1).astype(float)

# Half sizes of the level floor. The road runs just inside it.
FLOOR = (60, 48)
RISER, BENCH = 9., 15.
# Middle, height and half sizes of the hills which the quarry was cut from.
HILLS = [(-128,-14,47,74,92), (-84,-84,45,72,58), (4,-96,34,86,44), (-112,58,24,52,40)]
# Tipped waste rock with a flat top, on the edge of the slope towards camp.
SPOIL = (94,-53,96.,13)
# Terrace for the workers' flats: middle and half sizes.
FLATS = (45,121,19,15)
# The plateau west of the mine stays open for building.
PLATEAU = (-170,166)

RING = dict(middle=(1,1), half=(48,36), radius=17)
SPURS = [
    [(1,37),(1,62),(-3,92),(3,119),(19,134),(45,137),(82,136),(118,143),(162,160),(205,173)],
    [(49,1),(74,4),(97,19),(118,45),(150,70),(194,81),(236,79)],
]
ROAD, VERGE, FADE = 3.2, 1.7, 46.

# Footpaths in tiles from the corner of the yard, see MINE in restoration.gd.
CORNER = (-24,-14)
PATHS = [
    [(-3,6.4),(3,6.2),(9,6.6),(15,7.1),(21,7.2),(27,7),(36.5,7.5)],
    [(1.6,4.4),(2.3,6.2)],
    [(10,4.4),(10.6,6.7)],
    [(20.2,5.4),(20.7,7.2)],
    [(5,7.6),(5.6,6.4)],
    [(1.2,9.6),(-3,9.8),(-9,8.8),(-17,9.4)],
    [(13.6,12.7),(16,14.2),(19.5,13),(20.9,10),(20.7,7.2)],
    [(16,14.2),(14.6,19),(12.5,25.5)],
    [(9.4,.8),(8.6,-4),(8.8,-10.5)],
    # From the road to the apartment door and its delivery bay.
    [(35,68.6),(35.3,71.5),(34.7,75)],
    [(35.3,71.5),(37,71),(39,70.5)],
]


def line(points, step=.5):
    """A smooth curve through surveyed points."""
    p = np.asarray(points, float)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.arange(0, arc[-1]+step, step)
    q = np.stack([np.interp(s, arc, v) for v in p.T], -1)
    n = 26
    q = np.vstack([2*q[0]-q[1:n+1][::-1], q, 2*q[-1]-q[-n-1:-1][::-1]])
    return gaussian_filter(q, (7, 0))[n:-n]


def ring():
    (x, z), (w, d), r = RING['middle'], RING['half'], RING['radius']
    a = np.linspace(0, np.pi/2, 60)
    corners = [np.stack([x+sx*(w-r)+r*np.cos(a+k*np.pi/2), z+sz*(d-r)+r*np.sin(a+k*np.pi/2)], -1)
               for k, (sx, sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])]
    loop = np.vstack([*corners, corners[0][:1]])
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]
    return np.stack([np.interp(np.arange(0, arc[-1], .5), arc, v) for v in loop.T], -1)


def outside(p, centre, half, radius=0.):
    """Signed distance to a rounded rectangle, negative inside."""
    q = abs(p-np.array(centre))-np.array(half)+radius
    return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-radius


def clouds(scale, seed):
    field = gaussian_filter(np.random.default_rng([SEED, seed]).normal(size=GRID.shape[:2]), scale)
    return field/field.std()


def nodes():
    """The 10 m survey samples which fall inside the grid."""
    rows = np.s_[(CENTRE[1]+NORTH+10000)//10:(CENTRE[1]+SOUTH+10000)//10+1]
    cols = np.s_[(CENTRE[0]+WEST+5000)//10:(CENTRE[0]+EAST+5000)//10+1]
    first = -(CENTRE[1]+NORTH) % 10, -(CENTRE[0]+WEST) % 10
    assert first == (0, 0), first
    return np.s_[rows, cols]


def landform(base):
    """The finished ground at one metre, with the parts which were dug or tipped."""
    x, z = np.moveaxis(GRID, 2, 0)
    floor = round(float(base[-NORTH, -WEST]), 2)
    d = outside(GRID, (0, 0), FLOOR, 21)
    wide, fine, grain = clouds(17, 1), clouds(6, 2), clouds(1.7, 3)
    hill = np.zeros_like(base)
    for cx, cz, h, rx, rz in HILLS:
        r = np.hypot((x-cx)/rx, (z-cz)/rz)*(1+.09*wide)
        # A rounded crest over a steady slope.
        mound = h*smooth(1.12, .12, r)
        hill = np.maximum(hill, mound)+.22*np.minimum(hill, mound)
    hill *= 1+.05*fine
    hill *= smooth(52, 104, np.hypot(x-PLATEAU[0], z-PLATEAU[1]))
    natural = base+hill
    # Benches step back from the floor. Blasting left an uneven line.
    s = d+2.3*wide+1.1*fine
    step = np.floor(s/BENCH)
    part = s-step*BENCH
    terrace = floor+np.maximum(0, step)*RISER+RISER*np.clip(part/(3.4+.8*fine), 0, 1)+.045*part*(step >= 0)
    # Loose rock lies against the foot of each face.
    talus = np.clip(1-abs(part)/(4.5+1.5*fine), 0, 1)*(1.7+.7*grain)*(part < BENCH*.5)
    terrace += np.maximum(0, talus)*(step >= 0)
    terrace[d <= 0] = floor
    wall = np.minimum(natural, terrace)
    dug = (natural > terrace+.4) & (d > 0)
    ground = np.where(d <= 0, floor, wall)
    # Ease from the level floor into the open ground on the east and south.
    ground = np.where((d > 0) & (hill < 2), base+(floor-base)*smooth(24, 0, d), ground)
    cx, cz, top, radius = SPOIL
    r = np.hypot(x-cx, (z-cz)*1.25)+2.4*wide+.8*fine
    heap = np.minimum(top+.45*fine, top-(r-radius)*.72+.5*grain)
    tipped = heap > ground+.3
    ground = np.maximum(ground, heap)
    cx, cz, w, h = FLATS
    level = round(float(base[cz-NORTH, cx-WEST]), 2)
    shelf = smooth(20, 0, outside(GRID, (cx, cz), (w, h), 5))
    ground += shelf*(level-ground)
    return ground, dug, tipped, d, floor, level


def interpolate(surface):
    p = GRID+CENTRE
    return sample(surface, p, 10)


def shape(surface, rock):
    """Add the hill, cut and tips to the 10 m survey. Steep faces are closed to walkers."""
    base = interpolate(surface)
    ground, dug, tipped, d, _, _ = landform(base)
    raised = ground-base
    at = nodes()
    fine = np.s_[::10, ::10]
    slope = np.hypot(*np.gradient(ground))
    steep = maximum_filter(gaussian_filter(slope, 1.5), 9) > .62
    closed = ((raised > 2.) & (d > 4)) | ((d > 4) & steep) | tipped
    closed &= distance(roads()) > 14
    closed &= outside(GRID, FLATS[:2], FLATS[2:]) > 11
    # The open slopes have no fine layer. Round them off for the coarse grid.
    soft = gaussian_filter(ground, 5)
    away = smooth(6, 16, d)*~dug*~tipped*(raised > .5)
    surface[at] = (ground+(soft-ground)*away)[fine]
    rock[at] = np.where(closed[fine] & (raised[fine] > .5), np.maximum(rock[at], .055), rock[at])
    print('mine: up to', round(raised.max(), 1), 'm added,', int(dug.sum()), 'm2 dug')


def roads():
    return [ring(), *(line(p) for p in SPURS)]


def distance(lines):
    return cKDTree(np.vstack(lines)).query(GRID)[0]


def surfacing(lines, d, dug):
    """How the ground is worn: tarmac above .55, bare earth below, zero for turf."""
    patch, fine = clouds(5, 7), clouds(1.6, 8)
    worn = np.zeros(d.shape)
    for number, path in enumerate(lines):
        t, i = cKDTree(path).query(GRID)
        s = np.where(t < ROAD, .55+.45*(1-t/ROAD), .55*np.clip(1-(t-ROAD)/VERGE, 0, 1))
        if number:
            # Beyond the last bend the tarmac gives way to gravel, then to turf.
            left = (len(path)-1-i)*.5
            s = np.minimum(s, .5+.5*smooth(FADE*.45, FADE, left))*smooth(0, FADE*.45, left)
        worn = np.maximum(worn, s)
    for path in PATHS:
        p = np.asarray(path, float)*2+CORNER
        t = cKDTree(line(p)).query(GRID)[0]+.22*fine
        worn = np.maximum(worn, .45*smooth(1.75, .75, t))
    # Dust from decades of work inside the ring, and broken stone on the benches.
    yard = smooth(6, -14, outside(GRID, RING['middle'], RING['half'], RING['radius']))
    worn = np.maximum(worn, yard*np.clip(.19+.10*patch, 0, .34))
    return np.maximum(worn, np.where(dug, np.clip(.29+.07*patch, .1, .42), 0))


def lay_roads(blocks, table, field, ground, relief, size):
    """Write the cut, the roads and the paths into the one metre atlas."""
    offset = np.array([5000, 10000])
    lines = roads()
    # The survey already holds the coarse version of the landform. Rebuild
    # the fine one from the same undisturbed base.
    base = np.load(field)
    height, dug, tipped, d, floor, level = landform(base)
    coarse = interpolate(ground)+.5*(sample(relief, GRID+CENTRE, 5)-128)
    worn = surfacing(lines, d, dug)
    detail = dug | (d <= 1) | tipped
    alpha = smooth(11, 3, distance_transform_edt(~detail))
    level_road = height.copy()
    near = np.full(d.shape, np.inf)
    for path in lines:
        t, i = cKDTree(path).query(GRID)
        run = map_coordinates(height, (path-[WEST, NORTH]).T[::-1], order=1)
        run = gaussian_filter(run, 24, mode='nearest')
        level_road = np.where(t < near, run[i], level_road)
        near = np.minimum(near, t)
    bed = smooth(ROAD+7, ROAD+1.2, near)
    height += bed*(level_road-height)
    alpha = np.maximum(alpha, smooth(ROAD+9, ROAD+6.5, near))
    # Leave the outer rim of the grid alone.
    alpha *= smooth(0, 12, np.minimum.reduce([GRID[..., 0]-WEST, EAST-GRID[..., 0],
                                              GRID[..., 1]-NORTH, SOUTH-GRID[..., 1]]))
    mix = np.rint(255*alpha).astype('u1')
    height = coarse+(height-coarse)*(alpha > .02)
    cm = np.rint(height*100).astype(int)
    tone = np.rint(255*worn).astype('u1')
    rows, cols = np.nonzero(mix)
    p = GRID[rows, cols].astype(int)+CENTRE+offset
    lo, hi = p.min(0)//size, p.max(0)//size
    for x, z in np.ndindex(*(hi-lo+1)):
        x, z = x+lo[0], z+lo[1]
        # Neighbouring blocks share their border samples.
        left, top = np.array([x, z])*size-offset-CENTRE-[WEST, NORTH]
        j, i = np.mgrid[0:size+1, 0:size+1]
        inside = (j+top >= 0) & (j+top < d.shape[0]) & (i+left >= 0) & (i+left < d.shape[1])
        a, b = (j+top)[inside], (i+left)[inside]
        if not mix[a, b].any():
            continue
        assert (x, z) not in blocks and table[z, x, 3] == 0, (x, z)
        data = blocks[(x, z)] = np.zeros((size+1, size+1, 4), 'u1')
        data[inside] = np.stack([cm[a, b] & 255, cm[a, b] >> 8, tone[a, b], mix[a, b]], -1)
        table[z, x, 2:] = [3, 255]
    print('mine:', round(sum(len(p) for p in lines)*.5), 'm of road')


def settle_spurs(folder, before, after):
    """Lift the existing crags with the hill and drop those which stood in the cut."""
    path = folder/'spurs.bin'
    spurs = np.fromfile(path, '<f4').reshape(-1, 12)
    p = spurs[:, [3, 11]].astype(float)
    local = p-CENTRE
    near = ((local > [WEST, NORTH]) & (local < [EAST, SOUTH])).all(1)
    spurs[near, 7] += (sample(after, p[near], 10)-sample(before, p[near], 10)).astype('f')
    spurs.tofile(path)


def grove(folder, field, ground, relief, table, atlas, road_field):
    """Replant the hill and line the roads. Other trees keep their places."""
    path = folder/'woodland.bin'
    trees = np.fromfile(path, '<f4').reshape(-1, 4)
    rng = np.random.default_rng([SEED, 40])

    def height(q):
        return sample(ground, q, 10)+.5*(sample(relief, q, 5)-128)

    def grade(q, radius):
        a, b = np.eye(2)*radius
        return np.hypot(height(q+a)-height(q-a), height(q+b)-height(q-b))/(2*radius)

    def allowed(q):
        local = q-CENTRE
        keep = np.maximum(grade(q, 1), grade(q, 4)) < .64
        keep &= sample(field[..., 2], q, 10) > 140
        keep &= outside(local, FLATS[:2], FLATS[2:]) > 5
        for shift in ([0, 0], [3, 0], [-3, 0], [0, 3], [0, -3]):
            keep &= road_field(q+shift, table, atlas)[1] < .001
        return keep

    points = trees[:, [0, 2]].astype(float)
    local = points-CENTRE
    near = ((local > [WEST, NORTH]) & (local < [EAST, SOUTH])).all(1)
    keep = np.ones(len(trees), bool)
    keep[near] = allowed(points[near])
    z, x = np.mgrid[NORTH+15:SOUTH-14:3, WEST+15:EAST-14:3]
    q = np.stack([x, z], -1).reshape(-1, 2)+rng.uniform(-1.5, 1.5, (x.size, 2))
    ix, iz = np.rint(q-[WEST, NORTH]).astype(int).T
    road = distance(roads())[iz, ix]
    raised = (interpolate(ground)-np.load(folder/'mine_base.npy'))[iz, ix]
    patch = clouds(13, 41)[iz, ix]
    want = np.where(raised > 3, .74, .0)
    want = np.maximum(want, .46*smooth(46, 16, road))
    want = np.maximum(want, .62*smooth(74, 34, outside(q, FLATS[:2], FLATS[2:])))
    want = np.maximum(want, .10)*np.clip(.72+.38*patch, .12, 1)
    want *= smooth(44, 78, np.hypot(*(q-PLATEAU).T))
    q = q[rng.random(len(q)) < want]+CENTRE
    q = q[allowed(q)]
    standing = points[keep]
    q = q[cKDTree(standing).query(q)[0] > 4.1]
    chosen = []
    index = cKDTree(q)
    open_site = np.ones(len(q), bool)
    for i in rng.permutation(len(q)):
        if open_site[i]:
            chosen.append(i)
            open_site[index.query_ball_point(q[i], 4.1)] = False
    q = q[chosen]
    h = height(q)
    # Birch and oak on the lower ground, fir and pine on the hill.
    u = rng.random(len(q))
    kind = np.select([u < .34, u < .58, u < .74], [6, 7, 2], default=0)
    kind = np.where((h >= 96) | (u > .93), np.where(rng.random(len(q)) < .55, 6, 7), kind)
    scale = rng.uniform(.62, 1.12, len(q))
    # The first trees on tipped ground are still young.
    planted = np.column_stack((q[:, 0], h, q[:, 1], kind+scale*.5)).astype('<f4')
    np.vstack([trees[keep], planted]).tofile(path)
    print('mine:', len(planted), 'trees planted,', int((~keep).sum()), 'cleared')
