# The laboratory wash bottle (Ultrapure Water), after its approved Sunburst mockup: a round bottle of frosted white
# plastic with a rounded shoulder and a short neck, a little over half full of clear water, under a ribbed blue screw
# cap. A dip tube runs from the cap straight down to just above the floor; outside, the spout rises from the middle of
# the cap, bends over and runs down and to the right to its cut tip. The plastic is drawn flat in its frosted colour;
# the water is a lathe a wall's thickness inside it and the dip tube a thin lathe on its axis, each drawn in front of
# what is behind it, and the bands on the plastic in front of them all. The spout turns 45 degrees toward the camera
# as it reaches out (the mockup shows the bore of its tip, which a spout square to the camera would hide); its path is
# set where the mockup draws it on the screen. Lengths are in the body's diameter (D = 1), read off the mockup.
RB_WASH_BOTTLE = {
    'fillet': 0.12,                     # the foot's rounded edge
    # the shoulder from the straight body to the neck (r, z), then the neck up into the cap
    'shoulder': ((0.500, 1.352), (0.496, 1.381), (0.493, 1.410), (0.487, 1.438), (0.476, 1.467), (0.465, 1.496),
                 (0.453, 1.525), (0.436, 1.553), (0.414, 1.582), (0.386, 1.611), (0.351, 1.640), (0.307, 1.669),
                 (0.262, 1.697), (0.225, 1.722), (0.210, 1.745), (0.208, 1.770), (0.208, 1.845)),
    'crease': (1.742, 1.762),           # the line where the shoulder meets the neck
    'wall': 0.012, 'level': 1.20,       # the water short of the wall; its top
    'surface_shade': 33.0,              # the water's top: where its right part, a shade darker, starts (degrees to screen right)
    'floor': 0.05,                      # the bottle's floor, seen through the water
    # angles to screen right, by height: the mid tone, shade and lit rim start; the cream stripe (from, to)
    'mid': 5.5,
    'shade': ((0.0, 33.0), (1.40, 32.0), (1.62, 27.0), (1.72, 23.0)),
    'rim': ((0.0, 64.5), (1.40, 64.0), (1.62, 60.0), (1.72, 52.0)),
    'stripe': ((0.0, -57.0, -42.0), (1.42, -57.0, -41.0), (1.51, -55.0, -39.0), (1.62, -50.0, -30.0), (1.64, -47.0, -27.0),
               (1.67, -45.0, -23.0), (1.69, -42.0, -19.0), (1.72, -39.0, -17.0), (1.76, -40.0, -18.0)),
    'tube': {'r': 0.045, 'z': (0.075, 1.79), 'end': 0.015},      # the dip tube: its radius, foot and top, its cut end's band
    'cap': {
        'profile': ((0.0, 1.832), (0.236, 1.832), (0.242, 1.840), (0.242, 2.012), (0.236, 2.024), (0.226, 2.028), (0.0, 2.028)),
        'shade': 10.0, 'grooves': (-45.0, 19.8, 4.5), 'groove_z': (1.846, 2.005),      # first groove, spacing, width
        'edge': (2.010, 2.024), 'glint': (-50.0, -15.0),
        'boss': (0.075, 0.012),         # the raised fitting round the spout's foot: radius, height
    },
    # the spout on the screen (u right, v up, in D, as the mockup draws it): up from the cap, over a bend, a short
    # straight run, a second bend, then straight down and to the right to the tip
    'spout': {'r': 0.046, 'turn': 45.0, 'rise': 2.317, 'bend': 0.136, 'corner': (0.337, 2.453), 'bend2': 0.21,
              'slope': 50.0, 'tip': 0.83, 'bore': 0.026, 'light_step': (0.82, 0.91)},
}


def rb_wash_toon(name, shade_step, colours, rim, rim_colour):
    """Three flat tones by the cosine between the surface and the set's light, worked out from the normal (as
    rb_droplet_toon): shade below `shade_step`, light above the mesh's own per-point 'light_step' attribute (so the
    light can be narrower where the tube turns toward the light), and a pale rim where it turns away from the camera."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, link = nt.nodes.new, nt.links.new
    out, emis, geo = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = SUN_DIR
    link(geo.outputs['Normal'], dot.inputs[0])

    def over(value, step):              # 1 where value > step
        g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; link(value, g.inputs[0])
        if isinstance(step, float):
            g.inputs[1].default_value = step
        else:
            link(step, g.inputs[1])
        return g.outputs['Value']

    def mix(fac, a, b):
        x = N('ShaderNodeMixRGB'); link(fac, x.inputs['Fac'])
        for slot, c in (('Color1', a), ('Color2', b)):
            if isinstance(c, tuple):
                x.inputs[slot].default_value = (*c, 1)
            else:
                link(c, x.inputs[slot])
        return x.outputs['Color']
    attr = N('ShaderNodeAttribute'); attr.attribute_name = 'light_step'
    lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    col = mix(over(dot.outputs['Value'], shade_step), colours[0], colours[1])
    col = mix(over(dot.outputs['Value'], attr.outputs['Fac']), col, colours[2])
    col = mix(over(lw.outputs['Facing'], rim), col, rim_colour)
    link(col, emis.inputs['Color']); link(emis.outputs[0], out.inputs[0])
    return m


def rb_wash_spout_path(S):
    """The spout's centre line in the world, from screen (u, v) points and its turn toward the camera."""
    right, up = RB_VIEW['right'], RB_VIEW['up']
    h = Vector((RB_VIEW['back'].x, RB_VIEW['back'].y, 0.0)).normalized(); t = math.tan(math.radians(S['turn']))
    z_axis = Vector((0.0, 0.0, 1.0))
    R1, (cu, cv), R2, sl = S['bend'], S['corner'], S['bend2'], math.radians(S['slope'])
    pts = [(0.0, 0.0)] * 6              # the straight rise from the cap's top: set by the caller, who knows where the top is
    pts += [(R1 + R1 * math.cos(math.radians(180 - 90 * k / 14)), S['rise'] + R1 * math.sin(math.radians(180 - 90 * k / 14))) for k in range(15)]
    tl = R2 * math.tan(sl / 2); c2 = (cu - tl, cv - R2)
    a_end = 90.0 - S['slope']
    run = [(R1 + (cu - tl - R1) * k / 4, cv) for k in range(1, 4)]
    pts += run + [(c2[0] + R2 * math.cos(math.radians(90 - (90 - a_end) * k / 14)), c2[1] + R2 * math.sin(math.radians(90 - (90 - a_end) * k / 14)))
                  for k in range(15)]
    u0, v0 = pts[-1]; d = (math.cos(sl), -math.sin(sl))
    n = 10; L = (S['tip'] - u0) / d[0]
    pts += [(u0 + d[0] * L * k / n, v0 + d[1] * L * k / n) for k in range(1, n + 1)]

    def world(u, v):
        depth = u * t                   # toward the camera, as far as it reaches out to the right
        z = (v - depth * h.dot(up)) / z_axis.dot(up)
        return right * u + h * depth + z_axis * z
    return world, pts


def rb_wash_bottle(K, P=RB_WASH_BOTTLE):
    c = (0.0, 0.0); L = {'bottle': 1, 'cap': 2, 'spout': 3}; hosts = []; lab = L['bottle']

    def keep(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob

    def band(name, radius, a, z, colour, dist, n=12, m=40, label=lab):
        return rb_soda_strip(K, 'rb_wash_' + name, radius, c, a, z, label, dist, rb_flat(colour), n=n, m=m)
    q = P['fillet']
    foot = [(0.0, 0.0)] + [(0.5 - q + q * math.sin(math.radians(a)), q * (1 - math.cos(math.radians(a)))) for a in range(0, 91, 5)]
    shoulder = [tuple(p) for p in rb_smooth(list(P['shoulder']), 6)]
    outer = foot + shoulder + [(0.0, P['shoulder'][-1][1])]
    keep(pw_lathe_z(K, 'rb_wash', outer, rb_flat('up_air'), c, 192), lab)
    radius = rb_profile_radius(outer[1:-1])
    # the water; its top (drawn over the tones on the plastic in front, as the mockup shows it), a shade darker to the
    # right, with a pale line along its front edge; the floor seen through it
    zl, W = P['level'], P['wall']; wet = lambda z: radius(z) - W
    zs = [W + (zl - W) * k / 80 for k in range(81)]
    ob = pw_lathe_z(K, 'rb_wash_water', [(0.0, W)] + [(wet(z), z) for z in zs] + [(0.0, zl)], rb_flat('up_water'), c, 192)
    ob.data.materials.append(rb_flat('up_surface'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > zl - 1e-4:
            poly.material_index = 1
    keep(ob, lab); rb_toward(ob, 1.2)
    h = Vector((RB_VIEW['back'].x, RB_VIEW['back'].y, 0.0)).normalized(); rh = Vector((RB_VIEW['right'].x, RB_VIEW['right'].y, 0.0)).normalized()
    rw = wet(zl) - 0.002; a0 = math.radians(90.0 - P['surface_shade'])      # from screen right, where the darker part ends
    on = lambda a: tuple(rh * (rw * math.cos(a)) + h * (rw * math.sin(a)) + Vector((0.0, 0.0, zl + 0.001)))
    for name, (b0, b1), colour in (('', (a0, 2 * math.pi - a0), 'up_surface'), ('_shade', (-a0, a0), 'up_surface_shade')):
        vs = [on(b0 + (b1 - b0) * k / 80) for k in range(81)]
        ob = mesh(K, 'rb_wash_surface' + name, vs, [tuple(range(81))], rb_flat(colour), False)
        pw_clean_water(ob); ob['part_label'] = lab; ob.pass_index = 73; rb_toward(ob, 1.55)
    band('surface_edge', wet, (-90.0, 90.0), (zl - 0.008, zl - 0.0005), 'up_surface_edge', 1.56, n=60, m=2)
    zf = P['floor']; rf = wet(zf) - 0.01
    vs = [(rf * math.cos(2 * math.pi * k / 96), rf * math.sin(2 * math.pi * k / 96), zf) for k in range(96)]
    ob = mesh(K, 'rb_wash_floor', vs, [tuple(range(96))], rb_flat('up_floor'), False)
    pw_clean_water(ob); ob['part_label'] = lab; ob.pass_index = 73; rb_toward(ob, 2.19)     # over the tones, under the dip tube
    # the dip tube on the axis, seen through the plastic and the water: drawn over them (and over the water's top, as
    # the mockup does); its top stops where the cap's front edge hides it
    T = P['tube']; tr = T['r']; tz0, tz1 = T['z']
    ob = pw_lathe_z(K, 'rb_wash_tube', [(0.0, tz0), (tr, tz0), (tr, tz1), (0.0, tz1)], rb_flat('up_tube'), c, 64)
    keep(ob, lab); rb_toward(ob, 2.2)
    tube = lambda z: tr
    for wetness, (z0, z1) in (('_wet', (tz0, zl)), ('', (zl, tz1))):
        band('tube%s' % wetness, tube, (-90.0, 90.0), (z0, z1), 'up_tube' + wetness, 2.201, n=24, m=4)
        band('tube_left%s' % wetness, tube, (-90.0, -42.0), (z0, z1), 'up_tube%s_edge' % wetness, 2.202, n=8, m=4)
        band('tube_light%s' % wetness, tube, (-40.0, -11.0), (z0, z1), 'up_tube%s_light' % wetness, 2.202, n=8, m=4)
        band('tube_right%s' % wetness, tube, (60.0, 90.0), (z0, z1), 'up_tube%s_edge' % wetness, 2.202, n=8, m=4)
    band('tube_end', tube, (-90.0, 90.0), (tz0, tz0 + T['end']), 'up_tube_end', 2.203, n=24, m=2)
    # the tones on the plastic: in the water, drawn over it and under the floor and the dip tube; above it, on the
    # plastic itself, so the water's top shows over them; then the foot, the crease and the light down the left
    shade, rim = rb_soda_table(P['shade']), rb_soda_table(P['rim'])
    top = P['shoulder'][-1][1]
    for zz, pre, dist in (((0.004, zl), 'up_water', 1.25), ((zl, top), 'up_air', 0.01)):
        band(pre + '_mid', radius, (P['mid'], shade), zz, pre + '_mid', dist, m=80)
        band(pre + '_shade', radius, (shade, rim), zz, pre + '_shade', dist, m=80)
        band(pre + '_rim', radius, (rim, 90.0), zz, pre + '_rim', dist, m=80)
    band('edge', radius, (-90.0, -67.0), (0.004, zl), 'up_edge', 1.25, m=40)
    band('water_left', radius, (-67.0, -57.5), (0.004, zl), 'up_water_left', 1.25, m=40)
    band('bottom', radius, (-90.0, 90.0), (0.0, 0.05), 'up_bottom', 2.7, n=60, m=8)
    band('crease', radius, (-90.0, 90.0), P['crease'], 'up_crease', 1.91, n=60, m=4)
    g0 = rb_soda_table([(z, a) for z, a, b in P['stripe']]); g1 = rb_soda_table([(z, b) for z, a, b in P['stripe']])
    band('stripe_wet', radius, (g0, g1), (0.06, zl), 'up_glint', 2.7, n=8, m=80)          # white in the water, cream above it
    band('stripe', radius, (g0, g1), (zl, P['crease'][0]), 'cream_print', 2.7, n=8, m=80)
    # the cap, drawn over the neck and its bands
    before = set(K.col.objects)
    C = P['cap']; cp = list(C['profile'])
    ob = pw_lathe_z(K, 'rb_wash_cap', cp, rb_flat('up_cap'), c, 192)
    ob.data.materials.append(rb_flat('up_cap_top'))
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9:
            poly.material_index = 1
    keep(ob, L['cap'])
    cr = rb_profile_radius(cp[1:-1]); z0, z1 = cp[2][1], cp[3][1]
    band('cap_shade', cr, (C['shade'], 90.0), (z0, z1), 'up_cap_shade', 0.01, m=20, label=L['cap'])
    a, step, w = C['grooves']
    while a < 90.0:
        band('cap_groove_%d' % round(a), cr, (a - w / 2, a + w / 2), C['groove_z'], 'up_cap_groove' if a < C['shade'] else 'up_cap_groove_dark',
             0.012, n=2, m=8, label=L['cap'])
        a += step
    band('cap_edge', cr, (-90.0, 90.0), C['edge'], 'up_cap_edge', 0.013, n=60, m=3, label=L['cap'])
    band('cap_glint', cr, C['glint'], C['edge'], 'cream_print', 0.014, n=20, m=3, label=L['cap'])
    br, bh = C['boss']; zt = cp[-1][1]
    keep(pw_lathe_z(K, 'rb_wash_cap_boss', [(0.0, zt - 0.002), (br, zt - 0.002), (br, zt + bh), (0.0, zt + bh)], rb_flat('up_cap_shade'), c, 96),
         L['cap'])
    for ob in set(K.col.objects) - before:
        rb_toward(ob, 2.0)
    # the spout, from the cap's top: a tube along its path, shaded by its own surface; the bore of its cut tip
    S = P['spout']; world, pts = rb_wash_spout_path(S)
    start = cp[-1][1] * math.cos(math.radians(10.0))
    pts[:6] = [(0.0, start + C['boss'][1] + (S['rise'] - start - C['boss'][1]) * k / 6) for k in range(6)]
    path = [world(u, v) for u, v in pts]
    path[0] = Vector((0.0, 0.0, cp[-1][1] + C['boss'][1]))
    tone = lambda n: rb_lin(RB_FLAT[n])
    mat = rb_wash_toon('rb_wash_spout', 0.45, [tone('up_spout_shade'), tone('up_spout'), tone('up_spout_light')], 0.35, tone('up_spout_rim'))
    sp = K.sweep('rb_wash_spout', path, S['r'], mat, seg=64)
    # where its light starts: lower on the rise and the first bend, higher on the run down, which faces the light more
    i0, i1 = 6 + 15 + 3, 6 + 15 + 3 + 14; lo, hi = S['light_step']
    attr = sp.data.color_attributes.new('light_step', 'FLOAT_COLOR', 'POINT')
    for k in range(len(sp.data.vertices)):
        f = lo + (hi - lo) * min(1.0, max(0.0, (k // 64 - i0) / (i1 - i0)))
        attr.data[k].color = (f, f, f, 1.0)
    keep(sp, L['spout'], 60); rb_toward(sp, 2.05)
    d = (path[-1] - path[-2]).normalized(); a = d.cross(Vector((0.0, 0.0, 1.0))).normalized(); b = d.cross(a)
    vs = [tuple(path[-1] + d * 0.001 + (a * math.cos(2 * math.pi * k / 48) + b * math.sin(2 * math.pi * k / 48)) * S['bore']) for k in range(48)]
    ob = mesh(K, 'rb_wash_bore', vs, [tuple(range(48))], rb_flat('up_bore'), False)
    pw_clean_water(ob); ob['part_label'] = L['spout']; ob.pass_index = 73; rb_toward(ob, 2.05)
    return {'hosts': hosts, 'labels': L, 'P': {'bottle': c}}
