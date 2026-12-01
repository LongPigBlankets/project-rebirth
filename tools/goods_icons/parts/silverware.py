# Silver's spoon and necklace, which lie on the ground beside its bar (owner, 1 December 2026). They are
# to the bar's scale: if it is 30 cm long, the spoon is about 22 cm. The necklace is thicker than a
# real one, so that it shows at 60 px. Lengths are in the bar's width.

RB_SPOON = {
    'at': (1.10, -1.95), 'turn': 2.0,           # the middle of the spoon, and which way its handle points (degrees from +X)
    'long': 2.06, 'bowl': (0.82, 0.265, -0.10), # the spoon's length; the bowl's length, half width, and how much narrower it is toward the handle
    'deep': 0.125, 'lip': 0.91,                 # how deep the bowl is, and how far out its hollow reaches
    'neck': 0.040, 'end': 0.105,                # half the handle's width at the neck and near its end
    'thick': 0.056,
    'side': ((0.0, 0.0), (0.45, 0.0), (0.78, 0.035), (1.02, 0.105), (1.30, 0.105), (1.66, 0.030), (2.06, -0.040)),      # how high its middle line is along its length, before it is set on the ground
    'steps': (0.30, 0.52, 0.80),                # its tones change where its surface is this lit
    'rim': 0.030,                               # how wide the bright line round the bowl is
}
RB_NECKLACE = {
    'at': (1.80, -0.79), 'turn': -40.0,         # the middle of the loop, and which way its pendant points (degrees from +X)
    'half': (0.98, 0.66), 'point': 0.42,        # half its length and width, and how much narrower it is toward the pendant
    'beads': 17, 'sizes': (0.088, 0.056),       # how many on each side, and how their radius changes from the pendant to the back
    'middle': 0.100,                            # the radius of the bead that holds the pendant
    'drop': (0.80, 0.34, 0.23),                 # the pendant's length, width and height. It looks shorter from this view
}
RB_SILVER_BRIGHT = 0.46                       # how far the spoon's and necklace's brightest tone goes toward the light's colour, so that their highlights still show


def rb_silver_toon(metal, glow):
    """Three flat tones for small round things, further apart than the bar's, so that they show at this size."""
    ramp = RB_PALETTE[metal]['ramp']; bright = tuple(x + (y - x) * RB_SILVER_BRIGHT for x, y in zip(ramp[2], glow))
    return pw_toon_rgb('rb_silver_round', ((RB_THREE_TONE[0], rb_lin(ramp[0])), (RB_THREE_TONE[1], rb_lin(ramp[2])), (9.0, rb_lin(bright))))


def rb_solid(K, name, vs, fs, mat, label, smooth=True):
    """A closed host without its own ink, its faces all turned outward."""
    host = mesh(K, name, [tuple(v) for v in vs], fs, mat, smooth)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(host.data); bm.free()
    host['part_label'] = label; noink(host)
    return rb_shaded(host, lambda p: 1.0)                       # too small for dots


def rb_spoon(K, metal, glow, label, P=RB_SPOON):
    """A spoon lying on the ground, hollow side up. It rests on the bottom of its bowl and the end of
    its handle. Its top and underside are the same sheet, joined by a round edge of even thickness."""
    L, (bl, bw, skew), t = P['long'], P['bowl'], P['thick']; a = bl / 2; r = t / 2; turn = math.radians(P['turn'])
    e = Vector((math.cos(turn), math.sin(turn), 0.0)); across = Vector((-e.y, e.x, 0.0)); start = Vector((*P['at'], 0.0)) - e * (L / 2); side = rb_smooth(P['side'], 24)

    def high(s):
        for p, q in zip(side, side[1:]):
            if s <= q.x + 1e-9:
                return p.y + (q.y - p.y) * (s - p.x) / (q.x - p.x)
        return side[-1].y

    def half(s):                                                # the bowl's width and the handle's, blended where they meet
        k = (s - a) / a; bowl = bw * math.sqrt(max(0.0, 1 - k * k)) * (1 + skew * k)
        f = max(0.0, min(1.0, (s - bl) / (L - bl))); handle = P['neck'] + (P['end'] - P['neck']) * f * f * (3 - 2 * f)
        grow = max(0.0, min(1.0, (s - bl * 0.72) / (bl * 0.28))); handle *= grow * grow * (3 - 2 * grow); end = P['end']
        if s > L - end:
            handle *= math.sqrt(max(0.0, 1 - ((s - L + end) / end) ** 2))
        return (bowl ** 2.6 + handle ** 2.6) ** (1 / 2.6)

    def top(s, y):                                              # y = how far across it
        k = (s - a) / a; v = min(1.0, abs(y) / max(half(s), 1e-6)); w = min(1.0, v / P['lip']); hollow = P['deep'] * max(0.0, 1 - k * k) ** 0.75 * (1 - w * w) ** 1.1
        f = max(0.0, min(1.0, (s - bl * 0.9) / 0.25)); return high(s) - hollow + 0.020 * f * (3 - 2 * f) * f * math.sqrt(max(0.0, 1 - max(0.0, 1 - (L - s) / 0.35) ** 2.5)) * (1 - v * v)
    n, m = 260, 48; cuts = [L / 2 * (1 - math.cos(math.pi * k / n)) for k in range(1, n)]
    # Set on the ground: the bowl's lowest point and the handle's end both touch it.
    low_at, low = min(((s, top(s, 0.0)) for s in cuts if s < bl), key=lambda q: q[1]); end = high(L)
    level = lambda s: -low - (end - low) * (s - low_at) / (L - low_at)
    lift = t - min(top(s, half(s) * v / 8) + level(s) for s in cuts for v in range(-8, 9))
    place = lambda s, y, up=0.0: start + e * s + across * y + Vector((0.0, 0.0, top(min(max(s, 0.0), L), y) + level(s) + lift + up))
    # The rim, from the bowl's tip round and back, and which way is out from it.
    rim = [(0.0, 0.0)] + [(s, half(s)) for s in cuts] + [(L, 0.0)] + [(s, -half(s)) for s in cuts[::-1]]; c = len(rim); out = []
    for k in range(c):
        (x0, y0), (x1, y1) = rim[k - 1], rim[(k + 1) % c]; d = math.hypot(x1 - x0, y1 - y0); out.append((-(y1 - y0) / d, (x1 - x0) / d))
    arcs = 10; vs, fs = [], []
    for k in range(c):                                          # its round edge
        (s, y), (ox, oy) = rim[k], out[k]; base = place(s, y, -r)
        vs += [base + (e * ox + across * oy) * (r * math.sin(math.pi * q / arcs)) + Vector((0, 0, r * math.cos(math.pi * q / arcs))) for q in range(arcs + 1)]
    w = arcs + 1; fs += [(k * w + q, k * w + q + 1, ((k + 1) % c) * w + q + 1, ((k + 1) % c) * w + q) for k in range(c) for q in range(arcs)]; edge_faces = len(fs)
    for q, drop in ((0, 0.0), (arcs, t)):                       # its top, then its underside
        rows = []
        for k, s in enumerate(cuts):
            first = len(vs); vs += [place(s, half(s) * (2 * j / m - 1), -drop) for j in range(1, m)]
            rows.append([(c - 1 - k) * w + q] + list(range(first, first + m - 1)) + [(k + 1) * w + q])
        fs += [(q, rows[0][j], rows[0][j + 1]) for j in range(m)] + [(n * w + q, rows[-1][j + 1], rows[-1][j]) for j in range(m)]
        fs += [(p[j], g[j], g[j + 1], p[j + 1]) for p, g in zip(rows, rows[1:]) for j in range(m)]
        if q == 0:
            top_faces = len(fs)
    host = rb_solid(K, 'rb_spoon', vs, fs, rb_tone(metal, 1), label, False)
    # Its top has flat tones that follow how much light falls on it. Its edge is in the middle tone and its underside in shade.
    light = Vector(SUN_DIR).normalized(); value = host.data.attributes.new('rb_lit', 'FLOAT', 'POINT'); d = 0.003
    for v in host.data.vertices:
        off = v.co - start; s, y = off.dot(e), off.dot(across); s = min(max(s, 0.012), L - 0.012); y = max(-half(s) + 2 * d, min(half(s) - 2 * d, y))
        normal = (place(s + d, y) - place(s - d, y)).cross(place(s, y + d) - place(s, y - d)).normalized()
        value.data[v.index].value = max(0.0, min(1.0, normal.dot(light)))
    ramp = RB_PALETTE[metal]['ramp']; bright = tuple(x + (y - x) * RB_SILVER_BRIGHT for x, y in zip(ramp[2], glow))
    tones = rb_stepped('rb_spoon_top', 'rb_lit', P['steps'], (ramp[0], ramp[1], ramp[2], bright))
    rb_by_face(host, (tones, rb_tone(metal, 1), rb_tone(metal, 0)), lambda f: 0 if edge_faces <= f.index < top_faces else 2 if f.index >= top_faces or f.index % arcs >= 6 else 1)
    light_m = pw_flat('rb_bar_glow_%d_%d_%d' % glow, rb_lin(glow))
    # A bright line round the bowl's rim, thinner toward the handle.
    last = max(k for k, s in enumerate(cuts) if s < bl * 0.97); run = list(range(-last - 1, last + 2)); vs, fs = [], []
    for k in run:
        (s, y), (ox, oy) = rim[k % c], out[k % c]; thin = min(1.0, (last + 1 - abs(k)) / 45) ** 0.7 + 0.01; wide = P['rim'] * thin
        for q in range(5):
            x1, y1 = s - ox * wide * (1 - q / 4), y - oy * wide * (1 - q / 4); vs.append(tuple(place(x1, y1, 0.0026)))
        base = place(s, y, -r)
        for q in (1, 2, 3):
            t_ = math.pi * q / 14 * thin; vs.append(tuple(base + (e * ox + across * oy) * ((r + 0.0026) * math.sin(t_)) + Vector((0, 0, (r + 0.0026) * math.cos(t_)))))
    fs = [(k * 8 + q, k * 8 + q + 1, (k + 1) * 8 + q + 1, (k + 1) * 8 + q) for k in range(len(run) - 1) for q in range(7)]
    line = noink(mesh(K, 'rb_spoon_rim', vs, fs, light_m, False)); pw_clean_water(line); line['part_label'] = label; line.pass_index = 73
    # A highlight in its hollow, on the far side (the rim hides the near side), and one along its handle.
    steps = 40; mark = lambda name, ring: rb_print(K, name, ring, lambda s, y: place(s, y, 0.0026), light_m, label, max_edge=0.02)
    arc = [math.radians(8 + 80 * k / steps) for k in range(steps + 1)]; thick = lambda k: 0.17 * math.sin(math.pi * k / steps) ** 0.8
    mark('rb_spoon_glint', [(a + a * 0.66 * math.cos(q), bw * 0.66 * math.sin(q)) for q in arc] + [(a + a * (0.66 - thick(k)) * math.cos(arc[k]), bw * (0.66 - thick(k)) * math.sin(arc[k])) for k in range(steps - 1, 0, -1)])
    s0, s1 = bl * 1.20, L - 0.16; slim = lambda k: 0.17 * math.sin(math.pi * k / steps) ** 0.6; at = lambda k: s0 + (s1 - s0) * k / steps
    mark('rb_spoon_streak', [(at(k), half(at(k)) * (slim(k) - 0.34)) for k in range(steps + 1)] + [(at(k), half(at(k)) * (-slim(k) - 0.34)) for k in range(steps - 1, 0, -1)])
    return host


def rb_drop_outline(long, wide, n):
    """A drop's outline from its point, `n` points in equal steps, or they crowd together there."""
    raw = [(long * (1 - math.cos(t)) / 2, math.sin(t) * math.sin(t / 2) ** 1.2) for t in (2 * math.pi * k / 4000 for k in range(4001))]
    k = wide / 2 / max(y for _, y in raw); raw = [(x, y * k) for x, y in raw]; runs = [0.0]
    for (a, b), (c, d) in zip(raw, raw[1:]):
        runs.append(runs[-1] + math.hypot(c - a, d - b))
    out, j = [], 0
    for q in range(n):
        while runs[j + 1] < runs[-1] * q / n:
            j += 1
        out.append(raw[j])
    return out


def rb_necklace(K, metal, glow, labels, P=RB_NECKLACE):
    """A necklace lying on the ground: beads, and a drop-shaped pendant that hangs from a middle bead.
    Neighbouring beads take turns with labels[0] and labels[1], so that a line is drawn
    between them. labels[2] is the pendant and labels[3] its bead."""
    turn = math.radians(P['turn']); e = Vector((math.cos(turn), math.sin(turn), 0.0)); across = Vector((-e.y, e.x, 0.0)); (hl, hw), point = P['half'], P['point']; up = Vector((0.0, 0.0, 1.0))
    ring = [Vector((*P['at'], 0.0)) + e * (hl * math.cos(q)) + across * (hw * math.sin(q) * (1 - point * math.cos(q))) for q in (2 * math.pi * k / 720 for k in range(721))]; runs = [0.0]
    for p, q in zip(ring, ring[1:]):
        runs.append(runs[-1] + (q - p).length)

    def at(far):                                                # the point this far round from the pendant, and which way the necklace runs there
        far %= runs[-1]; k = next(j for j in range(720) if runs[j + 1] >= far - 1e-9); return ring[k].lerp(ring[k + 1], (far - runs[k]) / (runs[k + 1] - runs[k])), (ring[k + 1] - ring[k]).normalized()
    hosts = []; light_m = pw_flat('rb_bar_glow_%d_%d_%d' % glow, rb_lin(glow)); toon = rb_silver_toon(metal, glow)
    toward = (Vector(SUN_DIR).normalized() + RB_VIEW['back'] * 0.6).normalized(); u = toward.orthogonal().normalized(); w = toward.cross(u); front = P['middle']

    def bead(name, q, r, label, rows=20, cols=40):
        m = (rows - 1) * cols
        vs = [q + Vector((math.sin(i) * math.cos(j), math.sin(i) * math.sin(j), math.cos(i))) * r for i in (math.pi * x / rows for x in range(1, rows)) for j in (2 * math.pi * x / cols for x in range(cols))] + [q + up * r, q - up * r]
        fs = [(i * cols + j, i * cols + (j + 1) % cols, (i + 1) * cols + (j + 1) % cols, (i + 1) * cols + j) for i in range(rows - 2) for j in range(cols)] + [(m, (j + 1) % cols, j) for j in range(cols)] + [(m + 1, (rows - 2) * cols + j, (rows - 2) * cols + (j + 1) % cols) for j in range(cols)]
        hosts.append(rb_solid(K, name, vs, fs, toon, label).name)
        rb_print(K, name + '_glint', [(0.36 * math.cos(2 * math.pi * j / 20), 0.36 * math.sin(2 * math.pi * j / 20)) for j in range(20)], lambda x, y: q + (toward + u * x + w * y).normalized() * (r + 0.0012), light_m, label, max_edge=0.2)
    n, (r0, r1) = P['beads'], P['sizes']; sizes = [r0 + (r1 - r0) * k / (n - 1) for k in range(n)]; fit = (runs[-1] / 2 - front) / (2 * sum(sizes)); far = front
    for k, r in enumerate(q * fit for q in sizes):
        for sign in (1, -1):
            bead('rb_bead_%02d_%d' % (k, sign > 0), at(sign * (far + r))[0] + up * r, r, labels[(k + (sign < 0)) % 2])
        far += 2 * r
    # The pendant: a round drop. Its point is inside the middle bead, and its wide part rests on the ground.
    r = P['middle']; q = at(0.0)[0]; bead('rb_bead_middle', q + up * r, r, labels[3])
    long, wide, high = P['drop']; flat = high / wide; tip = q + e * (r * 0.80); n = 48
    rim = rb_drop_outline(long, wide, 240)[:121]; rim = [(x, y) for x, y in rim if x > 0.002 and y > 0.002]
    widest = max(y for _, y in rim); middle = lambda x: r + (widest * flat - r) * min(1.0, x / (long * 0.55)) if r > widest * flat else widest * flat
    on = lambda x, y, a: tip + e * x + across * (y * math.sin(a)) + up * (middle(x) + y * flat * math.cos(a)); m = len(rim)
    vs = [on(x, y, 2 * math.pi * k / n) for x, y in rim for k in range(n)] + [on(0.0, 0.0, 0.0), on(long, 0.0, 0.0)]
    fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m - 1) for k in range(n)] + [(m * n, (k + 1) % n, k) for k in range(n)] + [(m * n + 1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n) for k in range(n)]
    hosts.append(rb_solid(K, 'rb_pendant', vs, fs, toon, labels[2]).name)
    # Its highlight runs along its upper left side, as we see it.
    side = -1 if across.dot(RB_VIEW['right']) > 0 else 1; steps = 40; slim = lambda k: 0.24 * math.sin(math.pi * k / steps) ** 0.7; far = lambda k: long * (0.44 + 0.40 * k / steps)

    def width(x):
        k = next((k for k in range(m - 1) if rim[k + 1][0] >= x), m - 2); (x0, y0), (x1, y1) = rim[k:k + 2]; return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    rb_print(K, 'rb_pendant_glint', [(far(k), 0.1 * (0.34 + slim(k))) for k in range(steps + 1)] + [(far(k), 0.1 * (0.34 - slim(k))) for k in range(steps - 1, 0, -1)], lambda x, a: on(x, width(x) + 0.0025, side * a * 10), light_m, labels[2], max_edge=0.02)
    return hosts


def rb_silver_set(K, metal, glow, P=RB_SPOON, N=RB_NECKLACE):
    """Silver: its bar, with a spoon and a necklace beside it."""
    L = {'bar': 1, 'spoon': 2, 'beads': 3, 'beads_between': 4, 'pendant': 5, 'middle_bead': 6}
    b = rb_metal_bar(K, metal, glow); spoon = rb_spoon(K, metal, glow, L['spoon'], P)
    return {'hosts': b['hosts'] + [spoon.name] + rb_necklace(K, metal, glow, (L['beads'], L['beads_between'], L['pendant'], L['middle_bead']), N), 'labels': L, 'P': {'bar': b['P'], 'spoon': P, 'necklace': N}}
