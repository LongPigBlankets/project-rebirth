# The milk bottle and its glass (Milk), after the AI icon: a squat glass milk bottle, a third of a pint (about 7.5 cm
# across and 16 cm tall), its long shoulder narrowing to the neck under a blue crimped cap; milk fills it into the
# shoulder. A tapered tumbler of milk stands in front of it to the right, on the same ground, clear of it. Glass is a
# solid shell in one pale tone with the milk drawn in front of it (see chemical_containers.py). Lengths are in the
# bottle's diameter (D = 1).
RB_MILK_BOTTLE = {
    'foot': 0.10, 'body': 1.26, 'wall': 0.045, 'base': 0.09,         # corner radius at the foot; where the shoulder starts; glass wall and base
    'shoulder': ((0.478, 1.43), (0.406, 1.59), (0.343, 1.70), (0.290, 1.81), (0.280, 1.90), (0.282, 1.97), (0.285, 2.05)),     # read off the AI icon
    'level': 1.62,                                                  # the milk, into the shoulder
    'cap': {'z': (1.97, 2.15), 'r': (0.336, 0.316), 'pleats': 21, 'fold': (0.040, 0.095)},       # skirt bottom and top; radius there; a crown cap's 21 pleats; a fold's width and height
    'tumbler': {'at': (0.68, -0.66), 'r': (0.315, 0.436), 'tall': 1.03, 'wall': 0.035, 'base': 0.14, 'level': 0.75},
}


def rb_milk_bottle(K, P=RB_MILK_BOTTLE):
    L = {'bottle': 1, 'cap': 2, 'tumbler': 3}; hosts = []; c = (0.0, 0.0)
    glass_m, milk_m, cap_m = rb_toon('glass_bottle', lights=(), tones=3), rb_toon('milk', lights=(), tones=3), rb_toon('cap_milk', lights=(), tones=3)
    cream = rb_flat('cream_print')

    def keep(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob

    def milk(name, profile, level, label, lift):          # milk seen through the glass: drawn in front of it, its top the lit tone
        ob = pw_lathe_z(K, name, profile + [(0.0, level)], milk_m, c, 128)
        ob.data.materials.append(rb_flat('milk_top'))
        for poly in ob.data.polygons:
            if poly.normal.z > 0.9 and poly.center.z > level - 1e-4:
                poly.material_index = 1
        keep(ob, label, 40); rb_toward(ob, lift)
        return ob
    # The bottle.
    q, W = P['foot'], P['wall']
    corner = lambda rad, cr, z0: [(rad - cr + cr * math.sin(math.radians(t)), z0 + cr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)]
    side = [tuple(p) for p in rb_smooth([(0.5, P['body'] - 0.12), (0.5, P['body'])] + list(P['shoulder']), 6)][1:]
    outer = [(0.0, 0.0)] + corner(0.5, q, 0.0) + side
    top = P['shoulder'][-1][1]
    keep(pw_lathe_z(K, 'rb_milk_bottle', outer + [(0.0, top)], glass_m, c, 160), L['bottle'], 50)
    radius = rb_profile_radius(outer); zb, zl = P['base'], P['level']
    inner = [(0.0, zb)] + corner(0.5 - W, q * 0.7, zb) + [(radius(z) - W, z) for z in (zb + q * 0.7 + (zl - zb - q * 0.7) * k / 30 for k in range(1, 31))]
    milk('rb_milk_in_bottle', inner, zl, L['bottle'], 1.2)
    on_milk = lambda z: radius(z) - W
    rb_strip(K, 'rb_milk_bottle_light', on_milk, c, (38.0, 54.0), (0.30, zl - 0.16), L['bottle'], 1.25)
    rb_strip(K, 'rb_milk_bottle_light_thin', on_milk, c, (60.0, 64.0), (0.40, zl - 0.28), L['bottle'], 1.25)
    # The light on the bare glass: the shoulder and neck above the milk, and the foot under it.
    rb_strip(K, 'rb_milk_bottle_neck_light', radius, c, (30.0, 58.0), (zl + 0.06, top - 0.10), L['bottle'], 0.02)
    rb_strip(K, 'rb_milk_bottle_foot_light', radius, c, (30.0, 60.0), (0.02, zb - 0.01), L['bottle'], 0.02)
    # The cap: a crimped crown cap, its pleats folded down over the lip.
    C = P['cap']; (z0, z1), (r0, r1) = C['z'], C['r']
    keep(pw_lathe_z(K, 'rb_milk_cap', [(0.0, z0), (r0, z0), (r1 + 0.004, z0 + (z1 - z0) * 0.55), (r1, z1 - 0.022), (r1 - 0.022, z1), (0.0, z1 + 0.010)], cap_m, c, 160), L['cap'], 45)
    fw, fh = C['fold']; ink = rb_flat('ink_print')
    rr = lambda z: r0 + (r1 + 0.004 - r0) * min(1.0, (z - z0) / ((z1 - z0) * 0.55))
    for k in range(C['pleats']):
        a = RB_VIEW['facing'] + 2 * math.pi * (k + 0.5) / C['pleats']
        if math.cos(a - RB_VIEW['facing']) < 0.05:
            continue
        w = fw / (2 * rr(z0)); e = 0.004
        pt = lambda ang, z: (math.sin(ang) * (rr(z) + e), -math.cos(ang) * (rr(z) + e), z)
        fold = mesh(K, 'rb_milk_cap_fold_%d' % k, [pt(a - w, z0 + 0.003), pt(a + w, z0 + 0.003), pt(a, z0 + fh)], [(0, 1, 2)], ink, False)
        noink(fold); pw_clean_water(fold); fold['part_label'] = L['cap']; fold.pass_index = 73
    glint = [(0.24 * math.cos(math.radians(t)), 0.24 * math.sin(math.radians(t))) for t in range(110, 205, 5)] + [(0.17 * math.cos(math.radians(t)), 0.17 * math.sin(math.radians(t))) for t in range(195, 115, -5)]
    rb_print(K, 'rb_milk_cap_glint', glint, lambda u, v: Vector((u, v, z1 + 0.012)), cream, L['cap'], max_edge=0.02)
    # The tumbler, in front to the right. Everything of it is then slid toward the camera past all of the bottle, so it
    # is drawn in front of the bottle's milk; the camera is orthographic, so it does not move in the picture.
    T = P['tumbler']; tx, ty = T['at']; rb0, rt = T['r']; H, tw, tb, tl = T['tall'], T['wall'], T['base'], T['level']
    before = set(K.col.objects); ct = (tx, ty)
    rT = lambda z: rb0 + (rt - rb0) * z / H
    cup = [(0.0, 0.0), (rb0 - 0.03, 0.0), (rb0, 0.03), (rt, H), (rt - tw, H), (rT(tb) - tw, tb), (0.0, tb)]
    cup_ob = pw_lathe_z(K, 'rb_milk_tumbler', cup, glass_m, ct, 160); keep(cup_ob, L['tumbler'], 50)
    ti = lambda z: rT(z) - tw
    prof = [(0.0, tb + 0.005)] + [(ti(z), z) for z in (tb + 0.005 + (tl - tb - 0.005) * k / 12 for k in range(13))]
    ob = pw_lathe_z(K, 'rb_milk_in_tumbler', prof + [(0.0, tl)], milk_m, ct, 128)
    ob.data.materials.append(rb_flat('milk_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > tl - 1e-4:
            poly.material_index = 1
    keep(ob, L['tumbler'], 40); rb_toward(ob, 1.2)
    rb_strip(K, 'rb_milk_tumbler_light', ti, ct, (40.0, 50.0), (tb + 0.04, tl - 0.08), L['tumbler'], 1.25)
    rb_strip(K, 'rb_milk_tumbler_rim_light', rT, ct, (30.0, 60.0), (tl + 0.05, H - 0.03), L['tumbler'], 0.02)
    rb_strip(K, 'rb_milk_tumbler_base_light', rT, ct, (30.0, 60.0), (0.035, tb - 0.02), L['tumbler'], 0.02)
    ri = rt - tw                                            # the inside edge of the rim, all round, as in the AI icon
    rb_line(tagged_line(K, 'rb_milk_tumbler_rim', [(tx + (ri - E) * math.cos(2 * math.pi * k / 96), ty + (ri - E) * math.sin(2 * math.pi * k / 96), H + E) for k in range(96)], L['tumbler'], closed=True))
    for ob in set(K.col.objects) - before:
        rb_toward(ob, 6.0)
    return {'hosts': hosts, 'labels': L, 'P': P}
