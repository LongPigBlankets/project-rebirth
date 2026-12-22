"""Bake mountain passes into a sparse 1 m terrain atlas and the 2 m movement graph."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, label, maximum_filter, maximum_filter1d
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, minimum_filter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

import geography as geo
import minescape
from forest import woodland
from pass_scenery import retaining_walls, road_field
from trails import CLIMBS, SEED, check_route, sample, smooth

# Surveyed approaches on opposite banks of the divide, both snapped to
# reachable guide nodes. Last three values bend the centreline in metres.
# region pair, rise, start, finish, lateral harmonics
PASSES = [
    (1, 2, 0.25, (3811, -3269), (3831, -2609), (-18.42, -44.15, -15.95)),
    (1, 2, 0.5, (11, -4629), (-549, -3529), (8.49, -33.52, -11.9)),
    (1, 2, 0.75, (551, -4389), (791, -3309), (52.72, -64.05, 7.34)),
    (1, 3, 0.25, (-1469, -3569), (-2129, -2929), (-8.4, -29.5, 46.45)),
    (1, 3, 0.5, (-3069, -4029), (-3049, -2609), (-4.84, 63.38, -0.05)),
    (1, 3, 0.75, (-1109, -3929), (-1849, -1969), (-66.16, -12.08, -58.83)),
    (2, 3, 0.25, (-1169, -429), (-1809, -849), (50.99, -39.99, -10.83)),
    (2, 3, 0.5, (-749, -3069), (-1389, -2329), (40.39, 16.16, 66.37)),
    (2, 3, 0.75, (-709, -1769), (-1509, -1949), (19.21, 74.44, 43.35)),
    (2, 4, 0.25, (-1309, 2771), (-1889, 2991), (-65.69, -63.81, 20.67)),
    (2, 4, 0.5, (-289, 3331), (-1609, 3391), (18.91, -54.88, -11.26)),
    (2, 5, 0.25, (291, 3751), (191, 4291), (5.21, 30.45, 72.64)),
    (2, 5, 0.5, (-189, 3711), (-529, 4311), (-68.75, -73.04, -7.1)),
    (2, 6, 0.25, (3471, 1811), (3391, 2691), (4.39, 47.8, 41.46)),
    (2, 6, 0.5, (4391, 1991), (4751, 2891), (-41.31, 33.12, -36.33)),
    (2, 6, 0.75, (3331, 1311), (2811, 2891), (-25.91, 20.65, 56.84)),
    (3, 4, 0.25, (-3789, 1031), (-3949, 1591), (31.01, -32.66, -72.02)),
    (3, 4, 0.5, (-3609, 971), (-3229, 1771), (5.48, -1.13, 67.97)),
    (4, 5, 0.25, (-2109, 4791), (-1509, 5211), (45.12, 69.44, 72.67)),
    (4, 5, 0.5, (-3509, 6051), (-3149, 6951), (70.07, 8.77, 50.75)),
    (4, 5, 0.75, (-1209, 3711), (-789, 4371), (-73.07, 52.73, 43.39)),
    (5, 6, 0.25, (371, 5451), (1611, 5251), (2.51, 74.71, 60.54)),
    (5, 6, 0.5, (351, 4731), (1451, 4991), (-62.53, 32.86, -7.84)),
    (5, 7, 0.25, (-1389, 9451), (-889, 9311), (-49.16, -74.49, 71.51)),
    (5, 7, 0.5, (-29, 6931), (851, 7071), (62.08, -74.54, -58.26)),
    (5, 7, 0.75, (-1669, 8371), (-789, 8471), (-12.73, -61.84, -19.05)),
    (6, 7, 0.25, (4311, 7891), (4171, 8391), (62.66, -41.31, -43.92)),
    (6, 7, 0.5, (1811, 5071), (1751, 5891), (-68.22, 38.7, -66.72)),
    (6, 7, 0.75, (4131, 7451), (3471, 7991), (-0.53, 3.05, -41.22)),
]
FOUR_LANES = {(1, 2), (2, 6), (4, 5)}
BLOCK = 64
OFFSET = np.array([5000, 10000])


def distances(path):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]


def at(path, arc, s):
    return np.stack([np.interp(s, arc, v) for v in path.T], axis=-1)


def round_line(points, radius):
    arc = distances(points)
    s = np.linspace(0, arc[-1], int(arc[-1]*2)+1)
    p = at(points, arc, s)
    # Linear extension preserves the exact tie-ins and the incoming heading.
    n = 8*radius
    extended = np.vstack([2*p[0]-p[1:n+1][::-1], p, 2*p[-1]-p[-n-1:-1][::-1]])
    return gaussian_filter1d(extended, 2*radius, axis=0)[n:-n]


def traverse(guide, ground, foot, level, lanes, rng, turns):
    """Fit one approach to the hillside. Both ends of the survey stay fixed."""
    arc = distances(guide)
    length = arc[-1]
    axis = (guide[-1]-guide[0])/np.linalg.norm(guide[-1]-guide[0])
    normal = np.array([-axis[1], axis[0]])
    # Search a band of contours for a continuous line with small cuts and
    # fills. A lateral step costs more on the wider, faster paved roads.
    stations = np.linspace(0, length, max(4, round(length/(48+6*lanes)))+1)
    offsets = np.arange(-90, 91, 5)
    candidates = at(guide, arc, stations)[:, None, :] + offsets[:, None]*normal
    error = sample(ground, candidates, 10) - np.interp(stations, [0, length], [foot, level])[:, None]
    step = offsets[:, None]-offsets
    cost = np.where(offsets == 0, 0., np.inf)
    parents = []
    for residual in error[1:]:
        score = cost[:, None] + step**2*(.003+.0015*lanes) + .014*abs(offsets)
        score[abs(step) > .94*(stations[1]-stations[0])] = np.inf
        parents.append(score.argmin(0))
        cost = score.min(0) + abs(residual)
    j = len(offsets)//2
    ids = [j]
    for parent in reversed(parents):
        j = parent[j]
        ids.append(j)
    # Vary the traverses across open slopes where multiple contours fit.
    lateral = offsets[ids[::-1]].astype(float)
    lateral[1:-1] += rng.uniform(-19, 19, len(stations)-2)
    points = at(guide, arc, stations) + lateral[:, None]*normal
    # On steep faces, compare a family of paired hairpins at different
    # heights, facing either way. Use the actual ground under each candidate
    # to choose the least disruptive cut, including the two return bends.
    if turns:
        best = np.inf
        radius = 19 if lanes == 1 else 29
        for _ in range(84):
            r, q = rng.uniform(.96, 1.29, 2)*radius
            extent = r+q+54
            if length < 2*extent+28:
                continue
            centre = rng.uniform(extent+14, length-extent-14)
            a, b = centre-extent, centre+extent
            side = rng.choice([-1, 1])
            left, right = rng.uniform(42, 82, 2)
            skew = rng.uniform(-.17, .17)
            phi = np.linspace(0, np.pi, 15)
            u = np.r_[a, a+31, centre-2*r+r*(1-np.cos(phi)), centre+q*(1-np.cos(phi)), b-31, b]
            v = np.r_[0, left*.28, left+r*np.sin(phi), -right-q*np.sin(phi), -right*.28, 0]
            # Rotate the switchback with the local slope instead of making
            # every cross-slope traverse parallel to its neighbours.
            ends = at(guide, arc, [a, b])
            forward = ends[1]-ends[0]
            forward /= np.linalg.norm(forward)
            across = np.array([-forward[1], forward[0]])*side
            bend = ends.mean(0) + (u-centre+skew*v)[:, None]*forward + v[:, None]*across
            route = np.vstack([points[stations < a-28], bend, points[stations > b+28]])
            route[0], route[-1] = guide[0], guide[-1]
            distance = distances(route)
            s = np.linspace(0, distance[-1], 130)
            p = at(route, distance, s)
            target = foot+(level-foot)*s/distance[-1]
            natural = sample(ground, p, 10)
            delta = abs(natural-target)
            score = delta.mean()+.28*delta.max()+.65*np.mean(abs(np.diff(natural)))
            if score < best:
                best, chosen = score, route
        if best < np.inf:
            points = chosen
    return round_line(points, 10 if lanes == 1 else 17 if lanes == 2 else 27)


def profile(start, end, bends, fraction, ground, peaks, lanes, number):
    axis = np.subtract(end, start)
    length = np.linalg.norm(axis)
    steps = int(np.ceil(length / 20))
    t = np.linspace(0., 1., steps * 60 + 1)
    shift = sum(a * w * np.sin(np.pi * k * t)
                for k, (a, w) in enumerate(zip(bends, [1, .73, .47]), 1))
    line = start + t[:, None]*axis + shift[:, None]*np.array([-axis[1], axis[0]])/length
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    h = sample(ground, line[::steps], 10)
    top = h.argmax() * steps
    peak = sample(peaks, line[top:top+1], 10)[0]
    base = (h[0] + h[-1]) * .5
    level = round(base + fraction*(peak-base), 2)
    rng = np.random.default_rng(SEED+100+number)
    # Keep the broadest motor roads flowing. Place the hairpins on the
    # longer flank, and on both sides of the long high dirt passes.
    halves = [line[:top+1], line[top:][::-1]]
    lengths = [arc[top], arc[-1]-arc[top]]
    routes = []
    for i, flank in enumerate(halves):
        turns = (lanes == 1 and (i == np.argmax(lengths) or
                 (fraction == .75 and lengths[i] > 430))) or (
                 lanes == 2 and lengths[i] > 500 and i == np.argmax(lengths))
        routes.append(traverse(flank, ground, h[-i], level, lanes, rng, turns))
    combined = np.vstack([routes[0][:-1], routes[1][::-1]])
    summit = distances(combined)[len(routes[0])-1]
    line = round_line(combined, 8 if lanes == 1 else 14)
    top = round(summit*2)
    arc = distances(line)
    # Ease into both approaches and round the summit over the last 12 m.
    run = np.where(arc < arc[top], arc, arc[-1]-arc)
    span = np.where(arc < arc[top], arc[top], arc[-1]-arc[top])
    foot = np.where(arc < arc[top], h[0], h[-1])
    s = run - 6 + np.maximum(0, 12-run)**2/24 - np.maximum(0, 12+run-span)**2/24
    height = foot + (level-foot)*s/(span-12)
    # Pull shallow approaches towards the existing hillside. Bound the
    # correction by the grade headroom on each half of the climb.
    natural = gaussian_filter1d(sample(ground, line, 10), 66)
    for section in [slice(0, top+1), slice(top, None)]:
        u = s[section]/(span[section]-12)
        correction = np.sin(np.pi*u)**2 * (natural[section]-height[section])
        slope = np.diff(height[section])/np.diff(arc[section])
        change = np.diff(correction)/np.diff(arc[section])
        weight = np.min((.20-abs(slope))/np.maximum(abs(change), 1e-6))
        height[section] += np.clip(weight, 0, .8)*correction
    height = np.minimum(height, level)
    assert level > max(h[0], h[-1]) and np.max(abs(np.diff(height)/np.diff(arc))) < .21, number
    tangent = np.gradient(line, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    crest = (np.floor(line[top]/2)*2+1).astype(int)
    info = dict(start=start, goal=end, crest=crest.tolist(), level=level, peak=round(peak, 2),
                base=round(base, 2), metres=round(arc[-1]), fraction=fraction,
                bearing=np.round(tangent[top], 5).tolist())
    # Keep a compact survey trace for tools. Gameplay uses the tile graph.
    # Locate a bend for the in-game survey. Face the climb from downhill.
    span = 80 if lanes == 1 else 108
    change = (tangent[2*span:]*tangent[:-2*span]).sum(1)
    bend = int(change.argmin()+span)
    facing = tangent[bend]*(1 if bend > top else -1)
    info['bend'] = np.round(line[bend], 2).tolist()
    info['facing'] = np.round(facing, 5).tolist()
    info['line'] = np.rint(at(line, arc, np.linspace(0, arc[-1], round(arc[-1]/6)+1))).astype(int).tolist()
    return info, line, tangent, arc, height


def passing_bays(path, arc, direction, height, ground):
    """Pick sight lines near each 200 m mark. Avoid tight bends and cliffs."""
    curvature = np.linalg.norm(np.gradient(direction, arc, axis=0), axis=1)
    grade = abs(np.gradient(height, arc))
    exposure = abs(height-sample(ground, path, 10))
    # Evaluate the full bay, including the start of the entry taper.
    cost = maximum_filter1d(2400*curvature + 120*grade + exposure, 85)
    n = max(3, round(arc[-1]/200))
    bays = []
    for target in np.linspace(0, arc[-1], n+1)[1:-1]:
        distance = abs(arc-target)
        pick = np.argmin(np.where(distance <= 45, cost+.28*distance, np.inf))
        bays.append(arc[pick])
    # Widen to 10 m for 36 m with 16 m tapers. The ends flare as well
    # so a waiting pickup at an entrance leaves the exit lane free.
    stations = np.array([0., *bays, arc[-1]])
    distance = np.min(abs(arc[:, None]-stations), axis=1)
    flare = smooth(34, 18, distance)
    # A gate releases only after the incoming vehicle has fully entered
    # the wider section. The load is reconstructed from positions on load.
    sections = np.where(distance < 12, 0, 1+np.searchsorted(bays, arc))
    return np.searchsorted(arc, bays), flare, sections


def plant_shoulder(props, rng, p, level, rock, weight, distance):
    """Set small groups of firs and broken rock into the new embankments."""
    height = rock + (np.rint(level*100)*.01-rock)*(weight/255.)
    grade = np.hypot(*np.gradient(height))
    clear = (weight > 24) & (distance > 1.4) & (distance < 18)
    # A margin on all four sides keeps adjacent blocks independent.
    clear[:3] = clear[-3:] = clear[:, :3] = clear[:, -3:] = False
    candidates = np.argwhere(clear & (grade < .85))
    if not len(candidates):
        return
    for j, i in candidates[rng.choice(len(candidates), 1+len(candidates)//240)]:
        tree = rng.random() < .56 and grade[j, i] < .55 and height[j, i] < 128
        for k in range(rng.integers(3, 8)):
            z, x = (j, i) if k == 0 else np.rint([j, i]+rng.normal(0, 5, 2)).astype(int)
            if not (0 <= z <= BLOCK and 0 <= x <= BLOCK and clear[z, x]):
                continue
            if tree and (grade[z, x] > .55 or height[z, x] >= 128):
                continue
            if grade[z, x] > 1.1:
                continue
            size = rng.uniform(.46, 1.04) if tree else -rng.uniform(.4, 2.3)
            if distance[z, x] < 1 + (3.7*size if tree else -size):
                continue
            props.append([int(p[z, x, 0]), round(height[z, x], 4), int(p[z, x, 1]), round(size, 3)])
            clear[z-3:z+4, x-3:x+4] = False


def pass_profiles(ground):
    peaks = maximum_filter(ground, 43)
    for number, (a, b, frac, start, end, bends) in enumerate(PASSES, len(CLIMBS)):
        lanes = (4 if (a, b) in FOUR_LANES else 2) if frac == .25 else 1
        info, path, direction, arc, heights = profile(start, end, bends, frac, ground, peaks, lanes, number)
        info.update(regions=[a, b], lanes=lanes)
        yield info, path, direction, arc, heights


def saddles():
    # Align the narrowest part with one 20 m guide cell. The short axis
    # follows the divide. Keep the rest of the existing valley curved.
    for x, z, _ in geo.PASSES:
        ridge = next(points for kind, points in geo.RANGES if (x, z) in points)
        i = ridge.index((x, z))
        dx, dz = np.subtract(ridge[i+1], ridge[i-1])
        axis = int(abs(dx) >= abs(dz))
        yield np.array([x, z])//20*20+10, axis


def approaches(surface, rock, water, fords):
    # Trace branches back to broad, open ground on the original guide.
    # Otherwise a shoulder can wrap around its own portal and isolate it.
    gradient = np.maximum.reduce([maximum_filter(surface, k)-minimum_filter(surface, k)
                                  for k in [(1, 3), (3, 1)]])
    usable = ((rock < .004) & ((water > 16) | (fords > .72)) & (gradient < 3.7))[1::2, 1::2]
    linked, _ = label(usable)
    usable = linked == linked[500, 250]
    clearance = distance_transform_edt(usable)
    cells = np.arange(usable.size).reshape(usable.shape)
    pairs = []
    for neighbours in (np.s_[1:, :], np.s_[:, 1:]):
        right = cells[neighbours]
        left = cells[:right.shape[0], :right.shape[1]]
        keep = usable.ravel()[left] & usable.ravel()[right]
        pairs.append(np.stack((left[keep], right[keep])))
    a, b = np.hstack(pairs)
    weight = 1+6/(1+clearance.ravel()[a]+clearance.ravel()[b])
    graph = csr_matrix((weight, (a, b)), shape=(usable.size, usable.size))
    # Minimise the distance to a broad patch, preferring the centre of a gap.
    _, prev, _ = dijkstra(graph, indices=cells[clearance > 12], directed=False,
                          min_only=True, return_predecessors=True)
    reserved = np.zeros(surface.shape, bool)
    def trace(i, parents):
        while i >= 0:
            row, col = divmod(i, usable.shape[1])
            reserved[2*row+1, 2*col+1] = True
            i = parents[i]
    for _, _, _, start, end, _ in PASSES:
        for p in [start, end]:
            x, z = (p+OFFSET)//20
            trace(cells[z, x], prev)
    for p, axis in saddles():
        x, z = (p+OFFSET)//20
        distance, parents = dijkstra(graph, indices=cells[z, x], directed=False,
                                     limit=105, return_predecessors=True)
        vz, vx = np.indices(usable.shape)
        along, side = (vx-x, vz-z)[::1-2*axis]
        for sign in [-1, 1]:
            score = distance.reshape(usable.shape)+abs(side)*.2
            score[(along*sign < 12) | (clearance < 5)] = np.inf
            assert np.isfinite(score.min()), p
            target = score.argmin()
            trace(target, parents)
            trace(target, prev)
    return distance_transform_edt(~reserved)*10


def shape_divides(surface, rock, water, fords, folder):
    """Extend irregular shoulders into low spots along the surveyed crossings."""
    # Survey first. Applying the cuts or the new spurs to this field would
    # move the very contours which selected the approaches in the first place.
    ground = np.rint(surface*100).astype('<i4')
    ground.tofile(folder/'survey.bin')
    rng = np.random.default_rng(SEED+500)
    apron = np.zeros_like(surface)
    clearance = approaches(surface, rock, water, fords)
    limit = smooth(26, 96, water)*smooth(28, 86, clearance)
    z, x = np.indices(surface.shape)*10
    z -= 10000
    x -= 5000

    def box(p, radius):
        j, i = (p+OFFSET)//10
        n = radius//10
        return np.s_[max(0, i-n):i+n+1, max(0, j-n):j+n+1]

    def protect(p, inner, outer):
        area = box(np.array(p), outer+20)
        r = np.hypot(x[area]-p[0], z[area]-p[1])
        limit[area] *= smooth(inner, outer, r)

    # Preserve the individual climbing sites, buildable shelves and road
    # mouths. Reserve room to approach each mouth from the surrounding land.
    for _, goal, start, *_ in CLIMBS:
        protect((np.array(goal)+start)//2, 173, 245)
    for cx, cz, rx, rz, _ in geo.PLATEAUS:
        protect([cx, cz], int(min(rx, rz)*.33), int(min(rx, rz)*.57))
    for info, path, direction, arc, heights in pass_profiles(ground*.01):
        for end in (info['start'], info['goal']):
            protect(end, 31, 104)
        # Overlapping tilted lobes on alternate sides form spurs that
        # meet the divide, with the road cutting across their lower faces.
        for i in np.searchsorted(arc, np.arange(48, arc[-1]-24, 78)):
            tangent = direction[i]
            normal = tangent[::-1]*[-1, 1]
            centre = path[i]+normal*rng.uniform(-65, 65)
            area = box(centre.astype(int), 320)
            dx, dz = x[area]-centre[0], z[area]-centre[1]
            along = dx*tangent[0]+dz*tangent[1]
            across = dx*normal[0]+dz*normal[1]
            radius = np.hypot((along+rng.uniform(-.55,.55)*across)/rng.uniform(108, 176),
                              across/rng.uniform(145, 255))
            mass = (1-smooth(0, 1, radius))*rng.uniform(.53, 1.)
            apron[area] = np.maximum(apron[area], mass)

    # Bring both sides of each old low notch in to meet the wreckage.
    # The walkable floor is 20 m wide at the pinch and fans out on either side.
    for centre, axis in saddles():
        area = box(centre, 680)
        u, v = (x[area]-centre[0], z[area]-centre[1])[::1-2*axis]
        width = 10+95*smooth(28, 230, abs(u))
        opening = smooth(width, width+96, abs(v))
        spur = (1-smooth(18, 185, abs(u)))*(1-smooth(190, 540, abs(v)))
        # At the choke only the centre guide cell must remain open.
        neck = 1-smooth(22, 68, abs(u))
        limit[area] = np.maximum(limit[area], neck*smooth(26, 96, water[area]))
        apron[area] = np.maximum(apron[area], spur)
        limit[area] *= opening+(1-opening)*smooth(75, 196, abs(u))
        # Flatten the short salvage area without shifting the rest of the pass.
        floor = 1-smooth(15, 50, np.hypot(u, v))
        surface[area] += floor*(surface[(centre[1]+10000)//10, (centre[0]+5000)//10]-surface[area])

    folds = gaussian_filter(rng.normal(size=surface.shape), 4)*12
    ribs = gaussian_filter(rng.normal(size=surface.shape), 1.6)*5
    mass = gaussian_filter(apron, 1.4)*limit*np.clip(.90+.19*folds+.08*ribs, .5, 1.22)
    # Blend into pre-existing peaks without lifting the summits twice.
    rise = np.maximum(0, mass*98-160*rock)
    surface += rise
    rock[:] = np.maximum(rock, mass*.54*smooth(3, 12, rise))
    for centre, axis in saddles():
        area = box(centre, 80)
        u, v = (x[area]-centre[0], z[area]-centre[1])[::1-2*axis]
        # The 10 m samples either side of the floor need to be solid
        # before interpolating at 2 m. Otherwise walkers can skirt the pile.
        ledge = (1-smooth(10, 52, abs(u)))*smooth(10, 40, abs(v))
        ledge *= 1-smooth(40, 75, abs(v))
        rock[area] = np.maximum(rock[area], ledge*.18)
        surface[area] += 14*ledge


def wreckage(path, distance, tiles, width, ident, road=-1):
    """Place abandoned traffic by distance along the actual road. One
    jackknifed vehicle closes the centre, with queues backing up both ways."""
    rng = np.random.default_rng(SEED+ident)
    centre = at(path, distance, 0.)
    lanes = 4 if width > 10 else 2
    count = int(rng.integers(30, 51))
    vehicles = []
    verge_cars = 6 if count < 40 else 8
    queue = min(count, 50-verge_cars)

    def park(kind, station, lane, angle, burnt, verge=False):
        tangent = at(path, distance, station+1)-at(path, distance, station-1)
        tangent /= np.linalg.norm(tangent)
        point = at(path, distance, station)+lane*tangent[::-1]*[1, -1]
        yaw = np.arctan2(*tangent)+angle
        vehicles.append(dict(kind=kind, destroyed=bool(burnt), verge=verge, yaw=round(yaw, 5),
                             point=np.round(point, 3).tolist()))
        return tangent

    direction = park('lorry' if lanes == 4 else 'pickup', 0, 0,
                     rng.choice([-1, 1])*np.pi/2+rng.uniform(-.07, .07), True)
    # Fill every lane independently. Keep a little more room for the
    # inside of a bend and vary both the heading and the following gap.
    limits = []
    for side, number in [(-1, queue//2), (1, (queue-1)//2)]:
        ends = rng.uniform(3.52, 4.57, lanes)
        for j in range(number):
            lane = int(ends.argmin())
            kind = 'lorry' if j == lanes else rng.choice(['car', 'pickup', 'lorry'], p=[.72,.21,.07])
            length = {'car': 4.6, 'pickup': 5.45, 'lorry': 7.4}[kind]
            offset = (lane-(lanes-1)/2)*3.5+rng.uniform(-.17, .17)
            station = side*(ends[lane]+length*.5)
            burnt = j == 1 or (j > 1 and rng.random() < (.6 if j < 8 else .33))
            yaw = rng.uniform(-.33, .33) if j < lanes and kind=='car' else np.clip(rng.normal(0, .115), -.18, .18)
            if kind == "lorry":
                yaw *= .075
                offset = (lane-(lanes-1)/2)*3.5
            if offset < 0: yaw += np.pi
            park(kind, station, offset, yaw, burnt)
            ends[lane] += length+rng.uniform(1.18, 1.93)
        limits.append(side*ends.max())
    # A broken line of cars and collapsed barriers pins both edges against
    # the rock. Reserve space between each pair of angled cars for rubble.
    debris = []
    scatter = np.random.default_rng(SEED+ident+1000)
    for side in [-1, 1]:
        parked = np.linspace(limits[0]+6, limits[1]-6, verge_cars//2)
        parked += rng.uniform(-2, 2, len(parked))
        for j, s in enumerate(parked):
            if abs(s) < 5: s = 5 if s >= 0 else -5
            parked[j] = s
            yaw = rng.choice([-1, 1])*rng.uniform(.55, 1.08)+rng.choice([0., np.pi])
            park('car', s, side*(width/2+1.71), yaw, (j+side)%3 != 0, True)
        stations = np.arange(limits[0]+1.5, limits[1]-1.4, 2.4)
        for s in stations+scatter.uniform(-.74, .74, len(stations)):
            if np.min(abs(parked-s)) < 3.4: continue
            tangent = at(path,distance,s+1)-at(path,distance,s-1)
            tangent /= np.linalg.norm(tangent)
            offset = rng.uniform(.56,1.58)+scatter.uniform(-.67,1.04)
            yaw = np.arctan2(*tangent)+rng.uniform(-.61,.61)
            size = rng.uniform(.76, 2.05) if rng.random()<.53 else -rng.uniform(.72,1.21)
            # Set boulder clusters back from the edge stripe. The renderer
            # also fits each rotated mesh to the precise local road width.
            if size > 0:
                offset = 2.04+.4*offset
            point = at(path,distance,s)+side*tangent[::-1]*[1,-1]*(width/2+offset)
            debris.append([*point, yaw, size])
    assert 30 <= len(vehicles) <= 50 and distance[0] < limits[0]-16 and distance[-1] > limits[1]+16
    # Use the same stations for collision, picking and loading points.
    centres = tiles*2+1
    nearest = cKDTree(path).query(centres)[1]
    s = distance[nearest]
    # Include the shoulder even where the road is narrower than the
    # accessible terrain. Keep the underlying rock mask after clearance.
    strip = path[(distance >= limits[0]) & (distance <= limits[1])]
    along = np.gradient(strip,axis=0)
    across = along[:, ::-1]*[1,-1]/np.linalg.norm(along,axis=1)[:,None]
    offsets = np.arange(-width/2-4., width/2+4.01, .5)
    shoulder = strip[:,None,:]+across[:,None,:]*offsets[None,:,None]
    footprint = np.unique(np.vstack([tiles[(s >= limits[0]) & (s <= limits[1])],
                                     (shoulder.reshape(-1,2)//2).astype(int)]), axis=0)
    def stops(extra):
        targets = at(path, distance, limits+np.array([-extra, extra]))
        return [tiles[np.argmin(((centres-p)**2).sum(1))].tolist() for p in targets]
    spine = at(path, distance, np.linspace(*limits, int(np.ceil(np.ptp(limits)/6))+1))
    return dict(id=ident, centre=centre.tolist(), direction=direction.tolist(), width=width,
                road=road, tiles=footprint.tolist(), doors=stops(3), docks=stops(16),
                vehicles=vehicles, debris=np.round(debris, 3).tolist(), spine=np.round(spine, 3).tolist())


def low_crossings():
    sites = []
    for number, (centre, axis) in enumerate(saddles()):
        step = np.eye(2, dtype=int)[axis]
        cells = np.indices((90, 10)).reshape(2, -1).T-[45, 5]
        cells = centre//2+cells[:, ::1-2*axis]
        distance = np.arange(-90, 91)
        path = centre+step*distance[:, None]
        sites.append(wreckage(path, distance, cells, 15.5, 200+number))
    return sites


def saddle_roads(blocks, table, grid, ground, relief):
    """Pave the low saddles inside the existing road atlas. Use the actual
    floor height so that the road stays open to every mode after salvage."""
    for number, (centre, axis) in enumerate(saddles()):
        lo = (centre+OFFSET-92)//BLOCK
        hi = (centre+OFFSET+92)//BLOCK
        for x, z in np.ndindex(*(hi-lo+1)):
            x, z = x+lo[0], z+lo[1]
            p = grid+np.array([x, z])*BLOCK-OFFSET
            u, v = np.moveaxis(p-centre, 2, 0)[::1-2*axis]
            bend = 2*np.sin(u/21+number)*smooth(48, 90, abs(u))
            verge = abs(v-bend)
            weight = smooth(90, 68, abs(u))*smooth(16, 12, verge)
            weight = np.rint(255*weight).astype('u1')
            write = weight > 0
            if not write.any():
                continue
            data = blocks.setdefault((x, z), np.zeros((BLOCK+1, BLOCK+1, 4), 'u1'))
            assert not data[write, 3].any() and table[z, x, 2] in (0, 4)
            table[z, x, 2:] = [4, 255]
            floor = p.astype(float)
            floor[..., 1-axis] -= .57*(v-np.clip(v, -9., 9.))
            height = sample(ground, floor, 10)+.5*(sample(relief, floor, 5)-128)
            cm = np.rint(height[write]*100).astype(int)
            data[write, 0] = cm & 255
            data[write, 1] = cm >> 8
            data[write, 2] = np.clip(np.rint(128+10*(v-bend)), 1, 255)[write]
            data[write, 3] = weight[write]


def pack(blocks, table):
    cols = int(np.ceil(np.sqrt(len(blocks))))
    atlas = np.zeros((cols*(BLOCK+1), cols*(BLOCK+1), 4), 'u1')
    for i, ((x, z), data) in enumerate(blocks.items()):
        u, v = i%cols, i//cols
        table[z, x, :2] = u, v
        row, col = v*(BLOCK+1), u*(BLOCK+1)
        atlas[row:row+BLOCK+1, col:col+BLOCK+1] = data
    return atlas


def bake_passes(folder, habitat=None):
    field = np.fromfile(folder/'world.bin', 'u1').reshape(-1, 1001, 4)[1:]
    ground = (field[..., 0] + 256.*field[..., 1])*.01 - 16
    original = np.fromfile(folder/'survey.bin', '<i4').reshape(ground.shape)*.01
    relief = np.fromfile(folder/'relief.bin', 'u1').reshape(-1, 2001, 2)[..., 0]
    regions = np.fromfile(folder/'regions.bin', 'u1').reshape(-1, 1001)
    blocked = np.zeros((1130, 500), bool)
    for x, z, n in np.fromfile(folder/'guide.bin', '<i4').reshape(-1, 3):
        blocked[z, x:x+n] = True
    grid = np.indices((BLOCK+1, BLOCK+1))[::-1].transpose(1, 2, 0)
    table = np.zeros((354, 157, 4), 'u1')
    blocks, routes, tiles = {}, [], []
    banks = np.zeros(regions.shape, bool)
    props = []
    sites = low_crossings()
    surveys = []
    for number, (info, path, direction, arc, heights) in enumerate(pass_profiles(original), len(CLIMBS)):
        start, end = info['start'], info['goal']
        a, b = info['regions']
        lanes = info['lanes']
        rng = np.random.default_rng(SEED+number)
        for point, district in [(start, a), (end, b)]:
            x, z = (point + OFFSET)//20
            assert not blocked[z, x] and regions[2*z+1, 2*x+1] == district, (number, point)
        half = {1: 2.25, 2: 4.25, 4: 7.75}[lanes]
        if lanes == 1:
            bays, flare, sections = passing_bays(path, arc, direction, heights, ground)
            info['bays'] = np.round(path[bays], 2).tolist()
        else:
            info['bays'] = []
        widths = half+2.75*flare if lanes == 1 else np.full(len(arc), half)
        surveys.append((path, direction, arc, widths, arc[heights.argmax()] if lanes > 1 else None))
        slope = np.gradient(heights, arc)
        routes.append(info)
        assert sample(field[..., 2], path, 10).min() > 150
        tree = cKDTree(path)
        rows = []
        lo, hi = (path.min(0)+OFFSET-72)//BLOCK, (path.max(0)+OFFSET+72)//BLOCK
        for x, z in np.ndindex(*(hi-lo+1).astype(int)):
            x, z = x+int(lo[0]), z+int(lo[1])
            origin = np.array([x, z])*BLOCK-OFFSET
            if tree.query(origin+BLOCK/2)[0] > 72+BLOCK*.71:
                continue
            p = grid+origin
            d, idx = tree.query(p)
            if d.min() > 72:
                continue
            delta = p-path[idx]
            normal = direction[idx, ::-1]*[-1, 1]
            lateral = (delta*normal).sum(-1)
            along = (delta*direction[idx]).sum(-1)
            # Blend back to bedrock at the foot of each ramp. Smoothly
            # widen the cut through taller rock without trimming the ridge
            # across an entire rectangular heightmap.
            level = heights[idx] + slope[idx]*np.clip(along, -.25, .25)
            radius = widths[idx]
            rock = sample(ground, p, 10) + .5*(sample(relief, p, 5)-128)
            width = np.where(rock > level, .57, 1.14)
            cut = np.minimum(71, radius+10+width*np.abs(rock-level))
            alpha = smooth(cut, radius+1.4, d) * smooth(7, .75, abs(along))
            reserve = np.zeros_like(d)
            if lanes > 1:
                # Cut a level shoulder for the overturned cars at the top.
                reserve = smooth(111, 90, abs(arc[idx]-arc[heights.argmax()]))
                alpha = np.maximum(alpha, reserve*smooth(radius+10, radius+4.2, d))
            alpha *= smooth(129, 148, sample(field[..., 2], p, 10))
            weight = np.rint(alpha*255).astype('u1')
            if not weight.any():
                continue
            # Close displaced banks on the underlying 10 m land mask.
            # The sparse road cells remain open. Keep both mouths clear.
            affected = (abs((level-rock)*alpha) > .5) & (arc[idx] > 16) & (arc[idx] < arc[-1]-16)
            affected &= (p[..., 0] % 10 == 0) & (p[..., 1] % 10 == 0)
            bx, bz = ((p[affected]+OFFSET)//10).T
            banks[bz, bx] = True
            plant_shoulder(props, rng, p, level, rock, weight, d-radius-reserve*5.)
            cm = np.rint(level*100).astype(int)
            # One shared row and column per block for bilinear filtering.
            key = (x, z)
            data = blocks.setdefault(key, np.zeros((BLOCK+1, BLOCK+1, 4), 'u1'))
            assert not np.any((data[..., 3] > 0) & (weight > 0))
            write = (d < 73) & (data[..., 3] == 0)
            data[write, 0] = cm[write] & 255
            data[write, 1] = cm[write] >> 8
            # Normalise the widened gravel bed into the same material
            # coordinates so tyre marks diverge and rejoin through each bay.
            painted = lateral*half/radius
            data[write, 2] = np.clip(np.rint(128+10*painted[write]), 1, 255)
            data[write, 3] = weight[write]
            if d.min() < 13:
                assert table[z, x, 2] in (0, lanes)
                table[z, x, 2] = lanes
            table[z, x, 3] = 255
            margin = .55 if lanes == 1 else 1.15
            cells = (d < radius-margin) & (abs(along) < .6) & (p[..., 0]%2 == 1) & (p[..., 1]%2 == 1)
            if not cells.any():
                continue
            assert (weight[cells] == 255).all(), (number, weight[cells].min())
            s = arc[idx[cells]]
            flags = 1 | 8 | (16 if lanes > 1 else 0) | 2*((s < 10) | (s > arc[-1]-10))
            # Direction in bits 6..9, centring cost in bits 10..14,
            # split lanes at a passing bay in bit 15. Bits 16+ name the
            # single-lane stretch, zero on open or fully divided ground.
            offset = lateral[cells]
            travel = direction[idx[cells]]*np.where(offset >= 0, 1, -1)[:, None]
            dx, dz = np.rint(travel).astype(int).T
            if lanes == 1:
                spread = flare[idx[cells]]
                part = sections[idx[cells]]
                assert part.max() < 64
                flags |= np.where(part == 0, 0, number*64+part)<<16
                flags |= (spread > .25).astype(int)<<15
                centre = 2.48*spread
                penalty = np.rint(abs(abs(offset)-centre)*6).astype(int)
            else:
                centre = np.where((lanes == 4) & (abs(offset) > 3.5), 5.25, 1.75)
                penalty = np.rint(abs(abs(offset)-centre)*3).astype(int)
            assert penalty.max() <= 31
            flags |= ((dx+1)<<6) | ((dz+1)<<8) | (penalty<<10)
            rows.append(np.column_stack((p[cells]//2, cm[cells], flags, np.full(len(s), number))))
        road = np.vstack(rows)
        check_route(road, start, end)
        info['gate'] = -1
        if lanes > 1:
            top = heights.argmax()
            # The guide chooses an entrance from the side of the wreck.
            # Reject a later bend crossing that plane for a second time.
            side = ((path-path[top])*direction[top]).sum(1)
            assert (side[:top] < 0).all() and (side[top+1:] > 0).all()
            info['gate'] = 300+10*a+b
            sites.append(wreckage(path, arc-arc[top], road[:, :2].astype(int),
                                  2*half, info['gate'], number-len(CLIMBS)))
        tiles.append(road)
    saddle_roads(blocks, table, grid, ground, relief)
    atlas = pack(blocks, table)
    wall_index = retaining_walls(folder, surveys, sites, props, ground, relief, table, atlas)
    woodland(folder, field, ground, relief, table, atlas, wall_index, habitat)
    # The mine comes last. Its roads and trees must not reroll the regional ones.
    minescape.lay_roads(blocks, table, folder/'mine_base.npy', ground, relief, BLOCK)
    atlas = pack(blocks, table)
    minescape.grove(folder, field, ground, relief, table, atlas, road_field)
    # The packer applies these indices to a copy, keeping repeat bakes
    # independent of whether a previous version of the roads was present.
    np.flatnonzero(banks).astype('<i4').tofile(folder/'pass_banks.bin')
    atlas.tofile(folder/'pass_map.bin')
    table.tofile(folder/'pass_lookup.bin')
    road_tiles = np.vstack(tiles).astype('<i4')
    road_tiles.tofile(folder/'pass_tiles.bin')
    # The coarse guide predates the road cuts. Do not send an approach
    # through a displaced bank or across the middle of a single-track leg.
    # Preserve each portal and let the fine search follow the actual bends.
    avoid = maximum_filter(banks, 3)[1::2, 1::2]
    x, z = ((road_tiles[:, :2]*2+OFFSET)//20).T
    avoid[z, x] = True
    portals = np.vstack([(r['start'], r['goal']) for r in routes])
    x, z = ((portals+OFFSET)//20).T
    avoid[z, x] = False
    components, _ = label(~(blocked | avoid))
    main = components[500, 250]
    assert main and (components[z, x] == main).all(), portals[components[z, x] != main]
    closed = np.pad((components != main).astype(np.int8), ((0, 0), (1, 1)))
    row, begin = np.where(np.diff(closed) == 1)
    _, end = np.where(np.diff(closed) == -1)
    np.stack([begin, row, end-begin], 1).astype('<i4').tofile(folder/'pass_guide.bin')
    # Also label the dry land available with every low saddle closed.
    # Openings are merged dynamically as individual wrecks are salvaged.
    isolated = components == main
    for centre, _ in saddles():
        x, z = (centre+OFFSET)//20
        assert isolated[z, x], centre
        isolated[z, x] = False
    parts, count = label(isolated)
    assert count < 256
    parts.astype('u1').tofile(folder/'pass_groups.bin')
    (folder/'passes.json').write_text(json.dumps(dict(size=len(atlas), routes=routes, props=props, sites=sites), indent=2))
    print(len(props), 'props,', len(routes), 'passes,', sum(r['metres'] for r in routes), 'metres,',
          sum(map(len, tiles)), 'tiles, atlas', len(atlas))


if __name__ == '__main__':
    bake_passes(Path(sys.argv[1]))
