# Gold's watch, which stands beside its bar (owner, 1 December 2026). It is a wristwatch with a closed
# metal bracelet, lying on its side, as people put one down. It rests on the edge of its case and the
# back of its bracelet. The bracelet is narrower than the case, so this tips its face up toward us. The
# watch is to the scale of a 1 kg gold bar, about 11 cm long. Lengths are in the bar's width.
#
# Its own directions are t toward 12 o'clock (to our left), a toward 3 o'clock (up, where the crown is)
# and f out of its face. (0, 0, 0) is the middle of its case.
RB_WATCH = {
    'at': (2.17, -1.50), 'turn': -16.0,         # the middle of its case on the ground, and how far round its face looks from the camera (degrees, negative to our left)
    'r': 0.56, 'thick': 0.28, 'bezel': 0.115, 'dial': 0.060,      # the case's radius and thickness, and how wide its bezel is and how far the dial is set in
    'lug': (0.232, 0.345, 0.615),                  # its lugs: their inner and outer edges, and how far along they reach
    'crown': (0.095, 0.125),                    # radius and length
    'loop': (0.90, 0.62), 'back': -0.64,        # half the bracelet's width and depth, and how far behind the case its middle is
    'links': 20, 'wide': (0.235, 0.145), 'deep': 0.095, 'round': 0.016,      # how many links, half their width at the case and at the back, their thickness, and the radius of their edges
    'time': (253.5, 162.0),                     # where the hour and minute hands point, in degrees round from 12: 27 minutes past 8 (owner)
    'dial_rgb': (255, 226, 132), 'shine': -62.0,      # the dial's colour, and which way the bands of light lean on its glass, in degrees
}


def rb_block(K, name, corners, radius, tones, label):
    """A block with rounded edges from its eight corners: four round one end, then the four opposite
    them. tones = its shaded, middle and lit materials. Each piece of a rounded edge takes the tone of
    the flat face it is nearest to."""
    host = mesh(K, name, [tuple(q) for q in corners], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], tones[1], False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); flat = [f.normal.copy() for f in bm.faces]
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=radius, offset_type='OFFSET', segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(host.data); bm.free()
    host['part_label'] = label; noink(host); light = Vector(SUN_DIR).normalized(); tone = [2 if v.dot(light) > 0.62 else 1 if v.dot(light) > 0.15 else 0 for v in flat]
    rb_by_face(host, tones, lambda f: tone[max(range(len(flat)), key=lambda k: flat[k].dot(f.normal))])
    return rb_shaded(host, lambda p: 1.0)                       # too small for dots


def rb_watch(K, metal, glow, warm, labels, W=RB_WATCH):
    """labels = the case, two that the bracelet's links take in turn, and the crown."""
    R, h, bezel = W['r'], W['thick'], W['bezel']; z = Vector((0.0, 0.0, 1.0)); yaw, turn = RB_VIEW['facing'], math.radians(W['turn'])
    to_us, right = Vector((math.sin(yaw), -math.cos(yaw), 0.0)), Vector((math.cos(yaw), math.sin(yaw), 0.0))
    f0 = to_us * math.cos(turn) + right * math.sin(turn); T = -(right * math.cos(turn) - to_us * math.sin(turn))
    # The bracelet's middle line, as (t, f), from just inside one side of the case round the back to the other.
    (la, lb), back = W['loop'], W['back']; a0 = math.acos((R - 0.10) / la)
    dense = [(la * math.cos(q), back + lb * math.sin(q)) for q in (a0 - (math.pi + 2 * a0) * k / 2000 for k in range(2001))]; runs = [0.0]
    for p, q in zip(dense, dense[1:]):
        runs.append(runs[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    n = W['links']; path, j = [], 0
    for k in range(n + 1):
        while j < 1999 and runs[j + 1] < runs[-1] * k / n:
            j += 1
        path.append(dense[j])
    half = lambda k: W['wide'][0] + (W['wide'][1] - W['wide'][0]) * (1 - abs(2 * k / n - 1))
    links = []
    for k in range(n):
        (t0, f0_), (t1, f1_) = path[k], path[k + 1]; mid = (0.5 * (t0 + t1), 0.5 * (f0_ + f1_)); d = math.hypot(t1 - t0, f1_ - f0_); u = ((t1 - t0) / d, (f1_ - f0_) / d); out = (-u[1], u[0])
        if out[0] * mid[0] + out[1] * (mid[1] - back) < 0:
            out = (-out[0], -out[1])
        links.append((path[k], path[k + 1], u, out, half(k + 0.5)))
    # The case: its profile, (radius, f), from the middle of its back round to the middle of its dial.
    edge, face = 0.05, h / 2 - W['dial']; inner = R - bezel
    prof = [(R - edge + edge * math.sin(q), -h / 2 + edge - edge * math.cos(q)) for q in (math.pi / 2 * k / 5 for k in range(6))] + [(R, h / 2 - 0.10), (R - 0.060, h / 2), (inner + 0.012, h / 2), (inner, h / 2 - 0.012), (inner, face)]
    # How far it tips back until its case and its bracelet both touch the ground.
    case_low = [(-r, f, 0.0) for r, f in prof]; b = W['round']; loop_low = [(b - w, end[1] + o[1] * (W['deep'] / 2 - b) + u[1] * b * s, b) for p, q, u, o, w in links for end, s in ((p, 1), (q, -1))]
    low = lambda pts, tip: min(a * math.cos(tip) + f * math.sin(tip) - b for a, f, b in pts); lo, hi = 0.0, 1.0
    for _ in range(40):
        tip = (lo + hi) / 2; lo, hi = (tip, hi) if low(loop_low, tip) > low(case_low, tip) else (lo, tip)
    F = f0 * math.cos(tip) + z * math.sin(tip); A = z * math.cos(tip) - f0 * math.sin(tip); o = Vector((*W['at'], -low(case_low, tip)))
    place = lambda t, a, f: o + T * t + A * a + F * f
    ramp = RB_PALETTE[metal]['ramp']; mix = lambda p, q, s: tuple(x + (y - x) * s for x, y in zip(p, q)); plain = lambda rgb: pw_flat('rb_watch_%d_%d_%d' % tuple(round(v) for v in rgb), rb_lin(rgb))
    toon = pw_toon_rgb('rb_gold_round', ((0.45, rb_lin(ramp[0])), (0.80, rb_lin(ramp[1])), (9.0, rb_lin(mix(ramp[2], warm, 0.45))))); light_m = plain(glow); hosts = []; tones = (rb_tone(metal, 0), rb_tone(metal, 1), plain(mix(ramp[2], warm, 0.45)))

    # The case.
    m, c = 192, len(prof); spin = [2 * math.pi * k / m for k in range(m)]
    vs = [place(r * math.cos(q), r * math.sin(q), f) for r, f in prof for q in spin] + [place(0, 0, -h / 2), place(0, 0, face)]
    fs = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(c - 1) for k in range(m)] + [(c * m, (k + 1) % m, k) for k in range(m)] + [(c * m + 1, (c - 1) * m + k, (c - 1) * m + (k + 1) % m) for k in range(m)]
    case = rb_solid(K, 'rb_watch_case', vs, fs, toon, labels[0], False); hosts.append(case.name); dial = plain(W['dial_rgb'])
    first = len(case.data.materials)
    for mat in (dial, rb_tone(metal, 1), rb_tone(metal, 0)):
        case.data.materials.append(mat)
    for poly in case.data.polygons:                             # its dial, its sloping edge and flat bezel, and the step down to the dial. The rest is shaded as a round thing
        band = poly.index // m if poly.index < (c - 1) * m else None
        if poly.index >= (c - 1) * m + m:
            poly.material_index = first
        elif band in (6, 7, 8):
            poly.material_index = first + 1
        elif band == 9:
            poly.material_index = first + 2
    put = lambda name, ring, f, mat, max_edge=0.03: rb_print(K, 'rb_watch_' + name, ring, lambda t, a: place(t, a, f(math.hypot(t, a)) if callable(f) else f), mat, labels[0], max_edge=max_edge)
    # Angles are in degrees round the dial from 12, the way the hands go.
    polar = lambda r, deg: (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))

    def arc(name, mid, span, r0, r1, f, mat):                   # part of a ring, pointed at both ends
        w = lambda k: (r1 - r0) / 2 * math.sin(math.pi * k / 48) ** 0.5; rc = (r0 + r1) / 2; at = lambda k: mid - span / 2 + span * k / 48
        put(name, [polar(rc + w(k), at(k)) for k in range(49)] + [polar(rc - w(k), at(k)) for k in range(47, 0, -1)], f, mat)
    # The light comes from our upper left, which is at 45 on this dial.
    slope = lambda r: h / 2 - 0.10 * (r - R + 0.060) / 0.060 + 0.0020
    arc('edge_light', 45, 150, R - 0.054, R - 0.004, slope, plain(mix(ramp[2], warm, 0.45)))
    arc('edge_shade', 225, 120, R - 0.054, R - 0.004, slope, rb_tone(metal, 0))
    arc('bezel_shade', 225, 130, inner + 0.014, R - 0.062, h / 2 + 0.0010, rb_tone(metal, 0))
    arc('bezel_light', 45, 120, inner + 0.014, R - 0.062, h / 2 + 0.0010, light_m)
    arc('bezel_glint', 205, 34, inner + 0.020, R - 0.068, h / 2 + 0.0018, plain(mix(ramp[2], warm, 0.7)))
    rb_line(tagged_line(K, 'rb_watch_dial_edge', [tuple(place(*polar(inner, q), h / 2 + 0.002)) for q in range(361)], labels[0]))
    # The dial: the shadow of its rim, two bands of light on its glass, then its marks and hands.
    shadow = [polar(inner - 0.004, q) for q in range(-45, 136, 3)] + [polar(inner - 0.004 - 0.055 * math.cos(math.radians(q - 45)), q) for q in range(132, -45, -3)]
    put('dial_shadow', shadow, face + 0.0010, plain(mix(W['dial_rgb'], ramp[1], 0.45)))
    shine = plain(mix(W['dial_rgb'], glow, 0.75)); reach = lambda x: math.sqrt((inner - 0.006) ** 2 - x * x)      # the bands run from upper right to lower left as we see it
    for k, (x0, x1) in enumerate(((0.02, 0.15), (0.19, 0.235))):
        xs = [x0 + (x1 - x0) * q / 8 for q in range(9)]; ring = [(x, reach(x)) for x in xs] + [(x, -reach(x)) for x in xs[::-1]]; lean = math.radians(W['shine'])
        put('glass_%d' % k, [(x * math.cos(lean) - y * math.sin(lean), x * math.sin(lean) + y * math.cos(lean)) for x, y in ring], face + 0.0020, shine)
    ink = rb_flat('ink_print')
    for k in range(12):
        big = k % 3 == 0; r1, r0, w = inner - 0.045, inner - (0.135 if big else 0.105), 0.021 if big else 0.013; q = math.radians(30 * k); d, s = (math.cos(q), math.sin(q)), (-math.sin(q), math.cos(q))
        put('mark_%02d' % k, [(d[0] * r + s[0] * e, d[1] * r + s[1] * e) for r, e in ((r0, -w), (r1, -w), (r1, w), (r0, w))], face + 0.0030, ink)
    for name, deg, long, w in (('hour', W['time'][0], 0.21, 0.030), ('minute', W['time'][1], 0.325, 0.022)):
        q = math.radians(deg); d, s = (math.cos(q), math.sin(q)), (-math.sin(q), math.cos(q))
        put(name + '_hand', [(d[0] * r + s[0] * e, d[1] * r + s[1] * e) for r, e in ((0.0, -w * 0.7), (long * 0.72, -w), (long, 0.0), (long * 0.72, w), (0.0, w * 0.7))], face + 0.0045, ink)
    put('pin', [polar(0.042, q) for q in range(0, 360, 12)], face + 0.0060, ink)

    # Its four lugs, then its crown.
    a1, a2, reach = W['lug']
    for st in (-1, 1):
        for sa in (-1, 1):
            t0, t1 = st * 0.36, st * reach; e = [sa * a1, sa * a2]
            corners = [place(t0, a, f) for a, f in ((e[0], -0.10), (e[1], -0.10), (e[1], 0.085), (e[0], 0.085))] + [place(t1, a, f) for a, f in ((e[0], -0.17), (e[1], -0.17), (e[1], -0.04), (e[0], -0.04))]
            hosts.append(rb_block(K, 'rb_watch_lug_%d_%d' % (st > 0, sa > 0), corners, 0.022, (tones[1], tones[1], tones[2]), labels[0]).name)
    cr, cl = W['crown']; q = 0.018; prof = [(cr, R - 0.05), (cr, R + cl - q), (cr - q, R + cl)]; m = 48; spin = [2 * math.pi * k / m for k in range(m)]
    vs = [place(r * math.cos(s), a, -0.01 + r * math.sin(s)) for r, a in prof for s in spin]
    crown = rb_solid(K, 'rb_watch_crown', vs, [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(2) for k in range(m)] + [tuple(range(m)), tuple(range(2 * m, 3 * m))], toon, labels[3], False); hosts.append(crown.name)
    crown.data.materials.append(tones[2])
    for poly in crown.data.polygons:                            # its rounded end and top are lit
        if poly.index >= m:
            poly.material_index = len(crown.data.materials) - 1
    for k, deg in enumerate((38, 62, 86, 110, 134)):            # its grip
        rb_print(K, 'rb_watch_grip_%d' % k, [(deg - 4, R + 0.035), (deg + 4, R + 0.035), (deg + 4, R + cl - 0.026), (deg - 4, R + cl - 0.026)], lambda s, a: place((cr + 0.0015) * math.cos(math.radians(s)), a, -0.01 + (cr + 0.0015) * math.sin(math.radians(s))), rb_tone(metal, 0), labels[3], max_edge=2.0)

    # The bracelet: each link a block, with a polished strip down the middle of its outside.
    for k, (p, r, u, out, w) in enumerate(links):
        e = W['deep'] / 2; pts = [(p[0] + out[0] * s * e, p[1] + out[1] * s * e) for s in (-1, 1)] + [(r[0] + out[0] * s * e, r[1] + out[1] * s * e) for s in (1, -1)]
        corners = [place(t, -w, f) for t, f in pts] + [place(t, w, f) for t, f in pts]; label = labels[1 + k % 2]
        hosts.append(rb_block(K, 'rb_watch_link_%02d' % k, corners, W['round'], tones, label).name)
        on = lambda s, a, p=p, r=r, out=out: place(p[0] + (r[0] - p[0]) * s + out[0] * (e + 0.0015), a, p[1] + (r[1] - p[1]) * s + out[1] * (e + 0.0015))
        normal = T * out[0] + F * out[1]
        strip = light_m if normal.dot(Vector(SUN_DIR).normalized()) > 0.45 else plain(mix(ramp[1], warm, 0.50))
        rb_print(K, 'rb_watch_strip_%02d' % k, [(0.14, -w * 0.30), (0.86, -w * 0.30), (0.86, w * 0.30), (0.14, w * 0.30)], on, strip, label, max_edge=2.0)
    return hosts


def rb_gold_set(K, metal, glow, warm, side_warm, W=RB_WATCH):
    """Gold: its bar, with a gold watch beside it. Its bands of light stay yellow: `warm` on its top
    and near end, `side_warm` on its side. `glow` is the colour of its brightest band and its edges."""
    L = {'bar': 1, 'case': 2, 'links': 3, 'links_between': 4, 'crown': 5}
    b = rb_metal_bar(K, metal, glow, bands=(warm, side_warm))
    return {'hosts': b['hosts'] + rb_watch(K, metal, glow, warm, (L['case'], L['links'], L['links_between'], L['crown']), W), 'labels': L, 'P': {'bar': b['P'], 'watch': W}}
