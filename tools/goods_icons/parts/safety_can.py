# The safety can (Kerosene), after the AI Kerosene icon: a round steel Type I safety can, the squat
# 5 gallon size (its wall about as tall as 0.85 of its width, as in the AI icon). A rolled bead at the foot and at
# the seam where the domed top meets the wall; one fixed strap handle over the top; a short spout at the
# front left whose spring lid is opened by a lever reaching up toward the handle, so a thumb works it while
# the hand carries the can; and a cream label with the flame. Lengths are in the can's diameter (D = 1).
RB_SAFETY_CAN = {
    'wall': 0.85, 'dome': 0.17, 'top': 0.20,                # the wall's height, how high the dome rises, the flat top's radius
    'bead': (0.016, 0.034),                                 # how far the beads stand proud, and their height
    'spout': {'at': (-0.285, -0.200), 'neck': (0.095, 0.125), 'lid': (0.128, 0.075)},      # where on the dome; the neck's radius and height; the lid's
    'lever': {'toward': (1.0, 0.30), 'width': 0.100, 'thick': 0.034, 'stem': 0.055, 'angle': 22.0, 'pivot': 0.15, 'long': 0.42, 'bracket': 0.15},      # the lever's section; the stem from the lid; how steeply it rises toward the handle; where it pivots and how long it is; the bracket's foot
    'handle': {'x': (-0.02, 0.33), 'y': 0.07, 'rise': 0.19, 'thick': 0.062, 'wide': 0.050, 'bend': 0.07, 'tab': 0.085},     # one flat strap across the top: its feet, how high, its section, bends and the tabs riveted to the dome
    'label': {'u': 0.29, 'v': (0.22, 0.63), 'round': 0.045, 'flame': 0.35},       # the label's half width (along the wall), its heights, corners, the flame's height
}


def rb_safety_can_dome(P):
    """The dome's profile from the wall's top to the axis: a quarter ellipse flattened to the top."""
    W, Hd, rt = P['wall'] + P['bead'][1], P['dome'], P['top']; prof = []
    for k in range(25):
        t = math.pi / 2 * k / 24; r = 0.5 * math.cos(t)
        if r < rt:
            break
        prof.append((r, W + Hd * math.sin(t)))
    prof.append((rt, prof[-1][1])); prof.append((0.0, prof[-1][1]))
    return prof


def rb_safety_can_height(P, r):
    """How high the dome stands at a distance r from the axis."""
    prof = rb_safety_can_dome(P)
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if r1 <= r <= r0 and r0 > r1:
            return z0 + (z1 - z0) * (r0 - r) / (r0 - r1)
    return prof[-1][1]


def rb_safety_can(K, paint, lever='enamel_yellow', P=RB_SAFETY_CAN):
    L = {'body': 1, 'beads': 2, 'spout': 3, 'lever': 4, 'handle': 5, 'bracket': 6}; hosts = []
    body_m = rb_toon(paint, lights=(), tones=3); lever_m = rb_toon(lever, lights=(), tones=3)
    bp, bh = P['bead']; W = P['wall']; R = 0.5

    def part(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); hosts.append(ob.name)
        return ob
    part(pw_lathe_z(K, 'rb_safety_can_body', [(0.0, 0.0), (R, 0.0), (R, W + bh)] + rb_safety_can_dome(P), body_m, (0.0, 0.0), 160), L['body'], 30)
    bead = lambda z: [(R - 0.01, z), (R + bp * 0.7, z + 0.002), (R + bp, z + bh / 2), (R + bp * 0.7, z + bh - 0.002), (R - 0.01, z + bh)]
    part(pw_lathe_z(K, 'rb_safety_can_foot', [(0.0, 0.0)] + bead(0.0)[1:] + [(0.0, bh)], body_m, (0.0, 0.0), 160), L['beads'], 60)
    part(pw_lathe_z(K, 'rb_safety_can_seam', [(0.0, W)] + bead(W) + [(0.0, W + bh)], body_m, (0.0, 0.0), 160), L['beads'], 60)
    # The spout: a neck square to the dome where it stands, and its spring lid.
    S = P['spout']; sx, sy = S['at']; r_at = math.hypot(sx, sy); z_at = rb_safety_can_height(P, r_at)
    dz = rb_safety_can_height(P, r_at - 0.01) - z_at; out = Vector((sx, sy, 0.0)).normalized()
    ax = (out * dz + Vector((0.0, 0.0, 0.01))).normalized()
    base = Vector((sx, sy, z_at)); u = ax.cross(Vector((0.0, 0.0, 1.0))).normalized() if abs(ax.z) < 0.999 else Vector((1.0, 0.0, 0.0)); w = ax.cross(u)
    (rn, hn), (rl, hl) = S['neck'], S['lid']

    def turned(name, profile, mat, label):
        ob = pw_lathe_z(K, 'rb_safety_can_' + name, profile, mat, (0.0, 0.0), 72)
        for v in ob.data.vertices:
            v.co = base + u * v.co.x + w * v.co.y + ax * v.co.z
        return part(ob, label)
    turned('neck', [(0.0, -0.05), (rn, -0.05), (rn, hn), (0.0, hn)], body_m, L['spout'])
    turned('lid', [(0.0, hn - 0.005), (rl, hn - 0.005), (rl, hn + hl * 0.55), (rl * 0.80, hn + hl * 0.92), (rl * 0.55, hn + hl), (0.0, hn + hl)], body_m, L['spout'])
    def solid(name, vs, fs, mat, label, bevel_w=0.0):
        ob = mesh(K, name, [tuple(v) for v in vs], fs, mat, False)
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
        if bevel_w:
            mod = ob.modifiers.new('round', 'BEVEL'); mod.width = bevel_w; mod.segments = 3; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(50)
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=mod.name)
        return part(ob, label)

    def strap(name, path, normal, thick, wide, mat, label):
        """A bar of rectangular section along `path`: `thick` in the plane the path bends in, `wide` along `normal`."""
        rows = []
        for k, p in enumerate(path):
            t = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized(); b = t.cross(normal).normalized()
            rows.append([p + b * thick / 2 + normal * wide / 2, p - b * thick / 2 + normal * wide / 2, p - b * thick / 2 - normal * wide / 2, p + b * thick / 2 - normal * wide / 2])
        vs = [c for r in rows for c in r]; n = len(rows)
        fs = [(4 * k + a, 4 * k + (a + 1) % 4, 4 * (k + 1) + (a + 1) % 4, 4 * (k + 1) + a) for k in range(n - 1) for a in range(4)] + [(3, 2, 1, 0), (4 * (n - 1), 4 * (n - 1) + 1, 4 * (n - 1) + 2, 4 * (n - 1) + 3)]
        return solid(name, vs, fs, mat, label, 0.006)

    def rivet(name, centre, normal, r, label):
        e1 = normal.cross(Vector((0.0, 0.0, 1.0)) if abs(normal.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized(); e2 = normal.cross(e1)
        rb_print(K, name, [(r * math.cos(2 * math.pi * k / 16), r * math.sin(2 * math.pi * k / 16)) for k in range(16)],
                 lambda a, b: centre + e1 * a + e2 * b + normal * 0.003, rb_flat('cream_print'), label, max_edge=0.01)
    Z = Vector((0.0, 0.0, 1.0))
    # The lid's clamp, as on a real Type I can: a bracket stands on the dome beside the spout; the yellow lever pivots on a
    # pin in it; the lever's short front end is joined to the middle of the lid by a stem, so pressing its long back end
    # (under the thumb of the hand on the handle) lifts the lid.
    V = P['lever']; h = Vector((*V['toward'], 0.0)).normalized()          # level, mostly to the right: toward the handle's near leg
    side = h.cross(Z).normalized()
    if side.y > 0:
        side = -side                                    # the side toward us
    lid_top = base + ax * (hn + hl); a_end = lid_top + Z * V['stem']
    d = (h * math.cos(math.radians(V['angle'])) + Z * math.sin(math.radians(V['angle']))).normalized()
    pivot = a_end + d * V['pivot']; b_end = a_end + d * V['long']; up = side.cross(d).normalized()
    if up.z < 0:
        up = -up
    w2, t2 = V['width'] / 2, V['thick'] / 2; ends = (a_end - d * 0.035, b_end)       # its broad side stands upright, facing us, like the bracket's plates
    corners = lambda p: [p + side * t2 + up * w2, p - side * t2 + up * w2, p - side * t2 - up * w2, p + side * t2 - up * w2]
    vs = corners(ends[0]) + corners(ends[1])
    solid('rb_safety_can_lever', vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], lever_m, L['lever'], 0.014)
    stem = pw_lathe_z(K, 'rb_safety_can_stem', [(0.0, -0.01), (0.022, -0.01), (0.022, V['stem'] + 0.01), (0.0, V['stem'] + 0.01)], body_m, (0.0, 0.0), 32)
    for v in stem.data.vertices:
        v.co = lid_top + Vector((v.co.x, v.co.y, 0.0)) + Z * v.co.z
    part(stem, L['spout'])
    # The bracket: a plate on each side of the lever, from the dome up past the pivot.
    for k, off in enumerate((t2 + 0.009, -(t2 + 0.009))):
        foot = pivot + side * off; zf = rb_safety_can_height(P, math.hypot(foot.x, foot.y)) - 0.01; L_ = V['bracket']
        quad = [foot + h * L_ / 2 - Z * (foot.z - zf), foot - h * L_ / 2 - Z * (foot.z - zf), foot - h * L_ * 0.3 + Z * 0.03, foot + h * L_ * 0.3 + Z * 0.03]
        vs = [q + side * 0.008 for q in quad] + [q - side * 0.008 for q in quad]
        solid('rb_safety_can_bracket_%d' % k, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], body_m, L['bracket'], 0.004)
    rivet('rb_safety_can_pivot_pin', pivot + side * (t2 + 0.009 + 0.009), side, 0.020, L['bracket'])      # the pin's head on the front ear
    # One handle: a flat strap over the top, each foot bent out into a tab riveted to the dome.
    Hd = P['handle']; x0, x1 = Hd['x']; y = Hd['y']; b = Hd['bend']; q = math.pi / 2; zd = lambda x: rb_safety_can_height(P, math.hypot(x, y))
    t = Hd['thick']; z0, z1 = zd(x0), zd(x1); zt = max(z0, z1) + Hd['rise']; tab = Hd['tab']
    path = [Vector((x0 - tab, y, zd(x0 - tab) + t / 2)), Vector((x0 - 0.02, y, z0 + t / 2))]
    path += [Vector((x0 + b - b * math.cos(a), y, zt - b + b * math.sin(a))) for a in (q * j / 8 for j in range(1, 9))]
    path += [Vector((x1 - b + b * math.sin(a), y, zt - b + b * math.cos(a))) for a in (q * j / 8 for j in range(9))]
    path += [Vector((x1 + 0.02, y, z1 + t / 2)), Vector((x1 + tab, y, zd(x1 + tab) + t / 2))]
    strap('rb_safety_can_handle', path, Vector((0.0, 1.0, 0.0)), t, Hd['wide'], body_m, L['handle'])
    for k, x in enumerate((x0 - tab * 0.55, x1 + tab * 0.55)):
        n_ = Vector((x, y, 0.0)).normalized() * -(zd(x + 0.01) - zd(x)) / 0.01 + Z; n_.normalize()
        rivet('rb_safety_can_rivet_%d' % k, Vector((x, y, zd(x) + t)), n_, 0.018, L['handle'])
    # The label: a cream panel wrapped round the front, its edge inked, and the flame in the ink colour.
    B = P['label']; v0, v1 = B['v']; at = lambda lift: (lambda a, v: rb_wrap(R + lift, 0.0)(a, v))
    outline = rb_rounded_rect(-B['u'], B['u'], v0, v1, B['round'])
    rb_print(K, 'rb_safety_can_label', outline, at(0.004), rb_flat('cream_print'), L['body'], max_edge=0.02)
    edge = rb_dense(outline, 0.012, closed=True)
    rb_line(tagged_line(K, 'rb_safety_can_label_edge', [tuple(at(0.006)(a, v)) for a, v in edge], L['body'], closed=True))
    flame = rb_symbol('flame', B['flame']); mid = (v0 + v1) / 2
    rb_print(K, 'rb_safety_can_flame', [(a, v + mid) for a, v in flame], at(0.007), rb_flat('ink_print'), L['body'], max_edge=0.01)
    # Cream glints down the lit left of the wall, avoiding the label, and on the dome.
    rb_strip(K, 'rb_safety_can_shine', lambda z: R, (0.0, 0.0), (52.0, 62.0), (0.08, W - 0.06), L['body'], 0.01)
    rb_strip(K, 'rb_safety_can_shine_thin', lambda z: R, (0.0, 0.0), (66.0, 69.0), (0.10, W - 0.10), L['body'], 0.01)
    return {'hosts': hosts, 'labels': L, 'P': P}
