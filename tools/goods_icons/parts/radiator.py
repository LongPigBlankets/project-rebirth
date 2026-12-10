# The radiator (Hot Water), after its approved Sunburst mockup: a cream cast-iron column radiator of seven sections
# standing on two feet, each section a tall flat column with domed ends, joined to its neighbours by short round
# necks near its top and its bottom. A brass angle valve with a red handwheel on top screws into the bottom of the
# left end; a plug closes the top of the left end. Three orange heat lines rise over it. The seven sections are the
# same size and evenly spaced (the mockup draws the two end ones wider); the heat lines are the mockup's middle one,
# traced (prints_hot_water.json), set evenly over the middle of the radiator. The cast iron, the brass and the red
# wheel are shaded in flat tones by the cosine between their surface and the set's light, worked out from the normal
# (as the droplets are), with a rim tone where they turn away from the camera. Lengths are in the sections' pitch
# (1 = 98.5 px of the 1024 px mockup); x runs to screen right from the middle section, z up from the floor.
RB_RADIATOR = {
    'sections': 7, 'face': 0.43, 'depth': 0.32, 'round': 2.0,      # half width and half depth of a column; its squareness
    'z': (0.86, 5.19),                  # a section's bottom and top (its ends are domes as tall as it is half wide)
    'necks': (1.43, 4.55), 'neck': (0.26, 0.15),                            # the necks' heights, their half height and half depth
    # the two end sections are cast with a leg: (height, half width, half depth) from the floor up to where the
    # column reaches its full width; a flared pad, a narrow ankle
    'leg': ((0.0, 0.33, 0.36), (0.05, 0.345, 0.37), (0.12, 0.34, 0.36), (0.22, 0.30, 0.32), (0.40, 0.28, 0.29),
            (0.58, 0.29, 0.29), (0.74, 0.34, 0.31), (0.86, 0.40, 0.32), (0.95, 0.43, 0.32)),
    'plug': (0.40, 0.20),               # the plug in the top of the left end: radius, how far it stands out
    # the angle valve: the boss on the radiator it screws into (radius, length), the union from it (radius, nut
    # radius, nut length), its upright body (radius, bottom and top from the inlet's height), the bonnet on the body
    # (radius, height), the stem (radius), the handwheel (gap to the column, height over the inlet, radius,
    # thickness), its hub and spokes (radius) and the brass cap on the hub (radius, height)
    'valve': {'boss': (0.42, 0.22), 'union': (0.17, 0.31, 0.15), 'body': (0.36, -0.38, 0.32), 'bonnet': (0.19, 0.16),
              'stem': 0.09, 'wheel': (0.06, 0.85, 0.64, 0.17), 'hub': 0.16, 'spoke': 0.045, 'cap': (0.13, 0.08)},
    'heat': {'x': (-1.45, 0.0, 1.45), 'v': 5.23, 'scale': 1.45},   # the heat lines: where they stand, how high their foot is on screen, their size
    # the tones: below the first cosine the shade, above the second the light; the rim where the surface turns away
    'tones': {'cream': (0.39, 0.884, 0.34), 'brass': (0.45, 0.90, 0.40), 'red': (0.45, 0.93, 0.45)},
}


def rb_rad_toon(name, steps, colours, rim_colour):
    """Shade and middle tone by the cosine between the surface and the set's light; the light where the surface
    reflects the light into the camera (the cosine to the half-way direction between the light and the camera:
    a glossy reflection, as on enamel and polished brass); a rim tone where the surface turns away from the camera.
    steps = (shade below, reflection above, rim above)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, link = nt.nodes.new, nt.links.new
    out, emis, geo = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = SUN_DIR
    link(geo.outputs['Normal'], dot.inputs[0])
    half = (Vector(SUN_DIR) + RB_VIEW['back']).normalized()
    hdot = N('ShaderNodeVectorMath'); hdot.operation = 'DOT_PRODUCT'; hdot.inputs[1].default_value = tuple(half)
    link(geo.outputs['Normal'], hdot.inputs[0])
    lw = N('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5

    def over(value, step):
        g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; link(value, g.inputs[0]); g.inputs[1].default_value = step
        return g.outputs['Value']

    def mix(fac, a, b):
        x = N('ShaderNodeMixRGB'); link(fac, x.inputs['Fac'])
        for slot, c in (('Color1', a), ('Color2', b)):
            if isinstance(c, tuple):
                x.inputs[slot].default_value = (*c, 1)
            else:
                link(c, x.inputs[slot])
        return x.outputs['Color']
    col = mix(over(dot.outputs['Value'], steps[0]), colours[0], colours[1])
    col = mix(over(hdot.outputs['Value'], steps[1]), col, colours[2])
    col = mix(over(lw.outputs['Facing'], steps[2]), col, rim_colour)
    link(col, emis.inputs['Color']); link(emis.outputs[0], out.inputs[0])
    return m


def rb_rad_solid(K, name, rings, mat, place, n=64, p=2.5):
    """A smooth solid from rings along its axis: (t, half width, half depth), a zero ring closing an end with a point;
    place(x, y, t) puts a point of it in the world."""
    rings = list(rings)
    if rings[0][1] > 1e-6:                    # close an open end flat
        rings.insert(0, (rings[0][0], 0.0, 0.0))
    if rings[-1][1] > 1e-6:
        rings.append((rings[-1][0], 0.0, 0.0))
    vs, faces, idx = [], [], []
    for t, a, b in rings:
        if a < 1e-6:
            idx.append([len(vs)]); vs.append(tuple(place(0.0, 0.0, t)))
            continue
        row = []
        for k in range(n):
            th = 2 * math.pi * k / n; c, s = math.cos(th), math.sin(th)
            x = a * math.copysign(abs(c) ** (2 / p), c); y = b * math.copysign(abs(s) ** (2 / p), s)
            row.append(len(vs)); vs.append(tuple(place(x, y, t)))
        idx.append(row)
    for r0, r1 in zip(idx, idx[1:]):
        if len(r0) == 1:
            faces += [(r0[0], r1[k], r1[(k + 1) % n]) for k in range(n)]
        elif len(r1) == 1:
            faces += [(r0[k], r1[0], r0[(k + 1) % n]) for k in range(n)]
        else:
            faces += [(r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]) for k in range(n)]
    return mesh(K, name, vs, faces, mat, True)


def rb_rad_domed(z0, z1, a, b, steps=14):
    """Rings for a column with domed ends as tall as it is half wide."""
    dome = [(math.sin(math.radians(90.0 * j / steps)), a * (1 - math.cos(math.radians(90.0 * j / steps)))) for j in range(steps + 1)]
    m = max(1, round((z1 - z0 - 2 * a) / 0.25))         # rings up the straight part too, so its normals stay level
    mid = [(z0 + a + (z1 - z0 - 2 * a) * j / m, a, b) for j in range(1, m)]
    return [(z0 + h, a * s, b * s) for s, h in dome] + mid + [(z1 - h, a * s, b * s) for s, h in reversed(dome)]


def rb_rad_rounded(t0, t1, r, e, steps=8):
    """Rings for a round plug from t0 out to t1, its outer edge rounded off with radius e."""
    return [(t0, r, r)] + [(t1 - e + e * math.sin(math.radians(90.0 * j / steps)), r - e + e * math.cos(math.radians(90.0 * j / steps)),
                            r - e + e * math.cos(math.radians(90.0 * j / steps))) for j in range(steps + 1)]


def rb_radiator(K, P=RB_RADIATOR):
    L = {'odd': 1, 'even': 2, 'necks': 3, 'valve': 4, 'wheel': 5, 'heat': 6}; hosts = []
    tone = lambda n: rb_lin(RB_FLAT[n])

    def toon(key, base):
        return rb_rad_toon('rb_radiator_' + base, P['tones'][key], [tone(base + '_shade'), tone(base), tone(base + '_light')], tone(base + '_rim'))
    cream, brass, red = toon('cream', 'hw_cream'), toon('brass', 'hw_brass'), toon('red', 'hw_wheel')

    def keep(ob, label, smooth=80):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); pw_clean_water(ob); hosts.append(ob.name)
        return ob
    up_z = lambda cx, cy=0.0, cz=0.0: (lambda x, y, t: Vector((cx + x, cy + y, cz + t)))
    along_x = lambda cx, cz, sign=-1.0: (lambda x, y, t: Vector((cx + sign * t, y, cz + x)))       # its axis along x, outward
    n, a, b, pw = P['sections'], P['face'], P['depth'], P['round']; z0, z1 = P['z']
    xs = [k - (n - 1) / 2 for k in range(n)]
    for k, x in enumerate(xs):
        lab = L['odd'] if k % 2 == 0 else L['even']
        rings = rb_rad_domed(z0, z1, a, b)
        if k in (0, n - 1):                   # cast with its leg: the leg's rings, then the column from full width up
            top = P['leg'][-1][0] + 0.05
            rings = list(P['leg']) + [r for r in rings if r[0] > top and (r[1] >= a - 1e-9 or r[0] > (z0 + z1) / 2)]
        keep(rb_rad_solid(K, 'rb_radiator_section_%d' % k, rings, cream, up_z(x), p=pw), lab)
    # the necks between the sections: oval, as tall as the mockup's but flatter front to back, so each one meets the
    # rounded column along a near-upright line rather than a pointed curve
    hz, hy = P['neck']
    for k in range(n - 1):
        for j, zn in enumerate(P['necks']):
            keep(rb_rad_solid(K, 'rb_radiator_neck_%d_%d' % (k, j), [(0.0, hz, hy), (1.0, hz, hy)], cream, along_x(xs[k], zn, 1.0), p=2.0), L['necks'])
    # the plug in the top of the left end, the boss the valve screws into at its bottom: cast with the end section
    # (its label), their outer edges well rounded
    left = xs[0] - a
    r, out = P['plug']
    keep(rb_rad_solid(K, 'rb_radiator_plug', rb_rad_rounded(-0.3, out, r, 0.18),
                      cream, along_x(left, P['necks'][1]), p=2.0), L['odd'])
    V = P['valve']; zv = P['necks'][0]
    r, out = V['boss']
    keep(rb_rad_solid(K, 'rb_radiator_boss', rb_rad_rounded(-0.3, out, r, 0.12),
                      cream, along_x(left, zv), p=2.0), L['odd'])
    # the valve: a union out of the boss into its upright body, the bonnet and stem up from the body, the wheel on top
    ru, rn, ln = V['union']; rb_, b0, b1 = V['body']; wg, wh, wr, wt = V['wheel']
    xw = left - wg - wr                                   # the wheel, the stem and the body on one upright axis
    x0 = left - out                                       # the boss's face
    keep(rb_rad_solid(K, 'rb_radiator_valve_nut', [(-0.01, rn * 0.9, rn * 0.9), (0.02, rn, rn), (ln - 0.02, rn, rn), (ln, rn * 0.9, rn * 0.9)],
                      brass, along_x(x0, zv), p=2.0), L['valve'])
    keep(rb_rad_solid(K, 'rb_radiator_valve_union', [(ln - 0.02, ru, ru), (x0 - xw, ru, ru)], brass, along_x(x0, zv), p=2.0), L['valve'])
    body = [(zv + b0 + h, rb_ * s, rb_ * s) for s, h in ((0.75, 0.0), (0.9, 0.025), (0.97, 0.06), (1.0, 0.11))]
    body += [(zv + b1 - h, rb_ * s, rb_ * s) for s, h in ((1.0, 0.06), (0.95, 0.02), (0.85, 0.0))]
    keep(rb_rad_solid(K, 'rb_radiator_valve_body', body, brass, up_z(xw), p=2.0), L['valve'])
    rbn, hbn = V['bonnet']; zb = zv + b1
    keep(rb_rad_solid(K, 'rb_radiator_valve_bonnet', [(zb - 0.02, rbn, rbn), (zb + hbn - 0.02, rbn, rbn), (zb + hbn, rbn * 0.88, rbn * 0.88)],
                      brass, up_z(xw), p=2.0), L['valve'])
    zw = zv + wh; w0, w1 = zw - wt / 2, zw + wt / 2
    keep(rb_rad_solid(K, 'rb_radiator_valve_stem', [(zb + hbn - 0.01, V['stem'], V['stem']), (w0 + 0.01, V['stem'], V['stem'])], brass, up_z(xw), p=2.0), L['valve'])
    # the handwheel: a ring (an oval tube, half as tall as it is wide) on four spokes from a hub
    tr, tz = wt * 0.75, wt / 2; R = wr - tr; nu, nv = 96, 24
    vs = [Vector((xw + (R + tr * math.cos(v)) * math.cos(u), (R + tr * math.cos(v)) * math.sin(u), zw + tz * math.sin(v)))
          for u in (2 * math.pi * i / nu for i in range(nu)) for v in (2 * math.pi * j / nv for j in range(nv))]
    faces = [(i * nv + j, i * nv + (j + 1) % nv, ((i + 1) % nu) * nv + (j + 1) % nv, ((i + 1) % nu) * nv + j) for i in range(nu) for j in range(nv)]
    keep(mesh(K, 'rb_radiator_wheel', [tuple(v) for v in vs], faces, red, True), L['wheel'])
    rh = V['hub']
    keep(rb_rad_solid(K, 'rb_radiator_wheel_hub', [(w0 + 0.02, rh, rh), (w1 - 0.02, rh, rh)], red, up_z(xw), p=2.0), L['wheel'])
    for s in range(4):
        u = math.radians(45.0 + 90.0 * s); d = Vector((math.cos(u), math.sin(u), 0.0))
        spoke = K.sweep('rb_radiator_wheel_spoke_%d' % s, [Vector((xw, 0.0, zw)) + d * (rh * 0.5), Vector((xw, 0.0, zw)) + d * (R + tr * 0.3)], V['spoke'], red, seg=24)
        keep(spoke, L['wheel'])
    rc, hc = V['cap']
    keep(rb_rad_solid(K, 'rb_radiator_valve_cap', [(w1 - 0.01, rc, rc), (w1 + hc - 0.02, rc, rc), (w1 + hc, rc * 0.8, rc * 0.8)], brass, up_z(xw), p=2.0), L['valve'])
    # the heat lines, flat in front of the camera
    right, up = RB_VIEW['right'], RB_VIEW['up']; prints = json.loads((RB_PARTS_DIR / 'prints_hot_water.json').read_text())
    H = P['heat']
    for k, x in enumerate(H['x']):
        wrap = lambda u, v, x=x: right * (x + u * H['scale']) + up * (H['v'] + v * H['scale'])
        ob = rb_print(K, 'rb_radiator_heat_%d' % k, [tuple(q) for q in prints['heat']], wrap, rb_flat('hw_heat'), L['heat'], max_edge=0.05)
        ob = rb_print(K, 'rb_radiator_heat_light_%d' % k, [tuple(q) for q in prints['light']], wrap, rb_flat('hw_heat_light'), L['heat'], max_edge=0.05)
        rb_toward(ob, 0.01)
    return {'hosts': hosts, 'labels': L, 'P': {'radiator': (0.0, 0.0)}}
