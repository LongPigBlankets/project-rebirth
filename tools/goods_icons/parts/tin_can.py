# The solvent tin (Solvent), after the AI Solvent icon: a rectangular tinplate can of the F-style kind paint thinner
# comes in, the 1 gallon size (6.5 x 4.25 x 9.75 in). Its body is painted; the double seams that join the top and
# bottom to it are bare lacquered tinplate, gold; the top sits a little below its seam; a screw cap stands on a short
# spout near the front left corner; a cream label carries a drop over a wiping stroke. Lengths are in the tin's width.
RB_TIN = {
    'depth': 0.65, 'height': 1.50, 'corner': 0.07,          # 4.25 and 9.75 in; the rounded upright edges
    'seam': (0.022, 0.055, 0.028),                          # how far the seams stand out, their height, how far the top sits below the top seam
    'cap': {'at': (-0.25, -0.06), 'neck': (0.115, 0.035), 'cap': (0.150, 0.125), 'ribs': 26},
    'label': {'u': 0.36, 'v': (0.33, 1.13), 'round': 0.04, 'drop': (0.0, 0.84, 0.19), 'stroke': 0.52},
}


def rb_tin(K, paint, trim='tin_gold', P=RB_TIN):
    from mathutils.bvhtree import BVHTree
    L = {'body': 1, 'seams': 2, 'cap': 3}; hosts = []
    body_m, trim_m = rb_toon(paint, lights=(), tones=3), rb_toon(trim, lights=(), tones=3)
    D, H, c = P['depth'], P['height'], P['corner']; out, sh, low = P['seam']
    loop = lambda grow: rb_rounded_rect(-0.5 - grow, 0.5 + grow, -D / 2 - grow, D / 2 + grow, c + grow, 8)

    def part(ob, label, smooth=30):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); hosts.append(ob.name)
        return ob
    body = part(rb_prism(K, 'rb_tin_body', loop(0.0), lambda u, v, t: (u, v, t), 0.01, H - low, body_m, L['body']), L['body'])

    def ring(name, z0, z1, grow_out, grow_in):           # a seam: a closed band round the body
        o, i = loop(grow_out), loop(-grow_in); n = len(o)
        vs = [(x, y, z) for z in (z0, z1) for x, y in o] + [(x, y, z) for z in (z0, z1) for x, y in i]
        fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]                            # outer wall
        fs += [(2 * n + k, 3 * n + k, 3 * n + (k + 1) % n, 2 * n + (k + 1) % n) for k in range(n)]      # inner wall
        fs += [(n + k, n + (k + 1) % n, 3 * n + (k + 1) % n, 3 * n + k) for k in range(n)]              # top
        fs += [(k, 2 * n + k, 2 * n + (k + 1) % n, (k + 1) % n) for k in range(n)]                      # bottom
        ob = mesh(K, name, vs, fs, trim_m, False)
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
        mod = ob.modifiers.new('round', 'BEVEL'); mod.width = 0.008; mod.segments = 3; mod.limit_method = 'ANGLE'; mod.angle_limit = math.radians(60)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=mod.name)
        return part(ob, L['seams'], 40)
    ring('rb_tin_seam_top', H - sh, H, out, 0.03)
    # The top is bare tinplate, as in the AI icon: a plate laid on the body inside the top seam.
    top_loop = loop(-0.025); n = len(top_loop)
    vs = [(x, y, z) for z in (H - low - 0.004, H - low + 0.002) for x, y in top_loop]
    plate = mesh(K, 'rb_tin_top', vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], rb_toon('tin_plate', lights=(), tones=3), False)
    bm = bmesh.new(); bm.from_mesh(plate.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(plate.data); bm.free()
    part(plate, L['seams'], 30)
    ring('rb_tin_seam_foot', 0.0, sh, out, 0.03)
    # The spout and its screw cap, with dark grooves round the cap for grip.
    C = P['cap']; cx, cy = C['at']; (rn, hn), (rc, hc) = C['neck'], C['cap']; z = H - low + 0.002
    part(pw_lathe_z(K, 'rb_tin_neck', [(0.0, z - 0.01), (rn, z - 0.01), (rn, z + hn), (0.0, z + hn)], trim_m, (cx, cy), 72), L['cap'], 40)
    part(pw_lathe_z(K, 'rb_tin_cap', [(0.0, z + hn - 0.005), (rc, z + hn - 0.005), (rc, z + hn + hc - 0.025), (rc - 0.025, z + hn + hc), (0.0, z + hn + hc)], trim_m, (cx, cy), 96), L['cap'], 40)
    for j in range(C['ribs']):
        a = 2 * math.pi * j / C['ribs']; e = Vector((math.cos(a), math.sin(a), 0.0)); s_ = Vector((-math.sin(a), math.cos(a), 0.0))
        vs = [tuple(Vector((cx, cy, zz)) + e * (rc + 0.003) + s_ * dd) for zz in (z + hn + 0.02, z + hn + hc - 0.035) for dd in (-0.012, 0.012)]
        rib = mesh(K, 'rb_tin_rib_%d' % j, vs, [(0, 1, 3, 2)], rb_flat('bore'), False); pw_clean_water(rib); noink(rib); rib['part_label'] = L['cap']; rib.pass_index = 73
    # The label on the front: a cream panel with an inked edge, a drop and a wiping stroke under it.
    front = lambda lift: (lambda u, v: Vector((u, -D / 2 - lift, v)))
    B = P['label']; v0, v1 = B['v']; outline = rb_rounded_rect(-B['u'], B['u'], v0, v1, B['round'])
    rb_print(K, 'rb_tin_label', outline, front(0.003), rb_flat('cream_print'), L['body'], max_edge=0.03)
    rb_line(tagged_line(K, 'rb_tin_label_edge', [tuple(front(0.005)(u, v)) for u, v in rb_dense(outline, 0.012, closed=True)], L['body'], closed=True))
    du, dv, r = B['drop']; ink = rb_flat('ink_print')
    drop = [(du + r * math.sin(t) * abs(math.sin(t / 2)) ** 1.25, dv + r * math.cos(t)) for t in (2 * math.pi * k / 64 for k in range(64))]
    rb_print(K, 'rb_tin_drop', drop, front(0.006), ink, L['body'], max_edge=0.015)
    shine = [(du - r * 0.42 + r * 0.11 * math.cos(t), dv - r * 0.12 + r * 0.30 * math.sin(t)) for t in (2 * math.pi * k / 24 for k in range(24))]      # inside the drop, on its lit left
    rb_print(K, 'rb_tin_drop_shine', shine, front(0.008), rb_flat('cream_print'), L['body'], max_edge=0.015)
    sv = B['stroke']
    stroke = [(-0.250, sv + 0.020), (-0.232, sv + 0.058), (-0.170, sv + 0.066), (-0.060, sv + 0.060), (0.060, sv + 0.052), (0.140, sv + 0.042), (0.178, sv + 0.020),      # a heavy brush stroke, ragged at its start
              (0.160, sv - 0.002), (0.090, sv - 0.016), (-0.020, sv - 0.032), (-0.130, sv - 0.050), (-0.200, sv - 0.064), (-0.218, sv - 0.040), (-0.262, sv - 0.052), (-0.238, sv - 0.016)]
    rb_print(K, 'rb_tin_stroke', stroke, front(0.006), ink, L['body'], max_edge=0.015)
    for k, (a, b, v) in enumerate(((0.205, 0.285, sv + 0.030), (0.215, 0.265, sv - 0.006))):
        rb_print(K, 'rb_tin_dash_%d' % k, rb_rounded_rect(a, b, v - 0.012, v + 0.012, 0.011, 3), front(0.006), ink, L['body'], max_edge=0.015)
    # Cream glints: down the lit front left edge (laid on the body) and along the front of the seams.
    tree = BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons])

    def on_body(u, v):
        hit = tree.ray_cast(Vector((u, -3.0, v)), Vector((0, 1, 0)), 6.0)[0]
        return (hit if hit is not None else Vector((u, -D / 2, v))) - Vector((0, 0.003, 0))
    cream = rb_flat('cream_print')
    rb_print(K, 'rb_tin_glint_edge', [(-0.485, 0.12), (-0.470, 0.12), (-0.470, H - 0.16), (-0.485, H - 0.13)], on_body, cream, L['body'], max_edge=0.02)
    for k, z0 in enumerate((H - sh, 0.0)):
        rb_print(K, 'rb_tin_glint_seam_%d' % k, [(-0.40, z0 + sh * 0.40), (-0.10, z0 + sh * 0.40), (-0.12, z0 + sh * 0.62), (-0.40, z0 + sh * 0.62)], front(out + 0.003), cream, L['seams'], max_edge=0.02)
    return {'hosts': hosts, 'labels': L, 'P': P}
