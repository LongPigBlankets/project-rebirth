# The wine bottle and the glass (Wine), after the AI icon: a green glass bottle with a long rounded shoulder, a red foil
# capsule over its cork and lip, and a plain cream paper label; in front of it to the right, a stemmed glass of red
# wine, its round bowl a little more than half full. The bottle's glass is dark and opaque, drawn flat with a shade
# band and the light down its left side. The wine glass is a thin shell with the wine drawn in front of it, as for the
# soda bottles and the beer mug; its foot and the thick bottom of its bowl catch the light. Lengths are in the bottle's
# diameter (D = 1); radii and heights are read off the AI icon. The glass stands 0.82 D in front of the bottle, as
# where its foot stands in the AI icon says, and its bowl clears the bottle by 0.07 D.
RB_WINE = {
    'bottle': {
        'at': (0.0, 0.0), 'foot': 0.09,
        # the body, the shoulder and the neck, up into the capsule
        'side': ((0.500, 0.09), (0.500, 1.96), (0.500, 2.02), (0.500, 2.08), (0.496, 2.12), (0.487, 2.18), (0.469, 2.23), (0.447, 2.28), (0.416, 2.34),
                 (0.376, 2.39), (0.323, 2.44), (0.279, 2.50), (0.248, 2.55), (0.230, 2.61), (0.218, 2.68), (0.214, 2.76),
                 (0.214, 2.84)),
        # the light and shade: (height, degrees to screen right); the glint by height, (from, to) to screen right
        'shade': ((0.0, 19.0), (2.08, 19.0), (2.30, 22.0), (2.50, 15.0), (2.9, 15.0)),
        'rim': ((0.0, 63.0), (2.08, 63.0), (2.40, 58.0), (2.60, 50.0), (2.9, 50.0)),
        'glint': ((0.0, -58.0, -44.0), (1.98, -58.0, -43.0), (2.07, -58.0, -32.0), (2.16, -56.0, -29.0), (2.25, -52.0, -25.0),
                  (2.34, -47.0, -22.0), (2.43, -40.0, -20.0), (2.60, -44.0, -24.0), (2.9, -45.0, -25.0)),
        'glint_z': (0.15, 2.75),
        'label': {'z': (1.29, 1.85), 'wrap': 52.0, 'shade': 15.0},      # heights; how far round each side; where its shade starts
    },
    'capsule': {
        # a sleeve over the neck, the wider top over the lip, rounded into a flat top
        'profile': ((0.0, 2.755), (0.222, 2.755), (0.222, 3.245), (0.244, 3.252), (0.244, 3.46), (0.238, 3.488), (0.222, 3.502),
                    (0.0, 3.505)),
        'glint': ((2.76, -49.0, -26.0), (3.25, -49.0, -26.0), (3.26, -42.0, -24.0), (3.50, -42.0, -24.0)),
        'shade': 24.0, 'step': (3.230, 3.245),          # the shadow under the top's overhang
    },
    'glass': {
        'at': (0.854, -0.815),
        # the foot, its cone up to the stem, the stem and its knop, the round bowl up to the rim
        'outer': ((0.470, 0.0), (0.494, 0.008), (0.500, 0.022), (0.492, 0.036), (0.470, 0.044), (0.380, 0.058), (0.280, 0.076),
                  (0.180, 0.100), (0.115, 0.130), (0.085, 0.165), (0.072, 0.21), (0.066, 0.27), (0.064, 0.40), (0.066, 0.54),
                  (0.075, 0.60), (0.086, 0.65), (0.104, 0.70), (0.140, 0.76), (0.226, 0.814), (0.332, 0.868), (0.403, 0.921),
                  (0.456, 0.975), (0.500, 1.029), (0.535, 1.083), (0.562, 1.137), (0.582, 1.190), (0.598, 1.244), (0.606, 1.30),
                  (0.607, 1.352), (0.604, 1.42), (0.597, 1.49), (0.586, 1.568), (0.571, 1.622), (0.558, 1.676), (0.543, 1.73),
                  (0.526, 1.785), (0.507, 1.838), (0.486, 1.892), (0.465, 1.946)),
        'wall': 0.012, 'bottom': 0.07, 'inset': 0.018,      # the glass; the extra thickness of the bowl's bottom; the wine short of the wall
        'level': 1.50, 'far': 1.67,     # the wine's top; how high on the front of the glass its far edge shows
        # where the shade on the wine starts, by height, degrees to screen right (the AI icon's curves round the bowl)
        'wine_shade': ((0.80, -12.0), (0.95, 2.0), (1.05, 9.0), (1.20, 18.0), (1.35, 28.0), (1.50, 34.0)),
        'wine_glint': (-50.0, -34.0, 1.06),             # from, to, its lowest point
    },
}


def rb_wine_bottle(K, name, B, C, L, hosts):
    c = B['at']; q = B['foot']

    def keep(ob, lab, smooth=40):
        ob['part_label'] = lab; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    corner = [(0.5 - q + q * math.sin(math.radians(t)), q * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)]
    side = [tuple(p) for p in rb_smooth(list(B['side'][1:]), 6)]      # the straight body left out: its long span would make the curve overshoot
    outer = [(0.0, 0.0)] + corner + side + [(0.0, B['side'][-1][1])]
    keep(pw_lathe_z(K, name, outer, rb_flat('wine_bottle'), c, 160), L['bottle'], 50)
    radius = rb_profile_radius(outer)
    shade, rim = rb_soda_table(B['shade']), rb_soda_table(B['rim'])
    g0 = rb_soda_table([(z, a) for z, a, b in B['glint']]); g1 = rb_soda_table([(z, b) for z, a, b in B['glint']])
    top = C['profile'][0][1] - 0.004          # up to the capsule, which is drawn over the rest
    rb_soda_strip(K, name + '_shade', radius, c, (shade, rim), (0.004, top), L['bottle'], 0.01, rb_flat('wine_bottle_shade'), n=12, m=120)
    # the light down the left: pale below the label, cream from there up the shoulder and the neck
    z0, z1 = B['glint_z']; zl = B['label']['z'][1]
    rb_soda_strip(K, name + '_glint_low', radius, c, (g0, g1), (z0, zl), L['bottle'], 0.02, rb_flat('wine_bottle_glint'), n=6, m=40)
    rb_soda_strip(K, name + '_glint', radius, c, (g0, g1), (zl, z1), L['bottle'], 0.02, rb_flat('cream_print'), n=6, m=60)
    # the paper label: its own part, so it is outlined; its shade where the bottle's starts
    Lb = B['label']; (a, b), w = Lb['z'], Lb['wrap']; rr = 0.504
    u = math.radians(w) * rr
    outline = [(-u + 2 * u * k / 40, a) for k in range(40)] + [(u, a + (b - a) * k / 10) for k in range(10)] + \
              [(u - 2 * u * k / 40, b) for k in range(40)] + [(-u, b - (b - a) * k / 10) for k in range(10)]
    wrap = lambda uu, vv: rb_wrap(rr, 0.0)(uu, vv) + Vector((c[0], c[1], 0.0))
    paper = rb_print(K, name + '_label', outline, wrap, rb_flat('wine_label'), L['label'], max_edge=0.03)
    rb_toward(paper, 0.05)
    rb_soda_strip(K, name + '_label_shade', lambda z: rr, c, (Lb['shade'], w), (a, b), L['label'], 0.06, rb_flat('wine_label_shade'), n=12, m=4)
    # the capsule
    P = C['profile']
    keep(pw_lathe_z(K, name + '_capsule', list(P), rb_flat('capsule_red'), c, 160), L['capsule'], 40)
    cr = rb_profile_radius(P[1:-1])
    a0 = rb_soda_table([(z, a) for z, a, b in C['glint']]); a1 = rb_soda_table([(z, b) for z, a, b in C['glint']])
    rb_soda_strip(K, name + '_capsule_glint', cr, c, (a0, a1), (P[1][1] + 0.004, P[-3][1]), L['capsule'], 0.01, rb_flat('capsule_glint'), n=6, m=40)
    rb_soda_strip(K, name + '_capsule_shade', cr, c, (C['shade'], 90.0), (P[1][1] + 0.004, P[-3][1]), L['capsule'], 0.01, rb_flat('capsule_dark'), n=12, m=40)
    rb_soda_strip(K, name + '_capsule_step', cr, c, (-90.0, 90.0), C['step'], L['capsule'], 0.012, rb_flat('capsule_dark'), n=60, m=2)


def rb_wine_glass(K, name, G, label, hosts):
    c = G['at']; f = RB_VIEW['facing']

    def keep(ob, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    outer = [tuple(p) for p in rb_smooth(list(G['outer']), 4)]
    radius = rb_profile_radius(outer); top = outer[-1][1]; W, T = G['wall'], G['bottom']
    # the inside of the bowl: the wall's thickness in from the outside, thicker toward the bottom
    inner = lambda z: max(0.0, radius(z - T * min(1.0, max(0.0, (1.05 - z) / 0.15))) - W)
    floor = 0.83
    zs = [top - 0.006 - (top - 0.006 - (floor + 0.03)) * k / 60 for k in range(61)]
    cup = [(0.0, 0.0)] + outer + [(outer[-1][0] - W, top)] + [(inner(z), z) for z in zs] + [(0.0, floor)]
    keep(pw_lathe_z(K, name, cup, rb_flat('wine_glass'), c, 160), 50)
    # the wine, seen through the glass and drawn in front of it; its surface a flat lighter red
    zl = G['level']; wet = lambda z: inner(z) - G['inset']
    prof = [(0.0, floor + 0.01)] + [(max(0.004, wet(z)), z) for z in (floor + 0.04 + (zl - floor - 0.04) * k / 60 for k in range(61))] + [(0.0, zl)]
    ob = pw_lathe_z(K, name + '_wine', prof, rb_flat('wine_red'), c, 160)
    ob.data.materials.append(rb_flat('wine_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > zl - 1e-4:
            poly.material_index = 1
    keep(ob, 40); rb_toward(ob, 1.2)
    rb_soda_strip(K, name + '_wine_shade', wet, c, (rb_soda_table(G['wine_shade']), 90.0), (floor + 0.045, zl - 0.003), label, 1.202,
                  rb_flat('wine_dark'), n=16, m=60)
    w0, w1, wz = G['wine_glint']
    rb_soda_strip(K, name + '_wine_glint', wet, c, (w0, w1), (wz, zl - 0.03), label, 1.204, rb_flat('wine_glint'), n=6, m=30)
    # the light on the glass: its outline's edges, a broad glint down the left of the bowl above the wine, the far
    # side's light, the lip, the thick bottom of the bowl, the stem, the foot's edge
    for k, (a, zz, dist, colour) in enumerate((((-90.0, -79.0), (0.80, top - 0.02), 0.02, 'cream_print'),
                                               ((72.0, 90.0), (0.80, top - 0.02), 0.02, 'wine_glass_light'),
                                               ((-52.0, -34.0), (G['far'], top - 0.02), 1.25, 'cream_print'),
                                               ((-52.0, -34.0), (zl - 0.01, G['far']), 1.25, 'wine_top_glint'),
                                               ((-79.0, -52.0), (zl, top - 0.03), 1.249, 'wine_glass_light'),
                                               ((-90.0, 90.0), (0.78, 0.92), 0.019, 'wine_glass_light'),
                                               ((45.0, 59.0), (zl - 0.02, top - 0.05), 1.25, 'wine_glass_light'),
                                               ((-90.0, 60.0), (top - 0.022, top), 1.26, 'cream_print'),
                                               ((-30.0, 15.0), (0.775, 0.835), 0.02, 'cream_print'),
                                               ((-70.0, 0.0), (0.14, 0.775), 0.02, 'cream_print'),
                                               ((-90.0, 90.0), (0.004, 0.032), 0.02, 'wine_glass_light'))):
        rb_soda_strip(K, '%s_light_%d' % (name, k), radius, c, a, zz, label, dist, rb_flat(colour), n=12, m=40)
    # the foot's top: the light on its front left and its right
    foot = rb_soda_table(sorted(((r, z) for r, z in G['outer'][4:9]), key=lambda p: p[0]))
    on = lambda rr, a: Vector((c[0] + rr * math.sin(f + a), c[1] - rr * math.cos(f + a), foot(rr) + 0.004))
    for k, (a0, a1, r0, r1, colour) in enumerate(((-88.0, 0.0, 0.15, 0.465, 'cream_print'), (40.0, 88.0, 0.22, 0.465, 'wine_glass_light'))):
        sector = [(r1, a0 + (a1 - a0) * j / 20) for j in range(21)] + [(r0, a1 - (a1 - a0) * j / 20) for j in range(21)]
        ob = rb_print(K, '%s_foot_light_%d' % (name, k), [(rr, math.radians(a)) for rr, a in sector], on, rb_flat(colour), label, max_edge=0.03)
        if ob.data.polygons[0].normal.z < 0:          # face it up, toward the camera
            ob.data.flip_normals()


def rb_wine(K, P=RB_WINE):
    L = {'bottle': 1, 'capsule': 2, 'label': 3, 'glass': 4}; hosts = []
    rb_wine_bottle(K, 'rb_wine_bottle', P['bottle'], P['capsule'], L, hosts)
    if globals().get('RB_CARGO'):
        return {'hosts': hosts, 'labels': L, 'P': {}}
    before = set(K.col.objects)
    rb_wine_glass(K, 'rb_wine_glass', P['glass'], L['glass'], hosts)
    for ob in set(K.col.objects) - before:          # in front of all of the bottle, so it is drawn over it
        rb_toward(ob, 6.0)
    return {'hosts': hosts, 'labels': L, 'P': {k: P[k]['at'] for k in ('bottle', 'glass')}}
