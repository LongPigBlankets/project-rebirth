# Cast ingots, for the plain metals. One sloped ingot, `rb_ingot`, is stacked in different ways, after
# the 2D icons. Light is fixed at the upper left, so tops are lit, ends that face us are in the middle
# tone and the long right-hand sides are in shade. The cream follows the 2D Copper icon.

# The shared ingot, worked back from the corners in the 2D Copper icon: its foot is 1 wide. Lengths
# run along Y, with the near end toward the camera.
RB_INGOT = {'foot': (1.0, 1.97), 'top': (0.67, 1.67), 'high': 0.51, 'round': 0.050}      # `round` = the radius of its edges (owner: slightly rounded corners)

# Where its highlights are, as (share across, share along) on the top and (share across, share down)
# on the near end, read off the 2D Copper icon. Where two meet on an edge, both go just past it, or
# bare metal shows between them.
RB_INGOT_SHINE = {
    'top': ((0.0, 0.0), (0.60, 0.0), (0.60, 0.06), (0.38, 0.62), (0.277, 0.138), (0.15, 0.416), (0.135, 0.985), (0.006, 0.985)),
    'top_near': ((0.0, -0.003), (1.005, -0.003), (0.97, 0.046), (0.0, 0.046)),
    'top_right': ((0.90, -0.003), (1.006, -0.003), (1.004, 0.985)),
    'end': ((0.155, 0.13), (0.43, 0.13), (0.085, 0.92)),
    'end_left': ((0.004, 0.0), (0.100, 0.0), (0.060, 0.97), (0.004, 0.97)),
    'top_corner': ((0.850, 0.040), (0.852, 0.046), (0.880, 0.050), (0.897, 0.058), (0.906, 0.075), (0.930, 0.075), (0.930, 0.040)),      # rounds the corner between those two
    'end_right': ((0.872, -0.005), (0.900, 0.012), (0.917, 0.035), (0.927, 0.070), (0.935, 0.110), (1.003, 0.84), (1.004, -0.005)),
}
# Where its dots start: a line across a face, and the corner they grow toward, as (share across,
# share down). On the side, `across` runs from its near edge, and the part past the line is a lighter tone.
RB_INGOT_DOTS = {'end': ((0.40, 0.994), (0.994, 0.20), (0.994, 0.994)), 'side': ((0.10, 0.994), (0.994, 0.08), (0.994, 0.994))}


RB_PALE_RGB = (238, 237, 232)           # a notch's rim goes part of the way to this, not to cream, which turns blue-grey yellow


def rb_quad(a, b, c, d):
    """(u, v) -> world on a flat four-cornered face: a = (0, 0), b = (1, 0), c = (1, 1), d = (0, 1)."""
    a, b, c, d = (Vector(q) for q in (a, b, c, d))
    return lambda u, v: a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v


def rb_drape(host):
    """Wraps flat marks over a host with rounded edges: mark(outline, corners, lift) takes an outline
    in a flat face's shares, and returns it measured on that face's plane and its place(x, y). The
    mark is drawn on the plane first, so that its straight lines stay straight, and each point then
    goes to the nearest point on the host, raised by `lift`."""
    from mathutils.bvhtree import BVHTree
    me = host.data; tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(f.vertices) for f in me.polygons])

    def mark(outline, corners, lift):
        share = rb_quad(*corners); o = Vector(corners[0]); e1 = (Vector(corners[1]) - o).normalized(); e2 = Vector(corners[3]) - o; e2 = (e2 - e1 * e2.dot(e1)).normalized()

        def wrap(x, y):
            q, n, _, _ = tree.find_nearest(o + e1 * x + e2 * y); return q + n * lift
        return [((share(*w) - o).dot(e1), (share(*w) - o).dot(e2)) for w in outline], wrap

    def onto(point, lift):
        q, n, _, _ = tree.find_nearest(point); return q + n * lift
    mark.onto = onto
    return mark


def rb_past_line(place, line, gain=1.0, start=0.88, drop=0.44):
    """How lit each point of a face counts as: `start` up to a line across it, then less toward a
    corner. `line` = (two points on the line, the corner), in the face's own shares."""
    p, q, corner = (place(*w) for w in line); along = (q - p).normalized(); n = corner - p; n = n - along * n.dot(along); far = n.length_squared
    return lambda w: start - drop * max(0.0, min(1.0, (w - p).dot(n) / far * gain))


def rb_cut_shape(host, ring, place, t0, t1):
    """Cut a solid from a host: the outline `ring` of (a, b), from t0 to t1. place(a, b, t) puts each point in the world."""
    n = len(ring); me = bpy.data.meshes.new('rb_cutter')
    me.from_pydata([tuple(place(a, b, t)) for t in (t0, t1) for a, b in ring], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    tool = bpy.data.objects.new('rb_cutter', me); bpy.context.scene.collection.objects.link(tool)
    mod = host.modifiers.new('cut', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = tool; mod.solver = 'MANIFOLD'      # 'EXACT' leaves holes round a notch, because its axis lies on the plane of the foot
    bpy.context.view_layer.update(); done = bpy.data.meshes.new_from_object(host.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    host.modifiers.remove(mod); old = host.data; host.data = done; bpy.data.meshes.remove(old); bpy.data.objects.remove(tool, do_unlink=True); bpy.data.meshes.remove(me)


def rb_cast_solid(K, name, o, levels, radius, mat):
    """A solid through rectangles stacked over `o`, each (width, length, height), from the foot up, its
    edges rounded. Returns it, its sharp corners (each level from the near left one round) and the
    directions its flat faces look: the foot, the top, then each step's near, right, far and left."""
    c = [o + Vector((sx * w / 2, sy * l / 2, z)) for w, l, z in levels for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = len(levels) - 1
    faces = [(3, 2, 1, 0), tuple(4 * n + i for i in range(4))] + [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(n) for i in range(4)]
    host = mesh(K, name, [tuple(q) for q in c], faces, mat, False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); flat = [f.normal.copy() for f in bm.faces]
    if radius:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=radius, offset_type='OFFSET', segments=6, profile=0.5, affect='EDGES', clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(host.data); bm.free()
    return host, c, flat


def rb_ingot(K, name, at, metal, label, P=RB_INGOT, shine=RB_INGOT_SHINE, dots=RB_INGOT_DOTS, side_light=0.38, accents=(), end_accents=(), extra=(), edge=None):
    """One sloped ingot standing at `at`, the middle of its foot. Returns its host. `side_light` =
    how far the lighter part of its side goes toward the middle tone.
    P['shade_wins'] = how much sooner its rounded edges take the right side's shade.
    P['cap'] = the radius of a cream dot over the near right corner, where three highlights meet. It is a little to the left, so that the shaded side stays clean.
    P['notch'] = (x, radius, depth at the foot) of a half-round notch in the foot of its near end.
    `accents` and `end_accents` = paler shapes on its top and its near end. `extra` = more
    shapes, each (face, layer, outline, material), layer 1 over layer 0. `edge` = the material of its
    highlights, instead of cream."""
    (fw, fl), (tw, tl), h = P['foot'], P['top'], P['high']; o = Vector(at)
    host, c, flat = rb_cast_solid(K, name, o, ((fw, fl, 0.0), (tw, tl, h)), P['round'], rb_tone(metal, 1))
    notch = P.get('notch')
    if notch:
        rb_cut_shape(host, [(notch[1] * math.cos(2 * math.pi * k / 64), notch[1] * math.sin(2 * math.pi * k / 64)) for k in range(64)], lambda a, b, t: (o.x + notch[0] + a, t, o.z + b), o.y - fl / 2 - 0.2, o.y - fl / 2 + notch[2])
    host['part_label'] = label; noink(host)
    tones = [2 if n.z > 0.9 else 0 if n.x > 0.5 else 1 for n in flat]      # each piece of a rounded edge takes the tone of the flat face it is nearest to
    in_notch = lambda f: notch and f.normal.z < 0.5 and math.hypot(f.center.x - o.x - notch[0], f.center.z - o.z) < notch[1] + 1e-4 and f.center.y < o.y - fl / 2 + notch[2] + 1e-4 and (f.normal.y > -0.5 or f.center.y > o.y - fl / 2 + notch[2] - 1e-4)
    rb_by_face(host, tuple(rb_tone(metal, i) for i in range(3)) + (rb_blend(metal, 0, RB_INK_RGB, None, 0.40),), lambda f: 3 if in_notch(f) else tones[max(range(len(flat)), key=lambda k: flat[k].dot(f.normal) + (P.get('shade_wins', 0.0) if k == 3 else 0.0))])
    cream = edge or rb_flat('cream_print')
    # Each face's shares run across, and then away from its upper or near edge.
    faces = {'top': (c[4], c[5], c[6], c[7]), 'end': (c[4], c[5], c[1], c[0]), 'side': (c[5], c[6], c[2], c[1])}
    mark = rb_drape(host)

    def put(name_, outline, face, lift, mat, value=None):
        flat, wrap = mark(outline, faces[face], lift); ob = rb_print(K, name_, flat, wrap, mat, label, max_edge=0.014)
        return rb_shaded(ob, value) if value else ob
    side = rb_blend(metal, 0, metal, 1, side_light)
    if side_light:
        put(name + '_side_light', dots['side'], 'side', 0.0003, side)
    for face, mat in (('end', rb_tone(metal, 1)), ('side', side)):
        put('%s_%s_dots' % (name, face), dots[face], face, 0.0006, mat, rb_past_line(rb_quad(*faces[face]), (*dots[face][:2], dots[face][-1]), gain=dots.get('gain', 1.9), start=0.83, drop=0.40))
    for k, shape in enumerate(accents):
        put('%s_accent_%d' % (name, k), shape, 'top', 0.0008, rb_blend(metal, 2, RB_PALE_RGB, None, 0.80))
    for k, shape in enumerate(end_accents):
        put('%s_end_accent_%d' % (name, k), shape, 'end', 0.0008, rb_blend(metal, 2, RB_PALE_RGB, None, 0.80))
    for k, (face, layer, shape, mat) in enumerate(extra):      # both layers stay under the highlights
        put('%s_extra_%d' % (name, k), shape, face, 0.0006 + 0.0005 * layer, mat)
    for part, outline in shine.items():
        put('%s_shine_%s' % (name, part), outline, part.split('_')[0], 0.0012, cream)
    if P.get('cap'):
        away = (flat[1] + flat[2] + flat[3]).normalized(); a = away.orthogonal().normalized(); b = away.cross(a)
        rb_print(K, name + '_cap', [(P['cap'] * math.cos(2 * math.pi * k / 24), P['cap'] * math.sin(2 * math.pi * k / 24)) for k in range(24)], lambda x, y: mark.onto(c[5] + a * x + b * y - Vector((P['cap'] * 0.8, 0.0, 0.0)), 0.0030), cream, label, max_edge=0.008)
    if notch:                                                   # its edge, then a pale rim outside that
        nx, nr, _ = notch; slope = (fl - tl) / 2 / h; on_end = lambda r, a, lift: o + Vector((nx + r * math.cos(a), -fl / 2 + slope * r * math.sin(a) - lift, r * math.sin(a))); arc = [math.pi * k / 40 for k in range(41)]
        rb_line(tagged_line(K, name + '_notch', [tuple(on_end(nr, a, E)) for a in arc[1:-1]], label))
        w = P['notch_rim']; rim = [(a, nr) for a in arc] + [(a, nr + w) for a in arc[::-1]]
        rb_print(K, name + '_notch_rim', [(a, r) for a, r in rim], lambda a, r: on_end(r, min(max(a, 0.04), math.pi - 0.04), 0.0012), rb_blend(metal, 2, RB_PALE_RGB, None, 0.45), label, max_edge=0.08)
    return host


# ------------------------------------------------------------------ the three-ingot pyramid
RB_PYRAMID = {'spread': 1.0, 'back': 0.12, 'gap_behind': 0.30}      # the lower two touch; the upper one stands a little further back; how far in the dark between them starts


def rb_ingot_pyramid(K, metal, P=RB_PYRAMID, I=RB_INGOT, side_light=0.38):
    """Two ingots side by side and a third across both, as the 2D Copper and Tin icons."""
    L = {'left': 1, 'right': 2, 'upper': 3, 'gap': 4}; x = P['spread'] / 2; h = I['high']; hosts = []
    for name, at in (('left', (-x, 0.0, 0.0)), ('right', (x, 0.0, 0.0)), ('upper', (0.0, P['back'], h))):
        hosts.append(rb_ingot(K, 'rb_ingot_' + name, at, metal, L[name], I, side_light=side_light).name)
    # The gap between the lower two is dark: a wedge set in from their near ends.
    half = (P['spread'] - I['top'][0]) / 2; y0 = -I['foot'][1] / 2 + P['gap_behind']; y1 = I['top'][1] / 2
    wedge = rb_prism(K, 'rb_ingot_gap', [(-0.012, 0.001), (0.012, 0.001), (half + 0.004, h - 0.002), (-half - 0.004, h - 0.002)], lambda u, v, t: (u, t, v), y0, y1, rb_flat('bore'), L['gap'])
    pw_clean_water(wedge); hosts.append(wedge.name)
    return {'hosts': hosts, 'labels': L, 'P': dict(P, ingot=dict(I))}


# ------------------------------------------------------------------ Aluminium's crossed stack and billet
# Three ingots lying front to back, three more side to side across them, and a round billet leaning on
# the stack (owner). An ingot is about 1 wide. The lower three are spaced out, and the upper three sit
# close together, so that all of each upper ingot's foot rests on the lower ones' flat tops.
RB_ALUMINIUM = {
    'lower': {'foot': (0.94, 3.00), 'top': (0.66, 2.82), 'high': 0.50, 'round': 0.050},
    'upper': {'foot': (2.92, 0.94), 'top': (2.74, 0.66), 'high': 0.50, 'round': 0.050, 'cap': 0.030},
    'lower_apart': 1.14, 'upper_apart': 0.94, 'gap_behind': 0.12,
    'bands': (((0.30, 0.10), (0.42, 0.10), (0.50, 0.97), (0.38, 0.97)), ((0.46, 0.10), (0.50, 0.10), (0.58, 0.97), (0.54, 0.97))),
    'glint': ((0.10, 0.10), (0.46, 0.10), (0.06, 0.94)),                                    # a soft light on each near end, as in the early draft
    'dots_lower': {'end': ((0.40, 0.994), (0.994, 0.20), (0.994, 0.994)), 'side': ((0.10, 0.994), (0.994, 0.08), (0.994, 0.994))},
    'dots_upper': {'end': ((0.62, 0.994), (0.994, 0.12), (0.994, 0.994)), 'side': ((0.30, 0.994), (0.994, 0.14), (0.994, 0.994))},
    # the billet: radius, length, how steeply it leans, how far its top is turned toward us (degrees),
    # where its foot is along Y, and the radius of its rims
    'billet': {'r': 0.36, 'long': 2.56, 'lean': 50.0, 'turn': 8.0, 'y': -0.94, 'round': 0.035},
    'tones': (38.0, 100.0),                     # its lit, middle and shaded strips change here, in degrees round from its upper side
    'streak': (64.0, 20.0, (0.05, 0.93)),       # its highlight: degrees round toward us, its width, and from and to along the billet
}


def rb_billet(K, metal, W, P, label, against):
    """A round billet leaning toward +X on the objects `against`. It slides along X until it just
    touches them, and the rim of its lower end is on the ground."""
    th, ph = math.radians(W['lean']), math.radians(W['turn']); R, long, q = W['r'], W['long'], W['round']
    axis = Vector((math.cos(th) * math.cos(ph), -math.cos(th) * math.sin(ph), math.sin(th))); side = Vector((-axis.y, axis.x, 0.0)).normalized(); side = side if side.dot(RB_VIEW['back']) > 0 else -side
    up = axis.cross(side); up = up if up.z > 0 else -up
    points = [ob.matrix_world @ v.co for ob in against for v in ob.data.vertices]
    foot = lambda x: Vector((x, W['y'], R * math.cos(th)))

    def clear(x):                                               # how far the billet is from the stack
        o = foot(x); best = 9.0
        for pt in points:
            t = (pt - o).dot(axis)
            if 0 < t < long:
                best = min(best, (pt - o - axis * t).length - R)
        return best
    lo, hi = -8.0, 0.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if clear(mid) > 0 else (lo, mid)
    base = foot(lo); n = 144; on = lambda s, deg, rr: base + axis * s + (up * math.cos(math.radians(deg)) + side * math.sin(math.radians(deg))) * rr
    turn = [math.pi / 2 * k / 6 for k in range(7)]
    loops = [(q - q * math.cos(a), R - q + q * math.sin(a)) for a in turn] + [(long * k / 12, R) for k in range(1, 12)] + [(long - q + q * math.sin(a), R - q + q * math.cos(a)) for a in turn]; m = len(loops)
    vs = [tuple(on(s, 360 * k / n, rr)) for s, rr in loops for k in range(n)]
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(m - 1) for k in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
    host = mesh(K, 'rb_al_billet', vs, fs, rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(host.data); bm.free()
    host['part_label'] = label; noink(host); t0, t1 = P['tones']

    def where(p):
        off = p - base; return off.dot(axis), abs(math.degrees(math.atan2(off.dot(side), off.dot(up))))
    rb_by_face(host, tuple(rb_tone(metal, k) for k in range(3)) + (rb_blend(metal, 0, metal, 1, 0.45),), lambda f: 3 if f.normal.dot(axis) > 0.6 else 0 if f.normal.dot(axis) < -0.6 else 2 if where(f.center)[1] < t0 else 1 if where(f.center)[1] < t1 else 0)
    rb_shaded(host, lambda p: 1.0 if where(p)[0] > long - q * 0.5 else 0.88 - 0.42 * max(0.0, min(1.0, (where(p)[1] - 84.0) / 56.0)))
    cream = rb_flat('cream_print'); a0, wide, (f0, f1) = P['streak']; steps = 60; half = lambda k: wide / 2 * math.sin(math.pi * k / steps) ** 0.6
    ring = [(long * (f0 + (f1 - f0) * k / steps), a0 - half(k)) for k in range(steps + 1)] + [(long * (f0 + (f1 - f0) * k / steps), a0 + half(k)) for k in range(steps - 1, 0, -1)]
    rb_print(K, 'rb_al_streak', [(s, t * 0.01) for s, t in ring], lambda s, t: on(s, t * 100, R + 0.0016), cream, label, max_edge=0.03)
    # Its sawn top: two pale wedges, as light falls on turned metal, and a bright rim.
    flat = lambda x, y: on(long + 0.0012, math.degrees(math.atan2(x, y)), math.hypot(x, y)); rim = R - q
    for k, mid in enumerate((-55.0, 125.0)):
        fan = [mid - 20 + 40 * a / 16 for a in range(17)]
        rb_print(K, 'rb_al_wedge_%d' % k, [(0.0, 0.0)] + [(rim * math.sin(math.radians(a)), rim * math.cos(math.radians(a))) for a in fan], flat, rb_blend(metal, 2, RB_PALE_RGB, None, 0.80), label, max_edge=0.05)
    edge = [(R - q + (q + 0.0016) * math.cos(a), long - q + (q + 0.0016) * math.sin(a)) for a in turn] + [(R - q - 0.010, long + 0.0016)]; vs = [tuple(on(z, 360 * k / n, rr)) for rr, z in edge for k in range(n)]
    ob = noink(mesh(K, 'rb_al_rim', vs, [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(edge) - 1) for k in range(n)], cream, False))
    pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
    return host


def rb_aluminium_stack(K, metal, P=RB_ALUMINIUM):
    L = {'lower_1': 1, 'lower_2': 2, 'lower_3': 3, 'upper_1': 4, 'upper_2': 5, 'upper_3': 6, 'billet': 7}; hosts = []; up = []
    for k in range(3):
        I = P['lower']; host = rb_ingot(K, 'rb_al_lower_%d' % k, ((k - 1) * P['lower_apart'], 0.0, 0.0), metal, k + 1, I, rb_slab_shine(I, near=0.07, right=0.04, left=0.05, end_left=0.05, end_right=0.035), P['dots_lower'], side_light=0.30, end_accents=(P['glint'],))
        hosts.append(host.name)
    for k in range(3):
        I = P['upper']; host = rb_ingot(K, 'rb_al_upper_%d' % k, (0.0, (k - 1) * P['upper_apart'], P['lower']['high']), metal, k + 4, I, rb_slab_shine(I, near=0.05, right=0.05, left=0.05, end_left=0.05, end_right=0.035), P['dots_upper'], side_light=0.30, accents=P['bands'])
        hosts.append(host.name); up.append(host)
    # The gaps between the lower three are dark, set in from their near ends.
    I = P['lower']; h = I['high']; y0, y1 = -I['foot'][1] / 2 + P['gap_behind'], I['top'][1] / 2; bottom, top = (P['lower_apart'] - w for w in (I['foot'][0], I['top'][0]))
    for k in (-1, 1):
        x = k * P['lower_apart'] / 2; fill = rb_prism(K, 'rb_al_gap_%d' % (k + 1), [(x - bottom / 2 - 0.01, 0.001), (x + bottom / 2 + 0.01, 0.001), (x + top / 2 + 0.004, h - 0.002), (x - top / 2 - 0.004, h - 0.002)], lambda u, v, t: (u, t, v), y0, y1, rb_flat('bore'), 8)
        pw_clean_water(fill); hosts.append(fill.name)
    hosts.append(rb_billet(K, metal, P['billet'], P, L['billet'], up).name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ one long bar, for Silver and Gold
# The camera and the bar were worked back from the corners of the 2D Silver draft (within 0.9% of its
# width). Gold's draft has the same shape. Its foot is 1 wide. Bands of light cross its top and carry
# on down its side from the same points on the edge between them.
RB_BAR = {
    'size': {'foot': (1.0, 2.70), 'top': (0.72, 2.22), 'high': 0.633, 'round': 0.055, 'cap': 0.018, 'shade_wins': 0.20},
    'bands': ((0.30, 0.52), (0.57, 0.62)), 'core': (0.37, 0.45),       # from and to along that edge; the core is the brightest part of the first
    'lean': (0.34, -0.12),                      # how far each band moves along the bar across the top, and down the side
    'over_edge': -0.012,                        # how far it moves over the rounded edge between them, so that it looks straight there
    'end_bands': (((0.46, 0.085), (0.74, 0.085), (0.40, 0.955), (0.12, 0.955)), ((0.81, 0.085), (0.87, 0.085), (0.53, 0.955), (0.47, 0.955))),
    'dots': {'end': ((0.62, 0.994), (0.994, 0.42), (0.994, 0.994)), 'side': ((0.46, 0.994), (0.994, 0.22), (0.994, 0.994))},
}


def rb_metal_bar(K, metal, glow, P=RB_BAR, bands=None):
    """`glow` = the colour of its highlights and its brightest band. The other bands go part of the
    way to it, or to `bands` = (the colour for its top and near end, the colour for its side)."""
    warm, side_warm = bands or (glow, glow)
    I = P['size']; up, down = P['lean']
    on_top = lambda a, b: ((0.965, a + 0.035 * up), (0.965, b + 0.035 * up), (0.03, b + 0.97 * up), (0.03, a + 0.97 * up))
    over = P['over_edge']; foot = over + 0.915 * down
    on_side = lambda a, b: ((a, 0.004), (b, 0.004), (b + over, 0.07), (b + foot, 0.985), (a + foot, 0.985), (a + over, 0.07))
    bright, soft, low, high = rb_blend(metal, 2, warm, None, 0.62), rb_blend(metal, 1, warm, None, 0.55), rb_blend(metal, 0, side_warm, None, 0.34), rb_blend(metal, 0, side_warm, None, 0.72)
    light = pw_flat('rb_bar_glow_%d_%d_%d' % glow, rb_lin(glow))
    extra = [('top', 0, on_top(*b), bright) for b in P['bands']] + [('side', 0, on_side(*b), low) for b in P['bands']] + [('end', 0, b, soft) for b in P['end_bands']]
    extra += [('top', 1, on_top(*P['core']), light), ('side', 1, on_side(*P['core']), high)]
    host = rb_ingot(K, 'rb_bar', (0.0, 0.0, 0.0), metal, 1, I, rb_slab_shine(I, near=0.062, right=0.060, left=0.026, end_left=0.040, end_right=0.052), P['dots'], side_light=0.0, extra=extra, edge=light)
    return {'hosts': [host.name], 'labels': {'bar': 1}, 'P': P}


# ------------------------------------------------------------------ Zinc's slabs
# Two slabs of the same height. The lower one is wider and longer, so that its top shows in front and
# the whole of the upper one rests on it. Proportions from the 2D icon, with the lower slab 1 wide. Its drawing fits no real
# camera well: its near edges are nearly level but its sides climb steeply.
RB_ZINC = {
    'lower': {'foot': (1.0, 1.86), 'top': (0.886, 1.77), 'high': 0.205, 'round': 0.030, 'notch': (-0.045, 0.118, 0.055), 'notch_rim': 0.014},
    'upper': {'foot': (0.65, 1.49), 'top': (0.536, 1.40), 'high': 0.205, 'round': 0.030, 'notch': (-0.030, 0.092, 0.055), 'notch_rim': 0.014},
    'at': (0.0, 0.105),                         # how far right and back the upper slab's middle is: all of its foot rests on the lower one's flat top (owner)
    'dots': {'end': ((0.625, 0.994), (0.93, 0.02), (0.994, 0.10), (0.994, 0.994)), 'side': ((0.01, 0.994), (0.985, 0.01), (0.994, 0.994)), 'gain': 3.2},      # clear of the notches: a mark over one would wrap into it
}


def rb_slab_shine(P, near=0.046, right=0.022, left=0.036, end_left=0.038, end_right=0.018, curve=0.030):
    """Cream along a slab's edges, as shares of each face, from widths in its own units. `curve` =
    the radius of the inner corners."""
    (fw, fl), (tw, tl), h = P['foot'], P['top'], P['high']; slope = math.hypot(h, (fl - tl) / 2)
    turn = lambda cx, cy, a0, a1: [(cx + curve * math.cos(math.radians(a0 + (a1 - a0) * k / 8)), cy + curve * math.sin(math.radians(a0 + (a1 - a0) * k / 8))) for k in range(9)]
    far = tl * 0.985; x0, x1 = left, tw - right; deep = 2 * curve      # on the top the near corners are stretched, because they are seen at a low angle
    top = [(0.004 * tw, far), (0.004 * tw, -0.004), (tw * 1.006, -0.004), (tw * 1.004, far), (x1, far)]
    top += [(x, near + (y - near) * deep / curve) for x, y in turn(x1 - curve, near + curve, 0, -90)] + [(x, near + (y - near) * deep / curve) for x, y in turn(x0 + curve, near + curve, -90, -180)] + [(x0, far)]
    e0 = [(0.004 * tw, 0.0), (end_left + curve, 0.0)] + turn(end_left + curve, curve, -90, -180) + [(end_left * 0.8, slope * 0.95), (0.004 * tw, slope * 0.95)]
    e1 = [(tw * 1.004, -0.006 * slope), (tw - end_right - curve, -0.006 * slope)] + turn(tw - end_right - curve, curve, -90, 0) + [(tw - end_right * 0.5, slope * 0.97), (tw * 1.003, slope * 0.97)]
    return {'top_edges': tuple((x / tw, y / tl) for x, y in top), 'end_left': tuple((x / tw, y / slope) for x, y in e0), 'end_right': tuple((x / tw, y / slope) for x, y in e1)}


def rb_streak(a, b, width, n=16):
    """A slim shape from a to b that tapers to a point at both ends. `width` = (across, along) at its middle."""
    side = lambda sign: [(a[0] + (b[0] - a[0]) * k / n + sign * width[0] / 2 * math.sin(math.pi * k / n) ** 0.5, a[1] + (b[1] - a[1]) * k / n + sign * width[1] / 2 * math.sin(math.pi * k / n) ** 0.5) for k in range(n + 1)]
    return tuple(side(1) + side(-1)[-2:0:-1])


# What goes on the tops, as (share across, share along): two slanted bands of light on the upper slab
# (owner). On the lower one only the near and the right-hand strips show, so its highlights run along them.
RB_ZINC_BANDS = (((0.48, 0.032), (0.74, 0.032), (0.334, 0.955), (0.074, 0.955)), ((0.81, 0.032), (0.89, 0.032), (0.484, 0.955), (0.404, 0.955)))
RB_ZINC_LOWER_SHINE = {'top_strip_near': rb_streak((0.10, 0.083), (0.66, 0.083), (0.0, 0.034)), 'top_strip_right': rb_streak((0.920, 0.17), (0.920, 0.62), (0.026, 0.0))}


def rb_notch_floor(K, name, at, metal, label, P):
    """A thin dark floor in a notch, as far forward as the rounded foot looks from here. Without it,
    the outline steps up to the notch's back wall and down again."""
    x, r, deep = P['notch']; y0 = -P['foot'][1] / 2; ox, oy, oz = at
    ob = rb_prism(K, name, [(x - r, y0 + P['round'] * 0.85), (x + r, y0 + P['round'] * 0.85), (x + r, y0 + deep + 0.004), (x - r, y0 + deep + 0.004)], lambda u, v, t: (ox + u, oy + v, oz + t), 0.0004, 0.0020, rb_blend(metal, 0, RB_INK_RGB, None, 0.40), label)
    return pw_clean_water(ob)


def rb_zinc_slabs(K, metal, P=RB_ZINC):
    L = {'lower': 1, 'upper': 2}; hosts = []
    for name, at in (('lower', (0.0, 0.0, 0.0)), ('upper', (*P['at'], P['lower']['high']))):
        shine = rb_slab_shine(P[name]); upper = name == 'upper'
        if not upper:
            shine.update(RB_ZINC_LOWER_SHINE)
        hosts.append(rb_ingot(K, 'rb_zinc_' + name, at, metal, L[name], P[name], shine, P['dots'], side_light=0.0, accents=RB_ZINC_BANDS if upper else ()).name)
        hosts.append(rb_notch_floor(K, 'rb_zinc_floor_' + name, at, metal, L[name], P[name]).name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Titanium's ingots
# Three narrow ingots side by side, with square notches for lifting them. All of it, and the camera,
# was worked back from the 2D icon's corners (within 1% of its width). The foot is 1 wide.
RB_TITANIUM = {
    'levels': ((1.0, 2.51, 0.0), (0.521, 2.16, 0.479), (0.396, 1.957, 0.599)),      # foot, shoulder, top: (width, length, height)
    'round': 0.030, 'spread': 1.015,
    # notches: (half width at the foot, half width at its roof), height; how deep the near one goes; where the two across the ingot are
    'notch': ((0.215, 0.175), 0.125), 'near_deep': 0.36, 'across': ((-0.56, 0.56), (0.260, 0.215)),
    'rim': {'end': (0.022, 0.028, 0.036), 'side': (0.036, 0.028, 0.022)},      # widths of its first side, roof and last side: wider where the outline covers part of it
    'lip_cream': ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.13, 1.0), (0.32, 0.76), (0.60, 0.36), (0.19, 0.28), (0.08, 1.0), (0.0, 1.0)),
    # its dots' outline on each face, and where they start: (two points on a line, the corner they grow toward)
    'dots': {'end': ((0.40, 0.994), (0.97, 0.03), (0.994, 0.994)), 'side': ((0.006, 0.60), (0.70, 0.01), (0.994, 0.01), (0.994, 0.994), (0.006, 0.994))},
    'dots_from': {'end': ((0.40, 0.994), (0.97, 0.03), (0.994, 0.994)), 'side': ((0.0, 0.62), (0.72, 0.0), (0.994, 0.994))},
    # The sheen, on the front ingot only. Points are (along from the top's near end, up onto the top
    # or, if negative, down the side). The first part curves round on the side; the second crosses the edge.
    'sheen_side': (((0.02, -0.655), (0.06, -0.56), (0.07, -0.49), (0.05, -0.43), (0.00, -0.38), (-0.08, -0.34), (-0.150, -0.305)),
                   ((0.95, -0.66), (1.00, -0.50), (1.00, -0.33), (0.92, -0.19), (0.72, -0.10), (0.40, -0.05), (-0.015, -0.035))),
    'sheen_side_colours': ((0.00, (140, 138, 108)), (0.25, (184, 162, 92)), (0.50, (208, 142, 80)), (0.72, (178, 102, 112)), (0.90, (118, 84, 148)), (1.00, (96, 92, 150))),
    'sheen_over': (((0.88, -0.66), (0.93, -0.50), (0.93, -0.33), (0.85, -0.19), (0.76, -0.09), (0.70, 0.0), (0.66, 0.10), (0.63, 0.25), (0.61, 0.42)),
                   ((1.75, -0.66), (1.77, -0.50), (1.80, -0.33), (1.84, -0.19), (1.87, -0.09), (1.89, 0.0), (1.89, 0.10), (1.88, 0.25), (1.86, 0.42))),
    'sheen_over_colours': ((0.00, (196, 180, 124)), (0.16, (150, 172, 140)), (0.34, (92, 150, 178)), (0.50, (72, 104, 168)), (0.68, (102, 82, 148)), (0.84, (148, 92, 120)), (1.00, (120, 116, 124))),
    'sheen_bands': (13, 19), 'sheen_strength': 0.40,
}


def rb_titanium_ingot(K, name, at, metal, label, sheen=False, P=RB_TITANIUM):
    (fw, fl, _), (sw, sl, sh), (tw, tl, th) = P['levels']; o = Vector(at); ramp = RB_PALETTE[metal]['ramp']; cream = rb_flat('cream_print')
    host, c, flat = rb_cast_solid(K, name, o, P['levels'], P['round'], rb_tone(metal, 1)); host['part_label'] = label; noink(host)
    (n0, n1), nh = P['notch']; a0, a1 = P['across'][1]; under = -0.05      # every notch starts below the foot, so that it cuts right through it
    flare = lambda w0, w1: [(-w0 - (w0 - w1) / nh * -under, under), (w0 + (w0 - w1) / nh * -under, under), (w1, nh), (-w1, nh)]
    rb_cut_shape(host, flare(n0, n1), lambda a, b, t: (o.x + a, t, o.z + b), o.y - fl / 2 - 0.2, o.y - fl / 2 + P['near_deep'])
    for y in P['across'][0]:
        rb_cut_shape(host, flare(a0, a1), lambda a, b, t: (t, o.y + y + a, o.z + b), o.x - fw / 2 - 0.2, o.x + fw / 2 + 0.2)
    part = lambda t: tuple(x + (y - x) * t for x, y in zip(ramp[0], ramp[1]))      # from the shade to the middle tone
    lip_rgb, side_rgb = part(0.58), part(0.22); lip, side = (pw_flat('rb_ti_%d_%d_%d' % tuple(round(v) for v in q), rb_lin(q)) for q in (lip_rgb, side_rgb))
    deep = rb_blend(metal, 0, RB_INK_RGB, None, 0.50)
    # flat: foot, top, then near, right, far and left for the lower step and for the lip
    tones = [0, 2, 1, 3, 0, 1, 1, 4, 0, 1]
    verts = host.data.vertices

    def pick(f):                                                # a notch's wall, or the nearest flat face of the same step
        if f.normal.z < 0.05 and max(verts[v].co.z for v in f.vertices) - o.z > 0.05:
            return 5
        step = (0, 2, 3, 4, 5) if f.center.z - o.z < sh else (1, 6, 7, 8, 9)
        return tones[max(step, key=lambda k: flat[k].dot(f.normal))]
    rb_by_face(host, tuple(rb_tone(metal, k) for k in range(3)) + (side, lip, deep), pick)
    faces = {'top': (c[8], c[9], c[10], c[11]), 'lip': (c[8], c[9], c[5], c[4]), 'end': (c[4], c[5], c[1], c[0]), 'side': (c[5], c[6], c[2], c[1])}
    mark = rb_drape(host)


    def in_notch(face, a, z):                                   # a = along the face from its middle
        edge = lambda w0, w1: w0 + (w1 - w0) * z / nh
        return z < nh and (abs(a) < edge(n0, n1) if face == 'end' else any(abs(a - y) < edge(a0, a1) for y in P['across'][0]))

    def put(name_, outline, face, lift, mat, value=None, rim=False):
        pts, wrap = mark(outline, faces[face], lift); seen = []

        def note(x, y):
            seen.append((x, y)); return wrap(x, y)
        ob = rb_print(K, name_, pts, note, mat, label, max_edge=0.014)
        if face in ('end', 'side') and not rim:                 # leave out what falls inside a notch, or it wraps onto the notch's walls
            first = (faces[face][0] - o)[0 if face == 'end' else 1]; run = c[1] - c[5]; slant = math.hypot(sh, run.y if face == 'end' else run.x)
            bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); gone = []
            for f in bm.faces:
                x, y = (sum(seen[v.index][k] for v in f.verts) / len(f.verts) for k in (0, 1))
                if in_notch(face, first + x, sh * (1 - y / slant)):
                    gone.append(f)
            bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(ob.data); bm.free()
        return rb_shaded(ob, value) if value else ob
    dots = {f: rb_past_line(rb_quad(*faces[f]), P['dots_from'][f], gain=2.2, start=0.83, drop=0.40) for f in ('end', 'side')}
    put(name + '_end_dots', P['dots']['end'], 'end', 0.0006, rb_tone(metal, 1), dots['end'])
    put(name + '_side_dots', P['dots']['side'], 'side', 0.0006, side, dots['side'])
    if sheen:
        lip_long, low_long = (c[5] - c[9]).xz.length, (c[1] - c[5]).xz.length; y0 = o.y - tl / 2

        def on_top(u, t, lift=0.0011):
            return mark.onto(Vector((o.x + tw / 2 - t, y0 + u, o.z + th)), lift)

        def down(u, t, lift):
            q = t / lip_long
            if q <= 1:
                return mark.onto(Vector((o.x + (tw + (sw - tw) * q) / 2, y0 + u, o.z + th + (sh - th) * q)), lift)
            q = min(1.0, (t - lip_long) / low_long); return mark.onto(Vector((o.x + (sw + (fw - sw) * q) / 2, y0 + u, o.z + sh * (1 - q))), lift)
        low = lambda u, t, lift: down(u, max(t, lip_long + 1e-4), lift); floor = lip_long + low_long - 0.030; b0, b1 = P['sheen_bands']
        on_side = lambda lift: [(lambda u, t: down(u, t, lift), -1, lip_long, (-0.10, tl + 0.02), lip_rgb, None), (lambda u, t: low(u, t, lift), -1, floor, (-0.20, tl + 0.10), side_rgb, dots['side'])]
        clear = lambda first: (lambda f, u, t: f != first + 1 or not in_notch('side', u - tl / 2, sh * (1 - (t - lip_long) / low_long)))
        look = dict(strength_=P['sheen_strength'], fade_out=True)
        rb_wavy_sheen(K, name + '_sheen_side', on_side(0.0008), [(0.0, P['sheen_side'][0]), (1.0, P['sheen_side'][1])], P['sheen_side_colours'], b0, label, keep=clear(0), **look)
        rb_wavy_sheen(K, name + '_sheen_over', [(on_top, 1, tw - 0.004, (0.02, tl - 0.02), ramp[2], None)] + on_side(0.0011), [(0.0, P['sheen_over'][0]), (1.0, P['sheen_over'][1])], P['sheen_over_colours'], b1, label, keep=clear(1), **look)
    shine = rb_slab_shine({'foot': (fw, fl), 'top': (tw, tl), 'high': th}, near=0.050, right=0.022, left=0.066, curve=0.016)
    put(name + '_shine_top', shine['top_edges'], 'top', 0.0016, cream); put(name + '_shine_lip', P['lip_cream'], 'lip', 0.0014, cream)
    put(name + '_shine_left', ((0.004, -0.01), (0.150, 0.0), (0.085, 0.97), (0.004, 0.97)), 'end', 0.0012, cream)
    # A cream rim round each notch, on the face it opens through.
    def rim(name_, face, middle, w0, w1, length0, length1):
        left, roof, right = P['rim'][face]; share = lambda a, z: ((a / (length1 + (length0 - length1) * (1 - z / sh)) + 0.5), 1 - z / sh); z0 = 0.012
        inner = [(middle - w0, z0), (middle - w1, nh), (middle + w1, nh), (middle + w0, z0)]; outer = [(middle - w0 - left, z0), (middle - w1 - left, nh + roof), (middle + w1 + right, nh + roof), (middle + w0 + right, z0)]
        put(name_, [share(*q) for q in inner + outer[::-1]], face, 0.0016, cream, rim=True)
    rim(name + '_rim_end', 'end', 0.0, n0, n1, fw, sw)
    if sheen:                                                   # the other ingots' sides are hidden this low down
        for k, y in enumerate(P['across'][0]):
            rim('%s_rim_side_%d' % (name, k), 'side', y, a0, a1, fl, sl)
    return host


def rb_titanium_ingots(K, metal, P=RB_TITANIUM):
    L = {'left': 1, 'middle': 2, 'front': 3}; hosts = []
    for k, name in enumerate(L):
        hosts.append(rb_titanium_ingot(K, 'rb_ti_' + name, ((k - 2) * P['spread'], 0.0, 0.0), metal, L[name], sheen=name == 'front').name)
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Lead's slab, plate and pipe bend
# A straight slab, a thin uneven plate beside it (owner) and the 2D icon's pipe bend, which stands on
# its side leg. The slab's near corner is at (0, 0), and its long side looks along +X. Lead is dull,
# so its highlights are pale grey-lavender, not cream.
RB_LEAD = {
    'slab': (0.62, 2.50, 0.50), 'round': 0.045,         # width, length, height
    'plate': {
        'at': (0.84, 1.14), 'turn': -2.5, 'half': (0.70, 1.28), 'thick': 0.125, 'round': 0.030, 'corner': 26.0,      # `turn` = degrees round from the slab
        # Its unevenness. u runs toward us and v to the right, each from -1 at one edge to 1 at the other.
        # bends = (slope, u, v of a point on the crease, the way it rises in degrees from +Y toward +X, how soft the crease is)
        # waves = (height, u, v of a point on its top, the way across it in the same degrees, half width, how much higher it is at u = 1 than at 0)
        # dents = (depth, u, v, radius, width of its sloping wall)
        'bends': ((0.50, 0.0, 0.56, 12.0, 0.035),),
        'waves': ((0.070, 0.0, -0.10, 18.0, 0.20, 0.45),),
        'dents': ((0.012, -0.10, -0.60, 0.200, 0.085), (0.010, 0.56, -0.62, 0.120, 0.058), (0.012, 0.28, 0.33, 0.180, 0.080)),
        'edge': 0.022,                          # how far its edges wander
        'steps': (-0.16, -0.060, 0.070),        # its tones change where its top is this much less or more lit than a level one
    },
    # which way its near mouth faces (degrees from -Y toward +X), where that mouth is, outer and inner
    # radius, the level leg's length, the bend's radius, and the length of the upright leg
    'pipe': {'turn': 9.2, 'at': (2.43, 0.24), 'r': (0.340, 0.286), 'leg': 0.770, 'bend': 0.408, 'riser': 0.060},
    'edge': (192, 189, 196), 'edge_dim': (146, 143, 159), 'rim': (134, 131, 148),
    'strip': 0.050, 'curve': 0.030,             # how wide the slab's highlights are, and their inner corners' radius
    'bands': (((0.965, 0.20), (0.965, 0.36), (0.06, 0.75), (0.06, 0.59)), ((0.965, 0.41), (0.965, 0.46), (0.06, 0.85), (0.06, 0.80))),      # faint, and leaning as Zinc's do
    'dots': ((0.03, 0.994), (0.97, 0.03), (0.994, 0.994)),
    'tones': (30.0, 88.0),                     # the pipe's lit, middle and shaded strips change here, in degrees round from the inside of the bend
    'streak': (49.0, 17.0, (0.06, 0.97)),       # the pipe's highlight: degrees round from the inside of the bend toward us, its width, and from and to along the pipe
}


def rb_stepped(name, attribute, steps, colours):
    """Flat colours that change where a point attribute (0 to 1) passes each of `steps`. The edges
    between them are found for each pixel, so they stay smooth on a curved surface."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attribute
    ramp = nt.nodes.new('ShaderNodeValToRGB').color_ramp; node = nt.nodes[-1]; ramp.interpolation = 'CONSTANT'
    while len(ramp.elements) < len(colours):
        ramp.elements.new(1.0)
    for e, at, rgb in zip(ramp.elements, (0.0, *steps), colours):
        e.position = at; e.color = (*rb_lin(rgb), 1.0)
    em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs['Fac'], node.inputs['Fac']); nt.links.new(node.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def rb_plate_shape(W):
    """The uneven plate: outline(angle) -> (x, y) of its edge, rise(x, y) -> how far its underside is off
    the ground, which its lowest points touch, and the same without its dents, not set on the ground."""
    (ax, ay), (hx, hy), q = W['at'], W['half'], W['corner']

    def outline(t):
        c, s = math.cos(t), math.sin(t); r = (abs(c / hx) ** q + abs(s / hy) ** q) ** (-1 / q); x, y = r * c, r * s
        wander = W['edge'] * (0.6 * math.sin(3.7 * y / hy + 0.7) + 0.4 * math.sin(8.3 * y / hy + 2.0)); along = W['edge'] * 0.9 * math.sin(4.4 * x / hx + 0.5)
        return x + wander * (x / hx), y + along * (y / hy)

    def bare(x, y, dented=True):
        z = 0.0; off = lambda fu, fv, deg: (y - fv * hy) * math.cos(math.radians(deg)) + (x - fu * hx) * math.sin(math.radians(deg))
        for slope, fu, fv, deg, soft in W['bends']:
            k = off(fu, fv, deg) / soft; z += slope * soft * (k if k > 30 else math.log1p(math.exp(k)))
        for high, fu, fv, deg, half, grows in W['waves']:
            z += high * (1 + grows * x / hx) * math.exp(-(off(fu, fv, deg) / half) ** 2)
        for deep, du, dv, radius, wall in W['dents'] if dented else ():
            k = max(0.0, min(1.0, (radius - math.hypot(x - du * hx, y - dv * hy)) / wall)); z -= deep * k * k * (3 - 2 * k)
        return z
    low = min(bare(hx * (a / 40 - 1), hy * (b / 80 - 1)) for a in range(81) for b in range(161))
    return outline, lambda x, y: max(0.0, bare(x, y) - low), lambda x, y: bare(x, y, False)


def rb_lead_plate(K, metal, W, P, label, side_m, edge):
    """The thin uneven plate: rings from the middle of its top out over its rounded edge to the middle of its underside."""
    outline, rise, smooth = rb_plate_shape(W); (ax, ay), (hx, hy) = W['at'], W['half']; n, rings, r, t = 720, 150, W['round'], W['thick']
    rim = [Vector((*outline(2 * math.pi * k / n), 0.0)) for k in range(n)]
    out = [Vector((0, 0, 1)).cross(rim[k - 1] - rim[(k + 1) % n]).normalized() for k in range(n)]; out = [o if o.dot(p) > 0 else -o for o, p in zip(out, rim)]
    inner = [p - o * r for p, o in zip(rim, out)]; turn = [math.pi / 2 * k / 8 for k in range(9)]
    loops = [[(q.x * k / rings, q.y * k / rings, t) for q in inner] for k in range(1, rings)]
    loops += [[(*(q + o * r * math.sin(a)).xy, t - r + r * math.cos(a)) for q, o in zip(inner, out)] for a in turn]; wall = len(loops)
    loops += [[(*(q + o * r * math.cos(a)).xy, r - r * math.sin(a)) for q, o in zip(inner, out)] for a in turn]; under = len(loops)
    loops += [[(q.x * k / 12, q.y * k / 12, 0.0) for q in inner] for k in range(11, 0, -1)]
    ct, st = math.cos(math.radians(W['turn'])), math.sin(math.radians(W['turn'])); put = lambda x, y, z: (ax + x * ct - y * st, ay + x * st + y * ct, rise(x, y) + z)
    vs = [put(*q) for loop in loops for q in loop] + [put(0.0, 0.0, t), put(0.0, 0.0, 0.0)]; m = len(loops); top = m * n
    fs = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(m - 1) for k in range(n)]
    fs += [(top, (k + 1) % n, k) for k in range(n)] + [(top + 1, (m - 1) * n + k, (m - 1) * n + (k + 1) % n) for k in range(n)]
    host = mesh(K, 'rb_pb_plate', vs, fs, rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(host.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(host.data); bm.free()
    host['part_label'] = label; noink(host)
    # How lit each point of its top is, compared with a level top. The dents have their own marks.
    light = Vector(SUN_DIR).normalized(); d = 0.004

    def lit(x, y):
        a, b = -(smooth(x + d, y) - smooth(x - d, y)) / 2 / d, -(smooth(x, y + d) - smooth(x, y - d)) / 2 / d
        return Vector((a * ct - b * st, a * st + b * ct, 1.0)).normalized().dot(light) - light.z
    value = host.data.attributes.new('rb_lit', 'FLOAT', 'POINT')
    for v in host.data.vertices:
        x, y = v.co.x - ax, v.co.y - ay; value.data[v.index].value = max(0.0, min(1.0, 0.5 + lit(x * ct + y * st, y * ct - x * st)))
    ramp = RB_PALETTE[metal]['ramp']; mix = lambda a, b, f: tuple(x + (y - x) * f for x, y in zip(a, b))
    tones = rb_stepped('rb_pb_plate_top', 'rb_lit', [0.5 + q for q in W['steps']], (mix(ramp[0], ramp[1], 0.35), ramp[1], ramp[2], mix(ramp[2], P['rim'], 0.55)))
    rb_by_face(host, (tones, rb_tone(metal, 1), side_m, rb_tone(metal, 0)), lambda f: 0 if f.normal.z > 0.72 else 3 if f.normal.z < -0.5 else 2 if f.normal.x > abs(f.normal.y) else 1)
    # Each dent is dark at its upper left and lit at its lower right, as we see it. The other way round, it looks like a bump.
    mark = rb_drape(host); away = Vector((-RB_VIEW['back'].x, -RB_VIEW['back'].y, 0.0)).normalized(); dark = away * 0.75 - RB_VIEW['right'] * 0.66; toward = math.atan2(-dark.x * st + dark.y * ct, dark.x * ct + dark.y * st)
    for k, (_, du, dv, radius, wall) in enumerate(W['dents']):
        for side, a0, span, wide, rgb in (('dark', toward, 78, 1.0, mix(ramp[0], ramp[1], 0.20)), ('lit', toward + math.pi, 62, 0.8, mix(ramp[2], P['rim'], 0.85))):
            arc = [(a0 + math.radians(span) * (2 * q / 40 - 1), wall * wide * math.sin(math.pi * q / 40) ** 0.8) for q in range(41)]; cx, cy = du * hx, dv * hy
            ring = [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a, _ in arc] + [(cx + (radius - w) * math.cos(a), cy + (radius - w) * math.sin(a)) for a, w in arc[-2:0:-1]]
            rb_print(K, 'rb_pb_dent_%d_%s' % (k, side), ring, lambda x, y: mark.onto(Vector(put(x, y, t)), 0.0012), pw_flat('rb_pb_%d_%d_%d' % tuple(round(v) for v in rgb), rb_lin(rgb)), label, max_edge=0.02)
    # A pale line along its two near edges, which follows their waves.
    cum = lambda k, off: (inner[k % n].x - out[k % n].x * off, inner[k % n].y - out[k % n].y * off)
    near = [k for k in range(n) if (out[k].x > 0.35 and rim[k].y > -10) or out[k].y < -0.35]
    k0 = next(k for k in near if (k - 1) % n not in near); run = [k0 + a for a in range(len(near))]
    thick = lambda a: 0.040 * min(1.0, 0.15 + a / 60, 0.15 + (len(run) - 1 - a) / 60); vs, fs = [], []
    for a, k in enumerate(run):
        for q in range(4):
            x, y = cum(k, -0.026 + (thick(a) + 0.012) * q / 3); vs.append(tuple(mark.onto(Vector(put(x, y, t)), 0.0014)))
    for a in range(len(run) - 1):
        fs += [(4 * a + q, 4 * a + q + 1, 4 * a + q + 5, 4 * a + q + 4) for q in range(3)]
    line = noink(mesh(K, 'rb_pb_plate_edge', vs, fs, edge, False)); pw_clean_water(line); line['part_label'] = label; line.pass_index = 73
    return host


def rb_pipe_frame(W):
    """The pipe bend's middle line. Returns its length, at(s) -> (point, inward): inward is toward the
    inside of the bend, side = level and toward the camera, and where(point) -> (s, degrees round from inward)."""
    turn = math.radians(W['turn']); e1 = Vector((-math.sin(turn), math.cos(turn), 0.0)); up = Vector((0.0, 0.0, 1.0)); R, bend, leg = W['r'][0], W['bend'], W['leg']
    start = Vector((*W['at'], R)); side = Vector((e1.y, -e1.x, 0.0)); side = side if side.dot(RB_VIEW['back']) > 0 else -side; arc = bend * math.pi / 2; total = leg + arc + W['riser']
    middle = start + e1 * leg + up * bend

    def at(s):
        if s <= leg:
            return start + e1 * s, up
        if s <= leg + arc:
            t = (s - leg) / bend; return middle + e1 * (bend * math.sin(t)) - up * (bend * math.cos(t)), up * math.cos(t) - e1 * math.sin(t)
        return middle + e1 * bend + up * (s - leg - arc), -e1

    def where(q):
        u, z = (q - middle).dot(e1), (q - middle).z
        s = leg + u if u <= 0 else leg + arc + z if z >= 0 else leg + bend * math.atan2(u, -z)
        s = min(max(s, 0.0), total); c, inward = at(s); off = q - c
        return s, math.degrees(math.atan2(off.dot(side), off.dot(inward)))
    return total, at, side, where


def rb_lead_pieces(K, metal, P=RB_LEAD):
    L = {'slab': 1, 'plate': 2, 'pipe': 3}; hosts = []; wide, long, high = P['slab']; plain = lambda rgb: pw_flat('rb_pb_%d_%d_%d' % rgb, rb_lin(rgb)); edge, dim, rim = (plain(P[k]) for k in ('edge', 'edge_dim', 'rim'))
    ramp01 = lambda v: max(0.0, min(1.0, v)); side_m = rb_blend(metal, 0, metal, 1, 0.72); deep = rb_blend(metal, 0, RB_INK_RGB, None, 0.75)

    # The straight slab.
    host, c, flat = rb_cast_solid(K, 'rb_pb_slab', Vector((-wide / 2, long / 2, 0.0)), ((wide, long, 0.0), (wide, long, high)), P['round'], rb_tone(metal, 1))
    host['part_label'] = L['slab']; noink(host); hosts.append(host.name)
    tones = [2 if n.z > 0.9 else 3 if n.x > 0.5 else 1 for n in flat]
    rb_by_face(host, tuple(rb_tone(metal, i) for i in range(3)) + (side_m,), lambda f: tones[max(range(len(flat)), key=lambda k: flat[k].dot(f.normal))])
    faces = {'top': (c[4], c[5], c[6], c[7]), 'end': (c[4], c[5], c[1], c[0]), 'side': (c[5], c[6], c[2], c[1])}; mark = rb_drape(host)

    def put(name, outline, face, lift, mat, value=None):
        pts, wrap = mark(outline, faces[face], lift); ob = rb_print(K, name, pts, wrap, mat, L['slab'], max_edge=0.016)
        return rb_shaded(ob, value) if value else ob
    for k, band in enumerate(P['bands']):
        put('rb_pb_band_%d' % k, band, 'top', 0.0006, rb_blend(metal, 2, P['rim'], None, 0.50))
    put('rb_pb_dots', P['dots'], 'side', 0.0006, side_m, rb_past_line(rb_quad(*faces['side']), P['dots'], gain=3.6, start=0.83, drop=0.40))
    w, r, over = P['strip'], P['curve'], 0.004
    turn = lambda cx, cy, a0, a1: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / 8)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / 8))) for k in range(9)]
    top = [(0.02, -over), (wide - 0.035, -over), (wide - 0.010, 0.010), (wide + over, 0.035), (wide + over, long - 0.03), (wide - w, long - 0.03)] + turn(wide - w - r, w + r, 0, -90) + [(0.02, w)]
    put('rb_pb_edge_top', [(x / wide, y / long) for x, y in top], 'top', 0.0014, edge)
    down = [(wide - 0.015, -over), (wide, 0.0), (wide + over, 0.030), (wide + over, high - 0.02), (wide - w * 0.8, high - 0.02), (wide - w * 0.8, -over)]
    put('rb_pb_edge_near', [(x / wide, y / high) for x, y in down], 'end', 0.0012, dim)

    hosts.append(rb_lead_plate(K, metal, P['plate'], P, L['plate'], side_m, edge).name)

    # The pipe bend: one closed wall, its outside, its ends and its bore.
    W = P['pipe']; R, ri = W['r']; total, at, level, where = rb_pipe_frame(W); n = 128; rows = 90; stations = [total * k / rows for k in range(rows + 1)]

    def on(s, deg, rr):
        q, inward = at(s); t = math.radians(deg); return q + (inward * math.cos(t) + level * math.sin(t)) * rr
    loops = [(s, R) for s in stations] + [(s, ri) for s in stations[::-1]]; m = len(loops)
    vs = [tuple(on(s, 360 * k / n, rr)) for s, rr in loops for k in range(n)]
    pipe = mesh(K, 'rb_pb_pipe', vs, [(a * n + k, a * n + (k + 1) % n, ((a + 1) % m) * n + (k + 1) % n, ((a + 1) % m) * n + k) for a in range(m) for k in range(n)], rb_tone(metal, 1), False)
    bm = bmesh.new(); bm.from_mesh(pipe.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(pipe.data); bm.free()
    pipe['part_label'] = L['pipe']; noink(pipe); hosts.append(pipe.name)
    inside = rb_blend(metal, 0, RB_INK_RGB, None, 0.25); t0, t1 = P['tones']; catch = (RB_VIEW['back'] * 0.70 + RB_VIEW['up'] * 0.50 - RB_VIEW['right'] * 0.50).normalized()

    def pick(f):                                                # outside: strips that follow the bend. Inside: lighter where it catches the light
        a, k = f.index // n, f.index % n
        if a in (rows, m - 1):
            return 3
        deg = 360 * (k + 0.5) / n
        if a > rows:                                            # judged at the mouth it is nearer, so that the light's edge runs straight in from there
            _, inward = at(0.0 if 2 * rows - a < rows * 0.72 else total); t = math.radians(deg)
            return 5 if -(inward * math.cos(t) + level * math.sin(t)).dot(catch) > 0.45 else 4
        deg = abs((deg + 180) % 360 - 180)
        return 2 if deg < t0 else 1 if deg < t1 else 0
    rb_by_face(pipe, tuple(rb_tone(metal, q) for q in range(3)) + (rim, deep, inside), pick)
    # Its dots are on the outside of the bend, away from the light; none on its ends or in its bore.
    def lit(q):
        s, deg = where(q); c_, _ = at(s)
        return 1.0 if (q - c_).length < (R + ri) / 2 else 0.88 - 0.42 * ramp01((abs(deg) - 60.0) / 48.0)
    rb_shaded(pipe, lit)
    for poly in pipe.data.polygons:
        if poly.index // n >= rows:
            for li in poly.loop_indices:
                pipe.data.attributes['icon_stipple_clear'].data[li].value = 1.0
    a0, wide, (f0, f1) = P['streak']; steps = 60
    half = lambda k: wide / 2 * math.sin(math.pi * k / steps)
    ring = [(total * (f0 + (f1 - f0) * k / steps), a0 - half(k)) for k in range(steps + 1)] + [(total * (f0 + (f1 - f0) * k / steps), a0 + half(k)) for k in range(steps - 1, 0, -1)]
    rb_print(K, 'rb_pb_streak', [(s, t * 0.01) for s, t in ring], lambda s, t: on(s, t * 100, R + 0.0016), dim, L['pipe'], max_edge=0.03)
    # A bright line round each mouth, on the side the light catches.
    for name, s, (b0, b1) in (('near', 0.0, (-60, 125)), ('top', total, (-35, 165))):
        span = [b0 + (b1 - b0) * k / 48 for k in range(49)]; thin = lambda k: 0.024 * math.sin(math.pi * k / 48) ** 0.5
        q0, inward = at(s); out = (at(0.0)[0] - at(0.01)[0]).normalized() if name == 'near' else Vector((0.0, 0.0, 1.0))
        put_rim = lambda t, rr, out=out, s=s: on(s, t * 100, rr) + out * 0.0016
        rb_print(K, 'rb_pb_rim_' + name, [(t / 100, R - 0.0005) for t in span] + [(span[k] / 100, R - 0.0005 - thin(k)) for k in range(47, 0, -1)], put_rim, edge, L['pipe'], max_edge=0.06)
    return {'hosts': hosts, 'labels': L, 'P': P}
