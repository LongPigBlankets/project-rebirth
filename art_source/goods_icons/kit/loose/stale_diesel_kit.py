# Stale Diesel: the fresh Diesel jerry can (parts/jerrycan.py, in the liquids work), neglected. Owner, 5 December: "reuse the other
# worktree's fresh diesel can and adapt it with rust and spill". This file is dropped into the kit pipeline's goods/ folder, where render.py
# runs it after every part file, in the same namespace. It builds that very can with rb_jerrycan(), then:
# - takes its screw cap and its cream glints away, and stands a taller, open, thick-walled neck on the cut corner, dark inside;
# - paints it a faded, matt yellow in place of the glossy enamel;
# - knocks its lower right front corner in: one flat, angular dent;
# - rusts it the way Metal Scrap is rusted (owner, 5 December: "more rust and use the way it was applied on scrap metal"): a few large,
#   straight-edged patches set out on the can seen head on and run straight through it, so that each turns the corners from the front to the
#   narrow end, the top and the handle. Rust is the can's own surface in another paint, shaded and dotted as the yellow is, with no outline;
# - spills sludge from the neck: down the neck's front, across the cut corner and down the front in two drips. The sludge is a film lying on
#   the can's own surface (it follows the pressed X), with its own part label, so the exporter inks its outline;
# - stands it beside a small puddle of the same sludge, on the ground at its front left corner (owner: "Add a small puddle at the bottom left").
# Lengths are in the can's own width (W = 1), as in jerrycan.py: x across the front, y its depth (the front is at -y), z up.
RB_PALETTE['enamel_yellow_stale'] = {'ramp': ((168, 120, 24), (224, 170, 44), (242, 206, 112)), 'gloss': False}      # fresh Diesel is (206, 140, 8), (252, 188, 10), (255, 222, 120), glossy
RB_PALETTE['rust_metal'] = {'ramp': ((150, 58, 34), (184, 76, 40), (206, 92, 48)), 'gloss': False}                    # Metal Scrap's rust: its shade, middle and lit tones
RB_FLAT.update({'sludge': (51, 35, 24), 'sludge_light': (125, 93, 59), 'sludge_bore': (24, 16, 12)})                   # the Stale Diesel mockup's own colours

RB_STALE_JERRYCAN = {
    'neck': (0.085, 0.060, 0.115),                          # the open neck: its radius, its bore's radius and its height above the cut face
    'dent': (0.22, 0.15, 0.24),                             # the lower right front corner, knocked in: how far along the bottom, into the depth and up
    # rust, in (x, z) seen head on, each patch running straight through the can: round its foot, stepping up at both ends; and its top right
    # shoulder with the handle's nearer leg
    'rust': [[(-0.70, -0.10), (0.70, -0.10), (0.70, 0.36), (0.40, 0.36), (0.34, 0.25), (0.19, 0.25), (0.13, 0.14), (-0.08, 0.14), (-0.14, 0.22), (-0.30, 0.22), (-0.36, 0.31), (-0.70, 0.31)],
             [(0.70, 1.60), (0.70, 0.74), (0.43, 0.74), (0.37, 0.86), (0.37, 1.01), (0.23, 1.01), (0.17, 1.12), (0.17, 1.60)]],
    'puddle': (-0.41, -0.338, 0.21, 0.115, 0.020),          # on the ground at the front left corner, its back edge just under the can's rounded foot: its centre (x, y), half width, half depth and thickness
    # sludge down the front, in (x, z): its outline from the cut corner round, ('tip', x, z, radius) for a drip's rounded end; then its lighter planes
    'sludge_front': [(-0.466, 0.880), (-0.286, 1.060), (-0.215, 0.99), (-0.135, 0.89), (-0.105, 0.77), ('tip', -0.150, 0.675, 0.050), (-0.215, 0.76), (-0.245, 0.80), (-0.262, 0.74), (-0.265, 0.47),
                     ('tip', -0.325, 0.445, 0.060), (-0.392, 0.62), (-0.430, 0.74), (-0.462, 0.80)],
    'sludge_front_light': [[(-0.438, 0.86), (-0.395, 0.905), (-0.375, 0.78), (-0.368, 0.56), (-0.378, 0.50), (-0.402, 0.70)], [(-0.225, 0.935), (-0.19, 0.90), (-0.165, 0.80), (-0.195, 0.83)]],
    # sludge on the cut corner, in (along the cut edge from the neck, toward the back from the neck): round the front of the neck and out to the front edge
    # and to its lower end, which is where a tilted neck spills
    'sludge_cut': [(-0.135, -0.236), (0.075, -0.236), (0.105, -0.13), (0.10, -0.045), (0.06, 0.04), (-0.02, 0.105), (-0.09, 0.115), (-0.135, 0.09)],
    'sludge_cut_light': [[(-0.12, -0.19), (-0.02, -0.205), (-0.05, -0.14), (-0.115, -0.11)]],
    'sludge_neck': (-200.0, -80.0),                         # on the neck: the angles round it that the sludge runs down (-90 faces the front, 180 is its low side)
}


def rb_stale_outline(points, steps=7):
    out = []
    for q in points:
        if q[0] == 'tip':
            _, x, z, r = q; out += [(x + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in [k * -180.0 / (steps - 1) for k in range(steps)]]
        else:
            out.append(q)
    return out


def rb_stale_rust(ob, patches, paint):
    """Rust as on Metal Scrap: the faces of `ob` whose middle, seen head on, lies in a patch take the rust paint. The mesh is cut along every
    edge of every patch first, straight through the can, so each patch's edges are straight and it turns the corners."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for patch in patches:
        for (x0, z0), (x1, z1) in zip(patch, patch[1:] + patch[:1]):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector((x0, 0.0, z0)), plane_no=Vector((z1 - z0, 0.0, -(x1 - x0))).normalized())

    def inside(x, z):
        for patch in patches:
            hit = False
            for (x0, z0), (x1, z1) in zip(patch, patch[1:] + patch[:1]):
                if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0: hit = not hit
            if hit: return True
        return False
    ob.data.materials.append(paint); rust = len(ob.data.materials) - 1; count = 0
    for f in bm.faces:
        c = f.calc_center_median()
        if inside(c.x, c.z): f.material_index = rust; count += 1
    share = sum(f.calc_area() for f in bm.faces if f.material_index == rust) / sum(f.calc_area() for f in bm.faces)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return share


def rb_stale_puddle(K, spec, label, seed=2):
    """A small puddle on the ground, built as the drums' puddles are (rb_puddle in parts/chemical_containers.py): a thin body with a rounded,
    uneven rim, its top in the sludge's colour, its rim darker, and two lighter streaks."""
    cx, cy, a, b, t = spec; n = 180

    def edge(th, k=1.0):
        r = 1 + 0.07 * math.sin(2 * th + 0.6 + seed) + 0.06 * math.sin(3 * th + 1.9 * seed) + 0.03 * math.sin(5 * th + 0.4)
        return cx + a * r * k * math.cos(th), cy + b * r * k * math.sin(th)
    rows = [(1.0, 0.0), (1.004, t * 0.35), (0.992, t * 0.75), (0.965, t)]; angles = [2 * math.pi * i / n for i in range(n)]
    vs = [(*edge(th, k), z) for k, z in rows for th in angles] + [(cx, cy, 0.0), (cx, cy, t)]
    fs = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n)]
    last = (len(rows) - 1) * n; bottom, top = len(rows) * n, len(rows) * n + 1
    fs += [(bottom, (i + 1) % n, i) for i in range(n)] + [(top, last + i, last + (i + 1) % n) for i in range(n)]
    ob = mesh(K, 'rb_stale_puddle', vs, fs, rb_flat('sludge_bore'), False); ob.data.materials.append(rb_flat('sludge')); ob['part_label'] = label; pw_clean_water(ob)
    for poly in ob.data.polygons:
        if poly.normal.z > 0.9 and poly.center.z > t * 0.9: poly.material_index = 1
    noink(ob); flat = lambda lift: (lambda u, v: Vector((u, v, t + lift)))
    for k, (f, t0, t1, w) in enumerate(((0.78, 196, 252, 0.030), (0.80, 268, 300, 0.026))):
        arc = [edge(math.radians(v), f) for v in range(t0, t1 + 1, 2)]
        rb_flat_print(K, 'rb_stale_puddle_light_%d' % k, rb_polyline_outline(arc, w), flat(0.004), 'sludge_light', label)
    return ob


def rb_stale_jerrycan(K, P=RB_JERRYCAN, S=RB_STALE_JERRYCAN):
    """The fresh can, then what neglect did to it. Returns the hosts, labels and both sets of numbers."""
    from mathutils.bvhtree import BVHTree
    b = rb_jerrycan(K, 'enamel_yellow_stale', P); L = dict(b['labels']); L['sludge'] = 5; L['puddle'] = 6; hosts = [h for h in b['hosts'] if h not in ('rb_jerrycan_cap', 'rb_jerrycan_neck')]
    for ob in [o for o in bpy.data.objects if o.name in ('rb_jerrycan_cap', 'rb_jerrycan_neck') or o.name.startswith(('rb_jerrycan_rib_', 'rb_jerrycan_glint_'))]:
        bpy.data.objects.remove(ob, do_unlink=True)
    D, H, c = P['depth'], P['height'], P['cut']; body = bpy.data.objects['rb_jerrycan_body']; body_m = body.data.materials[0]
    # the dent: everything beyond one plane across the lower right front corner is pressed back onto it
    dx, dy, dz = S['dent']; corner = Vector((0.5, -D / 2, 0.0)); n = Vector((1 / dx, -1 / dy, -1 / dz)).normalized(); p0 = corner + Vector((-dx, 0.0, 0.0))
    for v in body.data.vertices:
        over = (v.co - p0).dot(n)
        if over > 0: v.co -= n * over
    body.data.update()
    # rust, as on Metal Scrap: patches of the can's own surface and of its handle's, then the shading normals made again over the cut mesh
    rust_m = rb_toon('rust_metal', lights=(), tones=3); handle = bpy.data.objects['rb_jerrycan_handle']
    rusted = rb_stale_rust(body, S['rust'], rust_m); rb_stale_rust(handle, S['rust'], rust_m)
    pw_smooth(body, 80); rb_soften_normals(body, 6); pw_smooth(handle, 60)
    tree = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])
    # the open neck, square to the cut face
    rn, rb, hn = S['neck']; ax = Vector((-1.0, 0.0, 1.0)).normalized(); mid = Vector((-0.5 + c / 2, 0.0, H - c / 2)); face = tree.ray_cast(mid + ax * 1.0, -ax, 2.0)[0] or mid
    u, w = Vector((ax.z, 0.0, -ax.x)), Vector((0.0, 1.0, 0.0))
    neck = pw_lathe_z(K, 'rb_stale_neck', [(0.0, -0.06), (rn, -0.06), (rn, hn), (0.0, hn)], body_m, (0.0, 0.0), 96)
    for v in neck.data.vertices: v.co = face + u * v.co.x + w * v.co.y + ax * v.co.z
    neck['part_label'] = L['neck']; noink(neck); pw_smooth(neck, 40); hosts.append(neck.name)
    disc = [(rb * math.cos(math.radians(a)), rb * math.sin(math.radians(a))) for a in range(0, 360, 6)]
    rb_print(K, 'rb_stale_bore', disc, lambda a, t: face + ax * (hn + 0.003) + u * a + w * t, rb_flat('sludge_bore'), L['neck'], max_edge=0.02)

    def on_front(lift):                                      # (x, z) seen head on, laid on the can's front
        def f(x, z):
            hit = tree.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 6.0)[0]
            return (hit if hit is not None else Vector((x, -D / 2, z))) - Vector((0, lift, 0))
        return f

    def on_end(lift):                                        # (y, z) laid on the narrow end that shows
        def f(y, z):
            hit = tree.ray_cast(Vector((3.0, y, z)), Vector((-1, 0, 0)), 6.0)[0]
            return (hit if hit is not None else Vector((0.5, y, z))) + Vector((lift, 0, 0))
        return f

    def on_cut(lift):                                        # (along the cut edge, toward the back) from the neck, laid on the cut corner
        def f(a, t):
            start = face + u * a + w * t
            hit = tree.ray_cast(start + ax * 0.2, -ax, 0.5)[0]        # near the cut face only: a longer ray skims the front and lands far down it
            return (hit if hit is not None else start) + ax * lift
        return f

    def on_neck(lift):                                       # (angle in degrees round the neck, height up it) laid on the neck's side
        return lambda a, t: face + ax * t + (u * math.cos(math.radians(a)) + w * math.sin(math.radians(a))) * (rn + lift)
    sludge, light = rb_flat('sludge'), rb_flat('sludge_light'); film = rb_stale_outline(S['sludge_front'])

    def under_film(x, z):                                    # is this point of the front under the sludge?
        inside = False
        for (x0, z0), (x1, z1) in zip(film, film[1:] + film[:1]):
            if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0: inside = not inside
        return inside
    for ob in [o for o in bpy.data.objects if o.name.startswith('rb_jerrycan_press_')]:      # the pressing's inked rim does not show through the sludge:
        flat = list(ob['line_path']); pts = [tuple(flat[k:k + 3]) for k in range(0, len(flat), 3)]      # each line is drawn again in the stretches that lie clear of it
        if not any(under_film(q[0], q[2]) for q in pts): continue
        runs, run = [], []
        for q in pts:
            if under_film(q[0], q[2]):
                if len(run) > 2: runs.append(run)
                run = []
            else:
                run.append(q)
        if len(run) > 2: runs.append(run)
        name = ob.name; bpy.data.objects.remove(ob, do_unlink=True)
        for k, run in enumerate(runs): rb_line(tagged_line(K, '%s_clear_%d' % (name, k), run, L['body']))
    rb_print(K, 'rb_stale_sludge_front', rb_stale_outline(S['sludge_front']), on_front(0.007), sludge, L['sludge'], max_edge=0.015)
    rb_print(K, 'rb_stale_sludge_cut', S['sludge_cut'], on_cut(0.007), sludge, L['sludge'], max_edge=0.015)
    a0, a1 = S['sludge_neck']; band = [(a0 + (a1 - a0) * k / 24, 0.0) for k in range(25)] + [(a1 - (a1 - a0) * k / 24, hn - 0.012 - 0.018 * math.sin(math.pi * k / 24) ** 2) for k in range(25)]
    rb_print(K, 'rb_stale_sludge_neck', band, on_neck(0.005), sludge, L['sludge'], max_edge=0.02)
    for j, piece in enumerate(S['sludge_front_light']): rb_print(K, 'rb_stale_sludge_front_light_%d' % j, piece, on_front(0.010), light, L['sludge'], max_edge=0.015)
    for j, piece in enumerate(S['sludge_cut_light']): rb_print(K, 'rb_stale_sludge_cut_light_%d' % j, piece, on_cut(0.010), light, L['sludge'], max_edge=0.015)
    hosts.append(rb_stale_puddle(K, S['puddle'], L['puddle']).name)
    return {'hosts': hosts, 'labels': L, 'P': P, 'S': S, 'rusted': rusted}


def build_stale_diesel():
    rb_setup('jerrycan'); K = Kit(open_collection('ICON_stale_diesel'))
    b = rb_stale_jerrycan(K)
    info = rb_contract(K, b['hosts'], "Diesel's jerry can, neglected: its cap gone, sludge spilt from its open neck and pooled at its foot, rust in large patches, and one corner knocked in", 'stale_diesel_v3')
    info['dimensions'] = {'part': dict(b['P']), 'neglect': {k: v for k, v in b['S'].items() if k in ('neck', 'dent', 'puddle')}, 'rust_share_of_body': round(b['rusted'], 3)}
    info['stipple']['dark_below'] = 36
    return info
