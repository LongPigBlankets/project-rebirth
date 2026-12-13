# The water-cooler bottle (Bottled Water), after the AI icon: a big bottle of clear pale blue plastic with three moulded
# rings round its body, a round shoulder up to a short neck with a collar, and a blue ribbed cap. It is full of water
# into the shoulder. The plastic is drawn flat in the colour of the air behind it; the water is a lathe a little inside
# it, drawn in front of it (as for the soda bottles and the wine glass), and the bands on the plastic are drawn in front
# of the water. Seen through the bottle, the back of each ring shows as a darker band arching over the front one.
# Lengths are in the body's diameter (D = 1), read off the AI icon. Its rings are evenly spaced (the AI icon's are not).
# The owner asked for a thinner bottle than the AI icon's: its body is made 'taller' (in D) between the bottom ring and
# the shoulder, the rings spread evenly over it, and the shoulder, neck and cap are kept as they were.
RB_WATER_BOTTLE = {
    'foot': ((0.0, 0.0), (0.420, 0.0), (0.444, 0.002), (0.466, 0.016), (0.481, 0.035), (0.493, 0.054), (0.500, 0.075)),
    'taller': 0.33,
    'rings': (0.21, 0.6825, 1.155), 'ring': (0.10, 0.036, 0.035),        # centres; half height, how far it stands out, half its flat face
    # the shoulder from the top ring up to the neck, the neck, the collar
    'shoulder': ((0.500, 1.255), (0.495, 1.279), (0.491, 1.298), (0.486, 1.317), (0.481, 1.336), (0.474, 1.355), (0.465, 1.373),
                 (0.456, 1.392), (0.447, 1.411), (0.433, 1.430), (0.419, 1.449), (0.403, 1.468), (0.385, 1.486), (0.363, 1.505),
                 (0.338, 1.524), (0.309, 1.543), (0.272, 1.562), (0.230, 1.581), (0.200, 1.600), (0.180, 1.618), (0.168, 1.637),
                 (0.159, 1.656), (0.153, 1.675), (0.150, 1.694), (0.147, 1.713), (0.145, 1.731), (0.143, 1.750), (0.143, 1.786)),
    'collar': (0.157, 1.795, 1.850),
    'wall': 0.012, 'level': 1.43, 'meniscus': (0.016, 0.08),      # the water short of the wall; its top; the edge band in front, the band round the back
    'neck': 1.60,                       # where the neck's colour starts
    # angles to screen right, by height: where the shade and the lit rim start (in the water); the cream stripe
    'shade': ((0.0, 38.6), (1.25, 38.6), (1.43, 55.0)),
    'rim': ((0.0, 66.5), (1.25, 66.5), (1.43, 66.0)),
    'stripe': ((0.0, -51.5, -37.5), (1.27, -51.5, -37.5), (1.40, -50.0, -35.0), (1.58, -43.0, -29.0), (1.66, -50.0, -25.0),
               (1.85, -50.0, -25.0)),
    # a ring's bands, from its centre: top line, its lit top, its face, bottom line; the back of it seen through the bottle
    'ring_bands': {'top_line': (0.066, 0.082), 'light': (0.040, 0.066), 'face': (-0.060, 0.040), 'bottom_line': (-0.080, -0.060),
                   'back': (-0.047, 0.0)},
    'cap': {
        'profile': ((0.0, 1.84), (0.172, 1.84), (0.179, 1.85), (0.179, 1.995), (0.175, 2.007), (0.165, 2.014), (0.0, 2.014)),
        'light': (-55.0, -40.0), 'shade': 10.0, 'ribs': (-87.0, 24.0, 4.0), 'rib_z': (1.872, 1.985),     # first rib, spacing, width at its foot
    },
}


def rb_water_bottle_taller(P, dz):
    """The bottle with its body dz taller: the rings spread evenly, everything above the bottom ring raised by dz."""
    up = lambda z: z + dz if z > 1.0 else z
    Q = dict(P); r0, r1, r2 = P['rings']
    Q['rings'] = (r0, r1 + dz / 2, r2 + dz)
    Q['shoulder'] = tuple((r, up(z)) for r, z in P['shoulder'])
    Q['collar'] = (P['collar'][0], up(P['collar'][1]), up(P['collar'][2]))
    Q['level'], Q['neck'] = up(P['level']), up(P['neck'])
    for key in ('shade', 'rim', 'stripe'):
        Q[key] = tuple((up(row[0]),) + tuple(row[1:]) for row in P[key])
    C = dict(P['cap']); C['profile'] = tuple((r, up(z)) for r, z in C['profile']); C['rib_z'] = tuple(up(z) for z in C['rib_z'])
    Q['cap'] = C
    return Q


def rb_water_bottle_profile(P):
    """The bottle's outer profile, (r, z) from the foot up into the cap."""
    h, out, flat = P['ring']
    bump = lambda dz: 1.0 if abs(dz) <= flat else math.sin(math.pi / 2 * (h - abs(dz)) / (h - flat)) ** 0.7

    def body(z):
        for zc in P['rings']:
            if abs(z - zc) < h:
                return 0.5 + out * bump(z - zc)
        return 0.5
    prof = list(P['foot'])
    z, top = P['foot'][-1][1], P['shoulder'][0][1]
    while z < top - 1e-6:
        z = min(top, z + 0.004)
        prof.append((body(z), z))
    prof += [tuple(p) for p in rb_smooth(list(P['shoulder']), 6)][1:]
    r, z0, z1 = P['collar']
    prof += [(r, z0), (r, z1), (0.140, z1 + 0.006), (0.0, z1 + 0.006)]
    return prof


def rb_water_bottle(K, P=RB_WATER_BOTTLE):
    P = rb_water_bottle_taller(P, P['taller'])
    c = (0.0, 0.0); L = {'bottle': 1, 'cap': 2}; hosts = []; lab = L['bottle']; tan = math.tan(math.radians(10.0))

    def keep(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob

    def band(name, radius, a, z, colour, dist, n=12, m=40):
        return rb_soda_strip(K, 'rb_water_bottle_' + name, radius, c, a, z, lab, dist, rb_flat(colour), n=n, m=m)
    outer = rb_water_bottle_profile(P)
    keep(pw_lathe_z(K, 'rb_water_bottle', outer, rb_flat('bw_air'), c, 192), lab)
    radius = rb_profile_radius(outer[1:-1])
    # the water: a wall's thickness inside the plastic, up to its level
    zl, W = P['level'], P['wall']; wet = lambda z: radius(z) - W
    m0, m1 = P['meniscus']
    zs = [W + (zl - W) * k / 200 for k in range(201)]
    prof = [(0.0, W)] + [(wet(z), z) for z in zs] + [(wet(zl) - m1, zl), (0.0, zl)]
    ob = pw_lathe_z(K, 'rb_water_bottle_water', prof, rb_flat('bw_water'), c, 192)
    ob.data.materials.append(rb_flat('bw_surface')); ob.data.materials.append(rb_flat('bw_meniscus'))
    back = RB_VIEW['back']
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > zl - 1e-4:
            d = Vector((poly.center.x - c[0], poly.center.y - c[1], 0.0))
            poly.material_index = 2 if (d.length > wet(zl) - m1 - 1e-4 and d.dot(back) < 0) else 1
    keep(ob, lab); rb_toward(ob, 1.2)
    band('meniscus', wet, (-90.0, 90.0), (zl - m0, zl - 0.001), 'bw_meniscus', 1.201, n=60, m=3)
    # the deep water in and below the bottom ring
    R = P['ring_bands']; h = P['ring'][0]
    band('bottom', radius, (-90.0, 90.0), (0.004, P['rings'][0] - h + 0.02), 'bw_bottom', 1.202, n=60, m=20)
    band('bottom_light', radius, (-90.0, 90.0), (0.004, 0.022), 'bw_ring_face', 1.2025, n=60, m=6)
    # the back of each ring, seen through the bottle: on the front, it arches up the middle by twice the sag
    f = RB_VIEW['facing']
    for k, zc in enumerate(P['rings']):
        b0, b1 = zc + R['back'][0], zc + R['back'][1]; vs = []
        for j in range(61):
            a = math.radians(-90.0 + 180.0 * j / 60); lift = 2 * 0.518 * math.cos(a) * tan
            for i in range(9):
                zz = b0 + lift + (b1 - b0) * i / 8; r = radius(zz) + 0.002
                vs.append((c[0] + r * math.sin(f + a), c[1] - r * math.cos(f + a), zz))
        fs = [(9 * j + i, 9 * j + i + 1, 9 * (j + 1) + i + 1, 9 * (j + 1) + i) for j in range(60) for i in range(8)]
        ob = mesh(K, 'rb_water_bottle_ring_back_%d' % k, vs, fs, rb_flat('bw_ring_bevel'), False)
        pw_clean_water(ob); ob['part_label'] = lab; ob.pass_index = 73; rb_toward(ob, 1.2015)
    # the rings' fronts
    for k, zc in enumerate(P['rings']):
        z = lambda key: (zc + R[key][0], zc + R[key][1])
        band('ring_face_%d' % k, radius, (-90.0, 90.0), z('face'), 'bw_deep' if k == 0 else 'bw_ring_face', 1.203, n=60, m=12)
        band('ring_light_%d' % k, radius, (-90.0, 90.0), z('light'), 'bw_ring_light', 1.203, n=60, m=4)
        band('ring_light_cream_%d' % k, radius, (-67.0, -30.0), z('light'), 'cream_print', 1.25, n=12, m=4)
        for key in ('top_line', 'bottom_line'):
            band('ring_%s_%d' % (key, k), radius, (-90.0, 90.0), z(key), 'bw_ring_line', 1.26, n=60, m=3)
    # the light down the left and the shade down the right, in the water
    shade, rim = rb_soda_table(P['shade']), rb_soda_table(P['rim'])
    for name, a, colour in (('edge', (-90.0, -69.5), 'bw_edge'), ('left_dark', (-69.5, -59.8), 'bw_left_dark'),
                            ('left', (-59.8, -51.5), 'bw_left'), ('shade', (shade, rim), 'bw_shade'), ('rim', (rim, 90.0), 'bw_rim')):
        band(name, radius, a, (0.004, zl - 0.002), colour, 1.205, n=12, m=120)
    # above the water: the plastic's edge on the left, a thin shade line and its lit rim on the right; the neck's colour and shade
    zn, zc0 = P['neck'], P['collar'][1]
    band('air_edge', radius, (-90.0, -80.0), (zl, zc0 - 0.06), 'bw_edge', 1.205, m=60)
    band('air_shade', radius, (45.0, 48.5), (zl, zn), 'bw_shoulder_shade', 1.205, m=60)
    band('air_rim', radius, (48.5, 90.0), (zl, zn), 'bw_air_rim', 1.205, m=60)
    band('neck', radius, (-90.0, 90.0), (zn, P['collar'][1]), 'bw_neck', 1.204, n=60, m=40)
    band('neck_left', radius, (-90.0, -50.0), (zn, P['collar'][1]), 'bw_left', 1.205, m=40)
    band('neck_shade', radius, (39.0, 58.0), (zn, P['collar'][1]), 'bw_neck_shade', 1.205, m=40)
    band('collar', radius, (-90.0, 90.0), (P['collar'][1] - 0.006, P['collar'][2]), 'bw_collar', 1.206, n=60, m=6)
    band('collar_line', radius, (-90.0, 90.0), (P['collar'][1] - 0.018, P['collar'][1]), 'bw_collar_line', 1.207, n=60, m=3)
    # the cream stripe, up the body, the shoulder and the neck
    g0 = rb_soda_table([(z, a) for z, a, b in P['stripe']]); g1 = rb_soda_table([(z, b) for z, a, b in P['stripe']])
    band('stripe', radius, (g0, g1), (0.03, P['collar'][1] - 0.014), 'cream_print', 1.25, n=8, m=200)
    # the cap, drawn over the neck and the collar
    before = set(K.col.objects)
    C = P['cap']; cp = list(C['profile'])
    ob = pw_lathe_z(K, 'rb_water_bottle_cap', cp, rb_flat('bw_cap'), c, 192)
    ob.data.materials.append(rb_flat('bw_cap_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9:
            poly.material_index = 1
    keep(ob, L['cap'])
    cr = rb_profile_radius(cp[1:-1]); z0, z1 = cp[2][1], cp[3][1]

    def cap(name, a, z, colour, dist, n=12, m=20):
        return rb_soda_strip(K, 'rb_water_bottle_cap_' + name, cr, c, a, z, L['cap'], dist, rb_flat(colour), n=n, m=m)
    a0, step, w = C['ribs']; a = a0
    while a < 90.0:
        zr0, zr1 = C['rib_z']          # each rib a groove narrowing to a point at its top
        half = lambda z, w=w: w / 2 * (zr1 - z) / (zr1 - zr0)
        cap('rib_%d' % round(a), (lambda z, a=a, hw=half: a - hw(z), lambda z, a=a, hw=half: a + hw(z)), C['rib_z'], 'bw_cap_rib', 0.011, n=2, m=8)
        a += step
    cap('left', (-90.0, C['light'][0]), (z0, z1), 'bw_cap_top', 0.01)
    cap('shade', (C['shade'], 90.0), (z0, z1), 'bw_cap_shade', 0.01)
    cap('light', C['light'], (z0, z1), 'bw_cap_light', 0.012)
    cap('top_light', (-70.0, 40.0), (cp[-1][1] - 0.017, cp[-1][1] - 0.004), 'bw_cap_light', 0.013, n=40, m=3)
    for ob in set(K.col.objects) - before:
        rb_toward(ob, 1.3)
    return {'hosts': hosts, 'labels': L, 'P': {'bottle': c}}
