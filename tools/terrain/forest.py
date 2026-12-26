"""Bake decorative trees against the final road cuts and displaced mountain surface."""
import json

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter, minimum_filter
from scipy.spatial import cKDTree

import geography as geo
from pass_scenery import road_field
from trails import sample, smooth

# Same species order as TreeLibrary. The valley keeps its own harvestable trees.
OAK, MAPLE, BIRCH, ELM, POPLAR, SPRUCE, FIR, PINE = range(8)
TREE_LIMIT = 1000.
SEED = 231208


def climate(field, ground):
    """Distance to the ridge, local relief, bank moisture and coastal exposure."""
    distance = distance_transform_edt(field[..., 3] < 143)*10.
    # A low hill inland can stand well above its neighbours. Use 360 m
    # of local relief instead of classifying the whole southern valley as hills.
    terrain = gaussian_filter(ground, 3)
    rise = maximum_filter(terrain, 37)-minimum_filter(terrain, 37)
    hill = smooth(9, 29, rise)*smooth(12, 32, terrain)
    bank = field[..., 2].astype(float)-128
    river = smooth(6, 19, bank)*(1-smooth(34, 126, bank))
    x = np.arange(-5000, 5001, 10)
    inland = np.arange(-10000, 12601, 10)[:, None]-geo.coast(x)
    return distance, hill, river, inland


def density(field, ground, relief):
    """Placement probability on the 10 m grid, interpolated between samples."""
    distance, hill, river, inland = climate(field, ground)
    x = np.arange(-5000, 5001, 10)
    z = np.arange(-10000, 12601, 10)[:, None]
    # Warp the contour lines at different wavelengths. Blend across each
    # threshold so trees never end abruptly on a single contour.
    wave = (5.8*np.sin(x/134+1.9*np.sin(z/169)) + 3.7*np.sin(z/79-x/183)
            + 1.8*np.sin(x/33+z/49))
    height = ground+.5*(relief[::2, ::2].astype(float)-128)
    contour = height+wave
    bands = (1.-.25*smooth(33, 47, contour)-.21*smooth(70, 90, contour)
             -.14*smooth(108, 132, contour)-.10*smooth(182, 218, contour))
    # Dense at the mountain foot. Keep open ground between the hills,
    # with independent ribbons of broadleaf forest along the water.
    reach = 760+140*np.sin(z/340+x/217)+75*np.sin(x/91-z/157)
    foot = (1-smooth(60, reach, distance))*(.14+.86*smooth(8, 23, contour))
    upland = np.maximum(foot, .56*hill)
    cover = .039+.92*upland*bands
    cover = np.maximum(cover, .44*river)
    # Break the bands into stands with open glades at two scales.
    rng = np.random.default_rng(SEED)
    points = np.stack(np.broadcast_arrays(x, z), axis=-1)
    def noise(step):
        a = rng.standard_normal((int(22600/step)+2, int(10000/step)+2))
        return sample(a, points, step)
    woods = noise(175)+.62*noise(48)+.29*np.sin(z/51+wave*.3)
    patch = .032+.968*smooth(-.7, .94, woods+.28*upland)
    coast = smooth(40, 210, inland)*(.085+.915*smooth(190, 1850, inland))
    return cover*patch*coast


def species(points, heights, bank, rng):
    # Related neighbours, interspersed with individual trees of other
    # species. The broadleaf mix gives way to fir and pine above 80 m.
    patch = sample(rng.normal(size=(380, 170)), points, 60)
    u = rng.random(len(points))
    mixed = np.select([u < .31, u < .51, u < .70, u < .85, u < .94],
                      [OAK, MAPLE, BIRCH, ELM, SPRUCE], default=PINE)
    mixed = np.where(patch > .62, OAK, np.where(patch < -.67, BIRCH, mixed))
    riverside = np.select([u < .35, u < .65, u < .84], [POPLAR, BIRCH, ELM], default=OAK)
    wet = rng.random(len(points)) > smooth(26, 94, bank)
    low = np.where(wet, riverside, mixed)
    evergreen = rng.random(len(points)) < smooth(37, 100, heights+patch*9)
    upland = np.where(rng.random(len(points)) < .52+.21*np.tanh(patch), FIR, PINE)
    return np.where((heights >= 100) | evergreen, upland, low)


def clear_crags(folder, points):
    # Test trunk positions against the actual axes of nearby rotated
    # cliff groups. Open shelves in between them remain available.
    spurs = np.fromfile(folder/'spurs.bin', '<f4').reshape(-1, 12)
    centre = spurs[:, [3, 11]]
    pairs = cKDTree(points).sparse_distance_matrix(cKDTree(centre), 36, output_type='ndarray')
    i, j = pairs['i'], pairs['j']
    delta = points[i]-centre[j]
    def inside(axis, margin):
        span = np.linalg.norm(axis, axis=1)
        return abs((axis*delta).sum(1)) < span*(margin*span+2.5)
    keep = np.ones(len(points), bool)
    keep[i[inside(spurs[:, [0, 8]][j], .71) & inside(spurs[:, [2, 10]][j], .88)]] = False
    return keep


def woodland(folder, field, ground, relief, table, atlas, wall_index, habitat=None):
    actual, surface = field, ground
    if habitat is not None:
        field = habitat
        ground = (field[..., 0]+256.*field[..., 1])*.01-16
    probability = density(field, ground, relief)
    rng = np.random.default_rng(SEED+1)
    groups = []
    # Sample in strips to keep temporary storage independent of forest size.
    for start in range(-9970, 12590, 600):
        z, x = np.mgrid[start:min(start+600, 12590):5, -4990:4990:5].reshape(2, -1)
        p = np.column_stack((x, z))+rng.uniform(-4., 4., (len(z), 2))
        groups.append(p[rng.random(len(p)) < sample(probability, p, 10)])
        # A small fraction of the upper bands is gentle enough to hold
        # roots. Try additional sites on those narrow, broken ledges.
        high = p[sample(ground, p, 10) > 95.]
        for low, high_limit in [(95., 135.), (150., 200.)]:
            q = high+rng.uniform(-4., 4., high.shape)
            chance = smooth(low, high_limit, sample(ground, q, 10))*sample(probability, q, 10)
            groups.append(q[rng.random(len(q)) < chance])
    p = np.vstack(groups)
    del groups
    x, z = p.T
    core = (abs(x-geo.CENTRE[0]) <= 509) & (abs(z-geo.CENTRE[1]) <= 509)
    samples = np.arange(-5000, 5001, 10)
    shore = np.interp(x, samples, geo.coast(samples))
    p = p[~core & (z-shore > 38) & (sample(field[..., 2], p, 10) > 136)]
    # Leave the centres of the buildable terraces and the six trail
    # patches to their own terrain and roadside decoration.
    for cx, cz, rx, rz, _ in geo.PLATEAUS:
        p = p[((p[:, 0]-cx)/rx)**2+((p[:, 1]-cz)/rz)**2 > .34**2]
    for cx, cz, rx, rz in geo.YARDS.values():
        p = p[(abs(p[:, 0]-cx) > rx+4) | (abs(p[:, 1]-cz) > rz+4)]
    for site in json.loads((folder/'trails.json').read_text()):
        p = p[np.abs(p-site['origin']-160).max(axis=1) > 166]
    p = p[wall_index.query(p)[0] > 6.]
    for offset in ([0, 0], [5, 0], [-5, 0], [0, 5], [0, -5]):
        p = p[road_field(p+offset, table, atlas)[1] < .001]

    def height(q):
        return sample(ground, q, 10)+.5*(sample(relief, q, 5)-128)
    def grade(p, radius):
        a, b = np.eye(2)*radius
        return np.hypot(height(p+a)-height(p-a), height(p+b)-height(p-b))/(2*radius)
    h = height(p)
    slope = np.maximum(grade(p, 1), grade(p, 4))
    keep = (h < TREE_LIMIT) & (slope < .65) & (rng.random(len(p)) > .38*smooth(.4, .65, slope))
    p, h, slope = p[keep], h[keep], slope[keep]
    keep = clear_crags(folder, p)
    p, h, slope = p[keep], h[keep], slope[keep]
    # Random priority avoids a preferred compass direction when thinning.
    near = cKDTree(p).query_pairs(3.9, output_type='ndarray')
    priority = rng.random(len(p))
    spaced = np.ones(len(p), bool)
    spaced[near[np.arange(len(near)), priority[near].argmin(axis=1)]] = False
    p, h, slope = p[spaced], h[spaced], slope[spaced]
    kind = species(p, h, sample(field[..., 2], p, 10)-128, rng)
    scale = rng.uniform(.64, 1.16, len(p))*(1.-.23*smooth(145, 320, h)-.14*slope)
    # Choose sites on the original survey so that widening a mouth cannot
    # reroll distant forests. The new floodplain extends well beyond the
    # wet edge, so check all surviving roots against the final surface.
    if habitat is not None:
        ground = surface
        h = height(p)
        keep = (h < TREE_LIMIT) & (sample(actual[..., 2], p, 10) > 136)
        keep &= np.maximum(grade(p, 1), grade(p, 4)) < .65
        p, h, kind, scale = p[keep], h[keep], kind[keep], scale[keep]
    # One Vector4 per tree. Store species in the integer part and half
    # the scale in the fractional part. See OuterScenery._woodland().
    data = np.column_stack((p[:, 0], h, p[:, 1], kind+scale*.5)).astype('<f4')
    data.tofile(folder/'woodland.bin')
    print(len(p), 'forest trees up to', round(h.max(), 1), 'm, species', np.bincount(kind))
