# Piping, for Rebirth's kit pipeline: three pipes, one per grade, after the game's Piping icon (an AI drawing): a glazed clay socket
# pipe, a copper U-bend and a steel elbow with a flange at each end. Version 2.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Every pipe is a real
# hollow solid built from numbers, and each is where it would stay if set down: the clay pipe lies on its socket and its far end, the
# U-bend stands on its two ends and leans back against the clay pipe, and the elbow stands on one flange in front of both. They
# overlap in the picture, as in the drawing, so the picture can be closer in. The build stops if a pipe is off the ground, if the
# U-bend does not touch the clay pipe or passes into it, if the elbow would topple, or if the elbow's footprint reaches another's.
#
# Colours are read off the drawing. Light is drawn as in the approved goods: a glossy body in its own tones, one long cream streak
# along each pipe where the light glances off it, cream on the lips and faces that catch the light, and ink dots in the shade.
import math
import bpy
from mathutils import Vector

RB_VIEWS['piping'] = {'yaw': 0.0, 'elevation': 30.0}         # pipes standing and lying, one in front of another: as the kit's 'coil' view
RB_PALETTE['clay_glazed'] = {'ramp': ((122, 50, 32), (199, 85, 44), (226, 112, 60)), 'gloss': True}      # salt-glazed clay, read off the drawing
RB_PALETTE['pipe_copper'] = {'ramp': ((158, 72, 42), (236, 135, 81), (246, 166, 112)), 'gloss': True}    # the drawing's copper: paler than the clay
RB_PALETTE['pipe_steel'] = {'ramp': ((78, 84, 98), (108, 113, 127), (150, 155, 168)), 'gloss': True}     # the drawing's steel
RB_PIPING_LABELS = {'clay': 1, 'copper': 2, 'steel': 3}
RB_PIPING = {
    # the clay pipe: the middle of its length on the ground, the way it runs from its socket to its plain end (degrees from the right);
    # its streaks as (from, to along it, half width as an angle); its lip's lit arc (half its sweep in degrees)
    'clay':   {'at': (-0.15, 0.95), 'heading': 35.0, 'length': 1.80, 'barrel': 0.46, 'wall': 0.075, 'socket': 0.62, 'socket_long': 0.42, 'taper': 0.12,
               'streak': (0.58, 1.74, 0.15), 'socket_streak': (0.05, 0.40, 0.15), 'lip': 80.0},
    # the U-bend: how far along the clay pipe it leans, how far it leans back (degrees), its tube, the bend's radius to the tube's middle, its legs;
    # its streak as (from, to as parts of its length, half width as an angle)
    'copper': {'along': 1.22, 'lean': 25.0, 'tube': 0.19, 'wall': 0.03, 'bend': 0.38, 'leg': 0.88, 'streak': (0.05, 0.95, 0.20)},
    # the elbow: where its lower flange stands, the way its upper flange faces (degrees from the right)
    'steel':  {'at': (0.30, -0.86), 'faces': -140.0, 'tube': 0.36, 'wall': 0.06, 'bend': 0.62, 'neck': 0.12,
               'flange': 0.66, 'flange_thick': 0.12, 'streak': (0.24, 0.90, 0.17), 'holes': 4, 'hole': 0.07, 'hole_circle': 0.51},
}


def rb_pipe_path(*pieces, steps=24):
    """A pipe's middle line as (point, direction) pairs. Each piece is ('to', point) for a straight run from the last point, or
    ('arc', centre, from, to) for an arc about `centre` from the radius vector `from` to the perpendicular one `to`, or ('half', ...)
    for a half turn that carries on through `to` to the far side."""
    out = []
    for piece in pieces:
        if piece[0] == 'start':
            out.append([Vector(piece[1]), None])
        elif piece[0] == 'to':
            p = Vector(piece[1]); d = (p - out[-1][0]).normalized()
            if out[-1][1] is None: out[-1][1] = d
            out.append([p, d])
        else:
            c, u, v = Vector(piece[1]), Vector(piece[2]), Vector(piece[3]); sweep = math.pi / 2 if piece[0] == 'arc' else math.pi
            n = steps if piece[0] == 'arc' else 2 * steps
            for k in range(1, n + 1):
                a = sweep * k / n
                out.append([c + u * math.cos(a) + v * math.sin(a), (v * math.cos(a) - u * math.sin(a)).normalized()])
    return [(p, d) for p, d in out]


def rb_pipe(K, name, path, normal, r_out, r_in, mat, n=72):
    """A pipe along a middle line that lies in one plane (its normal given). With r_in it is a closed solid with a bore and a flat
    ring at each end; without, it is the bare surface at r_out (the bore's dark lining)."""
    N = Vector(normal).normalized(); m = len(path); radii = (r_out,) if r_in is None else (r_out, r_in); w = len(radii); vs = []; fs = []
    for p, t in path:
        e2 = N.cross(t).normalized()
        for r in radii:
            for k in range(n):
                a = 2 * math.pi * k / n; vs.append(tuple(p + (N * math.cos(a) + e2 * math.sin(a)) * r))
    at = lambda i, j, k: (i * w + j) * n + k % n
    for i in range(m - 1):
        for k in range(n):
            for j in range(w):
                fs.append((at(i, j, k), at(i, j, k + 1), at(i + 1, j, k + 1), at(i + 1, j, k)))
    if r_in is not None:
        for i in (0, m - 1):
            for k in range(n): fs.append((at(i, 0, k), at(i, 1, k), at(i, 1, k + 1), at(i, 0, k + 1)))
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_pipe_glint(K, name, path, normal, r, span, mat, label, n=44):
    """Where the light glances off a polished pipe: one cream streak that follows the pipe, on the line that faces half way between
    the light and the eye. span: (from, to) as lengths along the middle line, and its half width as an angle round the pipe."""
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); N = Vector(normal).normalized(); s0, s1, wide = span
    lengths = [0.0]
    for (p, t), (q, u) in zip(path, path[1:]): lengths.append(lengths[-1] + (q - p).length)
    def on(length, turn):
        i = max(k for k in range(len(path) - 1) if lengths[k] <= length); f = (length - lengths[i]) / (lengths[i + 1] - lengths[i])
        p = path[i][0].lerp(path[i + 1][0], f); t = path[i][1].lerp(path[i + 1][1], f).normalized(); e2 = N.cross(t).normalized()
        a = math.atan2(half.dot(e2), half.dot(N)) + turn
        return p + (N * math.cos(a) + e2 * math.sin(a)) * (r + 0.003)
    lens = [(s0 + (s1 - s0) * k / n, wide * math.sin(math.pi * k / n) ** 0.5) for k in range(n + 1)]
    return rb_print(K, name, lens + [(u, -d) for u, d in reversed(lens[1:-1])], on, mat, label, max_edge=0.04)


def rb_turned_open(K, name, line, place, mat, n=144):
    """An open (u, r) line turned about an axis: a surface, not a solid (a bore's dark lining)."""
    vs = [tuple(place(u, r, 2 * math.pi * k / n)) for u, r in line for k in range(n)]
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(line) - 1) for k in range(n)]
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_axis_place(origin, axis, e1, e2):
    return lambda u, r, t: origin + axis * u + (e1 * math.cos(t) + e2 * math.sin(t)) * r


def rb_lying_tilt(outer, length):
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


def rb_solid_weight(ob):
    """A closed solid's (volume, centre of volume)."""
    me = ob.data; me.calc_loop_triangles(); vol = 0.0; c = Vector((0, 0, 0))
    for tri in me.loop_triangles:
        a, b, d = (me.vertices[i].co for i in tri.vertices); v = a.dot(b.cross(d)) / 6.0; vol += v; c += (a + b + d) * (v / 4.0)
    return abs(vol), c / vol


def rb_piping_dark(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_pipe_streak(K, name, path, normal, r, span, mat, label, n=48):
    """The long cream streak where the light glances off a glossy pipe: it follows the pipe, on the line that faces half way between
    the light and the eye. span: (from, to) as parts of the pipe's length, and its half width as an angle round the pipe."""
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); N = Vector(normal).normalized(); f0, f1, wide = span
    lengths = [0.0]
    for (p, t), (q, u) in zip(path, path[1:]): lengths.append(lengths[-1] + (q - p).length)
    s0, s1 = f0 * lengths[-1], f1 * lengths[-1]
    def on(length, turn):
        i = max(k for k in range(len(path) - 1) if lengths[k] <= length); f = (length - lengths[i]) / (lengths[i + 1] - lengths[i])
        p = path[i][0].lerp(path[i + 1][0], f); t = path[i][1].lerp(path[i + 1][1], f).normalized(); e2 = N.cross(t).normalized()
        a = math.atan2(half.dot(e2), half.dot(N)) + turn
        return p + (N * math.cos(a) + e2 * math.sin(a)) * (r + 0.003)
    lens = [(s0 + (s1 - s0) * k / n, wide * math.sin(math.pi * k / n) ** 0.3) for k in range(n + 1)]
    return rb_print(K, name, lens + [(u, -d) for u, d in reversed(lens[1:-1])], on, mat, label, max_edge=0.04)


def rb_band(r0, r1, t0, t1, n=28):
    """A band round an axis as an outline in (radius, angle): between two radii, from one angle to another."""
    ts = [t0 + (t1 - t0) * k / n for k in range(n + 1)]
    return [(r1, t) for t in ts] + [(r0, t) for t in reversed(ts)]


def rb_piping_clay(K, P):
    """The clay pipe, lying on its socket and its plain end. Returns what the U-bend needs to lean on it."""
    label = RB_PIPING_LABELS['clay']; L, rb, w, rs, ls, tp = P['length'], P['barrel'], P['wall'], P['socket'], P['socket_long'], P['taper']
    outer = [(0.0, rs - 0.025), (0.035, rs), (ls, rs), (ls + tp, rb), (L, rb)]
    inner = [(L, rb - w), (ls + tp * 0.5, rb - w), (ls - 0.03, rs - w), (0.0, rs - w)]
    tilt, high = rb_lying_tilt(outer, L)
    phi = math.radians(P['heading']); flat = Vector((math.cos(phi), math.sin(phi), 0.0)); up = Vector((0, 0, 1))
    along = flat * math.cos(tilt) - up * math.sin(tilt); e2 = up * math.cos(tilt) + flat * math.sin(tilt); e1 = up.cross(flat)
    origin = Vector((P['at'][0], P['at'][1], 0.0)) - flat * (L / 2) + up * high
    place = rb_axis_place(origin, along, e1, e2)
    body = rb_turned(K, 'clay_pipe', outer + inner, place, rb_toon('clay_glazed', lights=(), tones=3)); body['part_label'] = label; noink(body)
    rb_piping_dark(rb_turned_open(K, 'clay_bore', [(u, r - 0.004) for u, r in inner], place, rb_flat('bore')), label)
    def radius_at(u):
        for (u0, r0), (u1, r1) in zip(outer, outer[1:]):
            if u0 <= u <= u1: return r0 + (r1 - r0) * (u - u0) / max(u1 - u0, 1e-9)
        return outer[-1][1]
    cream = rb_tone('clay_glazed', 2, 0.85); half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized(); t_half = math.atan2(half.dot(e2), half.dot(e1))
    for name, (u0, u1, wide) in (('barrel', P['streak']), ('socket', P['socket_streak'])):      # the glaze's long cream streaks
        lens = [(u0 + (u1 - u0) * k / 40, wide * math.sin(math.pi * k / 40) ** 0.15) for k in range(41)]
        rb_piping_dark(rb_print(K, 'clay_streak_' + name, lens + [(u, -d) for u, d in reversed(lens[1:-1])], lambda u, d: place(u, radius_at(u) + 0.003, t_half + d), cream, label, max_edge=0.04), label)
    sun = Vector(SUN_DIR); t_sun = math.atan2(sun.dot(e2), sun.dot(e1)); sweep = math.radians(P['lip'])                # the lip of the socket, where it faces the light
    rb_piping_dark(rb_face(K, 'clay_lip', rb_band(rs - w + 0.014, rs - 0.034, t_sun - sweep, t_sun + sweep), lambda r, t: place(-0.003, r, t), cream, label), label)
    foot = [((origin + along * u).xy, r) for u, r in ((L * k / 24, rs if L * k / 24 <= ls + tp else rb) for k in range(25))]
    return {'names': [body.name], 'foot': foot, 'note': math.degrees(tilt), 'origin': origin, 'along': along, 'flat': flat, 'radius_at': radius_at, 'length': L}


def rb_piping_copper(K, P, clay):
    """The copper U-bend, standing on its two ends and leaning back against the clay pipe."""
    label = RB_PIPING_LABELS['copper']; r, w, rb, leg = P['tube'], P['wall'], P['bend'], P['leg']; lean = math.radians(P['lean']); up = Vector((0, 0, 1))
    axis = clay['flat']; front = Vector((axis.y, -axis.x, 0.0)); rise = up * math.cos(lean) - front * math.sin(lean)     # up the arch: up, and back toward the clay pipe
    under = (clay['origin'] + clay['along'] * P['along']); under.z = 0.0
    def path_at(d):
        base = under + front * d + up * (r * math.sin(lean)); B = base + rise * leg
        return rb_pipe_path(('start', base + axis * rb), ('to', B + axis * rb), ('half', B, axis * rb, rise * rb), ('to', base - axis * rb), steps=32)
    def clear(path):                                          # how far the tube's surface is from the clay pipe's, and where they are nearest
        best = (9.0, None)
        for p, t in path:
            u = (p - clay['origin']).dot(clay['along'])
            if 0.0 <= u <= clay['length']:
                gap = ((p - clay['origin']) - clay['along'] * u).length - clay['radius_at'](u) - r
                if gap < best[0]: best = (gap, p)
        return best
    lo, hi = 0.3, 2.5
    for _ in range(50):
        mid = (lo + hi) / 2
        if clear(path_at(mid))[0] < 0.0: lo = mid
        else: hi = mid
    path = path_at(hi); gap, where = clear(path); N = axis.cross(rise)
    assert abs(gap) < 2e-3, ('the U-bend does not rest on the clay pipe', gap)
    body = rb_pipe(K, 'copper_bend', path, N, r, r - w, rb_toon('pipe_copper', lights=(), tones=3)); body['part_label'] = label; noink(body)
    rb_piping_dark(rb_pipe_streak(K, 'copper_streak', path, N, r, P['streak'], rb_tone('pipe_copper', 2, 0.85), label), label)
    rb_piping_dark(rb_pipe(K, 'copper_bore', path, N, r - w - 0.004, None, rb_flat('bore')), label)
    print('PART the U-bend leans back %.1f degrees; its feet are %.3f in front of the clay pipe\'s middle line; it touches the clay pipe %.3f up (gap %.4f)' % (P['lean'], hi, where.z, gap))
    return {'names': [body.name], 'foot': [(p.xy, r) for p, t in path if p.z < 0.6], 'note': hi}


def rb_piping_steel(K, P):
    """The steel elbow, standing on its lower flange: up from the ground, a quarter turn, and out through its upper flange."""
    label = RB_PIPING_LABELS['steel']; r, w, rb, neck, rf, tf = P['tube'], P['wall'], P['bend'], P['neck'], P['flange'], P['flange_thick']
    a = math.radians(P['faces']); d = Vector((math.cos(a), math.sin(a), 0.0)); up = Vector((0, 0, 1)); s = up.cross(d)
    base = Vector((P['at'][0], P['at'][1], 0.0)); h0 = tf + neck; C = base + d * rb + up * h0; end = C + up * rb + d * (neck + tf)
    steel = rb_toon('pipe_steel', lights=(), tones=3); cream = rb_tone('pipe_steel', 2, 0.85); sun = Vector(SUN_DIR)
    path = rb_pipe_path(('start', base + up * 0.004), ('to', base + up * h0), ('arc', C, -d * rb, up * rb), ('to', end - d * 0.004))
    body = rb_pipe(K, 'steel_elbow', path, s, r, r - w, steel); body['part_label'] = label; noink(body)
    rb_piping_dark(rb_pipe_streak(K, 'steel_streak', path, s, r, P['streak'], cream, label), label)
    bore = rb_pipe_path(('start', base + up * 0.002), ('to', base + up * h0), ('arc', C, -d * rb, up * rb), ('to', end + d * 0.002))
    rb_piping_dark(rb_pipe(K, 'steel_bore', bore, s, r - w - 0.004, None, rb_flat('bore')), label)
    names = [body.name]; ch = 0.018
    ring = [(0.0, r - w), (0.0, rf - ch), (ch, rf), (tf - ch, rf), (tf, rf - ch), (tf, r - w)]
    for which, origin, axis, e1, e2 in (('lower', base, up, d, s), ('upper', end, -d, s, up)):
        place = rb_axis_place(origin, axis, e1, e2)
        fl = rb_turned(K, 'steel_flange_' + which, ring, place, steel); fl['part_label'] = label; noink(fl); names.append(fl.name)
        u = tf + 0.002 if which == 'lower' else -0.002; out = 1.0 if which == 'lower' else -1.0
        if which == 'lower':                                 # the lower flange's top looks up at the light: cream, all round
            for k, (t0, t1) in enumerate(((0.0, math.pi), (math.pi, 2 * math.pi))):
                rb_piping_dark(rb_face(K, 'steel_flange_top_%d' % k, rb_band(r + 0.035, rf - 0.055, t0, t1), lambda q, t: place(u, q, t), cream, label), label)
        else:                                                # the upper flange's face: a cream ring round the bore, and its rim where it faces the light
            t_sun = math.atan2(sun.dot(e2), sun.dot(e1))
            for k, (t0, t1) in enumerate(((0.0, math.pi), (math.pi, 2 * math.pi))):
                rb_piping_dark(rb_face(K, 'steel_flange_bore_ring_%d' % k, rb_band(r - w + 0.028, r - w + 0.066, t0, t1), lambda q, t: place(u, q, t), cream, label), label)
            rb_piping_dark(rb_face(K, 'steel_flange_rim', rb_band(rf - 0.088, rf - 0.040, t_sun - math.radians(75), t_sun + math.radians(75)), lambda q, t: place(u, q, t), cream, label), label)
        for k in range(P['holes']):                          # bolt holes, drawn on the face that shows: the lower flange's top, the upper one's front
            t0 = 2 * math.pi * (k + 0.5) / P['holes']
            outline = [(P['hole'] * math.cos(2 * math.pi * q / 20), P['hole'] * math.sin(2 * math.pi * q / 20)) for q in range(20)]
            hole = lambda x, y: place(u + out * 0.003, math.hypot(P['hole_circle'] + x, y), t0 + math.atan2(y, P['hole_circle'] + x))
            rb_piping_dark(rb_face(K, 'steel_hole_%s_%d' % (which, k), outline, hole, rb_flat('bore'), label), label)
    # does it stand? its weight must come down inside the lower flange
    parts = [rb_solid_weight(bpy.data.objects[nm]) for nm in names]; vol = sum(v for v, c in parts)
    centre = sum((c * v for v, c in parts), Vector((0, 0, 0))) / vol; lean = (centre.xy - base.xy).length
    assert lean < rf * 0.8, ('the elbow would topple', lean, rf)
    foot = [(base.xy, rf)] + [(p.xy, r) for p, t in path] + [((end - d * (tf / 2) + s * (rf * q / 6)).xy, tf) for q in range(-6, 7)]
    return {'names': names, 'foot': foot, 'note': lean / rf}


def build_piping():
    rb_setup('piping'); col = open_collection('ICON_piping'); K = Kit(col); hosts = []; feet = {}
    clay = rb_piping_clay(K, RB_PIPING['clay']); made = {'clay': clay, 'copper': rb_piping_copper(K, RB_PIPING['copper'], clay), 'steel': rb_piping_steel(K, RB_PIPING['steel'])}
    for kind, got in made.items():
        names = got['names']; hosts += names; feet[kind] = got['foot']
        low = min((bpy.data.objects[nm].matrix_world @ v.co).z for nm in names for v in bpy.data.objects[nm].data.vertices)
        print('PART %s lowest point %.4f, %s %.3f' % (kind, low, {'clay': 'tilt in degrees', 'copper': 'feet out from the clay pipe', 'steel': 'weight out from the axis, of the flange radius'}[kind], got['note']))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
    for a, b in (('clay', 'steel'), ('copper', 'steel')):
        gap = min((p - q).length - ra - rb for p, ra in feet[a] for q, rb in feet[b]); print('PART gap %s-%s %.3f' % (a, b, gap))
        assert gap > 0.0, ('two pipes overlap on the ground', a, b, gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'three pipes: a glazed clay socket pipe lying down, a copper U-bend leaning against it, a steel flanged elbow standing on one flange in front', 'piping_v2')
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    info['dimensions'] = RB_PIPING
    return info
