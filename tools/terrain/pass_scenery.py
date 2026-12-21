"""Static roadside masonry and rockfall on the displaced mountain surface."""
import json

import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

from trails import sample, smooth


def road_field(points, table, atlas):
    """Match the one-metre atlas lookup and interpolation in outer_land."""
    local = points+[5000, 10000]
    x, z = (local//64).astype(int).T
    address = table[z, x]
    u, v = (address[:, :2].astype(float)*65+local % 64).T
    lo, hi, alpha = (map_coordinates(atlas[..., k], (v, u), order=1, output=float) for k in (0, 1, 3))
    return (lo+256*hi)*.01, alpha/255.*(address[:, 3] > 0)


def retaining_walls(folder, surveys, sites, props, ground, relief, table, atlas):
    """Fit short walls against rising ground, outside the traffic envelope."""
    rng = np.random.default_rng(781432)
    walls = []

    def surface(p):
        bed = sample(ground, p, 10)+.5*(sample(relief, p, 5)-128)
        level, mix = road_field(p, table, atlas)
        return bed+mix*(level-bed)

    def build(road, points, sides, rise):
        # The cap follows the grade. Bury the foundation and the back of
        # the fill, and return both ends into the bank.
        # Keep the cross section winding constant on both banks.
        dx, dz = points[-1]-points[0]
        if dx*sides[0, 1]-dz*sides[0, 0] < 0:
            points, sides, rise = points[::-1], sides[::-1], rise[::-1]
        base = surface(points)
        length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        taper = smooth(0, 8, np.minimum(length, length[-1]-length))
        high = np.clip(gaussian_filter1d(rise, 3)*.47, 2.65, 5.35)
        top = gaussian_filter1d(base, 2)+.42+(high-.42)*taper
        back = np.minimum(top-.21, surface(points+sides*4.8)-.75)
        # x, height of cap, z, foundation, uphill normal x/z, back of fill.
        rows = np.column_stack((points[:, 0], top, points[:, 1], base-.91, sides, back))
        # Groups of rockfall caught immediately behind the coping.
        rocks = []
        rubble = np.random.default_rng(16791+len(walls))

        def deposit(u, offset, size):
            # Interpolate the actual bench edges, including the grade
            # around corners. Smaller stones stay inset from the coping.
            j = np.searchsorted(length, u)
            t = (u-length[j-1])/(length[j]-length[j-1])
            row = rows[j-1]*(1-t)+rows[j]*t
            pt = row[[0, 2]]+row[4:6]*offset
            rocks.append([pt[0], row[1]-.34+.09*size, pt[1], size])

        at = rng.uniform(9, 15)
        while at < length[-1]-7:
            radius = rng.uniform(1.14, 2.)
            for shift, size in [(0, radius), (-1.46, radius*.55), (1.49, radius*.46)]:
                deposit(at+shift, .42+.73*size, size)
            for _ in range(8):
                deposit(at+rubble.uniform(-3., 3.), rubble.uniform(.81, 2.18), rubble.uniform(.21, .72))
            at += rng.uniform(13, 30)
        if not rocks: return
        walls.append(dict(road=road, rows=rows.round(4).ravel().tolist(),
                          rocks=np.round(rocks, 4).tolist()))

    for road, (path, direction, arc, width, crest) in enumerate(surveys):
        # Compare the two sides about every 2 m. Select the most exposed
        # sections first and keep breaks instead of lining an entire pass.
        path, direction, arc, width = (v[::4] for v in (path, direction, arc, width))
        turn = np.linalg.norm(np.gradient(direction, arc, axis=0), axis=1)
        available = (arc > 23) & (arc < arc[-1]-23)
        if crest is not None:
            available &= abs(arc-crest) > 98  # salvage queue and loading points
        candidates = []
        for sign in (-1, 1):
            side = direction[:, ::-1]*[-sign, sign]
            foot = path+side*(width[:, None]+2.85)
            rise = surface(foot+side*8.4)-surface(foot)
            exposure = gaussian_filter1d(rise, 5)
            # Tight inside corners can turn the offset curve back on itself.
            valid = available & (turn*(width+8) < .66) & (rise > 5.) & (exposure > 6.6)
            splits = np.flatnonzero(np.diff(np.r_[False, valid, False]))
            for lo, hi in splits.reshape(-1, 2):
                if hi-lo < 15: continue
                for start in range(lo, hi-14, 65):
                    stop = min(hi, start+65)
                    n = min(stop-start, int(rng.integers(20, 52)))
                    peak = start+exposure[start:stop].argmax()
                    first = int(np.clip(peak-n//2, start, stop-n))
                    score = exposure[peak]+rng.uniform(-.55, .55)
                    candidates.append((score, first, first+n, foot, side, rise))
        ends = []
        for _, lo, hi, foot, side, rise in sorted(candidates, key=lambda r: -r[0]):
            if any(lo < b+24 and hi > a-24 for a, b in ends): continue
            section = slice(lo, hi)
            build(road, foot[section], side[section], rise[section])
            ends.append((lo, hi))
            if len(ends) >= max(1, round(arc[-1]/240)): break

    # Low saddles have a wider shoulder occupied by abandoned vehicles.
    # Place the retaining face beyond both the wrecks and the work area.
    for site in sites:
        if site['road'] >= 0: continue
        axis = np.array(site['direction'])
        for sign in (-1, 1):
            side = axis[::-1]*[sign, -sign]
            u = np.arange(-rng.integers(10, 16), rng.integers(10, 16)+1)*2
            foot = site['centre']+u[:, None]*axis+13.6*side
            rise = surface(foot+side*8.4)-surface(foot)
            build(-site['id'], foot, np.broadcast_to(side, foot.shape), rise)

    # Exclude old shoulder firs and stones that would protrude through a
    # buttress or be buried in fill. Navigation and lane widths stay intact.
    rows = np.vstack([np.array(w['rows']).reshape(-1, 7) for w in walls])
    anchors = rows[:, [0, 2]]+rows[:, 4:6]*2.
    wall_index = cKDTree(anchors)
    distance = wall_index.query(np.array(props)[:, [0, 2]])[0]
    props[:] = [item for item, gap in zip(props, distance) if gap > 5.5]
    (folder/'pass_walls.json').write_text(json.dumps(walls))
    print(len(walls), 'retaining walls,', sum(len(w['rocks']) for w in walls), 'caught rocks')
    return wall_index
