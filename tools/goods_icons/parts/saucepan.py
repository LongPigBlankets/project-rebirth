# The saucepan of vacuum residue (Vacuum Residue), after the AI icon: a dark steel saucepan, about 16 cm across and
# 6.5 cm deep, with a long flat handle that has a hole to hang it by, full to the brim of the thick brown residue left
# at the bottom of the vacuum column. A thick sheet of it has flowed over the front of the rolled lip and down the
# outside wall, where it stopped: it is viscous enough to stay where it sagged. Lengths are in the pan's diameter (D = 1).
RB_SAUCEPAN = {
    'top': 0.50, 'foot': 0.46, 'height': 0.40, 'wall': 0.016, 'lip': 0.016,
    'handle': {'az': 130.0, 'tilt': 14.0, 'long': 0.80, 'wide': (0.20, 0.19), 'thick': 0.035, 'hole': (0.69, 0.036), 'light': 0.026},      # degrees round from screen right (anticlockwise seen from above); how it rises; its length and widths at the pan and the end (fully rounded); thickness; the hole's place and radius; the lit edge's width
    'spill': {'az': -58.0, 'start': 0.16, 'end': 0.07, 'half_width': (0.13, 0.21), 'thick': 0.042, 'crest': 0.011},     # where it flows over (degrees as above); how far back on the surface it starts; how low it hangs; half its width on the surface and down the wall; its thickness; the cream crest's width
}


def rb_saucepan(K, pan='pan_steel', residue='residue_brown', P=RB_SAUCEPAN):
    L = {'pan': 1, 'lip': 2, 'residue': 3, 'handle': 4}; hosts = []
    pan_m, res_m = rb_toon(pan, lights=(), tones=3), rb_toon(residue, lights=())          # the residue in one flat brown, as in the AI icon
    R0, R1, H, t = P['foot'], P['top'], P['height'], P['wall']; Z = Vector((0.0, 0.0, 1.0))
    wall_r = lambda z: R0 + (R1 - R0) * z / H

    def part(ob, label, smooth=40):
        ob['part_label'] = label; noink(ob); pw_smooth(ob, smooth); hosts.append(ob.name)
        return ob
    zs = [H * k / 30 for k in range(31)]
    prof = [(0.0, 0.0), (R0 - 0.03, 0.0), (R0, 0.03)] + [(wall_r(z), z) for z in zs if z > 0.03] + [(wall_r(z) - t, z) for z in reversed(zs) if z >= t] + [(0.0, t)]
    part(pw_lathe_z(K, 'rb_saucepan_pan', prof, pan_m, (0.0, 0.0), 160), L['pan'], 50)
    ring = [(math.cos(2 * math.pi * k / 160) * (R1 - t / 2), math.sin(2 * math.pi * k / 160) * (R1 - t / 2), H) for k in range(161)]
    part(K.sweep('rb_saucepan_lip', ring, P['lip'], pan_m, seg=16), L['lip'], 60)
    # The residue, full to the brim.
    zr = H - 0.006; rr = wall_r(zr) - t
    pw_clean_water(part(pw_lathe_z(K, 'rb_saucepan_residue', [(0.0, zr - 0.08), (rr + 0.002, zr - 0.08), (rr + 0.002, zr), (0.0, zr)], res_m, (0.0, 0.0), 160), L['residue'], 30))
    # The spill: one smooth sheet laid over what it flowed across. It rises out of the surface with no ridge, curves over
    # the lip, and lies down the outside wall with straight sides and a round foot, thickest along its middle.
    Sp = P['spill']; lp = P['lip']; rc = R1 - t / 2; phi0 = math.radians(Sp['az'])
    prof = [((rr - Sp['start']) + (Sp['start'] - 0.01) * k / 5, zr, 0.0, 1.0) for k in range(6)]          # (r, z, normal r, normal z)
    prof += [(rc + lp * math.cos(math.radians(a)), H + lp * math.sin(math.radians(a)), math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(160, -21, -12)]
    slope = (R1 - R0) / H; nw = Vector((1.0, -slope)).normalized()
    prof += [(wall_r(z), z, nw.x, nw.y) for z in (H - lp - (H - lp - Sp['end']) * k / 24 for k in range(25))]
    run = [0.0]
    for a_, b_ in zip(prof, prof[1:]):
        run.append(run[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    total, lip_at = run[-1], run[6]; hw0, hw1, T0 = Sp['half_width'][0], Sp['half_width'][1], Sp['thick']
    ease = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, x)))

    def base(sv):                                            # the surface under the sheet at s along it: (r, z, normal)
        k = max(0, min(len(run) - 2, next((q for q in range(len(run) - 1) if run[q + 1] >= sv), len(run) - 2))); f = (sv - run[k]) / max(run[k + 1] - run[k], 1e-9)
        a_, b_ = prof[k], prof[k + 1]; return tuple(a_[m] + (b_[m] - a_[m]) * f for m in range(4))

    def half(sv):
        hw = hw0 + (hw1 - hw0) * ease(sv / lip_at)
        return hw * math.sqrt(max(0.0, 1 - ((sv - (total - hw1)) / hw1) ** 2)) if sv > total - hw1 else hw

    def point(sv, u, lift=0.0, under=False):
        r, z, nr, nz = base(sv); hw = max(half(sv), 1e-6); f = max(0.0, 1 - (u / hw) ** 2)
        T = T0 * ease(sv / lip_at) * math.sqrt(f) * (math.sqrt(max(0.0, 1 - ((sv - (total - hw1)) / hw1) ** 2)) if sv > total - hw1 else 1.0)
        ph = phi0 + u / max(r, 0.05); h = 0.001 if under else T + 0.003 + lift
        return Vector(((r + nr * h) * math.cos(ph), (r + nr * h) * math.sin(ph), z + nz * h))
    # A closed solid: its top, an underside lying on what it covers, and thin walls round its edge.
    ns, nu = 60, 26; svals = [total * 0.994 * k / ns for k in range(ns + 1)]; row = nu + 1; m = (ns + 1) * row
    vs = [point(sv, half(sv) * (2 * j / nu - 1)) for sv in svals for j in range(row)] + [point(sv, half(sv) * (2 * j / nu - 1), under=True) for sv in svals for j in range(row)]
    at = lambda i, j, b=0: b + i * row + j
    fs = [(at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)) for i in range(ns) for j in range(nu)]
    fs += [(at(i, j, m), at(i + 1, j, m), at(i + 1, j + 1, m), at(i, j + 1, m)) for i in range(ns) for j in range(nu)]
    fs += [(at(i, 0), at(i + 1, 0), at(i + 1, 0, m), at(i, 0, m)) for i in range(ns)] + [(at(i, nu), at(i, nu, m), at(i + 1, nu, m), at(i + 1, nu)) for i in range(ns)]
    fs += [(at(0, j), at(0, j, m), at(0, j + 1, m), at(0, j + 1)) for j in range(nu)] + [(at(ns, j), at(ns, j + 1), at(ns, j + 1, m), at(ns, j, m)) for j in range(nu)]
    sheet = mesh(K, 'rb_saucepan_spill', [tuple(v) for v in vs], fs, res_m, False)
    bm = bmesh.new(); bm.from_mesh(sheet.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(sheet.data); bm.free()
    pw_clean_water(part(sheet, L['residue'], 60))
    # The lip's light carries on across the spill's crest: a cream crescent, thickest in its middle.
    s1 = run[6 + 6]; band = Sp['crest']; hw_c = half(s1) * 0.94        # where the spill turns down over the lip's outer edge
    crest = [(hw_c * (2 * k / 24 - 1), 0.0) for k in range(25)] + [(hw_c * (2 * k / 24 - 1), band * math.sin(math.pi * k / 24) ** 0.8) for k in range(23, 0, -1)]
    rb_print(K, 'rb_saucepan_spill_crest', crest, lambda u, v: point(s1 + v, u, 0.003), rb_flat('cream_print'), L['residue'], max_edge=0.01)
    # The lip's own light: a cream band along the top of the rolled lip, all the way round.
    for k, (a0, a1) in enumerate(((-180.0, 0.0), (0.0, 180.0))):
        arc = [math.radians(a0 + (a1 - a0) * q / 48) for q in range(49)]
        ring_band = [((rc + 0.016) * math.cos(a), (rc + 0.016) * math.sin(a)) for a in arc] + [((rc - 0.006) * math.cos(a), (rc - 0.006) * math.sin(a)) for a in reversed(arc)]
        rb_print(K, 'rb_saucepan_lip_light_%d' % k, ring_band, lambda x, y: Vector((x, y, H + lp * 0.75 + 0.004)), rb_flat('cream_print'), L['lip'], max_edge=0.03)
    # The handle: a flat bar fixed at the rim, rising a little, its end fully rounded, with a hole to hang the pan by.
    Hd = P['handle']; ah = math.radians(Hd['az']); out = Vector((math.cos(ah), math.sin(ah), 0.0)); across = Z.cross(out)
    rise = math.radians(Hd['tilt']); along = (out * math.cos(rise) + Z * math.sin(rise)).normalized(); up = along.cross(across) * -1
    if up.z < 0:
        up = -up
    base_h = out * (R1 - 0.03) + Z * (H - 0.02); w0, w1 = Hd['wide']; ln = Hd['long']; er = w1 / 2
    left = 1.0 if across.dot(RB_VIEW['right']) < 0 else -1.0       # which side of the bar is toward the light, on screen left
    edge = lambda a_: w0 / 2 + (w1 / 2 - w0 / 2) * min(1.0, a_ / (ln - er))
    outline = [(0.0, -w0 / 2), (ln - er, -w1 / 2)] + [(ln - er + er * math.cos(f), er * math.sin(f)) for f in (-math.pi / 2 + math.pi * k / 20 for k in range(1, 20))] + [(ln - er, w1 / 2), (0.0, w0 / 2)]
    ha, hr = Hd['hole']; hole = [(ha + hr * math.cos(2 * math.pi * k / 32), hr * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    top = lambda a_, t_, lift=0.0: base_h + along * a_ + across * t_ + up * (Hd['thick'] / 2 + lift)
    bar, kinds, _ = rb_thin_solid(K, 'rb_saucepan_handle', outline, [hole], lambda a_, t_: (top(a_, t_), up), Hd['thick'], pan_m, L['handle'], 0.03)
    pw_smooth(bar, 40); hosts.append(bar.name)
    cream = rb_flat('cream_print'); bw = Hd['light']
    lit_edge = [(a_, left * edge(a_)) for a_ in (0.08 + (ln - er - 0.08) * k / 20 for k in range(21))] + [(ln - er + er * math.cos(f), left * er * math.sin(f)) for f in (math.pi / 2 - math.pi * 0.62 * k / 16 for k in range(1, 17))]
    inner = [(a_, left * (edge(a_) - bw)) for a_ in (0.08 + (ln - er - 0.08) * k / 20 for k in range(21))] + [(ln - er + (er - bw) * math.cos(f), left * (er - bw) * math.sin(f)) for f in (math.pi / 2 - math.pi * 0.62 * k / 16 for k in range(1, 17))]
    rb_print(K, 'rb_saucepan_handle_light', lit_edge + inner[::-1], lambda a_, t_: top(a_, t_, 0.003), cream, L['handle'], max_edge=0.02)
    far = [(a_, -left * (edge(a_) - 0.014)) for a_ in (0.10 + (ln - er - 0.12) * k / 12 for k in range(13))]
    rb_print(K, 'rb_saucepan_handle_far', far + [(a_, -left * (edge(a_) - 0.022)) for a_, _ in far[::-1]], lambda a_, t_: top(a_, t_, 0.003), cream, L['handle'], max_edge=0.02)
    rb_line(tagged_line(K, 'rb_saucepan_hole_rim', [tuple(top(ha + (hr + 0.004) * math.cos(2 * math.pi * k / 48), (hr + 0.004) * math.sin(2 * math.pi * k / 48), 0.004)) for k in range(48)], L['handle'], closed=True))
    # A cream glint down the lit left of the pan's wall.
    rb_strip(K, 'rb_saucepan_glint', wall_r, (0.0, 0.0), (48.0, 60.0), (0.07, H - 0.06), L['pan'], 0.01)
    return {'hosts': hosts, 'labels': L, 'P': P}
