# Alloy Scrap: a bent sheet with two punched holes and a torn edge, lying on a piece of a broken
# gear and a cut bar. Placed from the corners of its 2D icon (100 of its pixels = 1), whose three
# pieces fit no single camera. X is to the right, Y away from us.
RB_SCRAP = {
    'bar': {'at': (0.16, 0.36), 'wide': 0.98, 'cut': 0.17, 'long': 2.10, 'heading': 50.0, 'round': 0.030},      # the middle of its near end; degrees round from X; the radius of its edges
    'gear': {'at': (-0.46, 1.90), 'high': 0.40, 'hub': 0.52, 'r': (0.86, 1.07, 1.34, 1.74), 'teeth': (195.0, 225.0, 255.0), 'step': 30.0,      # bore, hub, root and tip
             'tooth': (8.6, 4.6),                                                            # half a tooth, at its root and its tip, in degrees
             'breaks': (((1.34, 182.0), (1.20, 179.0), (1.07, 176.0), (0.86, 168.0)),        # the broken ends, as (radius, degrees)
                        ((0.86, 290.0), (1.07, 281.0), (1.20, 277.0), (1.34, 267.0))),
             # A fracture between the two teeth that face us (owner: it must show at 60 px, so it is a real break that
             # opens at the rim, and 60% wider than the first one, which split a tooth): the angle of the gap, then each
             # jagged wall of the break as (radius, sideways) from the rim to its inner end, then the dark crack on the top
             # that carries on inward, its widths at each end, and the width of its pale edge.
             'crack': (240.0, ((1.42, -0.160), (1.341, -0.099), (1.278, -0.118), (1.199, -0.051), (1.12, 0.0)),
                       ((1.12, 0.0), (1.182, 0.064), (1.250, 0.042), (1.329, 0.115), (1.42, 0.154)),
                       ((1.14, 0.0), (1.105, -0.012), (1.07, 0.0)), 0.100, 0.120, 0.030,
                       ((1.07, 0.0), (1.00, 0.022), (0.93, -0.012), (0.88, 0.0)), 0.120, 0.072)},      # and on across the hub's raised ring to its hole
    'sheet': {'corner': (-1.78, 1.81), 'wide': 2.27, 'thick': 0.115,
              'profile': ((0.0, 0.0), (0.40, 0.10), (0.90, 0.19), (1.40, 0.17), (1.85, 0.07), (2.12, 0.02), (2.32, 0.07), (2.47, 0.23), (2.60, 0.47), (2.79, 0.88), (2.98, 1.36)),      # along it, (out, up)
              'left': ((0.0, 0.0), (0.50, 0.0), (1.10, 0.06), (1.70, 0.28), (2.25, 0.58), (2.95, 0.72), (3.70, 0.80)),                   # its left edge, as (along, across)
              'torn': ((0.0, 0.0), (0.26, -0.18), (0.47, -0.21), (0.66, 0.05), (0.80, 0.0), (0.90, -0.17), (1.10, -0.22), (1.27, 0.04), (1.40, -0.07), (1.72, 0.0)),      # its right edge, across from full width
              'holes': ((1.05, 0.46), (1.05, 1.59)), 'hole_r': 0.26,      # side by side, parallel to the front edge, as in the 2D icon (owner)
              'dots': (1.45, 2.14),                                       # from and to along it
              'flap': (((2.70, 0.95), (3.36, 1.25), (3.36, 1.53), (2.70, 1.23)), ((2.70, 1.37), (3.36, 1.67), (3.36, 1.76), (2.70, 1.46))),      # its reflection, as (along, across)
              'steps': (0.66, 0.845, 0.93)},                              # where its tones change, by how much it faces the light
}


def rb_seg_dist(c, a, b):
    """How far the 2D point c is from the segment a-b."""
    ab = b.xy - a.xy; t = max(0.0, min(1.0, (c - a.xy).dot(ab) / max(ab.length_squared, 1e-12)))
    return (c - (a.xy + ab * t)).length


def rb_path_table(points, per=12):
    """A smooth curve by length: its length, and at(s) -> (point, direction)."""
    P = [Vector(p) for p in rb_smooth(points, per)]; run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + (b - a).length)

    def at(s):
        s = min(max(s, 0.0), run[-1]); k = max(j for j in range(len(P) - 1) if run[j] <= s)
        f = (s - run[k]) / (run[k + 1] - run[k]); way = lambda j: (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
        return P[k].lerp(P[k + 1], f), way(k).lerp(way(k + 1), f).normalized()
    return run[-1], at


def rb_thin_solid(K, name, outline, holes, surface, thick, mat, label, grid):
    """A sheet with real holes: surface(a, t) -> (a point on its top, the way its top faces there).
    Returns it, each face's kind (0 top, 1 underside, 2 edge, 3 a hole's wall) and its points' (a, t)."""
    edges = lambda start, n: [(start + k, start + (k + 1) % n) for k in range(n)]; pts, lines = [], []
    for loop in [outline] + holes:
        lines += edges(len(pts), len(loop)); pts += [tuple(p) for p in loop]
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]; inside = lambda p: rb_within(p, outline) and not any(rb_within(p, h) for h in holes)
    cells = lambda lo, hi: [lo + grid * (k + 0.5) for k in range(int((hi - lo) / grid))]
    pts += [p for p in ((x, y) for x in cells(min(xs), max(xs)) for y in cells(min(ys), max(ys))) if inside(p)]
    v2, _, tris, *_ = delaunay_2d_cdt([Vector(p) for p in pts], lines, [], 0, 1e-6)
    rim = len(lines)                                        # a sliver between points on one straight edge is not part of the sheet
    thin = lambda t: max(t) < rim and abs((v2[t[1]] - v2[t[0]]).cross(v2[t[2]] - v2[t[0]])) < 1e-5
    tris = [tuple(t) for t in tris if not thin(t) and inside(sum((v2[i] for i in t), Vector((0.0, 0.0))) / 3)]
    used = sorted({i for t in tris for i in t}); new = {i: k for k, i in enumerate(used)}; at = [v2[i] for i in used]; n = len(at); tris = [tuple(new[i] for i in t) for t in tris]
    tops = [surface(p.x, p.y) for p in at]; vs = [q for q, _ in tops] + [q - up * thick for q, up in tops]
    faces = tris + [tuple(n + i for i in t[::-1]) for t in tris]; kinds = [0] * len(tris) + [1] * len(tris)
    pairs = {(t[k], t[(k + 1) % 3]) for t in tris for k in range(3)}
    for a, b in sorted(pairs):
        if (b, a) not in pairs:
            m = (at[a] + at[b]) / 2; hole = any(abs((m - sum((Vector(w) for w in h), Vector((0.0, 0.0))) / len(h)).length - (Vector(h[0]) - Vector(h[len(h) // 2])).length / 2) < grid * 0.3 for h in holes)
            faces.append((b, a, n + a, n + b)); kinds.append(3 if hole else 2)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    ob = K.obj(name, me, mat, False); noink(ob); ob['part_label'] = label
    return ob, kinds, at


def rb_strip_print(K, name, path, width, wrap, mat, label, side):
    """A highlight just inside an edge, along a 2D path. It turns corners cleanly and narrows to a
    point at both ends. `side` (1 or -1) = which side of the path the face is on."""
    rows = rb_dense([tuple(p) for p in path], 0.06, closed=False)       # short steps: the fill skips small bends beside a long edge
    rows = [p for k, p in enumerate(rows) if k == 0 or (p - rows[k - 1]).length > 1e-4]
    ways = [(b - a).normalized() for a, b in zip(rows, rows[1:])]; flip = lambda v: Vector((-v.y, v.x)) * side; inner = []
    for q, a, b in list(zip(rows[1:], ways, ways[1:])):
        m = (flip(a) + flip(b)).normalized(); inner.append(tuple(q + m * width / max(m.dot(flip(a)), 0.5)))
    return rb_print(K, name, [tuple(q) for q in rows] + inner[::-1], wrap, mat, label, max_edge=0.06)


def rb_alloy_scrap(K, metal, P=RB_SCRAP):
    L = {'bar': 1, 'gear': 2, 'sheet': 3}; hosts = []; Z = Vector((0.0, 0.0, 1.0)); light = Vector(SUN_DIR).normalized(); cream = rb_flat('cream_print')
    B, G, S = P['bar'], P['gear'], P['sheet']; h = math.radians(B['heading']); along = Vector((math.cos(h), math.sin(h), 0.0)); across = Vector((math.sin(h), -math.cos(h), 0.0))
    steel, blue, worn = 'scrap_bar', 'scrap_gear', rb_rgb((132, 120, 116))
    mix = lambda name, i, j, f: rb_blend(name, i, name, j, f)

    # ---- the bar: square with its corners cut off, and rounded edges. Its near end is torn.
    w, c, far = B['wide'] / 2, B['cut'], B['long']; foot = Vector((*B['at'], 0.0)); on_bar = lambda o, z, s: foot + across * o + Z * z + along * s
    ring = [(-w + c, 0.0), (w - c, 0.0), (w, c), (w, 2 * w - c), (w - c, 2 * w), (-w + c, 2 * w), (-w, 2 * w - c), (-w, c)]
    vs = [tuple(on_bar(o, z, q)) for q in (0.0, far) for o, z in ring]
    bar = mesh(K, 'rb_scrap_bar', vs, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [tuple(range(7, -1, -1)), tuple(range(8, 16))], rb_tone(steel, 1), False)
    bm = bmesh.new(); bm.from_mesh(bar.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); flat = [f.normal.copy() for f in bm.faces]
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=B['round'], offset_type='OFFSET', segments=4, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(bar.data); bm.free()
    bar['part_label'] = L['bar']; noink(bar); hosts.append(bar.name)

    def bar_tone(f):                                        # each piece of a rounded edge takes the tone of its nearest flat face
        n = max(flat, key=lambda q: q.dot(f.normal))
        if n.dot(along) < -0.6:
            return 3
        o, z = n.dot(across), n.z
        return 2 if z > 0.9 else 4 if z > 0.4 and o > 0 else 1 if z > 0.4 else 0 if z > -0.4 else 5
    rb_by_face(bar, (mix(steel, 0, 1, 0.12), rb_tone(steel, 1), mix(steel, 1, 2, 0.25), rb_tone(steel, 2), mix(steel, 0, 1, 0.75), mix(steel, 0, 1, 0.0)), bar_tone)
    side = lambda s, z: on_bar(w + 0.002, z, s); side_tone = mix(steel, 0, 1, 0.12); z0, z1 = c + 0.01, 2 * w - c - 0.01
    rb_face(K, 'rb_scrap_bar_dots', [(0.9, z0), (far - 0.03, z0), (far - 0.03, z1), (1.7, z1)], side, side_tone, L['bar'], lambda q: 0.80 - 0.32 * max(0.0, min(1.0, ((q - foot).dot(along) - 1.1) / 1.2 + 0.3 * (w - q.z))))
    edge = lambda s, d: on_bar(w - c - d, 2 * w + 0.002, s)
    rb_print(K, 'rb_scrap_bar_shine', [(0.10, 0.0), (1.1, 0.0), (far - 0.10, 0.0), (far - 0.35, 0.075), (1.30, 0.045)], edge, cream, L['bar'], max_edge=0.2)
    rb_print(K, 'rb_scrap_bar_band', [(0.80, 0.22), (far - 0.12, 0.22), (far - 0.35, 0.36), (1.30, 0.30)], edge, rb_rgb((156, 138, 126)), L['bar'], max_edge=0.2)
    # The cut end: long torn bands right across it, each with a bright edge.
    end = lambda o, z: on_bar(o, z, -0.002); d = Vector((0.56, 0.83)); m = Vector((-d.y, d.x)); face = [(o * 0.89, w + (z - w) * 0.89) for o, z in ring]
    for k, (off, t) in enumerate(((-0.37, 0.07), (-0.17, 0.11), (0.08, 0.13), (0.31, 0.09))):
        q = lambda f, up: tuple(Vector((0.0, w)) + d * f + m * (off + up * t))
        for name, shape, mat in (('dark', (q(-0.8, 0.0), q(-0.22, -0.15), q(-0.16, 0.10), q(0.8, 0.0), q(0.8, 0.75), q(0.16, 0.45), q(0.10, 0.85), q(-0.8, 0.55)), mix(steel, 1, 0, 0.10)),
                                 ('lit', (q(-0.8, 0.0), q(-0.22, -0.15), q(-0.16, 0.10), q(0.8, 0.0), q(0.8, -0.28), q(-0.14, -0.22), q(-0.24, -0.50), q(-0.8, -0.30)), rb_rgb((182, 181, 186)))):
            rb_print(K, 'rb_scrap_cut_%s_%d' % (name, k), rb_clip(shape, face), end, mat, L['bar'], max_edge=0.2)

    # ---- the piece of gear, with its hub's raised ring. Both ends are broken.
    mid = Vector((*G['at'], 0.0)); bore, hub, root, tip = G['r']; polar = lambda r, deg: (mid.x + r * math.cos(math.radians(deg)), mid.y + r * math.sin(math.radians(deg))); half0, half1 = G['tooth']; first, last = G['breaks']
    arc = lambda r, a, b, n: [polar(r, a + (b - a) * k / n) for k in range(n + 1)]
    rim, tips = [], []
    for k, t in enumerate(G['teeth']):
        before, after = t - G['step'] / 2, t + G['step'] / 2
        rim += arc(root, max(before, first[0][1] + 1), t - half0, 4)
        tips.append(len(rim) + 1); rim += [polar(tip - 0.05, t - half1 - 0.3), polar(tip, t - half1 + 0.8), polar(tip, t + half1 - 0.8), polar(tip - 0.05, t + half1 + 0.3)]
        rim += arc(root, t + half0, min(after, last[-1][1] - 1), 4)
    outline = []
    for q in rim + [polar(*b) for b in last[::-1]] + arc(bore, last[0][1] - 1, first[-1][1] + 1, 40) + [polar(*b) for b in first[::-1]]:
        if not outline or (Vector(q) - Vector(outline[-1])).length > 0.004:
            outline.append(q)
    gear = rb_prism(K, 'rb_scrap_gear', outline, lambda u, v, t: (u, v, t), 0.0, G['high'], rb_tone(blue, 1), L['gear']); hosts.append(gear.name)
    deg, wall0, wall1, top_path, wide0, wide1, lip, hub_path, hub0, hub1 = G['crack']; ang = math.radians(deg); out_ = Vector((math.cos(ang), math.sin(ang), 0.0)); side_ = Vector((0.0, 0.0, 1.0)).cross(out_)
    at_ = lambda r, o: (mid.x + out_.x * r + side_.x * o, mid.y + out_.y * r + side_.y * o)
    rb_cut_shape(gear, [at_(r, o) for r, o in wall0 + wall1[1:]], lambda x, y, z: (x, y, z), -0.05, G['high'] + 0.05)      # the break, right through the tooth
    out = lambda f: Vector((f.center.x - mid.x, f.center.y - mid.y, 0.0))
    walls = (mix(blue, 0, 1, 0.0), mix(blue, 0, 1, 0.30), rb_tone(blue, 1), worn)
    cut_ = [Vector(at_(r, o)) for r, o in wall0 + wall1[1:]]
    def in_break(f):                                        # the walls inside the break are dark, so it reads at 60 px: the faces on its outline
        c = f.center.xy
        return abs(f.normal.z) < 0.5 and min(rb_seg_dist(c, a, b) for a, b in zip(cut_, cut_[1:])) < 0.004
    rb_by_face(gear, walls + (rb_flat('bore'),), lambda f: 4 if in_break(f) else 2 if f.normal.z > 0.9 else 3 if out(f).length > tip - 0.08 and abs(f.normal.z) < 0.1 else 1 if f.normal.dot(light) > 0.25 else 0)
    ring_at = lambda r: [polar(r, a) for a in (181.0 + 2.5 * k for k in range(41))]
    band = ring_at(hub) + [polar(0.97, 283.5)] + ring_at(bore)[::-1] + [polar(0.97, 178.0)]
    collar = rb_prism(K, 'rb_scrap_hub', band, lambda u, v, t: (u, v, t), G['high'] - 0.01, G['hub'], rb_tone(blue, 1), L['gear']); hosts.append(collar.name)
    rb_by_face(collar, walls + (mix(blue, 1, 2, 0.55),), lambda f: 4 if f.normal.z > 0.9 else 1 if f.normal.dot(light) > 0.25 else 0)
    shadow = rb_prism(K, 'rb_scrap_under', [polar(bore + 0.01, 165.0 + 126.0 * k / 40) for k in range(41)] + [tuple(on_bar(-w + 0.01, 0.0, q).xy) for q in (0.25, 2.2)] + [(0.60, 3.62), (-0.25, 3.62), (-1.10, 2.95), (-1.55, 2.60)],
                      lambda u, v, t: (u, v, t), 0.0, 0.004, rb_flat('bore'), L['gear']); pw_clean_water(shadow); hosts.append(shadow.name)      # the dark under the sheet
    on_gear = lambda u, v: Vector((u, v, G['high'] + 0.002)); on_gear_lift = lambda lift: (lambda u, v: Vector((u, v, G['high'] + lift))); on_hub = lambda u, v: Vector((u, v, G['hub'] + 0.002))
    for k, i in enumerate(tips):
        rb_strip_print(K, 'rb_scrap_tooth_%d' % k, rim[i - 2:i + 4], 0.026, on_gear, cream, L['gear'], 1)
    rb_strip_print(K, 'rb_scrap_hub_edge', arc(hub, 196, 262, 40), 0.035, on_hub, cream, L['gear'], 1)
    # On the top, a dark crack carries on inward from the break, with a pale edge on its lower right as we see it.
    lit_side = 1 if side_.dot(RB_VIEW['right']) - side_.dot(RB_VIEW['up']) > 0 else -1; r0, r1 = top_path[0][0], top_path[-1][0]
    width = lambda r: wide1 + (wide0 - wide1) * (r - r1) / (r0 - r1)
    rb_print(K, 'rb_scrap_crack', [at_(r, o + width(r) / 2) for r, o in top_path] + [at_(r, o - width(r) / 2) for r, o in top_path[::-1]], on_gear_lift(0.004), rb_flat('bore'), L['gear'], max_edge=0.05)
    rb_print(K, 'rb_scrap_crack_edge', [at_(r, o + lit_side * width(r) / 2) for r, o in top_path[1:]] + [at_(r, o + lit_side * (width(r) / 2 + lip)) for r, o in top_path[:0:-1]], on_gear_lift(0.005), cream, L['gear'], max_edge=0.05)
    # Down the hub's step, then across its raised ring, so that the crack runs on from the tooth to the hole.
    rb_print(K, 'rb_scrap_crack_step', [(-hub0 / 2 - 0.006, G['high'] - 0.01), (hub0 / 2 - 0.006, G['high'] - 0.01), (hub0 / 2 + 0.008, (G['high'] + G['hub']) / 2), (hub0 / 2, G['hub'] + 0.002), (-hub0 / 2, G['hub'] + 0.002), (-hub0 / 2 + 0.010, (G['high'] + G['hub']) / 2)],
             lambda u, v: Vector((*at_(hub + 0.004, u), v)), rb_flat('bore'), L['gear'], max_edge=0.02)
    h0, h1 = hub_path[0][0], hub_path[-1][0]; hw = lambda r: hub1 + (hub0 - hub1) * (r - h1) / (h0 - h1); on_hub_lift = lambda u, v: Vector((u, v, G['hub'] + 0.004))
    rb_print(K, 'rb_scrap_crack_hub', [at_(r, o + hw(r) / 2) for r, o in hub_path] + [at_(r, o - hw(r) / 2) for r, o in hub_path[::-1]], on_hub_lift, rb_flat('bore'), L['gear'], max_edge=0.05)
    rb_print(K, 'rb_scrap_crack_hub_edge', [at_(r, o + lit_side * hw(r) / 2) for r, o in hub_path[1:]] + [at_(r, o + lit_side * (hw(r) / 2 + lip)) for r, o in hub_path[:0:-1]], lambda u, v: Vector((u, v, G['hub'] + 0.005)), cream, L['gear'], max_edge=0.05)
    gap_ = math.degrees(0.17 / root)                         # the dots stop either side of the break
    for j, (a, b) in enumerate(((208, deg - gap_), (deg + gap_, 264))):
        rb_face(K, 'rb_scrap_gear_dots_%d' % j, arc(hub + 0.03, a, b, 9) + arc(root - 0.03, b, a, 9), on_gear, rb_tone(blue, 1), L['gear'],
                lambda q: 0.80 - 0.32 * max(0.0, min(1.0, (math.degrees(math.atan2(q.y - mid.y, q.x - mid.x)) % 360 - 212) / 46)))

    # ---- the sheet: bent along its length, and lowered until it rests on the gear and on the bar.
    long, curve = rb_path_table(S['profile']); wide, thick = S['wide'], S['thick']; corner = Vector((*S['corner'], 0.0)); rests = [1.2, 1.4]      # how high its left and right sides are

    def surface(a, t):
        (l, z), (dl, dz) = curve(a); slope = (rests[1] - rests[0]) / wide
        up = (across + Z * slope).cross(along * dl + Z * dz).normalized()
        return corner + along * l + across * t + Z * (z + rests[0] + slope * t), up
    left = [tuple(q) for q in rb_smooth(S['left'], 8)]; torn = [(a, wide + t) for a, t in S['torn']]
    bend_to = lambda t, way: [(0.05 * (1 - math.sin(x)), t + way * 0.05 * (1 - math.cos(x))) for x in (math.pi / 2 * k / 5 for k in range(6))]      # its near corners, rounded
    torn = bend_to(wide, -1)[::-1] + torn[1:]; left = bend_to(0.0, 1)[::-1] + [q for q in left if q[0] > 0.06]
    outline = torn + [(long - 0.05, wide), (long - 0.015, wide - 0.015), (long, wide - 0.05), (long, left[-1][1] + 0.05), (long - 0.015, left[-1][1] + 0.015), (long - 0.05, left[-1][1])] + [q for q in left[::-1] if q[0] < long - 0.06]
    outline = [tuple(q) for q in rb_dense(outline, 0.03)]
    holes = [[(a + S['hole_r'] * math.cos(2 * math.pi * k / 72), t + S['hole_r'] * math.sin(2 * math.pi * k / 72)) for k in range(72)] for a, t in S['holes']]

    def below(q):                                           # what is under a point: the gear or its hub, and the bar's top or cut corners
        o, s = (q - foot).dot(across), (q - foot).dot(along)
        bar_top = None if abs(o) > w or not -0.06 < s < far else 2 * w - max(0.0, abs(o) - (w - c))
        gear_top = G['hub'] if rb_within((q.x, q.y), band) else G['high'] if rb_within((q.x, q.y), gear_ring) else None
        return gear_top, bar_top
    gear_ring = [(v.co.x, v.co.y) for v in gear.data.vertices if v.co.z < 1e-6]
    grid = [(long * (i + 0.5) / 70, wide * (j + 0.5) / 70) for i in range(70) for j in range(70)]; grid = [g for g in grid if rb_within(g, outline) and not any(rb_within(g, hole) for hole in holes)]
    grid += [(a + 0.002, t) for a, t in outline if a < 0.01]
    for _ in range(24):
        gaps = ([], [])
        for a, t in grid:
            q, up = surface(a, t); q = q - up * thick
            for k, top in enumerate(below(q)):
                if top is not None:
                    gaps[k].append((q.z - top, t / wide))
        for k, weight in ((0, lambda f: 1 - f), (1, lambda f: f)):
            gap, f = min(gaps[k]); rests[k] -= gap / max(weight(f), 0.35)
    touch = [round(min(g)[0], 4) for g in gaps]; assert max(abs(g) for g in touch) < 0.004, ('the sheet does not rest on both', touch)
    rests = [v + 0.003 for v in rests]                     # a hair of room, because the points above are only a sample
    sheet, kinds, at = rb_thin_solid(K, 'rb_scrap_sheet', outline, holes, surface, thick, rb_tone(metal, 1), L['sheet'], 0.06); hosts.append(sheet.name)
    me = sheet.data; value = me.attributes.new('rb_lit', 'FLOAT', 'POINT')
    for i, p in enumerate(at):
        value.data[i].value = value.data[len(at) + i].value = max(0.0, min(1.0, surface(p.x, p.y)[1].dot(light)))
    ramp = RB_PALETTE[metal]['ramp']; part = lambda a, b, f: tuple(x + (y - x) * f for x, y in zip(a, b))
    tones = rb_stepped('rb_scrap_sheet_top', 'rb_lit', S['steps'], (ramp[0], part(ramp[0], ramp[1], 0.55), ramp[1], ramp[2]))
    mats = (tones, mix(metal, 0, 1, 0.0), rb_rgb((82, 86, 98)), rb_rgb((128, 124, 126)), rb_rgb((54, 55, 64)), rb_rgb((150, 142, 136)))

    def sheet_tone(f):
        kind = kinds[f.index]
        if kind == 2:
            return 3 if f.normal.dot(light) > 0.30 and f.normal.dot(across) > 0.2 else 2
        return kind if kind < 2 else 5 if f.normal.dot(light) > 0.20 else 4
    rb_by_face(sheet, mats, sheet_tone)
    clear = me.attributes['icon_stipple_clear'].data; me.attributes.new('icon_shade_occlusion', 'FLOAT', 'CORNER'); sheet.pass_index = 0; level = lambda v: max(0.0, min(1.0, v))
    for li in me.attributes['icon_shade_occlusion'].data:
        li.value = 1.0
    for poly in me.polygons:                                # its dots are toward the bend, on the side away from the light
        for li, vi in zip(poly.loop_indices, poly.vertices):
            if kinds[poly.index] == 0 and at[vi][0] < S['dots'][1]:
                clear[li].value = 0.86 - 0.40 * level((at[vi][0] - S['dots'][0]) / 0.55) * level((at[vi][1] - 0.85) / 1.2)
    # What is under each hole shows through it (owner): cut it out of the dark patch on the ground, along the view.
    from mathutils.geometry import convex_hull_2d
    for a0, t0 in S['holes']:
        ring = []
        for k in range(48):
            q, up = surface(a0 + (S['hole_r'] + 0.02) * math.cos(2 * math.pi * k / 48), t0 + (S['hole_r'] + 0.02) * math.sin(2 * math.pi * k / 48))
            for p in (q, q - up * thick):
                g = p - RB_VIEW['back'] * (p.z / RB_VIEW['back'].z); ring.append((g.x, g.y))
        ring = [ring[i] for i in convex_hull_2d(ring)]
        rb_cut_shape(shadow, ring, lambda x, y, z: (x, y, z), -0.05, 0.05)
    on_sheet = lambda a, t: (lambda q, up: q + up * 0.003)(*surface(a, t))
    rb_strip_print(K, 'rb_scrap_flap_edge', [(long, wide - 0.05), (long, left[-1][1] + 0.06)], 0.040, on_sheet, cream, L['sheet'], -1)
    rb_strip_print(K, 'rb_scrap_near_edge', [(0.0, 0.09)] + torn, 0.037, on_sheet, cream, L['sheet'], -1)
    for k, band_ in enumerate(S['flap']):
        rb_print(K, 'rb_scrap_flap_%d' % k, band_, on_sheet, mix(metal, 1, 2, 0.25), L['sheet'], max_edge=0.06)
    bend = next(a for a in (long * k / 400 for k in range(200, 400)) if curve(a)[1].y > 0.45)
    rb_print(K, 'rb_scrap_bend', [(bend - 0.03 + 0.05 * f, 0.70 + (wide - 0.78) * f) for f in (k / 30 for k in range(31))] + [(bend - 0.03 + 0.05 * f + 0.095 * math.sin(math.pi * f) ** 0.7, 0.70 + (wide - 0.78) * f) for f in (k / 30 for k in range(29, 0, -1))], on_sheet, cream, L['sheet'], max_edge=0.06)
    for k, (a0, t0) in enumerate(S['holes']):
        r = S['hole_r']; span = [math.radians(d) for d in range(30, 241, 4)]      # the edge that faces the light
        rb_print(K, 'rb_scrap_hole_edge_%d' % k, [(a0 + (r - 0.003) * math.cos(a), t0 + (r - 0.003) * math.sin(a)) for a in span] + [(a0 + (r - 0.003 + 0.035 * math.sin((a - span[0]) / (span[-1] - span[0]) * math.pi)) * math.cos(a), t0 + (r - 0.003 + 0.035 * math.sin((a - span[0]) / (span[-1] - span[0]) * math.pi)) * math.sin(a)) for a in span[-2:0:-1]], on_sheet, cream, L['sheet'], max_edge=0.08)
    return {'hosts': hosts, 'labels': L, 'P': dict(P, touch=touch, rests=[round(v, 4) for v in rests])}
