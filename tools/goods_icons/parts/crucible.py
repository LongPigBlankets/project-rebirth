# Platinum Group Metals: a crucible, its lid leaning on it, and a small sloped bar in front, after the
# owner's approved 2D icon. The crucible is turned about Z and is 1 in radius at its mouth. The lid is
# Nickel's round piece; it stands on its edge in front of the crucible's right side and leans back
# until it touches it. The bar is the shared sloped ingot, seen from the camera that shows its end on
# the left, as the 2D icon does.

RB_PGM = {
    'cup': {'outer': ((0.56, 0.03), (0.62, 0.35), (0.71, 0.70), (0.82, 1.00), (0.92, 1.18), (1.0, 1.28)),      # (radius, height), its foot to its mouth
            'lip': ((1.032, 1.305), (1.046, 1.330), (1.034, 1.352), (0.960, 1.362), (0.890, 1.356), (0.868, 1.336), (0.866, 1.290)),      # over the rim and into the mouth
            'wall': 0.13, 'floor': 0.16, 'tall': 1.09,       # a thick wall, as a crucible has; its heights are stretched by `tall` below the lip, to fill the frame
            'strips': (40.0, 100.0), 'dots': 82.0,           # where its lit, middle and shaded parts change, in degrees round from the light
            'inside': (66, 68, 78),                          # the inside, one flat tone as in the 2D icon
            'streak': ((40.0, 52.0), (0.20, 1.22)),          # a cream streak: degrees to the left of the side facing us, and from and to in height
            'thin': ((60.0, 63.0), (0.30, 1.16))},           # and a thinner one nearer the edge
    'lid': {'r': 0.95, 'thick': 0.12,                        # it would sit inside the rim
            'side': (0.55, 0.83),                            # which way it is from the crucible's middle: (right, toward us)
            'face': -65.0, 'lean': 27.0,                     # its outer face: degrees round to the left of toward us (so to our right), and leaning back onto the crucible
            'round': {'round': 0.040, 'strips': (34.0, 94.0), 'dots': 64.0, 'end_lit': (176, 174, 178), 'end_dim': (108, 109, 118)},
            'rim': (0.84, 0.92)},                            # a cream ring near the edge of its face, as shares of its radius
    'bar': {'size': {'foot': (0.90, 1.95), 'top': (0.66, 1.71), 'high': 0.46, 'round': 0.045, 'cap': 0.016},
            'at': (1.05, -1.05),                             # the middle of its foot, from the crucible's middle (world X, Y); its length runs along Y
            'dots': {'end': ((0.40, 0.994), (0.994, 0.20), (0.994, 0.994)), 'side': ((0.30, 0.994), (0.994, 0.10), (0.994, 0.994))}},
}


def rb_pgm_cup(C):
    """The crucible's numbers with its heights set: the curve stretched by `tall`, the lip moved up with it."""
    k = C['tall']; top = C['outer'][-1][1] * (k - 1)
    return dict(C, outer=tuple((r, z * k) for r, z in C['outer']), lip=tuple((r, z + top) for r, z in C['lip']))


def rb_pgm_profile(C):
    """The crucible's outer curve, its whole turned outline, and its outer radius at a height."""
    outer = [tuple(q) for q in rb_smooth(C['outer'], 8)]
    inner = [(r - C['wall'], z) for r, z in reversed(outer) if C['floor'] + 0.02 < z < C['lip'][-1][1] - 0.01]
    floor_r = outer[0][0] + (outer[1][0] - outer[0][0]) * 0.5 - C['wall']
    loop = [(0.0, 0.0), (outer[0][0] - 0.03, 0.0)] + outer + list(C['lip']) + inner + [(floor_r, C['floor']), (0.0, C['floor'])]
    curve = outer + list(C['lip'][:3])

    def radius(z):
        for (r0, z0), (r1, z1) in zip(curve, curve[1:]):
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return curve[0][0] if z < curve[0][1] else None
    return outer, loop, radius


def rb_crucible(K, name, at, metal, label, C):
    outer, loop, radius = rb_pgm_profile(C); cx, cy = at; Z = Vector((0.0, 0.0, 1.0))
    host = pw_lathe_z(K, name, loop, rb_tone(metal, 1), (cx, cy), 192)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free(); host['part_label'] = label; noink(host)
    light = Vector(SUN_DIR).normalized(); bright = Vector((light.x, light.y, 0.0)).normalized(); t0, t1 = C['strips']; top_z = C['lip'][2][1]
    off = lambda p: Vector((p.x - cx, p.y - cy, 0.0))
    deg = lambda p: math.degrees(math.acos(max(-1.0, min(1.0, off(p).normalized().dot(bright)))))

    def pick(f):
        c = f.center; out = off(c).normalized().dot(f.normal)
        if f.normal.z > 0.5 and c.z > top_z - 0.02:
            return 4                                        # the rim's top
        if f.normal.z < -0.5 and c.z < 0.01:
            return 0                                        # its foot
        if out < 0 or (f.normal.z > 0.5 and c.z < C['floor'] + 0.001):
            return 3                                        # inside
        a = deg(c); return 2 if a < t0 else 1 if a < t1 else 0
    rb_by_face(host, tuple(rb_tone(metal, k) for k in range(3)) + (rb_rgb(C['inside']), rb_flat('cream_print')), pick)
    r_in = lambda p: radius(p.z) is not None and off(p).length < radius(p.z) - C['wall'] * 0.5
    rb_shaded(host, lambda p: 1.0 if r_in(p) or p.z > top_z - 0.08 else 0.88 - 0.42 * max(0.0, min(1.0, (deg(p) - C['dots']) / 50.0)))
    for k, key in enumerate(('streak', 'thin')):
        left, z = C[key]; rb_strip(K, '%s_%s' % (name, key), lambda zz: radius(zz), (cx, cy), left, z, label, 0.01)
    return host, radius


def rb_pgm_lid_frame(L, centre, T, Rh):
    """The lid's outer face direction n, two directions u and w across it, and its back face's middle at distance m.
    Its back is to the crucible and its top leans back onto it, as a plate leans on a wall; its back face looks down
    and to the left."""
    f, lean = math.radians(L['face']), math.radians(L['lean']); Z = Vector((0.0, 0.0, 1.0))
    h = T * math.cos(f) - Rh * math.sin(f); n = h * math.cos(lean) + Z * math.sin(lean); u = (Z - n * n.z).normalized(); w = n.cross(u)
    s = (Rh * L['side'][0] + T * L['side'][1]).normalized(); q = L['round']['round']; R = L['r']; t = L['thick']
    lift = q + (R - q) * math.sqrt(max(0.0, 1.0 - n.z * n.z)) - min(n.z * q, n.z * (t - q)) + 0.001      # its lowest point just clears the ground
    return n, u, w, lambda m: Vector((centre.x, centre.y, 0.0)) + s * m + Z * lift


def rb_lean_disc(L, radius, top_z, heights):
    """A round piece leaning back on something turned about the Z axis through the origin, whose radius at a
    height is radius(z): set up by rb_pgm_lid_frame from L, then slid toward it until it would cut into it.
    `heights` are where its outline is sampled; include its own corners, where it is widest. Gives the
    piece's outer face direction n, u and w across it, its back face's middle, points on it, and a test
    for whether a point (from the middle of its back face) is inside it."""
    centre = Vector((0.0, 0.0, 0.0)); LD = L
    flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right'])
    n, u, w, back_at = rb_pgm_lid_frame(LD, centre, T, Rh); R, t = LD['r'], LD['thick']
    q = LD['round']['round']; ring = lambda r, a: u * r * math.cos(a) + w * r * math.sin(a); turns = [2 * math.pi * k / 96 for k in range(96)]
    edge = [(q - q * math.cos(b), R - q + q * math.sin(b)) for b in (math.pi / 2 * k / 6 for k in range(7))]
    edge = edge + [(t - a, r) for a, r in edge[-2::-1]]     # its rounded edge, as (along, radius), from its back face to its front
    disc = [(ring(r, a), s) for s, r in [(0.0, (R - q) * j / 5) for j in range(1, 6)] + [(t, (R - q) * j / 5) for j in range(1, 6)] + edge for a in turns]

    def in_lid(v):                                          # v from the middle of its back face
        a = v.dot(n); r = (v - n * a).length
        if not 0.0 <= a <= t:
            return False
        end = min(a, t - a); return r <= (R if end >= q else R - q + math.sqrt(max(0.0, q * q - (q - end) ** 2)))
    rim = [Vector((radius(z) * math.cos(a), radius(z) * math.sin(a), z)) for z in heights if radius(z) for a in (2 * math.pi * k / 720 for k in range(720))]

    def cuts(m):
        b = back_at(m)
        for d, s in disc:
            p = b + d + n * s; r = radius(p.z) if 0.0 <= p.z <= top_z else None
            if r and math.hypot(p.x, p.y) < r + 0.001:
                return True
        for p in rim:
            if in_lid(p - b):
                return True
        return False
    lo, hi = 0.2, 4.0
    for _ in range(40):
        m = (lo + hi) / 2; lo, hi = (m, hi) if cuts(m) else (lo, m)
    return {'n': n, 'u': u, 'w': w, 'base': back_at(hi), 'disc': disc, 'in_lid': in_lid}


def rb_pgm_set(K, metal, P=RB_PGM):
    L_cup, L_lid, L_bar = 1, 2, 3; C, LD, B = rb_pgm_cup(P['cup']), P['lid'], P['bar']; centre = Vector((0.0, 0.0, 0.0)); hosts = []
    cup, radius = rb_crucible(K, 'rb_pgm_crucible', (0.0, 0.0), metal, L_cup, C); hosts.append(cup.name)
    # The lid: slid toward the crucible until it would cut into it.
    top_z = C['lip'][2][1]; heights = [top_z * k / 80 for k in range(81)] + [z for r, z in C['lip'][:3]]      # the rim's own corners too: it is widest at one
    D = rb_lean_disc(LD, radius, top_z, heights); n, u, w, base, disc, in_lid = (D[k] for k in ('n', 'u', 'w', 'base', 'disc', 'in_lid'))
    R, t = LD['r'], LD['thick']; W = LD['round']
    lid = rb_round_bar(K, 'rb_pgm_lid', base, n, R, t, metal, L_lid, W, between=True); hosts.append(lid.name)
    cream = rb_flat('cream_print'); top = base + n * t; inner, outer = LD['rim']
    put = lambda x, y: top + (u * x + w * y) * R + n * 0.0014
    for k in range(2):                                      # in two halves, because a print cannot have a hole
        half = [math.pi * (k + j / 72) for j in range(73)]
        rb_print(K, 'rb_pgm_lid_rim_%d' % k, [(outer * math.cos(v), outer * math.sin(v)) for v in half] + [(inner * math.cos(v), inner * math.sin(v)) for v in half[::-1]], put, cream, L_lid, max_edge=0.2)
    # The bar: slid back along its length (toward its near end) until it is just clear of the lid.
    I = B['size']; x, y = B['at']; (fw, fl), (tw, tl), h = I['foot'], I['top'], I['high']
    span = lambda z: ((fw + (tw - fw) * z / h) / 2, (fl + (tl - fl) * z / h) / 2)
    box = [Vector((x + sx * span(z)[0] * i / 4, y + sy * span(z)[1] * j / 8, z)) for z in (0.0, h / 2, h) for sx in (-1, 1) for sy in (-1, 1) for i in range(5) for j in range(9)]
    lid_pts = [base + d + n * s for d, s in disc]

    def hits(d):
        for p in box:
            if in_lid(p - Vector((0.0, d, 0.0)) - base):
                return True
        for p in lid_pts:
            if 0.0 <= p.z <= h:
                hw, hl = span(p.z)
                if abs(p.x - x) <= hw + 0.01 and abs(p.y - (y - d)) <= hl + 0.01:
                    return True
        return False
    lo, hi = 0.0, 3.0
    if hits(0.0):
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if hits(m) else (lo, m)
        hi += 0.008; y -= hi                                # a hair clear
    else:
        hi = 0.0
    bar = rb_ingot(K, 'rb_pgm_bar', (x, y, 0.0), metal, L_bar, I, rb_slab_shine(I, near=0.050, right=0.030, left=0.026, end_left=0.030, end_right=0.026), B['dots'], side_light=0.42)
    hosts.append(bar.name)
    return {'hosts': hosts, 'labels': {'crucible': L_cup, 'lid': L_lid, 'bar': L_bar}, 'P': dict(P, lid_at=[round(v, 4) for v in base], bar_back=round(hi, 4))}


# ------------------------------------------------------------------ Lithium
# Three short, fat billets after the owner's approved mockup (from their photo): a big one lying on its
# side with its cut end toward us on the left, a tall one standing at the back right, and a small one
# lying in front between them. Lithium goods are pink in the game (owner), so the metal is pink.
RB_LITHIUM = {
    'up':    {'r': 0.52, 'long': 1.35},                  # the upright one, at the middle
    'big':   {'r': 0.50, 'long': 1.10, 'way': (-1.0, 0.75)},      # a lying one: where it goes from the upright one's middle (right, toward us), before it is slid in
    'small': {'r': 0.35, 'long': 0.62, 'way': (-0.30, 1.0)},
    'turn': 30.0,                                       # the lying ones' cut ends face us, turned this far to our left
    'round': {'round': 0.040, 'strips': (40.0, 92.0), 'dots': 76.0, 'end_lit': (232, 202, 206), 'end_dim': (206, 176, 184)},
    'streak': (-18.0, 9.0, (0.03, 0.97)),               # each one's cream streak: degrees from the line facing the light, how wide, from and to along it
    # Soft metal pressed into a mould, after the mockup but all straight lines (owner): lightning-like zigzag bolts
    # and slanting wedges along each billet, darker ones (tone 1, the middle) on its lit side, lighter ones (tone
    # 2) on its middle side, and cream ones (3). Places are (along it from its back end or foot, degrees from the
    # line facing the light, toward us plus; we face the upright at 51 and the lying ones at 66).
    #   bolt:  tone, start, end, its sharp turns, how far each turn steps aside (degrees), its width (degrees), cream core (0/1)
    #   wedge: tone, its broad end's middle, its point, its broad end's width (degrees)
    'marks': {'big':   (('bolt', 1, (0.04, 2.0), (0.96, 18.0), 3, 4.8, 13.0, 0), ('wedge', 1, (1.0, -16.0), (0.42, -4.0), 14.0),
                        ('bolt', 2, (0.00, 48.0), (0.90, 66.0), 3, 4.2, 17.0, 1), ('bolt', 2, (0.24, 80.0), (1.00, 72.0), 2, 3.0, 10.0, 0),
                        ('wedge', 3, (0.98, 30.0), (0.46, 38.0), 7.0)),
              'up':    (('bolt', 1, (0.04, -6.0), (0.96, 8.0), 3, 4.8, 13.0, 0), ('wedge', 1, (1.0, 22.0), (0.48, 30.0), 12.0),
                        ('bolt', 2, (0.00, 52.0), (0.86, 62.0), 3, 4.2, 16.0, 1), ('bolt', 2, (0.30, 80.0), (1.00, 74.0), 2, 3.0, 10.0, 0),
                        ('bolt', 3, (0.10, -26.0), (0.94, -18.0), 3, 3.0, 6.0, 0)),
              'small': (('bolt', 1, (0.08, 8.0), (0.92, 20.0), 2, 4.2, 12.0, 0), ('bolt', 2, (0.04, 50.0), (0.96, 64.0), 2, 3.6, 16.0, 1))},
    'core': 0.36,                                       # a bolt's cream core: its width as a share of the bolt's
    # Faint, wide diagonal bands across the cut ends and the upright's top, a little lighter than the end:
    # (where each starts and ends across it, as shares of its radius), the direction across (degrees), and the colour.
    'bands': {'at': ((-0.56, -0.24), (0.14, 0.42)), 'turn': 35.0, 'rgb': (238, 211, 214)},
}


def rb_round_points(base, axis, R, long, n=48, m=9):
    """Points on a round bar's surface (with its ends), for contact tests."""
    a = Vector(axis).normalized(); x = (a.cross(Vector((0.0, 0.0, 1.0))) if abs(a.z) < 0.9 else a.cross(Vector((1.0, 0.0, 0.0)))).normalized(); y = a.cross(x)
    ring = lambda s, r: [base + a * s + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    pts = [p for j in range(m + 1) for p in ring(long * j / m, R)]
    return pts + [p for s in (0.0, long) for f in (0.33, 0.66) for p in ring(s, R * f)]


def rb_in_round(p, base, axis, R, long, q):
    """Whether p is inside a round bar whose edges are rounded by q."""
    a = Vector(axis).normalized(); v = p - base; s = v.dot(a); r = (v - a * s).length
    if not 0.0 <= s <= long:
        return False
    end = min(s, long - s); return r <= (R if end >= q else R - q + math.sqrt(max(0.0, q * q - (q - end) ** 2)))


def rb_lithium(K, metal, P=RB_LITHIUM):
    L = {'up': 1, 'big': 2, 'small': 3}; Z = Vector((0.0, 0.0, 1.0)); W = dict(P['round'], streak=P['streak']); q = W['round']; hosts = []
    flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right'])
    t = math.radians(P['turn']); a = (T * math.cos(t) - Rh * math.sin(t)).normalized()      # a lying one's axis, toward its cut end
    placed = [(Vector((0.0, 0.0, 0.0)), Z, P['up']['r'], P['up']['long'])]
    for key in ('big', 'small'):
        B = P[key]; R, long = B['r'], B['long']; way = (Rh * B['way'][0] + T * B['way'][1]).normalized()
        at = lambda m: way * m + Z * (R + 0.0005) - a * (long / 2)      # its back end's middle, with its middle m out along `way`
        hits = lambda m: any(rb_in_round(p, b, x, r, l, q) for p in rb_round_points(at(m), a, R, long) for b, x, r, l in placed) or \
            any(rb_in_round(p, at(m), a, R, long, q) for b, x, r, l in placed for p in rb_round_points(b, x, r, l))
        lo, hi = 0.0, 4.0
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if hits(m) else (lo, m)
        placed.append((at(hi + 0.003), a, R, long))
    facing = {}
    light = Vector(SUN_DIR).normalized(); cream, band = rb_flat('cream_print'), rb_rgb(P['bands']['rgb'])
    for key, (base, axis, R, long) in zip(('up', 'big', 'small'), placed):
        host = rb_round_bar(K, 'rb_li_' + key, base, axis, R, long, metal, L[key], W, between=True); hosts.append(host.name)
        # The creases, on the same lines round it as rb_round_bar's strips.
        bright = (light - axis * light.dot(axis)).normalized(); side = axis.cross(bright); side = side if side.dot(RB_VIEW['back']) > 0 else -side
        toward = (RB_VIEW['back'] - axis * RB_VIEW['back'].dot(axis)).normalized(); facing[key] = round(math.degrees(math.atan2(toward.dot(side), toward.dot(bright))), 1)      # where it faces us, in the streaks' degrees
        put = lambda lift, base=base, axis=axis, R=R, bright=bright, side=side: (lambda x, y: base + axis * x + (bright * math.cos(y) + side * math.sin(y)) * (R + lift))
        q2 = q * 1.2; along = lambda f: q2 + (long - 2 * q2) * f; deg = math.radians
        for k, mk in enumerate(P['marks'][key]):
            kind, tone = mk[0], mk[1]; mat = cream if tone == 3 else rb_tone(metal, tone)
            if kind == 'wedge':
                (fa, aa), (fb, ab), wide = mk[2], mk[3], mk[4]
                outline = [(along(fa), deg(aa - wide / 2)), (along(fb), deg(ab)), (along(fa), deg(aa + wide / 2))]
                rb_print(K, 'rb_li_%s_wedge_%d' % (key, k), outline, put(0.0012 if tone < 3 else 0.0018), mat, L[key], max_edge=0.03)
                continue
            (fa, aa), (fb, ab), turns, step, wide, cored = mk[2:]
            # Its middle line: straight runs between sharp turns, each turn stepping aside the other way.
            mid = [(fa + (fb - fa) * i / (turns + 1), aa + (ab - aa) * i / (turns + 1) + (step if i % 2 else -step) * (0 < i < turns + 1)) for i in range(turns + 2)]

            def bolt(scale):                               # full width at its turns, pointed at both ends
                w = [0.0] + [wide * scale / 2] * turns + [0.0]
                return [(along(f), deg(a - h)) for (f, a), h in zip(mid, w)] + [(along(f), deg(a + h)) for (f, a), h in list(zip(mid, w))[-2:0:-1]]
            rb_print(K, 'rb_li_%s_bolt_%d' % (key, k), bolt(1.0), put(0.0012 if tone < 3 else 0.0018), mat, L[key], max_edge=0.03)
            if cored:
                rb_print(K, 'rb_li_%s_core_%d' % (key, k), bolt(P['core']), put(0.0018), cream, L[key], max_edge=0.03)
        # The faint bands on the end we can see.
        far = axis.dot(RB_VIEW['back']) > 0; c = base + axis * (long + 0.0012 if far else -0.0012); x = (RB_VIEW['right'] - axis * RB_VIEW['right'].dot(axis)).normalized(); y = axis.cross(x)
        b = math.radians(P['bands']['turn']); bx, by = x * math.cos(b) + y * math.sin(b), -x * math.sin(b) + y * math.cos(b); rr = R - q
        for k, (d0, d1) in enumerate(P['bands']['at']):
            p0, p1 = math.acos(max(-1.0, min(1.0, d1))), math.acos(max(-1.0, min(1.0, d0))); arc = lambda a, z: [a + (z - a) * i / 24 for i in range(25)]
            ring = [(math.cos(v), math.sin(v)) for v in arc(p0, p1)] + [(math.cos(v), -math.sin(v)) for v in arc(p1, p0)]
            rb_print(K, 'rb_li_%s_band_%d' % (key, k), ring, lambda u, v, c=c, bx=bx, by=by, rr=rr: c + (bx * u + by * v) * rr, band, L[key], max_edge=0.06)
    return {'hosts': hosts, 'labels': L, 'P': dict(P, facing=facing, at={k: [round(v, 4) for v in b] for k, (b, x, r, l) in zip(('up', 'big', 'small'), placed)})}
