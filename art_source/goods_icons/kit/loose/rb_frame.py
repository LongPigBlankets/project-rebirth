# Frame, for Rebirth's kit pipeline: three frames, one per grade, after the game's Frame icon (an AI drawing): a timber triangle with
# iron brackets in its foot corners, a square steel frame with a brace, and an aluminium ladder frame.
#
# This file is dropped into the kit pipeline's goods/ folder and runs after its parts, in the same namespace. Everything is built from
# numbers as straight members cut to fit each other, and rests where it would stay. The build stops if anything is off the ground or
# two footprints overlap.
#
# Version 2 (owner on the version 1s: "the materials and the way light hits them are all wrong", then "Yes, redo the eight"; and on
# Sheet: aim "closer to the mockup layour and colours and shapes"). The drawing's layout: the timber triangle stands upright on the
# left, on its tie beam, with a cap block at its peak and a black angle bracket standing in each foot corner; the steel frame stands
# behind it on the right, its brace running up to the right; the ladder frame lies across the front, running back to the right, with
# collars where its dark cross-members join the rails and its rails' ends tapered. The standing frames face the viewer's left a
# little, as drawn, so their faces take the light. Each material's tones are set so its lit faces show the drawing's colours.
#
# Version 3 (owner on v2: "not quite there. Start with the square frame and aim for that level of detail in the mockup"): the steel
# frame is built from the drawing's members, a sill, two deep posts on it, a top beam across their tops and a brace set in the middle
# of the depth, each with its own ink at the joints, cream lines along its lit edges and the drawing's tops, fronts and shaded sides.
#
# Version 4 (owner on v3: "close enough. Do the wooden frame next"): the timber triangle is built from the drawing's members, the
# left rafter running past the peak to a level-cut top with the right one butted under it, a tie beam fitted between them off the
# ground, flat L-plates across the foot corners, wavy grain with knots and pale lines along the lit edges.
#
# Version 5 (owner on v4: "next do the H frame"): the H frame is built from the drawing's members, taller rails with chamfered top
# edges, tapering at the front left end in width and height to a small blunt tip, collars with bevelled ends where the taller dark
# cross-members join, and the whole frame set a little further forward.
#
# Version 6 (owner on v5: "aim for closer to the mockup"): the drawing's proportions and layout. The triangle is squatter and
# chunkier and stands further right, just in front of the steel frame's left post; the steel frame is lower and slimmer; the H frame is
# shorter with wider, taller rails set further apart, and its aluminium is light on every face, as drawn.
import math
import bpy
from mathutils import Vector

RB_VIEWS['frame'] = {'yaw': 0.0, 'elevation': 28.0}           # as drawn: the steel frame's top just shows
RB_PALETTE['fr_timber'] = {'ramp': ((190, 118, 58), (232, 164, 90), (248, 204, 138)), 'gloss': False}      # the drawing's timber: grain, fronts, tops
RB_PALETTE['fr_steel'] = {'ramp': ((52, 72, 100), (108, 126, 148), (146, 160, 180)), 'gloss': True}         # the drawing's steel: tops, fronts, shaded sides
RB_PALETTE['fr_alu'] = {'ramp': ((160, 164, 176), (198, 200, 208), (226, 226, 230)), 'gloss': True}         # the drawing's bright aluminium: light sides too
RB_PALETTE['fr_cross'] = {'ramp': ((40, 48, 62), (66, 72, 88), (104, 108, 124)), 'gloss': False}            # the ladder's dark cross-members
RB_PALETTE['fr_iron'] = {'ramp': ((40, 46, 60), (62, 64, 78), (96, 98, 112)), 'gloss': False}               # the black iron brackets: lighter than the panel
RB_FRAME_LABELS = {'timber': 1, 'iron': 2, 'steel': 3, 'aluminium': 4, 'cross': 5, 'post': 6, 'brace': 7}   # the steel frame's posts and brace get their own, so its joints are drawn
RB_FRAME = {
    # the steel frame: its left front foot, how far it turns to face the viewer's left, its width and height, its posts (width, depth),
    # its beams (height, how far proud of the posts), its brace (width, depth), its edge lines (width, in from the edge)
    'steel': {'at': (-0.23, 0.66), 'turn': 20.0, 'wide': 1.40, 'high': 1.42, 'post': (0.11, 0.24), 'beam': (0.12, 0.02),
              'brace': (0.10, 0.08), 'edge': (0.022, 0.024)},
    # the timber triangle: the middle of its base, its turn, base, height to where the rafters' outsides would meet, its beams' width and
    # thickness, its tie beam (height, how far off the ground), how far below that height the left rafter's top is cut level
    'timber': {'at': (-0.75, 0.20), 'turn': 12.0, 'base': 1.75, 'high': 1.62, 'beam': 0.22, 'thick': 0.22, 'tie': (0.20, 0.10), 'cutback': 0.08,
               # the brackets: upright leg height, length along the tie, leg width, plate thickness
               'bracket': (0.32, 0.28, 0.085, 0.045)},
    # the H frame: its middle on the ground, its heading, its length, its rails (width, height, how far apart, top chamfer), its tapered
    # tips (taper length, width and height at the tip), its collars (where along, length, how much bigger, bevel length), its
    # cross-members (width, bottom, top)
    'ladder': {'at': (-0.10, -1.25), 'heading': 42.0, 'long': 2.50, 'rail': (0.25, 0.17, 1.00, 0.03), 'tip': (0.55, 0.11, 0.10),
               'collar': ((-0.50, 0.50), 0.26, 0.03, 0.05), 'cross': (0.15, 0.02, 0.15)},
}


def rb_frame_plain(ob, label):
    ob['part_label'] = label
    return noink(pw_clean_water(ob))


def rb_frame_prism(K, name, outline, lo, hi, place, mat):
    """A straight member: a closed 2D outline carried from `lo` to `hi` along the third direction. place(u, v, w) puts each point in
    the world. A closed solid."""
    n = len(outline); vs = [tuple(place(u, v, w)) for w in (lo, hi) for u, v in outline]
    return mesh(K, name, vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat, False)


def rb_frame_lens(p, q, wide, n=16, power=0.5):
    """A long pointed highlight from p to q (2D), `wide` across at its middle."""
    p, q = Vector(p), Vector(q); d = q - p; c = Vector((-d.y, d.x)).normalized()
    side = [p + d * (k / n) + c * (wide / 2) * math.sin(math.pi * k / n) ** power for k in range(n + 1)]
    other = [p + d * (k / n) - c * (wide / 2) * math.sin(math.pi * k / n) ** power for k in range(1, n)]
    return [tuple(v) for v in side] + [tuple(v) for v in reversed(other)]


def rb_frame_ground(ob):
    """An object's outline on the ground: the convex hull of its points, seen from above."""
    pts = sorted(set((round(v.co.x, 4), round(v.co.y, 4)) for v in ob.data.vertices))
    def half(points):
        out = []
        for p in points:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0: out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def rb_frame_apart(a, b, n=30):
    """How far apart two convex outlines are on the ground (0 if one reaches into the other)."""
    def inside(p, poly):
        return all((q[0] - o[0]) * (p[1] - o[1]) - (q[1] - o[1]) * (p[0] - o[0]) >= 0 for o, q in zip(poly, poly[1:] + poly[:1]))
    edge = lambda poly: [Vector(o).lerp(Vector(q), k / n) for o, q in zip(poly, poly[1:] + poly[:1]) for k in range(n)]
    ea, eb = edge(a), edge(b)
    if any(inside(tuple(p), b) for p in ea) or any(inside(tuple(p), a) for p in eb): return 0.0
    return min((p - q).length for p in ea for q in eb)


def rb_frame_axes(at, turn):
    """A standing frame's own directions: along it (left to right), up, and out of its face toward the viewer (and the viewer's left)."""
    t = math.radians(turn); A = Vector((math.cos(t), -math.sin(t), 0.0)); N = Vector((-math.sin(t), -math.cos(t), 0.0)); Z = Vector((0, 0, 1))
    o = Vector((at[0], at[1], 0.0))
    return lambda a, z, b: o + A * a + N * b + Z * z


def build_frame():
    rb_setup('frame'); col = open_collection('ICON_frame'); K = Kit(col); L = RB_FRAME_LABELS; hosts = []; groups = {'steel': [], 'timber': [], 'ladder': []}
    def add(ob, label, group):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name); groups[group].append(ob)
        return ob
    box = lambda a0, a1, z0, z1: [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]

    # the steel frame, built the way the drawing shows it: a sill along the ground, two square posts standing on it, a top beam laid
    # across the posts' tops, both beams full width and standing a little proud of the posts front and back, and a square brace set
    # in the middle of the depth, cut to fit from the bottom left inner corner to the top right one. Thin cream lines run along the
    # edges that catch the light: the top beam's and the sill's front top edges, each post's front left edge, the brace's upper edge.
    S = RB_FRAME['steel']; Wf, Hf, stand = S['wide'], S['high'], rb_frame_axes(S['at'], S['turn'])
    (pw, pd), (bh, pr), (bw, bd), (ew, ein) = S['post'], S['beam'], S['brace'], S['edge']
    steel = rb_toon('fr_steel', lights=(), tones=3); cream_s = rb_tone('fr_steel', 2, 0.85)
    for name, z0, z1 in (('sill', 0.0, bh), ('top', Hf - bh, Hf)):
        add(rb_frame_prism(K, 'frame_steel_' + name, box(0, Wf, z0, z1), -pd - pr, pr, stand, steel), L['steel'], 'steel')
    for name, a0 in (('left', 0.0), ('right', Wf - pw)):
        add(rb_frame_prism(K, 'frame_steel_post_' + name, box(a0, a0 + pw, bh, Hf - bh), -pd, 0.0, stand, steel), L['post'], 'steel')
    x0, z0, x1, z1 = pw, bh, Wf - pw, Hf - bh; d = Vector((x1 - x0, z1 - z0)).normalized(); nrm = Vector((-d.y, d.x)); hw = bw / 2
    s = nrm.y * hw / d.y; low = (x0 - nrm.x * hw + s * d.x, z0); s = -nrm.x * hw / d.x; upp = (x0, z0 + nrm.y * hw + s * d.y); far = lambda p: (x0 + x1 - p[0], z0 + z1 - p[1])
    bm = -pd / 2                                                    # the brace sits in the middle of the posts' depth
    add(rb_frame_prism(K, 'frame_steel_brace', [(x0, z0), low, far(upp), (x1, z1), far(low), upp], bm - bd / 2, bm + bd / 2, stand, steel), L['brace'], 'steel')
    line = lambda p, q: rb_frame_lens(p, q, ew, n=12, power=0.12)  # a thin straight line with short tapered ends
    rb_frame_plain(rb_face(K, 'frame_steel_edge_top', line((0.04, pr - ein), (Wf - 0.04, pr - ein)), lambda a, b: stand(a, Hf + 0.003, b), cream_s, L['steel'], max_edge=0.04), L['steel'])
    rb_frame_plain(rb_face(K, 'frame_steel_edge_sill', line((pw + 0.04, pr - ein), (Wf - pw - 0.04, pr - ein)), lambda a, b: stand(a, bh + 0.003, b), cream_s, L['steel'], max_edge=0.04), L['steel'])
    for name, a0 in (('left', 0.0), ('right', Wf - pw)):
        rb_frame_plain(rb_face(K, 'frame_steel_edge_' + name, line((a0 + ein, bh + 0.05), (a0 + ein, Hf - bh - 0.05)), lambda a, z: stand(a, z, 0.003), cream_s, L['post'], max_edge=0.04), L['post'])
    c0, c1 = Vector((x0, z0)) + nrm * (hw - ein), Vector((x1, z1)) + nrm * (hw - ein)
    rb_frame_plain(rb_face(K, 'frame_steel_edge_brace', line(tuple(c0.lerp(c1, 0.10)), tuple(c0.lerp(c1, 0.90))), lambda a, z: stand(a, z, bm + bd / 2 + 0.003), cream_s, L['brace'], max_edge=0.04), L['brace'])
    deep = pd + 2 * pr
    print('PART the steel frame stands on a sill %.2f deep and would tip past %.1f degrees' % (deep, math.degrees(math.atan((deep / 2) / (Hf / 2)))))

    # the timber triangle, built the way the drawing shows it: two rafters standing on their level-cut feet, the left one running past
    # the peak to a level-cut top and the right one cut to butt against its underside; a tie beam fitted between them a little above
    # the ground; a flat black L-plate on the front of each foot corner, one leg up the rafter and one along the tie. Wavy darker grain
    # runs along every front face, and pale lines along the edges that catch the light.
    T = RB_FRAME['timber']; Bt, H, w, t = T['base'], T['high'], T['beam'], T['thick']; wt, zb = T['tie']
    alpha = math.atan(H / (Bt / 2)); tn = math.tan(alpha); half = Bt / 2; foot = w / math.sin(alpha); hc = H - T['cutback']
    lie = rb_frame_axes(T['at'], T['turn'])
    wood = rb_toon('fr_timber', lights=(), tones=3); face = t / 2 + 0.002; pale = rb_tone('fr_timber', 2, 0.55); grain = rb_tone('fr_timber', 0)
    left_in = lambda h: -half + foot + h / tn                  # the left rafter's inner (lower right) edge at height h
    meet_lo, meet_hi = (half - foot) * tn, (half - foot / 2) * tn       # where the right rafter's inner and outer edges reach it
    assert hc > meet_hi + 0.05, ('the left rafter must run on above the right one', hc, meet_hi)
    add(rb_frame_prism(K, 'frame_timber_rafter_left', [(-half, 0.0), (-half + foot, 0.0), (left_in(hc), hc), (-half + hc / tn, hc)], -t / 2, t / 2, lie, wood), L['timber'], 'timber')
    add(rb_frame_prism(K, 'frame_timber_rafter_right', [(half, 0.0), (half - foot, 0.0), (0.0, meet_lo), (foot / 2, meet_hi)], -t / 2, t / 2, lie, wood), L['timber'], 'timber')
    tie = [(left_in(zb), zb), (-left_in(zb), zb), (-left_in(zb + wt), zb + wt), (left_in(zb + wt), zb + wt)]
    add(rb_frame_prism(K, 'frame_timber_tie', tie, -t / 2, t / 2, lie, wood), L['timber'], 'timber')
    joint = lambda name, p, q: rb_line(tagged_line(K, 'frame_timber_joint_' + name, [tuple(lie(p[0], p[1], face)), tuple(lie(q[0], q[1], face))], L['timber']))
    joint('peak', (0.0, meet_lo), (foot / 2, meet_hi)); joint('tie_left', tie[0], tie[3]); joint('tie_right', tie[1], tie[2])

    def wavy(p, q, amp, waves, phase, wide, n=40):            # a thin grain line from p to q that wanders from side to side
        p, q = Vector(p), Vector(q); d = q - p; c = Vector((-d.y, d.x)).normalized()
        mid = [p + d * (k / n) + c * amp * math.sin(2 * math.pi * waves * k / n + phase) for k in range(n + 1)]
        tw = lambda k: (wide / 2) * math.sin(math.pi * k / n) ** 0.35
        return [tuple(mid[k] + c * tw(k)) for k in range(n + 1)] + [tuple(mid[k] - c * tw(k)) for k in range(n - 1, 0, -1)]
    def on_rafter(side, dist, off):                            # a point on a rafter's front: `dist` up its middle line from the foot, `off` across it (+ toward its outside)
        return (side * (half - foot / 2 - dist * math.cos(alpha) + off * math.sin(alpha)), dist * math.sin(alpha) + off * math.cos(alpha))
    put = lambda s_, h_: lie(s_, h_, face)
    lines = {-1.0: ((0.10, 1.55, 0.055, 0.016, 1.5, 0.0), (1.02, 1.80, 0.000, 0.022, 1.2, 1.3), (0.05, 1.20, -0.050, 0.014, 1.2, 2.4), (1.30, 1.85, -0.040, 0.012, 0.8, 0.6)),
             1.0: ((0.10, 1.40, 0.050, 0.014, 1.3, 0.8), (0.25, 1.55, -0.005, 0.020, 1.8, 2.0), (0.60, 1.50, -0.055, 0.012, 1.0, 0.2))}
    for side, rows in lines.items():
        for k, (d0, d1, off, amp, waves, ph) in enumerate(rows):
            rb_frame_plain(rb_face(K, 'frame_timber_grain_%d_%d' % (side > 0, k), wavy(on_rafter(side, d0, off), on_rafter(side, d1, off), amp, waves, ph, 0.016),
                                   put, grain, L['timber'], max_edge=0.05), L['timber'])
    for k, (a0, a1, hh, amp, waves, ph) in enumerate(((-0.42, 0.30, 0.55, 0.014, 1.5, 0.4), (-0.20, 0.50, 0.30, 0.018, 1.8, 1.9))):
        rb_frame_plain(rb_face(K, 'frame_timber_grain_tie_%d' % k, wavy((a0, zb + wt * hh), (a1, zb + wt * hh), amp, waves, ph, 0.016), put, grain, L['timber'], max_edge=0.05), L['timber'])
    def knot(c, along, rx, ry, wide, n=24):                    # a knot: a small eye of grain, drawn as its two halves
        c, u = Vector(c), Vector(along).normalized(); v = Vector((-u.y, u.x))
        for half_, (t0, t1) in enumerate(((0.12, math.pi - 0.12), (math.pi + 0.12, 2 * math.pi - 0.12))):
            arc = [c + u * rx * math.cos(t0 + (t1 - t0) * k / n) + v * ry * math.sin(t0 + (t1 - t0) * k / n) for k in range(n + 1)]
            tw = lambda k: (wide / 2) * math.sin(math.pi * k / n) ** 0.35
            tangent = lambda k: arc[min(k + 1, n)] - arc[max(k - 1, 0)]
            nrm = lambda k: Vector((-tangent(k).y, tangent(k).x)).normalized()
            yield half_, [tuple(arc[k] + nrm(k) * tw(k)) for k in range(n + 1)] + [tuple(arc[k] - nrm(k) * tw(k)) for k in range(n - 1, 0, -1)]
    up_left = (-math.cos(alpha), math.sin(alpha))
    for name, c, along in (('left', on_rafter(-1.0, 0.78, 0.0), up_left), ('tie', (0.46, zb + wt * 0.60), (1.0, 0.0))):
        for k, outline in knot(c, along, 0.075, 0.028, 0.014):
            rb_frame_plain(rb_face(K, 'frame_timber_knot_%s_%d' % (name, k), outline, put, grain, L['timber'], max_edge=0.05), L['timber'])
    ew = 0.022                                                 # pale lines: the left rafter's outer edge, the right rafter's outer edge, the tie's top edge
    rb_frame_plain(rb_face(K, 'frame_timber_edge_left', rb_frame_lens(on_rafter(-1.0, 0.12, w / 2 - 0.026), on_rafter(-1.0, (hc - 0.06) / math.sin(alpha), w / 2 - 0.026), ew, n=12, power=0.12),
                           put, pale, L['timber'], max_edge=0.04), L['timber'])
    rb_frame_plain(rb_face(K, 'frame_timber_edge_right', rb_frame_lens(on_rafter(1.0, 0.12, w / 2 - 0.026), on_rafter(1.0, meet_hi / math.sin(alpha) - 0.10, w / 2 - 0.026), ew, n=12, power=0.12),
                           put, pale, L['timber'], max_edge=0.04), L['timber'])
    rb_frame_plain(rb_face(K, 'frame_timber_edge_tie', rb_frame_lens((left_in(zb + wt) + 0.04, zb + wt - 0.024), (-left_in(zb + wt) - 0.04, zb + wt - 0.024), ew, n=12, power=0.12),
                           put, pale, L['timber'], max_edge=0.04), L['timber'])

    # the brackets: flat L-plates on the front faces across each foot corner, every part of them on wood
    hl, ll, lw, pt = T['bracket']; iron = rb_toon('fr_iron', lights=(), tones=3); hb = zb + 0.015
    lo_s, hi_s = -half + (hb + hl) / tn + 0.012, left_in(zb + wt) - lw - 0.012
    assert lo_s < hi_s, ('the bracket leg does not fit on the rafter', lo_s, hi_s)
    s0 = (lo_s + hi_s) / 2
    for side in (-1.0, 1.0):
        ell = [(s0, hb), (s0 + ll, hb), (s0 + ll, hb + lw), (s0 + lw, hb + lw), (s0 + lw, hb + hl), (s0, hb + hl)]
        if side > 0: ell = [(-u, h) for u, h in reversed(ell)]
        add(rb_frame_prism(K, 'frame_iron_bracket_%d' % (side > 0), ell, t / 2, t / 2 + pt, lie, iron), L['iron'], 'timber')
        e = side * (s0 + 0.016)                                # a pale line down the upright leg's outer edge
        rb_frame_plain(rb_face(K, 'frame_iron_light_%d' % (side > 0), rb_frame_lens((e, hb + 0.03), (e, hb + hl - 0.03), 0.014, n=10, power=0.12),
                               lambda s_, h_: lie(s_, h_, t / 2 + pt + 0.002), rb_tone('fr_iron', 2, 0.6), L['iron'], max_edge=0.04), L['iron'])
    print('PART the triangle stands %.2f high on feet %.2f deep; its tie %.2f off the ground; brackets %.3f apart' % (hc, t, zb, 2 * abs(s0 + ll)))

    # the H frame, lying flat, built the way the drawing shows it: two rails with chamfered top edges, each tapering at its front left
    # end, in width on the side toward the viewer and in height, down to a small blunt tip; a collar with bevelled ends round each rail
    # where a dark cross-member joins it; the cross-members fitted between the collars, clear of the ground.
    D = RB_FRAME['ladder']; heading = math.radians(D['heading']); run = Vector((math.cos(heading), math.sin(heading), 0.0)); across = Vector((-math.sin(heading), math.cos(heading), 0.0))
    mid = Vector((D['at'][0], D['at'][1], 0.0)); Z = Vector((0, 0, 1)); flat = lambda u, v, z: mid + run * u + across * v + Z * z
    Ld, (rw, rh, apart, ch) = D['long'], D['rail']; (taper, tw, th) = D['tip']; (places, cl, grow, bev) = D['collar']; cw2, c0, c1 = D['cross']
    assert cl - 2 * bev >= cw2, ('a cross-member must meet its collar where the collar is full size', cl - 2 * bev, cw2)
    alu = rb_toon('fr_alu', lights=(), tones=3); cream_a = rb_tone('fr_alu', 2, 0.85); dark = rb_toon('fr_cross', lights=(), tones=3)
    sec = lambda vl, vr, h, c: [(vl, 0.0), (vr, 0.0), (vr, h - c), (vr - c, h), (vl + c, h), (vl, h - c)]   # a section, its top edges chamfered
    def loft(name, stations, mat, label):                     # a solid through sections (u, section), all with the same number of points
        n = len(stations[0][1]); vs = [tuple(flat(u, v, z)) for u, pts in stations for v, z in pts]; m = len(stations)
        faces = [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))]
        faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
        add(mesh(K, name, vs, faces, mat, False), label, 'ladder')
    ua, ub = places[0] - cl / 2, places[0] + cl / 2; uc, ud = places[1] - cl / 2, places[1] + cl / 2
    for k, v0 in enumerate((-apart / 2, apart / 2)):
        vl, vr = v0 - rw / 2, v0 + rw / 2; full = sec(vl, vr, rh, ch); big = sec(vl - grow, vr + grow, rh + grow, ch)
        loft('frame_ladder_rail_%d_a' % k, [(-Ld / 2, sec(vr - tw, vr, th, min(ch, th * 0.4, tw * 0.3))), (-Ld / 2 + taper, full), (ua, full)], alu, L['aluminium'])
        loft('frame_ladder_rail_%d_m' % k, [(ub, full), (uc, full)], alu, L['aluminium'])
        loft('frame_ladder_rail_%d_d' % k, [(ud, full), (Ld / 2, full)], alu, L['aluminium'])
        for j, (p0, p1) in enumerate(((ua, ub), (uc, ud))):
            loft('frame_ladder_collar_%d_%d' % (k, j), [(p0, full), (p0 + bev, big), (p1 - bev, big), (p1, full)], alu, L['aluminium'])
        for j, (p0, p1) in enumerate(((ub + 0.05, uc - 0.05), (ud + 0.05, Ld / 2 - 0.08))):   # a cream streak along the rail's top
            rb_frame_plain(rb_face(K, 'frame_ladder_glint_%d_%d' % (k, j), rb_frame_lens((p0, v0 - rw * 0.06), (p1, v0 - rw * 0.06), rw * 0.32),
                                   lambda u, v: flat(u, v, rh + 0.003), cream_a, L['aluminium'], max_edge=0.04), L['aluminium'])
    for j, u0 in enumerate(places):
        add(rb_frame_prism(K, 'frame_ladder_cross_%d' % j, box(u0 - cw2 / 2, u0 + cw2 / 2, -apart / 2 + rw / 2 + grow, apart / 2 - rw / 2 - grow), c0, c1, flat, dark), L['cross'], 'ladder')

    feet = {}
    for kind, obs in groups.items():
        low = min(v.co.z for ob in obs for v in ob.data.vertices); print('PART %s lowest point %.4f' % (kind, low))
        assert abs(low) < 2e-3, ('not on the ground', kind, low)
        merged = bpy.data.meshes.new('frame_ground_' + kind); merged.from_pydata([tuple(v.co) for ob in obs for v in ob.data.vertices if v.co.z < 0.3], [], []); holder = type('G', (), {'data': merged})
        feet[kind] = rb_frame_ground(holder); bpy.data.meshes.remove(merged)
    for a, b in (('steel', 'timber'), ('steel', 'ladder'), ('timber', 'ladder')):
        gap = rb_frame_apart(feet[a], feet[b]); print('PART gap %s-%s %.3f' % (a, b, gap))
        assert gap > 0.02, ('two frames overlap on the ground', a, b, gap)
    R, U = RB_VIEW['right'], RB_VIEW['up']; xs = []; ys = []
    for nm in hosts:
        for v in bpy.data.objects[nm].data.vertices: xs.append(v.co.dot(R)); ys.append(v.co.dot(U))
    print('PART picture %.2f wide, %.2f high' % (max(xs) - min(xs), max(ys) - min(ys)))
    info = rb_contract(K, hosts, 'three frames: a timber triangle with iron brackets standing, a square steel frame with a brace standing behind it, an aluminium ladder frame lying in front', 'frame_v6')
    info['dimensions'] = RB_FRAME
    info['stipple']['dark_below'] = 36                        # ink dots on the dark shade tones too: pale dots look chalky on them
    return info
