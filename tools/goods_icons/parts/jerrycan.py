# The jerry can (Diesel), after the AI Diesel icon as the owner directed (5 December): one can,
# one handle, its top front corner cut off at an angle with the screw cap standing square on that face, well
# rounded corners, and a pressed X whose arms meet a pressed square in the middle. Two pressed halves welded
# at a seam round the middle. Lengths are in the can's own width (W = 1); it is 165 mm deep for 345 mm wide.
from mathutils import Matrix

RB_JERRYCAN = {
    'depth': 0.478, 'height': 1.174,                        # 165 and 405 mm
    'round': 0.15, 'edge': 0.07, 'cut': 0.30,               # the corners seen head on; the edges round the broad sides; the cut-off corner, along each side
    'x': {'inset': 0.23, 'square': 0.115, 'flat': 0.038, 'wide': 0.068, 'deep': 0.042, 'island': (0.075, 0.020)},     # the pressing: arms from this far in from the corners, to a square this half size; its floor's and top's half widths; depth; the raised square inside it: half size, and how far below the side it stands
    'handle': {'x': (-0.02, 0.40), 'rise': 0.24, 'r': 0.052, 'bend': 0.10},       # one handle along the top, at the back end; how high; the tube; its bends
    'cap': {'neck': (0.085, 0.050), 'cap': (0.118, 0.105), 'ribs': 22},           # the neck's radius and height, and the screw cap's, square to the cut face
}


def rb_jerrycan_outline(P):
    """The can seen head on, in (x, z): a rounded rectangle with its top left corner cut off."""
    H, c = P['height'], P['cut']
    return rb_rounded_polygon([(-0.5, 0.0), (0.5, 0.0), (0.5, H), (-0.5 + c, H), (-0.5, H - c)], P['round'], 12)


def rb_jerrycan_pressing(P):
    """The pressed pattern in (x, z): four arms from near the corners to the corners of a square in the middle,
    and the square. Returns the arms as segments, the square's half size and centre, each shape's distance
    function, and the depth at (x, z)."""
    H, X = P['height'], P['x']; i, s = X['inset'], X['square']; cz = H / 2
    arms = [((sx * (0.5 - i), cz + sz * (cz - i)), (sx * s, cz + sz * s)) for sx in (-1, 1) for sz in (-1, 1)]

    def to_segment(p, a, b):
        ax, az = b[0] - a[0], b[1] - a[1]; t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * az) / (ax * ax + az * az)))
        return math.hypot(p[0] - a[0] - ax * t, p[1] - a[1] - az * t)

    def to_square(p):
        return math.hypot(max(abs(p[0]) - s, 0.0), max(abs(p[1] - cz) - s, 0.0))
    ease = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))
    distances = [lambda p, a=a, b=b: to_segment(p, a, b) for a, b in arms] + [to_square]
    k, lift = X['island']; wall = X['wide'] - X['flat']

    def depth(p):                                       # pressed down, except a square island in the middle that rises most of the way back
        d = X['deep'] * ease((X['wide'] - min(f(p) for f in distances)) / wall)
        inside = max(abs(p[0]), abs(p[1] - cz))
        return d - (X['deep'] - lift) * ease((k + wall / 2 - inside) / wall)
    return arms, (s, cz), distances, depth


def rb_jerrycan_body(K, name, P, mat):
    """The body: the outline carried through the can's depth, its edges rounded, an even mesh, the pattern pressed into both broad sides."""
    D = P['depth']

    def apply(ob, mod):
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    loop = rb_jerrycan_outline(P); n = len(loop)
    vs = [(p[0], y, p[1]) for y in (-D / 2, D / 2) for p in loop]
    ob = mesh(K, name, vs, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], mat, False)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
    bevel = ob.modifiers.new('edges', 'BEVEL'); bevel.width = P['edge']; bevel.segments = 8; bevel.limit_method = 'ANGLE'; bevel.angle_limit = math.radians(40); apply(ob, bevel)
    even = ob.modifiers.new('even', 'REMESH'); even.mode = 'VOXEL'; even.voxel_size = 0.0075; apply(ob, even)
    depth = rb_jerrycan_pressing(P)[3]
    for v in ob.data.vertices:
        if abs(v.co.y) > D / 2 - 0.004:
            v.co.y -= math.copysign(depth((v.co.x, v.co.z)), v.co.y)
    relax = ob.modifiers.new('relax', 'SMOOTH'); relax.factor = 0.4; relax.iterations = 3; apply(ob, relax)
    pw_smooth(ob, 80); rb_soften_normals(ob, 6)
    return ob


def rb_jerrycan(K, paint, P=RB_JERRYCAN):
    """One can standing at the origin, its broad sides facing -y, the cut corner and cap at the left (-x)."""
    from mathutils.bvhtree import BVHTree
    L = {'body': 1, 'handle': 2, 'neck': 3, 'cap': 4}; D, H, c = P['depth'], P['height'], P['cut']; hosts = []
    body_m = rb_toon(paint, lights=(), tones=3); cap_m = rb_toon('plastic_ivory', lights=(), tones=3)
    body = rb_jerrycan_body(K, 'rb_jerrycan_body', P, body_m); body['part_label'] = L['body']; noink(body); hosts.append(body.name)
    tree = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])
    # One handle, along the top at its back end, on the seam.
    Hd = P['handle']; x0, x1 = Hd['x']; up, b = Hd['rise'], Hd['bend']; q = math.pi / 2
    path = [Vector((x0, 0.0, H - 0.03))] + [Vector((x0 + b - b * math.cos(t), 0.0, H + up - b + b * math.sin(t))) for t in (q * j / 8 for j in range(9))]
    path += [Vector((x1 - b + b * math.sin(t), 0.0, H + up - b + b * math.cos(t))) for t in (q * j / 8 for j in range(9))] + [Vector((x1, 0.0, H - 0.03))]
    handle = K.sweep('rb_jerrycan_handle', [tuple(p) for p in path], Hd['r'], body_m, seg=32)
    handle['part_label'] = L['handle']; noink(handle); pw_smooth(handle, 60); hosts.append(handle.name)
    # The neck and the screw cap, square to the cut face, in its middle.
    C = P['cap']; (rn, hn), (rc, hc) = C['neck'], C['cap']
    ax = Vector((-1.0, 0.0, 1.0)).normalized(); mid = Vector((-0.5 + c / 2, 0.0, H - c / 2))
    face = tree.ray_cast(mid + ax * 1.0, -ax, 2.0)[0] or mid
    u, w = Vector((ax.z, 0.0, -ax.x)), Vector((0.0, 1.0, 0.0))

    def turned(name, profile, mat, label, n=96):
        ob = pw_lathe_z(K, 'rb_jerrycan_' + name, profile, mat, (0.0, 0.0), n)
        for v in ob.data.vertices:
            v.co = face + u * v.co.x + w * v.co.y + ax * v.co.z
        ob['part_label'] = label; noink(ob); pw_smooth(ob, 40); hosts.append(ob.name)
        return ob
    turned('neck', [(0.0, -0.06), (rn, -0.06), (rn, hn), (0.0, hn)], body_m, L['neck'])
    turned('cap', [(0.0, hn - 0.01), (rc, hn - 0.01), (rc, hn + hc - 0.025), (rc - 0.025, hn + hc), (0.0, hn + hc)], cap_m, L['cap'])
    on_axis = lambda along, rad, a: face + ax * along + (u * math.cos(a) + w * math.sin(a)) * rad
    for j in range(C['ribs']):                              # the cap's grip: dark grooves round its side
        a = 2 * math.pi * j / C['ribs']
        vs = [tuple(on_axis(al, rc + 0.003, a + da)) for al in (hn + 0.015, hn + hc - 0.035) for da in (-0.045, 0.045)]
        rib = mesh(K, 'rb_jerrycan_rib_%d' % j, vs, [(0, 1, 3, 2)], rb_flat('bore'), False); pw_clean_water(rib); noink(rib); rib['part_label'] = L['cap']; rib.pass_index = 73
    # The pressing's rim, inked where it meets the flat side; the weld seam down the narrow end that shows.
    arms, (s, cz), distances, _ = rb_jerrycan_pressing(P); wide = P['x']['wide']

    def capsule(a, b, n=40):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); s_ = Vector((-d.y, d.x))
        loop = [b + s_ * (wide * math.cos(math.pi * k / n)) + d * (wide * math.sin(math.pi * k / n)) for k in range(n + 1)]
        return loop + [a - s_ * (wide * math.cos(math.pi * k / n)) - d * (wide * math.sin(math.pi * k / n)) for k in range(n + 1)]
    square = [Vector(p) + Vector((0.0, cz)) for p in rb_rounded_rect(-s - wide, s + wide, -s - wide, s + wide, wide, 10)]
    shapes = [capsule(a, b) for a, b in arms] + [square]
    for i, shape in enumerate(shapes):
        others = [f for k, f in enumerate(distances) if k != i]; runs, run = [], []
        for p in map(Vector, rb_dense([tuple(p) for p in shape], 0.006, closed=True)):
            if all(f((p.x, p.y)) > wide + 1e-4 for f in others):
                run.append(p)
            elif run:
                runs.append(run); run = []
        if run:
            runs.append(run)
        if len(runs) > 1 and (runs[0][0] - runs[-1][-1]).length < 0.02:
            runs[0] = runs.pop() + runs[0]
        for k, run in enumerate(runs):
            if len(run) > 2:
                rb_line(tagged_line(K, 'rb_jerrycan_press_%d_%d' % (i, k), [(p.x, -D / 2 - 0.004, p.y) for p in run], L['body']))
    k_, _ = P['x']['island']; wall = P['x']['wide'] - P['x']['flat']; e = k_ + wall / 2
    island = [(p[0], -D / 2 - 0.004, p[1] + cz) for p in rb_dense(rb_rounded_rect(-e, e, -e, e, 0.02, 6), 0.006, closed=True)]
    rb_line(tagged_line(K, 'rb_jerrycan_island', island, L['body'], closed=True))
    seam = []
    for j in range(161):
        hit = tree.ray_cast(Vector((1.5, 0.0, H * j / 160)), Vector((-1, 0, 0)), 3.0)[0]
        if hit is not None:
            seam.append(tuple(hit + Vector((0.004, 0, 0))))
    rb_line(tagged_line(K, 'rb_jerrycan_seam', seam, L['body']))
    # Cream glints on lit edges, laid on the body's surface: down the rounded left edge of the front, and along the
    # rounded edge between the front and the cut face.
    cream = rb_flat('cream_print')

    def on_body(x, z):
        hit = tree.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 6.0)[0]
        return (hit if hit is not None else Vector((x, -D / 2, z))) - Vector((0, 0.004, 0))
    rb_print(K, 'rb_jerrycan_glint_left', [(-0.478, 0.24), (-0.462, 0.24), (-0.462, H - c - 0.12), (-0.478, H - c - 0.08)], on_body, cream, L['body'], max_edge=0.02)
    t = Vector((1.0, 1.0)).normalized(); n_ = Vector((t.y, -t.x)); a0 = Vector((-0.5, H - c)) + t * 0.13 + n_ * 0.032; a1 = Vector((-0.5 + c, H)) - t * 0.20 + n_ * 0.032
    rb_print(K, 'rb_jerrycan_glint_cut', [tuple(a0), tuple(a1), tuple(a1 + n_ * 0.016), tuple(a0 + n_ * 0.016)], on_body, cream, L['body'], max_edge=0.02)
    return {'hosts': hosts, 'labels': L, 'P': P}
