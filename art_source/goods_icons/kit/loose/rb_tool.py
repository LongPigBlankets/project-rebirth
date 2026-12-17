# Tool, for Rebirth's kit pipeline: three tools, after the game's Tool icon (an AI drawing): a claw hammer, a cordless drill and a
# small machining centre.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Everything is built from
# numbers. The build stops if the machine or the drill is off the ground, if they overlap on it, if the drill's weight is not over its
# foot, or if the hammer comes near the drill or the machine.
#
# Version 2 (owner on the version 1s: "the materials and the way light hits them are all wrong", then "Yes, redo the eight"; and on the
# later goods: follow the drawing's layout, shapes and colours closely). The drawing's layout, at the drawing's sizes: the machining
# centre stands at the back on the right, the drill stands in front on its flared foot with its bit pointing left, and the hammer is
# seen side on, its head up to the left and its handle running down behind the drill. Each object is built from the parts the
# drawing shows. The drawing's hammer is held up by nothing; no resting pose keeps that look, and the owner chose "Keep it as drawn",
# so the hammer floats as drawn, clear of everything.
#
# Version 3 (owner on v2: "the machine needs to have more detailing like the mockup. Same for the drill - its handle is subpar as is the
# body missing the bump around the vents"). The machine gets the drawing's detail: a panel housing standing proud of the right wall
# with a chamfered lower corner, bevelled tops on the column and the carriage, a darker frame round the opening, an inked and shining
# stepped spindle, cream lines along the chamfers and lit edges, and a shallower body so its tops show as thin bands. The drill's body
# is now a barrel in front and a taller, domed motor housing behind it carrying the vents; its grip is slimmer, waisted under the
# trigger and leaning back to a foot that flares at the heel, with a highlight down its front.
#
# Version 4 (owner on v3: "look at the lighting and the shape of the drill gun. We're not there yet. Map the likely topology of the
# drill gun"). The drill is rebuilt from the drawing's topology. Its body is one moulded shell lofted through rounded-box sections, tall
# behind the chuck and tapering to a rounded back. The sections are squarer above their middle than below, so the upper side faces the
# viewer in the mid tone, the edge nearest the light turns lit, and the lower side turns under into shade, as drawn. A raised ring
# holds the chuck; a raised panel carries three round-ended vents. The chuck is a large crosshatched sleeve with a polished,
# bevelled cap and a dark bore. The bit is thicker, with two broad flutes. The proportions are measured against the ring: the body is
# about twice as long as it is tall, and the grip is wider than the ring. The trigger stands clear in front of the grip, with a cream
# line down its front. The drill stands on a battery base that reaches forward under the trigger. With the parts weighed as a real
# drill's are (hollow shell, steel bit, battery in the grip), the drawing's short foot would let its big chuck tip it forward.
import math
import bpy
from mathutils import Vector

RB_VIEWS['tool'] = {'yaw': 0.0, 'elevation': 20.0}            # as drawn: the table's top and the plinth's top just show
RB_PALETTE['tl_teal'] = {'ramp': ((40, 94, 110), (102, 158, 155), (166, 204, 190)), 'gloss': False}      # the drawing's cabinet: sides, fronts, tops
RB_PALETTE['tl_slate'] = {'ramp': ((32, 56, 78), (62, 88, 115), (106, 130, 152)), 'gloss': False}       # the base, plinth, column and trigger
RB_PALETTE['tl_steel'] = {'ramp': ((104, 108, 122), (174, 171, 173), (222, 218, 214)), 'gloss': True}   # the spindle, chuck and bit
RB_PALETTE['tl_knurl'] = {'ramp': ((56, 66, 80), (138, 138, 143), (178, 170, 166)), 'gloss': True}      # the chuck's knurled sleeve
RB_PALETTE['tl_table'] = {'ramp': ((92, 100, 118), (122, 130, 146), (196, 196, 202)), 'gloss': True}   # the table: its front, its top
RB_PALETTE['tl_red'] = {'ramp': ((150, 34, 26), (192, 56, 42), (226, 102, 80)), 'gloss': True}         # the drill's red plastic
RB_PALETTE['tl_wood'] = {'ramp': ((162, 86, 28), (204, 114, 34), (226, 138, 47)), 'gloss': False}     # the hammer's handle: its lit side the drawing's colour
RB_PALETTE['tl_iron'] = {'ramp': ((68, 70, 80), (104, 102, 110), (152, 150, 156)), 'gloss': True}      # the hammer's head
RB_PALETTE['tl_cream'] = {'ramp': ((214, 196, 166), (250, 229, 194), (252, 240, 216)), 'gloss': False}  # the machine's panel
RB_PALETTE['tl_amber'] = {'ramp': ((176, 104, 24), (233, 144, 35), (246, 186, 90)), 'gloss': False}    # its screen
RB_FLAT['tl_inside'] = (8, 36, 58)                            # inside the cabinet, as drawn
RB_TOOL_LABELS = {'teal': 1, 'base': 2, 'steel': 3, 'red': 4, 'wood': 5, 'iron': 6, 'trim': 7}
RB_TOOL = {
    # the machining centre: how far it turns to face the viewer's left, its depth; each block as (left, right, front, top) along the
    # machine, toward the viewer and up; the cabinet's walls (left, right), its top, where its chamfers start; the opening's floor and roof
    'mill': {'at': (0.25, 0.0), 'scale': 0.86, 'turn': 15.0, 'deep': 0.60, 'plinth': (0.10, 2.46, 0.18, 0.22), 'base': (0.16, 2.40, 0.08, 0.66), 'lip': (0.28, 1.80, 0.14, 0.98),
             'walls': (0.37, 1.72, 2.38), 'top': 2.42, 'chamfer': (1.80, 2.12), 'opening': (0.98, 2.10), 'back': 0.12,
             'step': ((0.62, 0.87), (-0.58, -0.06), 2.62), 'column': ((0.87, 1.42), (-0.58, -0.20), 2.95),
             'carriage': ((0.80, 1.72), (-0.44, 0.14), (1.88, 2.26)), 'bevel': 0.07,
             # the panel housing standing proud of the right wall: along, up, how far proud, its lower right chamfer
             'housing': ((1.78, 2.30), (1.05, 2.14), 0.12, 0.16), 'bezel': 0.05,
             # the spindle: where it hangs, then (radius, bottom) for each step down from the carriage
             'spindle': ((1.15, -0.26), ((0.27, 1.62), (0.19, 1.45), (0.10, 1.38), (0.045, 1.26))),
             'table': ((0.50, 1.62), (-0.44, -0.08), 1.12), 'slots': (0.66, 0.86, 1.06, 1.26, 1.46),
             'panel': ((1.84, 2.24), (1.36, 2.04)), 'screen': ((1.90, 2.18), (1.58, 1.90)), 'edge': (0.022, 0.026)},
    # the drill: where the ground under its chuck's back is, which way its bit points (degrees toward the viewer from straight left),
    # how far its nose tips up, the chuck's axis height there. Along the drill, s grows toward the bit from the chuck's back (0).
    'drill': {'at': (-0.22, -4.64), 'scale': 0.78, 'heading': 20.0, 'tilt': 10.0, 'axis': 2.08,
              # the body: one moulded shell, its section a rounded box (squarer above its middle than below, so its lower side turns
              # under into shade), tall behind the chuck and tapering to a rounded back; stations (s, top, bottom, half width)
              # about the chuck's axis, the two roundness powers, and the back's rounding
              'body': (((-0.10, 0.40, -0.46, 0.34), (-0.35, 0.42, -0.47, 0.34), (-0.75, 0.41, -0.46, 0.33), (-1.15, 0.40, -0.45, 0.32),
                        (-1.55, 0.38, -0.44, 0.31), (-1.80, 0.36, -0.42, 0.30)), (2.8, 2.0), 0.20),
              # the raised panel round the vents on the side toward the viewer: (s from, s to), (up from, up to), how proud, its edge
              'panel': ((-1.12, -1.92), (-0.11, 0.31), 0.03, 0.022),
              'vents': ((-1.22, -1.80), (0.205, 0.085, -0.035), 0.044),
              # the ring standing out round the chuck at the body's front: (s, radius), its centre below the axis, its width : height
              'ring': (((-0.30, 0.0), (-0.30, 0.41), (-0.27, 0.47), (-0.21, 0.50), (-0.07, 0.50), (-0.02, 0.48), (0.01, 0.44), (0.02, 0.40), (0.02, 0.0)), 0.0, 1.0),
              'knurl': ((0.0, 0.0), (0.0, 0.42), (0.02, 0.44), (0.43, 0.44), (0.45, 0.42), (0.45, 0.0)),
              'nose': ((0.44, 0.0), (0.44, 0.34), (0.47, 0.35), (0.72, 0.33), (0.77, 0.29), (0.80, 0.21), (0.80, 0.0)),
              'bit': ((0.74, 0.0), (0.74, 0.09), (1.84, 0.09), (1.97, 0.0)), 'bore': 0.17, 'turns': 3.2,
              # the grip, from inside the body down to the foot pad: (height, front, back, half width) along the drill
              'grip': ((1.80, -0.66, -1.62, 0.20), (1.48, -0.67, -1.66, 0.20), (1.20, -0.69, -1.70, 0.195), (0.98, -0.64, -1.73, 0.19),
                       (0.85, -0.66, -1.79, 0.19), (0.62, -0.74, -1.85, 0.19), (0.40, -0.80, -1.87, 0.20), (0.34, -0.805, -1.875, 0.20)),
              # the battery base under it, as on real cordless drills: wider than the grip, reaching forward under the trigger far
              # enough for the drill to stand (the drawing's foot is too short to hold its big chuck up), its edges rounded under
              'foot': ((0.36, -0.52, -1.88, 0.215), (0.33, -0.47, -1.91, 0.232), (0.27, -0.445, -1.925, 0.24), (0.14, -0.435, -1.93, 0.24),
                       (0.05, -0.445, -1.92, 0.235), (0.0, -0.47, -1.90, 0.225)),
              # how heavy each part is for its size (water 1): the shell is hollow round its motor and gears, the chuck's sleeve is
              # plastic round a steel core, the bit is steel, the battery's cells fill the grip and the base
              'density': {'body': 0.7, 'ring': 0.5, 'sleeve': 1.5, 'nose': 2.0, 'bit': 7.8, 'grip': 1.8, 'foot': 1.8, 'trigger': 1.0},
              'trigger': (((-0.70, 1.66), (-0.30, 1.66), (-0.28, 1.50), (-0.30, 1.33), (-0.35, 1.16), (-0.41, 1.03), (-0.49, 0.96), (-0.57, 0.95), (-0.60, 1.10), (-0.70, 1.20)), 0.08),
              'grooves': ((1.03, 0.76, 0.49), (-1.05, -1.62)),
              # cream highlights: along the body's top edge toward the viewer (s from, s to, angle on the section, width in angle), a
              # patch on its upper side behind the ring (s, up) outline, down the grip's front, and along the ring's lit upper edge
              'streak': (-0.42, -1.40, 62.0, 9.0), 'patch': ((-0.50, 0.28), (-0.98, 0.30), (-0.86, 0.17)),
              'shine': ((-0.90, 1.36), (-1.03, 0.34)), 'glint': (-0.14, 30.0, 80.0, 0.10)},
    # the hammer, as drawn: where its eye is, the handle's slope on screen (degrees below level) and how much it comes toward the viewer;
    # its handle (half width, half thickness, stations), its face end turned on the head's axis, its eye block, its cheeks, its claw
    'hammer': {'eye': (-0.65, -1.20, 2.26), 'slope': 49.0, 'toward': 0.30, 'roll': 35.0,
               'handle': (0.20, 0.14, ((-0.15, 0.0), (-0.15, 0.85), (0.30, 0.90), (2.60, 1.0), (3.30, 1.06), (3.42, 1.04), (3.46, 0.92), (3.46, 0.0))),
               'poll': ((-0.92, 0.0), (-0.92, 0.25), (-0.89, 0.29), (-0.70, 0.29), (-0.66, 0.26), (-0.52, 0.19), (-0.28, 0.19), (-0.28, 0.0)),
               'block': (((-0.32, -0.19), (-0.15, -0.25), (0.05, -0.27), (0.22, -0.26), (0.22, 0.19), (0.10, 0.22), (-0.20, 0.22), (-0.32, 0.17)), 0.15),
               'cheeks': (((-0.23, 0.20), (0.23, 0.20), (0.20, 0.46), (-0.20, 0.46)), 0.16),
               # the claw's top and underside, root to tip, as (along the head, toward the handle); its half thickness; where its prongs part
               'claw': (((0.16, -0.25), (0.40, -0.24), (0.62, -0.17), (0.82, -0.05), (0.97, 0.10), (1.03, 0.21)),
                        ((0.16, 0.19), (0.34, 0.06), (0.52, 0.02), (0.72, 0.06), (0.90, 0.13), (1.01, 0.21)), 0.12, 0.025)},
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


def rb_tool_oval(a, b):
    """An oval's radius round its centre: half its width and half its height."""
    return lambda t: 1.0 / math.sqrt((math.cos(t) / a) ** 2 + (math.sin(t) / b) ** 2)


def rb_tool_rounded(a, b, c):
    """A rectangle with rounded corners as a radius round its centre: half its width and depth, and its corners' radius."""
    def radius(t):
        x, y = math.cos(t), math.sin(t)
        if abs(x) > 1e-9 and abs(y * a / abs(x)) <= b - c: return a / abs(x)
        if abs(y) > 1e-9 and abs(x * b / abs(y)) <= a - c: return b / abs(y)
        cx, cy = math.copysign(a - c, x), math.copysign(b - c, y); bq = x * cx + y * cy
        return bq + math.sqrt(max(0.0, bq * bq - (cx * cx + cy * cy - c * c)))
    return radius


def rb_tool_curve(points, cuts=6):
    """A smooth line through the points (each span a Catmull-Rom curve)."""
    P = [Vector(p) for p in points]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(cuts):
            t = k / cuts
            out.append(tuple(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out + [tuple(P[-1])]


def rb_tool_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_tool_prism(K, name, outline, lo, hi, place, mat):
    """A straight piece: a closed 2D outline carried from `lo` to `hi` along the third direction. A closed solid."""
    n = len(outline); vs = [tuple(place(u, v, w)) for w in (lo, hi) for u, v in outline]
    return mesh(K, name, vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat, False)


def rb_tool_box(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def rb_tool_ribbon(K, name, top, under, lo, hi, place, mat):
    """A curved piece of even thickness: its top and underside as matching lines, carried from `lo` to `hi`. A closed solid."""
    rings = [[place(p[0], p[1], lo), place(p[0], p[1], hi), place(q[0], q[1], hi), place(q[0], q[1], lo)] for p, q in zip(top, under)]; m = len(rings)
    vs = [tuple(p) for ring in rings for p in ring]
    fs = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * (i + 1) + (k + 1) % 4, 4 * (i + 1) + k) for i in range(m - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * (m - 1) + k for k in range(4))]
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_tool_loft(K, name, rings, mat):
    """A solid through rings of points, all with the same number of points, closed at both ends. A closed solid."""
    n = len(rings[0]); m = len(rings); vs = [tuple(p) for ring in rings for p in ring]
    fs = [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))] + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    return pw_smooth(mesh(K, name, vs, fs, mat, False), 30)


def rb_tool_lens(p, q, wide, n=12, power=0.12):
    """A long thin highlight from p to q (2D), `wide` across at its middle; power 0.12 gives a near-straight line with short tapered ends."""
    p, q = Vector(p), Vector(q); d = q - p; c = Vector((-d.y, d.x)).normalized()
    side = [p + d * (k / n) + c * (wide / 2) * math.sin(math.pi * k / n) ** power for k in range(n + 1)]
    other = [p + d * (k / n) - c * (wide / 2) * math.sin(math.pi * k / n) ** power for k in range(1, n)]
    return [tuple(v) for v in side] + [tuple(v) for v in reversed(other)]


def rb_tool_weight(ob):
    """A closed solid's volume and the middle of its weight."""
    vol = 0.0; c = Vector((0, 0, 0))
    for f in ob.data.polygons:
        vs = [ob.data.vertices[i].co for i in f.vertices]
        for i in range(1, len(vs) - 1):
            v = vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0; vol += v; c += (vs[0] + vs[i] + vs[i + 1]) * (v / 4.0)
    return abs(vol), c / vol


def rb_tool_hull(points):
    """The outline of a set of points seen from above: their convex hull."""
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0: out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def rb_tool_apart(a, b, n=30):
    """How far apart two convex outlines are on the ground (0 if one reaches into the other)."""
    def inside(p, poly):
        return all((q[0] - o[0]) * (p[1] - o[1]) - (q[1] - o[1]) * (p[0] - o[0]) >= 0 for o, q in zip(poly, poly[1:] + poly[:1]))
    edge = lambda poly: [Vector(o).lerp(Vector(q), k / n) for o, q in zip(poly, poly[1:] + poly[:1]) for k in range(n)]
    ea, eb = edge(a), edge(b)
    if any(inside(tuple(p), b) for p in ea) or any(inside(tuple(p), a) for p in eb): return 0.0
    return min((p - q).length for p in ea for q in eb)


def rb_tool_mill(K, M, add):
    """The machining centre, built the way the drawing shows it: a plinth, a base, a lip in front; a cabinet with chamfered shoulders,
    open at the front; a raised step and a column on its top; a carriage across the opening's top with the spindle hanging from it; a
    slotted table; a cream panel with an amber screen on the right wall. Cream lines run along the lit top edges."""
    L = RB_TOOL_LABELS; t = math.radians(M['turn']); A = Vector((math.cos(t), -math.sin(t), 0.0)); N = Vector((-math.sin(t), -math.cos(t), 0.0)); Z = Vector((0, 0, 1))
    k = M['scale']; O = Vector((M['at'][0], M['at'][1], 0.0)); at = lambda a, b, z: O + (A * a + N * b + Z * z) * k    # the drawing's numbers, made smaller evenly
    flat = lambda a, z, b: at(a, b, z)                          # a block's outline along the machine and up, carried toward the viewer
    D = M['deep']; top = M['top']; lw, rw, W = M['walls']; (c_left, c_right) = M['chamfer']; (zf, zr) = M['opening']; bw = M['back']
    teal = rb_toon('tl_teal', lights=(), tones=3); slate = rb_toon('tl_slate', lights=(), tones=3); steel = rb_toon('tl_steel', lights=(), tones=3)
    box = rb_tool_box
    a0, a1, bf, zt = M['plinth']; add(rb_tool_prism(K, 'tool_mill_plinth', box(a0, a1, 0.0, zt), -D - 0.10, bf, flat, slate), L['trim'])
    a0, a1, bf, zb = M['base']; add(rb_tool_prism(K, 'tool_mill_base', box(a0, a1, zt, zb), -D - 0.04, bf, flat, slate), L['base'])
    a0, a1, bf, zl = M['lip']; add(rb_tool_prism(K, 'tool_mill_lip', box(a0, a1, zb, zl), 0.0, bf, flat, slate), L['trim'])
    add(rb_tool_prism(K, 'tool_mill_wall_left', [(0.0, zb), (lw, zb), (lw, top), (0.0, c_left)], -D, 0.0, flat, teal), L['teal'])
    add(rb_tool_prism(K, 'tool_mill_wall_right', [(rw, zb), (W, zb), (W, c_right), (W - (top - c_right), top), (rw, top)], -D, 0.0, flat, teal), L['teal'])
    add(rb_tool_prism(K, 'tool_mill_floor', box(lw, rw, zb, zf), -D, 0.0, flat, teal), L['teal'])
    add(rb_tool_prism(K, 'tool_mill_roof', box(lw, rw, zr, top), -D, 0.0, flat, teal), L['teal'])
    add(rb_tool_prism(K, 'tool_mill_back', box(lw, rw, zf, zr), -D, -D + bw, flat, teal), L['teal'])
    (s0, s1), (sb0, sb1), sz = M['step']; add(rb_tool_prism(K, 'tool_mill_step', box(s0, s1, top, sz), sb0, sb1, flat, teal), L['teal'])
    bv = M['bevel']; side = lambda b, z, a: at(a, b, z)          # a block's outline toward the viewer and up, carried along the machine
    (c0, c1), (cb0, cb1), cz = M['column']
    add(rb_tool_prism(K, 'tool_mill_column', [(cb0, top), (cb1, top), (cb1, cz - bv), (cb1 - bv, cz), (cb0, cz)], c0, c1, side, slate), L['trim'])
    (k0, k1), (kb0, kb1), (kz0, kz1) = M['carriage']
    add(rb_tool_prism(K, 'tool_mill_carriage', [(kb0, kz0), (kb1, kz0), (kb1, kz1 - bv), (kb1 - bv, kz1), (0.0, kz1), (0.0, zr), (kb0, zr)], k0, k1, side, teal), L['trim'])
    (h0, h1), (hz0, hz1), hb, hc = M['housing']
    add(rb_tool_prism(K, 'tool_mill_housing', [(h0, hz0), (h1 - hc, hz0), (h1, hz0 + hc), (h1, hz1), (h0, hz1)], -0.02, hb, flat, teal), L['trim'])
    (su, sv), steps = M['spindle']; stations = [(kz0, 0.0)]; prev = kz0
    for r, z in steps:                                          # each step: down the side at its radius, then in to the next
        stations += [(prev, r), (z, r)]; prev = z
    stations.append((prev - 0.02, 0.0))
    add(rb_spun(K, 'tool_mill_spindle', stations, lambda zz, r, a: at(su + r * math.cos(a), sv + r * math.sin(a), zz), steel, n=48), L['steel'])
    (t0, t1), (tb0, tb1), tz = M['table']
    add(rb_tool_prism(K, 'tool_mill_table', box(t0, t1, zf, tz), tb0, tb1, flat, rb_toon('tl_table', lights=(), tones=3)), L['steel'])
    assert steps[-1][1] - 0.02 > tz + 0.1, 'the cutter reaches into the table'
    for i, a in enumerate(M['slots']):                          # the table's T-slots, running front to back
        rb_line(tagged_line(K, 'tool_mill_slot_%d' % i, [tuple(at(a, tb0 + 0.04, tz + 0.002)), tuple(at(a, tb1 - 0.02, tz + 0.002))], L['steel']))
    dark = rb_flat('tl_inside')                                 # inside the cabinet is dark
    rb_tool_plain(rb_face(K, 'tool_mill_inside_back', box(lw, rw, zf, zr), lambda a, z: at(a, -D + bw + 0.003, z), dark, L['teal']), L['teal'])
    rb_tool_plain(rb_face(K, 'tool_mill_inside_left', box(-D + bw, 0.0, zf, zr), lambda b, z: at(lw + 0.003, b, z), dark, L['teal']), L['teal'])
    rb_tool_plain(rb_face(K, 'tool_mill_inside_floor', box(lw, rw, -D + bw, 0.0), lambda a, b: at(a, b, zf + 0.003), dark, L['teal']), L['teal'])
    (p0, p1), (pz0, pz1) = M['panel']; (q0, q1), (qz0, qz1) = M['screen']
    rb_tool_plain(rb_face(K, 'tool_mill_panel', box(p0, p1, pz0, pz1), lambda a, z: at(a, hb + 0.003, z), rb_tone('tl_cream', 1), L['trim']), L['trim'])
    rb_tool_plain(rb_face(K, 'tool_mill_screen', box(q0, q1, qz0, qz1), lambda a, z: at(a, hb + 0.006, z), rb_tone('tl_amber', 1), L['trim']), L['trim'])
    rb_line(tagged_line(K, 'tool_mill_panel_edge', [tuple(at(a, hb + 0.008, z)) for a, z in box(p0, p1, pz0, pz1)], L['trim'], closed=True))
    rb_line(tagged_line(K, 'tool_mill_screen_edge', [tuple(at(a, hb + 0.009, z)) for a, z in box(q0, q1, qz0, qz1)], L['trim'], closed=True))
    bz = M['bezel']; frame = rb_tone('tl_teal', 0)                # a darker frame round the opening, as drawn
    for name, outline in (('left', box(lw - bz, lw, zf, zr)), ('right', box(rw, rw + bz, zf, zr)), ('top', box(lw - bz, k0, zr, zr + bz))):
        rb_tool_plain(rb_face(K, 'tool_mill_bezel_' + name, outline, lambda a, z: at(a, 0.003, z), frame, L['teal']), L['teal'])
    back = RB_VIEW['back']; view = math.atan2(back.dot(N), back.dot(A))     # which way the camera lies, round the spindle
    for i, (r, zb_) in enumerate(steps):                          # ink round each step's foot and down its two outer sides
        ztop = kz0 if i == 0 else steps[i - 1][1]; ring = lambda th, zz: tuple(at(su + r * 1.004 * math.cos(th), sv + r * 1.004 * math.sin(th), zz))
        rb_line(tagged_line(K, 'tool_mill_spindle_ring_%d' % i, [ring(2 * math.pi * q / 48, zb_) for q in range(48)], L['steel'], closed=True))
        for j, side_ in enumerate((-1.0, 1.0)):
            th = view + side_ * math.pi / 2
            rb_line(tagged_line(K, 'tool_mill_spindle_side_%d_%d' % (i, j), [ring(th, ztop), ring(th, zb_)], L['steel']))
    for i, (r, zb_) in enumerate(steps[:2]):                     # bright streaks down the spindle's two big steps
        ztop = kz0 if i == 0 else steps[i - 1][1]; th0 = math.radians(112)
        rb_tool_plain(rb_print(K, 'tool_mill_spindle_glint_%d' % i, rb_tool_lens((ztop - 0.03, 0.0), (zb_ + 0.03, 0.0), r * 0.42, n=12, power=0.2),
                               lambda zz, w, r=r: at(su + (r + 0.004) * math.cos(th0 + w / r), sv + (r + 0.004) * math.sin(th0 + w / r), zz), rb_tone('tl_steel', 2, 0.9), L['steel'], max_edge=0.03), L['steel'])
    ew, ein = M['edge']; line = lambda p, q: rb_tool_lens(p, q, ew)   # cream lines along the lit top front edges
    for name, (e0, e1), z, label, mat in (('roof', (lw + 0.04, W - (top - c_right) - 0.04), top, L['teal'], 'tl_teal'),
                                          ('plinth', (M['base'][1] + 0.02, M['plinth'][1] - 0.04), M['plinth'][3], L['trim'], 'tl_slate'),
                                          ('lip', (M['lip'][0] + 0.04, M['lip'][1] - 0.04), M['lip'][3], L['trim'], 'tl_slate')):
        front = {'roof': 0.0, 'plinth': M['plinth'][2], 'lip': M['lip'][2]}[name]
        rb_tool_plain(rb_face(K, 'tool_mill_edge_' + name, line((e0, front - ein), (e1, front - ein)), lambda a, b, z=z: at(a, b, z + 0.003), rb_tone(mat, 2, 0.85), label, max_edge=0.04), label)
    def facet(name, a0_, a1_, b_, z_, label, mat):               # a cream line along a 45-degree bevel, along the machine
        rb_tool_plain(rb_face(K, 'tool_mill_edge_' + name, line((a0_, 0.0), (a1_, 0.0)), lambda a, w: at(a, b_ - w * 0.707 + 0.0021, z_ + w * 0.707 + 0.0021), rb_tone(mat, 2, 0.85), label, max_edge=0.04), label)
    facet('column', c0 + 0.04, c1 - 0.04, cb1 - bv / 2, cz - bv / 2, L['trim'], 'tl_slate')
    facet('carriage', k0 + 0.04, k1 - 0.04, kb1 - bv / 2, kz1 - bv / 2, L['trim'], 'tl_teal')
    rb_tool_plain(rb_face(K, 'tool_mill_edge_housing', line((h0 + 0.04, hb - ein), (h1 - 0.04, hb - ein)), lambda a, b: at(a, b, hz1 + 0.003), rb_tone('tl_teal', 2, 0.85), L['trim'], max_edge=0.04), L['trim'])
    rb_tool_plain(rb_face(K, 'tool_mill_edge_table', line((t0 + 0.04, tb1 - ein), (t1 - 0.04, tb1 - ein)), lambda a, b: at(a, b, tz + 0.003), rb_tone('tl_table', 2, 0.85), L['steel'], max_edge=0.04), L['steel'])
    for name, (pa, pz), (qa, qz), sgn in (('chamfer_left', (0.0, c_left), (lw, top), 1.0), ('chamfer_right', (W, c_right), (W - (top - c_right), top), -1.0)):
        ln = math.hypot(qa - pa, qz - pz); da, dz = (qa - pa) / ln, (qz - pz) / ln; na, nz = -dz * sgn, da * sgn      # along the chamfer, and out of it
        rb_tool_plain(rb_face(K, 'tool_mill_edge_' + name, line((0.05, -ein), (ln - 0.05, -ein)), lambda u, b, pa=pa, pz=pz, da=da, dz=dz, na=na, nz=nz: at(pa + u * da + na * 0.003, b, pz + u * dz + nz * 0.003),
                              rb_tone('tl_teal', 2, 0.85), L['teal'], max_edge=0.04), L['teal'])
    rb_tool_plain(rb_face(K, 'tool_mill_edge_step', line((s0 + 0.03, sb1 - ein), (s1 - 0.03, sb1 - ein)), lambda a, b: at(a, b, sz + 0.003), rb_tone('tl_teal', 2, 0.85), L['teal'], max_edge=0.04), L['teal'])
    return at


def rb_tool_drill(K, P, add):
    """The cordless drill, built the way the drawing shows it, standing on the foot pad under its grip: one moulded red shell with a
    raised ring round the chuck and a raised panel round its vents, a chuck with a knurled sleeve and a polished cap, a twist bit, a
    grip leaning back with finger grooves, a slate trigger."""
    L = RB_TOOL_LABELS; h = math.radians(P['heading']); Xw = Vector((-math.cos(h), -math.sin(h), 0.0)); Yw = Vector((math.sin(h), -math.cos(h), 0.0)); Z = Vector((0, 0, 1))
    O = Vector((P['at'][0], P['at'][1], 0.0)); k_ = P['scale']; put = lambda p, y, q: O + (Xw * p + Yw * y + Z * q) * k_     # the drill's own directions: toward the bit, toward the viewer, up
    al = math.radians(P['tilt']); ca, sa = math.cos(al), math.sin(al); zA = P['axis']
    axis = lambda s, ly, lz: put(s * ca - lz * sa, ly, zA + s * sa + lz * ca)
    red = rb_toon('tl_red', lights=(), tones=3); steel = rb_toon('tl_steel', lights=(), tones=3); slate = rb_toon('tl_slate', lights=(), tones=3)
    parts = []
    # the body's section at any s: its stations smoothly joined
    keys, (p_up, p_down), rear = P['body']; ks = [k[0] for k in keys]
    def station(s):
        s = max(min(s, ks[0]), ks[-1])
        for i in range(len(keys) - 1):
            if ks[i + 1] <= s <= ks[i]: break
        p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, len(keys) - 1)]
        t = (ks[i] - s) / (ks[i] - ks[i + 1])
        return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0[1:], p1[1:], p2[1:], p3[1:])]
    (pa, pb), (pz0, pz1), proud, soft = P['panel']
    ramp = lambda x, a, b: 0.0 if x <= a else 1.0 if x >= b else (lambda u: u * u * (3 - 2 * u))((x - a) / (b - a))
    def bump(s, z):                                             # the raised panel round the vents
        return proud * ramp(s, pb, pb + soft) * (1 - ramp(s, pa - soft, pa)) * ramp(z, pz0, pz0 + soft) * (1 - ramp(z, pz1 - soft, pz1))
    s_back = ks[-1] - rear
    def ring_at(s, n=192):
        top, bottom, w = station(s); c, hh = (top + bottom) / 2, (top - bottom) / 2
        k = 1.0 if s >= ks[-1] else math.sqrt(max(0.0, 1 - ((ks[-1] - s) / rear) ** 2))     # the rounded back
        pts = []
        for j in range(n):
            t = 2 * math.pi * j / n; cy, sz = math.cos(t), math.sin(t); pw = p_up if sz >= 0 else p_down
            y = k * w * math.copysign(abs(cy) ** (2 / pw), cy); z = c + k * hh * math.copysign(abs(sz) ** (2 / pw), sz)
            if y > 0: y += bump(s, z) * min(1.0, abs(cy) * 3)
            pts.append(axis(s, y, z))
        return pts
    ss = [ks[0] - (ks[0] - ks[-1]) * q / 150 for q in range(151)] + [ks[-1] - rear * math.sin(math.pi / 2 * q / 12) for q in range(1, 12)]
    rings = [ring_at(s) for s in ss]; tip = axis(s_back, 0.0, sum(station(ks[-1])[:2]) / 2)
    n = len(rings[0]); vs = [tuple(p) for r in rings for p in r] + [tuple(tip)]; m = len(rings)
    fs = [tuple(reversed(range(n)))] + [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    fs += [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]
    parts.append(add(pw_smooth(mesh(K, 'tool_drill_body', vs, fs, red, False), 30), L['red']))
    def on_body(s, z, lift=0.004):                              # a point on the body's side toward the viewer
        top, bottom, w = station(s); c, hh = (top + bottom) / 2, (top - bottom) / 2; pw = p_up if z >= c else p_down
        y = w * max(0.0, 1 - abs((z - c) / hh) ** pw) ** (1 / pw) + bump(s, z)
        return axis(s, y + lift, z)
    # the ring round the chuck, the knurled sleeve, the polished cap and the bit
    rshape, rz, rwide = P['ring']
    parts.append(add(rb_spun(K, 'tool_drill_ring', list(rshape), lambda s, r, t: axis(s, rwide * r * math.cos(t), rz + r * math.sin(t)), red), L['iron']))
    spin = lambda s, r, t: axis(s, r * math.cos(t), r * math.sin(t))
    knurl = rb_toon('tl_knurl', lights=(), tones=3)
    parts.append(add(rb_spun(K, 'tool_drill_sleeve', list(P['knurl']), spin, knurl, n=64), L['steel']))
    parts.append(add(rb_spun(K, 'tool_drill_nose', list(P['nose']), spin, steel, n=64), L['trim']))
    parts.append(add(rb_spun(K, 'tool_drill_bit', list(P['bit']), spin, steel, n=32), L['iron']))
    rk = P['knurl'][2][1] + 0.003; on_k = lambda s, t: spin(s, rk, t); k0, k1 = P['knurl'][2][0] + 0.01, P['knurl'][3][0] - 0.01
    dark = rb_tone('tl_knurl', 0, 0.0); wind = (k1 - k0) / rk          # the knurl's crossed grooves: straight lines unrolled, helices on the sleeve
    for d, sign in enumerate((1, -1)):
        for i in range(36):
            t0 = math.radians(-120 + 9.0 * i) - sign * wind / 2; dw = 0.0075 / rk
            rb_tool_plain(rb_print(K, 'tool_drill_knurl_%d_%d' % (d, i), [(k0, t0 - dw), (k1, t0 + sign * wind - dw), (k1, t0 + sign * wind + dw), (k0, t0 + dw)], on_k, dark, L['steel'], max_edge=0.03), L['steel'])
    rb_tool_plain(rb_face(K, 'tool_drill_bore', [(P['bore'] * math.cos(-2 * math.pi * q / 24), P['bore'] * math.sin(-2 * math.pi * q / 24)) for q in range(24)],
                          lambda y, z: axis(P['nose'][-1][0] + 0.003, y, z), rb_flat('tl_inside'), L['trim'], max_edge=0.03), L['trim'])
    rbit = P['bit'][1][1] + 0.002; b0, b1 = P['bit'][1][0] + 0.06, P['bit'][2][0]; turns = P['turns']
    for k in range(2):                                          # the bit's two flutes, wound round it
        t0 = math.pi * k; tw = 2 * math.pi * turns; dw = 0.75
        rb_tool_plain(rb_print(K, 'tool_drill_flute_%d' % k, [(b0, t0 - dw), (b1, t0 + tw - dw), (b1, t0 + tw + dw), (b0, t0 + dw)], lambda s, t: spin(s, rbit, t),
                               rb_tone('tl_steel', 0, 0.0), L['iron'], max_edge=0.02), L['iron'])
    # the grip and the foot pad under it
    def loft(name, rows, label):
        rr_rings = []
        for q, pf, pb_, hw in rows:
            pc, hl = (pf + pb_) / 2, abs(pb_ - pf) / 2; rr = rb_tool_rounded(hl, hw, hw * 0.9)
            rr_rings.append([put(pc + rr(2 * math.pi * k / 64) * math.cos(2 * math.pi * k / 64), rr(2 * math.pi * k / 64) * math.sin(2 * math.pi * k / 64), q) for k in range(64)])
        return add(rb_tool_loft(K, name, rr_rings, red), label)
    parts.append(loft('tool_drill_grip', P['grip'], L['red'])); parts.append(loft('tool_drill_foot', P['foot'], L['wood']))
    outline, ty = P['trigger']
    parts.append(add(rb_tool_prism(K, 'tool_drill_trigger', list(outline), -ty, ty, lambda p, q, y: put(p, y, q), slate), L['base']))
    edge = rb_tool_curve([(p - 0.012, q) for p, q in outline[2:7]], cuts=4)                 # a cream line just inside its curved front, as drawn
    rb_tool_plain(rb_face(K, 'tool_drill_trigger_edge', [(p, q) for p, q in edge] + [(p - 0.035, q) for p, q in reversed(edge)], lambda p, q: put(p, ty + 0.004, q),
                          rb_tone('tl_slate', 2, 0.85), L['base'], max_edge=0.04), L['base'])
    # the vents in the raised panel, printed dark
    (v0, v1), rows, vh = P['vents']
    for i, z0 in enumerate(rows):
        slot = [(v0 + vh * math.sin(math.pi * k / 12), z0 + vh * math.cos(math.pi * k / 12)) for k in range(13)] + [(v1 - vh * math.sin(math.pi * k / 12), z0 - vh * math.cos(math.pi * k / 12)) for k in range(13)]
        rb_tool_plain(rb_print(K, 'tool_drill_vent_%d' % i, slot, on_body, rb_flat('tl_inside'), L['red'], max_edge=0.03), L['red'])
    def side(p, q):                                             # the grip's flat side toward the viewer, at height q
        for (qa, _, _, wa), (qb, _, _, wb) in zip(P['grip'], P['grip'][1:]):
            if qb <= q <= qa: return put(p, wb + (wa - wb) * (q - qb) / (qa - qb) + 0.004, q)
        return put(p, P['grip'][-1][3] + 0.004, q)
    (g0, g1) = P['grooves'][1]
    for i, q in enumerate(P['grooves'][0]):
        lean = (1.00 - q) * 0.12                                # the grooves follow the grip's backward lean, a light lip under each
        rb_tool_plain(rb_print(K, 'tool_drill_groove_%d' % i, rb_tool_lens((g0 - lean, q), (g1 - lean, q + 0.03), 0.075, n=16, power=0.3), side, rb_flat('tl_inside'), L['red'], max_edge=0.03), L['red'])
        rb_tool_plain(rb_print(K, 'tool_drill_lip_%d' % i, rb_tool_lens((g0 - lean - 0.02, q - 0.055), (g1 - lean + 0.04, q - 0.025), 0.03, n=16, power=0.35), side, rb_tone('tl_red', 2, 0.35), L['red'], max_edge=0.03), L['red'])
    cream = rb_tone('tl_red', 2, 0.72)
    (a0_, a1_) = P['shine']
    rb_tool_plain(rb_print(K, 'tool_drill_grip_shine', rb_tool_lens(a0_, a1_, 0.05, n=16, power=0.4), side, cream, L['red'], max_edge=0.03), L['red'])
    def on_top(s, t):                                           # a point on the body's section at angle t (degrees, 0 toward the viewer, 90 up)
        top, bottom, w = station(s); c, hh = (top + bottom) / 2, (top - bottom) / 2; tr = math.radians(t); cy, sz = math.cos(tr), math.sin(tr)
        return axis(s, (w + 0.005) * math.copysign(abs(cy) ** (2 / p_up), cy), c + (hh + 0.005) * math.copysign(abs(sz) ** (2 / p_up), sz))
    s0, s1, tc, tw = P['streak']
    mid = [(s0 + (s1 - s0) * k / 24, tc + 4.0 * k / 24, tw / 2 * math.sin(math.pi * k / 24) ** 0.3) for k in range(25)]   # along s, its width in degrees
    rb_tool_plain(rb_print(K, 'tool_drill_streak', [(a, t + w) for a, t, w in mid] + [(a, t - w) for a, t, w in reversed(mid[1:-1])], on_top, cream, L['red'], max_edge=0.5), L['red'])
    rb_tool_plain(rb_print(K, 'tool_drill_patch', list(P['patch']), on_body, cream, L['red'], max_edge=0.03), L['red'])
    gs, gt0, gt1, gwide = P['glint']; rr0 = max(r for _, r in rshape) + 0.004       # along the ring's lit upper edge: (angle, s)
    rb_tool_plain(rb_print(K, 'tool_drill_ring_glint', rb_tool_lens((gt0, gs), (gt1, gs), gwide, n=16, power=0.4),
                           lambda t, s: axis(s, rwide * rr0 * math.cos(math.radians(t)), rz + rr0 * math.sin(math.radians(t))), cream, L['iron'], max_edge=0.5), L['iron'])
    # does it stand? the middle of its weight must be over its foot pad
    total = 0.0; middle = Vector((0, 0, 0))
    for ob in parts:
        vol, c = rb_tool_weight(ob); w = vol * P['density'][ob.name.split('_')[-1].split('.')[0]]; total += w; middle += c * w
    middle /= total; x = (middle - O).dot(Xw) / k_; y = (middle - O).dot(Yw) / k_; foot = P['foot'][-1]
    print('PART the drill\'s weight is %.3f along it and %.3f across; its foot pad reaches from %.3f to %.3f and %.3f each side' % (x, y, foot[2], foot[1], foot[3]))
    assert foot[2] + 0.08 < x < foot[1] - 0.08 and abs(y) < foot[3] - 0.05, ('the drill would fall over', x, y)
    return parts


def rb_tool_hammer(K, P, add):
    """The claw hammer, seen side on as drawn: a wooden handle with grain, and a steel head with a round striking face, an eye block,
    cheeks down the handle and a curved claw parting into two prongs."""
    L = RB_TOOL_LABELS; R, U, F = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']; sl = math.radians(P['slope'])
    u = (R * math.cos(sl) - U * math.sin(sl) + F * P['toward']).normalized()          # along the handle, toward its end
    v = (R * math.sin(sl) + U * math.cos(sl)); v = (v - u * v.dot(u)).normalized()     # along the head, toward the claw
    n = u.cross(v).normalized()
    if n.dot(F) < 0: n = -n                                     # out of the hammer's side toward the viewer
    ro = math.radians(P['roll']); v = v * math.cos(ro) - n * math.sin(ro); n = u.cross(v).normalized()   # turned on its handle: the face toward the viewer, as drawn
    if n.dot(F) < 0: n = -n
    E = Vector(P['eye']); put = lambda x, y, z: E + u * x + v * y + n * z
    wood = rb_toon('tl_wood', lights=(), tones=3); iron = rb_toon('tl_iron', lights=(), tones=3); parts = []
    re, rc, shape = P['handle']; oval = rb_tool_oval(re, rc)
    parts.append(add(rb_spun(K, 'tool_hammer_handle', [(x, (lambda t, s=s: s * oval(t)) if s > 0 else 0.0) for x, s in shape], lambda x, r, t: put(x, r * math.cos(t), r * math.sin(t)), wood, n=48), L['wood']))
    parts.append(add(rb_spun(K, 'tool_hammer_face', list(P['poll']), lambda y, r, t: put(r * math.cos(t), y, r * math.sin(t)), iron, n=48), L['iron']))
    outline, bt = P['block']; parts.append(add(rb_tool_prism(K, 'tool_hammer_block', list(outline), -bt, bt, lambda y, x, z: put(x, y, z), iron), L['iron']))
    outline, ct = P['cheeks']; parts.append(add(rb_tool_prism(K, 'tool_hammer_cheeks', list(outline), -ct, ct, lambda y, x, z: put(x, y, z), iron), L['iron']))
    top, under, th, gap = P['claw']; top = rb_tool_curve(top); under = rb_tool_curve(under); split = len(top) // 2
    place = lambda y, x, z: put(x, y, z)
    parts.append(add(rb_tool_ribbon(K, 'tool_hammer_claw_root', top[:split + 1], under[:split + 1], -th, th, place, iron), L['iron']))
    for k, (lo, hi) in enumerate(((gap, th), (-th, -gap))):       # the two prongs, parted by the nail slot
        parts.append(add(rb_tool_ribbon(K, 'tool_hammer_claw_%d' % k, top[split:], under[split:], lo, hi, place, iron), L['iron']))
    # wavy grain along the handle's side toward the viewer, and cream lines along the head's lit top edge
    on = lambda x, t: put(x, (oval(t) + 0.004) * math.cos(t), (oval(t) + 0.004) * math.sin(t))
    for k, (x0, x1, t0, amp, waves) in enumerate(((0.55, 3.05, 1.05, 0.06, 2.0), (0.80, 2.70, 1.60, 0.05, 1.5), (0.70, 3.20, 2.05, 0.06, 2.4))):
        mid = [(x0 + (x1 - x0) * q / 40, t0 + amp * math.sin(2 * math.pi * waves * q / 40)) for q in range(41)]
        tw = lambda q: 0.05 * math.sin(math.pi * q / 40) ** 0.35
        rb_tool_plain(rb_print(K, 'tool_hammer_grain_%d' % k, [(x, t + tw(q)) for q, (x, t) in enumerate(mid)] + [(x, t - tw(q)) for q, (x, t) in list(reversed(list(enumerate(mid))))[1:-1]],
                               on, rb_tone('tl_wood', 0), L['wood'], max_edge=0.04), L['wood'])
    for name, y, r in (('rim', -0.921, 0.255), ('bevel', -0.885, 0.293)):   # the striking face's edge and its bevel
        rb_line(tagged_line(K, 'tool_hammer_face_' + name, [tuple(put(r * math.cos(2 * math.pi * q / 48), y, r * math.sin(2 * math.pi * q / 48))) for q in range(48)], L['iron'], closed=True))
    cream = rb_tone('tl_iron', 2, 0.85)
    rb_tool_plain(rb_face(K, 'tool_hammer_edge_block', rb_tool_lens((-0.28, -0.17), (0.18, -0.225), 0.03), lambda y, x: put(x, y, bt + 0.003), cream, L['iron'], max_edge=0.04), L['iron'])
    rb_tool_plain(rb_face(K, 'tool_hammer_edge_face', rb_tool_lens((-0.88, -0.24), (-0.70, -0.24), 0.03), lambda y, x: put(x, y, 0.0) + n * (math.sqrt(max(0.0, 0.29 ** 2 - x * x)) + 0.004), cream, L['iron'], max_edge=0.02), L['iron'])
    return parts


def build_tool():
    rb_setup('tool'); col = open_collection('ICON_tool'); K = Kit(col); hosts = []; groups = {}
    def adder(group):
        groups[group] = []
        def add(ob, label):
            ob['part_label'] = label; noink(ob); hosts.append(ob.name); groups[group].append(ob)
            return ob
        return add
    rb_tool_mill(K, RB_TOOL['mill'], adder('mill'))
    rb_tool_drill(K, RB_TOOL['drill'], adder('drill'))
    rb_tool_hammer(K, RB_TOOL['hammer'], adder('hammer'))
    for kind in ('mill', 'drill'):
        low = min(v.co.z for ob in groups[kind] for v in ob.data.vertices); print('PART %s lowest point %.4f' % (kind, low))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
    low = min(v.co.z for ob in groups['hammer'] for v in ob.data.vertices); print('PART the hammer floats as drawn, its lowest point %.3f above the ground' % low)
    assert low > 0.05, ('the hammer reaches the ground', low)
    points = lambda obs, under=99.0: [v.co for ob in obs for v in ob.data.vertices if v.co.z < under]
    gap = rb_tool_apart(rb_tool_hull(points(groups['mill'])), rb_tool_hull(points(groups['drill'], 0.3))); print('PART gap machine-drill %.3f' % gap)
    assert gap > 0.02, ('the machine and the drill overlap on the ground', gap)
    # nothing passes through anything: how near the hammer comes to the drill and the machine
    from mathutils.kdtree import KDTree
    for kind in ('drill', 'mill'):
        pts = points(groups[kind]); tree = KDTree(len(pts))
        for i, q in enumerate(pts): tree.insert(q, i)
        tree.balance(); near = min(tree.find(p)[2] for p in points(groups['hammer']))
        print('PART the hammer comes %.3f from the %s' % (near, kind))
        assert near > 0.05, ('the hammer touches', kind, near)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'three tools as drawn: a machining centre standing behind, a cordless drill standing in front on its battery base, a claw hammer seen side on behind the drill', 'tool_v4')
    info['dimensions'] = RB_TOOL
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    return info
