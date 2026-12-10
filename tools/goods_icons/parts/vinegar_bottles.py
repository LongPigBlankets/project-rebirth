# The vinegar bottles (Vinegar), after the AI icon: a tall bottle of red wine vinegar with a long tapering shoulder and
# a wine-red screw cap, and a squat round-shouldered bottle of cider vinegar with a gold cap, in front of it to the
# right. Both are clear glass, filled into the neck (red) and into the shoulder (amber), with a cream paper label
# printed with grapes or an apple (traced off the AI icon: prints_vinegar.json). Glass is a solid shell with the liquid
# drawn in front of it, as for Milk. Lengths are in the red bottle's diameter (D = 1); profiles are (radius, height),
# read off the AI icon. The AI icon's amber bottle cuts into the red one; here it stands 0.42 D further forward, so
# the two only touch in the picture.
RB_VINEGAR = {
    'red': {
        'at': (0.0, 0.0), 'r': 0.5, 'foot': 0.08,
        'shoulder': ((0.5, 1.64), (0.492, 1.77), (0.480, 1.85), (0.462, 1.93), (0.437, 2.02), (0.405, 2.10), (0.370, 2.18),
                     (0.335, 2.26), (0.300, 2.34), (0.268, 2.42), (0.246, 2.50), (0.232, 2.58), (0.222, 2.68), (0.212, 2.80), (0.210, 2.84)),
        'lip': ((0.232, 2.87), (0.234, 2.94), (0.214, 2.98), (0.210, 3.02)),
        'cap': (3.00, 3.26, 0.272),
        'level': 2.54, 'label': (0.69, 1.64),
        'liquid': 'vinegar_red', 'cap_colour': 'cap_wine', 'glint': 'vinegar_red_glint',
        'lights': {'above': (34.0, 48.0), 'below': (36.0, 48.0), 'neck': (25.0, 45.0)},
        'shade': {'liquid': 37.0, 'label': 37.0, 'cap': 29.0},      # where the AI icon's shade starts, in degrees to screen right
    },
    'amber': {
        'at': (1.01, -0.42), 'r': 0.575, 'foot': 0.09,
        'shoulder': ((0.575, 1.66), (0.566, 1.75), (0.550, 1.82), (0.526, 1.88), (0.490, 1.95), (0.440, 2.01), (0.372, 2.07),
                     (0.290, 2.13), (0.240, 2.19), (0.222, 2.25), (0.216, 2.31), (0.215, 2.34)),
        'lip': ((0.236, 2.37), (0.238, 2.45), (0.220, 2.49), (0.215, 2.52)),
        'cap': (2.50, 2.78, 0.282),
        'level': 1.99, 'label': (0.57, 1.55),
        'liquid': 'vinegar_amber', 'cap_colour': 'cap_gold', 'glint': 'vinegar_amber_glint', 'glint_above': 'cream_print',
        'lights': {'above': (34.0, 50.0), 'below': (36.0, 50.0), 'neck': (25.0, 45.0)},
        'shade': {'liquid': 39.0, 'label': 44.0, 'cap': 22.0},
    },
    'wall': 0.006, 'base': 0.006,         # clear glass: the vinegar shows right up to its outline, as in the AI icon
}


def rb_label_bottle(K, name, B, W, zb, label, cap_label, hosts, prints=None):
    """A labelled glass bottle of a liquid (Vinegar, Vegetable Oil): a glass shell, the liquid drawn in front of it with a
    flat top, an edge line, light strips and a flat shade band, a paper label wrapped round it, a screw cap. `B` holds
    the bottle's numbers (see RB_VINEGAR); `prints(at, label)` draws the label's print, `at(lift)` being the label's wrap.
    Optional in `B`: 'deep' (a second, lighter shade band: (degrees right, colour)), 'edge' (a band down the left edge:
    (degrees left, colour)), 'ribs' (the cap's knurling: (count, colour)), 'cap_glint' (a flat colour) and 'punt' (the
    raised bottom seen through the liquid: (radius, height, colour)) and 'foot_band' ((top, colour))."""
    c = B['at']; R = B['r']; q = B['foot']; zl = B['level']; z0, z1 = B['label']
    glass_m, paper_m = rb_toon('glass_clear', lights=(), tones=3), rb_toon('label_paper', lights=(), tones=3)

    def keep(ob, lab, smooth=40):
        ob['part_label'] = lab; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    corner = lambda rad, cr, base: [(rad - cr + cr * math.sin(math.radians(t)), base + cr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)]
    side = [tuple(p) for p in rb_smooth([(R, B['shoulder'][0][1] - 0.12)] + list(B['shoulder']), 6)]
    outer = [(0.0, 0.0)] + corner(R, q, 0.0) + side + list(B['lip'])
    keep(pw_lathe_z(K, name, outer + [(0.0, B['lip'][-1][1])], glass_m, c, 160), label, 50)
    radius = rb_profile_radius(outer)
    # The liquid, seen through the glass: drawn in front of it, its top a flat lit colour.
    inner = [(0.0, zb)] + corner(R - W, q * 0.7, zb) + [(radius(z) - W, z) for z in (zb + q * 0.7 + (zl - zb - q * 0.7) * k / 40 for k in range(1, 41))]
    ob = pw_lathe_z(K, name + '_liquid', inner + [(0.0, zl)], rb_toon(B['liquid'], lights=(), tones=3), c, 128)
    ob.data.materials.append(rb_flat(B['liquid'] + '_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > zl - 1e-4:
            poly.material_index = 1
    keep(ob, label, 40); rb_toward(ob, 1.2)
    wet = lambda z: radius(z) - W
    Sh = B['shade']; shade = lambda colour: pw_flat('rb_%s_shade' % colour, rb_lin(RB_PALETTE[colour]['ramp'][0]))
    spans = ((zb + 0.004, z0), (z1, zl - 0.022))
    if 'deep' in B:
        for k, zz in enumerate(spans):
            rb_strip(K, name + '_deep_%d' % k, wet, c, (-90.0, -B['deep'][0]), zz, label, 1.201, n=12, m=40, mat=rb_flat(B['deep'][1]))
    for k, zz in enumerate(spans):          # the shade side as one flat band, where the AI icon has it
        rb_strip(K, name + '_shade_%d' % k, wet, c, (-90.0, -Sh['liquid']), zz, label, 1.202, n=12, m=40, mat=shade(B['liquid']))
    if 'edge' in B:
        for k, zz in enumerate(spans):
            rb_strip(K, name + '_edge_%d' % k, wet, c, (B['edge'][0], 90.0), zz, label, 1.203, n=4, m=40, mat=rb_flat(B['edge'][1]))
    if 'foot_band' in B:                                  # the thick glass of the foot, darker, across the front
        rb_strip(K, name + '_foot_band', wet, c, (-90.0, 90.0), (zb + 0.002, B['foot_band'][0]), label, 1.2034, n=60, m=8, mat=rb_flat(B['foot_band'][1]))
    if 'punt' in B:
        pr, pz, pc = B['punt']
        punt = rb_print(K, name + '_punt', [(pr * math.cos(2 * math.pi * j / 64), pr * math.sin(2 * math.pi * j / 64)) for j in range(64)],
                        lambda u, v: Vector((c[0] + u, c[1] + v, pz)), rb_flat(pc), label, max_edge=0.04)
        if punt.data.polygons[0].normal.z < 0:          # face it up, toward the camera
            punt.data.flip_normals()
        rb_toward(punt, 1.2 + 2 * R + 0.01)               # it lies inside the liquid: slide it past the liquid's front, as the glass is
    rb_strip(K, name + '_rim', wet, c, (-90.0, 90.0), (zl - 0.022, zl), label, 1.205, n=60, m=2, mat=rb_flat(B['liquid'] + '_edge'))
    Lt = B['lights']
    rb_strip(K, name + '_light', wet, c, Lt['above'], (z1 + 0.06, zl - 0.06), label, 1.25, mat=rb_flat(B.get('glint_above', B['glint'])))
    if Lt.get('below'):
        rb_strip(K, name + '_light_low', wet, c, Lt['below'], (zb + 0.08, z0 - 0.06), label, 1.25, mat=rb_flat(B['glint']))
    rb_strip(K, name + '_neck_light', radius, c, Lt['neck'], (zl + 0.05, B['lip'][0][1] - 0.02), label, 0.02)
    # The paper label, wrapped round the glass, and its print.
    n = 160; rr = R + 0.004
    vs = [(c[0] + rr * math.cos(2 * math.pi * k / n), c[1] + rr * math.sin(2 * math.pi * k / n), z) for z in (z0, z1) for k in range(n)]
    paper = mesh(K, name + '_label', vs, [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], paper_m, False)
    paper['part_label'] = label; noink(paper); pw_clean_water(paper); pw_smooth(paper, 60); rb_toward(paper, 1.3)
    rb_strip(K, name + '_label_shade', lambda z: rr, c, (-90.0, -Sh['label']), (z0, z1), label, 1.305, n=12, m=2, mat=shade('label_paper'))
    if prints:
        prints(lambda lift: (lambda u, v: rb_wrap(rr + lift, 0.0)(u, v) + Vector((c[0], c[1], 0.0))), label)
    # The screw cap over the bead.
    a, b, rc = B['cap']
    keep(pw_lathe_z(K, name + '_cap', [(0.0, a), (rc - 0.010, a), (rc, a + 0.010), (rc, b - 0.012), (rc - 0.012, b), (0.0, b)],
                    rb_toon(B['cap_colour'], lights=(), tones=3), c, 160), cap_label, 30)
    rb_strip(K, name + '_cap_shade', lambda z: rc, c, (-90.0, -Sh['cap']), (a + 0.010, b - 0.012), cap_label, 0.01, n=12, m=2, mat=shade(B['cap_colour']))
    if 'ribs' in B:
        count, colour = B['ribs']
        for j in range(count):
            az = 360.0 * (j + 0.5) / count - 180.0
            if abs(az) < 86.0:
                rb_strip(K, name + '_cap_rib_%d' % j, lambda z: rc, c, (az - 1.8, az + 1.8), (a + 0.022, b - 0.030), cap_label, 0.012, n=1, m=1, mat=rb_flat(colour))
    if 'cap_glint' in B:
        arc = [(0.72 * rc * math.cos(math.radians(t)), 0.72 * rc * math.sin(math.radians(t))) for t in range(105, 200, 5)] + \
              [(0.55 * rc * math.cos(math.radians(t)), 0.55 * rc * math.sin(math.radians(t))) for t in range(195, 105, -5)]
        rb_print(K, name + '_cap_glint', arc, lambda u, v: Vector((c[0] + u, c[1] + v, b + 0.002)), rb_flat(B['cap_glint']), cap_label, max_edge=0.02)


def rb_vinegar_bottles(K, P=RB_VINEGAR):
    L = {'red': 1, 'red_cap': 2, 'amber': 3, 'amber_cap': 4}; hosts = []
    prints = json.loads((RB_PARTS_DIR / 'prints_vinegar.json').read_text())

    def fruit(key):
        def draw(at, label):
            name = 'rb_vinegar_%s' % key
            for k, (kind, colour) in enumerate((('leaf', 'leaf_green'), ('stem', 'apple_stem'), ('apple', 'apple_red'))):
                if kind in prints[key]:
                    rb_toward(rb_print(K, '%s_%s' % (name, kind), [tuple(p) for p in prints[key][kind]], at(0.002), rb_flat(colour), label, max_edge=0.02), 1.31 + 0.002 * k)
            for k, (u, v, r) in enumerate(prints[key].get('grapes', ())):
                circle = [(u + r * math.cos(2 * math.pi * j / 40), v + r * math.sin(2 * math.pi * j / 40)) for j in range(40)]
                rb_toward(rb_print(K, '%s_grape_%d' % (name, k), circle, at(0.003), rb_flat('grape_purple'), label, max_edge=0.02), 1.32)
        return draw

    rb_label_bottle(K, 'rb_vinegar_red', P['red'], P['wall'], P['base'], L['red'], L['red_cap'], hosts, fruit('red'))
    before = set(K.col.objects)
    rb_label_bottle(K, 'rb_vinegar_amber', P['amber'], P['wall'], P['base'], L['amber'], L['amber_cap'], hosts, fruit('amber'))
    for ob in set(K.col.objects) - before:          # in front of all of the red bottle, so it is drawn over it
        rb_toward(ob, 6.0)
    return {'hosts': hosts, 'labels': L, 'P': P}
