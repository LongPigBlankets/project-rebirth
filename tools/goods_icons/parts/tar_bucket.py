# The tar bucket (Tar), after the AI Tar icon: a galvanised steel bucket, the 10 litre size (about 30 cm across the
# top, 22 cm across the foot and 26 cm tall), full of tar. A rolled rim and two pressed beads stiffen it; its wire
# handle turns on riveted ears and has swung down until it rests against the tapered wall in front; tar has run
# over the rim and down the outside to a drop; a blob of it lies on the ground beside. Lengths are in the top's
# diameter (D = 1).
RB_TAR_BUCKET = {
    'top': 0.50, 'foot': 0.37, 'height': 0.86, 'wall': 0.012,
    'beads': ((0.70, 0.013, 0.022), (0.13, 0.011, 0.020)),        # pressed beads: height, how far out, half height
    'rim': 0.020,                                                # the rolled rim's radius
    'tar': 0.030,                                                # how far below the rim the tar stands
    'ears': {'z': 0.70, 'size': (0.07, 0.10, 0.014)},            # the handle's ears, at the sides: width, height, thickness
    'bail': {'r': 0.013, 'tall': 1.05},                          # the wire, and its arc's height for its half span
    'drip': {'az': 22.0, 'end': 0.50, 'widths': (0.075, 0.066, 0.056, 0.052, 0.090)},      # degrees to screen right of the front; where it stops; its widths from the rim down to its drop
    'blob': {'at': (0.56, -0.30), 'size': (0.125, 0.085, 0.032)},
}


def rb_tar_bucket(K, steel='galvanised', tar='tar_black', P=RB_TAR_BUCKET):
    L = {'wall': 1, 'rim': 2, 'tar': 3, 'bail': 4, 'ears': 5, 'blob': 6}; hosts = []
    steel_m, tar_m = rb_toon(steel, lights=(), tones=3), rb_toon(tar, lights=(), tones=3)
    R0, R1, H, t = P['foot'], P['top'], P['height'], P['wall']; Z = Vector((0.0, 0.0, 1.0))

    def bump(z):
        return sum(out * max(0.0, 1 - ((z - zc) / hh) ** 2) for zc, out, hh in P['beads'])
    wall_r = lambda z: R0 + (R1 - R0) * z / H
    outer = lambda z: wall_r(z) + bump(z)

    def part(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); hosts.append(ob.name)
        return ob
    zs = sorted(set([0.0, H] + [H * k / 60 for k in range(61)] + [zc + hh * f for zc, _, hh in P['beads'] for f in (-1, -0.6, -0.3, 0, 0.3, 0.6, 1)]))
    zs = [z for z in zs if 0.0 <= z <= H]
    prof = [(0.0, 0.0)] + [(outer(z), z) for z in zs] + [(wall_r(z) - t + bump(z), z) for z in reversed(zs) if z >= 0.02] + [(0.0, 0.02)]
    part(pw_lathe_z(K, 'rb_tar_bucket_wall', prof, steel_m, (0.0, 0.0), 160), L['wall'], 50)
    ring = [(math.cos(2 * math.pi * k / 160) * (R1 - t / 2 + 0.004), math.sin(2 * math.pi * k / 160) * (R1 - t / 2 + 0.004), H) for k in range(161)]
    part(K.sweep('rb_tar_bucket_rim', ring, P['rim'], steel_m, seg=20), L['rim'], 60)
    for k, (zc, out, hh) in enumerate(P['beads']):                # the beads' crests, inked as on a real pressed bucket
        rb_ring_line(K, 'rb_tar_bucket_bead_%d' % k, zc, wall_r(zc) + out + 0.004, L['wall'])
    # The tar: full to just under the rim, glossy, with the light's reflections on it.
    zt = H - P['tar']; rt = wall_r(zt) - t
    pw_clean_water(part(pw_lathe_z(K, 'rb_tar_bucket_tar', [(0.0, zt - 0.06), (rt + 0.002, zt - 0.06), (rt + 0.002, zt), (0.0, zt)], tar_m, (0.0, 0.0), 160), L['tar'], 30))      # glossy black: no dots, as in the AI icon
    on_tar = lambda u, v: Vector((u, v, zt + 0.003)); cream = rb_flat('cream_print')
    def crescent(cx, cy, rx, ry, a0, a1, thick, n=24):     # a curved reflection: an arc of an ellipse, thickest in its middle
        arc = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
        return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in arc] + [(cx + rx * (1 - thick * math.sin(math.pi * k / n)) * math.cos(arc[k]), cy + ry * (1 - thick * math.sin(math.pi * k / n)) * math.sin(arc[k])) for k in range(n, -1, -1)]
    rb_print(K, 'rb_tar_bucket_shine', crescent(-0.04, -0.06, 0.33, 0.32, 168.0, 72.0, 0.42), on_tar, cream, L['tar'], max_edge=0.02)
    rb_print(K, 'rb_tar_bucket_shine_2', crescent(0.02, 0.00, 0.31, 0.24, 22.0, -38.0, 0.45), on_tar, cream, L['tar'], max_edge=0.02)
    # The drip: over the rim and down the outside wall, narrowing, then gathering into a drop.
    Dp = P['drip']; a = math.radians(-90.0 + Dp['az']) + RB_VIEW['facing']; d = Vector((math.cos(a), math.sin(a), 0.0))
    rr = P['rim']; path = [d * (rt - 0.07) + Z * zt, d * (R1 - 0.03) + Z * (zt + 0.006), d * (R1 - 0.004) + Z * (H + rr + 0.004), d * (R1 + rr * 0.9) + Z * (H + rr * 0.5), d * (R1 + rr + 0.006) + Z * (H - 0.02)]
    steps = 24
    for k in range(1, steps + 1):
        z = H - 0.03 - (H - 0.03 - Dp['end']) * k / steps; path.append(d * (outer(z) + 0.004) + Z * z)
    widths = Dp['widths']; n = len(path)

    def width(i):
        f = i / (n - 1) * (len(widths) - 1); j = min(int(f), len(widths) - 2); g = f - j
        return widths[j] + (widths[j + 1] - widths[j]) * (g * g * (3 - 2 * g) if j == len(widths) - 2 else g)
    side = Z.cross(d).normalized(); rows = []
    for i, p in enumerate(path):                             # each section faces away from what it lies on: up on the tar, up and out over the rim, out down the wall
        tg = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized(); ref = Z if i < 2 else (d + Z).normalized() if i < 4 else d
        nrm = (ref - tg * ref.dot(tg)).normalized()
        w = width(i); c = p + nrm * (w * 0.25)
        rows.append([c + nrm * (w * 0.75 * math.cos(2 * math.pi * k / 16)) + side * (w * 0.5 * math.sin(2 * math.pi * k / 16)) for k in range(16)])
    tip = path[-1] - Z * widths[-1] * 0.55 + d * widths[-1] * 0.2
    vs = [p for r in rows for p in r] + [tip]
    fs = [(16 * i + k, 16 * i + (k + 1) % 16, 16 * (i + 1) + (k + 1) % 16, 16 * (i + 1) + k) for i in range(n - 1) for k in range(16)]
    fs += [tuple(range(15, -1, -1))] + [(16 * (n - 1) + k, 16 * (n - 1) + (k + 1) % 16, len(vs) - 1) for k in range(16)]
    drip = mesh(K, 'rb_tar_bucket_drip', [tuple(v) for v in vs], fs, tar_m, False)
    bm = bmesh.new(); bm.from_mesh(drip.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(drip.data); bm.free()
    pw_clean_water(part(drip, L['tar'], 70))
    bead_at = path[-3] + side * -0.008
    rb_print(K, 'rb_tar_bucket_drip_shine', [(-0.010, -0.03), (0.004, -0.03), (0.006, 0.06), (-0.008, 0.07)], lambda u, v: bead_at + side * u + Z * v + (-RB_VIEW['back']) * 0.04, cream, L['tar'], max_edge=0.01)
    # The ears at the sides, riveted on, and the wire handle swung down until it rests on the wall in front.
    E = P['ears']; ze = E['z']; ew, eh, et = E['size']; re = outer(ze) + et
    for k, sx in enumerate((-1, 1)):
        x0 = sx * (outer(ze) - 0.004); x1 = sx * (outer(ze) + et)
        vs = [(x, y, z) for x in (x0, x1) for y in (-ew / 2, ew / 2) for z in (ze - eh / 2, ze + eh / 2)]
        ear = mesh(K, 'rb_tar_bucket_ear_%d' % k, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], steel_m, False)
        bm = bmesh.new(); bm.from_mesh(ear.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ear.data); bm.free()
        part(ear, L['ears'])
        rb_print(K, 'rb_tar_bucket_rivet_%d' % k, [(0.016 * math.cos(2 * math.pi * j / 12), 0.016 * math.sin(2 * math.pi * j / 12)) for j in range(12)],
                 lambda u, v, x1=x1, sx=sx: Vector((x1 + sx * 0.003, u, ze + v - 0.02)), cream, L['ears'], max_edge=0.01)
    B = P['bail']; rb = re + B['r']; tall = B['tall']; zw = lambda z: wall_r(z) + bump(z) + B['r'] + 0.006

    def arc(theta):
        n_ = Vector((0.0, -math.sin(theta), math.cos(theta)))
        return [Vector((rb * math.cos(f), 0.0, ze)) + n_ * (rb * tall * math.sin(f)) for f in (math.pi * j / 48 for j in range(49))]
    rest = math.radians(90.0)
    for deg in range(90, 181):                               # gravity swings it down until it meets the wall
        pts = arc(math.radians(deg))
        if any(p.z < 0.0 or (0.0 <= p.z <= H and math.hypot(p.x, p.y) < zw(p.z)) for p in pts[2:-2]):
            break
        rest = math.radians(deg)
    part(K.sweep('rb_tar_bucket_bail', [tuple(p) for p in arc(rest)], B['r'], steel_m, seg=16), L['bail'], 60)
    # The blob on the ground beside it.
    Bl = P['blob']; bx, by = Bl['at']; sxr, syr, sh = Bl['size']
    blob = pw_lathe_z(K, 'rb_tar_bucket_blob', [(0.0, 0.0)] + [(math.cos(f), sh * math.sin(f) / sxr) for f in (math.pi / 2 * j / 10 for j in range(11))], tar_m, (0.0, 0.0), 64)
    for v in blob.data.vertices:
        v.co = Vector((bx + v.co.x * sxr, by + v.co.y * syr, v.co.z * sxr))
    pw_clean_water(part(blob, L['blob'], 70))
    rb_print(K, 'rb_tar_bucket_blob_shine', [(-0.06, 0.00), (-0.02, 0.03), (0.03, 0.035), (-0.01, 0.015)], lambda u, v: Vector((bx + u, by + v, sh + 0.004)), cream, L['blob'], max_edge=0.01)
    # Cream reflections down the lit left of the wall, between the beads.
    rb_strip(K, 'rb_tar_bucket_glint', lambda z: outer(z), (0.0, 0.0), (44.0, 56.0), (0.17, 0.66), L['wall'], 0.01)
    rb_strip(K, 'rb_tar_bucket_glint_thin', lambda z: outer(z), (0.0, 0.0), (61.0, 64.0), (0.20, 0.64), L['wall'], 0.01)
    return {'hosts': hosts, 'labels': L, 'P': P}
