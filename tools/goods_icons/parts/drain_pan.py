# The drain pan of used oil (Oil Waste), after the AI icon: a pressed steel oil drain pan, about 40 x 30 cm and 8 cm
# deep, its corners cut off and its walls sloping out to a thin rim. A V notch in the middle of the front rim pours it;
# rounded slots pressed into the long walls stiffen them. It holds dark used oil, filled to just under the notch (any
# higher and it would run out), with an amber sheen marbled through it. Lengths are in the pan's length (L = 1).
RB_DRAIN_PAN = {
    'top': (0.50, 0.38, 0.09), 'foot': (0.45, 0.33, 0.08), 'height': 0.25, 'wall': 0.014, 'rim': 0.010,     # half length, half width and corner cut at the rim and the foot
    'notch': (0.058, 0.070),                                  # the V's half width along the front and its depth
    'oil': 0.012,                                             # how far below the notch's bottom the oil stands
    'slots': {'front': ((-0.39, -0.13), (0.13, 0.39)), 'back': ((-0.30, 0.30),), 'z': (0.075, 0.150), 'back_z': (0.192, 0.226), 'round': 0.020},
}


def rb_drain_pan(K, steel='tray_blue', oil='oil_used', P=RB_DRAIN_PAN):
    L = {'pan': 1, 'oil': 2}; hosts = []
    steel_m, oil_m = rb_toon(steel, lights=()), rb_toon(oil, lights=())          # both one flat tone, as in the AI icon
    H, t, rim = P['height'], P['wall'], P['rim']; nw, nd = P['notch']; Z = Vector((0.0, 0.0, 1.0))
    (tx, ty, tc), (fx, fy, fc) = P['top'], P['foot']
    front_shares = sorted(set([k / 24 for k in range(25)] + [0.5 - nw / (2 * (tx - tc)), 0.5, 0.5 + nw / (2 * (tx - tc))]))

    def loop(hx, hy, c, grow=0.0):                          # the chamfered outline, sampled the same way at every size
        hx, hy, c = hx + grow, hy + grow, c + grow * 0.41
        corners = [(-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c)]
        pts = []
        for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
            shares = front_shares[:-1] if k == 0 else [q / 8 for q in range(8)]
            pts += [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, k == 0) for f in shares]
        return pts
    vee = lambda x: nd * max(0.0, 1 - abs(x) / nw)
    top_z = lambda p: H - (vee(p[0]) if p[2] else 0.0)
    O0, O1 = loop(fx, fy, fc), loop(tx, ty, tc, 0.012); I1, I0 = loop(tx, ty, tc, -t), loop(fx, fy, fc, -t)      # the rim turned out flat at the top
    n = len(O0)
    vs = [(x, y, 0.0) for x, y, _ in O0] + [(x, y, top_z(p)) for p in O1 for x, y in [p[:2]]] + [(x, y, top_z(p) - 0.002) for p in I1 for x, y in [p[:2]]] + [(x, y, t) for x, y, _ in I0]
    fs = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n + (k + 1) % n, 2 * n + k) for k in range(n)]
    fs += [(2 * n + k, 2 * n + (k + 1) % n, 3 * n + (k + 1) % n, 3 * n + k) for k in range(n)] + [tuple(range(3 * n, 4 * n)), tuple(range(n - 1, -1, -1))]
    pan = mesh(K, 'rb_drain_pan', vs, fs, steel_m, False)
    bm = bmesh.new(); bm.from_mesh(pan.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(pan.data); bm.free()
    pan['part_label'] = L['pan']; noink(pan); pw_smooth(pan, 30); pw_clean_water(pan); hosts.append(pan.name)
    # The rim's light: a cream band along its inner edge, all the way round and down into the notch.
    G = loop(tx, ty, tc, 0.006); m = len(G)         # most of the rim's flat top, which faces the light
    band = [(x, y, top_z(p) + 0.003) for p in I1 for x, y in [p[:2]]] + [(x, y, top_z(p) + 0.003) for p in G for x, y in [p[:2]]]
    strip = mesh(K, 'rb_drain_pan_rim_light', band, [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)], rb_flat('cream_print'), False)
    pw_clean_water(strip); noink(strip); strip['part_label'] = L['pan']; strip.pass_index = 73
    # The oil, just under the notch, flat and dark, with an amber sheen and the light caught on it.
    zo = H - nd - P['oil']; f = zo / H
    inner = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(I0, I1)]
    k_ = len(inner); vs = [(x, y, zo - 0.04) for x, y in inner] + [(x, y, zo) for x, y in inner]
    fs = [tuple(range(k_ - 1, -1, -1)), tuple(range(k_, 2 * k_))] + [(q, (q + 1) % k_, k_ + (q + 1) % k_, k_ + q) for q in range(k_)]
    body = mesh(K, 'rb_drain_pan_oil', vs, fs, oil_m, False)
    bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(body.data); bm.free()
    body['part_label'] = L['oil']; noink(body); pw_clean_water(body); hosts.append(body.name)
    on_oil = lambda x, y: Vector((x, y, zo + 0.003))
    # The sheen: one band marbled across in an S, from the back right toward the front left, thinning at its ends.
    path = [tuple(q) for q in rb_smooth([(0.30, 0.31), (0.22, 0.20), (0.06, 0.14), (-0.08, 0.07), (-0.18, -0.03), (-0.32, -0.09), (-0.40, -0.05)], 10)]
    wide = lambda f: 0.012 + 0.11 * (1 - f) ** 0.6 * min(1.0, 4 * f + 0.5)        # wide where it comes off the back wall, thinning to a tail
    sheen = rb_polyline_outline(path, 0.06)
    P2 = [Vector(q) for q in path]; ways = [((P2[min(q + 1, len(P2) - 1)] - P2[max(q - 1, 0)]).normalized()) for q in range(len(P2))]
    side_ = [Vector((-w.y, w.x)) for w in ways]; nn = len(P2)
    sheen = [tuple(P2[q] + side_[q] * wide(q / (nn - 1))) for q in range(nn)] + [tuple(P2[q] - side_[q] * wide(q / (nn - 1)) * 0.6) for q in range(nn - 1, -1, -1)]
    rb_print(K, 'rb_drain_pan_sheen', sheen, on_oil, rb_flat('oil_sheen'), L['oil'], max_edge=0.02)
    leaf = [(-0.38 + 0.26 * q / 16, 0.10 + 0.08 * q / 16 + 0.034 * math.sin(math.pi * q / 16)) for q in range(17)] + [(-0.38 + 0.26 * q / 16, 0.10 + 0.08 * q / 16 - 0.012 * math.sin(math.pi * q / 16)) for q in range(15, 0, -1)]
    rb_print(K, 'rb_drain_pan_glint', leaf, lambda x, y: Vector((x, y, zo + 0.005)), rb_flat('cream_print'), L['oil'], max_edge=0.01)
    # The pressed slots: an inked arch along each, its ends turning down, on the outer front wall and the inner back wall.
    Sl = P['slots']; r = Sl['round']

    def arch(x0, x1, z0, z1):
        pts = [(x0, z0)] + [(x0 + r - r * math.cos(a), z1 - r + r * math.sin(a)) for a in (math.pi / 2 * q / 6 for q in range(7))]
        return pts + [(x1 - r + r * math.sin(a), z1 - r + r * math.cos(a)) for a in (math.pi / 2 * q / 6 for q in range(7))] + [(x1, z0)]
    front_y = lambda z: -(fy + (ty + 0.012 - fy) * z / H) - 0.004            # on the outer wall, which flares to the rim's turned-out top
    for k, (x0, x1) in enumerate(Sl['front']):
        rb_line(tagged_line(K, 'rb_drain_pan_slot_%d' % k, [(x, front_y(z), z) for x, z in arch(x0, x1, *Sl['z'])], L['pan']))
    back_y = lambda z: (fy + (ty - fy) * z / H) - t - 0.004
    for k, (x0, x1) in enumerate(Sl['back']):
        rb_line(tagged_line(K, 'rb_drain_pan_slot_back_%d' % k, [(x, back_y(z), z) for x, z in arch(x0, x1, *Sl['back_z'])], L['pan']))
    return {'hosts': hosts, 'labels': L, 'P': P}
