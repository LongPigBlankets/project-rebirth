# Moving Parts, for Rebirth's kit pipeline: three machine parts, after the game's Moving Parts icon (an AI drawing): a cast spur gear,
# a piston on its connecting rod, and an impeller.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Every part is built from
# numbers as a real solid and set where it would stay.
#
# Version 5 gives the impeller the drawing's blades: each top edge falls from the hub to a dip, then rises to a point that sticks out
# past the rim, on a broader cone. Everything else is as version 4.
#
# Version 4 leans the gear back 14 degrees as in the drawing and gives it the raised ring round its bore. It could not stand at that
# lean by itself; the owner chose the drawing's look (10 December), as with Tool's floating hammer. Everything else is as version 3.
#
# Version 3 follows the drawing's layout: the gear stands upright on two teeth at the back left, its face to us; the piston stands
# crown up on the right with its rod hanging below it; the impeller sits on its back plate in front. A piston cannot stand on its rod
# by itself, so here the rod's big end rests on the ground and the piston leans back against the front of the gear's right-hand
# tooth, like a ladder against a wall. The build pushes the piston back until it touches that tooth, works out the forces at the two
# places it rests and at the wrist pin, and stops if any of them would need more grip than dry metal has, if the gear would tip, or
# if any two parts touch where they should not. The plane of the piston and rod turns until their weight hangs between the two places
# they rest, so they cannot fall sideways. The impeller's blades are pitched, as on a compressor wheel, so their faces show. Colours are read off the drawing: a dark cast gear with bright machined teeth, a
# mid-grey piston, a pale impeller, cream where an edge looks up at the light.
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

RB_VIEWS['moving_parts'] = {'yaw': 0.0, 'elevation': 26.0}
RB_PALETTE['mp_iron'] = {'ramp': ((40, 43, 50), (54, 57, 64), (78, 82, 90)), 'gloss': True}             # the gear's dark faces
RB_PALETTE['mp_iron_edge'] = {'ramp': ((112, 117, 128), (133, 137, 148), (176, 178, 182)), 'gloss': True}  # its machined teeth and bore
RB_PALETTE['mp_piston'] = {'ramp': ((44, 54, 67), (139, 143, 152), (186, 191, 199)), 'gloss': True}
RB_PALETTE['mp_rod'] = {'ramp': ((44, 54, 67), (150, 155, 164), (186, 191, 199)), 'gloss': True}
RB_PALETTE['mp_rod_edge'] = {'ramp': ((110, 116, 128), (152, 157, 166), (190, 194, 201)), 'gloss': True}
RB_PALETTE['mp_wheel'] = {'ramp': ((32, 46, 64), (184, 190, 198), (206, 209, 214)), 'gloss': True}      # the impeller
RB_PALETTE['mp_wheel_rim'] = {'ramp': ((92, 100, 114), (140, 147, 159), (184, 190, 198)), 'gloss': True}  # its back plate's edge
RB_MOVING_LABELS = {'gear': 1, 'piston': 2, 'rod': 3, 'impeller': 4}
RB_MOVING = {
    # the gear: where its middle stands (across, back from the impeller), how far its face turns to our right (degrees); its teeth:
    # the share of each tooth's pitch that is flat top (half) and where the flat root starts (half)
    'gear':     {'at': (-0.34, 1.46), 'turn': 12.0, 'teeth': 11, 'tip': 1.00, 'root': 0.72, 'thick': 0.27, 'bore': 0.29, 'tooth': (0.19, 0.34),
                 'back': 14.0, 'ring': (0.44, 0.09), 'density': 7.2},
    # the piston, from the crown down; its lean to the left from the rod's plane's upright (degrees); the light strips (degrees round
    # from the front toward the left)
    'piston':   {'radius': 0.52, 'high': 0.70, 'wall': 0.07, 'crown': 0.17, 'pin_high': 0.42, 'pin': 0.10, 'lean': 6.0,
                 'grooves': ((0.17, 0.20), (0.245, 0.275)), 'strip': (30.0, 49.0), 'edge': (49.0, 100.0), 'density': 2.7},
    'rod':      {'long': 1.28, 'lean': 22.0, 'wide': (0.36, 0.25, 0.06), 'thick': 0.12, 'web': (0.13, 0.40, 0.16), 'small_end': (0.17, 0.12),
                 'big_end': (0.35, 0.24, 0.14), 'density': 7.8},
    # how the piston and rod stand: across where the big end rests, how far back their plane leans, how far it turns to our left
    'stand':    {'across': 1.28, 'back': 10.0, 'turn': 22.0, 'grip': 0.5},
    'impeller': {'at': (0.0, 0.0), 'bore': 0.12, 'blades': 7, 'phase': 32.0, 'sweep': -60.0, 'tilt': 25.0, 'blade_thick': 0.045, 'blade_from': 0.25, 'blade_to': 0.96,
                 'blade_high': (0.86, 0.30, 0.52, 0.50), 'tip': 0.04, 'density': 2.7,
                 'profile': ((0.0, 1.04), (0.12, 1.04), (0.16, 1.00), (0.16, 0.90), (0.22, 0.66), (0.31, 0.47), (0.43, 0.33), (0.56, 0.25), (0.79, 0.215), (0.81, 0.20))},
}


def rb_mp_frame():
    """Right across the picture, toward us, and up, all level but up."""
    flat = lambda v: Vector((v.x, v.y, 0.0)).normalized()
    return flat(RB_VIEW['right']), flat(RB_VIEW['back']), Vector((0.0, 0.0, 1.0))


def rb_mp_spun(K, name, stations, place, mat, n=96, phase=0.0):
    """A solid turned about an axis. stations: (a, radius) along the axis, where radius is a number or a function of the angle; a
    station whose radius is 0 is one point on the axis. place(a, r, angle) puts each point in the world."""
    vs = []; rows = []
    for a, rad in stations:
        if not callable(rad) and rad < 1e-9:
            rows.append([len(vs)]); vs.append(tuple(place(a, 0.0, 0.0)))
        else:
            rows.append(list(range(len(vs), len(vs) + n)))
            for k in range(n):
                t = phase + 2 * math.pi * k / n
                vs.append(tuple(place(a, rad(t) if callable(rad) else rad, t)))
    fs = []
    for A, B in zip(rows, rows[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: fs.append((A[0], B[k], B[k2]))
            elif len(B) == 1: fs.append((A[k], B[0], A[k2]))
            else: fs.append((A[k], B[k], B[k2], A[k2]))
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_mp_place(origin, axis, e1, e2):
    return lambda u, r, t: origin + axis * u + (e1 * math.cos(t) + e2 * math.sin(t)) * r


def rb_mp_weight(ob):
    """A closed solid's (volume, centre of volume)."""
    me = ob.data; me.calc_loop_triangles(); vol = 0.0; c = Vector((0, 0, 0))
    for tri in me.loop_triangles:
        a, b, d = (me.vertices[i].co for i in tri.vertices); v = a.dot(b.cross(d)) / 6.0; vol += v; c += (a + b + d) * (v / 4.0)
    return abs(vol), c / vol


def rb_mp_plain(ob, label):
    """A flat mark or lining: the part's label, no ink, no dots."""
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_mp_host(ob, label):
    ob['part_label'] = label
    return noink(ob)


def rb_mp_open(K, name, line, place, mat, n=144):
    """An open (u, r) line turned about an axis: a surface, not a solid."""
    vs = [tuple(place(u, r, 2 * math.pi * k / n)) for u, r in line for k in range(n)]
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(line) - 1) for k in range(n)]
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_mp_band(r0, r1, t0, t1, n=28, taper=0.0):
    """A band round an axis as an outline in (radius, angle): between two radii, from one angle to another; with taper, its outer
    edge comes in to the inner one at both ends."""
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    outer = [(r0 + (r1 - r0) * (math.sin(math.pi * k / n) ** taper if taper else 1.0), t) for k, t in enumerate(ts)]
    if taper: outer[0] = (r0 + (r1 - r0) * 0.15, ts[0]); outer[-1] = (r0 + (r1 - r0) * 0.15, ts[-1])
    return outer + [(r0, t) for t in reversed(ts)]


def rb_mp_lit(e1, e2):
    """Round an axis: the angle of the side that is upper left in the picture, where the light is."""
    lit = RB_VIEW['up'] - RB_VIEW['right']
    return math.atan2(lit.dot(e2), lit.dot(e1))


def rb_mp_sides(ob, face_axis, edge_mat, cream_mat, inner=0.0, centre=None):
    """Give a part two looks: its flat faces (across face_axis) keep the first material; its edges and rims take edge_mat, and
    those that look up take cream_mat. Faces nearer the axis than `inner` stay edge-coloured even when they look up."""
    me = ob.data; me.materials.append(edge_mat); me.materials.append(cream_mat); k = len(me.materials)
    for p in me.polygons:
        if abs(p.normal.dot(face_axis)) > 0.7: continue
        c = p.center - centre if centre is not None else None
        near = c is not None and (c - face_axis * c.dot(face_axis)).length < inner
        p.material_index = k - 1 if (p.normal.z > 0.45 and not near) else k - 2
    return ob


def rb_mp_tree(objs, shift=Vector((0, 0, 0))):
    vs = []; fs = []
    for ob in objs:
        base = len(vs); vs += [v.co + shift for v in ob.data.vertices]; fs += [tuple(base + i for i in p.vertices) for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, fs), vs


def rb_mp_gap(objs_a, objs_b):
    """How far apart two groups of solids are: 0 if they touch or pass through each other."""
    ta, va = rb_mp_tree(objs_a); tb, vb = rb_mp_tree(objs_b)
    if ta.overlap(tb): return 0.0
    return min(min(tb.find_nearest(p)[3] for p in va), min(ta.find_nearest(p)[3] for p in vb))


def rb_mp_gear(K, P):
    """The spur gear on two teeth with its face to us, leaning back as drawn: flat dark faces, a raised ring round the bore,
    bright machined teeth, ring wall and bore, and cream where the teeth and the ring look up."""
    label = RB_MOVING_LABELS['gear']; n = P['teeth']; tip, root, T = P['tip'], P['root'], P['thick']; b = P['bore']; th, tr = P['tooth']
    Rt, Tw, Z = rb_mp_frame(); t0 = -math.pi / 2; per = 50                  # a gap between two teeth straight down
    def teeth(t):
        d = abs(((t - t0) * n / (2 * math.pi)) % 1.0 - 0.5)
        return tip if d <= th + 1e-9 else root if d >= tr - 1e-9 else tip - (tip - root) * (d - th) / (tr - th)
    turn = math.radians(P['turn']); level = Tw * math.cos(turn) + Rt * math.sin(turn); e1 = Rt * math.cos(turn) - Tw * math.sin(turn)
    back = math.radians(P['back']); front = level * math.cos(back) + Z * math.sin(back); e2 = Z * math.cos(back) - level * math.sin(back)
    hub, hh = P['ring']
    ts = [t0 + 2 * math.pi * k / (n * per) for k in range(n * per)]
    low = min((front * (u - T / 2) + (e1 * math.cos(t) + e2 * math.sin(t)) * teeth(t)).z for u in (0.0, T) for t in ts)
    O = Rt * P['at'][0] - Tw * P['at'][1] + Z * (-low)
    place = lambda u, r, t: O + front * (u - T / 2) + (e1 * math.cos(t) + e2 * math.sin(t)) * r
    gear = rb_mp_spun(K, 'gear', [(0.0, b), (0.0, teeth), (T, teeth), (T, hub), (T + hh, hub), (T + hh, b), (0.0, b)], place, rb_toon('mp_iron', lights=(), tones=3), n=n * per, phase=t0)
    rb_mp_sides(gear, front, rb_toon('mp_iron_edge', lights=(), tones=3), rb_tone('mp_iron_edge', 2, 0.85), inner=b + 0.02, centre=O)
    rb_mp_host(gear, label)
    clear = gear.data.attributes.get('icon_stipple_clear') or gear.data.attributes.new('icon_stipple_clear', 'FLOAT', 'CORNER')
    for p in gear.data.polygons:                              # no dots on the dark faces, as in the drawing
        for li in p.loop_indices: clear.data[li].value = 1.0 if p.material_index == 0 else 0.0
    rb_mp_plain(rb_face(K, 'gear_ring_light', rb_mp_band(b + 0.006, hub - 0.006, math.radians(-100.0), math.radians(20.0), n=40, taper=0.7),   # the ring's machined face, lit at its lower right as drawn
                        lambda r, t: O + front * (T / 2 + hh + 0.003) + (e1 * math.cos(t) + e2 * math.sin(t)) * r, rb_tone('mp_iron_edge', 1), label), label)
    feet = [v.co.copy() for v in gear.data.vertices if v.co.z < 1e-3]          # where it touches the ground: the back edges of two teeth
    span = max(abs((v - O).dot(e1)) for v in feet)
    vol, centre = rb_mp_weight(gear)
    return gear, {'O': O, 'front': level, 'e1': e1, 'T': T, 'span': span, 'feet': feet, 'mass': vol * P['density'], 'centre': centre, 'low': min(v.co.z for v in gear.data.vertices)}


def rb_mp_bar(K, name, path, half_wide, half_thick, across, through, mat):
    """A straight bar of changing width: rows of four corners along the path."""
    vs = []; m = len(path)
    for c, w in zip(path, half_wide):
        vs += [tuple(c - across * w - through * half_thick), tuple(c + across * w - through * half_thick), tuple(c + across * w + through * half_thick), tuple(c - across * w + through * half_thick)]
    fs = [(0, 1, 2, 3), (4 * m - 1, 4 * m - 2, 4 * m - 3, 4 * m - 4)]
    for i in range(m - 1):
        for j in range(4): fs.append((4 * i + j, 4 * (i + 1) + j, 4 * (i + 1) + (j + 1) % 4, 4 * i + (j + 1) % 4))
    return mesh(K, name, vs, fs, mat, False)


def rb_mp_assembly(K, P, R):
    """The piston, its pin and its rod, built standing in their own frame: the big end's middle at the origin, the rod's plane
    across X and Z, the pin along Y. Returns the solids (piston, rod) and what the prints and the checks need."""
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    pl, rd = RB_MOVING_LABELS['piston'], RB_MOVING_LABELS['rod']
    rp, H, wall, crown, hp, pin_r = P['radius'], P['high'], P['wall'], P['crown'], P['pin_high'], P['pin']; ri = rp - wall
    L = R['long']; lr = math.radians(R['lean']); lp = math.radians(P['lean'])
    along = X * -math.sin(lr) + Z * math.cos(lr); side_r = X * math.cos(lr) + Z * math.sin(lr)                  # up the rod; across it
    pin = along * L; up = X * -math.sin(lp) + Z * math.cos(lp); side_p = X * math.cos(lp) + Z * math.sin(lp)     # the piston's axis, toward the crown
    crown_at = pin + up * hp
    place = rb_mp_place(crown_at, -up, Y, side_p)
    body = rb_mp_spun(K, 'piston', [(0.0, 0.0), (0.0, rp - 0.03), (0.03, rp), (H, rp), (H, ri), (crown, ri), (crown, 0.0)], place,
                      rb_toon('mp_piston', lights=(), tones=3), n=144); rb_mp_host(body, pl)
    reach = rp - 0.012
    wrist = rb_mp_spun(K, 'piston_pin', [(-reach, 0.0), (-reach, pin_r), (reach, pin_r), (reach, 0.0)], rb_mp_place(pin, Y, X, Z), rb_toon('mp_rod', lights=(), tones=3)); rb_mp_host(wrist, pl)
    rel = lr - lp                                            # the rod swings out of the skirt's open end: it must clear the rim
    rim = (H - hp) / math.cos(rel)
    (se_r, se_t), (be_r, be_in, be_t) = R['small_end'], R['big_end']; w0, w1, w2 = R['wide']; ts = R['thick']
    s0, s1 = se_r * 0.6, L - (be_in + be_r) / 2              # the bar ends inside the big end's metal, clear of its bore
    def half(s):                                             # shoulders under the small end, a slim shank, a flare into the big end
        f = max(0.0, 1.0 - (s - s0) / 0.42); g = max(0.0, (s - (L - be_r - 0.28)) / 0.28)
        return 0.5 * (w1 + (w0 - w1) * f * f) + w2 * g * g
    clear = math.sqrt(ri * ri - (ts / 2) ** 2) - ((H - hp) * math.tan(abs(rel)) + half(rim) / math.cos(rel))
    assert clear > 0.0, ('the rod would pass through the skirt', clear)
    rod_mat = rb_toon('mp_rod', lights=(), tones=3)
    small = rb_turned(K, 'rod_small_end', [(-se_t / 2, pin_r), (-se_t / 2, se_r), (se_t / 2, se_r), (se_t / 2, pin_r)], rb_mp_place(pin, Y, X, Z), rod_mat); rb_mp_host(small, rd)
    big = rb_turned(K, 'rod_big_end', [(-be_t / 2, be_in), (-be_t / 2, be_r), (be_t / 2, be_r), (be_t / 2, be_in)], rb_mp_place(Vector((0, 0, 0)), Y, X, Z), rod_mat); rb_mp_host(big, rd)
    ss = [s1 + (s0 - s1) * k / 30 for k in range(31)]        # from the big end up to the small end
    bar = rb_mp_bar(K, 'rod_bar', [along * s for s in ss], [half(s) for s in ss], ts / 2, side_r, Y, rod_mat); rb_mp_host(bar, rd)
    return {'piston': [body, wrist], 'rod': [small, bar, big], 'body': body, 'pin': pin, 'crown': crown_at, 'up': up, 'side_p': side_p, 'along': along,
            'side_r': side_r, 'half': half, 's': (s0, s1), 'clear': clear, 'place': place}


def rb_mp_assembly_prints(K, P, R, A, Rot):
    """The marks on the piston and rod, laid on in the assembly's own frame: which way is toward us and which is right there."""
    Rt, Tw, Z = rb_mp_frame(); inv = Rot.inverted(); toward = inv @ Tw; right = inv @ Rt; lift = inv @ Z
    pl, rd = RB_MOVING_LABELS['piston'], RB_MOVING_LABELS['rod']; rp, H = P['radius'], P['high']; place = A['place']; Y = Vector((0, 1, 0))
    cream = rb_tone('mp_piston', 2, 0.85); names = []
    ang = lambda v: math.atan2(v.dot(A['side_p']), v.dot(Y))                 # a direction's angle round the piston
    t_front = ang(toward); t_left = ang(-right)                                # the front and the left; degrees from the front toward the left
    def round_from_front(deg): return t_front + (t_left - t_front) * deg / 90.0
    for i, (z0, z1) in enumerate(P['grooves']):
        names.append(rb_mp_plain(rb_mp_open(K, 'piston_groove_%d' % i, [(z0, rp + 0.003), (z1, rp + 0.003)], place, rb_tone('mp_piston', 0)), pl))
    bands = [(0.035, P['grooves'][0][0] - 0.004), (P['grooves'][0][1] + 0.004, P['grooves'][1][0] - 0.004), (P['grooves'][1][1] + 0.004, H - 0.008)]
    for tag, (a0, a1), mat in (('strip', P['strip'], cream), ('edge', P['edge'], rb_tone('mp_piston', 1))):
        ta, tb = round_from_front(a0), round_from_front(a1); ts = [ta + (tb - ta) * k / 16 for k in range(17)]
        for j, (u0, u1) in enumerate(bands):
            names.append(rb_mp_plain(rb_print(K, 'piston_%s_%d' % (tag, j), [(u0, t) for t in ts] + [(u1, t) for t in reversed(ts)],
                                              lambda u, t: place(u, rp + 0.004, t), mat, pl, max_edge=0.04), pl))
    names.append(rb_mp_plain(rb_face(K, 'piston_crown_rim', rb_mp_band(rp - 0.075, rp - 0.035, t_front - math.radians(100), t_front + math.radians(100), n=40),
                                     lambda r, t: place(-0.003, r, t), cream, pl), pl))
    names.append(rb_mp_plain(rb_print(K, 'piston_skirt_edge', [(H - 0.032, round_from_front(a)) for a in range(-25, 91, 5)] + [(H - 0.008, round_from_front(a)) for a in range(90, -26, -5)],
                                      lambda u, t: place(u, rp + 0.004, t), cream, pl, max_edge=0.04), pl))
    hw, sa, sb = R['web']; ts = R['thick']; s1 = A['s'][1]; along, side_r = A['along'], A['side_r']   # the rod's sunk web, on the side toward us
    near = -1.0 if toward.y < 0 else 1.0
    sl = [sa + (s1 - sb - sa) * k / 12 for k in range(13)]
    web = [(s, -hw / 2) for s in sl] + [(s, hw / 2) for s in reversed(sl)]
    names.append(rb_mp_plain(rb_print(K, 'rod_web', web, lambda s, w: along * s + side_r * w + Y * near * (ts / 2 + 0.003), rb_tone('mp_rod', 0, 0.10), rd, max_edge=0.05), rd))
    return names


def rb_mp_impeller(K, P):
    """The impeller, sitting on its back plate: the plate rising to a hub with a bore, and curved blades standing on it."""
    label = RB_MOVING_LABELS['impeller']; Rt, Tw, Z = rb_mp_frame(); base = Rt * P['at'][0] - Tw * P['at'][1]; prof = list(P['profile']); b = P['bore']
    metal = rb_toon('mp_wheel', lights=(), tones=3); place = rb_mp_place(base, Z, Vector((1, 0, 0)), Vector((0, 1, 0))); cream = rb_tone('mp_wheel', 2, 0.85)
    body = rb_turned(K, 'impeller', [(0.0, b)] + prof + [(prof[-1][0], b)], place, metal); rb_mp_host(body, label); names = [body.name]
    body.data.materials.append(rb_toon('mp_wheel_rim', lights=(), tones=3))
    for p in body.data.polygons:                              # the back plate's edge
        c = p.center - base
        if abs(p.normal.z) < 0.5 and c.z < prof[1][0] + 0.01 and Vector((c.x, c.y, 0)).length > prof[2][1] - 0.02: p.material_index = 1
    rb_mp_plain(rb_mp_open(K, 'impeller_bore', [(prof[-1][0] + 0.002, b - 0.004), (0.0, b - 0.004)], place, rb_flat('bore')), label)
    (z0, ra), (z1, rb) = prof[1], prof[2]                    # light on the plate's rim toward us and the left, and round the hub's top
    rb_mp_plain(rb_print(K, 'impeller_rim_light', rb_mp_band(ra - 0.06, ra - 0.012, math.radians(170), math.radians(305)),
                         lambda r, t: place(z0 + (z1 - z0) * (ra - r) / (ra - rb) + 0.003 if r > rb else z1 + 0.003, r, t), cream, label, max_edge=0.04), label)
    for q, (t0, t1) in enumerate(((0.0, math.pi), (math.pi, 2 * math.pi))):
        rb_mp_plain(rb_face(K, 'impeller_hub_light_%d' % q, rb_mp_band(b + 0.022, prof[-2][1] - 0.012, t0, t1), lambda r, t: place(prof[-1][0] + 0.003, r, t), cream, label), label)
    def plate(r):                                           # how high the plate's upper surface is at a radius
        top = prof[2:]
        for (za, r0), (zb, r1) in zip(top, top[1:]):
            if r1 <= r <= r0: return za + (zb - za) * (r0 - r) / (r0 - r1) if r0 > r1 else zb
        return top[-1][0] if r < top[-1][1] else top[0][0]
    r0, r1 = P['blade_from'], P['blade_to']; h0, hm, h1, dip = P['blade_high']; m = 28; half = P['blade_thick'] / 2; sweep = math.radians(P['sweep']); tilt = math.tan(math.radians(P['tilt']))
    at = lambda q, turn: Vector(((r0 + (r1 - r0) * q) * math.cos(turn + sweep * q), (r0 + (r1 - r0) * q) * math.sin(turn + sweep * q), 0.0))
    topz = lambda q: h0 + (hm - h0) * min(q / dip, 1.0) + (h1 - hm) * max(0.0, (q - dip) / (1 - dip)) ** 1.5   # down from the hub to a dip, then up to a pointed tip
    poke = lambda q, turn: Vector((math.cos(turn + sweep * q), math.sin(turn + sweep * q), 0.0)) * (P['tip'] * q ** 5)   # so the outer top corner sticks out to a point
    for k in range(P['blades']):
        turn = math.radians(P['phase']) + 2 * math.pi * k / P['blades']; vs = []      # no blade points straight at us
        for i in range(m + 1):
            f = i / m; c = at(f, turn); r = r0 + (r1 - r0) * f; top = topz(f)
            d = (at(min(f + 1e-3, 1.0), turn) - at(max(f - 1e-3, 0.0), turn)).normalized(); side = Vector((-d.y, d.x, 0.0)) * half; low = plate(r) - 0.02
            lean = side.normalized() * (tilt * (top - plate(r)))               # the blade is pitched: its top edge stands off to one side
            out = poke(f, turn)
            vs += [tuple(base + c - side + Z * low), tuple(base + c + side + Z * low), tuple(base + c + side + lean + out + Z * top), tuple(base + c - side + lean + out + Z * top)]
        fs = [(0, 1, 2, 3), (4 * m + 3, 4 * m + 2, 4 * m + 1, 4 * m)]
        for i in range(m):
            for j in range(4): fs.append((4 * i + j, 4 * (i + 1) + j, 4 * (i + 1) + (j + 1) % 4, 4 * i + (j + 1) % 4))
        blade = pw_smooth(mesh(K, 'impeller_blade_%d' % k, vs, fs, metal, False), 30); rb_mp_host(blade, label); names.append(blade.name)
        def edge(f, w, turn=turn):                           # the blade's top edge, which looks up at the light
            d = (at(min(f + 1e-3, 1.0), turn) - at(max(f - 1e-3, 0.0), turn)).normalized()
            r = r0 + (r1 - r0) * f; top = topz(f)
            return base + at(f, turn) + poke(f, turn) + Vector((-d.y, d.x, 0.0)) * (w + tilt * (top - plate(r))) + Z * (top + 0.003)
        fr = [0.02 + 0.96 * q / 24 for q in range(25)]
        rb_mp_plain(rb_print(K, 'impeller_blade_light_%d' % k, [(f, 0.72 * half) for f in fr] + [(f, -0.72 * half) for f in reversed(fr)], edge, cream, label, max_edge=0.04), label)
    blades = [bpy.data.objects[nm] for nm in names[1:]]
    apart = min(rb_mp_gap([blades[k]], [blades[(k + 1) % len(blades)]]) for k in range(len(blades)))
    print('PART the blades stay %.3f apart' % apart); assert apart > 0.02, ('two blades pass through each other', apart)
    return [bpy.data.objects[nm] for nm in names]


def rb_mp_stand(K, A, S, gear):
    """Stand the piston and rod: lean their plane back and turn it, set the big end's rim on the ground, then push them back until the
    piston just touches the gear. Returns the matrix that puts them in the world."""
    Rt, Tw, Z = rb_mp_frame()
    assert (Tw - Vector((0, -1, 0))).length < 1e-6 and (Rt - Vector((1, 0, 0))).length < 1e-6, ('the view is not the one this file was set up for', Tw, Rt)
    Rot = Matrix.Rotation(-math.radians(S['turn']), 4, 'Z') @ Matrix.Rotation(-math.radians(S['back']), 4, 'X')
    low = min((Rot @ v.co for v in A['rod'][2].data.vertices), key=lambda q: q.z)       # the big end's lowest point
    gear_tree, gear_vs = rb_mp_tree([gear])
    body_local = [Rot @ v.co for v in A['body'].data.vertices]; body_fs = [tuple(p.vertices) for p in A['body'].data.polygons]
    def placed(depth): return Vector((S['across'], depth, 0.0)) - low
    def gap(depth):
        sh = placed(depth); tree = BVHTree.FromPolygons([v + sh for v in body_local], body_fs)
        if tree.overlap(gear_tree): return 0.0
        return min(min(gear_tree.find_nearest(v + sh)[3] for v in body_local), min(tree.find_nearest(v)[3] for v in gear_vs))
    near = -1.5; far = None                                  # step back until the piston first meets the gear, then close in
    assert gap(near) > 0.0, ('the piston starts inside the gear', gap(near))
    for k in range(1, 90):
        if gap(-1.5 + 0.05 * k) == 0.0: far = -1.5 + 0.05 * k; near = far - 0.05; break
    assert far is not None, ('the piston does not reach the gear',)
    for _ in range(40):
        mid = (near + far) / 2
        if gap(mid) > 0.0: near = mid
        else: far = mid
    return Matrix.Translation(placed(near)) @ Rot, gap(near), near


def rb_mp_statics(A, P, R, S, gear, M):
    """The forces on the piston and rod where they rest: the big end on the ground, the piston on the gear, the wrist pin between
    them, which turns freely. Two resting places leave the parts free to swing about the line through them, so their weight must
    hang in the upright plane through that line; the build checks how far off it is."""
    def mass(objs, rho):
        tot = 0.0; c = Vector((0, 0, 0))
        for ob in objs:
            v, cc = rb_mp_weight(ob); tot += v * rho; c += cc * (v * rho)
        return tot, c / tot
    mp, cp = mass(A['piston'], P['density']); mr, cr = mass(A['rod'], R['density']); mt = mp + mr; com = (cp * mp + cr * mr) / mt
    G = min((v.co for v in A['rod'][2].data.vertices), key=lambda q: q.z)
    gear_tree, gear_vs = rb_mp_tree([gear]); body_tree, body_vs = rb_mp_tree([A['body']])
    pairs = [(gear_tree.find_nearest(v), v, 1.0) for v in body_vs] + [(body_tree.find_nearest(v), v, -1.0) for v in gear_vs]
    (loc, nrm, _, dist), v, sign = min(pairs, key=lambda q: q[0][3])
    C = (loc + v) / 2; n = nrm.normalized() * sign                  # the push on the piston: out of the gear, into the piston
    a = C - G; ah = a.normalized(); W = Vector((0, 0, -mt))
    m = -(com - G).cross(W); off = m.dot(ah) / mt                      # how far the weight hangs off the upright plane through the two rests
    m = m - ah * m.dot(ah); F0 = m.cross(a) / a.dot(a)
    pin = M @ A['pin']; pax = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); Wp = Vector((0, 0, -mp))
    k = (C - pin).cross(ah).dot(pax); t = (-(cp - pin).cross(Wp).dot(pax) - (C - pin).cross(F0).dot(pax)) / k
    F = F0 + ah * t; FG = -W - F
    Nc = F.dot(n); grip_c = (F - n * Nc).length / max(Nc, 1e-9); grip_g = Vector((FG.x, FG.y, 0)).length / max(FG.z, 1e-9)
    return {'off': off, 'Nc': Nc / mt, 'Ng': FG.z / mt, 'grip_gear': grip_c, 'grip_ground': grip_g, 'C': C, 'G': G, 'F': F, 'com': com, 'mass': mt}


def build_moving_parts():
    rb_setup('moving_parts'); col = open_collection('ICON_moving_parts'); K = Kit(col)
    gear, g = rb_mp_gear(K, RB_MOVING['gear'])
    P, R, S = RB_MOVING['piston'], RB_MOVING['rod'], RB_MOVING['stand']
    A = rb_mp_assembly(K, P, R); objs = A['piston'] + A['rod']
    def settle(turn):                                         # stand them at this turn, read the forces, take them back to their own frame
        S2 = dict(S, turn=turn); M, touch, depth = rb_mp_stand(K, A, S2, gear)
        for ob in objs: ob.data.transform(M); ob.data.update()
        st = rb_mp_statics(A, P, R, S2, gear, M); back = M.inverted()
        for ob in objs: ob.data.transform(back); ob.data.update()
        return M, touch, depth, st
    turns = [S['turn'], S['turn'] + 2.0]; runs = [settle(t) for t in turns]
    for _ in range(10):                                       # turn them until their weight hangs in the plane through the two rests
        if abs(runs[-1][3]['off']) < 0.0015: break
        (t0, t1), (f0, f1) = turns[-2:], (runs[-2][3]['off'], runs[-1][3]['off'])
        turns.append(max(-10.0, min(40.0, t1 - f1 * (t1 - t0) / (f1 - f0)))); runs.append(settle(turns[-1]))
    M, touch, depth, st = runs[-1]; turn = turns[-1]
    names = [ob.name for ob in objs] + [ob.name for ob in rb_mp_assembly_prints(K, P, R, A, M.to_3x3().to_4x4())]
    for nm in names: bpy.data.objects[nm].data.transform(M)
    for ob in objs: ob.data.update()
    pax = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    for ob in A['rod']: rb_mp_sides(ob, pax, rb_toon('mp_rod_edge', lights=(), tones=3), rb_tone('mp_rod_edge', 2, 0.85))
    print('PART the piston leans on the gear: gap %.4f; the big end rests %.3f back; their plane turns %.1f degrees; the rod clears the skirt by %.3f' % (touch, depth, turn, A['clear']))
    print('PART forces: weight off the line through the rests %.4f; push on the piston %.2f and on the ground %.2f of the weight; grip needed at the gear %.2f, on the ground %.2f'
          % (st['off'], st['Nc'], st['Ng'], st['grip_gear'], st['grip_ground']))
    assert abs(st['off']) < 0.0015, ('the piston and rod would fall sideways', st['off'])
    assert st['Nc'] > 0 and st['Ng'] > 0, ('the piston would fall away from the gear', st)
    assert max(st['grip_gear'], st['grip_ground']) <= S['grip'], ('the piston and rod would slip', st)
    # the gear: the piston's push and its own weight must come down between the two teeth it stands on and inside its thickness
    Fg = -st['F']; Wg = Vector((0, 0, -g['mass'])); Ft = Fg + Wg; Mo = st['C'].cross(Fg) + g['centre'].cross(Wg)
    q = Vector((-Mo.y / Ft.z, Mo.x / Ft.z, 0.0)) if abs(Ft.z) > 1e-9 else None
    mid = sum(g['feet'], Vector((0, 0, 0))) / len(g['feet']); qa = (q - mid).dot(g['e1']); qf = (q - mid).dot(g['front'])
    fs = [(v - mid).dot(g['front']) for v in g['feet']]
    print('PART the gear (%.1f times the piston and rod) presses down %.3f from its middle along its face (teeth at %.3f) and %.3f toward us from where it touches the ground (%.3f to %.3f)'
          % (g['mass'] / st['mass'], qa, g['span'], qf, min(fs), max(fs)))
    assert abs(qa) < 0.8 * g['span'], ('the gear would roll over', qa)
    # the gear leans back as in the drawing, by the owner's call (10 December): it would fall over backwards without a support
    print('PART the gear leans back %.0f degrees as drawn, by the owner\'s call; it stands only if held (%.3f behind its back edges)' % (RB_MOVING['gear']['back'], -qf))
    print('PART gear lowest point %.4f' % g['low']); assert abs(g['low']) < 2e-3
    impeller = rb_mp_impeller(K, RB_MOVING['impeller'])
    for tag, a, b in (('gear-impeller', [gear], impeller), ('piston-impeller', A['piston'], impeller), ('rod-impeller', A['rod'], impeller), ('rod-gear', A['rod'], [gear])):
        gp = rb_mp_gap(a, b); print('PART gap %s %.3f' % (tag, gp)); assert gp > 0.01, ('two parts touch', tag, gp)
    for kind, objs in (('rod', A['rod']), ('impeller', impeller)):
        low = min(v.co.z for ob in objs for v in ob.data.vertices); print('PART %s lowest point %.4f' % (kind, low)); assert abs(low) < 2e-3, ('not on the ground', kind, low)
    Rt, U = RB_VIEW['right'], RB_VIEW['up']                   # where the parts land in the picture, against the drawing (512 px, from the gear's middle)
    sc = lambda p: ((p - g['O']).dot(Rt) * 140.0, -(p - g['O']).dot(U) * 140.0)
    Tw = rb_mp_frame()[1]; hub = Rt * 0 + rb_mp_frame()[0] * RB_MOVING['impeller']['at'][0] - Tw * RB_MOVING['impeller']['at'][1] + Vector((0, 0, RB_MOVING['impeller']['profile'][-1][0]))
    for tag, p, want in (('crown', M @ A['crown'], (185, -88)), ('big end', M @ Vector((0, 0, 0)), (238, 145)), ('hub top', hub, (43, 112))):
        x, y = sc(p); print('PART picture %s at (%.0f, %.0f), drawing (%d, %d)' % (tag, x, y, want[0], want[1]))
    hosts = [ob.name for ob in [gear] + A['piston'] + A['rod'] + impeller]
    info = rb_contract(K, hosts, 'three machine parts: a spur gear on two teeth leaning back, a piston on its rod leaning back against the gear with the big end on the ground, an impeller on its back plate in front', 'moving_parts_v5')
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too
    info['dimensions'] = RB_MOVING
    return info
