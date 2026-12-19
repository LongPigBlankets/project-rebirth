# Wire, for Rebirth's kit pipeline: three kinds of wire on the ground, one per grade, after the game's Wire icon (an AI drawing): a
# loose coil of iron wire, copper wire wound on a spool, and a length of insulated cable cut to show its strands.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Everything is built from
# numbers and lies where it would stay: the iron wire is one length coiled flat on the ground, the spool stands on a flange, and the
# cable lies in a curve. The spool follows the liquids work's wire spool (rb_wire_spool), stood on end. The build stops if anything is
# off the ground or two footprints overlap.
#
# Version 2: the cable lies in front of the coil and the spool, so they overlap in the picture and it can be closer in. The coil is one
# length of wire wound turn on turn, each turn lying on the one below. Colours are read off the drawing, and light is drawn as in the
# approved goods: a long cream streak where a round catches it, cream on the rims that face it, ink dots in the shade.
#
# Version 3, after the owner's notes on version 2: the coil is loose, its turns drifting apart so they cross, and where one crosses
# another it rides over it (the build works out every height so no wire passes through another and none floats); the cable is wide
# only near the eye and narrows away to nothing; the spool is a third of version 2's height.
#
# Version 4, after the owner's notes on version 3: the cable is turned the other way, its cut end on the right and narrowing away to the
# left as in the drawing; the spool is half as tall again; and the coil's wire rises over a crossing and settles again in long smooth
# curves, not sharp bends.
import math
import bpy
from mathutils import Vector

RB_VIEWS['wire'] = {'yaw': 0.0, 'elevation': 30.0}           # one thing in front of another
RB_PALETTE['wire_iron'] = {'ramp': ((63, 69, 86), (117, 117, 131), (170, 168, 176)), 'gloss': True}       # the drawing's iron wire
RB_PALETTE['wire_wound'] = {'ramp': ((164, 74, 40), (214, 100, 54), (232, 118, 67)), 'gloss': True}       # the drawing's copper winding
RB_PALETTE['wire_spool'] = {'ramp': ((56, 58, 76), (89, 92, 108), (117, 117, 131)), 'gloss': True}        # the drawing's spool
RB_PALETTE['wire_jacket'] = {'ramp': ((34, 40, 58), (62, 68, 86), (104, 106, 122)), 'gloss': True}        # the cable's dark jacket
RB_PALETTE['wire_strand'] = {'ramp': ((150, 100, 40), (237, 186, 84), (246, 210, 132)), 'gloss': True}    # the drawing's golden strands
RB_WIRE_LABELS = {'coil': 1, 'spool': 2, 'winding': 3, 'cable': 4}
RB_WIRE = {
    # the coil: where its first turn is centred, the wire's radius, the first turn's radius, turns, where the outer end leaves it (degrees)
    # and how far it runs on; how far each turn's centre drifts from the last, how much smaller each turn is, how steeply a wire may rise
    'coil':  {'at': (-0.62, 1.85), 'metal': 'wire_iron', 'wire': 0.060, 'outer': 0.72, 'turns': 2.2, 'from': 235.0, 'tail': 0.60,
              'drift': (-0.24, -0.22), 'shrink': 0.13, 'slope': 0.12, 'smooth': 0.60},
    # the spool: where it stands, its flanges' radius and thickness, the winding's radius, its height, the hole through it, turns of wire showing
    'spool': {'at': (0.62, 2.70), 'flange': 0.62, 'flange_thick': 0.10, 'winding': 0.47, 'high': 0.92, 'hole': 0.20, 'turns': 4},
    # the cable: the centre and radius of the curve it lies in, where it starts and ends round that centre (degrees), its radius at the cut
    # end, how it narrows away (radius = cut end's x (1 - part of its length) ** taper, but never under `end` of it), its strands, its streak
    # (from, to as parts of its length, half width as an angle)
    'cable': {'centre': (-1.205, -1.85), 'curve': 2.20, 'from': 30.0, 'to': 88.0, 'jacket': 'wire_jacket', 'radius': 0.55, 'taper': 0.8, 'end': 0.04,
              'core': 0.43, 'strand': 0.130, 'glint': (0.04, 0.80, 0.14)},
}


def rb_wire_frames(pts):
    """Along a line of points: (its direction, a level vector across it, the vector square to both that leans up) at each point."""
    up = Vector((0, 0, 1)); out = []
    for i in range(len(pts)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); side = up.cross(t).normalized(); out.append((t, side, t.cross(side)))
    return out


def rb_wire_lengths(pts):
    out = [0.0]
    for a, b in zip(pts, pts[1:]): out.append(out[-1] + (b - a).length)
    return out


def rb_wire_tube(K, name, pts, radii, mat, n=40):
    """A solid round rod along a line of points, its radius free to change along it, closed at both ends."""
    F = rb_wire_frames(pts); m = len(pts); vs = []; fs = []
    for p, (t, side, lean), r in zip(pts, F, radii):
        for k in range(n):
            a = 2 * math.pi * k / n; vs.append(tuple(p + (lean * math.cos(a) + side * math.sin(a)) * r))
    for i in range(m - 1):
        for k in range(n): fs.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    vs.append(tuple(pts[0])); vs.append(tuple(pts[-1]))
    for k in range(n):
        fs.append((m * n, (k + 1) % n, k)); fs.append((m * n + 1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n))
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_wire_streak(K, name, pts, radii, span, mat, label, n=44):
    """Where the light glances off a round thing that runs along a line: one cream streak that follows it, on the line that faces half
    way between the light and the eye. span: (from, to) as lengths along the line, and its half width as an angle round it."""
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); F = rb_wire_frames(pts); L = rb_wire_lengths(pts); s0, s1, wide = span
    def on(length, turn):
        i = max(k for k in range(len(pts) - 1) if L[k] <= length); f = (length - L[i]) / (L[i + 1] - L[i])
        p = pts[i].lerp(pts[i + 1], f); r = radii[i] + (radii[i + 1] - radii[i]) * f
        side = F[i][1].lerp(F[i + 1][1], f).normalized(); lean = F[i][2].lerp(F[i + 1][2], f).normalized()
        a = math.atan2(half.dot(side), half.dot(lean)) + turn
        return p + (lean * math.cos(a) + side * math.sin(a)) * (r + 0.003)
    lens = [(s0 + (s1 - s0) * k / n, wide * math.sin(math.pi * k / n) ** 0.3) for k in range(n + 1)]
    return rb_print(K, name, lens + [(u, -d) for u, d in reversed(lens[1:-1])], on, mat, label, max_edge=0.04)


def rb_wire_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_wire_band(r0, r1, t0, t1, n=28):
    """A band round an axis as an outline in (radius, angle): between two radii, from one angle to another."""
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    return [(r1, t) for t in ts] + [(r0, t) for t in reversed(ts)]


def rb_wire_rest(xy, s, r, slope, smooth, rounds=12):
    """How high a wire's middle line lies at each point when it is laid down in order: it lies on the ground (at its own radius) unless
    it crosses wire laid before it, which it rides over; it rises and falls no more steeply than `slope`, as a stiff wire would; and
    it bends in long smooth curves (over about `smooth` of its length), never lower than what it rests on."""
    m = len(xy); h = [r] * m; touch = 2 * r; ds = s[-1] / (m - 1); passes = int((smooth / ds) ** 2 * 2)
    for _ in range(rounds):
        need = [r] * m
        for i in range(m):
            xi, yi = xy[i]
            for j in range(i):
                if s[i] - s[j] <= 6 * r: break
                d2 = (xi - xy[j][0]) ** 2 + (yi - xy[j][1]) ** 2
                if d2 < touch * touch: need[i] = max(need[i], h[j] + math.sqrt(touch * touch - d2) + 0.002)
        floor = need[:]                                       # what each point rests on
        for i in range(1, m): need[i] = max(need[i], need[i - 1] - slope * (s[i] - s[i - 1]))
        for i in range(m - 2, -1, -1): need[i] = max(need[i], need[i + 1] - slope * (s[i + 1] - s[i]))
        for _ in range(passes):                              # round off the bends: average with the neighbours, never sinking into what it rests on
            need = [need[0]] + [max(floor[i], (need[i - 1] + 2 * need[i] + need[i + 1]) / 4) for i in range(1, m - 1)] + [need[-1]]
        moved = max(abs(a - b) for a, b in zip(need, h)); h = need
        if moved < 1e-6: break
    return h


def rb_wire_coil(K, P):
    """The coil: one length of iron wire laid down in loose turns, each turn a little smaller than the last and drifting off its centre,
    so the turns cross one another. Where a turn crosses wire laid before it, it rides over it. Its outer end runs off along the ground."""
    label = RB_WIRE_LABELS['coil']; r, R = P['wire'], P['outer']; c = Vector((P['at'][0], P['at'][1])); drift = Vector(P['drift']); a0 = math.radians(P['from'])
    steps = int(P['turns'] * 160); flat = []
    for k in range(steps + 1):
        turn = P['turns'] * k / steps; a = a0 + 2 * math.pi * turn; rho = R * (1.0 - P['shrink'] * turn)
        flat.append(c + drift * turn + Vector((math.cos(a), math.sin(a))) * rho)
    d0 = (flat[1] - flat[0]).normalized(); lead = [flat[0] - d0 * (P['tail'] * q / 20) for q in range(20, 0, -1)]
    flat = lead + flat; s = rb_wire_lengths([Vector((p.x, p.y, 0.0)) for p in flat])
    h = rb_wire_rest([(p.x, p.y) for p in flat], s, r, P['slope'], P['smooth'])
    pts = [Vector((p.x, p.y, z)) for p, z in zip(flat, h)]
    worst = min((pts[i] - pts[j]).length for i in range(len(pts)) for j in range(i) if s[i] - s[j] > 6 * r)
    assert worst > 2 * r - 0.004, ('the wire passes through itself', worst)
    radii = [r] * len(pts)
    coil = rb_wire_tube(K, 'wire_coil', pts, radii, rb_toon(P['metal'], lights=(), tones=3)); coil['part_label'] = label; noink(coil)
    rb_wire_plain(rb_wire_streak(K, 'wire_coil_light', pts, radii, (0.04, s[-1] - 0.04, 0.34), rb_tone(P['metal'], 2, 0.85), label, n=400), label)
    print('PART the coil: its highest wire is %.3f up; the closest two wires are %.4f apart (they touch at %.3f)' % (max(h) + r, worst, 2 * r))
    return [coil.name], [(p.xy, r) for p in pts if p.z < 1.5 * r]


def rb_wire_spool_up(K, P):
    """The spool, standing on one flange: two flanges, the hole through it, and the wire wound between them."""
    L_flange, L_wire = RB_WIRE_LABELS['spool'], RB_WIRE_LABELS['winding']; R, f, rw, H, rh = P['flange'], P['flange_thick'], P['winding'], P['high'], P['hole']
    base = Vector((P['at'][0], P['at'][1], 0.0)); e = 0.030; hosts = []
    place = lambda u, r, t: base + Vector((r * math.cos(t), r * math.sin(t), u))
    plastic = rb_toon('wire_spool', lights=(), tones=3); cream = rb_tone('wire_spool', 2, 0.85)
    for k, (u0, u1) in enumerate(((0.0, f), (H - f, H))):
        ob = rb_turned(K, 'wire_spool_flange_%d' % k, [(u0, rh), (u0, R - e), (u0 + e, R), (u1 - e, R), (u1, R - e), (u1, rh)], place, plastic)
        ob['part_label'] = L_flange; noink(ob); hosts.append(ob.name)
    core = rb_turned(K, 'wire_spool_winding', [(f, rh), (f, rw), (H - f, rw), (H - f, rh)], place, rb_toon('wire_wound', lights=(), tones=3))
    core['part_label'] = L_wire; noink(pw_clean_water(core)); hosts.append(core.name)
    vs = [tuple(place(u, rh - 0.004, 2 * math.pi * k / 96)) for u in (H + 0.002, 0.0) for k in range(96)]                 # the hole is dark inside
    rb_wire_plain(mesh(K, 'wire_spool_hole', vs, [(k, (k + 1) % 96, 96 + (k + 1) % 96, 96 + k) for k in range(96)], rb_flat('bore'), False), L_flange)
    lit = RB_VIEW['up'] - RB_VIEW['right']; t_lit = math.atan2(lit.y, lit.x)                                              # the top flange: light on its rim and round the hole, on the side the light comes from
    for nm, r0, r1, sweep in (('rim', R - 0.105, R - 0.035, 70.0), ('hole', rh + 0.03, rh + 0.085, 80.0)):
        rb_wire_plain(rb_face(K, 'wire_spool_light_' + nm, rb_wire_band(r0, r1, t_lit - math.radians(sweep), t_lit + math.radians(sweep)), lambda q, t: place(H + 0.003, q, t), cream, L_flange), L_flange)
    half = Vector(SUN_DIR) + RB_VIEW['back']; t0 = math.atan2(half.y, half.x)                                             # where the light glances off the wire
    for k in range(P['turns']):
        u0, u1 = f + (H - 2 * f) * k / P['turns'], f + (H - 2 * f) * (k + 1) / P['turns']; gap = (u1 - u0) * 0.16
        if k:
            rb_line(tagged_line(K, 'wire_spool_turn_%d' % k, [tuple(place(u0, rw + E, 2 * math.pi * q / 96)) for q in range(96)], L_wire, closed=True))
        rb_face(K, 'wire_spool_glint_%d' % k, [(u0 + gap, d) for d in (-0.24, -0.08, 0.08, 0.24)] + [(u1 - gap, d) for d in (0.24, 0.08, -0.08, -0.24)],
                lambda u, d: place(u, rw + 0.003, t0 + d), rb_tone('wire_wound', 2, 0.85), L_wire)
    return hosts, [(base.xy, R)]


def rb_wire_cable(K, P):
    """The cable: a length of insulated cable lying in a curve, cut square at its near end to show its seven copper strands. It is wide
    only near the eye and narrows away to nothing, lying on the ground all along."""
    label = RB_WIRE_LABELS['cable']; R = P['radius']; C = Vector((P['centre'][0], P['centre'][1], 0.0)); rc = P['curve']; a0, a1 = math.radians(P['from']), math.radians(P['to'])
    flat = [C + Vector((math.cos(a0 + (a1 - a0) * k / 96), math.sin(a0 + (a1 - a0) * k / 96), 0.0)) * rc for k in range(97)]
    s = rb_wire_lengths(flat); radii = [R * max(P['end'], (1.0 - q / s[-1]) ** P['taper']) for q in s]
    if P.get('soft_taper'):
        # Inventory view keeps a visible, smooth tail at the back of the cable.
        radii = [R * (P['end'] + (1 - P['end']) * (1 - q / s[-1]) ** P['taper']) for q in s]
    pts = [p + Vector((0, 0, r)) for p, r in zip(flat, radii)]
    for _ in range(4):                                       # lift each ring so its lowest point is on the ground, the ring being square to the cable
        pts = [p.xy.to_3d() + Vector((0, 0, r * lean.z)) for p, r, (t, side, lean) in zip(pts, radii, rb_wire_frames(pts))]
    cable = rb_wire_tube(K, 'wire_cable', pts, radii, rb_toon(P['jacket'], lights=(), tones=3), n=64); cable['part_label'] = label; noink(cable)
    g0, g1, gw = P['glint']
    rb_wire_plain(rb_wire_streak(K, 'wire_cable_glint', pts, radii, (g0 * s[-1], g1 * s[-1], gw), rb_tone(P['jacket'], 2, 0.85), label), label)
    t0, side, lean = rb_wire_frames(pts)[0]; p0 = pts[0]; face = lambda u, v: p0 - t0 * 0.004 + side * u + lean * v      # the cut end
    disc = lambda cx, cy, rad: [(cx + rad * math.cos(2 * math.pi * q / 28), cy + rad * math.sin(2 * math.pi * q / 28)) for q in range(28)]
    rb_wire_plain(rb_face(K, 'wire_cable_core', disc(0.0, 0.0, P['core']), face, rb_flat('bore'), label), label)
    for q, (ta, tb) in enumerate(((0.0, math.pi), (math.pi, 2 * math.pi))):                                             # the jacket's cut edge catches the light all round
        rb_wire_plain(rb_face(K, 'wire_cable_edge_%d' % q, rb_wire_band(P['core'] + 0.012, P['core'] + 0.062, ta, tb), lambda rad, t: face(rad * math.cos(t), rad * math.sin(t)) - t0 * 0.002, rb_tone(P['jacket'], 2, 0.85), label), label)
    ring = P['core'] - P['strand'] - 0.008; lift = lambda u, v: face(u, v) - t0 * 0.003
    for i, (u, v) in enumerate([(0.0, 0.0)] + [(ring * math.cos(math.radians(a)), ring * math.sin(math.radians(a))) for a in range(30, 390, 60)]):
        rb_wire_plain(rb_face(K, 'wire_cable_strand_%d' % i, disc(u, v, P['strand']), lift, rb_tone('wire_strand', 2 if v > 0.02 else 1), label), label)
    print('PART the cable: %.2f long, %.3f across at the cut end, %.3f at the far end' % (s[-1], 2 * radii[0], 2 * radii[-1]))
    return [cable.name], [(p.xy, r) for p, r in zip(pts, radii)]


def build_wire():
    rb_setup('wire'); col = open_collection('ICON_wire'); K = Kit(col); hosts = []; feet = {}
    for kind, make in (('coil', rb_wire_coil), ('spool', rb_wire_spool_up), ('cable', rb_wire_cable)):
        names, feet[kind] = make(K, RB_WIRE[kind]); hosts += names
        low = min(v.co.z for nm in names for v in bpy.data.objects[nm].data.vertices); print('PART %s lowest point %.4f' % (kind, low))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
    for a, b in (('coil', 'spool'), ('coil', 'cable'), ('spool', 'cable')):
        gap = min((p - q).length - ra - rb for p, ra in feet[a] for q, rb in feet[b]); print('PART gap %s-%s %.3f' % (a, b, gap))
        assert gap > 0.0, ('two things overlap on the ground', a, b, gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'wire: a loose coil of iron wire, a short spool of copper wire standing on a flange, and in front of both a length of insulated cable cut to show its strands, narrowing away to nothing', 'wire_v4')
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too
    info['dimensions'] = RB_WIRE
    return info
