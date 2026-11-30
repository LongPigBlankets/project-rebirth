"""Shared containers for liquids and chemicals: the tube rack, the sample bottle, the plastic
canister, the steel drum and the ISO frame tank.

Executed after rebirth_parts.py by render.py. Units: each part says which width is 1.

Glass. The kit draws solid surfaces only, so glass is a solid shell in one pale tone, and what is
inside it (the liquid, then the highlights on the glass) is slid toward the camera with
rb_toward() until it is drawn in front of the shell. The camera is orthographic, so sliding a
thing straight toward it does not move it in the picture.
"""


# ------------------------------------------------------------------ helpers
def rb_toward(ob, distance):
    """Slide a finished part (its mesh and any ink path) toward the camera."""
    shift = RB_VIEW['back'] * distance
    for v in ob.data.vertices:
        v.co += shift
    path = ob.get('line_path')
    if path:
        ob['line_path'] = [c + shift[i % 3] for i, c in enumerate(path)]
    return ob


def rb_box(K, name, x, y, z, mat, label, bevel=0.0):
    """A box from (min, max) ranges, with rounded edges."""
    vs = [(a, b, c) for c in z for b in y for a in x]
    ob = mesh(K, name, vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mat, False)
    if bevel:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=4, profile=0.5, affect='EDGES')
        bm.to_mesh(ob.data); bm.free(); pw_smooth(ob, 10)         # flat faces and flat bevel strips: no shading bleeds across a face
    noink(ob); ob['part_label'] = label
    return ob


def rb_profile_radius(profile):
    """r(z) along a vessel's outer profile, given as (r, z) points with z rising."""
    pts = sorted((z, r) for r, z in profile if r > 1e-6)

    def radius(z):
        for (z0, r0), (z1, r1) in zip(pts, pts[1:]):
            if z0 <= z <= z1:
                return r0 + (r1 - r0) * ((z - z0) / (z1 - z0) if z1 > z0 else 0.0)
        return pts[0][1] if z < pts[0][0] else pts[-1][1]
    return radius


def rb_strip(K, name, radius, centre, left, z, label, distance, n=8, m=24, mat=None):
    """A highlight (or a band of the flat colour `mat`) on an upright round surface: `left` = (from, to) in degrees to screen left of
    the side facing the camera, `z` = (from, to). It takes the label of whatever it is drawn
    over, so no line is drawn round it."""
    vs = []
    for j in range(m + 1):
        zz = z[0] + (z[1] - z[0]) * j / m; r = radius(zz) + 0.002
        for i in range(n + 1):
            a = RB_VIEW['facing'] - math.radians(left[0] + (left[1] - left[0]) * i / n)
            vs.append((centre[0] + r * math.sin(a), centre[1] - r * math.cos(a), zz))
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    ob = mesh(K, name, vs, fs, mat or rb_flat('cream_print'), False); pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
    return rb_toward(ob, distance)


def rb_liquid(K, name, profile, level, colour, centre, label, distance, tones=None):
    """A body of liquid: `profile` is its side from the axis at the bottom up to (r, level). Its
    flat surface takes the palette's lit tone, and its edge is inked."""
    r_top = profile[-1][0]
    ob = pw_lathe_z(K, name, profile + [(0.0, level)], rb_toon(colour, lights=(), tones=tones), centre, 128); ob['part_label'] = label
    ob.data.materials.append(pw_flat('rb_%s_surface' % colour, rb_lin(RB_PALETTE[colour]['ramp'][2])))
    clear = ob.data.attributes.get('icon_stipple_clear') or ob.data.attributes.new('icon_stipple_clear', 'FLOAT', 'CORNER')
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > level - 1e-4:
            poly.material_index = 1
            for li in poly.loop_indices:
                clear.data[li].value = 1.0
    rb_toward(ob, distance)
    front = [RB_VIEW['facing'] + math.radians(a) for a in range(-87, 88, 3)]       # the back half is the liquid's own boundary
    rb_toward(rb_line(tagged_line(K, name + '_edge', [(centre[0] + (r_top + E) * math.sin(a), centre[1] - (r_top + E) * math.cos(a), level + E) for a in front], label)), distance + 0.002)
    return ob


def rb_flat_print(K, name, outline, at, colour, label):
    return rb_print(K, name, outline, at, rb_flat(colour), label, max_edge=0.06)


def rb_regular(cx, cy, r, sides, turn_deg=0.0):
    return [(cx + r * math.cos(math.radians(turn_deg + 360.0 * k / sides)), cy + r * math.sin(math.radians(turn_deg + 360.0 * k / sides))) for k in range(sides)]


def rb_mark(K, name, mark, at, label, paper, width, height):
    """A mark centred on (0, 0) of a surface. `at(lift)` is the surface's wrap at that height.
    {'formula': text} is lettering; {'ring': True} is the aromatic ring (a hexagon round a
    circle), built from stacked filled shapes."""
    if 'formula' in mark:
        return rb_on_surface(K, formula_mesh(K.col, name + '_text', mark['formula'], rb_flat('ink_print'), width, height, chemical=True), at(0.006), label)
    r = height / 2
    for k, (outline, colour) in enumerate(((rb_regular(0, 0, r, 6, 30), 'ink_print'), (rb_regular(0, 0, r * 0.76, 6, 30), paper),
                                           (rb_regular(0, 0, r * 0.50, 40), 'ink_print'), (rb_regular(0, 0, r * 0.32, 40), paper))):
        rb_flat_print(K, '%s_ring_%d' % (name, k), outline, at(0.003 + 0.002 * k), colour, label)


# ------------------------------------------------------------------ tube rack
# Three stoppered tubes in a rack, after the approved 2D Amine icon, with fatter tubes and a deeper
# label so the liquid and the mark read at 60 px. Each tube stands in a whole ring on a rail that
# runs behind the tubes; the far side of the ring shows through the liquid.
RB_TUBE_RACK = {
    'x': (-0.385, 0.0, 0.385), 'r': 0.146, 'wall': 0.024,
    'z': (0.108, 1.165),                    # bottom and top of a tube
    'lip': (0.170, 0.046),                  # radius and height of the rim
    'cork': (0.120, 0.152, 1.145, 1.300),   # bottom r, top r, z0, z1
    'level': 0.664,
    'base': ((-0.750, 0.750), (-0.21, 0.21), (0.0, 0.10)),
    'posts': ((0.612, 0.702), (-0.13, 0.13), (0.08, 1.105)),   # the right-hand post; the left mirrors it
    'frame': ((-0.618, 0.618), (-0.22, -0.18), (0.752, 1.012)),
    'plate': ((-0.596, 0.596), (-0.24, -0.20), (0.776, 0.988)),
    'holder': (0.187, 0.160, 0.405, 0.462),   # rings round the tubes: outer r, inner r, z0, z1
    'rail': ((0.160, 0.195), (0.410, 0.457)), # behind the tubes: y, z
    'mark': (0.74, 0.168),                  # the lettering's greatest width and height
}


def rb_tube_rack(K, liquid, mark, rack='rack_teal', P=RB_TUBE_RACK):
    L = {'glass': 1, 'liquid': 2, 'cork': 3, 'base': 4, 'holder': 5, 'plate': 6, 'frame': 7}; hosts = []
    glass_m, rack_m, cork_m, plate_m = rb_toon('glass', lights=()), rb_toon(rack, lights=(), tones=3), rb_toon('cork', lights=(), tones=3), rb_flat('cream_print')
    shade, mid, lit = rb_tone(rack, 0), rb_tone(rack, 1), rb_tone(rack, 2); edge_m = rb_tone(rack, 2, 0.55); grey = rb_tone('glass', 0); cream = rb_flat('cream_print')
    r, w, (z0, z1), zl = P['r'], P['wall'], P['z'], P['level']; ri = r - w
    near, behind, surface, front, ring_at, frame_at, plate_at = 0.5, 1.1, 1.5, 2.2, 2.6, 3.2, 3.4      # how far each layer is slid toward the camera

    def panel(name, x, z, y, mat, label, lift=0.0):             # a rectangle on a face that looks at the camera
        pts = [(x[0], z[0]), (x[1], z[0]), (x[1], z[1]), (x[0], z[1])]
        return rb_toward(rb_print(K, 'rb_rack_' + name, pts, lambda u, v: Vector((u, y - 0.002, v)), mat, label, max_edge=0.5), lift)

    # Base: a dark top with a shadow under each tube and beside each post, a bright front edge.
    bx, by, bz = P['base']; base = rb_box(K, 'rb_rack_base', bx, by, bz, rack_m, L['base'], 0.018); hosts.append(base.name)
    pw_clean_water(base)
    flat = lambda u, v: Vector((u, v, bz[1] + 0.002))
    rb_print(K, 'rb_rack_base_top', [(bx[0] + 0.02, by[0] + 0.02), (bx[1] - 0.02, by[0] + 0.02), (bx[1] - 0.02, by[1] - 0.02), (bx[0] + 0.02, by[1] - 0.02)], flat, rb_blend(rack, 0, rack, 1, 0.70), L['base'], max_edge=0.5)
    for k, x in enumerate(P['x']):
        pts = [(x + 0.030 + 0.165 * math.cos(math.radians(t)), -0.01 + 0.125 * math.sin(math.radians(t))) for t in range(0, 360, 6)]
        rb_print(K, 'rb_rack_shadow_%d' % k, pts, lambda u, v: Vector((u, v, bz[1] + 0.003)), rb_blend(rack, 0, RB_INK_RGB, None, 0.25), L['base'], max_edge=0.2)
    front_z = (bz[0] + 0.018, bz[1] - 0.018)
    panel('base_lit', (bx[0] + 0.05, bx[0] + 0.15), front_z, by[0], lit, L['base']); panel('base_lit_thin', (bx[0] + 0.17, bx[0] + 0.19), front_z, by[0], lit, L['base'])
    panel('base_shade', (bx[1] - 0.34, bx[1] - 0.018), front_z, by[0], shade, L['base'])
    panel('base_edge', (bx[0] + 0.03, bx[1] - 0.03), (bz[1] - 0.016, bz[1] - 0.006), by[0] - 0.002, edge_m, L['base'])

    # Posts, and the rail behind the tubes.
    (a, b), py, pz = P['posts']; ry, rz = P['rail']
    for k, (x0, x1) in enumerate(((a, b), (-b, -a))):
        post = rb_box(K, 'rb_rack_post_%d' % k, (x0, x1), py, pz, rack_m, L['frame'], 0.014); pw_clean_water(post); hosts.append(post.name)
        m = 0.012; top = [(x0 + m, py[0] + m), (x1 - m, py[0] + m), (x1 - m, py[1] - m), (x0 + m, py[1] - m)]
        rb_print(K, 'rb_rack_post_top_%d' % k, top, lambda u, v: Vector((u, v, pz[1] + 0.002)), lit, L['frame'], max_edge=0.5)
        panel('post_lit_%d' % k, (x0 + 0.015, x0 + 0.032), (pz[0] + 0.05, pz[1] - 0.03), py[0], edge_m, L['frame'])
        panel('post_shade_%d' % k, (x1 - 0.034, x1 - 0.013), (pz[0] + 0.02, pz[1] - 0.016), py[0], shade, L['frame'])
    rail = rb_box(K, 'rb_rack_rail', (-a - 0.01, a + 0.01), ry, rz, rack_m, L['frame'], 0.006); pw_clean_water(rail); hosts.append(rail.name)

    ho, hi, hz0, hz1 = P['holder']; dark, through, pale = rb_liquid_tones(liquid)
    bowl = lambda rr, bottom: [(rr * math.sin(math.radians(t)), bottom + rr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 5)]
    outer, inner = bowl(r, z0) + [(r, z1)], bowl(ri, z0 + w) + [(ri, zl)]; radius, inside = rb_profile_radius(outer), rb_profile_radius(inner)
    for k, x in enumerate(P['x']):
        c = (x, 0.0); n = '_%d' % k
        tube = pw_lathe_z(K, 'rb_tube' + n, outer + [(0.0, z1)], glass_m, c, 96); tube['part_label'] = L['glass']; hosts.append(tube.name)
        lr, lh = P['lip']
        arc = [(lr - lh / 2 + lh / 2 * math.cos(math.radians(t)), z1 + lh / 2 * math.sin(math.radians(t))) for t in range(-90, 91, 10)]
        lip = pw_lathe_z(K, 'rb_tube_lip' + n, [(0.0, z1 - lh / 2)] + arc + [(0.0, z1 + lh / 2)], glass_m, c, 96)
        lip.data.materials.append(rb_tone('glass', 2, 0.65))
        for poly in lip.data.polygons:
            if poly.normal.z > 0.45:
                poly.material_index = 1                         # the bright top of the rim
        lip['part_label'] = L['holder']; pw_clean_water(lip); hosts.append(lip.name)
        on_lip = rb_profile_radius(arc)
        rb_strip(K, 'rb_lip_dark' + n, on_lip, c, (-72.0, -32.0), (z1 - lh * 0.40, z1 + lh * 0.08), L['holder'], 0.01, mat=grey)      # labelled like the holder, which it never touches, so its edge is inked

        # Cork: a paler top, a light and a shaded side, and specks.
        c0, c1, cz0, cz1 = P['cork']; side = [(c0, cz0), (c1, cz1 - 0.012)]; on_cork = rb_profile_radius(side)
        cork = pw_lathe_z(K, 'rb_cork' + n, [(0.0, cz0)] + side + [(c1 - 0.012, cz1), (0.0, cz1)], cork_m, c, 96); cork['part_label'] = L['cork']; hosts.append(cork.name)
        cork.data.materials.append(rb_tone('cork', 2))
        for poly in cork.data.polygons:
            if poly.normal.z > 0.9:
                poly.material_index = 1
        rb_line(pw_circle_z(K, 'rb_cork_line' + n, c, cz1 - 0.012 + E, c1 + E, L['cork']))
        rb_strip(K, 'rb_cork_lit' + n, on_cork, c, (34.0, 60.0), (cz0 + 0.03, cz1 - 0.020), L['cork'], 0.006, mat=rb_tone('cork', 2))
        for q, (left, zz, dl, dz) in enumerate(((22, 0.105, 5, 0.010), (8, 0.062, 4, 0.008), (-6, 0.110, 6, 0.009), (27, 0.060, 4, 0.009), (-17, 0.072, 5, 0.010), (13, 0.128, 3, 0.007), (50, 0.085, 5, 0.009), (-28, 0.115, 4, 0.008))):
            rb_strip(K, 'rb_cork_speck%s_%d' % (n, q), on_cork, c, (left - dl / 2, left + dl / 2), (cz0 + zz - dz / 2, cz0 + zz + dz / 2), L['cork'], 0.008, n=2, m=2, mat=rb_tone('cork', 0))

        # The liquid, and what shows through it: light down the back wall, the far side of the
        # holder's ring in the colour it takes through the liquid, and light gathered in the round bottom.
        liq = rb_liquid(K, 'rb_tube_liquid' + n, inner, zl, liquid, c, L['liquid'], near, tones=3); hosts.append(liq.name)
        seen = lambda part, left, z, mat, lift, on=inside: rb_strip(K, 'rb_tube_' + part + n, on, c, left, z, L['liquid'], lift, mat=mat)
        seen('light', (30.0, 66.0), (z0 + w + 0.045, zl - 0.002), rb_tone(liquid, 2), near + 0.01)
        seen('back', (-164.0, -146.0), (z0 + w + 0.03, zl), through, behind)
        reach = math.degrees(math.asin(ri * 0.975 / hi))
        seen('ring_far', (180.0 - reach, 180.0 + reach), (hz0, hz1), rb_blend(liquid, 0, rack, 1, 0.16), behind + 0.10, on=lambda z: hi)
        seen('ring_far_top', (180.0 - reach, 180.0 + reach), (hz1, hz1 + 0.010), rb_blend(liquid, 2, rack, 2, 0.25), behind + 0.10, on=lambda z: hi)
        seen('bottom', (-58.0, 22.0), (z0 + w + 0.010, z0 + w + 0.030), pale, near + 0.02)
        rb_liquid_surface(K, 'rb_tube' + n, liquid, c, zl, ri, L['liquid'], surface)

        # Reflections on the glass: over the liquid, then on the bare glass.
        over = lambda part, left, z, mat=None: rb_strip(K, 'rb_tube_' + part + n, radius, c, left, z, L['liquid'], front, mat=mat)
        bare = lambda part, left, z, mat=None: rb_strip(K, 'rb_tube_' + part + n, radius, c, left, z, L['glass'], 0.012, mat=mat)
        seen('bar', (25.0, 45.0), (z0 + 0.062, zl - 0.030), cream, front); over('right_bar', (-50.0, -44.0), (z0 + 0.14, zl - 0.05), pale)
        over('under_ring', (-56.0, 56.0), (hz0 - 0.024, hz0 + 0.004), rb_blend(liquid, 1, liquid, 0, 0.75))
        bare('bar_top', (22.0, 46.0), (1.052, z1 - lh / 2 - 0.008)); bare('bar_low', (22.0, 40.0), (0.990, 1.040))
        for part, left in (('side_left', (66.0, 76.0)), ('side_right', (-76.0, -66.0))):
            bare(part, left, (z0 + 0.06, z1 - lh / 2 - 0.012))
        bare('neck_grey', (-62.0, -34.0), (0.990, z1 - lh / 2 - 0.004), grey)

        # The holder's ring: its far half in place, its near half in front of the liquid.
        for part, (t0, t1), lift in (('far', (88.0, 272.0), 0.0), ('near', (-90.0, 90.0), ring_at)):
            ring = rb_arc_tube(K, 'rb_holder_%s%s' % (part, n), ho, hi, hz0, hz1, rb_az(t0), rb_az(t1), rack_m, L['holder'])
            for v in ring.data.vertices:                        # rb_arc_tube is centred on the axis
                v.co.x += x
            pw_clean_water(ring); rb_toward(ring, lift); hosts.append(ring.name)
        on_ring = lambda left, z, part, mat: rb_strip(K, 'rb_holder_' + part + n, lambda _z: ho, c, left, z, L['holder'], ring_at + 0.01, mat=mat)
        on_ring((26.0, 50.0), (hz0 + 0.006, hz1 - 0.004), 'lit', lit); on_ring((55.0, 60.0), (hz0 + 0.006, hz1 - 0.004), 'lit_thin', lit)
        on_ring((-86.0, -34.0), (hz0 + 0.004, hz1 - 0.004), 'shade', shade)
        rb_line(rb_toward(tagged_line(K, 'rb_holder_edge' + n, [(x + (ho + E) * math.sin(t), -(ho + E) * math.cos(t), hz1 + E) for t in (RB_VIEW['facing'] + math.radians(d) for d in range(-84, 85, 3))], L['holder']), ring_at + 0.02))

    # The label in its frame, in front of the tubes.
    fx, fy, fz = P['frame']
    frame = rb_toward(rb_box(K, 'rb_rack_frame', fx, fy, fz, rack_m, L['frame'], 0.006), frame_at); pw_clean_water(frame); hosts.append(frame.name)
    plate = rb_toward(rb_box(K, 'rb_rack_plate', *P['plate'], plate_m, L['plate'], 0.016), plate_at); pw_clean_water(plate); hosts.append(plate.name)
    panel('frame_lit', (fx[0] + 0.02, fx[1] - 0.02), (fz[1] - 0.015, fz[1] - 0.006), fy[0], edge_m, L['frame'], frame_at)
    zc = sum(P['plate'][2]) / 2; y = P['plate'][1][0]
    at = lambda lift: (lambda u, v: Vector((u, y - lift, zc + v)) + RB_VIEW['back'] * plate_at)
    mw, mh = P['mark']
    rb_mark(K, 'rb_rack_mark', mark, at, L['plate'], 'cream_print', mw, mh * (1.15 if 'ring' in mark else 1.0))
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ sample bottle
# After the approved 2D Light Oil bottle; the body's width is D = 1. Drawn from the 'raised' view,
# so the cap's top and the liquid's surface show. Glass is suggested the way that icon does it: a
# bright line inside the outline, reflections on the shoulders, neck and base, a dark ring where
# the liquid meets the glass, and the bottle's floor seen through the liquid.
RB_SAMPLE_BOTTLE = {
    'R': 0.5, 'wall': 0.056, 'corner': 0.13,
    'z_shoulder': 0.88, 'z_neck': 1.075, 'r_neck': 0.272,
    'rings': ((0.298, 1.112, 1.142), (0.322, 1.154, 1.226)),       # two glass rings on the neck: r, z0, z1
    'cap': {'r': 0.336, 'core': 0.319, 'z': (1.240, 1.560), 'skirt': 0.034, 'lip': 0.062, 'dish': 0.268,
            'ribs': 16, 'rib_share': 0.58},   # the ribs stand between a smooth skirt and a smooth lip; share of each step that is rib
    'level': 0.825, 'liquid_bottom': 0.095,
}


def rb_blend(a, i, b, j, t):
    """A flat colour part-way (t) from tone i of one ramp to tone j of another; b can be a plain
    colour (j is then ignored). This is how something looks through glass or a clear liquid."""
    ca = RB_PALETTE[a]['ramp'][i]; cb = RB_PALETTE[b]['ramp'][j] if isinstance(b, str) else b
    colour = tuple(x * (1 - t) + y * t for x, y in zip(ca, cb))
    return pw_flat('rb_blend_%d_%d_%d' % tuple(round(x) for x in colour), rb_lin(colour))


def rb_tone(name, i, cream=0.0):
    """One tone of a palette ramp as a flat colour (0 shade, 1 mid, 2 lit), mixed toward cream."""
    return rb_blend(name, i, RB_CREAM, None, cream)


def rb_ribbed_cap(K, name, cap, C, label):
    """A screw cap with raised ribs between a smooth skirt and a smooth lip. Each rib takes one
    flat tone by where it faces, with its left edge a tone lighter, and the gaps are the ink
    colour, so the ribs read as clear bands. They carry no dots."""
    r, core, (z0, z1) = C['r'], C['core'], C['z']; hosts = []; c = (0.0, 0.0)
    cap_m = rb_toon(cap, lights=('relief',), tones=3)
    lo, hi = z0 + C['skirt'], z1 - C['lip']
    skirt = pw_lathe_z(K, name + '_skirt', [(0.0, z0), (r - 0.008, z0), (r, z0 + 0.008), (r, lo), (0.0, lo)], cap_m, c, 160)
    drum = pw_lathe_z(K, name + '_core', [(0.0, lo - 0.01), (core, lo - 0.01), (core, hi + 0.01), (0.0, hi + 0.01)], rb_flat('bore'), c, 160)
    e = 0.020; dish = C['dish']
    lip = pw_lathe_z(K, name + '_lip', [(0.0, hi), (r + 0.004, hi), (r + 0.004, z1 - e)] + [(r + 0.004 - e + e * math.cos(math.radians(t)), z1 - e + e * math.sin(math.radians(t))) for t in (30, 60, 90)]
                     + [(dish + 0.012, z1), (dish, z1 - 0.014), (0.0, z1 - 0.014)], cap_m, c, 160)
    lip.data.materials.append(rb_tone(cap, 2, 0.45)); lip.data.materials.append(rb_tone(cap, 2)); lip.data.materials.append(rb_tone(cap, 1))
    for poly in lip.data.polygons:
        out = max(Vector(lip.data.vertices[v].co[:2]).length for v in poly.vertices)
        if poly.center.z > z1 - 0.0145 and poly.normal.z > 0.3 and out < r - e + 0.01:
            poly.material_index = 1 if out > dish + 0.0125 else 3 if out > dish + 1e-4 else 2       # pale rim, darker step, grey dish
    skirt.data.materials.append(rb_flat('bore'))
    for poly in skirt.data.polygons:
        if poly.normal.z > 0.9:
            poly.material_index = 1                                   # the gaps run down to the skirt
    for ob in (skirt, drum, lip):
        ob['part_label'] = label; pw_clean_water(ob); hosts.append(ob.name)
    step = 360.0 / C['ribs']; half = step * C['rib_share'] / 2; cuts = (half, half * 0.86, half * 0.24, -half * 0.86, -half); vs, fs = [], []
    for k in range(C['ribs']):
        base = len(vs)
        for j, off in enumerate(cuts):
            th = RB_VIEW['facing'] - math.radians(k * step + off); ro = r - (0.007 if j in (0, len(cuts) - 1) else 0.0)
            vs += [(rr * math.sin(th), -rr * math.cos(th), z) for rr, z in ((core - 0.02, lo - 0.004), (ro, lo - 0.004), (ro, hi + 0.004), (core - 0.02, hi + 0.004))]
        fs += [(base + 4 * j + i, base + 4 * j + (i + 1) % 4, base + 4 * (j + 1) + (i + 1) % 4, base + 4 * (j + 1) + i) for j in range(len(cuts) - 1) for i in range(4)]
        last = base + 4 * (len(cuts) - 1); fs += [(base, base + 1, base + 2, base + 3), (last + 3, last + 2, last + 1, last)]
    ribs = mesh(K, name + '_ribs', vs, fs, rb_tone(cap, 0), False)
    for i, m in enumerate((rb_tone(cap, 1), rb_tone(cap, 2), rb_tone(cap, 2, 0.85))):
        ribs.data.materials.append(m)
    for poly in ribs.data.polygons:
        left = math.degrees(RB_VIEW['facing'] - math.atan2(poly.center.x, -poly.center.y)); left = (left + 180) % 360 - 180
        k = round(left / step); facing = k * step; offset = left - facing
        tone = 2 if 27 <= facing <= 45 else 1 if -27 <= facing <= 63 else 0
        poly.material_index = min(3, tone + (1 if offset > half * 0.24 else 0))
    ribs['part_label'] = label; pw_clean_water(ribs); hosts.append(ribs.name)
    for j, (z, rr) in enumerate(((lo, r), (hi, r + 0.004), (z1 - e, r + 0.004))):      # front halves only: the far side runs into the outline
        rb_line(tagged_line(K, '%s_line_%d' % (name, j), [((rr + E) * math.sin(a), -(rr + E) * math.cos(a), z + E) for a in (RB_VIEW['facing'] + math.radians(t) for t in range(-86, 87, 2))], label))
    rb_line(pw_circle_z(K, name + '_line_dish', c, z1 + E, dish + 0.012, label))
    crescent = [(rr * math.cos(math.radians(t)), rr * math.sin(math.radians(t))) for rr, span in ((0.225, range(112, 212, 5)), (0.165, range(200, 121, -5))) for t in span]
    rb_flat_print(K, name + '_glint', crescent, lambda u, v: Vector((u, v, z1 - 0.011)), 'cream_print', label)
    return hosts


def rb_disc(K, name, c, z, r, mat, label, lift):
    """A flat disc at height z, slid toward the camera by `lift`."""
    pts = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in (math.radians(d) for d in range(0, 360, 3))]
    return rb_toward(rb_print(K, name, pts, lambda u, v: Vector((u, v, z)), mat, label, max_edge=0.2), lift)


def rb_crescent(K, name, c, z, r0, r1, t0, t1, mat, label, lift):
    """A flat crescent at height z between radii r0 and r1, from t0 to t1 degrees (90 is the far side)."""
    pts = [(c[0] + r0 * math.cos(math.radians(t)), c[1] + r0 * math.sin(math.radians(t))) for t in range(t0, t1 + 1, 4)]
    m0, m1 = t0 + (t1 - t0) * 0.12, t1 - (t1 - t0) * 0.12
    pts += [(c[0] + r1 * math.cos(math.radians(m1 - (m1 - m0) * j / 24)), c[1] + r1 * math.sin(math.radians(m1 - (m1 - m0) * j / 24))) for j in range(25)]
    return rb_toward(rb_print(K, name, pts, lambda u, v: Vector((u, v, z)), mat, label, max_edge=0.2), lift)


def rb_liquid_tones(liquid):
    """(dark, through, pale): an edge in the liquid, something light seen through it, its brightest glint."""
    return rb_blend(liquid, 0, RB_INK_RGB, None, 0.22), rb_blend(liquid, 1, liquid, 2, 0.55), rb_blend(liquid, 2, RB_CREAM, None, 0.40)


def rb_liquid_surface(K, name, liquid, c, zl, ri, label, lift):
    """The surface of a liquid in a round glass of inner radius `ri`."""
    dark, through, pale = rb_liquid_tones(liquid)
    rb_disc(K, name + '_meniscus', c, zl, ri * 0.99, dark, label, lift)
    rb_disc(K, name + '_surface_rim', c, zl, ri * 0.935, pale, label, lift + 0.03)
    rb_disc(K, name + '_surface', c, zl, ri * 0.865, through, label, lift + 0.06)
    rb_crescent(K, name + '_surface_glint', c, zl, ri * 0.76, ri * 0.60, 100, 172, rb_flat('cream_print'), label, lift + 0.09)
    rb_crescent(K, name + '_surface_shade', c, zl, ri * 0.865, ri * 0.70, 270, 356, rb_tone(liquid, 1), label, lift + 0.09)


def rb_clear_liquid(K, name, liquid, ri, cr, zb, zl, label, clear=True):
    """Liquid in an upright round glass: radius `ri`, bottom corner radius `cr`, from height zb to zl.
    The liquid is clear enough to see the back and bottom of the glass through it. Nothing is
    really transparent: each thing behind is drawn in the colour it takes through the liquid and
    slid in front of it. From the back: the liquid, the back wall, the floor, the surface, then
    the reflections on the front of the glass.
    `clear=False` is a murky liquid: no back wall or floor. Returns (the liquid's name, the distance
    at which reflections on the front of the glass are drawn, the liquid's palest tone)."""
    near, c = 1.2, (0.0, 0.0)
    back_wall, floor, surface, front = near + 1.2, near + 1.8, near + 3.0, near + 4.2
    body = [(0.0, zb)] + [(ri - cr + cr * math.sin(math.radians(t)), zb + cr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)] + [(ri, zl)]
    liq = rb_liquid(K, name + '_liquid', body, zl, liquid, c, label, near, tones=3)
    inside = rb_profile_radius(body); low = zb + 0.10
    dark, through, pale = rb_liquid_tones(liquid)
    side = lambda part, left, z, mat, lift: rb_strip(K, name + '_in_' + part, inside, c, left, z, label, lift, mat=mat)
    side('light', (31.0, 66.0), (low, zl - 0.002), rb_tone(liquid, 2), near + 0.010)

    disc = lambda part, z, rr, mat, lift: rb_disc(K, name + '_' + part, c, z, rr, mat, label, lift)
    crescent = lambda part, z, r0, r1, t0, t1, mat, lift: rb_crescent(K, name + '_' + part, c, z, r0, r1, t0, t1, mat, label, lift)
    if clear:
        # the back wall, standing on the floor's far edge
        side('back_left', (143.0, 151.0), (zb + 0.030, zl), through, back_wall)
        side('back_right', (-158.0, -146.0), (zb + 0.030, zl), through, back_wall)
        side('back_thin', (-142.0, -139.0), (zb + 0.030, zl), through, back_wall)
        # the vessel's floor: its whole edge, the raised middle of the base, and the light on both
        zf = zb + 0.030; rf = ri * 0.93
        disc('floor_edge', zf, rf, dark, floor)
        disc('floor', zf, rf * 0.955, through, floor + 0.03)
        crescent('floor_shade', zf, rf * 0.955, rf * 0.80, 196, 344, rb_tone(liquid, 1), floor + 0.06)
        disc('punt_edge', zf, rf * 0.66, dark, floor + 0.09)
        disc('punt', zf, rf * 0.615, rb_tone(liquid, 1), floor + 0.12)
        crescent('punt_glint', zf, rf * 0.57, rf * 0.40, 196, 300, through, floor + 0.15)
        crescent('floor_glint', zf, rf * 0.90, rf * 0.77, 24, 88, pale, floor + 0.15)
        crescent('floor_glint_left', zf, rf * 0.90, rf * 0.80, 128, 160, pale, floor + 0.15)
    rb_liquid_surface(K, name, liquid, c, zl, ri, label, surface)
    return liq.name, front, pale


def rb_sample_bottle(K, liquid, cap='cap_steel', P=RB_SAMPLE_BOTTLE):
    L = {'glass': 1, 'liquid': 2, 'cap': 3, 'ring': 4, 'ring_low': 5}; hosts = []; c = (0.0, 0.0)
    glass_m = rb_toon('glass', lights=()); R, q = P['R'], P['corner']
    corner = lambda rad, cr, bottom: [(rad - cr + cr * math.sin(math.radians(t)), bottom + cr * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 6)]
    rn, zs, zn = P['r_neck'], P['z_shoulder'], P['z_neck']; top = P['cap']['z'][0] + 0.02
    outer = [(0.0, 0.0)] + corner(R, q, 0.0) + [(R, zs)]
    outer += [(rn + (R - rn) * math.cos(math.radians(t)), zs + (zn - zs) * math.sin(math.radians(t))) for t in range(4, 91, 4)] + [(rn, top)]
    shell = pw_lathe_z(K, 'rb_bottle', outer + [(0.0, top)], glass_m, c, 160); shell['part_label'] = L['glass']; hosts.append(shell.name)
    radius = rb_profile_radius(outer)
    for k, (r, z0, z1) in enumerate(P['rings']):
        h = z1 - z0; label = L['ring_low'] if k == 0 else L['ring']
        arc = [(r - h / 2 + h / 2 * math.cos(math.radians(t)), z0 + h / 2 + h / 2 * math.sin(math.radians(t))) for t in range(-90, 91, 10)]
        ring = pw_lathe_z(K, 'rb_bottle_ring_%d' % k, [(0.0, z0)] + arc + [(0.0, z1)], glass_m, c, 128); ring['part_label'] = label; pw_clean_water(ring); hosts.append(ring.name)
        on = rb_profile_radius(arc); zc = (z0 + z1) / 2
        rb_strip(K, 'rb_ring_glint_%d' % k, on, c, (18.0, 60.0), (zc - h * 0.10, zc + h * 0.30), label, 0.01)
        rb_strip(K, 'rb_ring_dark_%d' % k, on, c, (-66.0, -28.0), (zc - h * 0.34, zc + h * 0.02), label, 0.01, mat=rb_tone('glass', 0))
    hosts += rb_ribbed_cap(K, 'rb_bottle_cap', cap, P['cap'], L['cap'])

    made, front, pale = rb_clear_liquid(K, 'rb_bottle', liquid, R - P['wall'], q * 0.75, P['liquid_bottom'], P['level'], L['liquid']); hosts.append(made); zl = P['level']

    # Reflections on the glass: over the liquid, then on the bare glass.
    over = lambda name, left, z, mat=None: rb_strip(K, 'rb_glass_' + name, radius, c, left, z, L['liquid'], front, mat=mat)
    over('bar', (37.0, 49.0), (0.215, zl - 0.045)); over('thin_bar', (54.0, 58.0), (0.215, zl - 0.045))
    over('right_bar', (-50.5, -47.0), (0.30, zl - 0.06), pale)
    bare = lambda name, left, z, mat=None: rb_strip(K, 'rb_glass_' + name, radius, c, left, z, L['glass'], 0.02, mat=mat)
    for name, left in (('rim_left', (73.0, 80.5)), ('rim_right', (-80.5, -73.0))):
        bare(name, left, (0.075, zn - 0.035))
    grey = rb_tone('glass', 0); slate = rb_blend('glass', 0, 'cap_steel', 0, 0.55)
    bare('shoulder', (26.0, 60.0), (zs + 0.085, zn - 0.030)); bare('shoulder_right', (-52.0, -36.0), (zs + 0.095, zn - 0.030))
    bare('shoulder_dark', (-72.0, -54.0), (zs + 0.05, zn - 0.030), grey); bare('shoulder_back', (-20.0, 12.0), (zn - 0.050, zn - 0.026), grey)
    bare('neck', (22.0, 52.0), (zn + 0.005, P['rings'][0][1] - 0.004)); bare('neck_dark', (-58.0, -28.0), (zn + 0.005, P['rings'][0][1] - 0.004), grey)
    base = (0.046, 0.096)                                        # the thick glass under the liquid
    bare('base', (24.0, 66.0), base); bare('base_thin', (14.0, 19.0), base); bare('base_slate', (-4.0, 14.0), base, slate)
    bare('base_grey', (-24.0, -4.0), base, grey); bare('base_right', (-46.0, -34.0), base); bare('base_dark', (-64.0, -46.0), base, slate)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ beaker
# After the approved 2D Ethanol, Methanol and Black Water beakers; the body's width is D = 1. Drawn
# from the 'front' view (10 degrees up), close to those icons.
RB_BEAKER = {
    'R': 0.5, 'wall': 0.048, 'corner': 0.115,
    'flare': (0.90, 1.09, 0.046),            # from this height up to this one, the wall opens out by this much
    'bead': (0.548, 1.100, 0.027, 0.024),    # the rolled rim: radius, height, half width, half depth
    'spout': (76.0, 27.0, 0.120),            # degrees to screen left of facing, half its spread in degrees, how far it reaches out
    'level': 0.64, 'liquid_bottom': 0.085,
    'scale': (0.150, 0.114, 7, 0.018, (-44.0, -29.0), (-44.0, -20.0)),       # first mark, step, count, thickness, a short mark's span, a long one's
}


def rb_spout(P, phi):
    """How far the spout pushes the rim out at angle `phi` round Z (radians)."""
    at, half, reach = P['spout']; left = math.degrees(RB_VIEW['facing'] - phi) - 90.0
    d = abs((left - at + 180.0) % 360.0 - 180.0) / half
    return reach * ((1 + math.cos(math.pi * d)) / 2) ** 1.5 if d < 1 else 0.0


def rb_spouted(K, name, profile, mat, P, n=240):
    """Like pw_lathe_z, but each profile point is (r, z, share of the spout it takes)."""
    vs, fs, rows = [], [], []
    for r, z, w in profile:
        rows.append(list(range(len(vs), len(vs) + (1 if r < 1e-9 else n))))
        if r < 1e-9:
            vs.append((0.0, 0.0, z))
        else:
            for k in range(n):
                phi = 2 * math.pi * k / n; rr = r + w * rb_spout(P, phi); vs.append((rr * math.cos(phi), rr * math.sin(phi), z))
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            fs.append((a[0], b[k], b[k2]) if len(a) == 1 else (a[k], b[0], a[k2]) if len(b) == 1 else (a[k], b[k], b[k2], a[k2]))
    ob = mesh(K, name, vs, fs, mat, False); bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
    return pw_smooth(ob, 35)


def rb_beaker(K, liquid, scale=False, sediment=False, level=None, P=RB_BEAKER):
    L = {'glass': 1, 'liquid': 2, 'inside': 3, 'rim': 4}; hosts = []; c = (0.0, 0.0)
    R, q, n = P['R'], P['corner'], 240; f0, f1, out = P['flare']; rb, zr, bw, bh = P['bead']
    grey, slate = rb_tone('glass', 0), rb_blend('glass', 0, 'cap_steel', 0, 0.55)
    outer = [(0.0, 0.0, 0.0)] + [(R - q + q * math.sin(math.radians(t)), q * (1 - math.cos(math.radians(t))), 0.0) for t in range(0, 91, 6)]
    outer += [(R + out * (k / 14) ** 2, f0 + (f1 - f0) * k / 14, (k / 14) ** 2) for k in range(15)]
    shell = rb_spouted(K, 'rb_beaker', outer + [(0.0, f1, 0.0)], rb_toon('glass', lights=()), P); shell['part_label'] = L['glass']; hosts.append(shell.name)
    radius = rb_profile_radius([(r, z) for r, z, _ in outer])

    # The open top: the far wall seen through it, with its reflections, inside a rolled rim.
    mouth_r = rb - bw * 0.5
    mouth = rb_spouted(K, 'rb_beaker_inside', [(0.0, f1 - 0.002, 0.0), (mouth_r, f1 - 0.002, 1.0), (mouth_r, zr, 1.0), (0.0, zr, 0.0)], rb_tone('glass', 0), P)
    mouth['part_label'] = L['inside']; pw_clean_water(mouth); hosts.append(mouth.name)
    top = lambda lift: (lambda u, v: Vector((u, v, zr + lift)))
    edge = rb - bw * 1.6                                        # the prints stay low and inside the rim, or they would cut into its far side

    def band(name, x0, x1, skew, mat, lift):                    # a reflection down the far wall and across the opening
        xs = [x0 + (x1 - x0) * k / 10 for k in range(11)]
        pts = [(x, math.sqrt(edge ** 2 - x * x)) for x in xs] + [(x + skew, -math.sqrt(edge ** 2 - (x + skew) ** 2)) for x in reversed(xs)]
        rb_print(K, 'rb_beaker_' + name, pts, top(lift), mat, L['inside'], max_edge=0.1)
    shade = [(rr * math.cos(math.radians(t)), rr * math.sin(math.radians(t))) for rr, span in ((edge, range(84, 197, 4)), (edge * 0.80, range(188, 95, -4))) for t in span]
    rb_print(K, 'rb_beaker_inside_shade', shade, top(0.0008), rb_blend('glass', 0, 'cap_steel', 0, 0.30), L['inside'], max_edge=0.1)
    band('inside_wide', -0.30, 0.10, 0.03, rb_tone('glass', 1), 0.0016); band('inside_lit', -0.30, -0.20, 0.03, rb_tone('glass', 2), 0.0024)
    band('inside_thin', 0.30, 0.37, 0.02, rb_tone('glass', 2), 0.0016)
    path = []
    for k in range(n):
        phi = 2 * math.pi * k / n; push = rb_spout(P, phi); path.append(Vector(((rb + push) * math.cos(phi), (rb + push) * math.sin(phi), zr - 0.10 * push)))
    ring, m = [], 16
    for k in range(n):
        t = path[(k + 1) % n] - path[k - 1]; side = Vector((t.y, -t.x, 0.0)).normalized()
        ring += [tuple(path[k] + side * (bw * math.cos(2 * math.pi * j / m)) + Vector((0, 0, bh * math.sin(2 * math.pi * j / m)))) for j in range(m)]
    bead = mesh(K, 'rb_beaker_rim', ring, [(k * m + j, ((k + 1) % n) * m + j, ((k + 1) % n) * m + (j + 1) % m, k * m + (j + 1) % m) for k in range(n) for j in range(m)], rb_tone('glass', 2, 0.55), False)
    bead['part_label'] = L['rim']; pw_clean_water(bead); hosts.append(bead.name)

    zl = level or P['level']
    made, front, pale = rb_clear_liquid(K, 'rb_beaker', liquid, R - P['wall'], q * 0.75, P['liquid_bottom'], zl, L['liquid'], clear=not sediment); hosts.append(made)
    if sediment:                                                # settled fines, banked against the front of the glass
        ri, zb, cr = R - P['wall'] - 0.004, P['liquid_bottom'], q * 0.75
        inside = lambda z: ri - cr + math.sqrt(max(0.0, cr ** 2 - max(0.0, zb + cr - z) ** 2))
        on = lambda u, v: Vector((inside(v) * math.sin(RB_VIEW['facing'] + u), -inside(v) * math.cos(RB_VIEW['facing'] + u), v))
        for name, heap, mat in (('back', ((-1.5, 0.12), (-0.72, 0.145), (-0.12, 0.065), (0.34, 0.105), (0.50, 0.095), (0.85, 0.150), (1.5, 0.11)), rb_blend(liquid, 2, 'cap_steel', 0, 0.30)),
                                ('front', ((-1.5, 0.085), (-0.60, 0.062), (-0.10, 0.024), (0.50, 0.060), (0.80, 0.048), (1.5, 0.08)), rb_blend(liquid, 2, 'cap_steel', 0, 0.75))):
            ridge = []
            for (u0, v0), (u1, v1) in zip(heap, heap[1:]):      # eased between its high and low points
                ridge += [(u0 + (u1 - u0) * k / 12, zb + v0 + (v1 - v0) * (1 - math.cos(math.pi * k / 12)) / 2) for k in range(12)]
            low = [(1.5 - 3.0 * k / 30, zb + 0.008) for k in range(31)]
            ob = rb_print(K, 'rb_beaker_sediment_' + name, ridge + [(1.5, zb + heap[-1][1])] + low, on, mat, L['liquid'], max_edge=0.06)
            rb_toward(ob, 1.2 + (0.03 if name == 'back' else 0.06))

    # Reflections on the glass, then the measuring marks.
    over = lambda name, left, z, mat=None: rb_strip(K, 'rb_glass_' + name, radius, c, left, z, L['liquid'], front, mat=mat)
    bare = lambda name, left, z, mat=None: rb_strip(K, 'rb_glass_' + name, radius, c, left, z, L['glass'], 0.02, mat=mat)
    up, along = RB_VIEW['back'].z, math.hypot(RB_VIEW['back'].x, RB_VIEW['back'].y)      # sine and cosine of the camera's height

    def clear_above(left):                                      # the height on the front wall where, on screen, the surface's far edge crosses
        a = math.radians(left); x = R * math.sin(a)
        return zl + up / along * (math.sqrt((R - P['wall']) ** 2 - x * x) + R * math.cos(a))
    for name, left in (('bar', (36.0, 48.0)), ('thin_bar', (53.0, 57.0))):
        over(name, left, (0.190, zl - 0.045)); bare(name + '_top', left, (clear_above(left[0]) + 0.03, 1.015))
    if not scale:
        over('right_bar', (-50.5, -47.0), (0.26, zl - 0.06), pale)
    for name, left in (('side_left', (73.0, 80.5)), ('side_right', (-80.5, -73.0))):
        bare(name, left, (0.070, 0.90))
    bare('under_rim', (-84.0, 34.0), (1.036, 1.074), grey)
    base = (0.034, 0.078)                                       # the thick glass under the liquid
    bare('base', (24.0, 66.0), base); bare('base_thin', (14.0, 19.0), base); bare('base_slate', (-4.0, 14.0), base, slate)
    bare('base_grey', (-24.0, -4.0), base, grey); bare('base_right', (-46.0, -34.0), base); bare('base_dark', (-64.0, -46.0), base, slate)
    if scale:
        z0, step, count, thick, short, long_ = P['scale']
        for k in range(count):
            z = z0 + k * step; span = long_ if k % 3 == 2 else short
            on_liquid = z < clear_above(-36.0)
            rb_strip(K, 'rb_beaker_scale_%d' % k, radius, c, span, (z - thick / 2, z + thick / 2), L['liquid' if on_liquid else 'glass'], front + 0.1 if on_liquid else 0.03, m=2, mat=rb_flat('ink_print'))
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ marks
def rb_drop(height, cx=0.0, cy=0.0, n=48):
    """A droplet, its point up."""
    w = height * 0.80
    return [(cx + w * 0.5 * 1.18 * math.sin(t) * math.sin(t / 2) ** 1.5, cy + height * 0.5 * math.cos(t)) for t in (2 * math.pi * k / n for k in range(n))]


RB_DROP_OUTLINE = 0.075        # a droplet's outline, as a share of its height
RB_DROP_OUTLINED = 0.86        # an outlined droplet is drawn this much smaller, so its point clears the hoop


def rb_grow(outline, by):
    """A closed outline moved outward by `by`."""
    P = [Vector(p) for p in outline]; n = len(P); area = sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)); side = 1 if area > 0 else -1
    out = []
    for i in range(n):
        u, v = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % n] - P[i]).normalized()      # the edges either side
        m = Vector((u.y + v.y, -u.x - v.x)).normalized(); reach = side * by / max(0.35, m.x * u.y - m.y * u.x)      # corners keep their point
        out.append((P[i].x + reach * m.x, P[i].y + reach * m.y))
    return out


def rb_drop_mark(K, name, at, label, colour, glint, height, outline=None):
    """A droplet with a curved highlight inside its lower left. `outline` is the colour (RB_FLAT) of
    a line round it, for a droplet too pale for its label."""
    if outline:
        rb_flat_print(K, name + '_outline', rb_grow(rb_drop(height), RB_DROP_OUTLINE * height), at(0.0025), outline, label)
    rb_flat_print(K, name, rb_drop(height), at(0.004), colour, label)
    arc = [(height * 0.235 * math.cos(math.radians(a)), -height * 0.17 + height * 0.235 * math.sin(math.radians(a))) for a in range(160, 256, 8)]
    rb_flat_print(K, name + '_glint', rb_polyline_outline(arc, height * 0.065), at(0.007), glint, label)


def rb_corrosive_mark(K, name, at, label, size):
    """The industry's corrosive sign (GHS05): a black symbol on a white diamond with a red border.
    The symbol is parts/symbol_corrosive.json (tools/draw_corrosive_symbol.py). `size` is the
    diamond's height."""
    for k, (r, colour) in enumerate(((0.5, 'hazard_red'), (0.425, 'hazard_white'))):
        rb_flat_print(K, '%s_diamond_%d' % (name, k), rb_regular(0, 0, r * size, 4, 90), at(0.004 + 0.003 * k), colour, label)
    for k, layer in enumerate(json.loads((RB_PARTS_DIR / 'symbol_corrosive.json').read_text())['layers']):
        rb_flat_print(K, '%s_%d' % (name, k), [(x * size, y * size) for x, y in layer['outline']], at(0.010), 'hazard_black', label)


def rb_round_path(points, radius, n=24):
    """A path through `points` with its corners rounded off."""
    P = [Vector(p) for p in points]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        k = min(radius, (a - b).length * 0.5, (c - b).length * 0.5); p, q = b + (a - b).normalized() * k, b + (c - b).normalized() * k
        out += [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in (i / n for i in range(n + 1))]
    return out + [P[-1]]


# ------------------------------------------------------------------ plastic canister
# Carbon and Capital's approved sodium hydroxide can (chemical_cans v19): one moulded body with a
# real tunnel for the handle, a shoulder that slopes up to it, and a tilted cap. RB_CAN's
# outlines are that can's own (x to screen right, z up, body 1.44 wide). Changed for Rebirth:
# the foot and the shoulder
# swell outward as on that icon; and the seams, cap, labels, colours and light are new. The
# finished part is scaled so that its body is 1 wide and stands on the ground.
RB_CAN = {
    'floor': 0.09, 'half_depth': 0.33,
    'outline': ((0.72, 0.09), (-0.72, 0.09), (-0.72, 1.685), (-0.58, 1.855), (-0.26, 1.965), (-0.16, 2.195), (0.48, 2.195), (0.66, 2.045), (0.72, 1.705)),
    'hole': ((0.5616, 1.745), (-0.1404, 1.745), (-0.108, 2.04), (0.486, 2.04)),
    'swell': 0.024, 'foot': (0.24, 0.30), 'ledge': (1.42, 1.48),      # how far it swells; the heights it changes over
    'cap_axis': (-0.27, 0.96), 'cap_centre': (-0.46, 1.94), 'neck_r': 0.205, 'cap_r': 0.235, 'cap_h': 0.215, 'flutes': 26,
    'label': (0.50, 1.22), 'formula': (1.20, 0.40), 'hazard': 1.060, 'mark_z': 0.860,
}


def rb_can_depths(P=RB_CAN):
    """The can's depth as a factor at (x, z, side): thin at the handle, full under the cap, and
    sloping between them. From build_can() in Carbon and Capital's chemical_cans."""
    clamp = lambda v: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, v))); d = P['half_depth']       # eased, so the blends have no folds

    def handle(x, z):
        return 1 - 0.75 * clamp((z - 1.50) / 0.19) * (1 - clamp((-x - 0.15) / 0.34))

    def broaden(x, z, y):
        cap = clamp((-x - 0.15) / 0.34)
        if y >= 0:
            return 1.35 - 0.70 * clamp((z - 1.25) / 0.25) * (1 - cap)
        old, end = 1.25, 1.69; run = d * (1.35 - 0.25 * 0.65)
        start = end - run * math.tan(math.atan2(end - old, run) / 2)
        probe = max(old, min(end, old + (z - start) * (end - old) / (end - start)))
        return handle(x, probe) * (1.35 - 0.70 * clamp((probe - old) / 0.25) * (1 - cap)) / handle(x, z)
    return lambda x, z, y: handle(x, z) * broaden(x, z, y)


def rb_can_shape(P=RB_CAN):
    """Moves a point of the plain slab to its place on the can: thinner toward the handle, and
    swollen at the foot and at the shoulder until the handle begins."""
    depth = rb_can_depths(P); smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (v - a) / (b - a))))

    def shape(x, y, z):
        s_ = P['swell'] * max(1 - smooth(*P['foot'], z), smooth(*P['ledge'], z) * (1 - smooth(1.62, 1.74, z)))
        return x * (1 + s_ / 0.72), y * depth(x, z, y) * (1 + s_ / 0.445), z
    return shape


def rb_rounded_polygon(points, cut, samples=8):
    P = [Vector(p) for p in points]; out = []
    for i, p in enumerate(P):
        before, after = P[i - 1], P[(i + 1) % len(P)]; d = min(cut, (p - before).length * 0.3, (after - p).length * 0.3)
        a, b = p + (before - p).normalized() * d, p + (after - p).normalized() * d
        out += [(1 - t) ** 2 * a + 2 * (1 - t) * t * p + t * t * b for t in (j / samples for j in range(samples))]
    return out


def rb_dense(points, step=0.012, closed=True):
    P = [Vector(p) for p in points]; out = []
    for a, b in zip(P, P[1:] + (P[:1] if closed else [])):
        n = max(1, math.ceil((b - a).length / step)); out += [a.lerp(b, j / n) for j in range(n)]
    return out if closed else out + [P[-1]]


def rb_soften_normals(ob, rounds):
    """Average the shading normals of a dense mesh with their neighbours, so the flat tones meet
    in clean curves. Corners on sharp edges keep their own normals and stop the averaging."""
    import numpy as np
    me = ob.data; n = len(me.vertices)
    edges = np.array([e.vertices[:] for e in me.edges]); sharp = np.array([e.use_edge_sharp for e in me.edges])
    fixed = np.zeros(n, bool); fixed[edges[sharp].ravel()] = True
    base = np.array([v.normal[:] for v in me.vertices]); normals = base.copy()
    use = edges[~sharp & ~fixed[edges[:, 0]] & ~fixed[edges[:, 1]]]
    for _ in range(rounds):
        total = normals.copy()
        np.add.at(total, use[:, 0], normals[use[:, 1]]); np.add.at(total, use[:, 1], normals[use[:, 0]])
        normals = total / np.maximum(np.linalg.norm(total, axis=1, keepdims=True), 1e-9)
    corner = [tuple(c.vector) for c in me.corner_normals]
    me.normals_split_custom_set([corner[i] if fixed[loop.vertex_index] else tuple(normals[loop.vertex_index]) for i, loop in enumerate(me.loops)])


def rb_can(K, body, cap, mark, P=RB_CAN):
    from mathutils.bvhtree import BVHTree
    L = {'body': 1, 'cap': 2, 'neck': 3, 'label': 4}; hosts = []
    body_m, cap_m = rb_toon(body, lights=(), tones=3), rb_toon(cap, lights=(), tones=3)
    d = P['half_depth']; k = 1 / 1.44; unit = lambda x, y, z: Vector((x * k, y * k, (z - P['floor']) * k))

    def prism(name, loop, depth):
        n = len(loop); vs = [(p[0], y, p[1]) for y in (-depth / 2, depth / 2) for p in loop]
        return mesh(K, name, vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], body_m, False)

    def apply(ob, mod):
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    can = prism('rb_can', rb_rounded_polygon(P['outline'], 0.12), 2 * d)
    bevel = can.modifiers.new('edges', 'BEVEL'); bevel.width = 0.07; bevel.segments = 6; bevel.limit_method = 'ANGLE'; bevel.angle_limit = 0.4; apply(can, bevel)
    hole = rb_rounded_polygon(P['hole'], 0.07, 10); cutter = prism('rb_can_cutter', hole, 1.5)
    cut = can.modifiers.new('handle', 'BOOLEAN'); cut.operation = 'DIFFERENCE'; cut.solver = 'EXACT'; cut.object = cutter; apply(can, cut)
    bpy.data.objects.remove(cutter, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(can.data)                    # enough cross-sections for the shaping below
    for axis, levels in ((2, [0.15 + i * 0.02 for i in range(55)] + [1.25 + i * 0.01 for i in range(96)]), (0, [-0.71 + i * 0.02 for i in range(72)])):
        for value in levels:
            normal, point = [0, 0, 0], [0, 0, 0]; normal[axis] = 1; point[axis] = value
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-6, plane_co=point, plane_no=normal)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(can.data); bm.free()
    depth = rb_can_depths(P); shape = rb_can_shape(P)
    for v in can.data.vertices:
        v.co = shape(*v.co)
    # An even mesh, lightly smoothed: the cut and bevelled one has long thin triangles, which make
    # the edges between its three tones ragged.
    even = can.modifiers.new('even', 'REMESH'); even.mode = 'VOXEL'; even.voxel_size = 0.0105; apply(can, even)
    relax = can.modifiers.new('relax', 'SMOOTH'); relax.factor = 0.5; relax.iterations = 8; apply(can, relax)
    pw_smooth(can, 85); rb_soften_normals(can, 22)
    tree = BVHTree.FromPolygons([v.co.copy() for v in can.data.vertices], [tuple(f.vertices) for f in can.data.polygons])

    def front(lift):                                            # a point on the can's front, in its own units, laid on the surface
        def f(x, z):
            hit = tree.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)), 6)[0]
            return unit(x, (hit.y if hit is not None else -d * depth(x, z, -1)) - lift, z)
        return f
    for v in can.data.vertices:
        v.co = unit(*v.co)
    can['part_label'] = L['body']; noink(can); hosts.append(can.name)

    def seam(name, points, closed=False):
        at = front(0.003)
        rb_line(tagged_line(K, 'rb_can_' + name, [tuple(at(p.x, p.y)) for p in rb_dense(points, closed=closed)], L['body'], closed=closed))
    middle = sum(hole, Vector((0, 0))) / len(hole)
    seam('handle_lip', [p + (p - middle).normalized() * 0.004 for p in hole], True)
    for name, z in (('foot', P['foot'][1]), ('ledge', P['ledge'][0])):
        loop = []
        for j in range(720):
            a = 2 * math.pi * j / 720; out = Vector((math.cos(a), math.sin(a), 0.0)); hit = tree.ray_cast(out * 3 + Vector((0, 0, z)), -out, 6)[0]
            if hit is not None:
                loop.append(tuple(unit(*(hit + out * 0.004))))
        rb_line(tagged_line(K, 'rb_can_' + name, loop, L['body'], closed=True))
    seam('slope', rb_round_path([(0.690, 1.517), (-0.16, 1.517), (-0.345, 1.565), (-0.375, 1.675)], 0.16))
    seam('handle_foot', [(0.685, 1.694), (-0.06, 1.694)])

    def glint(name, points, cut=0.02):
        rb_print(K, 'rb_can_glint_' + name, rb_rounded_polygon(points, cut, 5), front(0.004), rb_flat('cream_print'), L['body'], max_edge=0.02)
    glint('wall', [(-0.655, 0.42), (-0.585, 0.42), (-0.585, 1.32), (-0.655, 1.32)])
    glint('foot', [(-0.655, 0.155), (-0.50, 0.155), (-0.50, 0.225), (-0.655, 0.225)])
    glint('shoulder', [(-0.655, 1.500), (-0.585, 1.500), (-0.575, 1.61), (-0.615, 1.665), (-0.655, 1.61)], 0.03)
    glint('slope', [(-0.13, 1.545), (0.20, 1.545), (0.14, 1.60), (-0.10, 1.60)], 0.02)
    glint('handle', [(-0.085, 2.095), (0.30, 2.095), (0.30, 2.14), (-0.075, 2.14)], 0.015)

    # Neck, sealing ring and cap, tilted together.
    ax = Vector((P['cap_axis'][0], 0.0, P['cap_axis'][1])).normalized(); c = Vector((P['cap_centre'][0], 0.0, P['cap_centre'][1]))
    u, w = Vector((ax.z, 0.0, -ax.x)), Vector((0.0, 1.0, 0.0)); r, h = P['cap_r'], P['cap_h']
    on_axis = lambda along, rad, a: c + ax * along + (u * math.cos(a) + w * math.sin(a)) * rad

    def turned(name, profile, mat, label, n=128):               # a lathe about the cap's own axis
        ob = pw_lathe_z(K, 'rb_can_' + name, profile, mat, (0.0, 0.0), n)
        for v in ob.data.vertices:
            p = c + u * v.co.x + w * v.co.y + ax * v.co.z; v.co = unit(*p)
        ob['part_label'] = label; hosts.append(ob.name)
        return ob

    def cap_ring(name, along, rad):
        rb_line(tagged_line(K, 'rb_can_' + name, [tuple(unit(*on_axis(along, rad, 2 * math.pi * j / 128))) for j in range(128)], L['cap'], closed=True))
    turned('neck', [(0.0, -0.085), (P['neck_r'], -0.085), (P['neck_r'], 0.03), (0.0, 0.03)], body_m, L['neck'])
    turned('seal', [(0.0, 0.0), (r + 0.010, 0.0), (r + 0.010, 0.032), (0.0, 0.032)], cap_m, L['cap'])
    turned('cap', [(0.0, 0.02), (r, 0.02), (r, h - 0.02), (r - 0.02, h), (0.0, h)], cap_m, L['cap'])
    for name, along, rad in (('seal_top', 0.033, r + 0.012), ('cap_shoulder', h - 0.019, r + 0.003), ('cap_face', h + 0.003, r - 0.065)):
        cap_ring(name, along, rad)
    for j in range(P['flutes']):
        a = 2 * math.pi * j / P['flutes']
        vs = [tuple(unit(*on_axis(al, r + 0.004, a + da))) for al in (0.055, h - 0.045) for da in (-0.036, 0.036)]
        flute = mesh(K, 'rb_can_flute_%d' % j, vs, [(0, 1, 3, 2)], rb_flat('bore'), False); pw_clean_water(flute); flute['part_label'] = L['cap']; flute.pass_index = 73
    arc = [((r - 0.045) * math.cos(math.radians(a)), (r - 0.045) * math.sin(math.radians(a))) for a in range(150, 262, 8)]
    rb_flat_print(K, 'rb_can_cap_glint', rb_polyline_outline(arc, 0.030), lambda p, q: unit(*(c + ax * (h + 0.004) + u * p + w * q)), 'cream_print', L['cap'])

    # The mark: the hazard diamond on the bare wall, or a formula on a label wrapped round the can.
    zc = P['mark_z']
    if 'formula' not in mark:
        at = lambda lift: (lambda p, q: front(lift)(p, q + zc))
        rb_corrosive_mark(K, 'rb_can_mark', at, L['body'], P['hazard'])
    else:
        loop = []
        for cx, cy, start in ((0.65, 0.26, 0), (-0.65, 0.26, 90), (-0.65, -0.26, 180), (0.65, -0.26, 270)):
            loop += [(cx + 0.073 * math.cos(math.radians(start + 90 * j / 16)), (cy + 0.073 * math.sin(math.radians(start + 90 * j / 16))) * 1.35) for j in range(17)]
        z0, z1 = P['label']; n = len(loop); grow = lambda p: (p[0] * 1.003, p[1] * 1.006)
        vs = [tuple(unit(*grow(p), z)) for z in (z0, z1) for p in loop]
        wrap = mesh(K, 'rb_can_label', vs, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], rb_toon('cream', tones=3), False)
        wrap['part_label'] = L['label']; pw_smooth(wrap, 60)
        y = -0.333 * 1.35 * 1.006 - 0.004
        word = formula_mesh(K.col, 'rb_can_text', mark['formula'], rb_flat('ink_print'), *P['formula'], chemical=True)
        rb_on_surface(K, word, lambda p, q: unit(p, y, q + (z0 + z1) / 2), L['label'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ steel drum
# After the approved 2D Crude Oil drum; the wall's width is D = 1. A recessed lid with a pressed
# ring and two bungs, rolled rims and hoops that shade the wall under them, a printed band with a
# droplet, and a puddle at the foot. Drawn from the 'raised' view, so the lid and puddle show.
RB_DRUM = {
    'R': 0.5, 'H': 1.24, 'wall': 0.034, 'lid': 1.195,
    'hoops': (0.335, 0.905), 'hoop': (0.060, 0.028),    # centre heights; height and how far proud
    'rims': (0.032, 1.215), 'rim': (0.064, 0.032), 'under': 0.030,       # `under`: depth of the shadow below each
    'band': (0.386, 0.854), 'band_proud': 0.004, 'drop': 0.340,
    'bungs': ((0.215, -0.02, 0.083, 0.040), (-0.235, 0.12, 0.048, 0.028)),      # x, y, radius, height
    'puddle': (0.53, -0.37, 0.43, 0.47, 0.030),         # to screen right only: centre x and y, half width, half depth, thickness
}


# Rust flecks on a drum: (degrees to screen right, height, width, height of the fleck).
RB_RUST = ((-20, 1.125, 0.085, 0.020), (8, 0.965, 0.06, 0.018), (24, 1.150, 0.13, 0.026), (35, 1.075, 0.045, 0.060), (47, 0.975, 0.12, 0.034), (58, 1.06, 0.05, 0.10),
               (-12, 0.255, 0.07, 0.018), (12, 0.095, 0.15, 0.036), (28, 0.135, 0.10, 0.060), (40, 0.275, 0.10, 0.022), (50, 0.11, 0.12, 0.070), (-30, 0.10, 0.06, 0.020), (20, 0.205, 0.04, 0.014))


def rb_rust(K, name, radius, spots, label, seed):
    """Rust flecks on an upright wall: `spots` = (degrees to screen right, height, width, height)."""
    import random
    rnd = random.Random(seed)
    for k, (az, z, w, h) in enumerate(spots):
        n = 11
        fleck = [(w / 2 * math.cos(2 * math.pi * j / n) * rnd.uniform(0.5, 1.15), h / 2 * math.sin(2 * math.pi * j / n) * rnd.uniform(0.5, 1.15)) for j in range(n)]
        u0 = radius * math.radians(az); wrap = rb_wrap(radius + 0.003, z)
        rb_print(K, '%s_%d' % (name, k), fleck, (lambda wrap, u0: lambda u, v: wrap(u + u0, v))(wrap, u0), rb_flat('rust'), label)


def rb_clip(subject, window):
    """The part of a polygon inside a convex, anticlockwise one (Sutherland-Hodgman)."""
    out = [tuple(p) for p in subject]
    for a, b in zip(window, window[1:] + window[:1]):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        points, out = out, []
        for p, q in zip(points, points[1:] + points[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if not out:
            break
    clean = [p for p, q in zip(out, out[1:] + out[:1]) if math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-4]
    return clean


def rb_puddle(K, spec, colours, drum_r, label, seed):
    """A puddle on the ground: a thin body with a rounded rim, the drum's shadow on it, and
    highlights. `colours` = (top, edge and shadow, highlight) in RB_FLAT."""
    cx, cy, a, b, t = spec; n = 220
    def edge(th, k=1.0):
        r = 1 + 0.055 * math.sin(2 * th + 0.6 + seed) + 0.060 * math.sin(3 * th + 1.9 * seed) + 0.030 * math.sin(5 * th + 0.4)
        return cx + a * r * k * math.cos(th), cy + b * r * k * math.sin(th)
    rows = [(1.0, 0.0), (1.004, t * 0.35), (0.992, t * 0.75), (0.965, t)]
    angles = [2 * math.pi * i / n for i in range(n)]
    vs = [(*edge(th, k), z) for k, z in rows for th in angles] + [(cx, cy, 0.0), (cx, cy, t)]
    fs = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n)]
    last = (len(rows) - 1) * n; bottom, top = len(rows) * n, len(rows) * n + 1
    fs += [(bottom, (i + 1) % n, i) for i in range(n)] + [(top, last + i, last + (i + 1) % n) for i in range(n)]
    ob = mesh(K, 'rb_puddle', vs, fs, rb_flat(colours[1]), False); ob.data.materials.append(rb_flat(colours[0])); ob['part_label'] = label; pw_clean_water(ob)
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > t * 0.9:
            poly.material_index = 1
    noink(ob)
    flat = lambda lift: (lambda u, v: Vector((u, v, t + lift)))
    shadow = [((drum_r + 0.13) * math.cos(th) + 0.07, (drum_r + 0.10) * math.sin(th) - 0.05) for th in (math.radians(v) for v in range(0, 360, 4))]
    patch = rb_clip([edge(th, 0.955) for th in angles], shadow)
    if len(patch) > 2:
        rb_flat_print(K, 'rb_puddle_shadow', patch, flat(0.002), colours[1], label)
    for k, (f, t0, t1, w) in enumerate(((0.83, 262, 304, 0.036), (0.83, 311, 319, 0.036), (0.80, 338, 364, 0.030))):
        arc = [edge(math.radians(v), f) for v in range(t0, t1 + 1, 2)]
        rb_flat_print(K, 'rb_puddle_glint_%d' % k, rb_polyline_outline(arc, w), flat(0.004), colours[2], label)
    return ob


def rb_drum(K, body, band, drop, puddle=None, rust=False, seed=1, outline=None, P=RB_DRUM):
    """`drop` = (droplet, its highlight), `outline` = a line round the droplet and `puddle` = (top,
    edge, highlight), all in RB_FLAT."""
    L = {'body': 1, 'hoop': 2, 'lid': 3, 'band': 4, 'bung': 5, 'puddle': 6}; hosts = []; c = (0.0, 0.0)
    R, H, inner = P['R'], P['H'], P['R'] - P['wall']; ramp = RB_PALETTE[body]['ramp']
    body_m, hoop_m = rb_toon(body, lights=(), tones=3), rb_toon(body, lights=('relief',), tones=3)
    shade_m = pw_flat('rb_%s_under' % body, rb_lin(ramp[0]))
    shell = pw_lathe_z(K, 'rb_drum', [(0.0, 0.0), (R, 0.0), (R, H), (inner, H), (inner, P['lid'] - 0.04), (0.0, P['lid'] - 0.04)], body_m, c, 160)
    shell['part_label'] = L['body']; hosts.append(shell.name)

    def tube_band(name, r, z0, z1, mat, label, n=160):          # an open band round the drum: a print
        vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for z in (z0, z1) for i in range(n)]
        ob = mesh(K, name, vs, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat, False); pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
    for group, (h, proud) in (('hoops', P['hoop']), ('rims', P['rim'])):
        for k, zc in enumerate(P[group]):
            arc = [(R + proud * math.cos(math.radians(a)), zc + h / 2 * math.sin(math.radians(a))) for a in range(-90, 91, 10)]
            top = group == 'rims' and k == 1                    # the top rim is a ring round the recessed lid
            if top:
                prof = [(inner - 0.008, zc - h / 2)] + arc + [(inner - 0.008, zc + h / 2)]; n = 160; m = len(prof)
                vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
                ob = pw_smooth(mesh(K, 'rb_rim_top', vs, [(a * n + i, a * n + (i + 1) % n, ((a + 1) % m) * n + (i + 1) % n, ((a + 1) % m) * n + i) for a in range(m) for i in range(n)], hoop_m, False), 35)
                rb_line(pw_circle_z(K, 'rb_rim_inside', c, zc + h / 2 + E, inner - 0.008 - E, L['hoop']))
            else:
                ob = pw_lathe_z(K, 'rb_%s_%d' % (group, k), [(0.0, zc - h / 2)] + arc + [(0.0, zc + h / 2)], hoop_m, c, 160)
            ob['part_label'] = L['hoop']; pw_clean_water(ob); hosts.append(ob.name)
            bead = lambda z, zc=zc, h=h, proud=proud: R + proud * math.sqrt(max(0.0, 1 - ((z - zc) / (h / 2)) ** 2))
            rb_strip(K, 'rb_%s_glint_%d' % (group, k), bead, c, (38.0, 54.0), (zc - h * 0.26, zc + h * 0.40), L['hoop'], 0.004, m=10)
            if not (group == 'rims' and k == 0) and zc - h / 2 - P['under'] > 0:
                below = P['band'][1] if abs(zc - P['hoops'][1]) < 1e-6 else None
                if below is None:
                    tube_band('rb_under_%s_%d' % (group, k), R + 0.002, zc - h / 2 - P['under'], zc - h / 2 + 0.004, shade_m, L['body'])
    # Lid: a recessed disc with a pressed ring, a crescent of light and two bungs.
    zl = P['lid']
    lid = pw_lathe_z(K, 'rb_lid', [(0.0, zl - 0.06), (inner - 0.011, zl - 0.06), (inner - 0.011, zl), (0.0, zl)], body_m, c, 160); lid['part_label'] = L['lid']; pw_clean_water(lid); hosts.append(lid.name)
    for k, r in enumerate((0.395, 0.372)):
        rb_line(pw_circle_z(K, 'rb_lid_ring_%d' % k, c, zl + 0.002, r, L['lid']))
    on_lid = lambda lift: (lambda u, v: Vector((u, v, zl + lift)))
    crescent = [(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a))) for rr, span in ((0.335, range(118, 215, 4)), (0.255, range(206, 125, -4))) for a in span]
    rb_print(K, 'rb_lid_glint', crescent, on_lid(0.003), pw_flat('rb_%s_glint' % body, rb_lin(tuple((x + 2 * y) // 3 for x, y in zip(ramp[2], RB_CREAM)))), L['lid'])
    steel = rb_toon('steel', lights=('relief',), tones=3)
    for k, (x, y, r, h) in enumerate(P['bungs']):
        base = pw_lathe_z(K, 'rb_bung_%d' % k, [(0.0, zl - 0.01), (r, zl - 0.01), (r, zl + h), (0.0, zl + h)], steel, (x, y), 64); base['part_label'] = L['bung']; pw_clean_water(base); hosts.append(base.name)
        rb_line(pw_circle_z(K, 'rb_bung_rim_%d' % k, (x, y), zl + h + E, r + E, L['bung']))
        rb_line(pw_circle_z(K, 'rb_bung_face_%d' % k, (x, y), zl + h + E, r * 0.62, L['bung']))
    # Printed band and the droplet.
    z0, z1 = P['band']; rb_ = R + P['band_proud']
    label = pw_lathe_z(K, 'rb_drum_band', [(0.0, z0), (rb_, z0), (rb_, z1), (0.0, z1)], rb_toon(band, tones=3), c, 160); label['part_label'] = L['band']; hosts.append(label.name)
    for k, z in enumerate(((0.095, 0.275), (0.965, 1.145))):
        rb_strip(K, 'rb_drum_glint_%d' % k, lambda _z: R, c, (39.0, 53.0), z, L['body'], 0.004)
        rb_strip(K, 'rb_drum_thin_glint_%d' % k, lambda _z: R, c, (58.0, 62.0), z, L['body'], 0.004)
    zc = (z0 + z1) / 2
    rb_drop_mark(K, 'rb_drum_drop', lambda lift: rb_wrap(rb_ + lift, zc + 0.012), L['band'], drop[0], drop[1], P['drop'] * (RB_DROP_OUTLINED if outline else 1.0), outline)
    if rust:
        rb_rust(K, 'rb_rust', R, RB_RUST, L['body'], 5)
    if puddle:
        hosts.append(rb_puddle(K, P['puddle'], puddle, R, L['puddle'], seed).name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ ISO frame tank
# A twenty-foot "full frame collar" tank container (6.058 x 2.438 x 2.591 m), drawn from the
# 'container' view so that its length, one end and the frame's depth all show and it still fills
# the icon. One unit is 4 m. The tank is held the way a real one is: a collar round each end is
# fixed to the end frame and its corner plates, and two saddles stand on the bottom rails, each
# with a strap over the tank.
RB_ISO_TANK = {
    'frame': (1.5145, 0.6095, 0.6478), 'rail': 0.060, 'post': 0.072, 'corner': 0.098,
    'r': 0.268, 'half_length': 0.700, 'dish': 0.115, 'zc': 0.326,
    'collar': (0.286, 0.244, 0.600, 0.728),      # outer and inner radius, from and to along the tank (both ends)
    'gusset': (0.125, 0.700, 0.738),             # the corner plates of the end frames: leg, from and to along the tank
    'saddle': (0.405, 0.085, 0.058, 0.030, 0.205, 0.278),        # at +-x; half width at the foot and the top; bottom, top; half depth
    'strap': (0.016, 0.006),                     # half width, how far proud
    'hatch': (-0.13, 0.070, 0.090, 0.597, 0.643), 'valve': (0.12, 0.028, 0.040, 0.608, 0.643),     # x, neck r, cap r, cap z0, z1: below the frame's top, so tanks stack
    'panel': (0.600, 0.312, 0.030, 0.520, 0.232), 'panel_tilt': 7.0, 'stretch': 1.20,     # the label; how far up the tank it is turned, degrees; widened along the tank because that side is seen at an angle
}


def rb_prism(K, name, outline, place, t0, t1, mat, label):
    """A flat outline given a thickness: place(u, v, t) puts each point in the world."""
    n = len(outline); vs = [tuple(place(u, v, t)) for t in (t0, t1) for u, v in outline]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    ob = mesh(K, name, vs, fs, mat, False); bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
    noink(ob); ob['part_label'] = label
    return ob


def rb_iso_tank(K, body, formula, frame='drum_slate', corner='cap_steel', P=RB_ISO_TANK):
    L = {'tank': 1, 'front': 2, 'back': 3, 'corner': 4, 'fitting': 5, 'end': 6, 'collar': 7}; hosts = []
    body_m, frame_m, corner_m = (rb_toon(m, lights=(), tones=3) for m in (body, frame, corner))
    edge_m, glint_m, shade_m = rb_tone(frame, 2, 0.60), rb_flat('cream_print'), rb_tone(body, 0)
    r, hl, dish, zc = P['r'], P['half_length'], P['dish'], P['zc']; X, Y, Z = P['frame'][0] / 2, P['frame'][1] / 2, P['frame'][2]; b, post, q = P['rail'], P['post'], P['corner']

    def add(ob, label, clean=True):
        ob['part_label'] = label; hosts.append(ob.name)
        return pw_clean_water(ob) if clean else ob

    def along_x(ob):                                            # a lathe made round Z, laid along X on the tank's axis
        for v in ob.data.vertices:
            v.co = Vector((v.co.z, v.co.y, zc - v.co.x))
        return ob

    def quad(name, pts, mat, label):                            # a painted patch given its four corners
        o, e, f = Vector(pts[0]), Vector(pts[1]) - Vector(pts[0]), Vector(pts[3]) - Vector(pts[0])
        return rb_print(K, name, [(0, 0), (1, 0), (1, 1), (0, 1)], lambda u, v: o + e * u + f * v, mat, label, max_edge=2.0)

    # The tank: a cylinder with a domed head at each end.
    prof = [(r * math.sin(math.radians(t)), -hl + dish * (1 - math.cos(math.radians(t)))) for t in range(0, 91, 5)]
    add(along_x(pw_lathe_z(K, 'rb_iso_tank', prof + [(rr, -z) for rr, z in reversed(prof)], body_m, (0.0, 0.0), 160)), L['tank'], clean=False)

    def side(lift):                                             # u along the tank, v round it from the label's middle
        def f(u, v):
            t = math.radians(P['panel_tilt']) + v / r
            return Vector((u, -(r + lift) * math.cos(t), zc + (r + lift) * math.sin(t)))
        return f

    def head(lift):                                             # the near head: u round it (0 = front, 90 = up), v out from its middle, degrees
        def f(u, v):
            t, k = math.radians(u * 100), math.radians(v * 100)
            return Vector((hl - dish + (dish + lift) * math.cos(k), -(r + lift) * math.sin(k) * math.cos(t), zc + (r + lift) * math.sin(k) * math.sin(t)))
        return f
    sx, sw0, sw1, sz0, sz1, sy = P['saddle']; st, proud = P['strap']
    for k, (x0, x1, v0, v1) in enumerate(((-0.562, -0.530, -0.070, 0.205), (-0.512, -0.500, -0.070, 0.205), (0.455, 0.487, -0.070, 0.205), (0.507, 0.519, -0.070, 0.205), (-0.365, -0.265, 0.300, 0.322), (0.185, 0.365, 0.300, 0.322))):
        rb_flat_print(K, 'rb_iso_glint_%d' % k, rb_rounded_rect(x0, x1, v0, v1, 0.003), side(0.003), 'cream_print', L['tank'])
    for k, (u0, u1, v0, v1) in enumerate(((0.72, 1.14, 0.42, 0.52), (1.22, 1.30, 0.42, 0.52))):
        rb_print(K, 'rb_iso_head_glint_%d' % k, [(u0 + (u1 - u0) * j / 12, v0) for j in range(13)] + [(u1 - (u1 - u0) * j / 12, v1) for j in range(13)], head(0.003), glint_m, L['tank'], max_edge=0.08)
    k = P['stretch']
    rb_formula_label(K, 'rb_iso_label', formula, lambda lift: (lambda u, v: side(lift)(u * k, v)), 0.0, L['tank'], P['panel'])

    # Collars that fix the tank's ends to the end frames, and straps over the tank at the saddles.
    co, ci, c0, c1 = P['collar']
    for sign in (-1, 1):
        ring = [(ci, c0), (co, c0), (co, c1), (ci, c1)]; n = 160
        vs = [(sign * z, rr * math.cos(2 * math.pi * i / n), zc + rr * math.sin(2 * math.pi * i / n)) for rr, z in ring for i in range(n)]
        ob = mesh(K, 'rb_iso_collar_%d' % sign, vs, [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for j in range(4) for i in range(n)], frame_m, False)
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
        add(pw_smooth(ob, 35), L['collar'])
        add(along_x(pw_lathe_z(K, 'rb_iso_strap_%d' % sign, [(0.0, sign * sx - st), (r + proud, sign * sx - st), (r + proud, sign * sx + st), (0.0, sign * sx + st)], corner_m, (0.0, 0.0), 160)), L['fitting'])
        foot = [(sign * sx - sw0, sz0), (sign * sx + sw0, sz0), (sign * sx + sw1, sz1), (sign * sx - sw1, sz1)]
        add(rb_prism(K, 'rb_iso_saddle_%d' % sign, foot, lambda u, v, t: (u, t, v), -sy, sy, corner_m, L['fitting']), L['fitting'])
        quad('rb_iso_saddle_lit_%d' % sign, [(sign * sx - sw0 + 0.014, -sy - 0.002, sz0 + 0.034), (sign * sx - sw0 + 0.032, -sy - 0.002, sz0 + 0.034), (sign * sx - sw1 + 0.022, -sy - 0.002, sz1 - 0.008), (sign * sx - sw1 + 0.006, -sy - 0.002, sz1 - 0.008)], glint_m, L['fitting'])

    # Hatch and valve.
    for name, (x, neck, cap, z0, z1) in (('hatch', P['hatch']), ('valve', P['valve'])):
        m = body_m if name == 'hatch' else corner_m
        add(pw_lathe_z(K, 'rb_iso_%s_neck' % name, [(0.0, zc + r - 0.05), (neck, zc + r - 0.05), (neck, z0 + 0.004), (0.0, z0 + 0.004)], m, (x, 0.0), 96), L['fitting'])
        add(pw_lathe_z(K, 'rb_iso_%s_cap' % name, [(0.0, z0), (cap, z0), (cap, z1 - 0.010), (cap - 0.010, z1), (0.0, z1)], m, (x, 0.0), 96), L['fitting'])
        rb_line(pw_circle_z(K, 'rb_iso_%s_line' % name, (x, 0.0), z0 - E, cap + E, L['fitting'])); rb_line(pw_circle_z(K, 'rb_iso_%s_rim' % name, (x, 0.0), z1 - 0.010 + E, cap + E, L['fitting']))
        if name == 'hatch':
            for j, left in enumerate((58, 34, 10, -14, -38, -62)):
                rb_strip(K, 'rb_iso_hatch_rib_%d' % j, lambda z: cap, (x, 0.0), (left - 2.5, left + 2.5), (z0 + 0.010, z1 - 0.014), L['fitting'], 0.004, mat=shade_m)
            rb_strip(K, 'rb_iso_hatch_glint', lambda z: cap, (x, 0.0), (40.0, 52.0), (z0 + 0.010, z1 - 0.014), L['fitting'], 0.004)

    # The frame: long rails, end rails, posts and corner castings, with a bright line along each edge toward the light.
    for where, sign in (('front', -1), ('back', 1)):
        ys = sorted((sign * Y, sign * (Y - b)))
        for j, zs in enumerate(((0.0, b), (Z - b, Z))):
            add(rb_box(K, 'rb_iso_%s_rail_%d' % (where, j), (-X + 0.02, X - 0.02), ys, zs, frame_m, L[where], 0.005), L[where])
            y0 = ys[0] + 0.006
            quad('rb_iso_%s_edge_%d' % (where, j), [(-X + q, y0, zs[1] + 0.002), (X - q, y0, zs[1] + 0.002), (X - q, y0 + 0.018, zs[1] + 0.002), (-X + q, y0 + 0.018, zs[1] + 0.002)], edge_m, L[where])
        for end in (-1, 1):
            xs = sorted((end * X, end * (X - post))); label = L['back'] if (where == 'back' and end < 0) else L['end'] if where == 'back' else L['front']
            add(rb_box(K, 'rb_iso_%s_post_%d' % (where, end), xs, sorted((sign * Y, sign * (Y - post))), (0.02, Z - 0.02), frame_m, label, 0.005), label)
            if where == 'back':
                continue
            y = -Y - 0.002
            quad('rb_iso_%s_post_edge_%d' % (where, end), [(xs[0] + 0.007, y, q + 0.004), (xs[0] + 0.021, y, q + 0.004), (xs[0] + 0.021, y, Z - q - 0.004), (xs[0] + 0.007, y, Z - q - 0.004)], edge_m, label)
    g, g0, g1 = P['gusset']
    for end in (-1, 1):
        label = L['end'] if end > 0 else L['back']; xs = sorted((end * X, end * (X - b)))
        for j, zs in enumerate(((0.0, b), (Z - b, Z))):
            add(rb_box(K, 'rb_iso_cross_%d_%d' % (end, j), xs, (-Y + 0.02, Y - 0.02), zs, frame_m, label, 0.005), label)
            quad('rb_iso_cross_edge_%d_%d' % (end, j), [(xs[1] - 0.024, -Y + q, zs[1] + 0.002), (xs[1] - 0.006, -Y + q, zs[1] + 0.002), (xs[1] - 0.006, Y - q, zs[1] + 0.002), (xs[1] - 0.024, Y - q, zs[1] + 0.002)], edge_m, label)
            for ss in (-1, 1):                                  # a plate across each corner of the end frame, up to the collar
                cy, cz = ss * (Y - post + 0.004), (zs[1] - 0.004) if j == 0 else (zs[0] + 0.004); up = 1 if j == 0 else -1
                add(rb_prism(K, 'rb_iso_gusset_%d_%d_%d' % (end, j, ss), [(cy, cz), (cy - ss * g, cz), (cy, cz + up * g)], lambda u, v, t: (end * t, u, v), g0, g1, frame_m, label), label)
    over = 0.008
    for j, (ex, ey, ez) in enumerate(((m, n_, o_) for m in (-1, 1) for n_ in (-1, 1) for o_ in (0, 1))):
        xs = sorted((ex * (X + over), ex * (X + over - q))); ys = sorted((ey * (Y + over), ey * (Y + over - q))); zs = (0.0, q) if ez == 0 else (Z + over - q, Z + over)
        add(rb_box(K, 'rb_iso_corner_%d' % j, xs, ys, zs, corner_m, L['corner'], 0.010), L['corner'])
        cx, cy, cz = sum(xs) / 2, sum(ys) / 2, sum(zs) / 2; hole = rb_rounded_rect(-0.021, 0.021, -0.026, 0.026, 0.018)
        if ey < 0:
            rb_flat_print(K, 'rb_iso_hole_%d' % j, hole, lambda u, v: Vector((cx + u, ys[0] - 0.003, cz + v)), 'bore', L['corner'])
        if ex > 0:
            rb_flat_print(K, 'rb_iso_end_hole_%d' % j, hole, lambda u, v: Vector((xs[1] + 0.003, cy + u, cz + v)), 'bore', L['corner'])
    return {'hosts': hosts, 'labels': L, 'P': P}
