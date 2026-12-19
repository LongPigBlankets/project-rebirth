# Insulator, for Rebirth's kit pipeline: a porcelain insulator standing on its flanged base, with a nut and stud on top, and a rubber
# grommet lying beside it, after the game's Insulator icon (an AI drawing).
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Everything is built from
# numbers: the porcelain is one turned shape with three sheds, standing in a steel base with bolt holes; the nut (a hexagon) and the
# stud are one turned steel piece. The grommet lies on its side and rests where it would stay. The build stops if anything is off the
# ground or the two overlap on it.
#
# Version 2 (owner on the version 1s: "the materials and the way light hits them are all wrong", then "Yes, redo the eight"; and on
# Sheet: aim "closer to the mockup layour and colours and shapes"). The drawing's shapes, seen nearly head-on as drawn: a tall post
# whose three sheds are cones with rounded rims, a short stem showing between each, a longer stem below them on a small grey flange,
# the nut straight on the top shed with the stud above it; the red grommet (a flange, a groove and a body) lies in front of the base
# on the right, the hole toward the viewer.
# Each material's tones are set so its lit faces show the drawing's colours; cream lies in a streak down each shed's lit side, up the
# stud and along the grommet; dark ink dots go on the shade. The drawing is tall and narrow but the icon must fill a square, so the
# grommet is larger than drawn (evenly) and sits further right.
import math
import bpy
from mathutils import Vector

RB_VIEWS['insulator'] = {'yaw': 0.0, 'elevation': 12.0}       # it stands up, seen nearly head-on, as drawn: the stem shows between the sheds
RB_PALETTE['ins_porcelain'] = {'ramp': ((170, 134, 84), (206, 170, 116), (242, 210, 165)), 'gloss': True}    # lit: the drawing's glazed porcelain
RB_PALETTE['ins_steel'] = {'ramp': ((88, 91, 99), (150, 148, 152), (184, 180, 184)), 'gloss': True}          # lit: the drawing's grey steel
RB_PALETTE['ins_rubber'] = {'ramp': ((112, 36, 28), (175, 57, 31), (200, 69, 42)), 'gloss': True}           # lit: the drawing's red rubber
RB_INSULATOR_LABELS = {'porcelain': 1, 'steel': 2, 'rubber': 3, 'stud': 4}
RB_INSULATOR = {
    'post': {'at': (-0.30, 0.20),
             # the base: its flange's radius and thickness, a low collar (radius, height), bolt holes (count, radius, circle, first angle)
             'flange': (0.48, 0.13), 'collar': (0.30, 0.05), 'holes': (4, 0.05, 0.39, 0.0),
             # the porcelain: the stem's radius below the sheds, where the first shed's rim sits, how many sheds and how far apart, then
             # one shed as (height above its rim's underside, radius): in under it, round the rim, up its cone to the stem, which runs straight on to the next
             'stem': 0.27, 'first': 0.42, 'sheds': 3, 'pitch': 0.60,
             'shed': ((0.08, 0.27), (0.04, 0.40), (0.012, 0.54), (0.0, 0.60), (0.022, 0.638), (0.058, 0.650), (0.092, 0.636), (0.118, 0.60),
                      (0.22, 0.46), (0.31, 0.35), (0.375, 0.29), (0.40, 0.27)),
             'neck': (0.24, 0.10),
             # on top: the nut (to a flat, height), the stud (radius, how far it stands above the nut)
             'nut': (0.24, 0.22), 'stud': (0.12, 0.36),
             'glint': (0.10, 0.88, 0.16)},
    # the grommet: where its flange's face is, which way it runs, its size, its outside from the flange face as (along, radius), its hole
    'grommet': {'at': (0.99, -0.50), 'runs': 32.0, 'size': 1.5,
                'outer': ((0.0, 0.29), (0.02, 0.32), (0.08, 0.32), (0.10, 0.29), (0.10, 0.22), (0.17, 0.22), (0.17, 0.25), (0.19, 0.28), (0.48, 0.28), (0.52, 0.25)),
                'hole': 0.13},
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


def rb_ins_curve(points, cuts=6):
    """A smooth line through the points (each span a Catmull-Rom curve), so a turned shape has no corners where its numbers are."""
    P = [Vector(p) for p in points]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(cuts):
            t = k / cuts
            out.append(tuple(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out + [tuple(P[-1])]


def rb_ins_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_ins_disc(cx, cy, rad, n=24):
    return [(cx + rad * math.cos(2 * math.pi * q / n), cy + rad * math.sin(2 * math.pi * q / n)) for q in range(n)]


def rb_ins_lens(a0, a1, wide, n=20, power=0.5):
    """A long pointed shape from a0 to a1, `wide` across at its middle: the outline of a highlight."""
    side = [(a0 + (a1 - a0) * k / n, wide * math.sin(math.pi * k / n) ** power) for k in range(n + 1)]
    return side + [(u, -d) for u, d in reversed(side[1:-1])]


def rb_ins_post(K, P):
    """The insulator: a steel base, the porcelain with its sheds, and the nut and stud on top. It stands on its base."""
    L = RB_INSULATOR_LABELS; base = Vector((P['at'][0], P['at'][1], 0.0)); names = []
    upright = lambda u, r, t: base + Vector((r * math.cos(t), r * math.sin(t), u))
    steel = rb_toon('ins_steel', lights=(), tones=3); cream_s = rb_tone('ins_steel', 2, 0.85); cream_p = rb_tone('ins_porcelain', 2, 0.85)
    fr, ft = P['flange']; cr, ch = P['collar']; e = 0.02
    foot = rb_spun(K, 'insulator_base', [(0.0, 0.0), (0.0, fr - e), (e, fr), (ft - e, fr), (ft, fr - e), (ft, cr), (ft + ch, cr), (ft + ch, 0.0)], upright, steel, n=144)
    foot['part_label'] = L['steel']; noink(foot); names.append(foot.name)
    count, hole, circle, a0 = P['holes']
    for k in range(count):                                    # the bolt holes, dark on the flange
        t = math.radians(a0) + 2 * math.pi * k / count
        rb_ins_plain(rb_face(K, 'insulator_base_hole_%d' % k, rb_ins_disc(circle * math.cos(t), circle * math.sin(t), hole), lambda x, y: base + Vector((x, y, ft + 0.003)), rb_flat('bore'), L['steel']), L['steel'])
    lit = RB_VIEW['up'] - RB_VIEW['right']; t_lit = math.atan2(lit.y, lit.x)                                                  # the flange's rim on the side the light comes from
    band = [(fr - 0.06, t_lit + math.radians(70) * (2 * k / 20 - 1)) for k in range(21)] + [(fr - 0.025, t_lit + math.radians(70) * (1 - 2 * k / 20)) for k in range(21)]
    rb_ins_plain(rb_face(K, 'insulator_base_light', band, lambda q, t: base + Vector((q * math.cos(t), q * math.sin(t), ft + 0.003)), cream_s, L['steel']), L['steel'])
    # the porcelain: one turned shape, standing in the collar
    stem = P['stem']; z = ft + ch - 0.02; line = [(z, 0.0), (z, stem)]; bells = []
    for i in range(P['sheds']):
        z0 = P['first'] + P['pitch'] * i; shed = rb_ins_curve([(z0 + h, r) for h, r in P['shed']], 5)
        if i == 0: line += [(z0 + P['shed'][0][0] - 0.04, stem)]
        line += shed; bells.append(rb_ins_curve([(z0 + h, r) for h, r in P['shed'][7:]], 8))
    nr, nh = P['neck']; top = line[-1][0] + nh; line += [(top - 0.03, nr), (top, nr - 0.02), (top, 0.0)]
    body = rb_spun(K, 'insulator_porcelain', line, upright, rb_toon('ins_porcelain', lights=(), tones=3), n=160)
    body['part_label'] = L['porcelain']; noink(body); names.append(body.name)
    half = Vector(SUN_DIR) + RB_VIEW['back']; t0 = math.atan2(half.y, half.x); g0, g1, wide = P['glint']                      # a cream streak down each bell, on its lit side
    for i, bell in enumerate(bells):
        def on(s, d, bell=bell):
            f = s * (len(bell) - 1); k = min(int(f), len(bell) - 2); (za, ra), (zb, rb) = bell[k], bell[k + 1]; zz, rr = za + (zb - za) * (f - k), ra + (rb - ra) * (f - k)
            return base + Vector(((rr + 0.005) * math.cos(t0 + d), (rr + 0.005) * math.sin(t0 + d), zz + 0.004))
        rb_ins_plain(rb_print(K, 'insulator_glint_%d' % i, rb_ins_lens(g0, g1, wide), on, cream_p, L['porcelain'], max_edge=0.03), L['porcelain'])
    rb_ins_plain(rb_print(K, 'insulator_stem_glint', rb_ins_lens(z + 0.05, P['first'] + 0.03, 0.20, n=12),
                          lambda u, d: upright(u, stem + 0.004, t0 + d), cream_p, L['porcelain'], max_edge=0.03), L['porcelain'])
    # the nut and stud: one turned steel piece; the nut is a hexagon with its corners lightly chamfered, a flat toward the viewer
    f, hh = P['nut']; sr, sh = P['stud']; z = top - 0.02
    view = -RB_VIEW['back']; tv = math.atan2(view.y, view.x)
    hexagon = lambda t: f / math.cos(((t - tv + math.pi / 6) % (math.pi / 3)) - math.pi / 6)
    def chamfered(a):
        cone = f * 1.075 + min(a, hh - a) / math.tan(math.radians(30.0))
        return lambda t: min(hexagon(t), cone)
    n0 = z; n1 = n0 + hh; tip = n1 + sh
    stations = [(n0, 0.0)] + [(n0 + hh * k / 16, chamfered(hh * k / 16)) for k in range(17)] + [(n1, sr), (tip - 0.04, sr), (tip, sr - 0.035), (tip, 0.0)]
    stud = rb_spun(K, 'insulator_stud', stations, upright, steel, n=144); stud['part_label'] = L['stud']; noink(stud); names.append(stud.name)
    rb_ins_plain(rb_print(K, 'insulator_stud_glint', rb_ins_lens(n1 + 0.05, tip - 0.06, 0.28, n=12),
                          lambda u, d: upright(u, sr + 0.004, t0 + d), cream_s, L['stud'], max_edge=0.03), L['stud'])
    print('PART insulator stands %.3f high on a base %.3f across; its sheds %.3f across' % (tip, 2 * fr, 2 * max(r for h, r in P['shed'])))
    return names, [(base.xy, fr)]


def rb_ins_lying(outer, length):
    """How a round thing lies on level ground: (its tilt, far end down, in radians; how high its axis is at u = 0). `outer` is its
    outside as (u, r). It touches the ground under its near half and under its far half."""
    def gap(tilt):
        h = [(u, -r * math.cos(tilt) - u * math.sin(tilt)) for u, r in outer]
        return min(z for u, z in h if u <= length / 2), min(z for u, z in h if u > length / 2)
    lo, hi = -0.6, 0.6
    for _ in range(50):
        mid = (lo + hi) / 2; near, far = gap(mid)
        if far > near: lo = mid
        else: hi = mid
    tilt = (lo + hi) / 2; near, far = gap(tilt)
    assert abs(near - far) < 1e-4, ('it does not rest on both ends', near, far)
    return tilt, -min(near, far)


def rb_ins_grommet(K, P):
    """The rubber grommet: a flange, a groove and a body, with a hole through it, lying on its side."""
    label = RB_INSULATOR_LABELS['rubber']; k = P['size']; outer = [(u * k, r * k) for u, r in P['outer']]; rh = P['hole'] * k; length = outer[-1][0]
    tilt, high = rb_ins_lying(outer, length)
    phi = math.radians(P['runs']); flat = Vector((math.cos(phi), math.sin(phi), 0.0)); up = Vector((0, 0, 1))
    along = flat * math.cos(tilt) - up * math.sin(tilt); e2 = up * math.cos(tilt) + flat * math.sin(tilt); e1 = up.cross(flat)
    origin = Vector((P['at'][0], P['at'][1], 0.0)) + up * high
    place = lambda u, r, t: origin + along * u + (e1 * math.cos(t) + e2 * math.sin(t)) * r
    body = rb_turned(K, 'insulator_grommet', [(0.0, rh)] + outer + [(length, rh)], place, rb_toon('ins_rubber', lights=(), tones=3)); body['part_label'] = label; noink(body)
    vs = [tuple(place(u, rh - 0.004, 2 * math.pi * q / 72)) for u in (-0.002, length + 0.002) for q in range(72)]          # the hole is dark inside
    rb_ins_plain(mesh(K, 'insulator_grommet_hole', vs, [(q, (q + 1) % 72, 72 + (q + 1) % 72, 72 + q) for q in range(72)], rb_flat('bore'), False), label)
    rb_ins_plain(rb_face(K, 'insulator_grommet_dark', rb_ins_disc(0.0, 0.0, rh - 0.002, 36), lambda x, y: origin + along * (length * 0.6) + e1 * x + e2 * y, rb_flat('bore'), label), label)
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); tg = math.atan2(half.dot(e2), half.dot(e1)); cream = rb_tone('ins_rubber', 2, 0.6)
    r_rim, r_body = outer[1][1], outer[8][1]                  # light: a streak along the body, and a crescent round the flange's rim
    rb_ins_plain(rb_print(K, 'insulator_grommet_glint', rb_ins_lens(outer[7][0] + 0.03 * k, length - 0.05 * k, 0.17, n=16),
                          lambda u, d: place(u, r_body + 0.004, tg + d), cream, label, max_edge=0.03), label)
    um, uw = (outer[1][0] + outer[2][0]) / 2, (outer[2][0] - outer[1][0]) / 2
    rb_ins_plain(rb_print(K, 'insulator_grommet_rim', [(um + d, a) for a, d in rb_ins_lens(-0.75, 0.55, uw, n=20)],
                          lambda u, d: place(u, r_rim + 0.004, tg + d), cream, label, max_edge=0.02), label)
    print('PART grommet lies tilted %.2f degrees, its axis %.3f high at the flange' % (math.degrees(tilt), high))
    return [body.name], [((origin + along * u).xy, r_rim) for u in (0.05 * k, length * 0.5, length)]


def build_insulator():
    rb_setup('insulator'); col = open_collection('ICON_insulator'); K = Kit(col); hosts = []; feet = {}
    for kind, make in (('post', rb_ins_post), ('grommet', rb_ins_grommet)):
        names, feet[kind] = make(K, RB_INSULATOR[kind]); hosts += names
        low = min(v.co.z for nm in names for v in bpy.data.objects[nm].data.vertices); print('PART %s lowest point %.4f' % (kind, low))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
    gap = min((p - q).length - ra - rb for p, ra in feet['post'] for q, rb in feet['grommet']); print('PART gap post-grommet %.3f' % gap)
    assert gap > 0.0, ('the grommet touches the insulator on the ground', gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'a porcelain insulator standing on its flanged steel base, a nut and stud on top, and a red rubber grommet lying beside it', 'insulator_v2')
    info['dimensions'] = RB_INSULATOR
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    return info
