# Sheet, for Rebirth's kit pipeline: four kinds of sheet, one per grade, after the game's Sheet icon (an AI drawing): a hand-beaten
# plate, a corrugated sheet, a coated flat sheet with a rolled hem, and a thin copper sheet with one end curled up.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace.
#
# Version 3 (owner on version 2: "try again, aiming for closer to the mockup layour and colours and shapes"). The drawing is a pile
# seen from well above and turned: the beaten plate behind on the left, the corrugated sheet behind on the right, the coated sheet
# in the middle with its hem rolled up over its far edge, and the copper sheet across the front, its left end curled up and over so
# its cut end points right. Here the plate, the corrugated sheet and the copper lie on the ground, each turned as drawn, footprints
# apart; the coated sheet lies over the front of the plate and the corrugated sheet, and the build works out where it settles (a rigid
# sheet comes to rest where its middle is lowest without passing into anything under it: one or two corners on the ground, the rest
# on the plate and the corrugations). The build stops if two footprints on the ground meet or anything else is off the ground. Each material's tones are set so
# that its lit face shows the drawing's colour (v2's lit faces came out paler than the drawing). The plate is a chipped slab with
# lens-shaped hammer marks; the corrugated sheet's cut edges show its waves; the copper curl is as tall as the drawing's.
import math
import bpy
from mathutils import Vector

RB_VIEWS['sheet'] = {'yaw': 0.0, 'elevation': 38.0}          # a pile seen from well above, as drawn
RB_PALETTE['sheet_plate'] = {'ramp': ((42, 44, 62), (70, 72, 88), (100, 101, 116)), 'gloss': True}      # lit face: the drawing's dark grey plate
RB_PALETTE['sheet_zinc'] = {'ramp': ((70, 82, 104), (100, 111, 128), (125, 135, 149)), 'gloss': True}   # lit face: the drawing's grey corrugations
RB_PALETTE['sheet_blue'] = {'ramp': ((36, 52, 84), (58, 84, 120), (83, 113, 151)), 'gloss': True}       # lit face: the drawing's steel blue
RB_PALETTE['sheet_copper'] = {'ramp': ((90, 41, 36), (124, 54, 40), (158, 70, 50)), 'gloss': True}     # lit face: the drawing's copper; inside the curl its dark brown
RB_PALETTE['sheet_copper_glow'] = {'ramp': ((158, 70, 50), (202, 108, 71), (232, 150, 104)), 'gloss': True}  # the drawing's bright orange along the curl's top
RB_SHEET_LABELS = {'plate': 1, 'corrugated': 2, 'coated': 3, 'copper': 4}
RB_SHEET = {
    # the beaten plate: its middle, its turn, thickness, chipped outline; hammer marks (where, half length, half width, turn)
    'plate':      {'at': (-0.70, 1.10), 'turn': 22.0, 'thick': 0.12, 'scale': 0.86,
                   'outline': ((-0.80, -0.28), (-0.55, -0.46), (-0.22, -0.42), (0.04, -0.50), (0.40, -0.44), (0.70, -0.34), (0.76, -0.06), (0.66, 0.20),
                               (0.74, 0.42), (0.40, 0.48), (0.12, 0.40), (-0.20, 0.48), (-0.56, 0.38), (-0.66, 0.16), (-0.82, 0.02)),
                   'dents': ((-0.38, 0.12, 0.17, 0.07, 12.0), (0.10, -0.18, 0.16, 0.065, -6.0), (0.42, 0.20, 0.15, 0.06, 10.0))},
    # the corrugated sheet, lying on its troughs: its middle, its turn, across and along its corrugations, wave length and half depth, thickness; cream along each crest (share of a wave)
    'corrugated': {'at': (0.80, 1.74), 'turn': -16.0, 'wide': 1.10, 'deep': 1.80, 'wave': 0.20, 'swing': 0.035, 'thick': 0.022, 'crest': 0.34},
    # the coated sheet: its middle, its turn, width, depth, thickness, its hem rolled up over its far edge (radius, sweep, tighten); two cream streaks (from, to as (across, depth), half width)
    'coated':     {'at': (0.30, 0.50), 'turn': 7.0, 'wide': 1.50, 'deep': 0.92, 'thick': 0.026, 'hem': (0.085, 262.0, 0.25),
                   'glints': (((-0.62, 0.05), (-0.05, 0.34), 0.05), ((-0.55, -0.16), (-0.20, 0.02), 0.03))},
    # the copper sheet: the middle of its flat part, its turn, flat length, width, thickness; its curl at the left end (radius, sweep, tighten)
    'copper':     {'at': (0.16, -1.06), 'turn': -18.0, 'long': 1.62, 'wide': 1.16, 'thick': 0.026, 'curl': (0.54, 205.0, 0.12)},
}


def rb_sheet_turn(P):
    """Where a sheet's own (x, y, z) lands in the world: turned about its middle, then moved there."""
    a = math.radians(P['turn']); c, s = math.cos(a), math.sin(a); ox, oy = P['at']
    return lambda x, y, z: Vector((ox + x * c - y * s, oy + x * s + y * c, z))


def rb_sheet_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_sheet_inside(point, outline):
    x, y = point; hit = False
    for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): hit = not hit
    return hit


def rb_sheet_slab(K, name, corners, z0, z1, mat):
    n = len(corners); vs = [(x, y, z) for z in (z0, z1) for x, y in corners]
    return mesh(K, name, vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat, False)


def rb_sheet_outward(vs, fs):
    volume = sum(Vector(vs[f[0]]).dot(Vector(vs[f[i]]).cross(Vector(vs[f[i + 1]]))) for f in fs for i in range(1, len(f) - 1))
    return fs if volume > 0.0 else [tuple(reversed(f)) for f in fs]


def rb_sheet_strip(K, name, line, wide, thick, to_world, mat, side=1.0):
    """A sheet bent along its length: `line` is one face's section as (along, height) points; `wide` across, `thick` through, laid to
    the line's left (side 1) or right (side -1). A closed solid."""
    m = len(line); rings = []
    for i, (u, z) in enumerate(line):
        (ua, za), (ub, zb) = line[max(i - 1, 0)], line[min(i + 1, m - 1)]; d = Vector((ub - ua, zb - za)).normalized(); nu, nz = -d.y * thick * side, d.x * thick * side
        rings.append([to_world(u, -wide / 2, z), to_world(u + nu, -wide / 2, z + nz), to_world(u + nu, wide / 2, z + nz), to_world(u, wide / 2, z)])
    vs = [tuple(p) for ring in rings for p in ring]
    fs = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * (i + 1) + (k + 1) % 4, 4 * (i + 1) + k) for i in range(m - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * (m - 1) + k for k in range(4))]
    return pw_smooth(mesh(K, name, vs, rb_sheet_outward(vs, fs), mat, False), 30)


def rb_sheet_curl(line, heading, turn, radius, sweep, tighten, bends=72):
    """Carry a section line on into a curl that tightens as it goes, so it never meets itself."""
    u, z = line[-1]; step = math.radians(sweep) / bends
    for k in range(1, bends + 1):
        r = radius * (1.0 - tighten * k / bends); heading += turn * step
        u += math.cos(heading) * r * step; z += math.sin(heading) * r * step; line.append((u, z))
    return line


def rb_sheet_along(line):
    """Arc length along a section line, and a function giving the point and the left normal at any length."""
    s = [0.0]
    for a, b in zip(line, line[1:]): s.append(s[-1] + (Vector(b) - Vector(a)).length)
    def at(d):
        d = min(max(d, 0.0), s[-1]); i = 0
        while i < len(s) - 2 and s[i + 1] < d: i += 1
        f = (d - s[i]) / max(s[i + 1] - s[i], 1e-9); p = Vector(line[i]).lerp(Vector(line[i + 1]), f); t = (Vector(line[i + 1]) - Vector(line[i])).normalized()
        return p, Vector((-t.y, t.x))
    return s, at


def rb_sheet_lens(a, b, low, high, n=16):
    """A pointed oval, or a slice of one: between `low` and `high` of its half width."""
    ts = [-1.0 + 2.0 * k / n for k in range(n + 1)]
    return [(a * t, b * (1 - t * t) * low) for t in ts] + [(a * t, b * (1 - t * t) * high) for t in reversed(ts[1:-1])]


def rb_sheet_band(a, b, n=24):
    """A long streak with blunt rounded ends, as an outline in (along, across)."""
    ts = [-1.0 + 2.0 * k / n for k in range(n + 1)]
    side = [(a * t, b * (1.0 - t ** 8) ** 0.5) for t in ts]
    return side + [(u, -d) for u, d in reversed(side[1:-1])]


def build_sheet():
    rb_setup('sheet'); col = open_collection('ICON_sheet'); K = Kit(col); L = RB_SHEET_LABELS; hosts = []; feet = {}
    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob
    lit = RB_VIEW['up'] - RB_VIEW['right']                    # the side the light comes from, in the picture
    # the beaten plate, on the ground: a thick chipped slab; its lit edges and the hammer marks' far lips catch the light
    P = RB_SHEET['plate']; at0 = rb_sheet_turn(P); sc = P['scale']; at = lambda x, y, z: at0(x * sc, y * sc, z); top = P['thick']; edge = [tuple(at(x, y, 0.0).xy) for x, y in P['outline']]; feet['plate'] = edge
    plate = add(rb_sheet_slab(K, 'sheet_plate', edge, 0.0, top, rb_toon('sheet_plate', lights=(), tones=3)), L['plate'])
    for i, (x, y, a, b, turn) in enumerate(P['dents']):
        t = math.radians(turn); c, sn = math.cos(t), math.sin(t)
        for part, low, high, tone in (('shade', -0.30, 1.0, (0,)), ('lip', -1.0, -0.30, (2, 0.85))):
            rb_sheet_plain(rb_face(K, 'sheet_plate_dent_%s_%d' % (part, i), rb_sheet_lens(a, b, low, high),
                                   lambda u, v, x=x, y=y, c=c, sn=sn: at(x + (u * c - v * sn) / sc, y + (u * sn + v * c) / sc, top + 0.003), rb_tone('sheet_plate', *tone), L['plate']), L['plate'])
    cream = rb_tone('sheet_plate', 2, 0.85); ol = P['outline']; cx, cy = sum(p[0] for p in ol) / len(ol), sum(p[1] for p in ol) / len(ol)
    for i, (p, q) in enumerate(zip(ol, ol[1:] + ol[:1])):    # a cream line inside each edge that faces the light, as the drawing's chipped edges
        A, B = at(*p, 0.0), at(*q, 0.0); n = Vector((B.y - A.y, A.x - B.x, 0.0)).normalized()
        if n.dot(Vector((A.x + B.x, A.y + B.y, 0)) / 2 - at(cx, cy, 0.0)) < 0: n = -n
        if n.dot(lit) < 0.6 * lit.length or (B - A).length < 0.25: continue
        inset = lambda P_, d, n=n: Vector((P_.x, P_.y, top + 0.003)) - n * d
        lens = [(k / 12, 0.0) for k in range(13)] + [(k / 12, math.sin(math.pi * k / 12) ** 0.6) for k in range(11, 0, -1)]
        rb_sheet_plain(rb_face(K, 'sheet_plate_edge_%d' % i, lens, lambda f, g, A=A, B=B, inset=inset: inset(A.lerp(B, 0.12 + 0.76 * f), 0.022 + 0.045 * g), cream, L['plate']), L['plate'])
    # the corrugated sheet, lying on its troughs; its cut edges show the waves
    C = RB_SHEET['corrugated']; at = rb_sheet_turn(C); W, D, lam, A_, t = C['wide'], C['deep'], C['wave'], C['swing'], C['thick']; n = int(W / lam * 24)
    zb = lambda u: A_ * (1.0 - math.cos(2 * math.pi * (u + W / 2) / lam))
    line = [(-W / 2 + W * k / n, zb(-W / 2 + W * k / n)) for k in range(n + 1)]
    add(rb_sheet_strip(K, 'sheet_corrugated', line, D, t, lambda u, v, z: at(u, v, z), rb_toon('sheet_zinc', lights=(), tones=3)), L['corrugated'])
    feet['corrugated'] = [tuple(at(x, y, 0.0).xy) for x, y in ((-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2))]
    ca = math.radians(C['turn']); corr_W, corr_D, corr_t, corr_zb = W, D, t, zb
    def corr_top(x, y):                                       # the corrugated sheet's top under a ground point, or None
        dx, dy = x - C['at'][0], y - C['at'][1]; u, v = dx * math.cos(ca) + dy * math.sin(ca), -dx * math.sin(ca) + dy * math.cos(ca)
        return corr_zb(u) + corr_t if abs(u) <= corr_W / 2 and abs(v) <= corr_D / 2 else None
    def on_top(u, v):
        dz = (zb(u + 1e-4) - zb(u - 1e-4)) / 2e-4; nn = Vector((-dz, 1.0)).normalized()
        return at(u + nn.x * (t + 0.004), v, zb(u) + nn.y * (t + 0.004))
    for k in range(int(W / lam) + 1):                         # cream along each crest
        c = -W / 2 + (k + 0.5) * lam; h = C['crest'] * lam / 2; u0, u1 = max(c - h, -W / 2 + 0.01), min(c + h, W / 2 - 0.01)
        if u1 - u0 < 0.02: continue
        rb_sheet_plain(rb_print(K, 'sheet_corrugated_crest_%d' % k, [(u0, -D / 2 + 0.02), (u1, -D / 2 + 0.02), (u1, D / 2 - 0.02), (u0, D / 2 - 0.02)], on_top,
                                rb_tone('sheet_zinc', 2, 0.85), L['corrugated'], max_edge=0.03), L['corrugated'])
    # the coated sheet, on the ground, its far edge rolled up and over toward the front
    B = RB_SHEET['coated']; at = rb_sheet_turn(B); W, D, t = B['wide'], B['deep'], B['thick']
    line = rb_sheet_curl([(-D / 2 + D * k / 12, 0.0) for k in range(13)], 0.0, 1.0, *B['hem'])
    # where it settles: its underside is a plane z = a + b*across + c*along resting on the ground, the plate and the corrugated sheet; a rigid
    # sheet comes to rest where its middle is lowest, so find the plane with the least a that stays on or above every support under it
    pts = []
    for i in range(31):
        for j in range(31):
            v, u = -W / 2 + W * i / 30, -D / 2 + D * j / 30; g = at(v, u, 0.0); h = 0.0
            if rb_sheet_inside(g.xy, feet['plate']): h = max(h, top)
            ct = corr_top(g.x, g.y); h = max(h, ct) if ct is not None else h
            pts.append((v, u, h))
    height = lambda b, c: max(h - b * v - c * u for v, u, h in pts)
    pts = [q for q in pts if q[2] > 0.0 or abs(abs(q[0]) - W / 2) < 1e-9 and abs(abs(q[1]) - D / 2) < 1e-9]       # on bare ground only the corners can bind
    def least(fn, lo, hi):                                    # the least of a convex function of one number
        for _ in range(70):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if fn(m1) <= fn(m2): hi = m2
            else: lo = m1
        return (lo + hi) / 2
    best_c = lambda b: least(lambda c: height(b, c), -0.4, 0.4)
    b0 = least(lambda b: height(b, best_c(b)), -0.4, 0.4); c0 = best_c(b0); a0 = height(b0, c0); touch = [(round(v, 2), round(u, 2), round(h, 3)) for v, u, h in pts if a0 + b0 * v + c0 * u - h < 2e-4]
    print('PART the coated sheet settles: middle %.4f up, slope across %.4f, along %.4f; it rests on %d points, e.g. %s' % (a0, b0, c0, len(touch), touch[:1] + touch[-1:]))
    to_world = lambda u, v, z: at(v, u, z + a0 + b0 * v + c0 * u)
    add(rb_sheet_strip(K, 'sheet_coated', line, W, t, to_world, rb_toon('sheet_blue', lights=(), tones=3), side=1.0), L['coated'])
    feet['coated'] = [tuple(at(x, y, 0.0).xy) for x, y in ((-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2 + B['hem'][0]), (-W / 2, D / 2 + B['hem'][0]))]
    lies_on = {('plate', 'coated'), ('corrugated', 'coated')}
    creamb = rb_tone('sheet_blue', 2, 0.85); s, along = rb_sheet_along(line)
    roll = lambda v, d: (lambda p, nn: to_world(p.x - nn.x * 0.004, v, p.y - nn.y * 0.004))(*along(d))                       # the line is the underside; its outside is to its right
    hi = s[max(range(len(line)), key=lambda i: line[i][1])]
    rb_sheet_plain(rb_print(K, 'sheet_coated_hem_light', [(v - 0.04, hi - 0.03 + d) for v, d in rb_sheet_band(W * 0.45, 0.035)], roll, creamb, L['coated'], max_edge=0.03), L['coated'])
    for i, ((x0, d0), (x1, d1), w) in enumerate(B['glints']):
        rb_sheet_plain(rb_face(K, 'sheet_coated_glint_%d' % i, [(x0, d0), (x1, d1), (x1 + w * 3, d1), (x0 + w, d0)], lambda v, u: to_world(u, v, t + 0.003), creamb, L['coated']), L['coated'])
    # the copper sheet, on the ground in front: flat, its left end curled up and over so its cut end points right
    U = RB_SHEET['copper']; at = rb_sheet_turn(U); long_, wide, t = U['long'], U['wide'], U['thick']
    cline = rb_sheet_curl([(long_ / 2 - long_ * k / 16, 0.0) for k in range(17)], math.pi, -1.0, *U['curl'])
    add(rb_sheet_strip(K, 'sheet_copper', cline, wide, t, lambda u, v, z: at(u, v, z), rb_toon('sheet_copper', lights=(), tones=3), side=-1.0), L['copper'])
    left = min(p[0] for p in cline) - t
    feet['copper'] = [tuple(at(x, y, 0.0).xy) for x, y in ((left, -wide / 2), (long_ / 2, -wide / 2), (long_ / 2, wide / 2), (left, wide / 2))]
    s, along = rb_sheet_along(cline); outside = lambda v, d: (lambda p, nn: at(p.x + nn.x * 0.004, v, p.y + nn.y * 0.004))(*along(d))
    hi = s[max(range(len(cline)), key=lambda i: cline[i][1])] - 0.10                                                        # light on the curl's outside, just before its top
    rb_sheet_plain(rb_print(K, 'sheet_copper_curl_glow', [(v, hi + d) for v, d in rb_sheet_band(wide * 0.47, 0.16)], outside, rb_tone('sheet_copper_glow', 1), L['copper'], max_edge=0.03), L['copper'])
    outside2 = lambda v, d: (lambda p, nn: at(p.x + nn.x * 0.008, v, p.y + nn.y * 0.008))(*along(d))
    rb_sheet_plain(rb_print(K, 'sheet_copper_curl_light', [(v + 0.04, hi + 0.03 + d) for v, d in rb_sheet_band(wide * 0.42, 0.03)], outside2,
                            rb_tone('sheet_copper', 2, 0.85), L['copper'], max_edge=0.03), L['copper'])
    rb_sheet_plain(rb_face(K, 'sheet_copper_edge_light', [(-long_ / 2 + 0.05, wide / 2 - 0.05), (long_ / 2 - 0.06, wide / 2 - 0.05), (long_ / 2 - 0.06, wide / 2 - 0.018), (-long_ / 2 + 0.05, wide / 2 - 0.018)],
                           lambda u, v: at(u, v, t + 0.003), rb_tone('sheet_copper', 2, 0.35), L['copper']), L['copper'])
    # checks: on the ground, footprints apart
    for nm in hosts:
        low = min(v.co.z for v in bpy.data.objects[nm].data.vertices); print('PART %s lowest point %.4f' % (nm, low)); assert abs(low) < 2e-3 or nm == 'sheet_coated', ('off the ground', nm, low)
    def ring(edge, k=30):
        return [Vector(a).lerp(Vector(b), j / k) for a, b in zip(edge, edge[1:] + edge[:1]) for j in range(k)]
    names = list(feet); bad = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if (names[i], names[j]) in lies_on: continue
            a, b = feet[names[i]], feet[names[j]]; ra, rb = ring(a), ring(b)
            inside = any(rb_sheet_inside(p, b) for p in ra) or any(rb_sheet_inside(p, a) for p in rb)
            gap = min((p - q).length for p in ra for q in rb); print('PART gap %s-%s %.3f' % (names[i], names[j], -1.0 if inside else gap))
            if inside or gap <= 0.02: bad.append((names[i], names[j], gap))
    print('PART the curl stands %.3f high' % max(p[1] for p in cline))
    assert not bad, ('two sheets meet on the ground', bad)
    R, Up = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(Up))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'sheets lying on the ground: a beaten plate and a corrugated sheet behind, a coated sheet with a rolled hem, a copper sheet with a curled end in front', 'sheet_v3')
    info['dimensions'] = RB_SHEET
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    return info
