# The beer can and the mug (Beer), after the AI icon: a green drinks can, opened, standing behind a panelled glass
# beer mug with a thick base and a D handle, full of beer under a head of foam that mounds over the rim and spills a
# little over its front. The can is Carbonated Beverage's (rb_soda_can), taller and opened: its mouth shows dark in
# front of the ring pull. Glass is a solid shell with the beer drawn in front of it, as for the soda bottles; the
# mug's eight concave panels show through the beer as rounded panels with their shaded inner wall. Lengths are in the
# can's diameter (D = 1); heights and radii are read off the AI icon. The can is a quarter shorter than in the AI icon
# (owner), so to fill the frame the mug stands a little further left and is turned, its handle pointing back to the
# right; its foot only just clears the can. The foam mounds a little lower over the rim than in the AI icon.
RB_BEER = {
    'can': {
        'at': (0.0, 0.0), 'scale': 1.0, 'paint': 'can_green',
        # Carbonated Beverage's can, its wall 0.3 D taller: 1.8 D in all (owner: a quarter shorter than the AI icon's 2.4)
        'body': ((0.0, 0.03), (0.372, 0.0), (0.388, 0.0), (0.405, 0.008), (0.432, 0.028), (0.468, 0.058), (0.493, 0.088),
                 (0.500, 0.11), (0.500, 1.63), (0.497, 1.66), (0.486, 1.69), (0.463, 1.72), (0.442, 1.745), (0.434, 1.756),
                 (0.0, 1.7)),
        'bare': 0.09,
        'lid': ((0.0, 1.74), (0.433, 1.752), (0.441, 1.762), (0.443, 1.778), (0.437, 1.789), (0.425, 1.793), (0.414, 1.788), (0.409, 1.775),
                (0.404, 1.752), (0.398, 1.746), (0.390, 1.749), (0.385, 1.755), (0.0, 1.758)),
        'shade': (30.0, 90.0),
        # light down the paint, wider where it turns in at the neck, and on the bare bottom: (degrees to screen left, heights, colour)
        'strips': (((38.0, 54.0), (0.12, 1.63), 'can_green_glint'), ((36.0, 58.0), (1.63, 1.71), 'can_green_glint'),
                   ((34.0, 42.0), (0.015, 0.075), 'cream_print')),
        'tab': {'size': (0.30, 0.15), 'heading': 50.0, 'rivet': -0.06, 'holes': ((0.075, 0.105, 0.062), (-0.045, 0.05, 0.034)),
                'mouth': (0.14, 0.16, 0.24)},     # the mouth: its centre's distance from the lid's centre toward the tab's nose; length; width
    },
    'mug': {
        'at': (0.68, -0.922),                         # moved in from the AI icon's (0.78, -0.84), the same distance from the can, to fill the frame
        'outer': ((0.555, 0.0), (0.585, 0.006), (0.606, 0.022), (0.617, 0.045), (0.620, 0.075), (0.618, 0.14), (0.608, 0.26),
                  (0.596, 0.42), (0.590, 0.67), (0.582, 1.00), (0.578, 1.30), (0.578, 1.455), (0.572, 1.475), (0.560, 1.482)),
        'rim': (0.548, 1.482), 'band': 0.065, 'wall': 0.006, 'base': 0.26,      # the rim's inside edge; the glass of the plain band at the top; elsewhere; the base
        'level': 1.267, 'band_from': (1.19, 1.23),        # the beer's top, under the head; where the wall thickens into the plain band
        'panels': {'n': 8, 'z': (0.29, 1.195), 'ridge': 0.018, 'corner': 0.14,
                   # (degrees to screen right of the panel's middle, its shaded wall's widths: left, right, top, bottom)
                   'show': ((-45.0, 0.080, 0.0, 0.05, 0.05), (0.0, 0.031, 0.0, 0.053, 0.053), (45.0, 0.148, 0.085, 0.06, 0.05))},
        'handle': {'r': 0.115, 'top': 1.28, 'bottom': 0.36, 'reach': 0.96, 'corner': (0.24, 0.30), 'from': 0.52, 'turn': 30.0},     # tube radius; heights of its top and bottom arms; reach; corner radii, top and bottom; where it leaves the wall
        # the head: squashed about the rim to mound lower than in the AI icon; the toon steps (shade below; lit above, on
        # the first lobe only); a cake filling the rim and swelling a little over it; the lobes on it, cut at
        # the rim, but for the last, which spills over the front of the rim
        'foam': {'squash': 0.85, 'tones': (0.66,), 'lit_tones': (0.66, 0.975),
                 'cake': ((0.0, 1.47), (0.548, 1.47), (0.575, 1.485), (0.594, 1.505), (0.598, 1.525), (0.575, 1.545), (0.50, 1.56), (0.0, 1.565)),
                 # lobes: (x, y, z, radius), x and y from the mug's axis
                 'lobes': ((-0.29, -0.10, 1.65, 0.30), (0.07, 0.08, 1.79, 0.30), (0.43, 0.0, 1.69, 0.245), (0.14, -0.28, 1.62, 0.24),
                           (-0.36, -0.45, 1.53, 0.11))},
    },
}


def rb_beer_rounded(u0, u1, v0, v1, cr, n=8):
    cr = min(cr, (u1 - u0) / 2, (v1 - v0) / 2); pts = []
    for (cu, cv), a0 in (((u1 - cr, v0 + cr), -90), ((u1 - cr, v1 - cr), 0), ((u0 + cr, v1 - cr), 90), ((u0 + cr, v0 + cr), 180)):
        pts += [(cu + cr * math.cos(math.radians(a0 + 90 * k / n)), cv + cr * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return pts


def rb_beer_mug(K, name, M, label, hosts):
    c = M['at']; f = RB_VIEW['facing']

    def keep(ob, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    outer = list(M['outer']); radius = rb_profile_radius(outer)
    b0, b1 = M['band_from']; zb, zl, top = M['base'], M['level'], M['rim'][1]
    thick = lambda z: M['wall'] + (M['band'] - M['wall']) * min(1.0, max(0.0, (z - b0) / (b1 - b0)))
    wet = lambda z: radius(z) - thick(z)
    # The glass: a cup with a thick base, the plain band at the top thicker than the panelled wall.
    inner = [(wet(z), z) for z in (top - 0.02 - (top - 0.02 - zb - 0.06) * k / 40 for k in range(41))]
    cup = [(0.0, 0.0)] + outer + [M['rim']] + inner + [(wet(zb + 0.06) - 0.06, zb), (0.0, zb)]
    ob = pw_lathe_z(K, name, cup, rb_flat('beer_glass'), c, 160)
    ob.data.materials.append(rb_flat('beer_glass_dark'))
    for poly in ob.data.polygons:
        if poly.center.z < zb - 0.005:
            poly.material_index = 1
    keep(ob, 50)
    # The beer, seen through the glass and drawn in front of it; the head inside the glass above it.
    prof = [(0.0, zb + 0.004)] + [(wet(z) - 0.002, z) for z in (zb + 0.004 + (top - 0.024 - zb - 0.004) * k / 80 for k in range(81))]
    ob = pw_lathe_z(K, name + '_beer', prof + [(0.0, top - 0.024)], rb_flat('beer_ridge'), c, 160)
    ob.data.materials.append(rb_flat('foam_glass'))
    for poly in ob.data.polygons:
        if poly.center.z > zl:
            poly.material_index = 1
    keep(ob, 40); rb_toward(ob, 1.2)
    beer = lambda z: wet(z) - 0.002
    rb_soda_strip(K, name + '_beer_top', beer, c, (-90.0, 90.0), (1.22, zl), label, 1.202, rb_flat('beer_top_band'), n=60, m=4)
    # The panels: eight concave ovals cut into the wall, seen through the beer, each with its shaded inner wall.
    Pn = M['panels']; R0 = 0.58; half = math.radians(180.0 / Pn['n']) * R0 - Pn['ridge']; (v0, v1) = Pn['z']

    def on(lift):
        def w(u, v):
            th = f + u / R0; rr = beer(v) + lift
            return Vector((c[0] + rr * math.sin(th), c[1] - rr * math.cos(th), v))
        return w
    for k, (mid, l_, r_, t_, b_) in enumerate(Pn['show']):
        u = math.radians(mid) * R0
        rb_toward(rb_print(K, '%s_panel_%d' % (name, k), rb_beer_rounded(u - half, u + half, v0, v1, Pn['corner']), on(0.002),
                           rb_flat('beer_panel_dark'), label, max_edge=0.02), 1.204)
        rb_toward(rb_print(K, '%s_panel_in_%d' % (name, k), rb_beer_rounded(u - half + l_, u + half - r_, v0 + b_, v1 - t_, Pn['corner'] * 0.8),
                           on(0.003), rb_flat('beer_orange'), label, max_edge=0.02), 1.206)
    rb_soda_strip(K, name + '_beer_glint', beer, c, (-49.0, -39.0), (0.40, 1.08), label, 1.25, rb_flat('beer_glint'), n=8, m=30)
    # The light on the glass: down the plain band at the top (in front of the head inside), the lip, the walls' edges.
    for k, (a0, a1, z0, z1) in enumerate(((-48.0, -34.0, 1.20, 1.45), (43.0, 54.0, 1.22, 1.45))):
        rb_soda_strip(K, '%s_band_light_%d' % (name, k), beer, c, (a0, a1), (z0, z1), label, 1.25, rb_flat('cream_print'), n=8, m=20)
    rb_soda_strip(K, name + '_lip', radius, c, (-90.0, 90.0), (1.452, 1.472), label, 0.02, rb_flat('cream_print'), n=60, m=2)
    rb_soda_strip(K, name + '_band_left', radius, c, (-90.0, -72.0), (1.20, 1.45), label, 0.02, rb_flat('cream_print'), n=6, m=20)
    rb_soda_strip(K, name + '_band_right', radius, c, (62.0, 78.0), (1.20, 1.45), label, 0.02, rb_flat('beer_glass_dark'), n=6, m=20)
    rb_soda_strip(K, name + '_band_right_edge', radius, c, (78.0, 90.0), (1.20, 1.45), label, 0.02, rb_flat('cream_print'), n=6, m=20)
    # The thick base: the light coming through it, its glints, the beer's colour caught at its edges, its rims.
    R = 0.61; wrap = lambda u, v: Vector((c[0] + (radius(v) + 0.003) * math.sin(f + u / R), c[1] - (radius(v) + 0.003) * math.cos(f + u / R), v))
    rb_toward(rb_print(K, name + '_base_light', rb_beer_rounded(math.radians(-28.0) * R, math.radians(40.0) * R, 0.075, 0.20, 0.06), wrap,
                       rb_flat('beer_base_light'), label, max_edge=0.02), 0.02)
    for k, (a0, a1, z0, z1, colour) in enumerate(((-55.0, -42.0, 0.04, 0.21, 'cream_print'), (38.0, 48.0, 0.04, 0.21, 'cream_print'),
                                                  (-80.0, -72.0, 0.04, 0.22, 'beer_ridge'), (76.0, 84.0, 0.04, 0.22, 'beer_top_band'),
                                                  (-85.0, 85.0, 0.238, 0.256, 'cream_print'), (-85.0, 85.0, 0.012, 0.038, 'cream_print'))):
        rb_soda_strip(K, '%s_base_%d' % (name, k), radius, c, (a0, a1), (z0, z1), label, 0.021, rb_flat(colour), n=40, m=6)
    # The handle: a thick glass D, fixed under the rim and above the base, a cream light along its outer side.
    H = M['handle']; rt, zt, zb_, x1, (c1, c2), x0 = H['r'], H['top'], H['bottom'], H['reach'], H['corner'], H['from']
    arc = lambda cx, cz, cr, a0, a1: [(cx + cr * math.cos(math.radians(a0 + (a1 - a0) * k / 12)), cz + cr * math.sin(math.radians(a0 + (a1 - a0) * k / 12))) for k in range(13)]
    path = [(x0 + (x1 - c1 - x0) * k / 6, zt) for k in range(6)] + arc(x1 - c1, zt - c1, c1, 90.0, 0.0) + \
           [(x1, zt - c1 - (zt - zb_ - c1 - c2) * k / 6) for k in range(1, 6)] + arc(x1 - c2, zb_ + c2, c2, 0.0, -90.0) + \
           [(x1 - c2 - (x1 - c2 - x0) * k / 6, zb_) for k in range(1, 7)]
    tn = math.radians(H.get('turn', 0.0))             # the mug is turned: its handle points this far round toward the back
    turn = lambda x, y: (c[0] + x * math.cos(tn) - y * math.sin(tn), c[1] + x * math.sin(tn) + y * math.cos(tn))
    keep(K.sweep(name + '_handle', [(*turn(x, 0.0), z) for x, z in path], rt, rb_flat('beer_glass'), seg=24), 60)
    # its light: a band along the side away from the hole, on the face toward the camera
    pts = [Vector((x, 0.0, z)) for x, z in path]; normals = []
    for i in range(len(pts)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); normals.append(Vector((t.z, 0.0, -t.x)))
    centre = Vector((x1 - (c1 + c2) / 2, 0.0, (zt + zb_) / 2))
    normals = [nv if nv.dot(p - centre) > 0 else -nv for nv, p in zip(normals, pts)]
    d0, d1 = 0.012, 0.06; lift = lambda d: -(math.sqrt(max(rt * rt - d * d, 0.0)) + 0.004)
    outline = [p + nv * d0 for p, nv in zip(pts[1:-1], normals[1:-1])] + [p + nv * d1 for p, nv in zip(pts[1:-1], normals[1:-1])][::-1]
    ds = [d0] * (len(pts) - 2) + [d1] * (len(pts) - 2)
    vs = [(*turn(q.x, lift(d)), q.z) for q, d in zip(outline, ds)]
    n_ = len(pts) - 2
    faces = [(i, i + 1, 2 * n_ - 2 - i, 2 * n_ - 1 - i) for i in range(n_ - 1)]
    streak = mesh(K, name + '_handle_light', vs, faces, rb_flat('cream_print'), False)
    noink(streak); pw_clean_water(streak); streak['part_label'] = label; streak.pass_index = 73


def rb_beer_foam(K, name, M, label, hosts):
    c = M['at']; F = M['foam']; sq = F['squash']; z0 = M['rim'][1]; ramp = [rb_lin(t) for t in RB_PALETTE['foam']['ramp']]
    # mostly the foam's mid tone, as in the AI icon: shade only under each lobe, the lit tone only where the light falls square
    foam = pw_toon_rgb('rb_foam_soft', ((F['tones'][0], ramp[0]), (9.0, ramp[1])))
    foam_lit = pw_toon_rgb('rb_foam_lit', ((F['lit_tones'][0], ramp[0]), (F['lit_tones'][1], ramp[1]), (9.0, ramp[2])))
    before = set(K.col.objects)

    def keep(ob, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    keep(pw_lathe_z(K, name, [(r, z0 + (z - z0) * sq) for r, z in F['cake']], foam, c, 128), 50)
    last = len(F['lobes']) - 1
    for k, (x, y, z, r) in enumerate(F['lobes']):
        zc = z0 + (z - z0) * sq; cut = -r * sq if k == last else max(-r * sq, z0 - zc)
        t0 = math.acos(max(-1.0, cut / (r * sq)))
        prof = [(0.0, cut)] + [(r * math.sin(t0 - t0 * j / 24), r * sq * math.cos(t0 - t0 * j / 24)) for j in range(25)]
        if prof[1][0] < 1e-6:
            prof = prof[1:]
        ob = pw_lathe_z(K, '%s_lobe_%d' % (name, k), prof, foam_lit if k == 0 else foam, (0.0, 0.0), 64)
        for v in ob.data.vertices:
            v.co += Vector((c[0] + x, c[1] + y, zc))
        keep(ob, 50)
    return set(K.col.objects) - before


def rb_beer(K, P=RB_BEER):
    L = {'can': 1, 'lid': 2, 'mug': 3, 'foam': 4}; hosts = []
    rb_soda_can(K, 'rb_beer_can', P['can'], L, hosts)
    if globals().get('RB_CARGO'):
        return {'hosts': hosts, 'labels': L, 'P': {}}
    before = set(K.col.objects)
    rb_beer_mug(K, 'rb_beer_mug', P['mug'], L['mug'], hosts)
    for ob in rb_beer_foam(K, 'rb_beer_foam', P['mug'], L['foam'], hosts):     # over the rim, in front of the beer and the head inside
        rb_toward(ob, 2.5)
    return {'hosts': hosts, 'labels': L, 'P': {k: P[k]['at'] for k in P}}
