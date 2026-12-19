# Fastener, for Rebirth's kit pipeline: three fasteners lying on the ground, one per grade, after the game's Fastener icon (an AI
# drawing): a forged nail, a hex bolt with a cut thread, and a plated countersunk screw with a six-lobe recess.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Each fastener is built from
# numbers as a real object: turned about its own axis, with the radius free to change round the axis (a hexagon, a square, a six-lobe
# recess) and along it (a helical thread). Each lies where it would come to rest: on its head and on its far end, tilted by whatever the
# head's size makes it tilt. Version 2: they lie close, one in front of another, so the picture is closer in; the steel's colours are
# read off the drawing; and light is drawn as in the approved goods: cream where a face or a round catches the light, ink dots in shade.
#
# Version 3 (owner's later rule for these goods: follow the drawing's layout, shapes and lit colours closely). The drawing's layout:
# the three lie side by side and almost parallel, pointing away to the upper right, seen from low down (16 degrees) so the screw's head
# faces the viewer; the nail lies furthest back, then the bolt, then the screw in front. Sizes are measured against the screw's head:
# the nail is thin, with a small forged head; the bolt's head is about two thirds of the screw's. Each thread is a raised helical ridge
# round a dark core, so the grooves read dark between bright crests as drawn. The screw's recess has five lobes, as drawn.
#
# Version 4 (owner on v3: "make the star into a crosshead"): the screw's recess is a cross, its four arms narrowing to square ends.
import math
import bpy
from mathutils import Vector

RB_VIEWS['fastener'] = {'yaw': 0.0, 'elevation': 20.0}       # low down, as drawn: the screw's head faces the viewer
RB_PALETTE['fastener_steel'] = {'ramp': ((78, 86, 100), (170, 168, 168), (198, 194, 192)), 'gloss': True}  # the drawing's steel: the head's face is the mid tone
RB_PALETTE['fastener_iron'] = {'ramp': ((62, 70, 86), (128, 129, 136), (176, 172, 172)), 'gloss': True}    # the nail's forged iron: a darker grey
RB_PALETTE['fastener_root'] = {'ramp': ((22, 34, 52), (30, 44, 62), (42, 56, 74)), 'gloss': False}       # the thread's core, dark between the crests as drawn
RB_FASTENER_LABELS = {'nail': 1, 'bolt': 2, 'screw': 3}
RB_FASTENER = {
    # where each lies: its head's end on the ground (x, y), and the way it points from head to tip (degrees from the right)
    'nail':  {'at': (-0.50, 4.70), 'heading': 48.0, 'metal': 'fastener_iron',
              'length': 2.80, 'shank': 0.085, 'head': 0.21, 'head_high': 0.17},
    # the bolt: its thread as (core radius, crest radius, pitch, the crest's width as a share of the pitch)
    'bolt':  {'at': (-0.10, 3.10), 'heading': 50.0, 'metal': 'fastener_steel',
              'length': 2.50, 'shank': 0.25, 'flats': 0.31, 'head_high': 0.32, 'grip': 0.34, 'thread': (0.195, 0.29, 0.24, 0.22)},
    'screw': {'at': (0.0, 0.0), 'heading': 54.0, 'metal': 'fastener_steel',
              'length': 2.75, 'head': 0.58, 'thread': (0.225, 0.35, 0.28, 0.20), 'recess': (0.30, 0.09, 0.06), 'recess_deep': 0.17},
}


def rb_spun(K, name, stations, place, mat, n=96):
    """A solid turned about an axis. stations: (a, radius) along the axis, where radius is a number or a function of the angle; a
    station whose radius is 0 is one point on the axis. place(a, r, angle) puts each point in the world."""
    vs = []; rows = []
    for a, rad in stations:
        if not callable(rad) and rad < 1e-9:
            rows.append([len(vs)]); vs.append(tuple(place(a, 0.0, 0.0)))
        else:
            rows.append(list(range(len(vs), len(vs) + n)))
            for k in range(n):
                t = 2 * math.pi * k / n
                vs.append(tuple(place(a, rad(t) if callable(rad) else rad, t)))
    fs = []
    for A, B in zip(rows, rows[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: fs.append((A[0], B[k], B[k2]))
            elif len(B) == 1: fs.append((A[k], B[0], A[k2]))
            else: fs.append((A[k], B[k], B[k2], A[k2]))
    ob = mesh(K, name, vs, fs, mat, False)
    return pw_smooth(ob, 30)


def rb_hexagon(flat):
    """A hexagon's radius round the axis, by the distance from its centre to a flat. A flat faces straight down."""
    return lambda t: flat / math.cos(((t + math.pi / 2 + math.pi / 6) % (math.pi / 3)) - math.pi / 6)


def rb_square(half):
    """A square's radius round the axis, by half its width. A face is straight down."""
    return lambda t: half / max(abs(math.cos(t)), abs(math.sin(t)), 1e-9)


def rb_ridge(K, name, a0, a1, root, crest, pitch, frac, place, mat, dark, steps=48, flank=8.0, shadow=0.6):
    """A thread as a raised helical ridge from a0 to a1 along the axis, standing on a core of radius `root`: a flat crest `frac` of the
    pitch wide, flanks `flank` degrees off square, its height fading in and out over the first and last half turn. As drawn, each turn
    shows a bright flank toward the head and a bright crest, and the flank's lower part (`shadow` of its height) is dark, in the
    shadow of the turn before it. A closed solid."""
    turns = (a1 - a0) / pitch; n = max(8, int(turns * steps)); wc = frac * pitch; tn = math.tan(math.radians(flank))
    wr = min(0.94 * pitch, wc + 2 * (crest - root) * tn); vs = []
    for i in range(n + 1):
        f = i / n; t = 2 * math.pi * turns * f; ac = a0 + (a1 - a0 - wr) * f + wr / 2
        fade = max(0.12, min(1.0, f * turns / 0.5, (1 - f) * turns / 0.5)); top = root + (crest - root) * fade; mid = root + (top - root) * shadow
        vs += [tuple(place(ac - wr / 2, root - 0.015, t)), tuple(place(ac - wr / 2 + (mid - root) * tn, mid, t)), tuple(place(ac - wc / 2, top, t)),
               tuple(place(ac + wc / 2, top, t)), tuple(place(ac + wr / 2, root - 0.015, t))]
    m = 5
    fs = [(m * i + k, m * i + (k + 1) % m, m * (i + 1) + (k + 1) % m, m * (i + 1) + k) for i in range(n) for k in range(m)] + [tuple(reversed(range(m))), tuple(m * n + k for k in range(m))]
    ob = mesh(K, name, vs, fs, mat, False); ob.data.materials.append(dark)
    for p in ob.data.polygons:                               # the lower part of the flank toward the head, in the shadow of the turn before
        if p.index < m * n and p.index % m == 0: p.material_index = 1
    return pw_smooth(ob, 30)


def rb_cross(reach, mid, end):
    """A cross recess's radius round the axis: four arms `reach` long from the centre, each `mid` wide (half) at the centre narrowing
    to `end` at its square end; arms point along and across the head (0, 90, 180, 270 degrees)."""
    def radius(t):
        u = t % (math.pi / 2); u = min(u, math.pi / 2 - u)             # the angle from the nearest arm's middle line
        if reach * math.tan(u) <= end: return reach / math.cos(u)       # the arm's end
        return mid / (math.sin(u) - (end - mid) * math.cos(u) / reach)  # the arm's side, out to where two arms meet
    return radius


def rb_fastener_stations(kind, P):
    """Each fastener's shape along its axis, head at 0: (its head's stations, its plain shank's stations or None, its recess or None,
    its thread as (from, to, core, crest, pitch, crest share) or None, its core's stations or None)."""
    L = P['length']
    if kind == 'nail':                                       # forged: a square shank that tapers all the way to its point, and a four-sided rose head
        h, s, hh = P['head'], P['shank'], P['head_high']
        head = [(0.0, 0.0), (hh * 0.45, rb_square(h * 0.78)), (hh * 0.80, rb_square(h)), (hh, rb_square(h)), (hh, rb_square(s)), (hh + 0.05, 0.0)]
        steps = 24; shank = [(hh - 0.02, 0.0)]
        for k in range(steps + 1):
            a = hh + (L - hh) * k / steps; f = k / steps
            half = s * (1.0 - 0.45 * f) if f < 0.86 else s * 0.55 * (1.0 - (f - 0.86) / 0.14) * (1.0 - 0.45 * 0.86) / 0.55
            shank.append((a, rb_square(half)) if half > 1e-6 else (a, 0.0))
        return head, shank, None, None, None
    root, crest, pitch, frac = P['thread']
    if kind == 'bolt':                                       # a hex head with chamfered corners and a washer face, a plain grip, then the thread
        f, hh, s = P['flats'], P['head_high'], P['shank']; hexagon = rb_hexagon(f)
        def chamfered(a):                                    # the 30 degree chamfer that rounds a hex head's corners off, top and bottom
            cone = f * 1.075 + min(a, hh - a) / math.tan(math.radians(30.0))
            return lambda t: min(hexagon(t), cone)
        head = [(0.0, 0.0)] + [(hh * k / 32, chamfered(hh * k / 32)) for k in range(33)] + [(hh, f * 0.90), (hh + 0.035, f * 0.90), (hh + 0.035, s), (hh + 0.08, 0.0)]
        g0 = hh + 0.035; t0 = g0 + P['grip']
        shank = [(g0 - 0.02, 0.0), (g0, s), (t0 - 0.03, s), (t0, root + 0.01), (t0 + 0.02, 0.0)]
        core = [(t0 - 0.02, 0.0), (t0 - 0.02, root), (L - 0.06, root), (L, root - 0.06), (L, 0.0)]
        return head, shank, None, (t0, L - 0.04, root, crest, pitch, frac), core
    # the screw: a flat countersunk head (90 degrees) with a cross recess, threaded to the head, with a chamfered end
    h = P['head']; rim = 0.035; deep = P['recess_deep']
    lobes = rb_cross(*P['recess'])                        # the owner's call: a cross recess
    head = [(deep, 0.0), (deep, lobes), (0.0, lobes), (0.0, h), (rim, h), (rim + h - root, root), (rim + h - root + 0.05, 0.0)]
    t0 = rim + h - crest
    core = [(t0, 0.0), (t0, root), (L - 0.06, root), (L, root - 0.06), (L, 0.0)]
    liner = lambda t: lobes(t) - 0.004                    # a dark lining just inside the recess's floor and walls
    return head, None, [(deep - 0.004, 0.0), (deep - 0.004, liner), (0.0, liner)], (t0, L - 0.04, root, crest, pitch, frac), core


def rb_fastener_rest(stations, length, n=96):
    """How a fastener comes to rest on level ground: (its tilt, tip down, in radians; how high its axis is at the head's end). It
    touches the ground under its head's half and under its tip's half."""
    low = []                                                 # along the axis: how far the solid reaches below the axis there
    for a, rad in stations:
        if callable(rad): low.append((a, min(rad(2 * math.pi * k / n) * math.sin(2 * math.pi * k / n) for k in range(n))))
        else: low.append((a, -rad))
    def gap(tilt):                                           # the lowest point under each half, with the tip turned down by `tilt`
        h = [(a, b * math.cos(tilt) - a * math.sin(tilt)) for a, b in low]
        return min(z for a, z in h if a <= length / 2), min(z for a, z in h if a > length / 2)
    lo, hi = -0.6, 0.6
    for _ in range(50):
        mid = (lo + hi) / 2; head, tip = gap(mid)
        if tip > head: lo = mid
        else: hi = mid
    tilt = (lo + hi) / 2; head, tip = gap(tilt)
    assert abs(head - tip) < 1e-4, ('the fastener does not rest on both ends', head, tip)
    return tilt, -min(head, tip)


def rb_fastener_band(r0, r1, t0, t1, n=28):
    """A band round an axis as an outline in (radius, angle): between two radii, from one angle to another."""
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    return [(r1, t) for t in ts] + [(r0, t) for t in reversed(ts)]


def rb_fastener_one(K, kind, P):
    """One fastener, built and laid on the ground. Returns (the names of its objects, its axis as two points, its greatest radius)."""
    label = RB_FASTENER_LABELS[kind]; head, shank, recess, thread, core = rb_fastener_stations(kind, P); L = P['length']
    rest = head + (shank or []) + ([(thread[0], thread[3]), (thread[1], thread[3])] if thread else []) + (core or [])
    tilt, high = rb_fastener_rest(rest, L)
    phi = math.radians(P['heading']); flat = Vector((math.cos(phi), math.sin(phi), 0.0)); up = Vector((0, 0, 1))
    along = flat * math.cos(tilt) - up * math.sin(tilt); e2 = up * math.cos(tilt) + flat * math.sin(tilt); e1 = up.cross(flat)
    origin = Vector((P['at'][0], P['at'][1], 0.0)) + up * high
    place = lambda a, r, t: origin + along * a + (e1 * math.cos(t) + e2 * math.sin(t)) * r
    metal = P['metal']; names = []; solids = []
    def host(ob):
        ob['part_label'] = label; noink(pw_clean_water(ob)); names.append(ob.name); solids.append(ob); return ob
    steel = rb_toon(metal, lights=(), tones=3)
    host(rb_spun(K, kind + '_head', head, place, steel, n=240))
    if shank: host(rb_spun(K, kind + '_shank', shank, place, steel))
    if core: host(rb_spun(K, kind + '_core', core, place, rb_toon('fastener_root', lights=(), tones=3), n=64))
    if thread:
        a0, a1, root, crest, pitch, frac = thread
        host(rb_ridge(K, kind + '_thread', a0, a1, root, crest, pitch, frac, place, steel, rb_toon('fastener_root', lights=(), tones=3)))
    if recess is not None:                                   # the recess is dark inside, with no dots: a lining over its floor and walls
        hole = rb_spun(K, kind + '_recess', recess, place, rb_flat('bore')); hole['part_label'] = label; noink(pw_clean_water(hole))
    cream = rb_tone(metal, 2, 0.85); lit = RB_VIEW['up'] - RB_VIEW['right']; t_lit = math.atan2(lit.dot(e2), lit.dot(e1))     # round the axis: the side that is upper left in the picture, where the light is
    def printed(ob):
        ob['part_label'] = label; return noink(pw_clean_water(ob))
    def on_top(half_at):                                     # a point on a flat that faces up: (along the axis, across the flat)
        return lambda u, x: place(u, math.hypot(x, half_at(u) + 0.003), math.atan2(half_at(u) + 0.003, x))
    if kind == 'nail':                                       # the forged shank's top face catches the light along its whole length
        hh, s0 = P['head_high'], P['shank']; half_at = lambda u: s0 * (1.0 - 0.45 * (u - hh) / (L - hh)); us = [hh + 0.06 + (L * 0.86 - hh - 0.06) * k / 24 for k in range(25)]
        printed(rb_face(K, 'nail_top', [(u, 0.85 * half_at(u)) for u in us] + [(u, -0.85 * half_at(u)) for u in reversed(us)], on_top(half_at), cream, label))
    if kind == 'bolt':
        f, hh = P['flats'], P['head_high']; g0 = hh + 0.035   # the head's top flat, and a streak along the plain shank
        printed(rb_face(K, 'bolt_flat', [(0.06, -0.47 * f), (hh - 0.06, -0.47 * f), (hh - 0.06, 0.47 * f), (0.06, 0.47 * f)], on_top(lambda u: f), cream, label))
        half = Vector(SUN_DIR) + RB_VIEW['back']; t0 = math.atan2(half.dot(e2), half.dot(e1))
        u0, u1 = g0 + 0.04, g0 + P['grip'] - 0.05; lens = [(u0 + (u1 - u0) * k / 24, 0.20 * math.sin(math.pi * k / 24) ** 0.3) for k in range(25)]
        printed(rb_print(K, 'bolt_streak', lens + [(u, -d) for u, d in reversed(lens[1:-1])], lambda u, d: place(u, P['shank'] + 0.003, t0 + d), cream, label, max_edge=0.04))
    if kind == 'screw':                                      # the flat head's rim, where it faces the light
        h = P['head']
        printed(rb_face(K, 'screw_rim', rb_fastener_band(h * 0.88, h * 0.97, t_lit - math.radians(80), t_lit + math.radians(70)), lambda r, t: place(-0.003, r, t), cream, label))
    low = min(v.co.z for ob in solids for v in ob.data.vertices)
    assert abs(low) < 4e-3, ('not on the ground', kind, low)
    reach = max((v.co - origin - along * (v.co - origin).dot(along)).length for ob in solids for v in ob.data.vertices)
    return names, (origin, origin + along * L), reach


def rb_fastener_gap(names_a, names_b):
    """How far apart two fasteners' surfaces are: 0 or less if they touch or pass through each other."""
    from mathutils.bvhtree import BVHTree
    def tree(names):
        vs = []; fs = []
        for nm in names:
            me = bpy.data.objects[nm].data; base = len(vs); vs += [tuple(v.co) for v in me.vertices]; fs += [tuple(base + i for i in p.vertices) for p in me.polygons]
        return BVHTree.FromPolygons(vs, fs), vs
    ta, va = tree(names_a); tb, vb = tree(names_b)
    if ta.overlap(tb): return 0.0
    return min(min(tb.find_nearest(Vector(p))[3] for p in va), min(ta.find_nearest(Vector(p))[3] for p in vb))


def build_fastener():
    rb_setup('fastener'); col = open_collection('ICON_fastener'); K = Kit(col); hosts = []; parts = {}
    for kind in ('nail', 'bolt', 'screw'):
        names, axis, reach = rb_fastener_one(K, kind, RB_FASTENER[kind]); hosts += names; parts[kind] = names
    for a, b in (('nail', 'bolt'), ('bolt', 'screw'), ('nail', 'screw')):
        gap = rb_fastener_gap(parts[a], parts[b]); print('FASTENER gap %s-%s %.3f' % (a, b, gap))
        assert gap > 0.01, ('two fasteners touch or pass through each other', a, b, gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'three fasteners lying side by side on the ground, pointing away: a forged nail, a hex bolt and a countersunk screw', 'fastener_v4')
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too
    info['dimensions'] = {k: {q: v for q, v in P.items() if q != 'metal'} for k, P in RB_FASTENER.items()}
    return info
