# Round pieces (Molybdenum's bars and Nickel's rounds), and a block with capacitors on it (Tantalum).


def rb_round_bar(K, name, base, axis, R, long, metal, label, W, between=False):
    """A round bar from `base`, the middle of one end. Its lit, middle and shaded strips run along it, on
    each side of the line that faces the light. W = its edges' radius, where its strips change (degrees
    from that line), its highlight, and the tones of an end that faces the light and of one that does not.
    Without W['streak'] it has no highlights, and its builder adds them. `between` = its straight part runs
    only between its rounded edges. Without it a thin piece folds back on itself near its ends; Nickel and
    Molybdenum were approved that way, so they keep it."""
    light = Vector(SUN_DIR).normalized(); bright = (light - axis * light.dot(axis)).normalized(); side = axis.cross(bright)
    side = side if side.dot(RB_VIEW['back']) > 0 else -side; n, q = 144, W['round']
    on = lambda s, deg, rr: base + axis * s + (bright * math.cos(math.radians(deg)) + side * math.sin(math.radians(deg))) * rr
    turn = [math.pi / 2 * k / 6 for k in range(7)]
    loops = [(q - q * math.cos(a), R - q + q * math.sin(a)) for a in turn] + [((q + (long - 2 * q) * k / 16) if between else long * k / 16, R) for k in range(1, 16)] + [(long - q + q * math.sin(a), R - q + q * math.cos(a)) for a in turn]; m = len(loops)
    vs = [tuple(on(s, 360 * k / n, rr)) for s, rr in loops for k in range(n)]
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(m - 1) for k in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
    host = mesh(K, name, vs, fs, rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:                     # it sometimes turns them all inward, and then an end takes the other end's tone
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free(); host['part_label'] = label; noink(host); t0, t1 = W['strips']

    def where(p):
        off = p - base; return off.dot(axis), abs(math.degrees(math.atan2(off.dot(side), off.dot(bright))))
    ends = [rb_rgb(W['end_lit'] if (axis * way).dot(light) > 0.08 else W['end_dim']) for way in (-1, 1)]
    rb_by_face(host, tuple(rb_tone(metal, k) for k in range(3)) + tuple(ends), lambda f: 3 if f.normal.dot(axis) < -0.7 else 4 if f.normal.dot(axis) > 0.7 else 2 if where(f.center)[1] < t0 else 1 if where(f.center)[1] < t1 else 0)
    rb_shaded(host, lambda p: 1.0 if not q * 0.5 < where(p)[0] < long - q * 0.5 else 0.88 - 0.42 * max(0.0, min(1.0, (where(p)[1] - W['dots']) / 50.0)))
    if 'streak' not in W:
        return host
    cream = rb_flat('cream_print'); a0, wide, (f0, f1) = W['streak']; steps = 60; half = lambda k: wide / 2 * math.sin(math.pi * k / steps) ** 0.6
    ring = [(long * (f0 + (f1 - f0) * k / steps), a0 - half(k)) for k in range(steps + 1)] + [(long * (f0 + (f1 - f0) * k / steps), a0 + half(k)) for k in range(steps - 1, 0, -1)]
    rb_print(K, name + '_streak', [(s, t * 0.01) for s, t in ring], lambda s, t: on(s, t * 100, R + 0.0016), cream, label, max_edge=0.03)
    # A bright crescent on the end we can see, along its edge nearest the light.
    s = -0.0015 if axis.dot(RB_VIEW['back']) < 0 else long + 0.0015; arc = [-75 + 150 * k / 40 for k in range(41)]; thin = lambda k: 0.13 * R * math.sin(math.pi * k / 40) ** 0.7; edge = R - q * 0.8
    crescent = [(a, edge) for a in arc] + [(arc[k], edge - thin(k)) for k in range(39, 0, -1)]
    rb_print(K, name + '_rim', [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in crescent], lambda x, y: base + axis * s + bright * x + side * y, cream, label, max_edge=0.06)
    return host


# ------------------------------------------------------------------ Molybdenum
# Two bars on the ground, from top left to bottom right, and a third that leans on both (owner). A
# straight bar can only lean on two others if they differ in thickness, so the back one is thicker.
RB_MOLYBDENUM = {
    'heading': -44.0, 'long': 3.10,             # the two lower bars: degrees round from X, and how long
    'r': (0.36, 0.56, 0.41), 'stagger': (0.22, -0.16),      # the front, back and leaning bars' radii; how far along each lower bar is moved
    'skew': -10.0, 'over': 0.62,                # how far the third is turned from square across them, and how far it reaches past the back one
    'bar': {'round': 0.030, 'strips': (34.0, 82.0), 'dots': 74.0, 'streak': (4.0, 7.0, (0.07, 0.90)), 'end_lit': (197, 196, 195), 'end_dim': (150, 152, 158)},
}


def rb_molybdenum(K, metal, P=RB_MOLYBDENUM):
    L = {'front': 1, 'back': 2, 'top': 3}; r1, r2, r3 = P['r']; h = math.radians(P['heading']); Z = Vector((0.0, 0.0, 1.0)); W = P['bar']
    down = Vector((math.cos(h), math.sin(h), 0.0)); away = Vector((-math.sin(h), math.cos(h), 0.0)); long = P['long']; apart = 2 * math.sqrt(r1 * r2); hosts = []
    for name, at, r, move in (('front', 0.0, r1, P['stagger'][0]), ('back', apart, r2, P['stagger'][1])):
        hosts.append(rb_round_bar(K, 'rb_mo_' + name, away * at + Z * r + down * (move - long / 2), down, r, long, metal, L[name], W))
    # The plane that touches both bars from above, tilted by `tilt`. The third bar lies on it.
    tilt = 2 * math.atan((r2 - r1) / apart); n = Z * math.cos(tilt) - away * math.sin(tilt); skew = math.radians(P['skew'])
    axis = (away * math.cos(tilt) + Z * math.sin(tilt)) * math.cos(skew) + down * math.sin(skew)
    over = away * (apart / 2) + Z * ((r1 * math.cos(tilt) + r1 + r3 + math.sin(tilt) * apart / 2) / math.cos(tilt))      # a point on its middle line, between the two bars
    reach = (apart / 2 + P['over']) / axis.dot(away)
    edge = W['round']; low = (r3 - edge) * math.sqrt(1 - axis.z ** 2) + edge - edge * axis.z; back_by = (over.z - low) / axis.z      # down to the ground at its lower end
    top = rb_round_bar(K, 'rb_mo_top', over - axis * back_by, axis, r3, back_by + reach, metal, L['top'], W); hosts.append(top)
    return {'hosts': [o.name for o in hosts], 'labels': L, 'P': dict(P, tilt=round(math.degrees(tilt), 2))}


# ------------------------------------------------------------------ Nickel
# Four electrolytic rounds, each 1 wide. To fill the frame, two are stacked at the back, and one leans from
# the front round up onto the stack, like the tilted one in the 2D icon. All four are the same size.
RB_NICKEL = {
    'r': 0.5, 'thick': 0.25, 'heading': 60.5,   # how far round from X the stack is from the front round
    'low': -0.10,                               # where the leaning round's lower edge rests, from the middle of the front one toward the stack
    'round': {'round': 0.050, 'strips': (34.0, 94.0), 'dots': 64.0, 'end_lit': (167, 157, 148), 'end_dim': (110, 107, 107)},
    'rim': (0.865, 0.925),                      # a cream ring near the edge of each top, as shares of its radius
    'shine': ((-0.805, 0.02), (-0.56, 0.20), (-0.34, 0.25), (-0.10, 0.21), (0.10, 0.36), (0.30, 0.47), (0.50, 0.46), (0.655, 0.47)),      # the wavy lower edge of the light on a top, after the 2D icon
}


def rb_nickel(K, metal, P=RB_NICKEL):
    L = {'front': 1, 'stack_low': 2, 'stack_high': 3, 'leaning': 4}; R, t, W = P['r'], P['thick'], P['round']; q = W['round']; hosts = []; Z = Vector((0.0, 0.0, 1.0)); cream = rb_flat('cream_print')
    h = math.radians(P['heading']); way = Vector((math.cos(h), math.sin(h), 0.0))
    # The leaning round, in the upright plane through the other rounds' middles. The middle of its lower
    # rounded edge is at (u, t + q), and its flat underside has to touch the stack's rounded top edge.
    u = P['low'] + q; gap = lambda a: math.sin(a) * (R + q - u) - math.cos(a) * (t - 2 * q) - 2 * q; lo, hi = 0.0, 1.2
    for _ in range(60):
        a = (lo + hi) / 2; lo, hi = (a, hi) if gap(a) < 0 else (lo, a)
    tilt = (lo + hi) / 2; axis = Z * math.cos(tilt) - way * math.sin(tilt); up = way * math.cos(tilt) + Z * math.sin(tilt)
    lean = way * u + Z * (t + q + 0.0008) + up * (R - q) - axis * (q - 0.002)      # a hair clear of both
    for name, base, n in (('front', Vector((0.0, 0.0, 0.0)), Z), ('stack_low', way * 2 * R, Z), ('stack_high', way * 2 * R + Z * t, Z), ('leaning', lean, axis)):
        host = rb_round_bar(K, 'rb_ni_' + name, base, n, R, t, metal, L[name], W); hosts.append(host.name)
        # On its top: a wavy light from the upper left, then a cream ring just outside it.
        a = (RB_VIEW['right'] - n * RB_VIEW['right'].dot(n)).normalized(); b = n.cross(a); top = base + n * t
        put = lambda lift: (lambda x, y, lift=lift, top=top, a=a, b=b, n=n: top + (a * x + b * y) * R + n * lift)
        inner, outer = P['rim']; r_in = inner - 0.035; bend = [Vector(v) for v in P['shine']]
        bend[0], bend[-1] = (v.normalized() * r_in for v in (bend[0], bend[-1])); wave = [tuple(v) for v in rb_smooth(bend, 10)]      # its ends meet the ring
        ends = [math.atan2(v[1], v[0]) for v in (wave[-1], wave[0])]; arc = [(r_in * math.cos(v), r_in * math.sin(v)) for v in (ends[0] + (ends[1] - ends[0]) * k / 60 for k in range(61))]
        rb_print(K, 'rb_ni_shine_' + name, wave + arc[1:-1], put(0.0012), cream, L[name], max_edge=0.2)
        for k in range(2):                                  # in two halves, because a print cannot have a hole
            half = [math.pi * (k + j / 72) for j in range(73)]
            rb_print(K, 'rb_ni_rim_%s_%d' % (name, k), [(outer * math.cos(v), outer * math.sin(v)) for v in half] + [(inner * math.cos(v), inner * math.sin(v)) for v in half[::-1]], put(0.0014), cream, L[name], max_edge=0.2)
    return {'hosts': hosts, 'labels': L, 'P': dict(P, tilt=round(math.degrees(tilt), 2))}


# ------------------------------------------------------------------ Tantalum
# A sintered block with two tantalum capacitors on it (owner, to try). The block was worked back from
# its 2D draft's corners: it is 1 wide, and the draft is seen from 34 degrees round and 15 up. The view
# here is 27 up, so that its top shows. Each capacitor rests on its body and on the tips of its legs.
RB_TANTALUM = {
    'block': {'foot': (1.0, 2.37), 'top': (1.0, 2.37), 'high': 0.68, 'round': 0.055, 'cap': 0.022},
    'dots': {'end': ((0.30, 0.994), (0.994, 0.12), (0.994, 0.994)), 'side': ((0.08, 0.994), (0.994, 0.10), (0.994, 0.994))},
    'body': ((0.0, 0.130), (0.05, 0.172), (0.13, 0.226), (0.24, 0.278), (0.36, 0.295), (0.47, 0.258), (0.55, 0.162), (0.59, 0.0)), 'flat': 0.84,      # (along, radius) from its legs; its thickness as a share of its width
    'legs': {'r': 0.027, 'in': 0.092, 'out': 0.112, 'long': 0.44},
    'at': ((0.20, -0.43, 50.0), (-0.10, 0.82, 108.0)),      # where each body's middle is on the top, and which way its round end points (degrees)
}


def rb_capacitor(K, name, spot, heading, top, gold, wire, labels, P):
    G = P['legs']; way = Vector((math.cos(math.radians(heading)), math.sin(math.radians(heading)), 0.0)); Z = Vector((0.0, 0.0, 1.0)); level = Z.cross(way); n, mid = 96, 0.36
    curve = [(0.0, 0.0)] + [tuple(q) for q in rb_smooth(P['body'], 8)]; curve[-1] = (P['body'][-1][0], 0.0)
    paths = [[(0.05, s * G['in']), (-0.06, s * G['in']), (-G['long'], s * G['out'])] for s in (-1, 1)]

    def frame(pitch):                                       # its legs slope down as it turns by `pitch`
        fwd = way * math.cos(pitch) + Z * math.sin(pitch); up = way * -math.sin(pitch) + Z * math.cos(pitch)
        return lambda s, side, high: fwd * (s - mid) + level * side + up * high
    rings = [(s, r) for s, r in curve[1:-1]]
    low = lambda f: (min(f(s, 0.0, -r * P['flat']).z for s, r in rings), f(-G['long'], 0.0, -G['r']).z)
    lo, hi = 0.0, 0.8
    for _ in range(40):                                     # until its body and its legs' tips are equally low
        m = (lo + hi) / 2; belly, tip = low(frame(m))
        lo, hi = (m, hi) if tip > belly else (lo, m)
    put = frame(lo); base = Vector((spot[0], spot[1], top - min(low(put)) + 0.001)); on = lambda s, side, high: base + put(s, side, high)
    vs = [tuple(on(s, r * math.cos(2 * math.pi * k / n), r * P['flat'] * math.sin(2 * math.pi * k / n))) for s, r in rings for k in range(n)] + [tuple(on(0.0, 0.0, 0.0)), tuple(on(curve[-1][0], 0.0, 0.0))]; m = len(rings)
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(m - 1) for k in range(n)] + [(m * n, (k + 1) % n, k) for k in range(n)] + [(m * n + 1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n) for k in range(n)]
    body = mesh(K, name, vs, fs, rb_toon(gold, lights=(), tones=3), True)
    bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(body.data); bm.free()
    body['part_label'] = labels[0]; noink(pw_clean_water(pw_smooth(body, 60)))
    legs = []
    for k, path in enumerate(paths):
        leg = noink(K.sweep('%s_leg_%d' % (name, k), [tuple(on(s, side, 0.0)) for s, side in path], G['r'], rb_tone(wire, 2), seg=20)); pw_clean_water(leg); leg['part_label'] = labels[1]; legs.append(leg)
    # A highlight where the light glances off it toward us.
    glance = (Vector(SUN_DIR).normalized() + RB_VIEW['back'] * 0.35).normalized(); mark = rb_drape(body); spot_ = on(mid, 0.0, 0.0) + glance * 0.26
    across = (RB_VIEW['right'] * 0.5 + RB_VIEW['up']).normalized(); a = (across - glance * across.dot(glance)).normalized(); b = glance.cross(a)
    rb_print(K, name + '_glint', [(0.100 * math.cos(2 * math.pi * k / 40), 0.046 * math.sin(2 * math.pi * k / 40)) for k in range(40)], lambda x, y: mark.onto(spot_ + a * x + b * y, 0.003), rb_flat('cream_print'), labels[0], max_edge=0.02)
    return body


def rb_tantalum(K, metal, P=RB_TANTALUM):
    L = {'block': 1, 'capacitor_1': 2, 'legs_1': 3, 'capacitor_2': 4, 'legs_2': 5}; I = P['block']
    block = rb_ingot(K, 'rb_ta_block', (0.0, 0.0, 0.0), metal, L['block'], I, rb_slab_shine(I, near=0.060, right=0.034, left=0.026, end_left=0.030, end_right=0.030), P['dots'], side_light=0.45)
    hosts = [block.name]
    for k, (x, y, heading) in enumerate(P['at']):
        hosts.append(rb_capacitor(K, 'rb_ta_capacitor_%d' % k, (x, y), heading, I['high'], 'resin_gold', 'alloy_silver', (2 * k + 2, 2 * k + 3), P).name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Cobalt
# Three thin cathode plates, all the same size (owner), each with one corner cut off, stacked so each steps
# back and to the left of the one below, after the 2D icon. Each upper plate overhangs the one below only a
# little, with its middle well over it. Flat tones as in the 2D icon: blue-grey tops, deep navy sides, and a
# cream line along the front and left edges of each top.
RB_COBALT = {
    'size': (1.0, 1.50),                                # every plate's width and depth
    'plates': (((0.46, -0.40), 'front_right'), ((0.23, -0.20), None), ((0.0, 0.0), 'back_right')),      # bottom to top: how far right and back from the top one, and which corner is cut off
    'thick': 0.10, 'cut': 0.22, 'round': 0.012,        # each plate's thickness, how far its cut corner goes back along each edge, its edges' radius
    'turn': 62.0,                                       # its depth runs this far round from our right toward the back
    'cream': 0.034,                                     # the cream line's width on the top
    'dots': (0.50, 0.45),                               # the dots on each top start this far from its front-left corner toward its back-right one, and take this share to grow full
}


def rb_cobalt(K, metal, P=RB_COBALT):
    L = {'bottom': 1, 'middle': 2, 'top': 3}; hosts = []; Z = Vector((0.0, 0.0, 1.0)); cream = rb_flat('cream_print')
    flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right'])
    a = math.radians(P['turn']); dy = (Rh * math.cos(a) - T * math.sin(a)).normalized(); dx = (dy.cross(Z)).normalized()      # back (T points toward us), and across to the right
    dx = dx if dx.dot(Rh) > 0 else -dx; t, c, q = P['thick'], P['cut'], P['round']; W, D = P['size']
    for k, (key, ((ox, oy), corner)) in enumerate(zip(('bottom', 'middle', 'top'), P['plates'])):
        x0, x1, y0, y1 = ox, ox + W, oy, oy + D
        pts = {'front_left': (x0, y0), 'front_right': (x1, y0), 'back_right': (x1, y1), 'back_left': (x0, y1)}; outline = []
        for name in ('front_left', 'front_right', 'back_right', 'back_left'):
            x, y = pts[name]
            if name == corner:                              # cut off along both its edges
                sx, sy = (-1 if x == x1 else 1), (1 if y == y0 else -1); outline += [(x + sx * c, y), (x, y + sy * c)] if name == 'front_right' else [(x, y + sy * c), (x + sx * c, y)]
            else:
                outline.append((x, y))
        z0 = k * (t + 0.001); put = lambda u, v, w, z0=z0: dx * u + dy * v + Z * (z0 + w)      # a hair clear of the one below
        host = rb_prism(K, 'rb_cob_' + key, outline, put, 0.0, t, rb_tone(metal, 1), L[key])
        bm = bmesh.new(); bm.from_mesh(host.data)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=q, segments=3, profile=0.5, affect='EDGES', clamp_overlap=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(host.data); bm.free(); noink(host)
        rb_by_face(host, (rb_tone(metal, 0), rb_tone(metal, 2)), lambda f: 1 if f.normal.z > 0.7 else 0)
        # Dots on the top toward its back-right corner.
        far = dx * W + dy * D; start, grow = P['dots']; o = dx * x0 + dy * y0
        rb_shaded(host, lambda p, o=o, far=far: 1.0 if p.z < z0 + t - 0.002 else 0.88 - 0.42 * max(0.0, min(1.0, ((p - o).dot(far) / far.length_squared - start) / grow)))
        hosts.append(host.name)
        # The cream line, just inside its top's front and left edges.
        n = len(outline); top = z0 + t + 0.0014; e = P['cream']
        for i in range(n):
            (ua, va), (ub, vb) = outline[i], outline[(i + 1) % n]; edge = dx * (ub - ua) + dy * (vb - va); out = edge.cross(Z).normalized()
            if out.dot(dx * (sum(u for u, v in outline) / n - ua) + dy * (sum(v for u, v in outline) / n - va)) > 0:
                out = -out
            if out.dot(-dy) > 0.5 or out.dot(-dx) > 0.5:      # its front and left edges, as in the 2D icon
                inward = -out; A = dx * ua + dy * va + inward * q; B = dx * ub + dy * vb + inward * q
                strip = [A, B, B + inward * e, A + inward * e]
                rb_print(K, 'rb_cob_%s_cream_%d' % (key, i), [(p.x, p.y) for p in strip], lambda x, y, top=top: Vector((x, y, top)), cream, L[key], max_edge=0.05)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Magnesium
# A long, slim ingot with wavy grain lines on its top, and clippings in front of it, after the 2D icon. The
# clippings are bigger and a little curlier than its flat ones, so they read as metal and not as scraps of
# paper (my suggestion). The bar is the shared sloped ingot; its length runs along Y.
RB_MAGNESIUM = {
    'bar': {'foot': (1.0, 4.40), 'top': (0.78, 4.20), 'high': 0.50, 'round': 0.050, 'cap': 0.016},
    'dots': {'end': ((0.40, 0.994), (0.994, 0.20), (0.994, 0.994)), 'side': ((0.30, 0.994), (0.994, 0.10), (0.994, 0.994))},
    # Two wavy grain lines on its top: (across, from and to along it, how far they wave, how many waves, how wide) as shares of the top.
    'grain': ((0.38, (0.18, 0.88), 0.045, 2.5, 0.030), (0.60, (0.30, 0.95), 0.035, 3.0, 0.024)),
    # The clippings, as in the 2D icon (they replaced a ribbon coil, after a photo, so they are not coils): short
    # bent pieces of strip and one rolled into a tube, bigger and a little curlier than its flat ones. Each:
    # where it lies from the bar's middle (out from its visible long side, along the bar), which way its axis
    # points (degrees round from the way toward us), its radius, its width along the axis, how far it bends
    # (degrees), and how much wider its curve gets as it bends.
    'curls': ((0.92, -1.45, 80.0, 0.20, 0.46, 320.0, 0.10), (1.38, -1.02, 10.0, 0.36, 0.48, 110.0, 0.0),
              (1.48, -1.62, -50.0, 0.34, 0.44, 120.0, 0.0), (0.95, -0.72, 60.0, 0.40, 0.40, 95.0, 0.0)),
    'thick': 0.040,                                     # the turnings' thickness
}


def rb_curl(K, name, at, heading, R, wide, sweep, grow, t, metal, label, pitch=0.0, lying=False):
    """A turning: a strip wound round a level axis through `at` (its foot on the ground), pointing `heading`
    degrees round from X, from radius R outward by `grow` of R as it winds `sweep` degrees, moving `pitch` along
    its axis for each whole turn, so that it is a corkscrew. `lying` = it bends evenly about its lowest point,
    so a short piece lies flat on the ground. Its tones go by which way each face looks."""
    h = math.radians(heading); ax = Vector((math.cos(h), math.sin(h), 0.0)); up = Vector((0.0, 0.0, 1.0)); side = ax.cross(up)
    steps = 96; ring = []
    for i in range(steps + 1):
        a = math.radians(-90.0 - (sweep / 2 if lying else 0.0) + sweep * i / steps); r = R * (1 + grow * i / steps); d = up * math.sin(a) + side * math.cos(a); m = ax * pitch * sweep * i / steps / 360.0
        ring.append([m + d * (r - t / 2) - ax * wide / 2, m + d * (r + t / 2) - ax * wide / 2, m + d * (r + t / 2) + ax * wide / 2, m + d * (r - t / 2) + ax * wide / 2])
    low = min(p.z for rr in ring for p in rr); o = Vector(at) - up * low + up * 0.0005
    vs = [tuple(o + p) for rr in ring for p in rr]
    fs = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * (i + 1) + (k + 1) % 4, 4 * (i + 1) + k) for i in range(steps) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * steps + k for k in range(4))]
    host = mesh(K, name, vs, fs, rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free(); host['part_label'] = label; noink(host)
    light = Vector(SUN_DIR).normalized()
    rb_by_face(host, tuple(rb_tone(metal, k) for k in range(3)), lambda f: 2 if f.normal.dot(light) > 0.45 else 1 if f.normal.dot(light) > -0.05 else 0)
    return host


def rb_mg_tree(ob):
    """A BVH tree of an object's mesh in world space, a hair larger, for overlap tests."""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * 0.002
    tree = BVHTree.FromBMesh(bm); bm.free()
    return tree


def rb_magnesium(K, metal, P=RB_MAGNESIUM):
    L = {'bar': 1}; I = P['bar']; cream = rb_flat('cream_print')
    grain = []
    for x, (f0, f1), amp, waves, w in P['grain']:
        n = 40; s = lambda i: f0 + (f1 - f0) * i / n; cx = lambda i: x + amp * math.sin(2 * math.pi * waves * i / n); half = lambda i: w / 2 * math.sin(math.pi * i / n) ** 0.6
        grain.append(('top', 1, tuple((cx(i) - half(i), s(i)) for i in range(n + 1)) + tuple((cx(i) + half(i), s(i)) for i in range(n - 1, 0, -1)), cream))
    bar = rb_ingot(K, 'rb_mg_bar', (0.0, 0.0, 0.0), metal, L['bar'], I, rb_slab_shine(I, near=0.050, right=0.030, left=0.026, end_left=0.030, end_right=0.026), P['dots'], side_light=0.30, extra=grain)
    hosts = [bar.name]
    X, Y = Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)); out = X if X.dot(RB_VIEW['back']) > 0 else -X      # its long side that we see
    placed = [(bar, rb_mg_tree(bar))]
    for k, (off, along, heading, R, wide, sweep, grow) in enumerate(P['curls']):
        at = out * off + Y * along; L['curl_%d' % k] = k + 2; T = Vector((RB_VIEW['back'].x, RB_VIEW['back'].y, 0.0)).normalized()
        h = math.degrees(math.atan2(T.y, T.x)) + heading      # its axis, round from the way toward us
        curl = rb_curl(K, 'rb_mg_curl_%d' % k, at, h, R, wide, sweep, grow, P['thick'], metal, k + 2, lying=True)
        mid = lambda ob: sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for _ in range(120):                                # slid away from whatever it cuts into, until it is clear of the pieces before it
            tree = rb_mg_tree(curl); hit = [o for o, t in placed if tree.overlap(t)]
            if not hit:
                break
            away = sum((mid(curl) - mid(o) for o in hit), Vector()); away = Vector((away.x, away.y, 0.0)).normalized()
            for v in curl.data.vertices:
                v.co += away * 0.01
        placed.append((curl, rb_mg_tree(curl))); hosts.append(curl.name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Ferromanganese
# Three rounded, slab-like lumps, two on the ground and one lying across both, after the 2D icon: dark grey
# with warm bronze where the light catches them. Each lump is a rounded box made a little uneven by a fixed
# pattern, so every build is the same; its facets take flat tones by which way they face the light.
RB_FERROMANGANESE = {
    # each: its middle (right, back from the middle of the group, before the top one is lowered), its long
    # way (degrees round from our right toward the back), its length, width and height, and its pattern's seed
    'lumps': (((-0.44, 0.24), 68.0, (1.55, 0.80, 0.52), 3), ((0.44, -0.24), 64.0, (1.50, 0.78, 0.50), 5), ((0.0, 0.0), 66.0, (1.95, 0.94, 0.60), 7)),
    'round': (0.62, 0.62),                              # how square it is round its long way and from top to bottom (1 is an egg, smaller is boxier)
    'uneven': 0.05,                                     # how far its surface wanders, as a share of its size
    'grid': (72, 30),                                   # facets round it and from top to bottom: fine enough for its ridges
    # Crooked ridges along each top (owner: undulations with kinks that catch the light): across from its middle,
    # how high (share of its height) and how wide (share of its half width); the kinks along it and how far each wanders.
    'ridges': ((0.05, 0.36, 0.30), (-0.55, 0.26, 0.24), (0.60, 0.24, 0.22)), 'kinks': 5, 'wander': 0.22,
    'tones': (0.45, 0.05, 0.955),                       # how far below a flat top's light a face turns dark, how far either side of it a slope turns darker or lit, and the light where bronze starts
    'bronze': (209, 181, 155),
}


def rb_lump(K, name, centre, heading, size, seed, metal, label, P):
    L_, W_, H_ = (s / 2 for s in size); e1, e2 = P['round']; n, m = P['grid']; amp = P['uneven']
    h = math.radians(heading); ax, ay = Vector((math.cos(h), math.sin(h), 0.0)), Vector((-math.sin(h), math.cos(h), 0.0)); Z = Vector((0.0, 0.0, 1.0))
    import random
    rng = random.Random(seed); waves = [(rng.uniform(1, 3), rng.uniform(1, 3), rng.uniform(0, 6.3), rng.uniform(0.4, 1.0)) for _ in range(4)]
    sp = lambda c, e: math.copysign(abs(c) ** e, c)
    bump = lambda u, v: 1 + amp * sum(w * math.sin(a * u + b * v + p) for a, b, p, w in waves) / 2.5
    # Crooked ridges along its top: each a raised crease whose middle line runs in straight steps with
    # sharp kinks across it, so its two slopes catch the light differently.
    ridges = []
    for off, high, wide in P['ridges']:
        knots = [(-1.0 + 2.0 * k / P['kinks'], off + rng.uniform(-P['wander'], P['wander'])) for k in range(P['kinks'] + 1)]
        ridges.append((knots, high, wide))

    def crease(x, y):                                     # x, y as shares of its half length and half width
        rise = 0.0
        for knots, high, wide in ridges:
            for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
                if x0 <= x <= x1:
                    c = y0 + (y1 - y0) * (x - x0) / (x1 - x0); rise += high * max(0.0, 1.0 - abs(y - c) / wide) * max(0.0, 1.0 - abs(x) ** 4)
                    break
        return rise
    vs = []
    for j in range(1, m):                                  # from the bottom pole to the top one
        v = -math.pi / 2 + math.pi * j / m
        for i in range(n):
            u = 2 * math.pi * i / n; k = bump(u, v)
            x, y, z = L_ * sp(math.cos(v), e1) * sp(math.cos(u), e2) * k, W_ * sp(math.cos(v), e1) * sp(math.sin(u), e2) * k, H_ * sp(math.sin(v), e1) * k
            if z > 0:
                z += H_ * crease(x / L_, y / W_) * (z / H_)
            vs.append(ax * x + ay * y + Z * z)
    ring_top = vs[(m - 2) * n:]; peak = sum(ring_top, Vector()) / n      # the top pole sits among the ring round it, ridges and all, not in a pit
    vs += [Z * -H_, peak + Z * 0.01 * H_]; bot, top = len(vs) - 2, len(vs) - 1
    fs = [((j * n + i), (j * n + (i + 1) % n), ((j + 1) * n + (i + 1) % n), ((j + 1) * n + i)) for j in range(m - 2) for i in range(n)]
    fs += [(bot, (i + 1) % n, i) for i in range(n)] + [(top, (m - 2) * n + i, (m - 2) * n + (i + 1) % n) for i in range(n)]
    low = min(p.z for p in vs); o = Vector(centre) - Z * low
    host = mesh(K, name, [tuple(o + p) for p in vs], fs, rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free(); host['part_label'] = label; noink(host)
    light = Vector(SUN_DIR).normalized(); t0, t1, t2 = P['tones']
    # Its tones go by the light on its surface, so the ridges' two slopes show as broken lines of light.
    value = host.data.attributes.new('rb_lit', 'FLOAT', 'POINT')      # its tones' edges are found for each pixel, so they follow the ridges' kinks cleanly
    for v in host.data.vertices:
        value.data[v.index].value = 0.5 + 0.5 * v.normal.dot(light)
    ramp = RB_PALETTE[metal]['ramp']; flat = light.z; mix = lambda a, b, f: tuple(x + (y - x) * f for x, y in zip(a, b))
    # A flat top takes a pale middle tone; a slope turned toward the light is lit and one turned away a step
    # darker, so its ridges show as broken lines of light (the steps sit either side of a flat top's light).
    steps = (flat - t0, flat - t1, flat + t1, t2)
    tones = rb_stepped(name + '_tones', 'rb_lit', [0.5 + 0.5 * t for t in steps], (ramp[0], ramp[1], mix(ramp[1], ramp[2], 0.55), ramp[2], P['bronze']))
    host.data.materials.clear(); host.data.materials.append(tones)
    normals = {tuple(round(c, 5) for c in v.co): v.normal.copy() for v in host.data.vertices}
    shade = lambda p: normals.get(tuple(round(c, 5) for c in p), Z).dot(light)
    rb_shaded(host, lambda p: 1.0 if shade(p) > flat - t1 else 0.88 - 0.42 * max(0.0, min(1.0, (flat - t1 - shade(p)) / 0.9)))
    return host


def rb_ferromanganese(K, metal, P=RB_FERROMANGANESE):
    L = {'left': 1, 'right': 2, 'top': 3}; hosts = []; Z = Vector((0.0, 0.0, 1.0))
    flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right']); back = -T      # T points toward us
    turn = lambda deg: math.degrees(math.atan2((Rh * math.cos(math.radians(deg)) + back * math.sin(math.radians(deg))).y, (Rh * math.cos(math.radians(deg)) + back * math.sin(math.radians(deg))).x))
    placed = []
    for key, ((x, y), deg, size, seed) in zip(('left', 'right', 'top'), P['lumps']):
        at = Rh * x + back * y
        lump = rb_lump(K, 'rb_fm_' + key, at, turn(deg), size, seed, metal, L[key], P)
        if key == 'top':                                    # lowered onto the other two
            lift = 1.2; move = lambda d: [setattr(v, 'co', v.co + Z * d) for v in lump.data.vertices]
            move(lift); lo, hi = 0.0, lift
            for _ in range(30):
                mid = (lo + hi) / 2; move(mid - lift); hit = any(rb_mg_tree(lump).overlap(t) for t in placed); move(lift - mid)
                lo, hi = (mid, hi) if hit else (lo, mid)
            move(hi + 0.002 - lift)
        placed.append(rb_mg_tree(lump)); hosts.append(lump.name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Ferrochrome
# Broken lumps of pale blue-grey ferrochrome, traced from the 2D icon with `rb_rock` (as Slag and Calcium
# Carbide), so every ledge and facet of the picture is kept: tools/goods_icons/trace_rock.py splits the icon
# into its rocks (by the ink between them) and each rock into flat tone regions (shade, middle, lit, bright),
# and the dark lines inside a rock. Each rock is then a closed solid that looks like the icon from its view.
RB_FERROCHROME_TRACE = (      # made by tools/goods_icons/trace_rock.py '[92,138,190]' <out> 11: each rock's outline, then its faces (tone, outline)
    {'outline': ((427, 75), (396, 83), (381, 94), (344, 104), (326, 122), (296, 131), (272, 152), (241, 164), (194, 214), (154, 236), (117, 281), (120, 296), (127, 303), (144, 302), (156, 312), (222, 341), (230, 340), (247, 331), (255, 321), (259, 325), (274, 331), (321, 350), (327, 356), (332, 373), (344, 385), (408, 426), (413, 425), (440, 407), (447, 360), (432, 339), (430, 331), (432, 309), (426, 299), (420, 276), (450, 224), (442, 177), (442, 169), (445, 166), (443, 163), (455, 149), (470, 115), (458, 102), (444, 79)),
     'faces': (('mid', ((427, 75), (396, 83), (381, 94), (344, 104), (326, 122), (296, 131), (272, 152), (241, 164), (194, 214), (154, 236), (117, 281), (120, 296), (127, 303), (144, 302), (156, 312), (222, 341), (230, 340), (247, 331), (255, 321), (259, 325), (274, 331), (321, 350), (327, 356), (332, 373), (344, 385), (408, 426), (413, 425), (440, 407), (447, 360), (432, 339), (430, 331), (432, 309), (426, 299), (420, 276), (450, 224), (442, 177), (442, 169), (445, 166), (443, 163), (455, 149), (470, 115), (458, 102), (444, 79))),
               ('shade', ((427, 75), (422, 77), (423, 81), (436, 82), (446, 98), (454, 102), (453, 106), (459, 102), (445, 80))),
               ('shade', ((379, 94), (342, 105), (328, 119), (333, 125), (340, 119), (353, 107), (361, 106), (362, 101), (369, 105), (382, 100))),
               ('shade', ((460, 104), (454, 109), (460, 110), (457, 113), (459, 122), (453, 130), (455, 136), (450, 137), (452, 141), (449, 140), (444, 148), (446, 152), (441, 151), (428, 160), (418, 158), (407, 173), (399, 171), (398, 177), (387, 185), (352, 194), (348, 202), (360, 211), (377, 215), (385, 207), (408, 196), (426, 175), (440, 182), (436, 187), (444, 186), (443, 163), (451, 156), (470, 117))),
               ('shade', ((321, 123), (294, 132), (289, 139), (293, 143), (297, 140), (307, 133), (324, 129))),
               ('shade', ((442, 188), (436, 191), (439, 193), (437, 197), (443, 198), (438, 201), (444, 203), (440, 208), (445, 208), (441, 213), (448, 212))),
               ('shade', ((299, 208), (280, 215), (277, 222), (282, 227), (298, 222), (305, 215), (306, 210))),
               ('shade', ((447, 214), (441, 217), (443, 227), (440, 226), (437, 233), (442, 238), (446, 232), (450, 224))),
               ('shade', ((247, 242), (207, 246), (175, 254), (150, 277), (151, 281), (157, 281), (171, 271), (179, 282), (186, 270), (199, 270), (197, 286), (200, 287), (218, 265), (240, 264), (244, 291), (238, 300), (217, 301), (200, 318), (181, 313), (145, 293), (133, 292), (129, 285), (138, 280), (139, 266), (135, 262), (117, 281), (120, 296), (127, 303), (144, 302), (156, 312), (222, 341), (247, 331), (255, 321), (284, 335), (321, 350), (327, 356), (332, 373), (344, 385), (408, 426), (440, 407), (447, 360), (432, 339), (430, 327), (423, 328), (423, 338), (432, 344), (433, 351), (436, 350), (433, 354), (444, 370), (439, 370), (411, 392), (403, 390), (345, 349), (286, 286), (242, 263), (242, 257), (257, 246), (255, 242))),
               ('shade', ((417, 276), (412, 279), (424, 317), (422, 320), (430, 323), (432, 309))),
               ('shade', ((386, 323), (381, 327), (382, 334), (416, 354), (421, 352), (420, 344))),
               ('lit', ((425, 81), (406, 86), (389, 97), (383, 92), (381, 101), (354, 107), (332, 126), (329, 124), (326, 129), (290, 143), (279, 155), (273, 150), (271, 160), (234, 177), (234, 183), (224, 193), (215, 190), (212, 195), (217, 201), (205, 213), (196, 210), (196, 219), (167, 236), (138, 270), (150, 274), (173, 253), (257, 242), (282, 213), (375, 190), (387, 177), (394, 179), (396, 172), (409, 171), (415, 166), (414, 161), (400, 158), (399, 153), (437, 112), (440, 89), (435, 83))),
               ('lit', ((442, 136), (422, 149), (427, 156), (437, 156), (443, 150), (446, 142))),
               ('lit', ((430, 190), (415, 202), (392, 203), (376, 215), (353, 223), (326, 240), (306, 262), (268, 267), (265, 261), (273, 249), (272, 242), (248, 251), (242, 258), (246, 265), (278, 283), (299, 287), (329, 292), (350, 304), (374, 326), (388, 323), (411, 338), (416, 337), (424, 324), (421, 322), (422, 307), (412, 281), (418, 274), (413, 269), (444, 216), (438, 195))),
               ('bright', ((426, 83), (397, 99), (383, 116), (366, 116), (356, 134), (339, 146), (338, 158), (323, 164), (318, 174), (304, 183), (298, 195), (282, 206), (285, 210), (295, 210), (378, 188), (390, 174), (397, 154), (436, 114), (440, 90), (434, 83))),
               ('bright', ((434, 209), (367, 270), (359, 271), (349, 258), (334, 252), (332, 241), (327, 241), (311, 260), (281, 269), (276, 274), (281, 283), (323, 290), (349, 303), (373, 325), (388, 323), (400, 331), (406, 330), (416, 315), (419, 299), (411, 288), (403, 292), (397, 290), (440, 226), (441, 213))),
               ('bright', ((273, 211), (264, 214), (249, 229), (226, 236), (224, 242), (229, 244), (259, 240), (275, 218), (277, 213))),
               ('line', ((406, 171), (390, 172), (388, 177), (384, 180), (385, 183), (383, 187), (381, 185), (381, 187), (379, 188), (378, 196), (376, 210), (379, 211), (388, 193), (388, 190), (387, 192), (385, 192))))},
    {'outline': ((255, 315), (229, 332), (223, 330), (200, 336), (190, 347), (161, 358), (148, 372), (145, 383), (147, 385), (145, 397), (143, 402), (139, 404), (140, 407), (137, 412), (138, 417), (142, 417), (149, 428), (189, 428), (226, 433), (258, 437), (286, 429), (312, 425), (326, 413), (327, 409), (335, 406), (346, 395), (344, 389), (346, 387), (334, 353), (323, 341)),
     'faces': (('mid', ((255, 315), (229, 332), (223, 330), (200, 336), (190, 347), (161, 358), (148, 372), (145, 383), (147, 385), (145, 397), (143, 402), (139, 404), (140, 407), (137, 412), (138, 417), (142, 417), (149, 428), (189, 428), (226, 433), (258, 437), (286, 429), (312, 425), (326, 413), (327, 409), (335, 406), (346, 395), (344, 389), (346, 387), (334, 353), (323, 341))),
               ('shade', ((255, 315), (246, 320), (252, 328), (263, 326), (265, 330), (268, 328), (270, 332), (273, 330), (293, 339), (304, 343), (307, 334))),
               ('shade', ((220, 331), (200, 336), (192, 346), (198, 351), (205, 344), (208, 340), (211, 344), (212, 339), (215, 343), (216, 338), (219, 342), (220, 337), (223, 341))),
               ('shade', ((311, 335), (307, 341), (309, 353), (290, 356), (275, 366), (256, 370), (243, 390), (243, 402), (256, 397), (269, 409), (280, 410), (284, 416), (278, 423), (263, 425), (241, 406), (217, 420), (217, 431), (250, 436), (315, 424), (328, 408), (321, 404), (322, 408), (317, 407), (314, 411), (306, 409), (300, 395), (308, 384), (330, 390), (325, 398), (329, 408), (346, 395), (333, 351), (323, 341))),
               ('shade', ((166, 356), (148, 372), (145, 397), (139, 404), (137, 415), (149, 428), (181, 428), (178, 418), (176, 422), (171, 418), (170, 423), (166, 419), (164, 424), (162, 420), (153, 419), (146, 407), (152, 403), (150, 399), (154, 396), (156, 378), (170, 364))),
               ('lit', ((253, 327), (231, 339), (203, 346), (195, 353), (188, 347), (185, 349), (187, 358), (169, 366), (170, 373), (195, 378), (204, 378), (227, 368), (232, 371), (220, 392), (194, 405), (181, 408), (181, 414), (201, 422), (222, 419), (236, 407), (255, 371), (272, 368), (289, 357), (310, 351), (304, 343))),
               ('lit', ((160, 396), (151, 403), (149, 414), (157, 421), (167, 419), (174, 418), (180, 411), (165, 406))),
               ('bright', ((224, 343), (201, 348), (194, 354), (187, 348), (187, 358), (173, 363), (171, 370), (202, 378), (226, 367), (239, 367), (247, 370), (270, 368), (287, 358), (292, 350), (281, 348), (253, 358), (249, 356), (246, 344), (234, 348))))},
    {'outline': ((121, 293), (120, 295), (98, 296), (58, 327), (42, 378), (50, 394), (65, 401), (78, 419), (132, 419), (140, 418), (150, 408), (156, 387), (156, 383), (145, 372), (187, 359), (201, 344), (193, 324), (180, 311), (162, 306), (156, 300), (143, 294)),
     'faces': (('mid', ((121, 293), (120, 295), (98, 296), (58, 327), (42, 378), (50, 394), (65, 401), (78, 419), (132, 419), (140, 418), (150, 408), (156, 387), (156, 383), (145, 372), (187, 359), (201, 344), (193, 324), (180, 311), (162, 306), (156, 300), (143, 294))),
               ('shade', ((141, 294), (140, 301), (160, 313), (166, 307))),
               ('shade', ((168, 307), (165, 310), (167, 325), (133, 335), (123, 343), (124, 354), (134, 356), (134, 361), (125, 374), (111, 379), (94, 400), (59, 384), (48, 371), (58, 355), (57, 348), (62, 342), (61, 335), (68, 329), (67, 324), (58, 328), (51, 350), (42, 378), (50, 394), (65, 401), (78, 419), (140, 418), (150, 408), (156, 387), (145, 372), (187, 359), (201, 346), (193, 324), (180, 311))),
               ('lit', ((122, 293), (117, 303), (98, 303), (71, 324), (62, 337), (51, 372), (57, 383), (88, 400), (96, 398), (118, 370), (124, 341), (167, 324), (165, 316), (156, 311), (146, 311), (138, 317), (140, 306), (128, 303))),
               ('bright', ((97, 308), (67, 330), (67, 337), (76, 345), (95, 341), (117, 338), (129, 323), (125, 314))))},
)

RB_FERROCHROME = {
    'tones': {'shade': (57, 68, 90), 'mid': (105, 113, 130), 'lit': (170, 171, 178), 'bright': (216, 215, 216), 'line': (16, 31, 58)},
    'fit': ((256, 256), 1.10, (0, 0), 13.0),              # all the rocks together: the point they turn and grow about, how much, how far they move, how far they turn
    'deep': {'lit': 0.12, 'bright': 0.14, 'shade': 0.02},      # how far a face's middle stands in front of the rock's foot, as a share of its width
    'half': (0.30, 0.30, 0.30),                         # how far each rock's hidden corners are behind its foot, as a share of its width
    'foot': (40, 10),                                   # an outline point is on the ground if it is within this many px of the lowest point this far either side
    'grain': 22,                                        # how far (px) the dots on its middle and shaded faces take to grow full
}


def rb_traced_rocks(K, prefix, P, T, foot=None):
    """Rocks traced with tools/goods_icons/trace_rock.py, built with `rb_rock` after turning and growing them
    all by P['fit']. Each later rock slides back along the ground from any earlier one it would cut into.
    `foot` = the lowest y of the whole icon, if something else in it is lower than the rocks."""
    many = lambda v: v if isinstance(v, list) else [v] * len(T)      # one for all the rocks, or a list with one for each
    tone_sets = [{k: rb_rgb(v) for k, v in t.items()} for t in many(P['tones'])]; hosts = []; labels = {}
    fit = lambda R, f: rb_refit({'outline': R['outline'], 'half': 0.0, 'ridges': (), 'pits': (), 'fit': f, 'faces': tuple((t, o, None) for t, o in R['faces'])})
    T = [fit(R, f) for R, f in zip(T, many(P['fit']))]; foot = max([y for R in T for x, y in R['outline']] + ([foot] if foot else []))      # turned and grown first, so its foot and ground are found where they end up
    mid = lambda o: (sum(x for x, y in o) / len(o), sum(y for x, y in o) / len(o))
    for k, R in enumerate(T):
        ring = R['outline']; xs = [x for x, y in ring]; wide = max(xs) - min(xs); tones = tone_sets[k]
        low = max(y for x, y in ring) - (P['foot'][2] if len(P['foot']) > 2 else 1e9)      # and, if given, no higher than this above its lowest point
        ground = tuple(i for i, (x, y) in enumerate(ring) if y >= max(yy for xx, yy in ring if abs(xx - x) < P['foot'][0]) - P['foot'][1] and y >= low)      # its lower edge
        faces = [(t, o) for t, o, _ in R['faces']]
        ridges = tuple((*mid(o), P['deep'][t] * wide) for t, o in faces[1:] if t in P['deep'])
        g = P['grain']; x0, y0 = min(xs), min(y for x, y in ring)
        dotted = P.get('dotted', ('mid', 'shade'))
        dots = lambda t, o: None if t not in dotted else ((x0, y0), (x0 + wide, y0 + wide)) if t == 'mid' else ((mid(o)[0] - g, mid(o)[1] - g), (mid(o)[0] + g, mid(o)[1] + g))
        D = {'outline': ring, 'ground': ground, 'half': P['half'][k] * wide, 'ridges': ridges, 'recedes': True, 'pits': (),
             'back': tones['shade'], 'pit_tones': ((34, 35, 39), (62, 62, 65)), 'faces': [(tones[t], o, dots(t, o)) for t, o in faces]}
        rock = rb_rock(K, '%s_%d' % (prefix, k), D, k + 1, foot)
        mid3 = lambda ob: sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for other in [bpy.data.objects[n] for n in hosts]:   # slid back along the ground, away from one it would cut into
            away = mid3(rock) - mid3(other); away = Vector((away.x, away.y, 0.0)).normalized()
            for _ in range(200):
                if not rb_mg_tree(rock).overlap(rb_mg_tree(other)):
                    break
                for v in rock.data.vertices:
                    v.co += away * 0.01
        hosts.append(rock.name); labels['rock_%d' % k] = k + 1
    return hosts, labels, foot


def rb_ferrochrome(K, metal, P=RB_FERROCHROME, T=RB_FERROCHROME_TRACE):
    hosts, labels, _ = rb_traced_rocks(K, 'rb_fc', P, T)
    return {'hosts': hosts, 'labels': labels, 'P': {'traced_from': 'ferrochrome.png', 'fit': P['fit']}}



# ------------------------------------------------------------------ Silicon
# A broken lump of metallurgical silicon, traced from the 2D icon like Ferrochrome. The 2D icon also has a
# polished wafer leaning on it; the owner asked for the rock alone, larger, so the tracer fills the rock where
# the wafer hid it, out to the rock's own convex outline (the new edge is straight, its tones from the facets
# beside it).
RB_SILICON_TRACE = (      # made by tools/goods_icons/trace_rock.py '[62,85,140,195]' <out> 11 silicon.png hull: the rock alone, filled where the wafer hid it
    {'outline': ((405, 42), (389, 46), (373, 57), (350, 63), (326, 92), (300, 99), (281, 117), (233, 131), (197, 147), (166, 181), (132, 200), (111, 207), (86, 241), (80, 255), (60, 278), (70, 316), (188, 419), (218, 445), (233, 449), (245, 450), (268, 445), (284, 445), (351, 452), (383, 434), (406, 425), (425, 397), (437, 375), (429, 342), (452, 306), (456, 274), (456, 263), (444, 241), (443, 219), (431, 204), (436, 190), (454, 168), (456, 146), (462, 126), (452, 108), (448, 84), (442, 66), (433, 57)),
     'faces': (('mid', ((405, 42), (389, 46), (373, 57), (350, 63), (326, 92), (300, 99), (281, 117), (233, 131), (197, 147), (166, 181), (132, 200), (111, 207), (86, 241), (80, 255), (60, 278), (70, 316), (188, 419), (218, 445), (233, 449), (245, 450), (268, 445), (284, 445), (351, 452), (383, 434), (406, 425), (425, 397), (437, 375), (429, 342), (452, 306), (456, 274), (456, 263), (444, 241), (443, 219), (431, 204), (436, 190), (454, 168), (456, 146), (462, 126), (452, 108), (448, 84), (442, 66), (433, 57))),
               ('shade', ((405, 42), (389, 46), (373, 59), (379, 63), (400, 52), (427, 66), (427, 73), (396, 83), (380, 106), (386, 113), (412, 99), (429, 81), (433, 82), (433, 90), (417, 116), (416, 130), (409, 139), (394, 148), (378, 149), (364, 168), (319, 171), (297, 179), (275, 193), (218, 207), (205, 223), (208, 233), (219, 232), (215, 236), (208, 235), (183, 244), (166, 240), (133, 244), (90, 260), (91, 251), (100, 239), (92, 233), (80, 255), (60, 278), (72, 318), (221, 446), (245, 450), (284, 445), (351, 452), (406, 425), (437, 375), (429, 342), (452, 306), (456, 263), (444, 241), (443, 219), (431, 204), (436, 190), (454, 168), (462, 129), (451, 105), (442, 66))),
               ('shade', ((368, 58), (352, 62), (345, 68), (342, 74), (350, 77), (360, 67), (371, 66), (373, 60))),
               ('shade', ((321, 93), (300, 99), (291, 107), (298, 113), (313, 103), (322, 102))),
               ('shade', ((276, 118), (214, 139), (216, 147), (225, 143), (276, 127))),
               ('shade', ((369, 126), (330, 146), (326, 154), (335, 157), (349, 157), (372, 146), (378, 131))),
               ('shade', ((416, 222), (384, 257), (382, 268), (388, 272), (397, 270), (413, 254), (414, 244), (422, 233))),
               ('shade', ((296, 292), (293, 295), (304, 305), (363, 347), (366, 336), (354, 319), (313, 295))),
               ('deep', ((405, 42), (389, 46), (386, 50), (390, 54), (396, 51), (398, 47), (400, 52), (408, 53), (413, 45))),
               ('deep', ((428, 55), (424, 62), (440, 75), (436, 78), (441, 80), (436, 82), (435, 90), (420, 114), (420, 123), (424, 123), (427, 117), (436, 104), (444, 107), (447, 114), (454, 112), (443, 68))),
               ('deep', ((456, 119), (450, 122), (452, 136), (449, 141), (453, 143), (449, 144), (457, 146), (462, 129))),
               ('deep', ((243, 128), (221, 136), (222, 143), (226, 140), (245, 135))),
               ('deep', ((382, 149), (365, 169), (338, 169), (315, 175), (316, 182), (344, 188), (365, 199), (374, 194), (401, 152), (400, 149))),
               ('deep', ((447, 155), (406, 186), (407, 195), (420, 203), (423, 202), (423, 206), (433, 200), (436, 190), (454, 168), (455, 156))),
               ('deep', ((269, 194), (257, 202), (265, 211), (271, 210), (276, 201), (276, 197))),
               ('deep', ((437, 213), (431, 218), (432, 235), (440, 250), (448, 247), (444, 241), (443, 219))),
               ('deep', ((71, 266), (60, 278), (70, 316), (218, 445), (233, 449), (284, 445), (351, 452), (406, 425), (437, 375), (430, 345), (425, 343), (419, 347), (404, 376), (353, 399), (360, 420), (346, 437), (336, 442), (269, 375), (257, 372), (262, 346), (267, 344), (273, 350), (275, 338), (266, 323), (263, 307), (251, 294), (210, 320), (187, 329), (238, 279))),
               ('deep', ((446, 282), (444, 284), (452, 288), (443, 290), (451, 294), (442, 295), (436, 314), (438, 318), (433, 319), (435, 323), (430, 324), (432, 328), (429, 327), (426, 333), (428, 335), (423, 338), (428, 343), (431, 341), (452, 306), (454, 283))),
               ('deep', ((408, 286), (397, 294), (394, 307), (400, 309), (414, 302), (432, 302), (434, 296), (427, 288))),
               ('deep', ((274, 350), (272, 356), (278, 365), (307, 372), (341, 391), (344, 388), (340, 379), (331, 372))),
               ('lit', ((399, 51), (378, 63), (355, 70), (334, 94), (326, 91), (324, 101), (302, 108), (288, 121), (279, 117), (279, 126), (232, 139), (203, 154), (194, 151), (188, 157), (193, 164), (184, 173), (176, 170), (166, 180), (167, 189), (130, 208), (115, 215), (100, 235), (88, 255), (91, 261), (95, 261), (104, 253), (114, 230), (122, 223), (170, 210), (213, 211), (270, 195), (289, 186), (303, 172), (317, 174), (326, 171), (332, 164), (330, 161))),
               ('lit', ((403, 199), (315, 225), (267, 247), (247, 261), (240, 268), (244, 277), (292, 288), (327, 303), (360, 326), (366, 326), (369, 322), (368, 302), (376, 275), (389, 252), (412, 226), (415, 204))),
               ('bright', ((399, 52), (382, 73), (388, 81), (394, 81), (402, 73), (405, 57))),
               ('bright', ((376, 100), (338, 121), (314, 126), (295, 142), (265, 153), (214, 191), (166, 201), (163, 208), (169, 210), (211, 211), (284, 189), (316, 156), (366, 130), (381, 106))),
               ('bright', ((206, 153), (182, 175), (184, 180), (192, 179), (217, 163), (217, 158))),
               ('bright', ((300, 236), (254, 266), (250, 275), (284, 284), (330, 304), (344, 314), (359, 325), (365, 325), (368, 322), (366, 298), (357, 295), (339, 300), (321, 272), (299, 253), (298, 248), (306, 239))),
               ('bright', ((381, 252), (356, 276), (354, 286), (360, 290), (365, 291), (373, 283), (385, 257))),
               ('line', ((416, 177), (409, 180), (407, 182), (407, 186), (408, 185), (412, 184), (412, 182), (415, 182), (415, 180), (418, 180))))},
)

RB_SILICON = {
    'tones': {'deep': (47, 56, 80), 'shade': (68, 76, 104), 'mid': (100, 106, 131), 'lit': (173, 174, 186), 'bright': (226, 224, 226), 'line': (16, 31, 58)},      # read off the 2D icon's facets
    'fit': ((256, 256), 1.0, (0, 0), -2.0), 'foot': (40, 10, 60), 'grain': 22, 'half': (0.32,), 'dotted': ('mid',),      # flat dark facets, as in the 2D icon
    'deep': {'lit': 0.12, 'bright': 0.14, 'shade': 0.02, 'deep': 0.0},
}


def rb_silicon(K, metal, P=RB_SILICON, T=RB_SILICON_TRACE):
    hosts, labels, _ = rb_traced_rocks(K, 'rb_si', P, T)
    return {'hosts': hosts, 'labels': labels, 'P': {'traced_from': 'silicon.png', 'fit': P['fit']}}


# ------------------------------------------------------------------ Sodium Metal
# A wide-mouthed glass jar of pale blue oil with a block of sodium lying in it, a cream band round its neck
# with "Na", and a teal ribbed cap, after the 2D icon (the owner keeps the jar). Proportions read off the 2D
# icon; the body is 1 wide. Glass, oil and reflections are the kit's (rb_clear_liquid and rb_strip), and the
# block is a solid on the floor drawn in the tones it takes through the oil (as rb_clear_liquid does).
RB_SODIUM = {
    'R': 0.5, 'wall': 0.040, 'corner': 0.10, 'shoulder': (0.60, 0.70), 'neck': 0.378, 'band': (0.70, 0.83),
    'cap': {'r': 0.425, 'core': 0.405, 'z': (0.83, 1.04), 'skirt': 0.030, 'lip': 0.045, 'dish': 0.36, 'ribs': 22, 'rib_share': 0.58},
    'level': 0.50, 'liquid_bottom': 0.075,
    'block': {'size': (0.64, 0.40, 0.24), 'turn': 18.0, 'seed': 41,
              # cuts: toward which corner or edge (-1, 0 or 1 across, back, up) and how deep (units)
              'cuts': ((1, -1, 1, 0.13), (-1, -1, 1, 0.10), (-1, 1, 1, 0.12), (1, 1, 0, 0.11), (1, -1, -1, 0.06), (0, -1, 1, 0.05), (-1, 0, 0, 0.07)),
              'light': (0.30, 0.45),                    # how far up a cut must face to be pale, and how far left a side to be mid grey
              'tones': {'top': (231, 230, 230), 'lit': (196, 199, 204), 'left': (150, 157, 166), 'front': (68, 80, 95)}},
    'text': ('Na', 0.30, 0.10),                         # the band's lettering, its widest and its height
}


def rb_sodium_jar(K, metal, P=RB_SODIUM):
    L = {'glass': 1, 'liquid': 2, 'cap': 3, 'band': 4, 'block': 5}; hosts = []; c = (0.0, 0.0)
    R, q = P['R'], P['corner']; zs0, zs1 = P['shoulder']; rn = P['neck']; b0, b1 = P['band']
    outer = [(0.0, 0.0)] + [(R - q + q * math.sin(math.radians(t)), q * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)] + [(R, zs0)]
    outer += [(rn + (R - rn) * math.cos(math.radians(t)), zs0 + (zs1 - zs0) * math.sin(math.radians(t))) for t in range(6, 91, 6)] + [(rn, P['cap']['z'][0] + 0.01)]
    shell = pw_lathe_z(K, 'rb_na_jar', outer + [(0.0, P['cap']['z'][0] + 0.01)], rb_toon('glass', lights=()), c, 160); shell['part_label'] = L['glass']; hosts.append(shell.name)
    radius = rb_profile_radius(outer)
    # The cream band round the neck, with its lettering.
    band = pw_lathe_z(K, 'rb_na_band', [(0.0, b0), (rn + 0.006, b0), (rn + 0.006, b1), (0.0, b1)], rb_toon('cream', tones=3), c, 160); band['part_label'] = L['band']; pw_smooth(band, 60); hosts.append(band.name)
    text, tw, th = P['text']; f = RB_VIEW['facing']; rr = rn + 0.008
    word = formula_mesh(K.col, 'rb_na_text', text, rb_flat('ink_print'), tw, th, chemical=True)
    rb_on_surface(K, word, lambda p, q_: Vector((rr * math.sin(f + p / rr), -rr * math.cos(f + p / rr), (b0 + b1) / 2 + q_)), L['band'])
    hosts += rb_ribbed_cap(K, 'rb_na_cap', 'cap_teal', P['cap'], L['cap'])
    made, front, pale = rb_clear_liquid(K, 'rb_na', 'oil_sodium', R - P['wall'], q * 0.75, P['liquid_bottom'], P['level'], L['liquid']); hosts.append(made); zl = P['level']
    # The block, on the floor, in the tones it takes through the oil; drawn in front of the floor and behind the surface.
    w, d, h = P['block']['size']; zf = P['liquid_bottom'] + 0.030
    # A rough-cut chunk: a box with corners and edges sliced off by flat cuts at angles (owner), each facet in
    # a flat tone by the light on it.
    B = P['block']; import random; rng = random.Random(B['seed'])
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * h))
    for cx, cy, cz, deep in B['cuts']:                      # each cut: toward which corner or edge (signs), and how much it takes off
        n = Vector((cx * (1 + rng.uniform(-0.35, 0.35)) / w, cy * (1 + rng.uniform(-0.35, 0.35)) / d, cz * (1 + rng.uniform(-0.35, 0.35)) / h)).normalized()
        far = max(v.co.dot(n) for v in bm.verts)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * (far - deep), plane_no=n, clear_outer=True)
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lift = Vector((0.0, 0.0, zf - min(v.co.z for v in bm.verts)))
    for v in bm.verts:
        v.co += lift
    me = bpy.data.meshes.new('rb_na_block'); bm.to_mesh(me); bm.free(); blk = K.obj('rb_na_block', me, rb_rgb(B['tones']['front']), False); noink(blk); blk['part_label'] = L['block']
    t = math.radians(B['turn']); f0 = RB_VIEW['facing']
    for v in blk.data.vertices:                             # turned to face us, then a little round so its left end shows
        a_ = f0 + t; x, y = v.co.x, v.co.y; v.co.x, v.co.y = x * math.cos(a_) - y * math.sin(a_), x * math.sin(a_) + y * math.cos(a_)
    # Its tones by which way each facet looks, as in the 2D icon: the top near white, cuts that face up pale, its
    # end toward the left mid grey, and its front, right and underside dark.
    T = B['tones']; blk.data.update(); right = Vector(RB_VIEW['right']); up_, left_ = B['light']
    rb_by_face(blk, tuple(rb_rgb(T[k]) for k in ('top', 'lit', 'left', 'front')), lambda f_: 0 if f_.normal.z > 0.75 else 1 if f_.normal.z > up_ else 2 if f_.normal.dot(right) < -left_ else 3)
    rb_toward(blk, 1.2 + 2.4); hosts.append(blk.name)
    # Reflections on the glass, over the oil and on the bare glass, as on the kit's sample bottle.
    over = lambda name, left, z, mat=None: rb_strip(K, 'rb_na_glass_' + name, radius, c, left, z, L['liquid'], front, mat=mat)
    over('bar', (37.0, 49.0), (0.16, zl - 0.04)); over('thin_bar', (54.0, 58.0), (0.16, zl - 0.04)); over('right_bar', (-50.5, -47.0), (0.22, zl - 0.05), pale)
    bare = lambda name, left, z, mat=None: rb_strip(K, 'rb_na_glass_' + name, radius, c, left, z, L['glass'], 0.02, mat=mat)
    bare('rim_left', (73.0, 80.5), (zl + 0.03, zs0)); bare('rim_right', (-80.5, -73.0), (zl + 0.03, zs0))
    bare('upper', (30.0, 52.0), (zl + 0.04, zs0 - 0.01)); bare('shoulder', (26.0, 60.0), (zs0 + 0.02, zs1 - 0.01))
    bare('base', (24.0, 66.0), (0.035, P['liquid_bottom'])); bare('base_dark', (-64.0, -40.0), (0.035, P['liquid_bottom']), rb_tone('glass', 0))
    # The neck band, its lettering and the cap are in front of the oil's far edge, which rises behind the neck.
    for ob in [o for o in bpy.data.objects if o.name.startswith(('rb_na_band', 'rb_na_text', 'rb_na_cap'))]:
        rb_toward(ob, 6.0)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Rare Earths
# Samples of four rare earths, after the 2D icon: a green cube, a grey wedge (scandium) and a blue slab as real
# solids, and two oxide powder heaps (ivory yttrium, rose erbium) traced from it like Ferrochrome. The solids are
# placed by where they stand on the ground in the 2D icon's pixels, so they share the heaps' frame.
RB_RARE_EARTHS_TRACE = (      # made by tools/goods_icons/trace_rock.py from rare_earths.png: the pink heap ('[140,180,225]' <out> 11), then the ivory one ('[170,222,250]' <out> 11 rare_earths.png hull=2, filled where the pink one hid it)
    {'outline': ((258, 283), (256, 288), (242, 288), (233, 291), (220, 303), (204, 309), (191, 325), (173, 331), (159, 346), (144, 350), (139, 355), (141, 357), (136, 364), (124, 371), (118, 379), (119, 386), (124, 391), (144, 396), (156, 402), (177, 401), (189, 408), (200, 411), (234, 407), (272, 411), (286, 407), (304, 397), (339, 397), (350, 390), (364, 388), (372, 381), (369, 368), (353, 359), (347, 351), (349, 348), (343, 342), (312, 330), (301, 315), (281, 304), (272, 294), (264, 291), (263, 289), (266, 287)),
     'faces': (('mid', ((258, 283), (256, 288), (242, 288), (233, 291), (220, 303), (204, 309), (191, 325), (173, 331), (159, 346), (144, 350), (139, 355), (141, 357), (136, 364), (124, 371), (118, 379), (119, 386), (124, 391), (144, 396), (156, 402), (177, 401), (189, 408), (200, 411), (234, 407), (272, 411), (286, 407), (304, 397), (339, 397), (350, 390), (364, 388), (372, 381), (369, 368), (353, 359), (347, 351), (349, 348), (343, 342), (312, 330), (301, 315), (281, 304), (272, 294), (264, 291), (263, 289), (266, 287))),
               ('shade', ((314, 330), (313, 337), (323, 337), (332, 343), (344, 358), (351, 356), (343, 342))),
               ('shade', ((353, 358), (350, 364), (360, 369), (364, 378), (338, 390), (306, 390), (273, 404), (245, 405), (244, 402), (225, 401), (224, 404), (197, 405), (178, 398), (185, 406), (200, 411), (225, 407), (272, 411), (304, 397), (339, 397), (350, 390), (364, 388), (372, 381), (369, 368))),
               ('shade', ((132, 367), (120, 375), (118, 383), (124, 391), (135, 395), (139, 395), (140, 390), (126, 382), (134, 371))),
               ('lit', ((234, 291), (220, 303), (207, 307), (209, 313), (204, 317), (198, 315), (191, 325), (182, 328), (181, 333), (169, 334), (155, 347), (156, 353), (142, 365), (136, 363), (133, 366), (135, 371), (128, 379), (136, 383), (154, 369), (174, 365), (185, 358), (197, 358), (198, 364), (188, 373), (167, 374), (152, 381), (147, 384), (150, 392), (173, 386), (194, 388), (219, 373), (246, 372), (275, 351), (276, 346), (264, 335), (246, 332), (257, 316), (284, 318), (283, 304), (274, 305), (260, 294))))},
    {'outline': ((150, 215), (144, 218), (110, 249), (111, 253), (105, 262), (95, 266), (82, 277), (73, 292), (63, 298), (52, 312), (44, 318), (42, 327), (48, 335), (56, 338), (69, 338), (74, 344), (82, 348), (105, 349), (123, 357), (141, 356), (139, 358), (141, 361), (151, 357), (261, 294), (268, 287), (250, 267), (184, 223)),
     'faces': (('mid', ((150, 215), (144, 218), (110, 249), (111, 253), (105, 262), (95, 266), (82, 277), (73, 292), (63, 298), (52, 312), (44, 318), (42, 327), (48, 335), (56, 338), (69, 338), (74, 344), (82, 348), (105, 349), (123, 357), (141, 356), (139, 358), (141, 361), (151, 357), (261, 294), (268, 287), (250, 267), (184, 223))),
               ('shade', ((150, 215), (127, 234), (137, 239), (147, 228), (160, 225), (173, 227), (182, 234), (189, 227))),
               ('shade', ((193, 230), (190, 238), (202, 247), (205, 245), (210, 241))),
               ('shade', ((125, 236), (110, 249), (107, 258), (110, 261), (129, 244))),
               ('shade', ((217, 245), (214, 254), (230, 262), (234, 257))),
               ('shade', ((238, 259), (236, 267), (253, 280), (251, 286), (245, 288), (246, 300), (254, 297), (268, 286))),
               ('shade', ((104, 262), (82, 277), (74, 289), (77, 292), (97, 271), (104, 269))),
               ('shade', ((51, 313), (43, 320), (43, 330), (52, 337), (63, 338), (68, 338), (69, 333), (52, 329))),
               ('shade', ((161, 343), (153, 350), (137, 350), (139, 358), (145, 361), (164, 350), (166, 347))),
               ('lit', ((157, 224), (146, 228), (137, 238), (128, 234), (130, 244), (109, 265), (92, 275), (79, 293), (73, 291), (70, 294), (72, 300), (57, 314), (51, 315), (51, 324), (55, 328), (86, 320), (88, 327), (82, 331), (83, 336), (89, 338), (100, 332), (114, 331), (132, 317), (167, 306), (184, 284), (208, 278), (202, 265), (179, 249), (186, 236), (170, 225))))},
)

RB_RARE_EARTHS = {
    'heaps': {                                          # the pink heap, then the ivory one
        'tones': [{'shade': (215, 135, 147), 'mid': (215, 135, 147), 'lit': (248, 180, 183), 'bright': (252, 214, 212), 'line': (16, 31, 58)},
                  {'shade': (220, 207, 190), 'mid': (220, 207, 190), 'lit': (249, 236, 215), 'bright': (252, 246, 232), 'line': (16, 31, 58)}],
        'fit': [((256, 256), 1.0, (-10, 22), 0.0), ((256, 256), 1.0, (40, -10), 0.0)],
        'foot': (40, 10), 'grain': 22, 'half': (0.10, 0.10), 'dotted': ('mid',),
        'deep': {'lit': 0.10, 'bright': 0.12, 'shade': 0.0},
        'rough': (25.0, 9.0, 4.0, 7),                   # edges longer than this (px) that face up are broken every so many px and pushed out up to so far, with this seed
    },
    # The solids: where the middle of each one's foot is in the 2D icon's pixels, its cross-section (back, up) and
    # length (units), how far its length turns from our right toward the back, and its tones: lit, mid and dark
    # (each face takes one by how much light it gets, so all three are lit alike), its pale edges and its shine.
    'solids': (
        {'name': 'cube', 'at': (200, 190), 'section': ((-0.21, 0.0), (0.21, 0.0), (0.21, 0.42), (-0.21, 0.42)), 'long': 0.42, 'turn': -30.0,
         'tones': {'lit': (119, 171, 126), 'mid': (36, 92, 63), 'dark': (14, 54, 38), 'edge': (170, 215, 165), 'shine': (232, 248, 234)}},
        {'name': 'wedge', 'at': (294, 250), 'section': ((-0.20, 0.0), (0.20, 0.0), (0.20, 0.74), (-0.20, 0.57)), 'long': 0.50, 'turn': -45.0,
         'round': (0.045, 4),                           # softer than the others (owner)
         'tones': {'lit': (205, 205, 215), 'mid': (124, 130, 145), 'dark': (88, 94, 112), 'edge': (240, 236, 225), 'shine': (245, 240, 225)}},
        {'name': 'slab', 'at': (338, 322), 'section': ((-0.30, 0.0), (0.30, 0.0), (0.30, 0.07), (-0.30, 0.07)), 'long': 0.64, 'turn': -40.0,
         'tones': {'lit': (104, 150, 204), 'mid': (76, 110, 158), 'dark': (54, 77, 115), 'edge': (198, 220, 245), 'shine': (240, 245, 251)}},
    ),
    'round': (0.010, 2),                                # the solids' edges' radius, and how many steps round
    'light': (0.70, 0.20, 0.60),                        # a face is lit above the first share of full light, mid above the second, and dotted below the third
    # The shine on each top, the same on all three: in shares of that top's width and height as we see it (right,
    # up), so it runs the same way on each, toward the light.
    'shine': ((0.18, 0.36), (0.44, 0.50), (0.40, 0.44), (0.68, 0.60), (0.68, 0.69), (0.46, 0.57), (0.49, 0.63), (0.18, 0.45)),
}


def rb_ground_px(x, y, foot):
    """The point on the ground that is at (x, y) in the 2D icon's pixels, in the frame `rb_rock` builds in."""
    right, up, back = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']
    return (right * (x - 256) + up * (foot - y) + back * (-(foot - y) * up.z / back.z)) * RB_ROCK_UNIT


def rb_re_solid(K, S, foot, label, P):
    """One of Rare Earths' solids: a cross-section drawn out along its length, with rounded edges. Each face takes
    a flat tone by how much of the kit's light it gets, the rounded edges that face both us and the light are
    pale, faces turned from the light carry dots (denser the less light), and its top has a shine."""
    Z = Vector((0.0, 0.0, 1.0)); flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right'])
    a = math.radians(S['turn']); dx = (Rh * math.cos(a) - T * math.sin(a)).normalized(); dy = Z.cross(dx).normalized()      # along its length, and back from its front
    o = rb_ground_px(*S['at'], foot); L = S['long']
    put = lambda b, z, t: o + dy * b + Z * z + dx * (t - L / 2)
    host = rb_prism(K, 'rb_re_' + S['name'], S['section'], put, 0.0, L, rb_rgb(S['tones']['mid']), label)
    host.data.update(); main = [p.normal.copy() for p in host.data.polygons]
    bm = bmesh.new(); bm.from_mesh(host.data); q, steps = S.get('round', P['round'])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=q, segments=steps, profile=0.5, affect='EDGES', clamp_overlap=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free(); noink(host); host.data.update()
    right, up, back = Vector(RB_VIEW['right']), Vector(RB_VIEW['up']), Vector(RB_VIEW['back'])
    sun = (right * RB_LIGHT_CAM[0] + up * RB_LIGHT_CAM[1] + back * RB_LIGHT_CAM[2]).normalized(); lit_at, mid_at, dots_at = P['light']
    keys = ('lit', 'mid', 'dark', 'edge')

    tone = lambda n: 'lit' if n.dot(sun) > lit_at else 'mid' if n.dot(sun) > mid_at else 'dark'

    from mathutils import Matrix

    def between(n):                                         # the two faces a rounded edge runs between (its normal turns from one to the other), and how far off; corners are far off
        best = None
        for i, A in enumerate(main):
            for B in main[i + 1:]:
                if A.dot(B) < -0.9:
                    continue
                M = Matrix(((A.dot(A), A.dot(B)), (A.dot(B), B.dot(B))))
                try:
                    u, v = M.inverted() @ Vector((A.dot(n), B.dot(n)))
                except ValueError:
                    continue
                miss = (n - A * u - B * v).length + (0.0 if u > -1e-3 and v > -1e-3 else 1.0)
                if best is None or miss < best[0]:
                    best = (miss, A, B)
        return best[1], best[2], best[0]

    def kind(f):
        n = f.normal
        if not any(n.dot(m) > 0.999 for m in main):         # a rounded edge: pale where a lit top meets a side we see that faces the light, else as its nearest face
            A, B, miss = between(n)
            if miss < 0.02 and {tone(A), tone(B)} == {'lit', 'mid'} and A.dot(back) > 0.05 and B.dot(back) > 0.05 and n.dot(sun) > (A.dot(sun) + B.dot(sun)) / 2:      # its lighter half
                return 'edge'
            n = max(main, key=lambda m: m.dot(n))
        return tone(n)
    kinds = [kind(f) for f in host.data.polygons]
    rb_by_face(host, tuple(rb_rgb(S['tones'][k]) for k in keys), lambda f: keys.index(kinds[f.index])); rb_shaded(host, lambda p: 1.0)
    clear = host.data.attributes['icon_stipple_clear'].data; vs = host.data.vertices
    for f, k in zip(host.data.polygons, kinds):             # dots on faces turned from the light, denser the less light, fading in from the light side
        n = max(main, key=lambda m: m.dot(f.normal)); light = n.dot(sun)
        if k != 'edge' and light < dots_at:
            xs = [vs[i].co.dot(right) for i in f.vertices]; lo, hi = min(xs), max(xs)
            for li, vi in zip(f.loop_indices, f.vertices):
                x = (vs[vi].co.dot(right) - lo) / max(hi - lo, 1e-6)
                clear[li].value = 0.66 + 0.36 * max(light, -0.3) - 0.10 * x
    # The shine on its top, a hair above it, drawn on the top as we see it so it runs the same way on each solid.
    sec = S['section']; top = max(range(len(sec)), key=lambda i: sec[i][1] + sec[(i + 1) % len(sec)][1])      # its highest side
    (b0, z0), (b1, z1) = sec[top], sec[(top + 1) % len(sec)]
    corners = [put(b0, z0, 0.0), put(b1, z1, 0.0), put(b1, z1, L), put(b0, z0, L)]
    n = (corners[1] - corners[0]).cross(corners[3] - corners[0]).normalized(); n = n if n.z > 0 else -n
    xs, ys = [c.dot(right) for c in corners], [c.dot(up) for c in corners]; A = corners[0]

    def on_top(u, v):                                       # from shares of its width and height on screen, along our view onto the top
        s_ = right * (min(xs) + (max(xs) - min(xs)) * u) + up * (min(ys) + (max(ys) - min(ys)) * v)
        return s_ + back * ((A - s_).dot(n) / back.dot(n)) + n * 0.0014
    rb_print(K, 'rb_re_%s_shine' % S['name'], list(P['shine']), on_top, rb_rgb(S['tones']['shine']), label, max_edge=0.02)
    return host


def rb_rough_ring(ring, long, step, out, seed):
    """A traced outline with its long straight edges that face up made ragged like the rest of it: those edges are
    filled where something else hid the heap. Points only move outward, so the tone regions stay inside."""
    import random; rng = random.Random(seed); n = len(ring)
    turn = 1 if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1])) > 0 else -1
    new = []
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        new.append((x0, y0)); L = math.hypot(x1 - x0, y1 - y0); nx, ny = turn * (y1 - y0) / L, -turn * (x1 - x0) / L       # outward
        if L > long and ny < 0:
            k = max(2, round(L / step))
            new += [(x0 + (x1 - x0) * j / k + nx * out * rng.uniform(0.2, 1.0) * (j % 2), y0 + (y1 - y0) * j / k + ny * out * rng.uniform(0.2, 1.0) * (j % 2)) for j in range(1, k)]
    return tuple(new)


def rb_rare_earths(K, metal, P=RB_RARE_EARTHS, T=RB_RARE_EARTHS_TRACE):
    T = [dict(R, faces=tuple(f for f in R['faces'] if f[0] != 'shade')) for R in T]      # the dark rim the trace finds along each outline is only the ink
    rough = lambda R: dict(R, outline=rb_rough_ring(list(R['outline']), *P['heaps']['rough']), faces=(('mid', rb_rough_ring(list(R['outline']), *P['heaps']['rough'])),) + R['faces'][1:])
    T = [rough(R) for R in T]
    hosts, labels, foot = rb_traced_rocks(K, 'rb_re_heap', P['heaps'], T)
    labels = {'pink': labels['rock_0'], 'ivory': labels['rock_1']}
    for k, S in enumerate(P['solids']):                    # the heaps' hidden backs run into the wedge and the slab: powder piled against them
        labels[S['name']] = 3 + k; hosts.append(rb_re_solid(K, S, foot, 3 + k, P).name)
    return {'hosts': hosts, 'labels': labels, 'P': {'traced_from': 'rare_earths.png'}}


# ------------------------------------------------------------------ Tungsten
# Two forms (owner, 2026-12-05): Tungsten is a fan of four TIG welding electrodes with green tips (green marks
# pure tungsten); Tungsten Ore is two rough crystal bars after the owner's photo (the 2D icon's bar, shorter and
# thicker), crusted with crystal nodules, some with specks of rainbow heat-tint colour. Each piece's
# length runs along its own x; tones step with the light, as on Ferromanganese.
RB_TUNGSTEN = {
    'form': 'electrodes',                               # Tungsten; 'bars' is Tungsten Ore (owner)
    'turn': 62.0,                                       # how far their length runs round from our right toward the back (electrodes)
    'bars_turn': 74.0,                                  # ... and the bars'
    'electrodes': {'count': 4, 'long': 3.0, 'radius': 0.075, 'spread': 12.0,     # how many, length, radius, degrees between them
                   'apart': 0.19, 'band': 0.40, 'cone': 0.28, 'point': 0.008, 'glint': 0.95},      # ... and the light where the glint starts   # how far apart their points are, the green band's length, the ground point's length and its tip radius
    'bars': (                                           # each: across (units, toward the back), along, its length, width and height, its body's tones, how many crystal clusters, seed
        {'across': 0.0, 'along': 0.0, 'size': (2.6, 0.60, 0.48), 'body': 'pewter', 'nodules': 22, 'seed': 11},
        {'across': -0.72, 'along': 0.30, 'size': (2.5, 0.58, 0.46), 'body': 'steel', 'nodules': 18, 'seed': 23},
    ),
    'bar': {'square': 0.45, 'ends': 0.22, 'grid': (130, 32), 'wave': 0.06, 'pits': (70, 0.05, 0.035),
            'cluster': ((0.09, 0.15), (3, 6), (8, 140)), 'crystal': 0.60, 'glint': 0.93,
            'specks': (('orange', 'purple', 'blue'), 0.45, 0.40)},     # heat-tint colours as specks on the crystals (owner): the hues, the share of crystals that carry one, and the share of such a crystal's facets      # each cluster's size, how many crystals, and round it (degrees from the side toward us); each crystal's size as a share
    'tones': {                                          # dark, mid, lit, bright
        'pewter': ((56, 58, 66), (114, 114, 116), (178, 177, 172), (238, 232, 214)),      # bright = a cream glint
        'steel': ((44, 48, 60), (92, 96, 106), (150, 152, 158), (230, 226, 212)),      # past the tint, as in the photo
        'orange': ((112, 66, 28), (190, 122, 48), (232, 170, 80), (246, 214, 150)),
        'purple': ((78, 50, 100), (130, 86, 152), (172, 126, 198), (214, 188, 232)),
        'blue': ((34, 64, 114), (66, 118, 184), (112, 172, 226), (182, 216, 244)),
        'rod': ((70, 74, 84), (128, 132, 140), (184, 187, 192), (240, 234, 216)),      # a cream glint: polished metal, not paint
        'ground': ((96, 100, 110), (160, 164, 172), (212, 214, 218), (240, 234, 216)),      # the ground point, brighter
        'green': ((22, 74, 44), (44, 128, 72), (92, 176, 104), (176, 222, 170)),
    },
    'light': (0.45, 0.06, 0.93),                        # how far below a flat top's light a face turns dark and mid, and the light where bright starts
}


def rb_tu_tones(name, P, ramp, glint=None):
    light = Vector(SUN_DIR).normalized(); flat = light.z; d, m, b = P['light']; b = glint or b
    return rb_stepped(name, 'rb_lit', [0.5 + 0.5 * t for t in (flat - d, flat - m, b)], ramp)


def rb_tu_lit(ob, P):
    """Its light, for its stepped tones, and dots where it turns from the light."""
    light = Vector(SUN_DIR).normalized(); flat = light.z; d, m, b = P['light']; ob.data.update()
    value = ob.data.attributes.new('rb_lit', 'FLOAT', 'POINT')
    for v in ob.data.vertices:
        value.data[v.index].value = 0.5 + 0.5 * v.normal.dot(light)
    shade = {v.index: v.normal.dot(light) for v in ob.data.vertices}
    rb_shaded(ob, lambda p: 1.0); clear = ob.data.attributes['icon_stipple_clear'].data
    for poly in ob.data.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            s_ = shade[vi]; clear[li].value = 1.0 if s_ > flat - m else 0.88 - 0.42 * max(0.0, min(1.0, (flat - m - s_) / 0.9))


def rb_tu_closed(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free()


def rb_tu_bar(K, name, frame, label, S, P):
    """A rough crystal bar, its nodules fused on, lying on the ground, with specks of heat-tint colour on some crystals."""
    from mathutils import Euler
    B = P['bar']; (L, W, H) = S['size']; W, H = W / 2, H / 2; n, m = B['grid']; e = B['ends']; q = B['square']
    import random; rng = random.Random(S['seed']); o, ax, ay, Z = frame
    waves = [(rng.uniform(2, 9), rng.uniform(1, 3), rng.uniform(0, 6.3)) for _ in range(5)]
    pits = [(rng.uniform(0.03, 0.97) * L - L / 2, math.radians(rng.uniform(-20, 160))) for _ in range(B['pits'][0])]
    sp = lambda c: math.copysign(abs(c) ** q, c)
    vs = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n; k = 1.0 if abs(x) < L / 2 - e else max(0.40, math.sqrt(max(0.0, 1 - ((abs(x) - (L / 2 - e)) / e) ** 2)))      # blunt: a flat-ish cap, not a point
        for j in range(m):
            u = 2 * math.pi * j / m; r = 1 + B['wave'] * sum(math.sin(a * x + b * u + p) for a, b, p in waves) / 2.5
            for px, pu in pits:
                d2 = ((x - px) ** 2 + (W * math.atan2(math.sin(u - pu), math.cos(u - pu))) ** 2) / B['pits'][1] ** 2
                r -= B['pits'][2] / W * math.exp(-d2)
            end = 0.0 if k >= 1 else (1 - k) * 0.04 * math.sin(3 * u + x * 7)      # its blunt ends a little uneven
            vs.append(Vector((x + math.copysign(end, x), W * sp(math.cos(u)) * r * k, H * sp(math.sin(u)) * r * k)))
    vs += [Vector((-L / 2 - 0.02, 0, 0)), Vector((L / 2 + 0.02, 0, 0))]; a0, a1 = len(vs) - 2, len(vs) - 1
    fs = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]
    fs += [(a0, (j + 1) % m, j) for j in range(m)] + [(a1, n * m + j, n * m + (j + 1) % m) for j in range(m)]
    low = min(v.z for v in vs) + 0.015; place = lambda p: o + ax * p.x + ay * p.y + Z * (max(p.z, low) - low)      # its underside flattened a hair, so it lies on it
    bar = mesh(K, name, [tuple(place(p)) for p in vs], fs, rb_tone('metal_nickel', 1), False); bar['part_label'] = label; noink(bar); rb_tu_closed(bar)
    # Its tones by the light, made first so the crystals carry their own through the fuse.
    T = P['tones']; hues, carry, facets = B['specks']; mats = {k: rb_tu_tones('%s_%s' % (name, k), P, T[k], B['glint']) for k in (S['body'],) + tuple(hues)}
    bar.data.materials.clear(); bar.data.materials.append(mats[S['body']])
    # Crystal nodules: small faceted crystals clustered on its surface, fused into it.
    side = lambda x, u: (Vector((x, W * sp(math.cos(u)), H * sp(math.sin(u)))), Vector((0.0, math.cos(u) / W, math.sin(u) / H)).normalized())
    (s0, s1), (c0, c1), (d0, d1) = B['cluster']
    for _ in range(S['nodules']):
        t, deg, size, count = rng.uniform(0.04, 0.96), rng.uniform(d0, d1), rng.uniform(s0, s1), rng.randint(c0, c1)
        p, nrm = side(-L / 2 + L * t, math.radians(deg))
        for c in range(count):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=0, radius=size * B['crystal'] * rng.uniform(0.7, 1.15))      # angular crystals
            stretch = Vector((rng.uniform(0.8, 1.5), rng.uniform(0.8, 1.2), rng.uniform(0.8, 1.2))); turn_ = Euler((rng.uniform(0, 3.1), rng.uniform(0, 3.1), rng.uniform(0, 3.1))).to_matrix()
            for v in bm.verts:
                v.co = turn_ @ Vector((v.co.x * stretch.x, v.co.y * stretch.y, v.co.z * stretch.z))
            jitter = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * size * 0.55; jitter -= nrm * jitter.dot(nrm)
            centre = p + nrm * size * 0.25 + jitter
            for v in bm.verts:
                v.co = place(centre + v.co)
            me = bpy.data.meshes.new('rb_tu_crystal'); bm.to_mesh(me); bm.free(); cr = bpy.data.objects.new('rb_tu_crystal', me); K.col.objects.link(cr)
            hue = rng.choice(hues) if rng.random() < carry else None; me.materials.append(mats[S['body']])      # a speck of heat-tint colour on some of its facets
            if hue:
                me.materials.append(mats[hue])
                for poly in me.polygons:
                    poly.material_index = 1 if rng.random() < facets else 0
            mod = bar.modifiers.new('fuse', 'BOOLEAN'); mod.operation = 'UNION'; mod.object = cr; mod.solver = 'MANIFOLD'; mod.material_mode = 'TRANSFER'
            bpy.context.view_layer.objects.active = bar; bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cr); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(bar.data); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:]); bm.to_mesh(bar.data); bm.free()      # slivers the fuse leaves
    rb_tu_closed(bar); low = min(v.co.z for v in bar.data.vertices)      # it rests on whatever is lowest, crystals and all
    for v in bar.data.vertices:
        v.co.z -= low
    rb_tu_lit(bar, P)
    return bar


def rb_tu_electrode(K, name, frame, label, P):
    """A TIG welding electrode lying on the ground: a round rod with its end painted green and the other end
    ground to a point."""
    E = P['electrodes']; o, ax, ay, Z = frame; L, R = E['long'], E['radius']; ring = 24
    prof = [(0.0, 0.0), (0.0, R * 0.75)] + [(R * 0.25 * (1 - math.cos(math.pi / 2 * k / 4)), R * (0.75 + 0.25 * math.sin(math.pi / 2 * k / 4))) for k in range(1, 5)]
    xs = [R * 0.25 + (L - E['cone'] - R * 0.25) * k / 40 for k in range(41)]
    prof += [(x, R) for x in xs] + [(L - E['cone'] + E['cone'] * k / 16, E['point'] + (R - E['point']) * (1 - k / 16)) for k in range(1, 17)] + [(L, 0.0)]
    vs, fs, rows = [], [], []
    for x, r in prof:
        if r == 0.0:
            rows.append([len(vs)]); vs.append(Vector((x - L / 2, 0.0, R)))
        else:
            rows.append(list(range(len(vs), len(vs) + ring)))
            vs += [Vector((x - L / 2, r * math.cos(2 * math.pi * j / ring), R + r * math.sin(2 * math.pi * j / ring))) for j in range(ring)]
    for a, b in zip(rows, rows[1:]):
        if len(a) == 1:
            fs += [(a[0], b[(j + 1) % ring], b[j]) for j in range(ring)]
        elif len(b) == 1:
            fs += [(a[j], a[(j + 1) % ring], b[0]) for j in range(ring)]
        else:
            fs += [(a[j], a[(j + 1) % ring], b[(j + 1) % ring], b[j]) for j in range(ring)]
    rod = mesh(K, name, [tuple(o + ax * p.x + ay * p.y + Z * p.z) for p in vs], fs, rb_tone('metal_nickel', 1), False); rod['part_label'] = label; noink(rod); rb_tu_closed(rod)
    names = ('green', 'rod', 'ground'); rod.data.materials.clear()
    for k in names:
        rod.data.materials.append(rb_tu_tones('%s_%s' % (name, k), P, P['tones'][k], E['glint']))
    rb_tu_lit(rod, P)
    for poly in rod.data.polygons:
        x = (poly.center - o).dot(ax) + L / 2
        poly.material_index = 0 if x < E['band'] else 2 if x > L - E['cone'] else 1
    return rod


def rb_tungsten(K, metal, P=RB_TUNGSTEN, form=None):
    P = dict(P, form=form or P['form']); Z = Vector((0.0, 0.0, 1.0)); flat = lambda v: Vector((v.x, v.y, 0.0)).normalized(); T, Rh = flat(RB_VIEW['back']), flat(RB_VIEW['right'])
    axis = lambda deg: (Rh * math.cos(math.radians(deg)) - T * math.sin(math.radians(deg))).normalized()      # T points toward us
    hosts, L = [], {}
    if P['form'] == 'bars':
        ax = axis(P['bars_turn']); ay = Z.cross(ax).normalized()
        for k, S in enumerate(P['bars']):
            o = ay * S['across'] + ax * S['along']; L['bar_%d' % k] = k + 1
            bar = rb_tu_bar(K, 'rb_tu_bar_%d' % k, (o, ax, ay, Z), k + 1, S, P)
            away = ay * (1 if S['across'] >= 0 else -1); moved = 0
            while any(rb_mg_tree(bar).overlap(rb_mg_tree(bpy.data.objects[h])) for h in hosts):      # slid sideways, clear of the crystals on the bar beside it
                for v in bar.data.vertices:
                    v.co += away * 0.005
                moved += 1
            print('RESULT tungsten bar %d slid apart %.3f' % (k, moved * 0.005)); hosts.append(bar.name)
    else:                                               # fanned out from their points, at the lower left, toward their green ends
        E = P['electrodes']; n = E['count']; ax0 = axis(P['turn']); ay0 = Z.cross(ax0).normalized()
        for k in range(n):
            f = k - (n - 1) / 2; ax = -axis(P['turn'] + f * E['spread']); ay = Z.cross(ax).normalized()      # its point (its +x) toward the lower left
            tip = ay0 * f * E['apart']; o = tip - ax * (E['long'] / 2)      # its point is here, side by side with the others'
            L['rod_%d' % k] = k + 1; hosts.append(rb_tu_electrode(K, 'rb_tu_rod_%d' % k, (o, ax, ay, Z), k + 1, P).name)
    return {'hosts': hosts, 'labels': L, 'P': {'form': P['form'], 'turn': P['turn']}}
