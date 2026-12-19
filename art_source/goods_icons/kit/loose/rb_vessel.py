# Vessel, for Rebirth's kit pipeline: three vessels standing on the ground, one per grade, after the game's Vessel icon (an AI
# drawing): a glazed pot, a steel pressure vessel on two saddles with a flanged nozzle, and a hard plastic tank with a screw cap.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Each vessel is a real
# solid built from numbers and stands on its own base: the pot and the tank stand behind, the steel vessel in front on its saddles.
# They overlap in the picture only because one stands in front of another; on the ground their footprints are apart, and the build
# stops if they are not, or if anything is off the ground.
#
# Version 2 (owner on the version 1s: "the materials and the way light hits them are all wrong"; then "Yes, redo the eight" in
# Piping version 2's look): each material's three tones are read off the drawing (a glossy orange glazed pot, a teal tank with
# paler ribs, steel that is pale above and dark below); the pot is squat and round with a thick lip, the tank wider than it is tall,
# as drawn; the welds are pale beaded rings round the shell's two seams and the nozzle's foot; cream lies in a long streak along
# each round body and on lips and rims that face the light; the steel vessel sits lower, its saddles welded to foot plates, as
# drawn; the three stand closer, so the picture is closer in.
#
# Version 3 (owner on version 2: "add the silver band around the centre of the blue container and make the silver tank s legs
# flare wider like the mockup"): a flat silver band pulled tight round the tank's middle, up the front, over the top and down the
# back, bridging its ribs; the saddles flare outward from the shell down to foot plates further apart.
import math
import bpy
from mathutils import Vector

RB_VIEWS['vessel'] = {'yaw': 0.0, 'elevation': 28.0}         # standing things, two behind one, as the drawing
RB_PALETTE['vessel_glaze'] = {'ramp': ((150, 60, 32), (221, 83, 31), (236, 124, 58)), 'gloss': True}      # the drawing's orange glazed pot
RB_PALETTE['vessel_teal'] = {'ramp': ((24, 80, 92), (44, 134, 135), (92, 168, 166)), 'gloss': True}       # the drawing's teal tank
RB_PALETTE['vessel_rib'] = {'ramp': ((44, 120, 124), (120, 184, 180), (150, 204, 196)), 'gloss': True}    # the drawing's paler ribs
RB_PALETTE['vessel_steel'] = {'ramp': ((40, 50, 74), (156, 155, 160), (178, 175, 176)), 'gloss': True}    # the drawing's steel: pale above, dark below
RB_PALETTE['vessel_saddle'] = {'ramp': ((70, 76, 94), (176, 172, 170), (221, 212, 194)), 'gloss': True}   # the drawing's pale saddles
RB_PALETTE['vessel_band'] = {'ramp': ((80, 88, 104), (162, 161, 164), (198, 196, 198)), 'gloss': True}    # the drawing's silver band round the tank
RB_PALETTE['vessel_weld'] = {'ramp': ((112, 108, 108), (220, 209, 192), (244, 232, 208)), 'gloss': True}  # the drawing's pale beaded welds
RB_VESSEL_LABELS = {'pot': 1, 'tank': 2, 'cap': 3, 'steel': 4, 'rib': 5, 'weld': 6, 'saddle': 7, 'band': 8}
RB_VESSEL = {
    # the pot: where it stands; its outside from the ground up as (height, radius); its wall; the cream streak (from, to heights, half width)
    'pot':   {'at': (-0.68, 1.50), 'outside': ((0.0, 0.34), (0.12, 0.52), (0.36, 0.665), (0.64, 0.69), (0.90, 0.62), (1.08, 0.48), (1.17, 0.40),
                                               (1.24, 0.42), (1.30, 0.50), (1.38, 0.53), (1.43, 0.49)),
              'wall': 0.085, 'floor': 0.09, 'lip': 0.13, 'streak': (0.26, 1.00, 0.11)},
    # the tank: where it stands; half its width and depth and its corners' radius; its height; its ribs (from, to, how far out); its neck and cap
    'tank':  {'at': (0.70, 1.40), 'half': (0.62, 0.40), 'corner': 0.17, 'high': 1.30, 'ribs': ((0.38, 0.47, 0.04), (0.74, 0.83, 0.04)),
              'neck_at': (0.32, 0.0), 'neck': (0.15, 0.07), 'cap': (0.20, 0.20), 'cap_plastic': 'plastic_ivory', 'cap_ribs': 20,
              'band': (0.0, 0.18, 0.026)},        # the silver band: where it runs across the tank, its width and thickness
    # the steel vessel: the middle of its length; the way it runs (degrees from the right); its shell's length between the heads; its radius; how deep its heads are dished
    'steel': {'at': (0.02, -0.46), 'runs': -8.0, 'shell': 1.45, 'radius': 0.62, 'head': 0.30, 'clear': 0.18, 'weld': (0.032, 34),
              'saddles': (0.46, 0.12, 0.54, 0.42, (0.32, 0.05), 0.24), 'nozzle': (0.20, 0.30, 0.36, 0.07, 0.15), 'holes': (4, 0.045, 0.285), 'streak': (0.30, 0.13)},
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


def rb_vessel_place(origin, axis, e1, e2):
    return lambda u, r, t: origin + axis * u + (e1 * math.cos(t) + e2 * math.sin(t)) * r


def rb_vessel_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_vessel_host(ob, label):
    ob['part_label'] = label; noink(ob)
    return ob.name


def rb_rounded_rect(a, b, c, grow=0.0):
    """A rectangle with rounded corners as a radius round its centre: half its width and depth, its corners' radius, grown outward."""
    a, b, c = a + grow, b + grow, c + grow
    def radius(t):
        x, y = math.cos(t), math.sin(t)
        if abs(x) > 1e-9 and abs(y * a / abs(x)) <= b - c: return a / abs(x)
        if abs(y) > 1e-9 and abs(x * b / abs(y)) <= a - c: return b / abs(y)
        cx, cy = math.copysign(a - c, x), math.copysign(b - c, y); bq = x * cx + y * cy
        return bq + math.sqrt(max(0.0, bq * bq - (cx * cx + cy * cy - c * c)))
    return radius


def rb_vessel_curve(points, cuts=6):
    """A smooth line through the points (each span a Catmull-Rom curve), so a thrown pot has no corners where its numbers are."""
    P = [Vector(p) for p in points]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(cuts):
            t = k / cuts
            out.append(tuple(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out + [tuple(P[-1])]


def rb_vessel_band(r0, r1, t0, t1, n=28):
    """A band round an axis as an outline in (radius, angle): between two radii, from one angle to another."""
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    return [(r1, t) for t in ts] + [(r0, t) for t in reversed(ts)]


def rb_vessel_lens(a0, a1, wide, n=24, power=0.3):
    """A long thin lens as an outline in (along, across): the shape of a highlight on a round body."""
    side = [(a0 + (a1 - a0) * k / n, wide * math.sin(math.pi * k / n) ** power) for k in range(n + 1)]
    return side + [(u, -d) for u, d in reversed(side[1:-1])]


def rb_vessel_ring(K, name, centre, radius, minor, bumps, mat, n=480, m=12):
    """A beaded weld: a ring of round section whose thickness swells and narrows in a slant all the way round, like a laid bead.
    centre(t) and radius(t) give its middle line; it runs round the axis whose frame is (e1, e2, axis) inside centre."""
    vs = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, out, ax = centre(t)
        for j in range(m):
            p = 2 * math.pi * j / m; r = minor * (1.0 + 0.20 * math.cos(bumps * t - p))
            vs.append(tuple(c + out * (r * math.cos(p)) + ax * (r * math.sin(p))))
    fs = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 40)


def rb_vessel_pot(K, P):
    """The glazed pot: thrown on a wheel, so one turned shape, hollow, squat and round with a thick lip. It stands on its flat base."""
    label = RB_VESSEL_LABELS['pot']; out = rb_vessel_curve(P['outside'][:7]) + rb_vessel_curve(P['outside'][6:], 4)[1:]; w, fl = P['wall'], P['floor']
    up = Vector((0, 0, 1)); base = Vector((P['at'][0], P['at'][1], 0.0)); lip = P['lip']
    inner = [(z, r - w) for z, r in reversed(out) if z > fl + 0.05 and z < out[-1][0] - 0.12]; top = out[-1]; inner = [(top[0], top[1] - lip)] + inner
    place = rb_vessel_place(base, up, Vector((1, 0, 0)), Vector((0, 1, 0)))
    pot = rb_spun(K, 'vessel_pot', [(0.0, 0.0)] + out + inner + [(fl, inner[-1][1] * 0.8), (fl, 0.0)], place, rb_toon('vessel_glaze', lights=(), tones=3), n=144)
    names = [rb_vessel_host(pot, label)]
    rb_vessel_plain(rb_spun(K, 'vessel_pot_inside', [(z + (0.002 if i == 0 else 0.0), r - 0.004) for i, (z, r) in enumerate(inner)] + [(fl + 0.004, 0.0)], place, rb_flat('bore'), n=144), label)
    cream = rb_tone('vessel_glaze', 2, 0.85)
    lit = RB_VIEW['up'] - RB_VIEW['right']; t_lit = math.atan2(lit.y, lit.x)                                         # the lip's top, on the side the light comes from
    rb_vessel_plain(rb_face(K, 'vessel_pot_lip_light', rb_vessel_band(top[1] - lip + 0.025, top[1] - 0.02, t_lit - math.radians(75), t_lit + math.radians(75)),
                            lambda q, t: place(top[0] + 0.003, q, t), cream, label), label)
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); t_half = math.atan2(half.y, half.x) - 0.35                  # a long streak up the body, a little to the left of the glance
    zs = [z for z, r in out]; rs = [r for z, r in out]
    def radius_at(z):
        for i in range(len(zs) - 1):
            if zs[i] <= z <= zs[i + 1]: f = (z - zs[i]) / (zs[i + 1] - zs[i]); return rs[i] + (rs[i + 1] - rs[i]) * f
        return rs[-1]
    z0, z1, wide = P['streak']
    rb_vessel_plain(rb_print(K, 'vessel_pot_streak', rb_vessel_lens(z0, z1, wide, power=0.6), lambda z, d: place(z, radius_at(z) + 0.004, t_half + d), cream, label, max_edge=0.03), label)
    return names, [(base.xy, max(rs))]


def rb_vessel_tank(K, P):
    """The plastic tank: a moulded box with rounded corners and two ribs round it, a neck on top and a ribbed screw cap."""
    label, cap_label, rib_label = RB_VESSEL_LABELS['tank'], RB_VESSEL_LABELS['cap'], RB_VESSEL_LABELS['rib']; (a, b), c, H = P['half'], P['corner'], P['high']
    up = Vector((0, 0, 1)); base = Vector((P['at'][0], P['at'][1], 0.0))
    place = rb_vessel_place(base, up, Vector((1, 0, 0)), Vector((0, 1, 0))); side = rb_rounded_rect(a, b, c); shrink = lambda f: (lambda t: side(t) * f)
    stations = [(0.0, 0.0), (0.0, shrink(0.92)), (0.06, side), (H - 0.22, side), (H - 0.11, shrink(0.96)), (H - 0.04, shrink(0.90)), (H, shrink(0.82)), (H, 0.0)]
    plastic = rb_toon('vessel_teal', lights=(), tones=3)
    names = [rb_vessel_host(rb_spun(K, 'vessel_tank', stations, place, plastic, n=240), label)]
    for k, (z0, z1, grow) in enumerate(P['ribs']):                                                                      # the ribs, moulded on: paler, as drawn
        rib = rb_rounded_rect(a, b, c, grow); rim = rb_rounded_rect(a, b, c, grow * 0.5)
        ob = rb_spun(K, 'vessel_tank_rib_%d' % k, [(z0, 0.0), (z0, side), (z0 + 0.015, rim), (z0 + 0.03, rib), (z1 - 0.03, rib), (z1 - 0.015, rim), (z1, side), (z1, 0.0)], place,
                     rb_toon('vessel_rib', lights=(), tones=3), n=240)
        names.append(rb_vessel_host(ob, rib_label))
    (nx, ny), (nr, nh), (cr, ch) = P['neck_at'], P['neck'], P['cap']; top = base + Vector((nx, ny, H - 0.03)); at = rb_vessel_place(top, up, Vector((1, 0, 0)), Vector((0, 1, 0)))
    names.append(rb_vessel_host(rb_spun(K, 'vessel_tank_neck', [(0.0, 0.0), (0.0, nr), (nh + 0.02, nr), (nh + 0.02, 0.0)], at, plastic), label))
    ribs = P['cap_ribs']; knurl = lambda t: cr - (0.014 if (t * ribs / (2 * math.pi)) % 1.0 > 0.55 else 0.0)                # ribs round the cap, to grip it by
    cap = rb_spun(K, 'vessel_tank_cap', [(nh, 0.0), (nh, cr - 0.02), (nh + 0.03, cr), (nh + 0.05, knurl), (nh + ch - 0.04, knurl), (nh + ch - 0.02, cr), (nh + ch, cr - 0.025), (nh + ch, 0.0)], at,
                  rb_toon(P['cap_plastic'], lights=(), tones=3), n=240)
    names.append(rb_vessel_host(pw_clean_water(cap), cap_label))
    cream = rb_tone('vessel_teal', 2, 0.85); front = base + Vector((0.0, -b - 0.004, 0.0))                                # cream: a streak along the front's top, one down its left
    rb_vessel_plain(rb_face(K, 'vessel_tank_streak_top', [(u, v) for u, v in ((x, H - 0.19 + d) for x, d in rb_vessel_lens(-0.50, 0.30, 0.035))],
                            lambda u, v: front + Vector((u, 0.0, v)), cream, label), label)
    rb_vessel_plain(rb_face(K, 'vessel_tank_streak_side', [(-0.46 + d, v) for v, d in rb_vessel_lens(0.52, 0.70, 0.03)],
                            lambda u, v: front + Vector((u, 0.0, v)), cream, label), label)
    rb_vessel_plain(rb_face(K, 'vessel_tank_cap_light', rb_vessel_band(0.04, cr - 0.04, math.radians(100), math.radians(220)),
                            lambda q, t: at(nh + ch + 0.003, q, t), rb_tone(P['cap_plastic'], 2, 0.85), cap_label), cap_label)
    names.append(rb_vessel_tank_band(K, P, base, place))
    foot = [((base + Vector((x, 0.0, 0.0))).xy, rad) for x, rad in ((-(a - b), b + 0.06), (0.0, b), (a - b, b + 0.06))]
    return names, foot


def rb_vessel_tank_band(K, P, base, place):
    """The silver band round the tank's middle: a flat strap pulled tight up the front, over the top and down the back, lying on the
    tank's faces and bridging straight across its ribs, ending at the bottom's rounded edge (the tank stands on the ground, so it
    does not pass under it)."""
    (a, b), H, (z0, _, grow), (_, z1, _) = P['half'], P['high'], P['ribs'][0], P['ribs'][1]; x0, w, t = P['band']; e = 0.003
    half = [(0.06, b), (z0 - 0.07, b), (z0, b + grow), (z1, b + grow), (z1 + 0.07, b), (H - 0.22, b), (H - 0.11, 0.96 * b), (H - 0.04, 0.90 * b), (H, 0.82 * b)]
    line = [(-y, z) for z, y in half] + [(y, z) for z, y in reversed(half)]                                               # (y, z) from the front's foot round to the back's
    vs = []
    for i, (y, z) in enumerate(line):
        p, q = Vector(line[max(i - 1, 0)]), Vector(line[min(i + 1, len(line) - 1)]); d = (q - p).normalized(); n = Vector((d.y, -d.x))   # outward, square to the line
        if n.dot(Vector((y, z - H / 2))) < 0: n = -n
        for off in (e, e + t):
            for x in (x0 - w / 2, x0 + w / 2):
                c = Vector((y, z)) + n * off; vs.append(tuple(base + Vector((x, c.x, c.y))))
    m = len(line); fs = []
    for i in range(m - 1):
        A, B = 4 * i, 4 * (i + 1)                                                                                         # per station: inner left, inner right, outer left, outer right
        fs += [(A, A + 1, B + 1, B), (A + 2, B + 2, B + 3, A + 3), (A, B, B + 2, A + 2), (A + 1, A + 3, B + 3, B + 1)]
    L = 4 * (m - 1); fs += [(0, 2, 3, 1), (L, L + 1, L + 3, L + 2)]
    band = mesh(K, 'vessel_tank_band', vs, fs, rb_toon('vessel_band', lights=(), tones=3), False); name = rb_vessel_host(band, RB_VESSEL_LABELS['band'])
    front = lambda u, v: base + Vector((x0 - w / 2 + u, -b - e - t - 0.003, v))                                            # cream along its left edge, up the front above the ribs
    rb_vessel_plain(rb_face(K, 'vessel_tank_band_light', [(0.018, z1 + 0.10), (0.050, z1 + 0.10), (0.050, H - 0.24), (0.018, H - 0.24)], front,
                            rb_tone('vessel_band', 2, 0.85), RB_VESSEL_LABELS['band']), RB_VESSEL_LABELS['band'])
    return name


def rb_vessel_steel(K, P):
    """The steel pressure vessel: a shell with two dished heads welded on, lying on two saddles, with a flanged nozzle on top."""
    label, weld_label, saddle_label = RB_VESSEL_LABELS['steel'], RB_VESSEL_LABELS['weld'], RB_VESSEL_LABELS['saddle']; R, Ls, hd, clear = P['radius'], P['shell'], P['head'], P['clear']; up = Vector((0, 0, 1))
    a = math.radians(P['runs']); axis = Vector((math.cos(a), math.sin(a), 0.0)); level = up.cross(axis); mid = Vector((P['at'][0], P['at'][1], clear + R))
    place = rb_vessel_place(mid, axis, level, up); steel = rb_toon('vessel_steel', lights=(), tones=3); cream = rb_tone('vessel_steel', 2, 0.85)
    head = lambda sign: [(sign * (Ls / 2 + hd * math.sin(math.radians(q))), R * math.cos(math.radians(q))) for q in (8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 86)]
    stations = [(-Ls / 2 - hd, 0.0)] + list(reversed(head(-1))) + [(-Ls / 2, R), (Ls / 2, R)] + head(1) + [(Ls / 2 + hd, 0.0)]
    names = [rb_vessel_host(rb_spun(K, 'vessel_steel', stations, place, steel, n=144), label)]
    weld = rb_toon('vessel_weld', lights=(), tones=3); minor, bumps = P['weld']
    for k, u in enumerate((-Ls / 2, Ls / 2)):                                                                            # a beaded weld round each seam
        ring = lambda t, u=u: (place(u, R, t), (level * math.cos(t) + up * math.sin(t)), axis)
        names.append(rb_vessel_host(rb_vessel_ring(K, 'vessel_steel_weld_%d' % k, ring, R, minor, bumps * 2, weld), weld_label))
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); ga = math.atan2(half.dot(up), half.dot(level))              # the long streak along the shell, where the light glances off it
    f, gw = P['streak']
    rb_vessel_plain(rb_print(K, 'vessel_steel_streak', rb_vessel_lens(-Ls / 2 + f * 0.5, Ls / 2 - f, gw, power=0.5), lambda u, d: place(u, R + 0.003, ga + d), cream, label, max_edge=0.04), label)
    lit = (RB_VIEW['up'] - RB_VIEW['right']); tl = math.atan2(lit.dot(up), lit.dot(level))                               # a cream crescent on the left head's lit rim
    hq = lambda q: (-(Ls / 2 + hd * math.sin(q)), R * math.cos(q))
    crescent = [(q, d) for q, d in rb_vessel_lens(math.radians(14), math.radians(46), 0.95, n=20, power=0.5)]
    rb_vessel_plain(rb_print(K, 'vessel_steel_head_light', crescent, lambda q, d: place(hq(q)[0] - 0.004 * math.sin(q), hq(q)[1] + 0.004 * math.cos(q), tl + d), cream, label, max_edge=0.03), label)
    # the saddles: a plate under the shell at each end, cut to the shell's curve, flaring outward down to a foot plate, as drawn
    off, thick, foot_half, top_half, (plate, plate_high), flare = P['saddles']; reach = math.asin(top_half / R); m = 12; pale = rb_toon('vessel_saddle', lights=(), tones=3)
    for k, u in enumerate((-off, off)):
        out = math.copysign(flare, u); vs = []
        for x in (u - thick / 2, u + thick / 2):
            for i in range(m + 1):
                q = -reach + 2 * reach * i / m; fr = i / m
                vs.append(tuple(mid + axis * x + level * (R * math.sin(q)) - up * (R * math.cos(q) - 0.03)))             # along the shell, sunk a little into it
                vs.append(tuple(Vector((mid.x, mid.y, 0.0)) + axis * (x + out) + level * (foot_half * (2 * fr - 1))))    # along the ground, further out
        row = 2 * (m + 1); fs = []
        for i in range(m):
            fs += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), (row + 2 * i, row + 2 * i + 2, row + 2 * i + 3, row + 2 * i + 1),
                   (2 * i, 2 * i + 2, row + 2 * i + 2, row + 2 * i), (2 * i + 1, row + 2 * i + 1, row + 2 * i + 3, 2 * i + 3)]
        fs += [(0, row, row + 1, 1), (2 * m, 2 * m + 1, row + 2 * m + 1, row + 2 * m)]
        names.append(rb_vessel_host(pw_smooth(mesh(K, 'vessel_steel_saddle_%d' % k, vs, fs, pale, False), 30), saddle_label))
        g = Vector((mid.x, mid.y, 0.0)) + axis * (u + out); ends = [(-1, -1), (1, -1), (1, 1), (-1, 1)]                     # the foot plate it is welded to, flat on the ground
        box = [tuple(g + axis * (sa * plate / 2) + level * (sb * (foot_half + 0.06)) + Vector((0, 0, z))) for z in (0.0, plate_high) for sa, sb in ends]
        bfs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        names.append(rb_vessel_host(mesh(K, 'vessel_steel_foot_%d' % k, box, bfs, pale, False), saddle_label))
    # the nozzle: a short pipe welded on top, with a flange and its bolt holes, and a beaded weld round its foot that follows the shell
    nr, nh, fr, ft, bore = P['nozzle']; top = mid + up * (R - 0.04); at = rb_vessel_place(top, up, Vector((1, 0, 0)), Vector((0, 1, 0)))
    names.append(rb_vessel_host(rb_spun(K, 'vessel_steel_nozzle', [(0.0, 0.0), (0.0, nr), (nh, nr), (nh, fr), (nh + ft, fr), (nh + ft, 0.0)], at, steel), label))
    def foot_ring(t):
        out = Vector((math.cos(t), math.sin(t), 0.0)); side = out.dot(level) * (nr + minor * 0.6)
        c = Vector((mid.x, mid.y, 0.0)) + out * (nr + minor * 0.6) + up * (mid.z + math.sqrt(R * R - side * side))
        return c, out, up
    names.append(rb_vessel_host(rb_vessel_ring(K, 'vessel_steel_nozzle_weld', foot_ring, nr, minor, bumps, weld, n=240), weld_label))
    disc = lambda cx, cy, rad: [(cx + rad * math.cos(2 * math.pi * q / 24), cy + rad * math.sin(2 * math.pi * q / 24)) for q in range(24)]
    face = lambda x, y: top + Vector((x, y, nh + ft + 0.003))
    rb_vessel_plain(rb_face(K, 'vessel_steel_bore', disc(0.0, 0.0, bore), face, rb_flat('bore'), label), label)
    count, hole, circle = P['holes']
    for k in range(count):
        t = 2 * math.pi * (k + 0.5) / count
        rb_vessel_plain(rb_face(K, 'vessel_steel_hole_%d' % k, disc(circle * math.cos(t), circle * math.sin(t), hole), face, rb_flat('bore'), label), label)
    tf = math.atan2(lit.dot(Vector((0, 1, 0))), lit.dot(Vector((1, 0, 0))))                                              # the flange's top, on its lit side
    rb_vessel_plain(rb_face(K, 'vessel_steel_flange_light', rb_vessel_band(fr - 0.05, fr - 0.012, tf - math.radians(70), tf + math.radians(70)),
                            lambda q, t: face(q * math.cos(t), q * math.sin(t)), cream, label), label)
    foot = [((mid + axis * (-(Ls / 2 + hd - R * 0.6) + (Ls + 2 * hd - R * 1.2) * k / 10)).xy, R) for k in range(11)]
    return names, foot


def build_vessel():
    rb_setup('vessel'); col = open_collection('ICON_vessel'); K = Kit(col); hosts = []; feet = {}
    for kind, make in (('pot', rb_vessel_pot), ('tank', rb_vessel_tank), ('steel', rb_vessel_steel)):
        names, feet[kind] = make(K, RB_VESSEL[kind]); hosts += names
        low = min(v.co.z for nm in names for v in bpy.data.objects[nm].data.vertices); print('PART %s lowest point %.4f' % (kind, low))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
    for a, b in (('pot', 'tank'), ('pot', 'steel'), ('tank', 'steel')):
        gap = min((p - q).length - ra - rb for p, ra in feet[a] for q, rb in feet[b]); print('PART gap %s-%s %.3f' % (a, b, gap))
        assert gap > 0.0, ('two vessels overlap on the ground', a, b, gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'three vessels standing on the ground: a glazed pot and a plastic tank behind, a steel pressure vessel on saddles in front', 'vessel_v3')
    info['dimensions'] = RB_VESSEL
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    return info
