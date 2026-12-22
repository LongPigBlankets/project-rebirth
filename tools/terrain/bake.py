"""Build the Rebirth regional height and water field. Run from the Godot project root."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import binary_fill_holes, distance_transform_edt, gaussian_filter, label, map_coordinates, maximum_filter, minimum_filter, zoom
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

import geography as geo
import minescape
from access import survey
from estuaries import estuaries
from relief import bake_relief
from river_shoals import bake_shoals
from trails import bake_trails
from passes import bake_passes, shape_divides

STEP = 10
# The original drainage model ends at 10 km south. Terrain and navigation
# include the connected valleys at the foot of the southern range.
WATER_Z, WATER_X = np.mgrid[-10000:12601:STEP, -5000:5001:STEP]
BASIN = slice(0, 2001)
Z, X = WATER_Z[BASIN], WATER_X[BASIN]
rng = np.random.default_rng(geo.SEED)


def ramp(a, b, value):
    u = np.clip((value-a)/(b-a), 0., 1.)
    return u*u*(3-2*u)


def noise(scale):
    size = (1+round(20000/scale), 1+round(10000/scale))
    return zoom(rng.uniform(-1, 1, size), np.divide(X.shape, size), order=3)


def rim_axis(point):
    x,z = point
    if abs(x)==5000:
        return 1
    if z==10000:
        return 0
    return None


def trace(points, spacing, amplitude, bends=None, rerouted=0):
    """Bend segments without moving any authored junction, pass or river mouth."""
    knots = np.cumsum([0.] + np.linalg.norm(np.diff(points, axis=0), axis=1).tolist())
    # Clamp the derivative parallel to the rim at each contact. Fade the
    # small random bends out there so the long turn stays smooth.
    ends = ["natural", "natural"]
    for index, neighbor in [(0,1), (-1,-2)]:
        axis = rim_axis(points[index])
        if axis is not None:
            tangent = np.zeros(2)
            tangent[axis] = np.sign(points[neighbor][axis]-points[index][axis]) * (1 if index==0 else -1)
            ends[index] = (1, tangent)
    spline = CubicSpline(knots, points, bc_type=tuple(ends))
    s = np.linspace(0, knots[-1], int(knots[-1]/spacing)+1)
    phase = rng.uniform(-np.pi, np.pi, 3)
    if bends is not None:
        # Vary the wavelength, swing and number of bends between junctions.
        # Sample the spline at the exact junctions too, including the lake outlet.
        s = np.union1d(s, knots)
        controls, offsets = [0.], [0.]
        survey = bends
        for index, (start, end) in enumerate(zip(knots, knots[1:])):
            if index == 0 and rerouted:
                # Draw the replaced bends as before, then use a separate sequence.
                for span in np.linalg.norm(np.diff(geo.FORMER_HEAD, axis=0), axis=1):
                    count = max(1, round(span/survey.uniform(315, 850)))
                    survey.uniform(), survey.choice([-1, 1])
                    for _ in range(count):
                        survey.uniform(), survey.uniform(), survey.random()
                bends = np.random.default_rng([geo.SEED, 1312])
            elif index == rerouted:
                bends = survey
            span = end-start
            count = max(1, round(span/bends.uniform(315, 850)))
            scale = min(amplitude, .19*span/count)*bends.uniform(.26, 1.)
            if points[0] == geo.SOURCE and end <= knots[3]:
                scale = 0.
            sign = bends.choice([-1, 1])
            for i in range(count):
                controls.append(start + span*(i+bends.uniform(.35,.65))/count)
                offsets.append(sign*scale*bends.uniform(.6,1.25))
                if bends.random()<.82:
                    sign *= -1
            controls.append(end)
            offsets.append(0.)
        shift = CubicSpline(controls, offsets)(s)
        normal = spline(s, 1)[:, ::-1]*[1, -1]
        normal /= np.maximum(.01, np.linalg.norm(normal, axis=1))[:,None]
        # Small bends die out near shared points so tributaries meet exactly.
        weight = np.interp(s, knots, np.arange(len(knots)))
        shift += 9*np.sin(.021*s+phase[0])*np.sin(np.pi*weight)**2
        if points[0] == geo.SOURCE:
            shift *= ramp(knots[3],knots[4],s)
        return spline(s) + normal*shift[:,None], s, knots
    normal = spline(s, 1)[:, ::-1]*[1, -1]
    waves = sum(a*np.sin(s*f+p) for a, f, p in zip([1, .35, .12], [.012, .025, .053], phase))
    for end in (0,-1):
        if rim_axis(points[end]) is not None:
            waves *= ramp(520,1350,abs(s-s[end]))
    weight = np.interp(s, knots, np.arange(len(knots)))
    pos = spline(s) + normal*(waves*amplitude*np.sin(np.pi*weight)**2)[:, None]
    return pos, s, knots


def ranges():
    # Take the union of ridges with different widths. Using just the nearest
    # centreline would leave a sharp seam wherever a short spur joins a range.
    rough = 1+.21*noise(205)+.09*noise(84)
    ridge = np.zeros_like(X, float)
    slopes = np.zeros_like(ridge)
    gap = np.ones_like(ridge)
    for i, (kind, points) in enumerate(geo.RANGES):
        line, s, knots = trace(points, 6, 75)
        if kind == geo.DIVIDE:
            widths = 285 + 92*np.sin(.003*s+i) + 58*np.sin(.007*s+i*3)
            strength = 1.
        elif kind == geo.LINK:
            widths = 220 + 57*np.sin(.003*s+i) + 39*np.sin(.007*s+i*3)
            strength = .84
        else:
            widths = (212+48*np.sin(.005*s+i))*(1-.56*ramp(.2,1,s/knots[-1]))
            strength = 1-.82*ramp(0,1,s/knots[-1])
        # Let the shoulder narrow into the border belt over the final arc.
        for end in (0,-1):
            if rim_axis(points[end]) is not None:
                distance = abs(s-s[end])
                widths *= .39+.61*ramp(40,1030,distance)
                # The first 150 m should follow the wall before turning inland.
                direction = line[abs(distance-150).argmin()]-line[end]
                assert abs(direction[rim_axis(points[end])]) > 125, points[end]
        # The low notch runs across the ridge along its local normal.
        for x,z,radius in geo.PASSES:
            if (x,z) not in points:
                continue
            center = np.abs(s-knots[points.index((x,z))]).argmin()
            tangent = line[center+30]-line[center-30]
            tx,tz = tangent/np.linalg.norm(tangent)
            along = (X-x)*tx+(Z-z)*tz
            normal = (Z-z)*tx-(X-x)*tz
            notch = np.hypot((along+38*np.sin(normal/150))/radius,
                             np.maximum(0,abs(normal)-520)/300)
            gap = np.minimum(gap, ramp(.20,.86,notch))
        for begin in range(0,len(s),180):
            sub = line[begin:begin+180]
            x,z = np.maximum(0,np.floor((sub.min(axis=0)+[4050,9050])/STEP)).astype(int)
            right,bottom = np.ceil((sub.max(axis=0)+[5950,10950])/STEP).astype(int)+1
            win = np.s_[z:bottom,x:right]
            distance, k = cKDTree(sub).query(np.stack((X[win],Z[win]), -1))
            k += begin
            normalized = distance/(widths[k]*rough[win])
            weight = (1-ramp(0,1,normalized))*(strength if np.isscalar(strength) else strength[k])
            ridge[win] = np.maximum(ridge[win],weight)
            slopes[win] = np.maximum(slopes[win],1-ramp(0,2.2,normalized))
    return gaussian_filter(ridge*gap,1.1), gaussian_filter(slopes*(.35+.65*gap),2.5), ridge


def bank_waves(stations, width, ford, system, branch):
    """Give each bank a different sequence of scallops along the channel."""
    rng = np.random.default_rng([geo.SEED, 418, system, branch])
    swing = np.zeros((len(width), 2))
    for length, amplitude in [(380, .58), (155, .34), (76, .22), (44, .105)]:
        period = length*rng.uniform(.73, 1.35, 2)
        phase = rng.uniform(-np.pi, np.pi, 2)
        swing += amplitude*np.sin(stations[:, None]*(2*np.pi/period)+phase)
    # Preserve surveyed junctions, ford approaches and the future dam.
    scale = np.minimum(16., width*.34)*ramp(0, 65, stations)*ramp(0, 65, stations[-1]-stations)
    scale *= 1-maximum_filter(ford, 29)
    if system == 2 and branch == 0:
        scale *= ramp(1010, 1300, stations)
    return swing*scale[:, None]


def streams():
    lines, widths, stages, systems, shallows = [], [], [], [], []
    # Lower each connected tributary towards its own confluence, including reaches
    # flowing sideways or south. Interpolate the channels on a finer grid than the land.
    waves = []
    heads = {geo.APEX: .34}
    outlets, mouths = [], []
    for system, network in enumerate([geo.WEST, geo.EAST, geo.MAIN, geo.DELTA]):
        for n, (small, large, points) in enumerate(network):
            main = system == 2 and n == 0
            bends = np.random.default_rng([geo.SEED, system, n])
            swing = 47 if system == 3 else (182 if n == 0 else 122)
            line, s, knots = trace(points, 3, swing, bends, 4 if system == 0 and n == 0 else 0)
            if system == 3:
                # Mean tide through the outer marshes. The side channels meet at
                # the same elevation because stage depends on latitude here.
                stage = -.15 + .49*ramp(-8740, -7470, line[:, 1])
            else:
                if n == 0 and system < 2:
                    heads[points[-1]] = -.15
                # Leave the outer 350 m of each estuary at mean sea level.
                run = np.maximum(0, knots[-1]-s-(350 if n == 0 and system < 2 else 0))
                # The western river passes the settlement a few metres above
                # its floor, so it falls more gently below the first gap.
                fall = .0011 if n else (.00023 if system == 0 else .00053)
                stage = heads[points[-1]] + run*fall
                if system == 0 and n == 0:
                    stage += 4.5*(1-ramp(0, knots[2], s))
                if main:
                    # A steeper reach below the lake leads into the valley.
                    stage += 24*(1-ramp(knots[1],knots[3],s))
                    stage[:s.searchsorted(knots[1])] = np.interp(knots[1],s,stage)
                heads.update(zip(points, np.interp(knots, s, stage)))
            if system == 3 or (system < 2 and n == 0):
                wet = line[:,1] < geo.coast(line[:,0])
                if wet.any():
                    first = np.argmax(wet)
                    outlets.append((system, line[first].round().astype(int).tolist()))
                    direction = line[first]-line[first-28]
                    mouths.append((line[first], direction/np.linalg.norm(direction), large))
                    end = min(first+16, len(s))
                    line, s, stage = line[:end], s[:end], stage[:end]
            w = (small + (large-small)*(s/knots[-1])**.78)*(1+.09*np.sin(s*.019+n))
            if main:
                w = (small + (large-small)*(s/knots[-1])**.82 +
                     115*(1-ramp(25,580,s)) + ramp(720,1300,s)*(
                     7*np.sin(s*.004)+4*np.sin(s*.011)))
                assert w.min()>=60
                main_line = line
            if n and system != 3:
                w += 6*(1-ramp(0, 42, s))
            lines.append(line)
            stages.append(stage)
            widths.append(w)
            systems.append(np.full(len(line), min(system,2)))
            # Broad, stony fords give both vehicles and walkers a way across.
            # The first main crossing stays well downstream of the dam site.
            ford = np.zeros(len(s))
            if system != 3:
                first_ford = 1520 if main else min(530, knots[-1]*.45)
                for t in np.arange(first_ford, knots[-1]-140, 1280):
                    if line[abs(s-t).argmin(), 1] > -7620:
                        ford = np.maximum(ford, 1-ramp(52, 84, abs(s-t)))
            elif n < 6:
                # Exposed gravel bars in the delta, away from the open surf.
                for f in ([.32, .68] if n in (0, 3, 4) else [.46]):
                    ford = np.maximum(ford, 1-ramp(56,84,abs(s-s[-1]*f)))
            shallows.append(ford)
            waves.append(bank_waves(s, w, ford, system, n))
    # Find the nearest *bank*, accounting for the different widths at junctions.
    # Process each line locally so a narrow tributary cannot pinch the main river.
    bank = np.full(WATER_X.shape, 500.)
    basin_edge = bank.copy()
    level = np.zeros_like(bank)
    ford = np.zeros_like(bank)
    family = np.zeros_like(WATER_X)
    current = np.zeros((*bank.shape, 2), dtype=np.float32)
    for line, width, stage, shallow, group, wave in zip(lines,widths,stages,shallows,systems,waves):
        direction = np.gradient(line, axis=0)
        direction /= np.maximum(1e-6, np.linalg.norm(direction, axis=1)[:, None])
        # Overlapping windows keep long diagonal rivers cheap to rasterise.
        for first in range(0,len(line),250):
            segment = line[first:first+250]
            a,b = np.maximum(0,np.floor((segment.min(axis=0)+[4640,9640])/STEP)).astype(int)
            c,d = np.ceil((segment.max(axis=0)+[5360,10360])/STEP).astype(int)+1
            win = np.s_[b:d,a:c]
            distance, i = cKDTree(segment).query(np.stack((WATER_X[win], WATER_Z[win]), -1))
            i += first
            offset = distance-width[i]
            best = offset < basin_edge[win]
            current[win][best] = direction[i[best]]
            for dest, values in ((basin_edge,offset),(level,stage[i]),(ford,shallow[i]),(family,group[i])):
                dest[win][best] = values[best]
            # Vary the edges without moving the channel spine or changing
            # the drainage field on the surrounding hills.
            edge = abs(offset) < np.minimum(49., width[i]*.96)
            j = i[edge]
            side = ((WATER_Z[win][edge]-line[j, 1])*direction[j, 0]
                    > (WATER_X[win][edge]-line[j, 0])*direction[j, 1])
            fade = ramp(1, .42, abs(offset[edge])/np.minimum(49., width[j]*.96))
            offset[edge] -= wave[j, side.astype(int)]*fade
            np.minimum(bank[win], offset, out=bank[win])
    # Close the shoreline with a periodic spline. Flood fill inside the ring
    # to get signed distance, then union it with the wide outlet channel.
    shore = geo.LAKE_SHORE + [geo.LAKE_SHORE[0]]
    knots = np.cumsum([0.] + np.linalg.norm(np.diff(shore,axis=0),axis=1).tolist())
    curve = CubicSpline(knots,shore,bc_type="periodic")
    t = np.arange(0,knots[-1],3)
    shore_points = curve(t) + np.column_stack((17*np.sin(.018*t),13*np.cos(.026*t)))
    beyond = np.s_[len(Z):,:]
    distance, _ = cKDTree(shore_points).query(np.stack((WATER_X[beyond], WATER_Z[beyond]),-1))
    distance[binary_fill_holes(distance<=STEP) & (distance>STEP)] *= -1
    # Include the centre of the rasterised shoreline in the water.
    distance -= STEP
    best = distance < bank[beyond]
    bank[beyond][best] = distance[best]
    np.minimum(basin_edge[beyond], distance, out=basin_edge[beyond])
    level[beyond][best | (bank[beyond]>=500)] = heads[geo.SOURCE]
    lake_area = np.sum(distance<=0)*.0001
    assert lake_area>3 and not (distance[[0,-1]]<0).any()
    current[bank > 28] = 0
    current[WATER_Z > 9850] = 0
    current = gaussian_filter(current, (1.25, 1.25, 0))
    return (gaussian_filter(bank,.65), gaussian_filter(basin_edge,.65), gaussian_filter(level,.8),
            ford[BASIN], family[BASIN], current,
            outlets, round(lake_area,2), main_line, mouths)


def areas(raw, marine):
    # Restore the divides before cutting the transport passes and water gaps.
    regions, _ = label((raw < .08) & ~marine)
    sizes = np.bincount(regions.ravel())[1:]
    big = set(np.flatnonzero(sizes > 50000)+1)
    identifiers = np.zeros_like(regions, np.uint8)
    result = {}
    for number, (name, (x,z)) in enumerate(geo.REGIONS.items(), 1):
        region = regions[(z+10000)//STEP,(x+5000)//STEP]
        assert region in big, (name, region, sorted(sizes)[-8:])
        big.remove(region)
        identifiers[regions == region] = number
        result[name] = round(sizes[region-1]*.0001, 2)
    assert not big and len(result)==7, result
    assert min(list(result.values())[:2]) > max(list(result.values())[2:]), result
    return identifiers, result


def drainage(height, shore_distance, bank, system):
    """Route runoff to mapped channels or open coast on the 20 m grid.
    Search upstream, penalising steps that would require uphill flow. Accumulation
    follows the resulting forest. Carve gullies without creating new sea outlets.
    """
    sample = np.s_[1::2,1::2]
    h = height[sample]
    flat = h.ravel()
    ids = np.arange(flat.size, dtype=np.int32).reshape(h.shape)
    src, dst, cost = [], [], []
    for dz,dx in ((0,1),(1,0),(1,1),(1,-1)):
        a = ids[:len(h)-dz, max(0,-dx):h.shape[1]-max(0,dx)].ravel()
        b = ids[dz:,max(0,dx):h.shape[1]-max(0,-dx)].ravel()
        for u,v in ((a,b),(b,a)):
            src.append(u)
            dst.append(v)
            cost.append(np.hypot(dz,dx)+8*np.maximum(flat[u]-flat[v],0.))
    graph = csr_matrix((np.concatenate(cost), (np.concatenate(src),np.concatenate(dst))),
                       shape=(flat.size,flat.size))
    river = bank[sample] <= 0
    sea = shore_distance[sample] <= 0
    fixed = (river | sea).ravel()
    distance, to, outlet = dijkstra(graph, indices=np.flatnonzero(fixed), min_only=True,
                                    return_predecessors=True)
    assert np.all(distance[~fixed] > distance[to[~fixed]])
    catchment = np.where(sea, 3, system[sample]).ravel()[outlet]
    areas = (np.bincount(catchment[~sea.ravel()])*.0004).round(2).tolist()
    assert max(areas)==areas[2], "The main river must drain the largest catchment"
    # Process the entire forest with integer accumulation, farthest cells first.
    volume = np.ones(flat.size, dtype=int)
    for i in np.argsort(distance)[::-1]:
        if fixed[i]:
            break
        volume[to[i]] += volume[i]
    incision = gaussian_filter(np.log1p(volume.reshape(h.shape)),1.15)
    return zoom(incision, np.divide(height.shape,h.shape), order=1), areas


def southern_range(bank):
    """One continuous relief field across the playable edge and lake backdrop."""
    # Use a separate sequence so changing a spur never moves a river or a ford.
    random = np.random.default_rng([geo.SEED, 95])
    south = np.s_[(7800+10000)//STEP:,:]
    x, z = WATER_X[south], WATER_Z[south]

    def texture(scale):
        size = (1+round(np.ptp(z)/scale),1+round(np.ptp(x)/scale))
        return zoom(random.uniform(-1,1,size),np.divide(x.shape,size),order=3)

    # The shoulders and spurs share the same distortion so they join smoothly.
    def warp():
        return 122*texture(420) + 39*texture(146) + 12*texture(65)

    coords = np.stack((x+warp(),z+warp()),axis=-1)
    crests, branches = [], []
    for points in geo.SOUTH_RANGES:
        knots = np.cumsum([0.] + np.linalg.norm(np.diff(points,axis=0),axis=1).tolist())
        curve = CubicSpline(knots,points,bc_type="natural")
        crests.append(curve(np.arange(0,knots[-1],5)))
        # Grow crooked spurs on both flanks. The tips narrow into the foothills.
        s = random.uniform(210,470)
        while s < knots[-1]:
            dx,dz = curve(s,1)
            angle = np.arctan2(dz,dx)+random.choice([-1,1])*random.uniform(.76,1.93)
            reach = random.uniform(300,1370)
            t = np.linspace(0,1,round(reach/6))
            heading = angle + random.uniform(-1.45,1.45)*t
            branch = curve(s)+np.cumsum(np.stack((np.cos(heading),np.sin(heading)),1),axis=0)*6
            branches.append(np.column_stack((branch,t)))
            s += random.uniform(285,770)

    width = np.clip(356+182*texture(550)+65*texture(202),195,650)
    dist, _ = cKDTree(np.vstack(crests)).query(coords,distance_upper_bound=720)
    spine = (1-ramp(-.34,1,dist/width)) / (1-ramp(-.34,1,0))
    spurs = np.vstack(branches)
    dist, nearest = cKDTree(spurs[:,:2]).query(coords)
    tip = spurs[nearest,2]
    spur = (1-ramp(0,1,dist/(width*(.77-.46*tip))))*(.91-.57*tip)
    folds = .56*texture(480)+.30*texture(183)+.14*texture(77)
    # Vary the snow peaks, expose deep saddles and recede to lower ridges west.
    peaks = np.maximum(spine,spur)*np.clip(.62+.94*folds,.21,1.18)
    peaks *= 1-.39*ramp(1000,2500,-x)*(1-ramp(3760,4700,-x))
    foot = PchipInterpolator(*zip(*geo.SOUTH_FOOTHILLS))(x[0])
    start = np.minimum(9880,foot+94*texture(315)+38*texture(115))
    hills = np.maximum(0.,.086+.10*folds+.054*texture(155))*ramp(0,515,z-start)
    # Weather the faces at three scales and soften only the very highest tips.
    # A hard height clamp leaves flat-topped shelves along the skyline.
    crags = np.abs(texture(213)+.45*texture(86)+.19*texture(40))
    strength = hills + peaks*ramp(0,245,z-start)*np.clip(1.11-.38*crags,.48,1.11)
    strength = np.maximum(strength,.045*ramp(0,160,z-start))
    strength = np.minimum(.74,strength)+.26*np.tanh(np.maximum(strength-.74,0)/.26)
    strength *= 1-.14*ramp(.53,.98,strength)*np.minimum(1.,crags)
    # A narrow dry bench on each side of the outlet leads to the future dam.
    field = np.zeros_like(bank)
    field[south] = gaussian_filter(strength,1.15)*ramp(33,157,bank[south])
    # Trace the inside of the ridges, independent of their height. Low saddles
    # in the perimeter must not provide a path out even after a terrain edit.
    barrier = (spine>.27) | ((x<-4790)&(z>=8500)) | ((x>4840)&(z>=9200))
    # The two near-shore ridges end on opposite banks. Keep the gorge open
    # up to the dam, then close the lakeside of that natural break.
    gorge = abs(x-geo.DAM_SITE[0])
    notch = 10145-.0016*(x-2310)**2+24*np.sin(x*.023)
    barrier &= ~((gorge<510)&(z<=notch))
    barrier |= (gorge<500)&(z>notch)&(z>9840)
    components, _ = label(~barrier)
    closed = np.zeros_like(bank,bool)
    closed[south] = components != components[0,len(x[0])//2]
    assert closed[-1].all(), "Southern ridge leaks to the far side"
    return field, closed


def foothills(height, water, rock):
    """Round the low shoulders into traversable hills, leaving the crest intact."""
    x, z = WATER_X, WATER_Z
    random = np.random.default_rng([geo.SEED, 107])
    def field(scale):
        size = (1+round(np.ptp(z)/scale), 1+round(np.ptp(x)/scale))
        return zoom(random.uniform(-1,1,size),np.divide(x.shape,size),order=3)

    distance = distance_transform_edt(rock<.12)*STEP
    broad = field(650)
    lobes = field(290)
    # A wider apron on the inland side of each ridge. Leave the starter valley,
    # river floodplains, beach and original pass approaches at their old heights.
    extent = np.clip(1050+400*broad+180*lobes,540,1580)
    apron = (1-ramp(0,extent,distance))*ramp(85,320,water)
    apron *= ramp(740,1220,np.hypot(x-geo.CENTRE[0],z-geo.CENTRE[1]))*ramp(-8300,-7400,z)
    apron *= (1-ramp(.01,.24,rock))*(1-ramp(9200,9900,z))
    for cx,cz,radius in geo.PASSES:
        i,j = (cz+10000)//STEP, (cx+5000)//STEP
        box = np.s_[i-70:i+71,j-70:j+71]
        apron[box] *= ramp(radius*.35,radius*1.3,np.hypot(x[box]-cx,z[box]-cz))
    hills = gaussian_filter(apron*(21+10*broad+10*lobes+4*field(135)),3)
    # Do not let smoothing lift the seam of the detailed settlement mesh.
    hills[(abs(x-geo.CENTRE[0])<=506)&(abs(z-geo.CENTRE[1])<=506)] = 0.
    height += hills
    # Low ground at the old map seam used to climb to the backdrop over 245 m.
    # Round it into a walkable basin without eroding the peaks or outlet.
    tail = np.s_[1880:,:]
    low = (1-ramp(.12,.32,rock[tail]))*ramp(45,175,water[tail])
    floor = gaussian_filter(height[tail]*low,12)/np.maximum(.001,gaussian_filter(low,12))
    blend = low*ramp(9150,9800,z[tail])
    height[tail] += (floor-height[tail])*blend
    # Flatten the centre of each shelf, blending its irregular shoulder down
    # into the surrounding hills. Only the outer slope can touch a channel.
    field_detail = field(105)
    for cx,cz,rx,rz,top in geo.PLATEAUS:
        i,j = (cz+10000)//STEP, (cx+5000)//STEP
        box = np.s_[i-78:i+79,max(0,j-78):j+79]
        dx,dz = (x[box]-cx)/rx,(z[box]-cz)/rz
        radius = np.hypot(dx,dz)*(1+.15*lobes[box]+.07*broad[box])
        weight = 1-ramp(.32,1.,radius)
        if top>70 and cz<10000:
            # Four high mesas have broken scarps on the exposed side and
            # a long ramp into the neighbouring valley on the opposite side.
            axis = (cx+cz)*.016
            steep = ramp(-.55,.23,dx*np.cos(axis)+dz*np.sin(axis))
            relief = radius*(1+.13*field_detail[box])
            face = 1-ramp(.49,.73,relief)
            weight = face*steep + (1-ramp(.28,1.1,radius))*(1-steep)
        shoulder = ramp(.14,.235,rock[box]) if cz>10000 else ramp(.015,.085,rock[box])
        weight *= ramp(45,195,water[box])*(1-shoulder)
        # A skirt that reaches the settlement inset fades out at its edge.
        inset = np.maximum(abs(x[box]-geo.CENTRE[0]),abs(z[box]-geo.CENTRE[1]))-514
        weight *= ramp(0,150,inset)
        height[box] += weight*(top-height[box])


def lake_relief(height, crest, bank, stage, south):
    """Continue the same ridges down to the water on the other side of the rim."""
    tail = np.s_[len(Z):,:]
    dist = bank[tail]
    edge = WATER_Z[tail]-10000
    # Blend only the underlying ground. The crest crosses the border unchanged.
    floor = stage[tail] + .048*np.maximum(0, dist)
    rise = 300*south[tail]
    residual = height[-1] - 300*south[len(Z)-1]
    ground = floor + (residual-floor)*(1-ramp(0,245,edge))*ramp(0,55,dist)
    return np.vstack((height,ground+rise)), np.vstack((crest,south[tail]))


def build(folder):
    shore = geo.coast(X[0])
    d = Z-shore
    ridge, slopes, divides = ranges()
    wall = np.minimum((5000+X)/geo.width(Z,0), (5000-X)/geo.width(Z,1))
    rim = (1-ramp(0,1,wall))*ramp(0,350,d)
    water, basin_edge, levels, ford, system, current, outlets, lake_area, main_line, mouths = streams()
    # A tributary can abut a ford on a different reach. Protect both
    # banks of the combined crossing, including the approach tiles.
    water += (basin_edge-water)*ramp(12,25,basin_edge)
    water[BASIN] += (basin_edge[BASIN]-water[BASIN])*ramp(0, .2, maximum_filter(ford, 5))
    estuaries(folder, water, current, shore, mouths)
    np.rint(128+127*current).astype('u1').tofile(folder/'river_flow.bin')
    south, closed = southern_range(basin_edge)
    # Restore the divides for the region flood fill. The southern extensions
    # inherit the identity of the region they join on this side of the crest.
    barriers = closed | (south>.24)
    barriers[BASIN] |= (d<=0)|(rim>0)
    raw = np.zeros_like(south)
    raw[BASIN] = divides
    regional_ids, sizes = areas(raw, barriers)
    bank, stage = water[BASIN], levels[BASIN]
    # The whole lake, the notch in the outer wall and the delta must be one body.
    bodies, _ = label(water<0)
    def body(point):
        x,z = point
        return bodies[(z+10000)//STEP,(x+5000)//STEP]
    river_id = body(geo.APEX)
    assert river_id and all(body(p)==river_id for p in (*geo.MAIN[0][2], (2050,11200)))
    assert not np.any((ford>0) & (bank<0) & (abs(X-geo.DAM_SITE[0])<180) & (Z>9520))
    # Two independent mouths plus six outlets below the main river fork.
    assert len(outlets)==8 and sum(k==3 for k,_ in outlets)==6
    wet, _ = label((bank<0) & (d>0), np.ones((3,3)))
    coastal = np.unique(wet[(d<60)&(d>0)&(bank<0)])
    assert len(coastal)==3, (coastal, outlets)
    for k in coastal:
        assert len(np.unique(system[wet==k]))==1, "Different rivers meet before reaching the coast"
    cx,cz = geo.CENTRE
    apron = np.maximum(abs(X-cx),abs(Z-cz))-504
    assert np.min(bank[apron<120])>0
    # Keep catchments and divides tied to the broad valley. Changing a
    # scallop along the wet edge must not reroute runoff across a mountain.
    bank = basin_edge[BASIN]
    ridge *= ramp(50,200,bank)
    slopes *= ramp(0,200,bank)
    crest = np.maximum(rim*ramp(33,137,bank),ridge)
    upland = 1-ramp(0,1.7,wall)
    slope = np.maximum(slopes,upland)
    stone = (1-np.abs(noise(130)+.32*noise(65)))**2
    snowline = 158 + 98*noise(995) + 58*noise(360) + 41*stone + 13*noise(43)
    rise = crest**.78 * np.maximum(68, snowline)
    rise = np.maximum(rise,300*south[BASIN])
    inner_crest = crest
    crest = np.maximum(crest,south[BASIN])
    base = np.maximum(5, 12+(Z+10000)*.00053+8*noise(780)+4*noise(298)+1.1*noise(88))
    base += slope*(14+7*noise(340))
    # Coastal lowlands run out in finger-shaped bars between distributaries.
    delta = (1-ramp(1180,1890,abs(X-1410)))*(1-ramp(-7770,-7110,Z))
    base *= 1-.85*delta

    def floodplain(edge):
        floor = stage + np.maximum(0,edge)*(.083-.048*delta)
        plain = floor+(base-floor)*ramp(12,255,edge)
        beach = -.15+np.clip(d*.093,-12,2.5)
        mix = ramp(20,245,d)
        beach += (-.15-beach)*(1-ramp(0,36,edge))*ramp(-1,2,d)
        height = beach*(1-mix)+plain*mix+rise
        return np.where((edge<=0)&(d>=0), stage, height)

    base_height = floodplain(bank)
    height = base_height.copy()
    # The existing 1 km settlement has its own relief. Blend that inset into
    # an irregular round valley instead of tracing the rectangle at its edge.
    radius = np.hypot(X-cx,Z-cz)
    collar = np.minimum(apron, radius-600+65*noise(420))
    # A river that skirts the inset keeps its own stage and banks.
    # The low bank slopes down to the settlement floor instead of ending in a dyke.
    outside, near = ramp(0,435,collar), 1-ramp(12,118,bank)
    height = height*outside + (1-outside)*near*np.minimum(height,stage+1.6)
    inset = np.maximum(outside,near)
    flow, catchments = drainage(height, d, bank, system)
    incision = np.maximum(0., flow-1.0)*(.8+crest*3.5)
    height -= np.minimum(incision,np.maximum(0.,height)*.21)*ramp(30,175,bank)*ramp(140,350,d)
    assert np.max(height)<500 and np.min(height)>-16
    assert np.all(height[apron<=0]==0)
    # A single compressed Image resource supplies Godot, GDExtension and the shader.
    # RG stores centimetres with a 16 m bias. B is bank distance, A marks ridges
    # above neutral and fords below it. The first row is the coast at 1/32 m.
    surface, rock = lake_relief(height, crest, basin_edge, levels, south)
    foothills(surface,basin_edge,rock)
    bank_cut = (floodplain(water[BASIN])-base_height)*inset
    assert np.max(surface)<500 and np.min(surface)>-16
    assert np.all(surface[BASIN][apron<=0]==0)
    # Check the actual relief, including the return to the west wall. Require
    # an unbroken high route behind the lake, away from the playable boundary.
    south_start = 8000
    ids, _ = label(surface[(south_start+10000)//STEP:,:]>85)
    across = np.intersect1d(ids[:,0],ids[:,-1])
    far_shore = ids[(12150-south_start)//STEP:, (2050+5000)//STEP]
    assert np.any(np.intersect1d(across,far_shore)>0), "Broken southern range"
    # Encode low slopes as walkable on the inside only. Use a small nonzero
    # rock flag in the hinterland so the shader still renders low ground there.
    rock = np.where(south>.24,south,0.)
    rock[BASIN] = np.maximum(rock[BASIN],inner_crest)
    rock[closed] = np.maximum(rock[closed],.025)
    shallows = np.zeros_like(water)
    shallows[BASIN] = ford
    shape_divides(surface, rock, basin_edge, shallows, folder)
    # The broad survey fixes the mountain geometry and seeded groves.
    # Refit only roots affected by erosion at the new edge.
    original = np.rint((surface+16)*100).astype('<u2')
    surface[BASIN] += bank_cut
    # Level the two repairable sites after the survey, so the passes keep their lines.
    for cx,cz,rx,rz in geo.YARDS.values():
        i,j = (cz+10000)//STEP, (cx+5000)//STEP
        box = np.s_[i-12:i+13,j-12:j+13]
        edge = np.maximum(abs(WATER_X[box]-cx)-rx,abs(WATER_Z[box]-cz)-rz)
        yard = np.median(surface[box][edge<=0])
        surface[box] += (1-ramp(0,45,edge))*(yard-surface[box])
    level = surface.copy()
    np.save(folder/'mine_base.npy', minescape.interpolate(surface))
    cliffs = rock.copy()
    minescape.shape(surface, rock)
    quarried = rock != cliffs
    # A hill is usable only where there is a route up from the valley. Discard
    # isolated shelves along the new perimeter before generating either guide.
    gradient = np.maximum.reduce([maximum_filter(surface,k)-minimum_filter(surface,k)
                                  for k in [(1,3),(3,1)]])
    land = (WATER_Z>shore+16)&(rock<.004)&((water>16)|(shallows>.72))
    component, _ = label(land & (gradient<4.5))
    camp = component[(geo.CENTRE[1]+10000)//STEP,(geo.CENTRE[0]+5000)//STEP]
    linked = component==camp
    assert camp != 0
    isolated = (WATER_Z>9300) & ~maximum_filter(linked,7) & (water>20)
    rock[isolated] = np.maximum(rock[isolated],.025)
    regional_ids[isolated] = 0
    assert not (rock[-1]<.004).any()
    regional_ids[(WATER_Z>9000) & (rock>.004)] = 0
    packed = np.empty((1+len(surface),1001,4),np.uint8)
    packed[0,:,:]=0
    packed[0,:,0:2] = np.rint((shore+10000)*32).astype('<u2').view('u1').reshape(-1,2)
    packed[1:,:,:2] = np.rint((surface+16)*100).astype('<u2').view('u1').reshape(*surface.shape,2)
    packed[1:,:,2] = np.rint(128+water).clip(0,255)
    packed[1:,:,3] = np.rint(128+127*rock)
    packed[1:,:,3] -= np.rint(127*shallows*(water<20)*(rock<.01)).astype(np.uint8)
    # Sample the quantized data that Godot actually renders. The lake-to-delta
    # channel must stay broad and never rise downstream (1 cm rounding margin).
    indices = ((main_line+[5000,10000])/STEP).T[::-1]
    cm = packed[1:,:,0].astype(float)+256.*packed[1:,:,1]
    profile = map_coordinates(cm,indices,order=1)
    distance = map_coordinates(packed[1:,:,2],indices,output=float,order=1)-128
    assert distance.max() < -50, distance.max()
    assert np.max(profile-np.minimum.accumulate(profile)) <= 1., "Uphill reach"
    # Each summit must share a dry, connected slope with the lower foothills.
    # The 20 m guide alone cannot guarantee a legal climb on the 2 m grid.
    access = survey(packed)
    for site in access:
        assert site['connected_slope_pct'] >= 80 and site['lower_approach_m2'] >= 1000, site
    (folder/'access.json').write_text(json.dumps(access, indent=2)+'\n')
    packed.tofile(folder/'world.bin')
    survey_field = packed.copy()
    survey_field[1:,:,:2] = original.view('u1').reshape(*surface.shape,2)
    survey_field[1:,:,2] = np.rint(128+basin_edge).clip(0,255)
    # Crags draw from one random sequence. Leave the mine's new faces out of it,
    # or every crag in the world would move.
    survey_field[1:,:,3][quarried] = np.rint(128+127*cliffs[quarried])
    bake_relief(survey_field,folder)
    minescape.settle_spurs(folder, level, surface)
    bake_trails(folder)
    # A coarse route guide uses 20 m cell centres. Close cells that straddle
    # banks and ridges. The final 2 m navigation still checks each step.
    clear = land & ~isolated & (gradient<3.7)
    guide = clear[1::2,1::2]
    connected, _ = label(guide)
    key = np.argmax(np.bincount(connected.ravel())[1:])+1
    reachable = connected==key
    coverage = {}
    for i, (name,(x,z)) in enumerate(geo.REGIONS.items(), 1):
        inner = guide & (regional_ids[1::2,1::2]==i)
        coverage[name] = round(100*reachable[inner].mean(),2)
        assert reachable[(z+10000)//20,(x+5000)//20], name
    # Horizontal runs of obstructed guide cells are small and fast to load.
    blocked = np.pad((~reachable).astype(np.int8),((0,0),(1,1)))
    row, start = np.where(np.diff(blocked)==1)
    _, end = np.where(np.diff(blocked)==-1)
    np.stack([start,row,end-start],1).astype('<i4').tofile(folder/'guide.bin')
    regional_ids.tofile(folder/'regions.bin')
    bake_passes(folder, survey_field[1:])
    bake_shoals(folder)
    # Furthest inside shoulder for each column, used to constrain camera panning.
    limit = np.max(np.where((rock<.004)&(water>0), WATER_Z,-10000),axis=0)
    np.maximum(9999,limit).astype('<i4').tofile(folder/'south.bin')
    length = np.linalg.norm(np.diff(main_line,axis=0),axis=1).sum()
    for cx,cz,*_ in geo.PLATEAUS:
        assert reachable[(cz+10000)//20,(cx+5000)//20], (cx,cz)
        i,j = (cz+10000)//STEP,(cx+5000)//STEP
        assert np.ptp(surface[i-2:i+3,j-2:j+3])<.5, (cx,cz)
    added = {}
    for i,name in enumerate(geo.REGIONS,1):
        n = np.sum((regional_ids[2001::2,1::2]==i)&reachable[1000:])
        if n:
            added[name] = round(n*.0004,3)
    assert set(added)=={"Southwest highlands","Southeast uplands"}
    assert np.all(regional_ids[2001::2,1::2][reachable[1000:]]>0)
    for number,name in enumerate(geo.REGIONS,1):
        sizes[name] = round(np.count_nonzero(regional_ids==number)*.0001,2)
    stats=dict(added_guide_km2=added, plateaus=len(geo.PLATEAUS), lake_km2=lake_area, dam_site_m=geo.DAM_SITE,
               main_channel_km=round(length/1000,2), lake_level_m=round(profile[0]*.01-16,2),
               passes=len(geo.PASSES), catchment_km2=dict(zip(["west","east","delta","direct_coast"], catchments)),
               areas_km2=sizes, guide_reachable_percent=coverage, coast_inset_m=[round(shore.min()+10000),
               round(shore.max()+10000)], rivers=len(coastal), mouths=outlets, highest_m=round(height.max(),1),
               channel_areas_km2=[round(np.sum(wet==i)*.0001,3) for i in coastal], blocked_runs=len(row))
    print(stats)
    (folder/'metrics.json').write_text(json.dumps(stats, indent=2)+'\n')
    assert min(coverage.values())>98, coverage
    for x,z,_ in geo.PASSES:
        assert reachable[(z+10000)//20,(x+5000)//20], (x,z)


if __name__=='__main__':
    build(Path(sys.argv[1]))
