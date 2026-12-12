# The soda bottles and the can (Carbonated Beverage), after the AI icon: a stubby glass bottle of orange soda with a
# waisted body, a taller bottle of clear soda with a long sloping shoulder, both of pale green glass under crown caps
# (cream, teal), and a red drinks can standing in front between them, a cream band wound round it and a ring pull on
# its lid. Glass is a solid shell with the soda drawn in front of it, as for Milk and Vinegar; the crown caps are
# Milk's, with their 21 pleats. Lengths are in the orange bottle's diameter (D = 1); each profile is (radius, height)
# in its own object's diameter, read off the AI icon, and scaled by 'scale'. The AI icon draws the can from higher up
# than the bottles (about 23 degrees against 10-13); here all three share the head-on camera, so the can's lid shows
# as a thin ellipse. Placed from where their feet stand in the AI icon: nothing touches.
RB_SODA = {
    'orange': {
        'at': (0.0, 0.0), 'scale': 1.0, 'foot': 0.07,
        'side': ((0.500, 0.07), (0.512, 0.13), (0.516, 0.19), (0.513, 0.24), (0.502, 0.30), (0.484, 0.36), (0.471, 0.41),
                 (0.467, 0.47), (0.467, 1.02), (0.471, 1.08), (0.486, 1.15), (0.498, 1.22), (0.504, 1.29), (0.500, 1.36),
                 (0.490, 1.42), (0.474, 1.48), (0.452, 1.53), (0.424, 1.58), (0.396, 1.63), (0.370, 1.67), (0.345, 1.72),
                 (0.322, 1.79), (0.302, 1.86), (0.285, 1.93), (0.268, 2.00), (0.256, 2.05), (0.251, 2.10)),
        'lip': ((0.278, 2.125), (0.284, 2.15), (0.284, 2.18), (0.270, 2.20), (0.262, 2.30), (0.262, 2.36)),
        'cap': {'z': (2.21, 2.40), 'r': (0.325, 0.305), 'shade': 7.0},
        'wall': 0.006, 'base': 0.006, 'level': 1.79,
        'liquid': 'soda_orange', 'glint': 'soda_orange_glint',
        # where the AI icon's shade starts, in degrees to screen right, by height; beyond 'rim' the soda is lit again
        'shade': ((0.0, 0.0), (1.10, 4.0), (1.45, 28.0), (2.2, 30.0)), 'rim': 62.0,
        'lights': (((20.0, 38.0), (1.30, None)), ((41.0, 47.0), (0.12, 1.25))),
        'glass': {'light': (22.0, 45.0), 'shade': (38.0, 56.0)},
        'foot_band': (0.07, None),
        'cap_colour': 'cap_cream',
    },
    'clear': {
        'at': (1.209, 0.31), 'scale': 1.066, 'foot': 0.10,
        'side': ((0.500, 0.10), (0.500, 1.45), (0.496, 1.51), (0.492, 1.55), (0.485, 1.60), (0.477, 1.664), (0.462, 1.726),
                 (0.446, 1.789), (0.430, 1.84), (0.413, 1.89), (0.394, 1.94), (0.374, 1.99), (0.354, 2.05), (0.335, 2.10),
                 (0.312, 2.164), (0.288, 2.226), (0.265, 2.289), (0.246, 2.351), (0.231, 2.414), (0.221, 2.48), (0.214, 2.54),
                 (0.210, 2.60), (0.209, 2.66)),
        'lip': ((0.232, 2.695), (0.240, 2.72), (0.240, 2.76), (0.228, 2.78), (0.222, 2.88), (0.222, 2.94)),
        'cap': {'z': (2.79, 2.98), 'r': (0.282, 0.265), 'shade': 25.0},
        'wall': 0.006, 'base': 0.17, 'level': 1.894,
        'liquid': 'soda_clear', 'glint': 'cream_print',
        'shade': ((0.0, 42.0), (1.45, 42.0), (1.75, 36.0), (2.2, 36.0)), 'rim': 62.0,
        'lights': (((31.0, 44.0), (0.30, None)),),
        'glass': {'light': (31.0, 44.0), 'shade': (36.0, 55.0)},
        'foot_line': (0.045, 0.085),                     # the edge of the thick base, seen through the glass
        'meniscus': 'soda_clear_edge',                   # the far edge of the soda's top, against the glass
        'bubbles': ((0.0725, 1.779, 0.067), (0.0096, 1.439, 0.106), (0.161, 1.185, 0.069)),      # (u, height, radius)
        'cap_colour': 'cap_soda_teal',
    },
    'can': {
        'at': (0.598, -1.03), 'scale': 0.975,
        # a mini can (1.5 D tall): the bare drawn bottom, the painted wall, the necked-in top under the seamed lid
        'body': ((0.0, 0.03), (0.372, 0.0), (0.388, 0.0), (0.405, 0.008), (0.432, 0.028), (0.468, 0.058), (0.493, 0.088),
                 (0.500, 0.11), (0.500, 1.33), (0.497, 1.36), (0.486, 1.39), (0.463, 1.42), (0.442, 1.445), (0.434, 1.456),
                 (0.0, 1.40)),
        'bare': 0.072,                                   # the bottom is bare aluminium up to here
        'lid': ((0.0, 1.44), (0.433, 1.452), (0.441, 1.462), (0.443, 1.478), (0.437, 1.489), (0.425, 1.493), (0.414, 1.488), (0.409, 1.475),
                (0.404, 1.452), (0.398, 1.446), (0.390, 1.449), (0.385, 1.455), (0.0, 1.458)),
        'shade': (34.0, 61.0),                           # degrees to screen right: the shade, then the lit rim
        'lights': {'above': (33.0, 51.0), 'below': (33.0, 51.0), 'flare': ((21.0, 54.0), (1.35, 1.40))},
        # the band: (degrees to screen right, bottom, top), read off the AI icon; its shade starts with the paint's
        'band': ((-95.0, 0.25, 0.43), (-67.6, 0.438, 0.63), (-55.4, 0.532, 0.742), (-46.3, 0.604, 0.814), (-38.5, 0.651, 0.861),
                 (-31.4, 0.693, 0.903), (-24.8, 0.723, 0.933), (-18.6, 0.75, 0.96), (-12.6, 0.774, 0.984), (-6.8, 0.787, 1.006),
                 (-1.0, 0.807, 1.026), (4.8, 0.815, 1.043), (10.7, 0.83, 1.058), (16.6, 0.843, 1.072), (22.7, 0.845, 1.082),
                 (29.2, 0.862, 1.099), (36.0, 0.866, 1.113), (43.6, 0.876, 1.122), (52.2, 0.889, 1.135), (63.0, 0.901, 1.156),
                 (95.0, 0.93, 1.19)),
        # the ring pull: its rivet at the lid's centre, pointing back and to the right; (length, width), heading in degrees
        'tab': {'size': (0.30, 0.15), 'heading': 25.0, 'rivet': -0.06, 'holes': ((0.075, 0.105, 0.062), (-0.045, 0.05, 0.034))},
    },
}


def rb_soda_strip(K, name, radius, c, a_right, z, label, distance, mat, n=12, m=40):
    """A flat band on an upright round surface between two angles to screen right, each a number or a function of height."""
    f = lambda a, zz: a(zz) if callable(a) else a
    vs = []
    for j in range(m + 1):
        zz = z[0] + (z[1] - z[0]) * j / m; r = radius(zz) + 0.002
        a0, a1 = f(a_right[0], zz), f(a_right[1], zz)
        for i in range(n + 1):
            a = RB_VIEW['facing'] + math.radians(a0 + (a1 - a0) * i / n)
            vs.append((c[0] + r * math.sin(a), c[1] - r * math.cos(a), zz))
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    ob = mesh(K, name, vs, fs, mat, False); pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
    return rb_toward(ob, distance)


def rb_soda_table(rows):
    """Piecewise-linear f(x) through (x, y) rows."""
    def f(x):
        for (x0, y0), (x1, y1) in zip(rows, rows[1:]):
            if x <= x1:
                return y0 + (y1 - y0) * max(0.0, (x - x0)) / (x1 - x0)
        return rows[-1][1]
    return f


def rb_soda_disc(u, v, r, n=40):
    return [(u + r * math.cos(2 * math.pi * j / n), v + r * math.sin(2 * math.pi * j / n)) for j in range(n)]


def rb_soda_crescent(u, v, r, du, dv, n=60):
    """The part of the disc (u, v, r) outside the same disc moved by (du, dv)."""
    inside = lambda p, cu, cv: (p[0] - cu) ** 2 + (p[1] - cv) ** 2 < r * r
    ring = [(u + r * math.cos(2 * math.pi * j / n), v + r * math.sin(2 * math.pi * j / n)) for j in range(n)]
    keep = [not inside(p, u + du, v + dv) for p in ring]
    start = next(j for j in range(n) if keep[j] and not keep[j - 1])
    outer = []
    for k in range(n):
        j = (start + k) % n
        if not keep[j]:
            break
        outer.append(ring[j])
    a0 = math.atan2(outer[-1][1] - v - dv, outer[-1][0] - u - du); a1 = math.atan2(outer[0][1] - v - dv, outer[0][0] - u - du)
    if a1 > a0:
        a1 -= 2 * math.pi
    inner = [(u + du + r * math.cos(a0 + (a1 - a0) * k / 20), v + dv + r * math.sin(a0 + (a1 - a0) * k / 20)) for k in range(1, 20)]
    return outer + inner


def rb_crown_cap(K, name, c, C, colour, label, hosts, keep):
    """Milk's crown cap: a flared skirt with its 21 pleats folded down over the lip (ink folds), a flat top, a shade
    down its skirt and a cream glint along the top's front left edge."""
    (z0, z1), (r0, r1) = C['z'], C['r']
    keep(pw_lathe_z(K, name, [(0.0, z0), (r0, z0), (r1 + 0.004, z0 + (z1 - z0) * 0.55), (r1, z1 - 0.022), (r1 - 0.022, z1), (0.0, z1 + 0.006)],
                    pw_flat('rb_%s_lit' % colour, rb_lin(RB_PALETTE[colour]['ramp'][1])), c, 160), label, 45)
    rr = lambda z: r0 + (r1 + 0.004 - r0) * min(1.0, max(0.0, (z - z0) / ((z1 - z0) * 0.55)))
    shade = pw_flat('rb_%s_shade' % colour, rb_lin(RB_PALETTE[colour]['ramp'][0]))
    rb_soda_strip(K, name + '_shade', rr, c, (C['shade'], 90.0), (z0 + 0.004, z0 + (z1 - z0) * 0.55), label, 0.008, shade, n=16, m=6)
    rb_soda_strip(K, name + '_shade_top', lambda z: r1 + 0.002, c, (C['shade'], 90.0), (z0 + (z1 - z0) * 0.55, z1 - 0.022), label, 0.008, shade, n=16, m=4)
    ink = rb_flat('ink_print'); fw, fh = 0.040 * r0 / 0.336, 0.095 * (z1 - z0) / 0.18
    for k in range(21):
        a = RB_VIEW['facing'] + 2 * math.pi * (k + 0.5) / 21
        if math.cos(a - RB_VIEW['facing']) < 0.05:
            continue
        w = fw / (2 * rr(z0)); e = 0.004
        pt = lambda ang, z: (c[0] + math.sin(ang) * (rr(z) + e), c[1] - math.cos(ang) * (rr(z) + e), z)
        fold = mesh(K, '%s_fold_%d' % (name, k), [pt(a - w, z0 + 0.003), pt(a + w, z0 + 0.003), pt(a, z0 + fh)], [(0, 1, 2)], ink, False)
        noink(fold); pw_clean_water(fold); fold['part_label'] = label; fold.pass_index = 73
        rb_toward(fold, 0.012)
    f = RB_VIEW['facing']
    arc = lambda rad, t: (c[0] + rad * math.sin(f + math.radians(t)), c[1] - rad * math.cos(f + math.radians(t)))
    glint = [arc(0.93 * r1, t) for t in range(-75, 1, 5)] + [arc(0.74 * r1, t) for t in range(0, -76, -5)]
    rb_print(K, name + '_glint', glint, lambda x, y: Vector((x, y, z1 + 0.008)), rb_flat('cream_print'), label, max_edge=0.02)


def rb_soda_bottle(K, name, B, label, cap_label, hosts):
    c = B['at']; s = B['scale']; q = B['foot'] * s; W, zb, zl = B['wall'] * s, B['base'] * s, B['level'] * s
    S = lambda pts: [(r * s, z * s) for r, z in pts]
    glass_m = rb_flat('soda_glass')
    flat = lambda colour: pw_flat('rb_%s_flat%d' % (colour, len(colour)), rb_lin(colour)) if isinstance(colour, tuple) else rb_flat(colour)
    lit = lambda colour: pw_flat('rb_%s_lit' % colour, rb_lin(RB_PALETTE[colour]['ramp'][1]))
    dark = lambda colour: pw_flat('rb_%s_shade' % colour, rb_lin(RB_PALETTE[colour]['ramp'][0]))

    def keep(ob, lab, smooth=40):
        ob['part_label'] = lab; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    corner = lambda rad, cr, base: [(rad - cr + cr * math.sin(math.radians(t)), base + cr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)]
    side = [tuple(p) for p in rb_smooth(S(B['side']), 6)]
    outer = [(0.0, 0.0)] + corner(side[0][0], q, 0.0)[:-1] + side + S(B['lip'])
    keep(pw_lathe_z(K, name, outer + [(0.0, outer[-1][1])], glass_m, c, 160), label, 50)
    radius = rb_profile_radius(outer)
    # The soda, seen through the glass: drawn in front of it, its top a flat lit colour.
    inner = [(0.0, zb)] + corner(radius(zb + q) - W, q * 0.7, zb) + [(radius(z) - W, z) for z in (zb + q * 0.7 + (zl - zb - q * 0.7) * k / 60 for k in range(1, 61))]
    ob = pw_lathe_z(K, name + '_soda', inner + [(0.0, zl)], rb_toon(B['liquid'], lights=(), tones=3), c, 128)
    ob.data.materials.append(rb_flat(B['liquid'] + '_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > zl - 1e-4:
            poly.material_index = 1
    keep(ob, label, 40); rb_toward(ob, 1.2)
    wet = lambda z: radius(z) - W
    shade_at = rb_soda_table([(z * s, a) for z, a in B['shade']])
    span = (zb + 0.004, zl - 0.004)
    rb_soda_strip(K, name + '_shade', wet, c, (shade_at, B['rim']), span, label, 1.202, dark(B['liquid']), n=16, m=60)
    rb_soda_strip(K, name + '_rim', wet, c, (B['rim'], 90.0), span, label, 1.203, lit(B['liquid']), n=6, m=60)
    if 'foot_band' in B:                                  # the thick glass of the foot, darker, across the front
        rb_soda_strip(K, name + '_foot_band', wet, c, (-90.0, 90.0), (zb + 0.002, B['foot_band'][0] * s), label, 1.2034, dark(B['liquid']), n=60, m=8)
    for k, (left, (z0, z1)) in enumerate(B['lights']):
        rb_soda_strip(K, name + '_light_%d' % k, wet, c, (-left[1], -left[0]), (z0 * s, (z1 * s) if z1 else zl - 0.004), label, 1.25, flat(B['glint']), n=8, m=40)
    if 'meniscus' in B:                                   # the far edge of the top, against the glass
        rt = wet(zl); f = RB_VIEW['facing']
        pt = lambda rad, t: (c[0] + rad * math.sin(f + math.radians(t)), c[1] - rad * math.cos(f + math.radians(t)))
        ring = [pt(rt - 0.003, t) for t in range(95, 266, 5)] + [pt(rt - 0.022 * s, t) for t in range(265, 94, -5)]
        rb_toward(rb_print(K, name + '_meniscus', ring, lambda x, y: Vector((x, y, zl + 0.001)), rb_flat(B['meniscus']), label, max_edge=0.02), 1.2)
    if 'bubbles' in B:                                    # bubbles rising in it: each lit, shadowed below right, with a glint
        f = RB_VIEW['facing']
        on = lambda lift: (lambda u, v: Vector((c[0] + (wet(v) + lift) * math.sin(f + u / wet(v)), c[1] - (wet(v) + lift) * math.cos(f + u / wet(v)), v)))
        for k, (u, v, r) in enumerate(B['bubbles']):
            u, v, r = u * s, v * s, r * s
            rb_toward(rb_print(K, '%s_bubble_shadow_%d' % (name, k), rb_soda_disc(u + 0.12 * r, v - 0.14 * r, r), on(0.002), rb_flat('soda_glass_shade'), label, max_edge=0.015), 1.31)
            rb_toward(rb_print(K, '%s_bubble_%d' % (name, k), rb_soda_disc(u, v, r), on(0.003), rb_flat('soda_bubble'), label, max_edge=0.015), 1.312)
            rb_toward(rb_print(K, '%s_bubble_glint_%d' % (name, k), rb_soda_crescent(u - 0.04 * r, v + 0.04 * r, 0.86 * r, 0.32 * r, -0.36 * r), on(0.004),
                               rb_flat('cream_print'), label, max_edge=0.012), 1.314)
    # The bare glass above the soda and under the cap: its light, its shade and the lit rim beyond.
    G = B['glass']; top = B['cap']['z'][0] * s - 0.006
    rb_soda_strip(K, name + '_neck_light', radius, c, (-G['light'][1], -G['light'][0]), (zl + 0.004, top), label, 0.02, rb_flat('cream_print'), n=8, m=40)
    rb_soda_strip(K, name + '_neck_shade', radius, c, (G['shade'][0], G['shade'][1]), (zl + 0.004, top), label, 0.02, rb_flat('soda_glass_shade'), n=8, m=40)
    rb_soda_strip(K, name + '_neck_rim', radius, c, (G['shade'][1], 90.0), (zl + 0.004, top), label, 0.02, rb_flat('soda_glass_rim'), n=6, m=40)
    if 'foot_line' in B:
        z0, z1 = B['foot_line']
        rb_soda_strip(K, name + '_foot_line', radius, c, (-90.0, 90.0), (z0 * s, z1 * s), label, 0.02, rb_flat('soda_glass_shade'), n=60, m=4)
    C = dict(B['cap']); C['z'] = tuple(z * s for z in C['z']); C['r'] = tuple(r * s for r in C['r'])
    rb_crown_cap(K, name + '_cap', c, C, B['cap_colour'], cap_label, hosts, keep)


def rb_soda_can(K, name, B, L, hosts):
    c = B['at']; s = B['scale']; S = lambda pts: [(r * s, z * s) for r, z in pts]

    def keep(ob, lab, smooth=40):
        ob['part_label'] = lab; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    body = S(B['body']); coat = B.get('paint', 'can_red')
    lit = pw_flat('rb_%s_lit' % coat, rb_lin(RB_PALETTE[coat]['ramp'][1])); dark = pw_flat('rb_%s_shade' % coat, rb_lin(RB_PALETTE[coat]['ramp'][0]))
    ob = pw_lathe_z(K, name, body, lit, c, 160)
    ob.data.materials.append(rb_flat('can_silver'))
    for poly in ob.data.polygons:
        if poly.center.z < B['bare'] * s:
            poly.material_index = 1
    keep(ob, L['can'], 40)
    radius = rb_profile_radius([p for p in body[1:-1]])
    paint = (B['bare'] * s + 0.003, body[-2][1] - 0.004)
    a0, a1 = B['shade']
    rb_soda_strip(K, name + '_shade', radius, c, (a0, a1), paint, L['can'], 0.010, dark, n=16, m=60)
    if a1 < 90.0:
        rb_soda_strip(K, name + '_rim', radius, c, (a1, 90.0), paint, L['can'], 0.011, lit, n=6, m=60)
    for k, ((g0, g1), (z0, z1), colour) in enumerate(B.get('strips', ())):     # plain light down the paint or the bare metal
        rb_soda_strip(K, '%s_glint_%d' % (name, k), radius, c, (-g1, -g0), (z0 * s, z1 * s), L['can'], 0.012, rb_flat(colour), n=8, m=40)
    if 'band' in B:
        rb_soda_can_band(K, name, B, L, c, s, radius, a0)
    rb_soda_can_lid(K, name, B, L, c, s, hosts, keep)


def rb_soda_can_band(K, name, B, L, c, s, radius, a0):
    # The light on the paint, broken by the band, and where it spreads round the neck.
    band = [(math.radians(a), lo * s, hi * s) for a, lo, hi in B['band']]
    at = lambda a, i: rb_soda_table([(b[0], b[i]) for b in band])(math.radians(a))
    Lt = B['lights']; mid = -(Lt['above'][0] + Lt['above'][1]) / 2
    rb_soda_strip(K, name + '_light', radius, c, (-Lt['above'][1], -Lt['above'][0]), (at(mid, 2) + 0.03, 1.34 * s), L['can'], 0.012, rb_flat('can_red_glint'), n=8, m=40)
    rb_soda_strip(K, name + '_light_low', radius, c, (-Lt['below'][1], -Lt['below'][0]), (B['bare'] * s + 0.03, at(mid, 1) - 0.03), L['can'], 0.012, rb_flat('can_red_glint_low'), n=8, m=40)
    (b0, b1), (z0, z1) = Lt['flare']
    rb_soda_strip(K, name + '_light_flare', radius, c, (-b1, -b0), (z0 * s, z1 * s), L['can'], 0.0125, rb_flat('can_red_glint'), n=12, m=8)
    # The band, wound round the can, in two pieces: lit, and in the paint's shade.
    R = 0.5 * s + 0.003
    wrap = lambda u, v: rb_wrap(R, 0.0)(u, v) + Vector((c[0], c[1], 0.0))

    def piece(t0, t1):
        ts = [t0 + (t1 - t0) * k / 60 for k in range(61)]
        lo = rb_soda_table([(b[0], b[1]) for b in band]); hi = rb_soda_table([(b[0], b[2]) for b in band])
        return [(R * t, lo(t)) for t in ts] + [(R * t, hi(t)) for t in ts[::-1]]
    rb_toward(rb_print(K, name + '_band', piece(math.radians(-95.0), math.radians(a0)), wrap, rb_flat('can_band'), L['can'], max_edge=0.02), 0.02)
    rb_toward(rb_print(K, name + '_band_shade', piece(math.radians(a0), math.radians(95.0)), wrap, rb_flat('can_band_shade'), L['can'], max_edge=0.02), 0.02)


def rb_soda_can_lid(K, name, B, L, c, s, hosts, keep):
    # The lid: the seam lit, the panel grey, the inner wall of the seam in shadow.
    lid = [(r * s, z * s) for r, z in B['lid']]
    ob = pw_lathe_z(K, name + '_lid', lid, rb_flat('can_rim'), c, 160)
    ob.data.materials.append(rb_flat('can_lid')); ob.data.materials.append(rb_flat('can_lid_dark'))
    r_in = 0.412 * s
    for poly in ob.data.polygons:
        rad = math.hypot(poly.center.x - c[0], poly.center.y - c[1])
        out = Vector((poly.center.x - c[0], poly.center.y - c[1], 0.0)).normalized().dot(poly.normal)
        if poly.normal.z > 0.6:
            poly.material_index = 0 if rad > r_in else 1
        else:
            poly.material_index = 0 if out > 0.0 else 2
    keep(ob, L['lid'], 30)
    zt = lid[-1][1] + 0.004
    T = B['tab']; ln, wd = T['size'][0] * s, T['size'][1] * s; h = math.radians(T['heading'])
    ax, ay = math.cos(h), math.sin(h); bx, by = -ay, ax; o = T['rivet'] * s + ln / 2

    def place(pts, lift):
        out = [(c[0] + (o + p) * ax + q * bx, c[1] + (o + p) * ay + q * by) for p, q in pts]
        return out, (lambda x, y: Vector((x, y, zt + lift)))
    stadium = [(-ln / 2 + wd / 2 + wd / 2 * math.cos(math.radians(t)), wd / 2 * math.sin(math.radians(t))) for t in range(90, 271, 10)] + \
              [(ln / 2 - wd / 2 + wd / 2 * math.cos(math.radians(t)), wd / 2 * math.sin(math.radians(t))) for t in range(-90, 91, 10)]
    if 'mouth' in T:                                  # an opened can: the mouth the tab's nose pushed in, in front of the rivet
        md, ml, mw = (v * s for v in T['mouth'])
        mouth = [(-md + ml / 2 * math.cos(2 * math.pi * j / 40), mw / 2 * math.sin(2 * math.pi * j / 40)) for j in range(40)]
        pts, w = place([(p - o, q) for p, q in mouth], -0.002)
        ob = rb_print(K, name + '_mouth', pts, w, rb_flat('can_mouth'), L['lid'], max_edge=0.02)
        if ob.data.polygons[0].normal.z < 0:
            ob.data.flip_normals()
    pts, w = place(stadium, 0.0)
    tab = rb_print(K, name + '_tab', pts, w, rb_flat('can_tab'), L['lid'], max_edge=0.02)
    if tab.data.polygons[0].normal.z < 0:
        tab.data.flip_normals()
    for k, (p, a, b) in enumerate(T['holes']):
        hole = [(p * s + a * s / 2 * math.cos(2 * math.pi * j / 32), b * s / 2 * math.sin(2 * math.pi * j / 32)) for j in range(32)]
        pts, w = place(hole, 0.002)
        ob = rb_print(K, '%s_tab_hole_%d' % (name, k), pts, w, rb_flat('can_lid_dark'), L['lid'], max_edge=0.02)
        if ob.data.polygons[0].normal.z < 0:
            ob.data.flip_normals()


def rb_soda(K, P=RB_SODA):
    L = {'orange': 1, 'orange_cap': 2, 'clear': 3, 'clear_cap': 4, 'can': 5, 'lid': 6}; hosts = []
    rb_soda_bottle(K, 'rb_soda_clear', P['clear'], L['clear'], L['clear_cap'], hosts)
    rb_soda_bottle(K, 'rb_soda_orange', P['orange'], L['orange'], L['orange_cap'], hosts)
    before = set(K.col.objects)
    rb_soda_can(K, 'rb_soda_can', P['can'], L, hosts)
    for ob in set(K.col.objects) - before:          # in front of both bottles and all they draw in front of their glass
        rb_toward(ob, 6.0)
    return {'hosts': hosts, 'labels': L, 'P': {k: P[k]['at'] for k in P}}
