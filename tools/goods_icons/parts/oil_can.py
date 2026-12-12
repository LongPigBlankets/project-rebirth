# The pump oiler (Lubricant), after the AI icon: a green steel oil can with a rolled foot and a domed shoulder, a loop
# handle on the side away from the spout, a knurled brass collar on its neck, a brass pump head with a plunger and a
# mushroom button, and a long tapered brass spout. It is tipped to pour, as it is held in use; a thin stream of oil
# leaves the spout's tip along it and falls away under its weight. Lengths are in the can's diameter (D = 1).
from mathutils import Matrix

RB_OIL_CAN = {
    'wall': 0.66, 'shoulder': (0.30, 0.16),                # the wall's height; how high the shoulder rises, and the neck's radius
    'collar': (0.20, 0.13, 26), 'head': (0.14, 0.19), 'stem': (0.05, 0.16), 'button': (0.19, 0.08),      # radius, height (and the collar's grooves)
    'spout': {'angle': 72.0, 'long': 0.95, 'r': (0.078, 0.036), 'up': 0.07},      # degrees from the can's axis toward the spout side; length; radii at the head and the tip; how far up the head it leaves
    'handle': {'ends': ((-0.47, 0.60), (-0.26, 0.92)), 'bulge': 0.30, 'r': 0.075},  # where the loop meets the can, in (x, z); how far it bows out; the tube
    'rings': {'foot': (0.555, 0.085), 'bead': 0.026},        # the foot ring's radius and height; the shoulder bead's radius
    'tip': 32.0,                                            # degrees the can is tipped toward the spout
    'stream': {'speed': 0.50, 'fall': 3.2, 'r': 0.030, 'drop': 0.80},       # how fast it leaves, how fast it falls, its thickness, how far down it reaches
}


def rb_oil_can(K, body='oiler_green', metal='oiler_brass', P=RB_OIL_CAN):
    L = {'body': 1, 'handle': 2, 'collar': 3, 'pump': 4, 'spout': 5, 'stream': 6, 'rings': 7}; hosts = []
    body_m, metal_m = rb_toon(body, lights=(), tones=3), rb_toon(metal, lights=(), tones=3)
    before = set(K.col.objects); W = P['wall']; sh, rn = P['shoulder']; Z = Vector((0.0, 0.0, 1.0))

    def part(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); hosts.append(ob.name)
        return ob
    dome = [(0.5 - (0.5 - rn) * (1 - math.cos(math.pi / 2 * k / 12)), W + sh * math.sin(math.pi / 2 * k / 12)) for k in range(13)]
    prof = [(0.0, 0.0), (0.47, 0.0), (0.505, 0.018), (0.512, 0.045), (0.50, 0.07), (0.50, W)] + dome[1:] + [(0.0, W + sh)]
    part(pw_lathe_z(K, 'rb_oil_can_body', prof, body_m, (0.0, 0.0), 128), L['body'], 50)
    top = W + sh
    # A wide rolled ring round the foot and a raised ring where the wall meets the shoulder, as in the AI icon.
    Rg = P['rings']; fr, fh = Rg['foot']; br = Rg['bead']
    part(pw_lathe_z(K, 'rb_oil_can_foot_ring', [(0.0, 0.0), (fr - fh / 2, 0.0)] + [(fr - fh / 2 + fh / 2 * math.sin(math.pi * k / 10), fh / 2 - fh / 2 * math.cos(math.pi * k / 10)) for k in range(1, 10)] + [(fr - fh / 2, fh), (0.0, fh)], body_m, (0.0, 0.0), 128), L['rings'], 60)
    ring = [(math.cos(2 * math.pi * k / 128) * (0.5 + br * 0.3), math.sin(2 * math.pi * k / 128) * (0.5 + br * 0.3), W) for k in range(129)]
    part(K.sweep('rb_oil_can_shoulder_ring', ring, br, body_m, seg=16), L['rings'], 60)
    (rc, hc, ribs), (rh, hh), (rs, hs), (rb_, hb) = P['collar'], P['head'], P['stem'], P['button']
    part(pw_lathe_z(K, 'rb_oil_can_collar', [(0.0, top - 0.03), (rc, top - 0.03), (rc, top + hc - 0.015), (rc - 0.015, top + hc), (0.0, top + hc)], metal_m, (0.0, 0.0), 96), L['collar'])
    for j in range(ribs):                                   # the knurl: dark grooves round the collar
        a = 2 * math.pi * j / ribs; e = Vector((math.cos(a), math.sin(a), 0.0)); s_ = Vector((-math.sin(a), math.cos(a), 0.0))
        vs = [tuple(e * (rc + 0.003) + s_ * dd + Z * zz) for zz in (top + 0.0, top + hc - 0.03) for dd in (-0.011, 0.011)]
        rib = mesh(K, 'rb_oil_can_knurl_%d' % j, vs, [(0, 1, 3, 2)], rb_flat('bore'), False); pw_clean_water(rib); noink(rib); rib['part_label'] = L['collar']; rib.pass_index = 73
    z1 = top + hc
    part(pw_lathe_z(K, 'rb_oil_can_head', [(0.0, z1 - 0.01), (rh, z1 - 0.01), (rh, z1 + hh - 0.02), (rh - 0.02, z1 + hh), (0.0, z1 + hh)], metal_m, (0.0, 0.0), 72), L['pump'])
    z2 = z1 + hh
    part(pw_lathe_z(K, 'rb_oil_can_stem', [(0.0, z2 - 0.01), (rs, z2 - 0.01), (rs, z2 + hs), (0.0, z2 + hs)], metal_m, (0.0, 0.0), 32), L['pump'])
    z3 = z2 + hs
    part(pw_lathe_z(K, 'rb_oil_can_button', [(0.0, z3 - 0.005), (rb_, z3 - 0.005), (rb_, z3 + hb * 0.45), (rb_ * 0.6, z3 + hb * 0.90), (0.0, z3 + hb)], metal_m, (0.0, 0.0), 72), L['pump'])
    # The spout: a tapered tube leaving the pump head's side, with its opening inked at the tip.
    Sp = P['spout']; ang = math.radians(Sp['angle']); d = Vector((math.sin(ang), 0.0, math.cos(ang))); r0, r1 = Sp['r']; ln = Sp['long']
    start = Z * (z1 + Sp['up'])
    spout = pw_lathe_z(K, 'rb_oil_can_spout', [(0.0, 0.0), (r0, 0.0), (r0 * 0.92, ln * 0.08), (r1, ln), (r1 * 0.55, ln + 0.004), (0.0, ln + 0.004)], metal_m, (0.0, 0.0), 40)
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(d).to_matrix().to_4x4()
    spout.data.transform(Matrix.Translation(start) @ rot); part(spout, L['spout'], 50)
    tip_local = start + d * (ln + 0.006)
    rb_line(tagged_line(K, 'rb_oil_can_opening', [tuple(tip_local + (Vector((0.0, 1.0, 0.0)) * math.cos(2 * math.pi * k / 24) + d.cross(Vector((0.0, 1.0, 0.0))) * math.sin(2 * math.pi * k / 24)) * r1 * 0.55) for k in range(24)], L['spout'], closed=True))
    # The handle: a loop on the far side, bowing out between two points on the wall and the shoulder.
    Hd = P['handle']; (ax_, az_), (bx_, bz_) = Hd['ends']; a3, b3 = Vector((ax_, 0.0, az_)), Vector((bx_, 0.0, bz_))
    mid = (a3 + b3) / 2; chord = b3 - a3; out = Vector((-chord.z, 0.0, chord.x)).normalized()
    if out.x > 0:
        out = -out
    c_ = mid + out * (Hd['bulge'] * 0.55); rad = (a3 - c_).length; a0 = math.atan2((a3 - c_).z, (a3 - c_).x); a1 = math.atan2((b3 - c_).z, (b3 - c_).x)
    if a1 < a0:
        a1 += 2 * math.pi
    sweep = -(2 * math.pi - (a1 - a0))                      # the long way round, away from the can: a round ring
    loop = [c_ + Vector((math.cos(a0 + sweep * f), 0.0, math.sin(a0 + sweep * f))) * rad for f in (k / 32 for k in range(33))]
    loop = [a3 + (a3 - loop[1]).normalized() * -0.02] + loop + [b3 + (b3 - loop[-2]).normalized() * -0.02]
    part(K.sweep('rb_oil_can_handle', [tuple(p) for p in loop[1:-1]], Hd['r'], body_m, seg=24), L['handle'], 60)
    # Light: cream glints down the lit left of the wall and on the shoulder.
    dome_r = lambda z: next((r0 + (r1 - r0) * (z - z0) / (z1 - z0) for (r0, z0), (r1, z1) in zip(dome, dome[1:]) if z0 <= z <= z1), rn)
    rb_strip(K, 'rb_oil_can_shoulder_light', dome_r, (0.0, 0.0), (8.0, 80.0), (W + sh * 0.20, W + sh * 0.50), L['body'], 0.01)      # the lit shoulder: a band round the dome
    rb_strip(K, 'rb_oil_can_bead_light', lambda z: 0.5 + br * 0.3 + math.sqrt(max(0.0, br * br - (z - W) ** 2)), (0.0, 0.0), (18.0, 76.0), (W + br * 0.35, W + br * 0.85), L['rings'], 0.004)
    rb_strip(K, 'rb_oil_can_foot_light', lambda z: fr - fh / 2 + math.sqrt(max(0.0, (fh / 2) ** 2 - (z - fh / 2) ** 2)), (0.0, 0.0), (16.0, 80.0), (fh * 0.55, fh * 0.85), L['rings'], 0.004)
    rb_strip(K, 'rb_oil_can_glint', lambda z: 0.5, (0.0, 0.0), (44.0, 50.0), (0.14, W - 0.06), L['body'], 0.01)
    rb_strip(K, 'rb_oil_can_glint_thin', lambda z: 0.5, (0.0, 0.0), (56.0, 58.0), (0.20, W - 0.12), L['body'], 0.01)
    # Tip the can toward the spout, as it is held.
    turn = Matrix.Rotation(math.radians(P['tip']), 4, 'Y')
    for ob in set(K.col.objects) - before:
        ob.data.transform(turn)
    tip = turn @ tip_local; d_w = (turn.to_3x3() @ d).normalized()
    # The stream: out along the spout, then falling.
    St = P['stream']; path = []
    for k in range(40):
        tau = k / 39 * 1.9; p = tip + d_w * St['speed'] * tau - Z * (St['fall'] * tau * tau / 2)
        path.append(p)
        if tip.z - p.z > St['drop']:
            break
    part(pw_clean_water(K.sweep('rb_oil_can_stream', [tuple(p) for p in path], St['r'], rb_flat('oil_stream'), seg=12)), L['stream'], 60)
    # Stand the lowest point on the ground.
    low = min((ob.matrix_world @ v.co).z for ob in set(K.col.objects) - before if ob.type == 'MESH' for v in ob.data.vertices)
    for ob in set(K.col.objects) - before:
        if ob.type == 'MESH':
            ob.data.transform(Matrix.Translation((0.0, 0.0, -low)))
    return {'hosts': hosts, 'labels': L, 'P': P}
