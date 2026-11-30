# The tall gas cylinder: a steel cylinder in a foot ring, with a brass valve, a handwheel, a
# pressure gauge and a label wrapped all the way round. After the approved 2D Oxygen and Nitrogen
# icons, a little stouter (they fill only a third of a square icon) and with a deeper label. It is
# about 3.6 times as tall as its body is wide (the owner asked for 20% more than the first 3.0).
# The body's width is D = 1. The icon and the prop share these tables.
RB_TALL_CYLINDER = {
    'R': 0.5, 'z_body': 0.06, 'z_shoulder': 2.604, 'z_top': 2.979, 'r_top': 0.150,
    'foot': (0.555, 0.0, 0.195, 0.022),          # radius, from, to, how much its edges are rounded
    'foot_slots': (0.265, 0.185, 0.062, 0.128),  # at +-u along the front, width, from, to
    'band': (1.320, 1.880, 0.005),               # the label: from, to, how far proud
    'split': 1.600,                              # a two-colour body changes colour here, hidden behind the label
    'neck': (0.222, 2.964, 3.089),               # the neck ring: radius, from, to
    'valve': ((0.122, 3.084, 3.149), (0.082, 3.149, 3.354), (0.110, 3.349, 3.404), (0.058, 3.399, 3.494)),      # brass, from the bottom: radius, from, to
    'wheel': (0.285, 3.482, 3.626, 9, 0.80),     # handwheel: radius, from, to, how many grips show across the front, share of each step that is grip
    'outlet': (3.249, ((0.072, 0.060, 0.205), (0.046, 0.195, 0.330))),      # its height; brass, from the valve out: radius, from x, to x
    'gauge': (0.515, 3.284, 0.218, 0.178, 0.10), # centre x and z, radius of the case and of the face, depth
    'mark': (0.73, 0.385, -0.035),               # the lettering's greatest width and height, and how far left it sits, clear of most of the dots
}

# Colours and marks (owner, 2026-11-30): oxygen red, nitrogen royal blue, hydrogen white, carbon
# dioxide a mid grey, and carbon monoxide half and half, light grey below and darker grey above.
RB_CYLINDER_GOODS = {
    'oxygen':          {'revision': 'oxygen_v1', 'body': 'enamel_red', 'formula': 'O2', 'dots_dark_below': 36},
    'nitrogen':        {'revision': 'nitrogen_v1', 'body': 'enamel_royal', 'formula': 'N2', 'dots_dark_below': 36},
    'hydrogen':        {'revision': 'hydrogen_v1', 'body': 'enamel_white', 'formula': 'H2', 'pale': True},
    'carbon_monoxide': {'revision': 'carbon_monoxide_v1', 'body': 'enamel_light_grey', 'top': 'enamel_dark_grey', 'formula': 'CO', 'dots_dark_below': 36},
    'carbon_dioxide':  {'revision': 'carbon_dioxide_v1', 'body': 'enamel_grey', 'formula': 'CO2', 'dots_dark_below': 36},
}

# Air & Noble Gases: a colour and a mark for each gas, so that no cylinder stands for several (owner,
# 2026-11-30). The icon shows all seven. Sky blue, emerald, violet and gold are the approved 2D
# icon's; its blue argon and red neon are now too close to nitrogen and oxygen. Radon completes the
# noble gases in the icon, but the catalogue has no such grade, so it has no prop (grade None).
RB_AIR_GASES = {
    'compressed_air': {'grade': 1, 'body': 'enamel_sky', 'mark': {'wind': True}},
    'helium':         {'grade': 4, 'body': 'enamel_gold', 'mark': {'formula': 'He'}},
    'neon':           {'grade': 3, 'body': 'enamel_magenta', 'mark': {'formula': 'Ne'}},
    'argon':          {'grade': 2, 'body': 'enamel_teal', 'mark': {'formula': 'Ar'}},
    'krypton':        {'grade': 3, 'body': 'enamel_emerald', 'mark': {'formula': 'Kr'}},
    'xenon':          {'grade': 3, 'body': 'enamel_violet', 'mark': {'formula': 'Xe'}},
    'radon':          {'grade': None, 'body': 'enamel_olive', 'mark': {'formula': 'Rn'}},
}
RB_AIR_GROUP = {
    'revision': 'air_gas_v2',
    'rows': (('compressed_air', 'helium'), ('neon', 'argon', 'krypton'), ('xenon', 'radon')),      # from the back: 2, 3, 2, as near to a diamond as seven come
    'apart': (1.28, 3.15),                      # between neighbours in a row, and between rows: just enough for every mark to clear the handwheels and shoulders in front
    'labels': ((5, 6), (3, 4), (1, 2)),         # each row's two part labels: cylinders in one row never overlap, so they share
    'band': (1.985, 2.575, 0.005),              # right under the shoulder, so that the rows behind show their labels
    'mark': (0.58, 0.395, 0.0),                 # narrow enough to show between the handwheels in front
}
RB_WIND_MARK = {                                # three strokes, the longest curling over: (points, then an arc: centre, radius, from, to)
    'width': 0.068,
    'strokes': ((((-0.34, -0.13),), (0.17, 0.03, 0.16, -90, 168)), (((-0.29, -0.015), (0.13, -0.015)), None), (((-0.21, 0.10), (-0.06, 0.10)), None)),
}


def rb_cylinder_mark(mark, width, height):
    """A mark as lettering, [(text, u, v, width, height)], and strokes, [points] and their width."""
    if 'formula' in mark:
        return [(mark['formula'], 0.0, 0.0, width, height)], [], 0.0
    lines = []; k = width / 0.74
    for points, arc in RB_WIND_MARK['strokes']:
        pts = list(points)
        if arc:
            cx, cz, r, t0, t1 = arc; n = 24
            pts += [(cx + r * math.cos(math.radians(t0 + (t1 - t0) * q / n)), cz + r * math.sin(math.radians(t0 + (t1 - t0) * q / n))) for q in range(n + 1)]
        lines.append([(x * k, y * k) for x, y in pts])
    return [], lines, RB_WIND_MARK['width'] * k


def rb_tall_profile(P, steps=32, power=2.5):
    """The shell from its foot to its neck, as (r, z). The shoulder is a superellipse, which leaves
    the wall gradually: after a plain ellipse the edges between tones have a corner at the join."""
    R, zs, zt, rt = P['R'], P['z_shoulder'], P['z_top'], P['r_top']
    turn = [math.radians(90 * k / steps) for k in range(1, steps + 1)]; e = 2 / power
    return [(R, P['z_body']), (R, P['split']), (R, zs - 0.012), (R, zs)] + [(rt + (R - rt) * max(0.0, math.cos(t)) ** e, zs + (zt - zs) * math.sin(t) ** e) for t in turn[:-1]] + [(rt, zt)]


def rb_tall_valve(K, P, L, add, gauge=True):
    """The brass valve, its handwheel and the pressure gauge; without the gauge, the valve keeps a
    short outlet. add(ob, label) records each part."""
    c = (0.0, 0.0); cream = rb_flat('cream_print'); brass_m = rb_toon('brass', lights=(), tones=3)

    def brass(name, r, a, b, place=None):
        e = 0.008
        ob = pw_lathe_z(K, name, [(0.0, a), (r - e, a), (r, a + e), (r, b - e), (r - e, b), (0.0, b)], brass_m, c, 64)
        if place:
            for v in ob.data.vertices:
                v.co = place(v.co)
        return add(ob, L['valve'])
    for k, (r, a, b) in enumerate(P['valve']):
        brass('rb_tall_valve_%d' % k, r, a, b)
        if b - a > 0.03:
            rb_strip(K, 'rb_tall_valve_glint_%d' % k, lambda z, r=r: r, c, (30.0, 54.0), (a + 0.012, b - 0.012), L['valve'], 0.003)
            rb_strip(K, 'rb_tall_valve_shade_%d' % k, lambda z, r=r: r, c, (-80.0, -40.0), (a + 0.008, b - 0.008), L['valve'], 0.003, mat=rb_tone('brass', 0))
    for k, (r, z) in enumerate(((P['valve'][0][0], P['valve'][0][2]), (P['valve'][2][0], P['valve'][2][1]), (P['valve'][2][0], P['valve'][2][2]))):
        rb_line(pw_circle_z(K, 'rb_tall_valve_line_%d' % k, c, z + (E if k != 1 else -E), r + E, L['valve']))
    zo, pipes = P['outlet']; pipes = pipes if gauge else pipes[:1]
    for k, (r, a, b) in enumerate(pipes):
        brass('rb_tall_outlet_%d' % k, r, a, b, place=lambda v: Vector((v.z, v.y, zo - v.x)))
        rb_print(K, 'rb_tall_outlet_glint_%d' % k, [(a + 0.016, 0.0), (b - 0.016, 0.0), (b - 0.016, 1.0), (a + 0.016, 1.0)],
                 lambda u, v, r=r: Vector((u, -(r + 0.003) * math.cos(math.radians(28 + 24 * v)), zo + (r + 0.003) * math.sin(math.radians(28 + 24 * v)))), cream, L['valve'], max_edge=0.4)
    r = pipes[0][0]; x = pipes[0][2]
    rb_line(tagged_line(K, 'rb_tall_outlet_line', [(x + E, -(r + E) * math.cos(math.radians(t)), zo + (r + E) * math.sin(math.radians(t))) for t in range(-88, 89, 8)], L['valve']))

    # Handwheel: grips in the ribbed caps' way, each one flat tone, with gaps in the ink colour.
    wr, w0, w1, grips, share = P['wheel']; e = 0.034
    edge = [(wr - e + e * math.cos(math.radians(t)), z + e * math.sin(math.radians(t))) for z, span in ((w0 + e, range(-90, 1, 15)), (w1 - e, range(0, 91, 15))) for t in span]
    wheel = add(pw_lathe_z(K, 'rb_tall_wheel', [(0.0, w0)] + edge + [(0.0, w1)], rb_flat('bore'), c, 128), L['wheel'])
    wheel.data.materials.append(rb_tone('cap_steel', 1))
    for poly in wheel.data.polygons:
        if poly.normal.z > 0.9:
            poly.material_index = 1
    on_wheel = rb_profile_radius(edge); step = 168.0 / grips
    for k in range(grips):
        mid = 84.0 - step * (k + 0.5); half = step * share / 2
        tone = (rb_tone('cap_steel', 2, 0.85), rb_tone('cap_steel', 2, 0.40), rb_tone('cap_steel', 2), rb_tone('cap_steel', 1), rb_tone('cap_steel', 0))[min(4, int(k * 5 / grips))]
        rb_strip(K, 'rb_tall_grip_%d' % k, on_wheel, c, (mid - half, mid + half), (w0 + 0.022, w1 - 0.010), L['wheel'], 0.004, n=3, m=10, mat=tone)

    if not gauge:
        return
    # Pressure gauge, facing the camera.
    gx, gz, gr, fr_, depth = P['gauge']; face_at = -depth / 2
    turn = lambda v: Vector((gx + v.x, -v.z, gz + v.y))         # a lathe made round Z, turned to face -Y
    case = pw_lathe_z(K, 'rb_tall_gauge', [(0.0, -depth / 2), (gr - 0.014, -depth / 2), (gr, -depth / 2 + 0.014), (gr, depth / 2 - 0.014), (gr - 0.014, depth / 2), (0.0, depth / 2)], rb_toon('steel_dark', lights=(), tones=3), c, 128)
    dial = pw_lathe_z(K, 'rb_tall_dial', [(0.0, depth / 2 - 0.02), (fr_, depth / 2 - 0.02), (fr_, depth / 2 + 0.006), (0.0, depth / 2 + 0.006)], cream, c, 128)
    for ob in (case, dial):
        for v in ob.data.vertices:
            v.co = turn(v.co)
    add(case, L['gauge']); add(dial, L['face'])
    on_dial = lambda lift: (lambda u, v: Vector((gx + u, face_at - 0.006 - lift, gz + v)))
    ink = rb_flat('ink_print'); polar = lambda r_, t: (r_ * math.cos(math.radians(t)), r_ * math.sin(math.radians(t)))
    for k, t in enumerate(range(-45, 226, 45)):
        rb_print(K, 'rb_tall_tick_%d' % k, rb_polyline_outline([polar(fr_ * 0.66, t), polar(fr_ * 0.90, t)], 0.018), on_dial(0.002), ink, L['face'], max_edge=0.5)
    rb_print(K, 'rb_tall_needle', rb_polyline_outline([polar(fr_ * 0.42, 248), polar(fr_ * 0.74, 68)], 0.024), on_dial(0.003), ink, L['face'], max_edge=0.5)
    rb_print(K, 'rb_tall_hub', [polar(0.032, t) for t in range(0, 360, 15)], on_dial(0.004), ink, L['face'], max_edge=0.5)


def rb_tall_cylinder(K, body, formula=None, top=None, pale=False, mark=None, gauge=True, labels=None, at=(0.0, 0.0), P=RB_TALL_CYLINDER):
    """`top` is the colour of the upper half, if it differs. `pale` is a body too pale for cream
    reflections (the prop gives its label navy edges). `mark` replaces `formula`. For a
    group: no `gauge` (it would cover its neighbours' marks), `labels` = the two part labels to use,
    and `at` = where it stands."""
    before = set(K.col.objects)
    L = {'body': 1, 'band': 2, 'foot': 3, 'valve': 4, 'wheel': 5, 'gauge': 6, 'face': 7}; hosts = []; c = (0.0, 0.0)
    if labels:                                                  # neighbouring parts still differ
        a, b = labels; L = {'body': a, 'band': b, 'foot': b, 'valve': a, 'wheel': b}
    top = top or body; R = P['R']
    body_m, top_m, steel_m = (rb_toon(n, lights=(), tones=3) for n in (body, top, 'cap_steel'))

    def add(ob, label, clean=True):
        ob['part_label'] = label; hosts.append(ob.name)
        return pw_clean_water(ob) if clean else ob

    # Shell: one piece, with its two halves' colours meeting behind the label.
    prof = rb_tall_profile(P); radius = rb_profile_radius(prof)
    shell = add(pw_lathe_z(K, 'rb_tall_shell', [(0.0, P['z_body'])] + prof + [(0.0, P['z_top'])], body_m, c, 160), L['body'], clean=False)
    shell.data.materials.append(top_m)
    for poly in shell.data.polygons:
        if poly.center.z > P['split']:
            poly.material_index = 1
    z0, z1, proud = P['band']; rb = R + proud
    add(pw_lathe_z(K, 'rb_tall_band', [(0.0, z0), (rb, z0), (rb, z1), (0.0, z1)], rb_toon('cream', lights=(), tones=3), c, 160), L['band'], clean=False)
    for k, (a, b) in enumerate(((P['foot'][2] + 0.055, z0 - 0.045), (z1 + 0.045, P['z_top'] - 0.105))):
        rb_strip(K, 'rb_tall_glint_%d' % k, radius, c, (33.0, 48.0), (a, b), L['body'], 0.004)
        rb_strip(K, 'rb_tall_thin_glint_%d' % k, radius, c, (54.0, 58.0), (a, b if k == 0 else b - 0.09), L['body'], 0.004)
    if pale:                                                    # cream hardly shows on white: edge its reflections in grey
        for k, (a, b) in enumerate(((P['foot'][2] + 0.055, z0 - 0.045), (z1 + 0.045, P['z_top'] - 0.105))):
            rb_strip(K, 'rb_tall_glint_edge_%d' % k, radius, c, (29.5, 33.0), (a, b), L['body'], 0.004, mat=rb_tone(body, 0))

    # Foot ring: a bright upper edge and two slots.
    fr, f0, f1, fe = P['foot']
    add(pw_lathe_z(K, 'rb_tall_foot', [(0.0, f0), (fr - fe, f0), (fr, f0 + fe), (fr, f1 - fe), (fr - fe, f1), (0.0, f1)], steel_m, c, 160), L['foot'])
    foot = lambda z: fr
    rb_strip(K, 'rb_tall_foot_edge', foot, c, (-78.0, 78.0), (f1 - fe - 0.018, f1 - fe - 0.004), L['foot'], 0.003, n=48, m=2, mat=rb_tone('cap_steel', 2, 0.70))
    rb_strip(K, 'rb_tall_foot_lit', foot, c, (56.0, 68.0), (f0 + fe, f1 - fe - 0.022), L['foot'], 0.003, mat=rb_tone('cap_steel', 2))
    su, sw, s0, s1 = P['foot_slots']
    for k, u in enumerate((-su, su)):
        rb_patch(K, 'rb_tall_slot_edge_%d' % k, u - sw / 2 - 0.012, u + sw / 2, s0 - 0.012, s1, rb_wrap(fr + 0.004, 0.0), rb_tone('cap_steel', 2, 0.70), L['foot'])
        rb_patch(K, 'rb_tall_slot_%d' % k, u - sw / 2, u + sw / 2, s0, s1, rb_wrap(fr + 0.007, 0.0), rb_flat('bore'), L['foot'])

    # Neck ring (it shares the foot's label; they never touch), then the valve.
    nr, n0, n1 = P['neck']
    add(pw_lathe_z(K, 'rb_tall_neck', [(0.0, n0), (nr - 0.012, n0), (nr, n0 + 0.012), (nr, n1 - 0.016), (nr - 0.016, n1), (0.0, n1)], top_m, c, 96), L['foot'])
    rb_strip(K, 'rb_tall_neck_glint', lambda z: nr, c, (36.0, 66.0), (n0 + 0.026, n1 - 0.030), L['foot'], 0.004)

    rb_tall_valve(K, P, L, add, gauge)

    zm = (z0 + z1) / 2; mw, mh, shift = P['mark']
    on_band = lambda lift: (lambda u, v: rb_wrap(rb + lift, zm)(u + shift, v))
    texts, lines, thick = rb_cylinder_mark(mark or {'formula': formula}, mw, mh)
    for k, (text, du, dv, w, h) in enumerate(texts):
        rb_mark(K, 'rb_tall_mark' + ('_%d' % k if k else ''), {'formula': text}, lambda lift: (lambda u, v: on_band(lift)(u + du, v + dv)), L['band'], None, w, h)
    ends = thick / 2
    for k, pts in enumerate(lines):
        rb_print(K, 'rb_tall_stroke_%d' % k, rb_polyline_outline(pts, 2 * ends), on_band(0.006), rb_flat('ink_print'), L['band'])
        for q, (x, y) in enumerate((pts[0], pts[-1])):          # round ends
            rb_print(K, 'rb_tall_stroke_end_%d_%d' % (k, q), [(x + ends * math.cos(math.radians(a)), y + ends * math.sin(math.radians(a))) for a in range(0, 360, 20)], on_band(0.007), rb_flat('ink_print'), L['band'])
    if at != (0.0, 0.0):
        shift_by = (at[0], at[1], 0.0)
        for ob in set(K.col.objects) - before:
            for v in ob.data.vertices:
                v.co += Vector(shift_by)
            path = ob.get('line_path')
            if path:
                ob['line_path'] = [q + shift_by[i % 3] for i, q in enumerate(path)]
    return {'hosts': hosts, 'labels': L, 'P': P}


def rb_air_group(K, P=RB_TALL_CYLINDER, A=RB_AIR_GROUP):
    """Air & Noble Gases: seven cylinders standing in rows of two, three and two."""
    P = dict(P, band=A['band'], split=sum(A['band'][:2]) / 2, mark=A['mark']); hosts = []
    dx, dy = A['apart']
    for k, (row, labels) in enumerate(zip(A['rows'], A['labels'])):
        for i, gas in enumerate(row):
            g = RB_AIR_GASES[gas]; at = ((i - (len(row) - 1) / 2) * dx, ((len(A['rows']) - 1) / 2 - k) * dy)
            hosts += rb_tall_cylinder(K, g['body'], mark=g['mark'], gauge=False, labels=labels, at=at, P=P)['hosts']
    return {'hosts': hosts, 'P': P, 'A': A}
