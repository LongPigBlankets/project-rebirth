"""Game meshes for Rebirth goods, built from the same measurements as the icons.

Run headless, from the repository root:

    blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/game_export.py -- <out_dir> coal_gas

An icon model is drawn once, so it is built heavy (160-segment lathes, cut holes, ink lines).
A prop in the world is drawn many times at a few centimetres on screen, so this builds the same
object light: one merged mesh per level of detail, coloured by vertex colour from the standard's
palette (no texture, one material, one draw call), at real size with its origin on the ground.
It reads the shared parts' dimensions (parts/), each good's colours and marks, the palette
(rebirth_standard.py) and the pickup layouts (loads.py); it does not need the icon kit.

Writes <good>_lod0.glb, <good>_lod1.glb, <good>_lod2.glb and <good>_game.json. A good in the caged
cube also gets a set for each lower fill level, such as <good>_fill80_lod0.glb.
"""
import sys, json, math, re
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

RB_ROOT = Path(__file__).resolve().parent
RB_PARTS_DIR = RB_ROOT / 'parts'
sys.path.insert(0, str(RB_ROOT))
import loads
for path in (RB_ROOT / 'rebirth_standard.py', RB_PARTS_DIR / 'rebirth_parts.py', RB_PARTS_DIR / 'chemical_containers.py', RB_PARTS_DIR / 'tall_cylinders.py', RB_ROOT / 'goods' / 'chemical_containers.py'):
    exec(compile(path.read_text(), str(path), 'exec'), globals())          # dimensions and palette only; nothing is called


def lin(c8):
    return tuple((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c8) + (1.0,)


def tone(name):
    """A material's one game colour: the palette's mid tone."""
    return lin(RB_PALETTE[name]['ramp'][1])


INSIDE = lin((34, 40, 52))        # the shadowed inside of a collar
OPENING = lin((14, 18, 26))       # holes and slots, painted on
FLAT = {name: lin(rgb) for name, rgb in RB_FLAT.items()}


class Builder:
    """Faces with a colour each, merged into one mesh."""
    def __init__(self):
        self.bm = bmesh.new(); self.col = self.bm.loops.layers.float_color.new('Col')
        self.wound = False          # True: every face was added facing outward, so finish() leaves it alone (thin strips can be turned wrongly)

    def face(self, pts, colour):
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return
        for loop in f.loops:
            loop[self.col] = colour

    def lathe(self, profile, colours, seg, a0=0.0, a1=2 * math.pi, place=None):
        """Revolve (r, z) points about Z. colours[i] paints the band between point i and i + 1.
        A point on the axis closes the surface with a fan. `place` moves each finished point."""
        closed = abs((a1 - a0) - 2 * math.pi) < 1e-6
        steps = seg if closed else seg
        ang = [a0 + (a1 - a0) * k / steps for k in range(steps + 1)]
        for (r0, z0), (r1, z1), c in zip(profile, profile[1:], colours):
            for k in range(steps):
                p = [(r0 * math.cos(ang[k]), r0 * math.sin(ang[k]), z0), (r0 * math.cos(ang[k + 1]), r0 * math.sin(ang[k + 1]), z0),
                     (r1 * math.cos(ang[k + 1]), r1 * math.sin(ang[k + 1]), z1), (r1 * math.cos(ang[k]), r1 * math.sin(ang[k]), z1)]
                if r0 < 1e-9:
                    p = [p[0], p[2], p[3]]
                elif r1 < 1e-9:
                    p = [p[0], p[1], p[2]]
                self.face([place(*q) for q in p] if place else p, c)

    def patch(self, outline, wrap, colour, max_edge=0.08):
        """A flat outline in (u, v), filled, refined until no edge is longer than max_edge (so it
        cannot sag through the surface it is painted on) and laid on that surface by wrap(u, v)."""
        bm2 = bmesh.new(); vs = [bm2.verts.new((u, v, 0.0)) for u, v in outline]
        es = [bm2.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm2, use_beauty=True, use_dissolve=False, edges=es)
        for _ in range(4):
            long_edges = [e for e in bm2.edges if e.calc_length() > max_edge]
            if not long_edges:
                break
            bmesh.ops.subdivide_edges(bm2, edges=long_edges, cuts=1)
            bmesh.ops.triangulate(bm2, faces=[f for f in bm2.faces if len(f.verts) > 3])
        for f in bm2.faces:
            uv = [(v.co.x, v.co.y) for v in f.verts]
            if self.wound and sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(uv, uv[1:] + uv[:1])) < 0:
                uv.reverse()                    # anticlockwise in (u, v), so it faces outward
            self.face([wrap(*q) for q in uv], colour)
        bm2.free()

    def grid(self, u0, u1, rows, wrap, colour, nu=4):
        """A rectangle in (u, v) as a grid with a row at each v in `rows`, for painting on a wall
        whose profile changes at those heights."""
        for v0, v1 in zip(rows, rows[1:]):
            for i in range(nu):
                a, b = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu
                self.face([wrap(a, v0), wrap(b, v0), wrap(b, v1), wrap(a, v1)], colour)

    def box(self, x, y, z, colour, sides='xXyYZ'):
        """A box from (min, max) ranges, facing outward. `sides` lists the faces to make: small
        letters for the low side of an axis, capitals for the high side."""
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        for key, pts in (('x', ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))), ('X', ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))),
                         ('y', ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))), ('Y', ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))),
                         ('z', ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))), ('Z', ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))):
            if key in sides:
                self.face(pts, colour)

    def finish(self, name, scale, sharp_deg=38.0):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        if not self.wound:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.scale(bm, vec=(scale, scale, scale), verts=bm.verts[:])
        bm.normal_update(); limit = math.radians(sharp_deg)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0) <= limit
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(game_material())
        return ob


def game_material():
    m = bpy.data.materials.get('goods_vertex_colour')
    if m is None:
        m = bpy.data.materials.new('goods_vertex_colour'); m.use_nodes = True
        nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        attr = nt.nodes.new('ShaderNodeVertexColor'); attr.layer_name = 'Col'
        nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.45; bsdf.inputs['Metallic'].default_value = 0.0
    return m


def wall_wrap(radius_of, lift, facing=0.0, ref=None):
    """(u, v) -> a point on an upright wall whose radius at height v is radius_of(v); u is arc
    length from the front (-Y), measured on the reference radius."""
    def f(u, v):
        r = radius_of(v) + lift; th = facing + u / (ref or radius_of(v))
        return (r * math.sin(th), -r * math.cos(th), v)
    return f


def rect(u0, u1, v0, v1, chamfer):
    c = chamfer
    return [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c)]


def symbol(name, height, centre, low, high):
    """A traced symbol, thinned out for a prop and cut off level at heights `low` and `high`
    (the rings), as it is on the icon."""
    data = json.loads((RB_PARTS_DIR / ('symbol_%s.json' % name)).read_text())['outline']
    return [(x * height, min(high, max(low, centre + (y - 0.5) * height))) for x, y in data[::5]]


def formula(text, width, height):
    """A chemical formula as flat triangles centred on (0, 0): the icon lettering's font and
    layout (kit/typography.py: Arial Bold, digits lowered and at 0.68 size), with coarse curves."""
    font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf'); tris = []; pen = 0.0
    for run in re.findall(r'\d+|\D+', text):
        sub = run.isdigit(); cu = bpy.data.curves.new('run', 'FONT'); cu.font = font; cu.body = run
        cu.size = 0.68 if sub else 1.0; cu.resolution_u = 1
        ob = bpy.data.objects.new('run', cu); bpy.context.scene.collection.objects.link(ob)
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
        x0 = min(v.co.x for v in me.vertices); x1 = max(v.co.x for v in me.vertices)
        for t in me.loop_triangles:
            tris.append([(pen + me.vertices[i].co.x - x0, me.vertices[i].co.y - (0.13 if sub else 0.0)) for i in t.vertices])
        pen += x1 - x0 + 0.035; bpy.data.objects.remove(ob, do_unlink=True)
    xs = [x for t in tris for x, _ in t]; ys = [y for t in tris for _, y in t]
    k = min(width / (max(xs) - min(xs)), height / (max(ys) - min(ys))); cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return [[((x - cx) * k, (y - cy) * k) for x, y in t] for t in tris]


def short_triangles(tris, tall, axis=1):
    """Split flat triangles until none is taller than `tall` (or wider, with axis=0), so lettering
    follows a curve without cutting into it."""
    out, todo = [], list(tris)
    while todo:
        t = todo.pop(); spans = [abs(t[i][axis] - t[(i + 1) % 3][axis]) for i in range(3)]; i = spans.index(max(spans))
        if spans[i] <= tall:
            out.append(t); continue
        a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        todo += [[a, m, c], [m, b, c]]
    return out


# ------------------------------------------------------------------ the gas bottle
def gas_bottle(lod, colours, mark, P=None):
    """The shared squat gas bottle (RB_GAS_BOTTLE) at three levels of detail.
    lod 0: every part, rings standing proud, the collar's lip, painted hand holes, slots and mark.
    lod 1: fewer sides, rings flush, plain collar, one cylinder for the valve, no painted details.
    lod 2: a six-sided silhouette of body and collar."""
    P = P or RB_GAS_BOTTLE; B = Builder(); R = P['R']
    zb = P['bands']; bh, bp = P['band_bead']; fo, fi, fz0, fz1 = P['foot']
    go, gi, gz0, gz1 = P['collar']; flare = P['collar_flare']; s0, s1, lip = P['collar_lip']
    c_body, c_ring, c_collar, c_foot, c_valve = (tone(colours[k]) for k in ('body', 'band', 'guard', 'foot', 'valve'))
    lower = lambda t: (P['r_dome'] + (R - P['r_dome']) * math.sin(t), P['z_dome'] + (P['z_body'] - P['z_dome']) * (1 - math.cos(t)))
    upper = lambda t: (P['r_top'] + (R - P['r_top']) * math.cos(t), P['z_shoulder'] + (P['z_top'] - P['z_shoulder']) * math.sin(t))
    if lod == 2:
        prof = [(P['r_dome'], 0.0), (R, zb[0]), (R, zb[1]), (go, gz0 + 0.06), (go + flare + lip, gz1), (0.0, gz1)]
        B.lathe(prof, [c_body, c_body, c_body, c_collar, INSIDE], 6)
        return B
    seg = 16 if lod == 0 else 10
    # Foot ring: only its outer wall shows.
    B.lathe([(fo, 0.0), (fo, P['z_dome'] + 0.03)], [c_foot], seg)
    # Shell, with the two rings in its profile.
    proud = bp if lod == 0 else 0.0
    prof = [(0.0, P['z_dome']), (P['r_dome'], P['z_dome'])]; cols = [c_body]
    for t in ((30, 60) if lod == 0 else ()):
        prof.append(lower(math.radians(t))); cols.append(c_body)
    prof += [(R, zb[0] - bh / 2), (R + proud, zb[0]), (R, zb[0] + bh / 2)]; cols += [c_body, c_ring, c_ring]
    prof += [(R, zb[1] - bh / 2), (R + proud, zb[1]), (R, zb[1] + bh / 2)]; cols += [c_body, c_ring, c_ring]
    for t in ((30, 60, 90) if lod == 0 else (90,)):
        prof.append(upper(math.radians(t))); cols.append(c_body)
    prof.append((0.0, P['z_top'])); cols.append(c_body)
    if lod == 1:                                         # flush rings need no middle point
        keep = [i for i, p in enumerate(prof) if p not in ((R, zb[0]), (R, zb[1]))]
        cols = [cols[i] for i in keep[:-1]]; prof = [prof[i] for i in keep]
    B.lathe(prof, cols, seg)
    # Collar: a wall round the back with a gap to the front (-Y).
    gap = math.radians(P['collar_gap']); a0, a1 = -math.pi / 2 + gap, -math.pi / 2 + 2 * math.pi - gap
    zc = gz0 + 0.05; h = gz1 - gz0
    outer = lambda z: go + flare * (z - gz0) / h + (lip * min(1.0, max(0.0, ((z - gz0) / h - s0) / (s1 - s0))) if lod == 0 else 0.0)
    inner = lambda z: gi + flare * (z - gz0) / h
    if lod == 0:
        ring_pts = [(outer(zc), zc), (outer(gz0 + s0 * h), gz0 + s0 * h), (outer(gz0 + s1 * h), gz0 + s1 * h), (outer(gz1), gz1), (inner(gz1), gz1), (inner(zc), zc)]
        ring_cols = [c_collar, c_collar, c_collar, c_collar, INSIDE]
    else:
        ring_pts = [(outer(zc), zc), (outer(gz1) + lip * 0.5, gz1), (inner(gz1), gz1), (inner(zc), zc)]
        ring_cols = [c_collar, c_collar, INSIDE]
    B.lathe(ring_pts, ring_cols, 14 if lod == 0 else 8, a0, a1)
    for a in (a0, a1):                                   # the gap's two cut ends
        pts = [(r * math.cos(a), r * math.sin(a), z) for r, z in ring_pts]
        B.face(pts if a == a0 else pts[::-1], INSIDE)
    # Valve.
    V = P['valve']
    if lod == 0:
        for part, sides in (('nut', 6), ('stem', 8), ('knob', 10)):
            r, z0, z1 = V[part]
            B.lathe([(r, z0), (r, z1), (0.0, z1)], [c_valve, c_valve], sides)
    else:
        B.lathe([(V['nut'][0], V['nut'][1]), (V['nut'][0], V['knob'][2]), (0.0, V['knob'][2])], [c_valve, c_valve], 6)
        return B
    # Painted details (lod 0 only): hand holes, foot slots, the mark.
    angles, hw, hz0, hz1, hr = P['hand_holes']
    for az in angles:
        back = abs(abs(az) - 180.0) < 1e-6
        wrap = wall_wrap((inner if back else outer), (-0.008 if back else 0.008), math.radians(az), ref=go)
        rows = sorted({hz0, hz1} | {z for z in (gz0 + s0 * h, gz0 + s1 * h) if hz0 < z < hz1})   # a row wherever the wall's profile bends
        B.grid(-hw / 2, hw / 2, rows, wrap, OPENING)
    su, sw, sz0, sz1 = P['foot_slots']
    for u in (-su, su):
        B.grid(u - sw / 2, u + sw / 2, [sz0, sz1], wall_wrap(lambda z: fo, 0.008, ref=fo), OPENING, nu=3)
    on_wall = lambda lift: wall_wrap(lambda z: R, lift, ref=R)
    if 'formula' in mark or 'olefin' in mark:
        w, h_, corner, tw, th = RB_BOTTLE_LABEL; zc_ = RB_BOTTLE_MARK_Z
        B.patch(rect(-w / 2, w / 2, zc_ - h_ / 2, zc_ + h_ / 2, corner * 0.6), on_wall(0.008), FLAT['cream_print'], max_edge=0.16)
        if 'olefin' in mark:                             # scaled to fill the label, less a margin
            M = RB_OLEFIN_MARK; u0, u1, v0, v1 = M['box']; k = min((w - 0.09) / (u1 - u0), (h_ - 0.045) / (v1 - v0)); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
            put = lambda u, v: on_wall(0.014)((u - cu) * k, (v - cv) * k + zc_)
            text, lu, lv, lh = M['letter']
            for tri in formula(text, 1.0, lh):
                B.face([put(u + lu, v + lv) for u, v in tri], FLAT['ink_print'])
            for line in rb_olefin_strokes():
                B.patch(rb_polyline_outline(line, M['width']), put, FLAT['ink_print'], max_edge=0.16)
        for tri in formula(mark['formula'], tw, th) if 'formula' in mark else ():
            B.face([on_wall(0.014)(u, v + zc_) for u, v in tri], FLAT['ink_print'])
    else:
        B.patch(symbol(mark['symbol'], mark['height'], RB_BOTTLE_MARK_Z, zb[0] + bh / 2, zb[1] - bh / 2), on_wall(0.008), FLAT[mark['fill']])
    return B


def simplify(points, tolerance):
    """Drop points of a closed outline that lie within `tolerance` of the line without them."""
    def open_(p):
        if len(p) < 3:
            return p
        (x0, y0), (x1, y1) = p[0], p[-1]; n = math.hypot(x1 - x0, y1 - y0)
        far = [abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / n if n > 1e-12 else math.hypot(x - x0, y - y0) for x, y in p[1:-1]]
        k = max(range(len(far)), key=far.__getitem__)
        return [p[0], p[-1]] if far[k] < tolerance else open_(p[:k + 2])[:-1] + open_(p[k + 1:])
    p = [tuple(q) for q in points]; k = max(range(len(p)), key=lambda i: math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1]))
    return open_(p[:k + 1])[:-1] + open_(p[k:] + p[:1])[:-1]


# ------------------------------------------------------------------ the plastic canister
def canister(lod, body, cap, mark, P=None, **_):
    """The icon's can (RB_CAN, shaped by rb_can_shape), light.
    lod 0: chamfered edges, the swollen foot and shoulder, the handle's hole, label or sign.
    lod 1: plain edges, the hole, the label or the bare sign.
    lod 2: the silhouette without the hole, a cap, and the label or sign as one block."""
    P = P or RB_CAN; B = Builder(); d = P['half_depth']; k = 1 / 1.44; c_body, c_cap = tone(body), tone(cap)
    unit = lambda x, y, z: (x * k, y * k, (z - P['floor']) * k)

    def corners(points, cut, n):
        if not cut:
            return [tuple(q) for q in points]
        Q = [Vector(q) for q in points]; out = []
        for i, q in enumerate(Q):
            before, after = Q[i - 1], Q[(i + 1) % len(Q)]; r = min(cut, (q - before).length * 0.3, (after - q).length * 0.3)
            a, b = q + (before - q).normalized() * r, q + (after - q).normalized() * r
            out += [tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * q + t * t * b) for t in (j / (n - 1) for j in range(n))]
        return out
    outline = corners(P['outline'], (0.12, 0.12, 0)[lod], (3, 2, 1)[lod])
    hole = (corners(P['hole'], 0.07, 2), corners(P['hole'], 0, 1), None)[lod]
    bm = bmesh.new(); edges = []
    for loop in (outline, hole):
        if loop:
            vs = [bm.verts.new((x, -d, z)) for x, z in loop]; edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    grown = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:], use_keep_orig=True)
    for v in (g for g in grown['geom'] if isinstance(g, bmesh.types.BMVert)):
        v.co.y += 2 * d
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if lod == 0:
        rim = {(round(x, 4), round(z, 4)) for x, z in outline}; on = lambda v: (round(v.co.x, 4), round(v.co.z, 4)) in rim
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and on(e.verts[0]) and on(e.verts[1]) and abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6 and e.calc_face_angle() > 1.0]
        bmesh.ops.bevel(bm, geom=sharp, offset=0.055, segments=1, profile=0.5, affect='EDGES')
    levels = (((2, (0.24, 0.30, 1.42, 1.48, 1.56, 1.62, 1.69)), (0, (-0.45, -0.30, -0.15))), ((2, (1.48, 1.69)), (0, (-0.45, -0.15))), ((2, (1.48, 1.69)),))[lod]
    for axis, values in levels:
        for value in values:
            normal, point = [0, 0, 0], [0, 0, 0]; normal[axis] = 1; point[axis] = value
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=point, plane_no=normal)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    shape = rb_can_shape(P if lod == 0 else dict(P, swell=0.0))
    for v in bm.verts:
        v.co = shape(*v.co)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces:
        B.face([unit(*v.co) for v in f.verts], c_body)
    bm.free()
    # Neck and tilted cap.
    ax = Vector((P['cap_axis'][0], 0.0, P['cap_axis'][1])).normalized(); c = Vector((P['cap_centre'][0], 0.0, P['cap_centre'][1])); u = Vector((ax.z, 0.0, -ax.x))
    tilt = lambda x, y, z: unit(*(c + u * x + Vector((0.0, y, 0.0)) + ax * z)); r, h = P['cap_r'], P['cap_h']; sides = (12, 8, 5)[lod]
    if lod < 2:
        B.lathe([(P['neck_r'], -0.085), (P['neck_r'], 0.01)], [c_body], sides, place=tilt)
    B.lathe([(0.0, 0.0), (r, 0.0), (r, h), (0.0, h)], [c_cap] * 3, sides, place=tilt)
    # Label round the can, or the hazard sign on its flat front.
    wall = d * 1.35; front = lambda lift, zc: (lambda x, z: unit(x, -wall - lift, z + zc))
    if 'formula' in mark:
        z0, z1 = P['label']; n = (2, 0, 0)[lod]; ring = []          # square corners where the can's own are square
        for cx, cy, start in ((0.65, 0.26, 0), (-0.65, 0.26, 90), (-0.65, -0.26, 180), (0.65, -0.26, 270)):
            ring += [((cx + 0.080 * math.cos(math.radians(a))), (cy + 0.080 * math.sin(math.radians(a))) * 1.35) for a in (start + 90 * j / max(n, 1) for j in range(n + 1))] if n else [(math.copysign(0.732, cx), math.copysign(wall + 0.012, cy))]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            B.face([unit(*p, z0), unit(*q, z0), unit(*q, z1), unit(*p, z1)], tone('cream'))
        if lod == 0:
            at = front(0.030, (z0 + z1) / 2)
            for tri in formula(mark['formula'], *P['formula']):
                B.face([at(x, z) for x, z in tri], FLAT['ink_print'])
    else:
        size = P['hazard']; zc = P['mark_z']
        for j, (rr, colour) in enumerate(((0.5, 'hazard_red'), (0.425, 'hazard_white'))):
            B.patch([(0, rr * size), (-rr * size, 0), (0, -rr * size), (rr * size, 0)], front(0.010 + 0.008 * j, zc), FLAT[colour], max_edge=9)
        if lod == 0:
            for layer in json.loads((RB_PARTS_DIR / 'symbol_corrosive.json').read_text())['layers']:
                B.patch([(x * size, y * size) for x, y in simplify(layer['outline'], 0.0030)], front(0.026, zc), FLAT['hazard_black'], max_edge=9)
    return B


# ------------------------------------------------------------------ the steel drum
def steel_drum(lod, body, band, drop, rust=False, outline=None, P=None, **_):
    """The icon's drum (RB_DRUM) without its puddle. The icon draws it squatter than life to fill a
    square; the prop is stretched to a 200 litre drum's height, hoops and rims keeping their size.
    lod 0: beads, recessed lid, bungs, droplet, rust. lod 1: plain wall, lid, band and droplet. lod 2: a
    six-sided can with its band."""
    P = P or RB_DRUM; B = Builder(); R = P['R']; c_body, c_band = tone(body), tone(band)
    wide = 2 * (R + P['rim'][1]); tall = loads.DRUM_H / (loads.DRUM_D / wide); flat_top = P['rims'][1] + P['rim'][0] / 2
    stretch = tall / flat_top; z = lambda v: v * stretch
    z0, z1 = z(P['band'][0]), z(P['band'][1]); inner = R - P['wall']; seg = (18, 12, 6)[lod]
    if lod == 2:
        rr = R + P['rim'][1] * 0.6
        B.lathe([(rr, 0.0), (rr, z0), (rr, z1), (rr, tall), (0.0, tall)], [c_body, c_band, c_body, c_body], seg)
        return B
    lid = tall - (flat_top - P['lid'])
    if lod == 0:
        prof, cols = [(0.0, 0.0), (R, 0.0)], [c_body]
        beads = sorted([(P['rim'][0] / 2, P['rim']), (tall - P['rim'][0] / 2, P['rim'])] + [(z(v), P['hoop']) for v in P['hoops']])
        for zc, (h, proud) in beads:
            for rr, zz in ((R, zc - h / 2), (R + proud, zc), (R, zc + h / 2)):
                if zz > prof[-1][1] + 1e-6:
                    cols.append(c_band if z0 - 0.03 < (prof[-1][1] + zz) / 2 < z1 + 0.03 and prof[-1][0] == rr == R else c_body); prof.append((rr, zz))
                elif rr > prof[-1][0]:
                    prof[-1] = (rr, zz)
    else:
        prof = [(R + 0.012, 0.0), (R + 0.012, z0), (R + 0.012, z1), (R + 0.012, tall)]; cols = [c_body, c_band, c_body]
    prof += [(inner, tall), (inner, lid), (0.0, lid)]; cols += [c_body] * 3
    B.lathe(prof, cols, seg)
    zc = (z0 + z1) / 2; height = P['drop'] * 1.15 * (RB_DROP_OUTLINED if outline else 1.0); over = 0.006 if outline else 0.0
    if outline:
        B.patch([(x, y + zc) for x, y in rb_grow(rb_drop(height, n=(16, 8)[lod]), RB_DROP_OUTLINE * height)], wall_wrap(lambda v: R + (0.0, 0.012)[lod], (0.010, 0.016)[lod], ref=R), FLAT[outline], max_edge=(0.08, 0.14)[lod])
    B.patch([(x, y + zc) for x, y in rb_drop(height, n=(16, 8)[lod])], wall_wrap(lambda v: R + (0.0, 0.012)[lod], (0.010, 0.016)[lod] + over, ref=R), FLAT[drop[0]], max_edge=(0.08, 0.14)[lod])
    if lod == 1:
        return B
    arc = [(height * 0.235 * math.cos(math.radians(a)), height * (-0.17 + 0.235 * math.sin(math.radians(a))) + zc) for a in (165, 190, 220, 250)]
    B.patch(rb_polyline_outline(arc, height * 0.065), wall_wrap(lambda v: R, 0.018 + over, ref=R), FLAT[drop[1]])
    for x, y, r, h in P['bungs']:
        B.lathe([(r, lid), (r, lid + h), (0.0, lid + h)], [tone('steel')] * 2, 6, place=lambda a, b, c, x=x, y=y: (a + x, b + y, c))
    if rust:
        for az, zz, w, h in RB_RUST:
            B.patch([(R * math.radians(az) + w / 2 * u, z(zz) + h / 2 * v) for u, v in rb_regular(0, 0, 1, 5, az)],
                    wall_wrap(lambda v: R, 0.008, ref=R), FLAT['rust'])
    return B


# ------------------------------------------------------------------ the caged cube
# A 1000 litre IBC tote, in metres: 1.0 x 1.2 m on its pallet and 1.16 m tall, the size most
# suppliers give. The valve side looks to -Y, like every prop's front.
CUBE = {
    'half': (loads.CUBE_W / 2, loads.CUBE_D / 2), 'tall': loads.CUBE_H,
    'gap': 0.036, 'corner': 0.11,               # the plastic tank: how far inside the cage it stands, its corner radius
    'tank': (0.140, 0.180, 1.085, 1.114),       # bottom, lower bevel, shoulder, top; full is up to the shoulder
    'line': 0.017,                              # thickness of the line where the liquid's surface meets the wall
    'tube': 0.022, 'cage_corner': 0.075,
    'rings': (0.150, 0.415, 0.605, 0.795, 0.965, 1.138),      # the bottom of each tube that runs round the cage, clear of the liquid line at every level
    'uprights': (4, 5),                         # uprights between the corners: on a 1.0 m side, on a 1.2 m side
    'top_bars': (-0.30, 0.30), 'lid': (0.0, 0.0, 0.115, 0.042),          # y of the two bars over the top; the filler cap's x, y, radius and height
    'pallet': (0.018, 0.112, 0.140),            # top of the skids, top of the blocks, top of the deck
}


def rounded_loop(hx, hy, r, steps):
    """Corners of a rounded rectangle, anticlockwise seen from above."""
    out = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / steps)), cy + r * math.sin(math.radians(a0 + 90 * k / steps))) for k in range(steps + 1)]
    return out


def caged_cube(lod, liquid, shown=loads.CUBE_FILLS[0][1], P=CUBE, **_):
    """`shown` is how full it is drawn, as a share. lod 0: rounded tank, square tubes, filler cap, valve, pallet blocks. lod 1: the cage as flat
    strips, a plainer tank and pallet. lod 2: a box with a few strips."""
    B = Builder(); B.wound = True; hx, hy = P['half']; t, gap = P['tube'], P['gap']
    steel, dark = tone('steel'), tone('steel_dark'); white, frosted = FLAT['cube_white'], FLAT['cube_frosted']; fluid, line = FLAT[liquid[0]], FLAT[liquid[1]]
    zb, z_low, z_sh, zt = P['tank']; tx, ty = hx - gap, hy - gap; zl = zb + shown * (z_sh - zb); zl1 = zl + P['line']

    def wall(loop0, z0, loop1, z1, colour):                     # a band between two matching loops
        for i in range(len(loop0)):
            j = (i + 1) % len(loop0)
            B.face([(*loop0[i], z0), (*loop0[j], z0), (*loop1[j], z1), (*loop1[i], z1)], colour)

    # The tank: liquid to its level, a line where the surface meets the wall, frosted plastic, a white top.
    steps = (3, 1, 0)[lod]
    loop = lambda inset: rounded_loop(tx - inset, ty - inset, max(0.02, P['corner'] - inset * 0.5), steps) if steps else [(tx - inset, ty - inset), (-tx + inset, ty - inset), (-tx + inset, -ty + inset), (tx - inset, -ty + inset)]
    full, low, top = loop(0.0), loop(0.030), loop(0.055)
    if lod == 2:
        wall(full, zb, full, zl, fluid); wall(full, zl, full, z_sh, frosted); wall(full, z_sh, full, zt, white); B.face([(*p, zt) for p in full], white)
    else:
        if lod == 0:
            wall(low, zb, full, z_low, fluid); wall(full, z_low, full, zl, fluid)
        else:
            wall(full, zb, full, zl, fluid)
        wall(full, zl, full, zl1, line); wall(full, zl1, full, z_sh, frosted); wall(full, z_sh, top, zt, white)
        B.face([(*p, zt) for p in top], white)

    # The filler cap, and the valve in its recess at the foot of the front.
    if lod < 2:
        x, y, r, h = P['lid']; seg = (12, 6)[lod]
        ring = [(x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        wall(ring, zt, ring, zt + h, dark); B.face([(*p, zt + h) for p in ring], dark)
        B.box((-0.105, 0.105), (-ty - 0.004, -ty), (z_low, 0.316), OPENING, 'y')
        B.box((-0.040, 0.040), (-hy + 0.012, -ty), (0.195, 0.285), steel, 'xXyZz' if lod == 0 else 'y')
        if lod == 0:
            B.box((-0.026, 0.026), (-hy + 0.001, -hy + 0.012), (0.208, 0.260), tone('cap_red'), 'xXyZz'); B.box((-0.012, 0.075), (-hy + 0.004, -hy + 0.016), (0.285, 0.303), tone('cap_red'), 'xXyZz')

    # The cage: tubes round it, uprights just inside them, two bars over the top.
    spread = lambda half, n: [(-half + 2 * half * (k + 1) / (n + 1)) for k in range(n)]
    if lod == 2:
        for z in (P['rings'][0], P['rings'][1], P['rings'][3], P['tall'] - t * 1.2):
            B.box((-hx, hx), (-hy, hy), (z, z + t * 1.2), steel, 'xXyY')
        for sx in (-1, 1):
            for x in (sx * (hx - t), sx * hx / 3):
                B.box((x - t * 0.7, x + t * 0.7), (-hy + 0.004, hy - 0.004), (zb, P['tall']), steel, 'yY')
            for y in (sx * (hy - t), sx * hy / 3):
                B.box((-hx + 0.004, hx - 0.004), (y - t * 0.7, y + t * 0.7), (zb, P['tall']), steel, 'xX')
    else:
        outer = rounded_loop(hx, hy, P['cage_corner'], (2, 1)[lod]); inner = rounded_loop(hx - t, hy - t, P['cage_corner'] - t, (2, 1)[lod])
        for z in P['rings']:
            wall(outer, z, outer, z + t, steel)
            if lod == 0:
                wall(outer, z + t, inner, z + t, steel); wall(inner, z, outer, z, steel)
            if z == P['rings'][-1]:
                wall(inner, z + t, inner, z, steel)             # the top tube's inner side shows
        z0, z1 = P['pallet'][2], P['rings'][-1] + 0.004; inset = 0.008; half = t / 2; faces = ('xXy', 'xXY', 'yYx', 'yYX') if lod == 0 else ('y', 'Y', 'x', 'X')
        nx, ny = P['uprights']
        for x in spread(hx - P['cage_corner'] * 0.4, nx):
            B.box((x - half, x + half), (-hy + inset, -hy + inset + t), (z0, z1), steel, faces[0]); B.box((x - half, x + half), (hy - inset - t, hy - inset), (z0, z1), steel, faces[1])
        for y in spread(hy - P['cage_corner'] * 0.4, ny):
            B.box((-hx + inset, -hx + inset + t), (y - half, y + half), (z0, z1), steel, faces[2]); B.box((hx - inset - t, hx - inset), (y - half, y + half), (z0, z1), steel, faces[3])
        for y in P['top_bars']:
            B.box((-hx + t, hx - t), (y - half, y + half), (P['tall'] - t, P['tall']), steel, 'yYZ' + ('z' if lod == 0 else ''))

    # The pallet: a deck on nine blocks and three skids.
    skid, block, deck = P['pallet']; bw = 0.15
    if lod == 2:
        B.box((-hx, hx), (-hy, hy), (0.0, deck), dark, 'xXyYZ')
        return B
    B.box((-hx, hx), (-hy, hy), (block, deck), dark, 'xXyYZz')
    for x in (-hx + bw / 2, 0.0, hx - bw / 2):
        if lod == 1:
            B.box((x - bw / 2, x + bw / 2), (-hy, hy), (0.0, block), dark, 'xXyY')
            continue
        B.box((x - bw / 2, x + bw / 2), (-hy, hy), (0.0, skid), dark, 'xXyYZ')
        for y in (-hy + bw / 2, 0.0, hy - bw / 2):
            B.box((x - bw / 2, x + bw / 2), (y - bw / 2, y + bw / 2), (skid, block), dark, 'xXyY')
    return B


# ------------------------------------------------------------------ the ISO frame tank
def iso_tank(lod, body, formula_text, frame='drum_slate', corner='cap_steel', P=None, **_):
    """The icon's twenty-foot tank in its frame (RB_ISO_TANK), with the label on both long sides.
    lod 0: domed heads, collars, corner plates, saddles, straps, hatch, castings and lettering.
    lod 1: the same parts but plainer, with a blank label and no castings or straps. lod 2: a
    plain drum in twelve bars."""
    P = P or RB_ISO_TANK; B = Builder(); B.wound = True
    c_body, c_frame, c_corner, cream = tone(body), tone(frame), tone(corner), FLAT['cream_print']
    r, hl, dish, zc = P['r'], P['half_length'], P['dish'], P['zc']; X, Y, Z = P['frame'][0] / 2, P['frame'][1] / 2, P['frame'][2]; b, post, q = P['rail'], P['post'], P['corner']
    seg = (20, 12, 8)[lod]; along_x = lambda x, y, z: (z, y, zc - x)

    def lathe_x(profile, colour):
        B.lathe(profile, [colour] * (len(profile) - 1), seg, place=along_x)
    steps = (4, 2, 0)[lod]
    if steps:
        near = [(r * math.sin(math.radians(90 * k / steps)), -hl + dish * (1 - math.cos(math.radians(90 * k / steps)))) for k in range(steps + 1)]
        near[0] = (0.0, -hl)
        lathe_x(near + [(rr, -z) for rr, z in reversed(near)], c_body)
    else:
        lathe_x([(0.0, -hl + 0.04), (r, -hl + 0.04), (r, hl - 0.04), (0.0, hl - 0.04)], c_body)

    # The frame. Its bars show from every side, so each keeps its four long faces. Up close they sit
    # just inside the castings, which are flush with a real container's outside.
    inset = 0.004 if lod == 0 else 0.0; X0, Y0 = X, Y; X, Y = X - inset, Y - inset; ends = '' if lod == 0 else 'xX'
    for sy in (-1, 1):
        ys = sorted((sy * Y, sy * (Y - b)))
        for zs in ((inset, b), (Z - b, Z - inset)):
            B.box((-X, X), ys, zs, c_frame, 'yYzZ' + ends)
        for ex in (-1, 1):
            B.box(sorted((ex * X, ex * (X - post))), sorted((sy * Y, sy * (Y - post))), (b, Z - b), c_frame, 'xXyY')
    for ex in (-1, 1):
        for zs in ((inset, b), (Z - b, Z - inset)):
            B.box(sorted((ex * X, ex * (X - b))), (-Y + b, Y - b), zs, c_frame, 'xXzZ')
    X, Y = X0, Y0

    def label(sign, lift):                      # on the front (-1) or the back (1), reading left to right from outside
        def f(u, v):
            t = math.radians(P['panel_tilt']) + v / r
            return (-sign * u * P['stretch'], sign * (r + lift) * math.cos(t), zc + (r + lift) * math.sin(t))
        return f
    w, h, _, tw, th = P['panel']
    for sign in (-1, 1):
        rows = [-h / 2 + h * k / (4, 2, 2)[lod] for k in range((4, 2, 2)[lod] + 1)]
        B.grid(-w / 2, w / 2, rows, label(sign, (0.004, 0.012, 0.026)[lod]), cream, nu=1)
        if lod == 0:
            for tri in short_triangles(formula(formula_text, tw, th), 0.075):
                (x0, y0), (x1, y1), (x2, y2) = tri
                B.face([label(sign, 0.010)(*pt) for pt in (tri if (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0) > 0 else tri[::-1])], FLAT['ink_print'])
    if lod == 2:
        return B

    # What holds the tank: collars fixed to the end frames, corner plates, and saddles on the bottom rails.
    co, ci, c0, c1 = P['collar']; g, g0, g1 = P['gusset']
    for ex in (-1, 1):
        ring = [(co, c0), (co, c1), (ci, c1), (ci, c0)] if ex > 0 else [(ci, -c0), (ci, -c1), (co, -c1), (co, -c0)]
        lathe_x(ring, c_frame)
        for low in (True, False):
            for sy in (-1, 1):
                cy, cz, up = sy * (Y - post), b if low else Z - b, 1 if low else -1
                tri = [(cy, cz), (cy - sy * g, cz), (cy, cz + up * g)]
                if sy * up > 0:
                    tri.reverse()               # anticlockwise in (y, z): seen from +X
                B.face([(ex * g1, *pt) for pt in (tri if ex > 0 else tri[::-1])], c_frame); B.face([(ex * g0, *pt) for pt in (tri[::-1] if ex > 0 else tri)], c_frame)
                e0, e1 = (cy - sy * g, cz), (cy, cz + up * g); x0, x1 = sorted((ex * g0, ex * g1))
                edge = [(x0, *e0), (x1, *e0), (x1, *e1), (x0, *e1)]; n = (Vector(edge[1]) - Vector(edge[0])).cross(Vector(edge[2]) - Vector(edge[0]))
                B.face(edge if n.y * -sy > 0 else edge[::-1], c_frame)
    sx, sw0, sw1, sz0, sz1, sy_ = P['saddle']
    for ex in (-1, 1):
        x = ex * sx; f = [(x - sw0, sz0), (x + sw0, sz0), (x + sw1, sz1), (x - sw1, sz1)]
        B.face([(u, -sy_, v) for u, v in f], c_corner); B.face([(u, sy_, v) for u, v in reversed(f)], c_corner)
        for (u0, v0), (u1, v1) in ((f[1], f[2]), (f[2], f[3]), (f[3], f[0])):
            B.face([(u0, -sy_, v0), (u0, sy_, v0), (u1, sy_, v1), (u1, -sy_, v1)], c_corner)
        if lod == 0:
            st, proud = P['strap']; lathe_x([(r + proud, x - st), (r + proud, x + st)], c_corner)

    # Hatch and valve; corner castings with their holes.
    for k, (x, neck, cap, z0, z1) in enumerate((P['hatch'], P['valve'])):
        if lod == 1 and k:
            continue
        n = ((10, 8), (6, 0))[lod][k]; place = lambda a, b_, c, x=x: (a + x, b_, c)
        B.lathe([(neck, zc + r - 0.04), (neck, z0), (cap, z0), (cap, z1), (0.0, z1)], [c_corner if k else c_body] * 4, n, place=place)
    if lod == 0:
        for ex in (-1, 1):
            for ey in (-1, 1):
                for zs in ((0.0, q), (Z - q, Z)):
                    xs, ys = sorted((ex * X, ex * (X - q))), sorted((ey * Y, ey * (Y - q)))
                    B.box(xs, ys, zs, c_corner, 'xXyYzZ')
                    cx, cy, cz = sum(xs) / 2, sum(ys) / 2, sum(zs) / 2; hw, hh = 0.020, 0.026; ox, oy = ex * (X + 0.0008), ey * (Y + 0.0008)
                    B.box((cx - hw, cx + hw), (oy, oy), (cz - hh, cz + hh), OPENING, 'y' if ey < 0 else 'Y'); B.box((ox, ox), (cy - hw, cy + hw), (cz - hh, cz + hh), OPENING, 'x' if ex < 0 else 'X')
    return B


# ------------------------------------------------------------------ the tall cylinder
def tall_cylinder(lod, body, mark, top=None, pale=False, P=None):
    """The icon's tall gas cylinder (RB_TALL_CYLINDER). The icon draws it stouter than life; the prop
    is a 20 litre cylinder, with only the straight wall made longer. lod 0: every part, gauge and
    lettering. lod 1: plainer, with a blank label and a plain gauge. lod 2: a six-sided outline
    with its label and a stub for the valve."""
    P = dict(P or RB_TALL_CYLINDER); B = Builder(); B.wound = True
    longer = loads.TALL_SHELL / loads.TALL_BODY - P['z_top']; middle = P['split'] * (P['z_top'] + longer) / P['z_top']; up = lambda z: z + longer
    half = (P['band'][1] - P['band'][0]) / 2; z0, z1 = middle - half, middle + half; R = P['R']
    P.update(z_shoulder=up(P['z_shoulder']), z_top=up(P['z_top']), split=middle)
    c_low, c_high, cream, steel, brass = tone(body), tone(top or body), FLAT['cream_print'], tone('cap_steel'), tone('brass')
    wr, w0, w1 = P['wheel'][0], up(P['wheel'][1]), up(P['wheel'][2]); fr, _, f1, fe = P['foot']; nr, n1 = P['neck'][0], up(P['neck'][2])
    line = 0.045 if pale else 0.0               # a pale body's label gets a navy edge, or the two run together
    label = [(R, z0), (R, z0 + line), (R, z1 - line), (R, z1)] if pale else [(R, z0), (R, z1)]
    ink = FLAT['ink_print']; c_label = [ink, cream, ink] if pale else [cream]
    if lod == 2:
        B.lathe([(R + 0.02, 0.0)] + label + [(R, P['z_shoulder'] + 0.10), (nr, n1), (nr * 0.8, w1), (0.0, w1)], [c_low] + c_label + [c_high, c_high, steel, steel], 6)
        return B
    seg = (16, 10)[lod]
    B.lathe([(fr, 0.0), (fr, f1 - (fe if lod == 0 else 0.0))] + ([(fr - fe, f1)] if lod == 0 else []) + [(R - 0.02, f1)], [steel] * (3 if lod == 0 else 2), seg)
    shoulder = rb_tall_profile(P, steps=(5, 2)[lod])[3:]
    B.lathe([(R, f1 - 0.02)] + label + shoulder, [c_low] + c_label + [c_high] * len(shoulder), seg)
    B.lathe([(nr, P['z_top'] - 0.03), (nr, n1), (0.0, n1)], [c_high] * 2, (12, 6)[lod])
    stem = [P['valve'][0], P['valve'][1], P['valve'][2], P['valve'][3]] if lod == 0 else [(P['valve'][1][0], P['valve'][0][1], P['valve'][3][2])]
    for r, a, b in stem:
        B.lathe([(0.0, up(a)), (r, up(a)), (r, up(b)), (0.0, up(b))], [brass] * 3, (8, 5)[lod])
    B.lathe([(0.0, w0), (wr, w0 + 0.02), (wr, w1 - 0.02), (wr - 0.03, w1), (0.0, w1)] if lod == 0 else [(0.0, w0), (wr, w0), (wr, w1), (0.0, w1)], [steel] * (4 if lod == 0 else 3), (12, 7)[lod])
    zo, pipes = P['outlet']; gx, gz, gr, face, depth = P['gauge']; zo, gz = up(zo), up(gz)
    for r, a, b in (pipes if lod == 0 else [(pipes[1][0], 0.0, pipes[1][2])]):
        B.lathe([(r, a), (r, b), (0.0, b)], [brass] * 2, (6, 4)[lod], place=lambda x, y, z: (z, y, zo - x))
    dark = tone('steel_dark')
    B.lathe([(0.0, -depth / 2), (gr, -depth / 2), (gr, depth / 2), (0.0, depth / 2)], [dark] * 3, (14, 8)[lod], place=lambda x, y, z: (gx + x, -z, gz + y))
    dial = lambda lift: (lambda u, v: (gx + u, -depth / 2 - lift, gz + v))
    B.patch([(face * math.cos(2 * math.pi * k / (14, 8)[lod]), face * math.sin(2 * math.pi * k / (14, 8)[lod])) for k in range((14, 8)[lod])], dial(0.008), cream, max_edge=1.0)
    if lod == 1:
        return B
    polar = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
    B.patch(rb_polyline_outline([polar(face * 0.42, 248), polar(face * 0.74, 68)], 0.036), dial(0.016), FLAT['ink_print'], max_edge=1.0)
    su, sw, s0, s1 = P['foot_slots']
    for u in (-su, su):
        B.grid(u - sw / 2, u + sw / 2, [s0, s1], wall_wrap(lambda z: fr, 0.008, ref=fr), OPENING, nu=2)
    mw, mh, _ = P['mark']; wrap = wall_wrap(lambda z: R, 0.012, ref=R)
    texts, lines, thick = rb_cylinder_mark(mark, mw, mh)
    for text, du, dv, w, h in texts:
        for tri in short_triangles(formula(text, w, h), 0.15, axis=0):
            (xa, ya), (xb, yb), (xc, yc) = tri
            B.face([wrap(u + du, v + dv + middle) for u, v in (tri if (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya) > 0 else tri[::-1])], FLAT['ink_print'])
    for pts in lines:                                    # every third point of a curve is enough here
        pts = pts if len(pts) < 5 else pts[:2] + pts[4:-1:3] + pts[-1:]
        B.patch(rb_polyline_outline(pts, thick), lambda u, v: wrap(u, v + middle), FLAT['ink_print'], max_edge=0.15)
    return B


# Size in the world: the width of the bottle's wall, in metres. Real bottles of this form are about
# 0.30 to 0.38 m across; the game's is larger so that a load reads from the camera and tiles the
# pickup's bay (1.60 m wide, 1.10 m between the wheel arches): 0.53 m across the rings puts three
# touching across the bay and two touching between the arches. That makes it 0.66 m tall.
# Owner, 2026-11-30: one layer, ten to a pickup, touching, all facing the same way. Decided for
# Coal Gas; it applies to every good in the same bottle because the size is the same.
GOODS = {good: {'part': gas_bottle, 'wall_width_m': 0.502,
                'load': {'vehicle': 'pickup', 'count': 10, 'rows_from_cab': [3, 2, 2, 3], 'layers': 1},
                'kwargs': {'colours': spec['colours'], 'mark': spec['mark']}}
         for good, spec in list(RB_BOTTLED_GASES.items()) + list(RB_SHIPPING_BOTTLES.items())}


# Canisters and drums (owner, 2026-11-30): about real size, the canister a 5 litre can. Both stand in one layer, and a
# drum travels without the puddle its icon shows. Naphtha, the oil
# fractions and the beaker goods travel in barrels too, and the tube-rack goods in caged cubes.
def chemical_goods():
    out = {}
    for good, (_, part, _, spec) in list(RB_CONTAINER_GOODS.items()) + list(RB_SHIPPING_BARRELS.items()):
        if part == 'rb_can':
            out[good] = {'part': canister, 'wall_width_m': 0.1992, 'shape': 'can', 'kwargs': spec}
        elif part == 'rb_drum':
            out[good] = {'part': steel_drum, 'wall_width_m': loads.DRUM_D / (2 * (RB_DRUM['R'] + RB_DRUM['rim'][1])), 'shape': 'drum', 'kwargs': spec}
    for good, (_, part, _, spec) in RB_CONTAINER_GOODS.items():
        if part == 'rb_iso_tank':               # the bulk prop: 4 m to a unit; 6.1 m long, so it has no pickup load
            out[good + '_iso_tank'] = {'part': iso_tank, 'wall_width_m': 4.0, 'kwargs': {'body': spec['body'], 'formula_text': spec['formula']}}
    for good, spec in RB_CYLINDER_GOODS.items():
        out[good] = {'part': tall_cylinder, 'wall_width_m': loads.TALL_BODY, 'shape': 'tall',
                     'kwargs': {'body': spec['body'], 'top': spec.get('top'), 'pale': spec.get('pale', False), 'mark': {'formula': spec['formula']}}}
    for gas, spec in RB_AIR_GASES.items():
        if spec['grade']:                       # a prop for each gas of Air & Noble Gases; a grade can hold several
            out['air_gas_' + gas] = {'part': tall_cylinder, 'wall_width_m': loads.TALL_BODY, 'shape': 'tall', 'of': {'good': 'air_gas', 'grade': spec['grade'], 'gas': gas},
                                     'kwargs': {'body': spec['body'], 'mark': spec['mark']}}
    for good, spec in RB_SHIPPING_CUBES.items():
        out[good] = {'part': caged_cube, 'wall_width_m': 1.0, 'shape': 'cube', 'kwargs': spec,      # already in metres
                     'looks': {loads.cube_suffix(shown): {'shown': shown} for _, shown in loads.CUBE_FILLS}}
    for spec in (v for v in out.values() if 'shape' in v):
        layout = loads.LAYOUTS[spec['shape']]; pts = layout['positions']()
        spec['load'] = {'vehicle': 'pickup', 'count': len(pts), 'layers': layout['layers'], 'layer_height_m': layout['layer_height'],
                        'positions_m': [[round(x, 4), round(y, 4), layer] for x, y, layer in pts]}
        if spec['shape'] in ('can', 'tall'):
            spec['load']['rows_from_cab'] = [n for _, n in (loads.can_rows if spec['shape'] == 'can' else loads.tall_rows)()]
    return out


GOODS.update(chemical_goods())

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out = Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
    keys = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for good in args[1:]:
        spec = GOODS[good]; looks = spec.get('looks', {'': {}}); report = {'good': good, 'standard': RB_STANDARD_REVISION, 'wall_width_m': spec['wall_width_m'], 'load': spec.get('load'), 'lods': []}
        if 'of' in spec:
            report['of'] = spec['of']
        if 'looks' in spec:
            report['fill'] = {'capacity': loads.CUBE_LITRES, 'unit': 'L', 'empty': 'no prop',
                              'looks': [{'at_least_share': least, 'shown_share': shown, 'prop': good + loads.cube_suffix(shown)} for least, shown in loads.CUBE_FILLS]}
        for look, lod in ((look, lod) for look in looks for lod in (0, 1, 2)):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            tag = look.lstrip('_') + '_lod%d' % lod if look else 'lod%d' % lod
            ob = spec['part'](lod, **spec['kwargs'], **looks[look]).finish('%s_%s' % (good, tag), spec['wall_width_m'])
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            opts = dict(filepath=str(out / ('%s_%s.glb' % (good, tag))), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
            if 'export_vertex_color' in keys:
                opts['export_vertex_color'] = 'MATERIAL'
            bpy.ops.export_scene.gltf(**opts)
            if look:
                continue                        # the report describes the plain prop; the other looks differ only in where the liquid ends
            zs = [v.co.z for v in ob.data.vertices]; xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
            report['lods'].append({'lod': lod, 'triangles': len(ob.data.polygons), 'vertices': len(ob.data.vertices),
                                   'height_m': round(max(zs) - min(zs), 3), 'width_m': round(max(xs) - min(xs), 3), 'depth_m': round(max(ys) - min(ys), 3), 'base_z': round(min(zs), 4),
                                   'bytes': (out / ('%s_%s.glb' % (good, tag))).stat().st_size})
        (out / (good + '_game.json')).write_text(json.dumps(report, indent=2))
        print('GAME', json.dumps(report))
