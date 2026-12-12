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
for path in (RB_ROOT / 'rebirth_standard.py', RB_PARTS_DIR / 'rebirth_parts.py', RB_PARTS_DIR / 'chemical_containers.py', RB_PARTS_DIR / 'tall_cylinders.py', RB_PARTS_DIR / 'metal_stock.py', RB_PARTS_DIR / 'ingots.py', RB_ROOT / 'goods' / 'chemical_containers.py', RB_ROOT / 'goods' / 'metals.py'):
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
        self.sharp_deg = 38.0       # edges that bend further than this are sharp
        self.wound = False          # True: every face was added facing outward, so finish() leaves it alone (thin strips can be turned wrongly)

    def face(self, pts, colour):                                # colour: one for the face, or a list with one for each point
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return
        each = colour if isinstance(colour, list) else [colour] * len(pts)
        for loop, c in zip(f.loops, each):
            loop[self.col] = c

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

    def finish(self, name, scale):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        if not self.wound:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.scale(bm, vec=(scale, scale, scale), verts=bm.verts[:])
        bm.normal_update(); limit = math.radians(self.sharp_deg)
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


# ------------------------------------------------------------------ alloys on pallets
# Each alloy travels as one part from its icon (owner, 2026-11-30), stacked on the same half-size
# Euro pallet. In metres; the front, with its holes and openings, is -Y. `scale` is metres per unit
# of the icon's own measurements. Weights are estimates: kg_m3 is grade 1's metal unless `as_` says
# otherwise (grades are to be sorted out later).
ALLOY_PALLETS = {
    'lightweight_alloy': {'piece': 'tubes', 'scale': 0.100, 'long': 0.57, 'grid': (5, 3), 'kg_m3': 2700, 'as_': 'aluminium'},
    'durable_alloy': {'piece': 'triangles', 'scale': 0.398, 'at': 0.190, 'high': 3, 'kg_m3': 7850, 'as_': 'steel'},
    'conductive_alloy': {'piece': 'sandwiches', 'scale': 0.178, 'at': 0.130, 'high': 1, 'kg_m3': (8960, 2700), 'as_': 'copper and aluminium'},
    'magnetic_core': {'piece': 'cores', 'scale': 0.185, 'grid': (3, 2), 'pitch': (0.210, 0.170), 'kg_m3': 7650, 'as_': 'silicon steel'},
    'flexible_alloy': {'piece': 'bellows', 'scale': 0.400, 'rows': (5, 4), 'wall': 0.002, 'kg_m3': 8250, 'as_': 'beryllium-copper, 2 mm walls'},
    'high_temperature_alloy': {'piece': 'vanes', 'scale': 0.213, 'grid': (3, 2), 'pitch': (0.235, 0.245), 'solid': 0.40, 'kg_m3': 8200, 'as_': 'nickel alloy, blades 40% solid (they are hollow for cooling)'},
}


def shade_of(name, i):
    return lin(RB_PALETTE[name]['ramp'][i])


def sheen_at(name, table, k):
    """The sheen's colour over a material's mid tone, k of the way through `table`; the plain tone outside it."""
    base = RB_PALETTE[name]['ramp'][1]
    if not 0.0 <= k <= 1.0:
        return lin(base)
    (k0, a), (k1, b) = next(((p, q) for p, q in zip(table, table[1:]) if k <= q[0]), (table[-2], table[-1])); f = (k - k0) / (k1 - k0)
    fade = RB_SHEEN_STRENGTH * min(1.0, k / 0.08, (1.0 - k) / 0.08)
    return lin(tuple(x + (u + (v - u) * f - x) * fade for x, u, v in zip(base, a, b)))


def along_y(B, loop, ys, colour, caps=(True, True), cap_colour=None):
    """A solid with the same outline all along Y. `loop` = (x, z), anticlockwise seen from the front;
    colour(y) or one colour."""
    tint = colour if callable(colour) else (lambda y: colour)
    for y0, y1 in zip(ys, ys[1:]):
        a, b = tint(y0), tint(y1)
        for (x0, z0), (x1, z1) in zip(loop, loop[1:] + loop[:1]):
            B.face([(x0, y0, z0), (x0, y1, z0), (x1, y1, z1), (x1, y0, z1)], [a, b, b, a])
    for on, y, pts in ((caps[0], ys[0], loop), (caps[1], ys[-1], loop[::-1])):
        if on:
            B.face([(x, y, z) for x, z in pts], cap_colour or tint(y))


def upright(B, loop, z0, z1, colour, inset0=None, inset1=None, top=None):
    """Upright walls between two matching outlines (anticlockwise from above), and a lid if `top`."""
    low, high = inset0 or loop, inset1 or loop
    for (a, b), (c, d) in zip(zip(low, low[1:] + low[:1]), zip(high, high[1:] + high[:1])):
        B.face([(*a, z0), (*b, z0), (*d, z1), (*c, z1)], colour)
    if top:
        B.face([(*p, z1) for p in high], top)


def bevelled(x0, x1, z0, z1, c):
    return [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]


def wooden_pallet(B, lod):
    """Returns the height of its deck."""
    hx, hy, top = loads.PALLET_W / 2, loads.PALLET_D / 2, loads.PALLET_H; wood, dark = shade_of('pallet_wood', 1), shade_of('pallet_wood', 0)
    if lod == 2:
        B.box((-hx, hx), (-hy, hy), (0.0, top), wood, 'xXyYZ')
        return top
    if lod == 1:
        B.box((-hx, hx), (-hy, hy), (0.100, top), wood, 'xXyYzZ')
        for x in (-hx + 0.05, 0.0, hx - 0.05):
            B.box((x - 0.05, x + 0.05), (-hy, hy), (0.0, 0.100), dark, 'xXyY')
        return top
    boards = 5; gap = 0.028; w = (2 * hy - gap * (boards - 1)) / boards
    for k in range(boards):
        y = -hy + k * (w + gap); B.box((-hx, hx), (y, y + w), (0.122, top), wood, 'xXyYZz')
    for x in (-hx + 0.05, 0.0, hx - 0.05):
        B.box((x - 0.05, x + 0.05), (-hy, hy), (0.100, 0.122), dark, 'xXyYZz'); B.box((x - 0.05, x + 0.05), (-hy, hy), (0.0, 0.022), dark, 'xXyYZ')
        for y in (-hy + 0.05, 0.0, hy - 0.05):
            B.box((x - 0.05, x + 0.05), (y - 0.05, y + 0.05), (0.022, 0.100), dark, 'xXyY')
    return top


def strap(B, path, y, wide=0.026):
    """A steel strap `wide` across at y, along `path`: (x, z) points up the left side, over the top and down the right."""
    c = tone('steel_dark'); a, b = y - wide / 2, y + wide / 2
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        B.face([(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)], c)


def strap_over(B, x0, x1, y, z0, z1, wide=0.026, corner=0.0, off=0.002):
    """A strap over something with square corners, or round ones of radius `corner`."""
    x0, x1, z1 = x0 - off, x1 + off, z1 + off; arc = lambda cx, t0: [(cx + corner * math.cos(math.radians(t0 - 30 * k)), z1 - corner + corner * math.sin(math.radians(t0 - 30 * k))) for k in range(4)]
    strap(B, [(x0, z0)] + (arc(x0 + corner, 180) + arc(x1 - corner, 90) if corner else [(x0, z1), (x1, z1)]) + [(x1, z0)], y, wide)


def tubes(B, lod, z, S):
    """Hollow square sections, open ends to the front."""
    T = RB_LIGHTWEIGHT['tube']; w, wall = S['scale'], T['wall'] * S['scale']; nx, nz = S['grid']; y0, y1 = -S['long'] / 2, S['long'] / 2; name = 'alloy_grey'
    table = [(k / (len(RB_SHEEN) - 1), c) for k, c in enumerate(RB_SHEEN)]; span = (y0 + 0.50 * S['long'], y1 - 0.02)
    tint = lambda y: sheen_at(name, table, (y - span[0]) / (span[1] - span[0])); seams = [span[0] + (span[1] - span[0]) * q for q in ((0, 0.10, 0.40, 0.70, 1) if lod == 0 else (0, 0.10, 0.5, 1))]
    ys = [y0] + seams + [y1]; half = nx * w / 2
    if lod:
        along_y(B, [(-half, z), (half, z), (half, z + nz * w), (-half, z + nz * w)], ys if lod == 1 else [y0, y1], tint if lod == 1 else shade_of(name, 1), cap_colour=shade_of(name, 2))
    for i in range(nx):
        for k in range(nz):
            x, zz = -half + i * w, z + k * w; hole = [(x + wall, zz + wall), (x + w - wall, zz + wall), (x + w - wall, zz + w - wall), (x + wall, zz + w - wall)]
            if lod:
                for y, pts in ((y0 - 0.003, hole), (y1 + 0.003, hole[::-1])):
                    B.face([(a, y, b) for a, b in pts], INSIDE)
                continue
            e = 0.0006; outer = bevelled(x + e, x + w - e, zz + e, zz + w - e, 0.010); along_y(B, outer, ys, tint, caps=(False, False))
            for y, deep, turn in ((y0, y0 + 0.10, False), (y1, y1 - 0.10, True)):
                flip = (lambda pts: pts[::-1]) if turn else (lambda pts: pts); light = shade_of(name, 2)
                for q in range(4):                              # the cut end, then a little way into the bore
                    a, b = outer[2 * q], outer[(2 * q + 1) % 8]; c, d, nxt = hole[(q + 1) % 4], hole[q], outer[(2 * q + 2) % 8]
                    B.face(flip([(*[a[0]], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (d[0], y, d[1])]), light); B.face(flip([(b[0], y, b[1]), (nxt[0], y, nxt[1]), (c[0], y, c[1])]), light)
                    B.face(flip([(d[0], y, d[1]), (c[0], y, c[1]), (c[0], deep, c[1]), (d[0], deep, d[1])]), INSIDE)
                B.face(flip([(a, deep, b) for a, b in hole]), OPENING)
    if lod == 0:
        for y in (-S['long'] * 0.26, S['long'] * 0.26):
            strap_over(B, -half, half, y, z, z + nz * w)
    area = w ** 2 - (w - 2 * wall) ** 2
    return nx * nz, area * S['long'] * S['kg_m3']


def triangles(B, lod, z, S):
    """Two stacks of triangular inserts, their flat points to the front."""
    I, k = RB_DURABLE['insert'], S['scale']; thick = I['z'][3] * k; name = 'alloy_carbide'; face, side, light = shade_of(name, 2), shade_of(name, 1), lin((190, 193, 200))
    mid = I['middle']
    base = rb_insert_loop(I, 0.0, n=6); keep = [base.index(q) for q in simplify(base, (0.004, 0.012, 0.030)[lod])]; pick = lambda inset: [((x - mid[0]) * k, (y - mid[1]) * k) for x, y in (rb_insert_loop(I, inset, n=6)[q] for q in keep)]
    full = pick(0.0); area = lambda pts: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
    turn = (lambda pts: pts[::-1]) if area(full) < 0 else (lambda pts: pts); cut = pick(0.016); shallow = 0.016 * k
    shift = -(max(y for _, y in full) + min(y for _, y in full)) / 2      # centred front to back
    for sx in (-1, 1):
        at = lambda pts: turn([(x + sx * S['at'], y + shift) for x, y in pts]); zs = z
        if lod == 2:
            upright(B, at(full), z, z + S['high'] * thick, side, top=face)
        for n in range(S['high'] if lod < 2 else 0):
            last = n == S['high'] - 1; z1 = zs + thick
            if lod == 0:
                upright(B, at(full), zs, zs + shallow, side, inset0=at(cut)); upright(B, at(full), zs + shallow, z1 - shallow, side); upright(B, at(full), z1 - shallow, z1, light, inset1=at(cut), top=face if last else None)
            else:
                upright(B, at(full), zs, z1 - 0.010, side); upright(B, at(full), z1 - 0.010, z1, light, top=face if last else None)
            zs = z1
        if lod < 2:
            r, sides = I['hole'] * k, (14, 8)[lod]; B.face([(sx * S['at'] + r * math.cos(2 * math.pi * q / sides), shift + r * math.sin(2 * math.pi * q / sides), z + S['high'] * thick + 0.0015) for q in range(sides)], OPENING)
    if lod == 0:
        back = max(y for _, y in full) - 0.052                  # in front of the round corners, clear of the hole
        wide = max(x0 + (x1 - x0) * (back - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(full, full[1:] + full[:1]) if min(y0, y1) <= back <= max(y0, y1) and y0 != y1)
        for sx in (-1, 1):
            strap_over(B, sx * S['at'] - wide, sx * S['at'] + wide, back + shift, z, z + S['high'] * thick, wide=0.022)
    solid = abs(area([((x - mid[0]) * k, (y - mid[1]) * k) for x, y in rb_insert_loop(I, 0.0)])) - math.pi * (I['hole'] * k) ** 2
    return 2 * S['high'], solid * thick * S['kg_m3']


def sandwiches(B, lod, z, S):
    """Sandwiches side by side: a copper bar on a grey one, its bolt hole to the front."""
    C, k = RB_CONDUCTIVE['copper'], S['scale']; w, long, thick = ((C[a][1] - C[a][0]) * k for a in 'xyz'); hx, hy, hr = (C['hole'][0] - C['x'][0]) * k - w / 2, C['hole'][1] * k - long / 2, C['hole'][2] * k
    (s0, s1) = RB_CONDUCTIVE['sheen'][0]; table = RB_CONDUCTIVE['sheen_colours']; g = RB_CONDUCTIVE['grey']['y']; scale_y = long / (g[1] - g[0])
    tint = lambda y: sheen_at('alloy_silver', table, ((y + long / 2) / scale_y + g[0] - s0) / (s1 - s0)); seam = [(s0 + (s1 - s0) * q - g[0]) * scale_y - long / 2 for q in (0, 0.08, 0.25, 0.42, 0.6, 0.78, 0.92, 1)]
    for sx in (-1, 1):
        x = sx * S['at']; zz = z
        for n in range(2 * S['high']):
            copper = n % 2 == 1; e = 0.0 if copper else 0.002; loop = bevelled(x - w / 2 + e, x + w / 2 - e, zz, zz + thick, 0.004) if lod == 0 else [(x - w / 2, zz), (x + w / 2, zz), (x + w / 2, zz + thick), (x - w / 2, zz + thick)]
            ys = [-long / 2, long / 2] if copper or lod == 2 else [-long / 2] + [q for q in (seam if lod == 0 else seam[::2] + seam[-1:]) if -long / 2 < q < long / 2 - 1e-6] + [long / 2]
            along_y(B, loop, ys, shade_of('alloy_copper', 1) if copper else (tint if lod < 2 else shade_of('alloy_silver', 1)), cap_colour=None if copper else shade_of('alloy_silver', 1)); zz += thick
        sides = (16, 8, 4)[lod]; B.face([(x + hx + hr * math.cos(2 * math.pi * q / sides), hy + hr * math.sin(2 * math.pi * q / sides), zz + 0.0015) for q in range(sides)], OPENING)
    if lod == 0:
        for x in (-S['at'], S['at']):
            for y in (0.0, 0.34 * long):
                strap_over(B, x - w / 2, x + w / 2, y, z, z + 2 * S['high'] * thick, wide=0.022)
    bar = w * long * thick; hole = math.pi * hr ** 2 * thick
    return 2 * S['high'], (bar - hole) * S['kg_m3'][0] + bar * S['kg_m3'][1]


def cores(B, lod, z, S):
    """Closed wound cores, standing, their windows to the front."""
    C, k = RB_MAGNETIC['closed'], S['scale']; w, d, h = ((C[a][1] - C[a][0]) * k for a in 'xyz'); th, r = C['thick'] * k, C['round'] * k; name = 'alloy_core'; nx, ny = S['grid']; px, py = S['pitch']
    steps = (4, 2, 1)[lod]; table = RB_MAGNETIC['sheen_colours']; s0, s1 = RB_MAGNETIC['sheen'][0]; flat = w - 2 * r; bend = r * math.pi / 2

    def ring(x, zz, inset):                                     # anticlockwise from the front, starting on the right
        rr = max(r - inset, 0.002); hx, hz = w / 2 - inset, h / 2 - inset; out = []
        for cx, cz, a0 in ((hx - rr, hz - rr, 0), (-hx + rr, hz - rr, 90), (-hx + rr, -hz + rr, 180), (hx - rr, -hz + rr, 270)):
            out += [(x + cx + rr * math.cos(math.radians(a0 + 90 * q / steps)), zz + cz + rr * math.sin(math.radians(a0 + 90 * q / steps))) for q in range(steps + 1)]
            if a0 == 0:                                         # one more point along the top, where the sheen fades out
                out.append((x + w / 2 - r - flat * 0.5, zz + hz))
        return out

    def tint(q, x, zz):                                         # how far round the outside from where the top starts, as on the icon
        u, v = q[0] - x + w / 2, q[1] - zz + h / 2
        if v > h - r and u > w - r:
            s_ = flat + r * math.atan2(u - (w - r), v - (h - r))
        elif u > w - r:
            s_ = flat + bend + (h - r - v) if v >= r else 1e3
        else:
            s_ = u - r if v > h / 2 else 1e3
        return sheen_at(name, table, (s_ / k - s0) / (s1 - s0))
    grooves = (0.0, 0.36, 0.43, 0.68, 0.75, 1.0) if lod == 0 else (0.0, 1.0)
    for i in range(nx):
        for j in range(ny):
            x, y, zz = (i - (nx - 1) / 2) * px, (j - (ny - 1) / 2) * py, z + h / 2; y0, y1 = y - d / 2, y + d / 2; outer, inner = ring(x, zz, 0.0), ring(x, zz, th)
            if lod == 2:                                        # solid, with its window painted on
                along_y(B, outer, [y0, y1], shade_of(name, 1), cap_colour=shade_of(name, 2)); ix, iz = w / 2 - th, h / 2 - th
                for yy, pts in ((y0 - 0.004, [(-ix, -iz), (ix, -iz), (ix, iz), (-ix, iz)]), (y1 + 0.004, [(ix, -iz), (-ix, -iz), (-ix, iz), (ix, iz)])):
                    B.face([(x + u, yy, zz + v) for u, v in pts], OPENING)
                continue
            for a, b in zip(outer, outer[1:] + outer[:1]):
                ca, cb = tint(a, x, zz), tint(b, x, zz)
                B.face([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], [ca, ca, cb, cb])
            for a, b in zip(inner, inner[1:] + inner[:1]):
                B.face([(b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), (a[0], y0, a[1])], shade_of(name, 0))
            for n, (g0, g1) in enumerate(zip(grooves, grooves[1:])):
                lo, hi = ring(x, zz, th * g0), ring(x, zz, th * g1); c = INSIDE if n % 2 else shade_of(name, 2)
                for (a, b), (e, f) in zip(zip(lo, lo[1:] + lo[:1]), zip(hi, hi[1:] + hi[:1])):
                    B.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (f[0], y0, f[1]), (e[0], y0, e[1])], c); B.face([(e[0], y1, e[1]), (f[0], y1, f[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], c)
    if lod == 0:
        reach = (nx - 1) / 2 * px + w / 2
        for j in range(ny):
            strap_over(B, -reach, reach, (j - (ny - 1) / 2) * py, z, z + h, wide=0.020, corner=r)
    rounded = lambda a, b, q: a * b - (4 - math.pi) * q ** 2
    return nx * ny, (rounded(w, h, r) - rounded(w - 2 * th, h - 2 * th, r - th)) * d * S['kg_m3']


def bellows_stack(B, lod, z, S):
    """Straight bellows lying in two rows, their mouths to the front, held by wooden chocks and straps."""
    W, k = RB_FLEXIBLE['bellows'], S['scale']; ro, ri = (q * k for q in W['r']); end, re, lip, rl = (q * k for q in W['end']); pts = rb_smooth(W['path'], 12); long = sum((b - a).length for a, b in zip(pts, pts[1:])) * k
    name = 'alloy_joint'; mid, light, low = (shade_of(name, q) for q in (1, 2, 0)); ribs = (W['ribs'], 4, 0)[lod]; seg = (10, 6, 6)[lod]; bore = rl * 0.74; pitch = (long - 2 * end) / max(ribs, 1)
    if lod == 0:                                                # each rib: up, a rounded crest, down to the next groove
        profile, cols = [(0.0, 0.0), (bore, 0.0), (rl, 0.0), (rl, lip), (ri, end)], [OPENING, light, mid, low]
        for q in range(ribs):
            profile += [(ro, end + pitch * (q + 0.28)), (ro, end + pitch * (q + 0.72)), (ri, end + pitch * (q + 1))]; cols += [low, light, low]
        profile += [(rl, long - lip), (rl, long), (bore, long), (0.0, long)]; cols += [low, mid, light, OPENING]
    elif lod == 1:
        profile, cols = [(0.0, 0.0), (bore, 0.0), (ri, 0.0), (ri, end)], [OPENING, light, mid]
        for q in range(ribs):
            profile += [(ro, end + pitch * (q + 0.5)), (ri, end + pitch * (q + 1))]; cols += [low, light]
        profile += [(ri, long), (bore, long), (0.0, long)]; cols += [mid, light, OPENING]
    else:
        profile, cols = [(0.0, 0.0), (ro, 0.0), (ro, long), (0.0, long)], [OPENING, mid, OPENING]
    rest = max(ro, rl); gap = 2 * rest + 0.002; rise = gap * math.sqrt(3) / 2; count = 0
    for row, n in enumerate(S['rows']):
        for q in range(n):
            x, zz = (q - (n - 1) / 2) * gap, z + rest + row * rise; count += 1
            B.lathe(profile, cols, seg, place=lambda a, b, c, x=x, zz=zz: (x + a, c - long / 2, zz - b))
    reach = (S['rows'][0] - 1) / 2 * gap; wood = shade_of('pallet_wood', 0)
    if lod < 2:
        for sx in (-1, 1):                                      # a chock under the curve of each outside one
            for y in (-long * 0.28, long * 0.28):
                tri = [(sx * (reach + rest * 0.42), z), (sx * (reach + rest * 1.02), z), (sx * (reach + rest * 0.98), z + rest * 0.55)]
                along_y(B, tri if sx > 0 else [tri[1], tri[0], tri[2]], [y - 0.03, y + 0.03], wood)
    if lod == 0:                                                # two straps over the stack, from the deck, resting on it
        top = (S['rows'][1] - 1) / 2 * gap; zt = z + rest + rise; arc = lambda cx, cz, a0, a1: [(cx + (rest + 0.002) * math.cos(math.radians(a0 + (a1 - a0) * q / 3)), cz + (rest + 0.002) * math.sin(math.radians(a0 + (a1 - a0) * q / 3))) for q in range(4)]
        path = [(-reach - rest - 0.002, z)] + arc(-reach, z + rest, 180, 150) + arc(-top, zt, 150, 90) + arc(top, zt, 90, 30) + arc(reach, z + rest, 30, 0) + [(reach + rest + 0.002, z)]
        for y in (-long * 0.18, long * 0.18):
            strap(B, path, y, wide=0.022)
    sheet = 2 * math.pi * (ro + ri) / 2 * math.hypot(ro - ri, (long - 2 * end) / W['ribs'] / 2) * 2 * W['ribs'] + 2 * math.pi * re * 2 * end
    return count, sheet * S['wall'] * S['kg_m3']


def vanes(B, lod, z, S):
    """Turbine vanes standing on their blocks, turned as on the icon."""
    k = S['scale']; bx, by, bz = RB_HOT['block']; view = RB_VIEWS['vane']; yaw = math.radians(view['yaw']); name = 'alloy_hot'
    ends, half, on_vane, _ = rb_vane_surface(RB_HOT, Vector((math.cos(yaw), math.sin(yaw), 0.0)), math.cos(math.radians(view['elevation'])))
    c0, c1 = RB_HOT['sheen_curves']; table = RB_HOT['sheen_colours']; level = lambda curve, u: next(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(curve, curve[1:]) if u <= b[0] + 1e-9)
    tint = lambda u, v: sheen_at(name, table, (v - level(c0, u)) / (level(c1, u) - level(c0, u)))
    us, vv = (((0.0, 0.25, 0.55, 0.82, 0.96, 1.0), (1.0, 0.62, 0.50, 0.40, 0.30, 0.20, 0.10, 0.0)), ((0.0, 0.5, 0.9, 1.0), (1.0, 0.60, 0.40, 0.20, 0.0)), ((0.0, 0.8, 1.0), (1.0, 0.0)))[lod]
    around = [(u, -1) for u in us] + [(u, 1) for u in us[-2:0:-1]]; nx, ny = S['grid']; px, py = S['pitch']
    loop = [on_vane(u, 0.0, f) for u, f in around]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(loop, loop[1:] + loop[:1])) < 0:
        around.reverse()                                        # anticlockwise from above
    for i in range(nx):
        for j in range(ny):
            ox, oy = (i - (nx - 1) / 2) * px, (j - (ny - 1) / 2) * py
            put = lambda q: (ox + (q[0] - bx / 2) * k, oy + (q[1] - by / 2) * k, z + q[2] * k)
            B.box((ox - bx / 2 * k, ox + bx / 2 * k), (oy - by / 2 * k, oy + by / 2 * k), (z, z + bz * k), shade_of(name, 1), 'xXyYZ')
            for v0, v1 in zip(vv, vv[1:]):
                for (u0, f0), (u1, f1) in zip(around, around[1:] + around[:1]):
                    B.face([put(on_vane(u0, 1 - v0, f0)), put(on_vane(u1, 1 - v0, f1)), put(on_vane(u1, 1 - v1, f1)), put(on_vane(u0, 1 - v1, f0))],
                           [tint(u0, v0), tint(u1, v0), tint(u1, v1), tint(u0, v1)] if lod < 2 else [shade_of(name, 1)] * 2 + [tint(u1, 0.16), tint(u0, 0.30)])
            B.face([put(on_vane(u, 1.0, f)) for u, f in around], shade_of(name, 2))
    if lod == 0:                                                # a strap round the blocks
        hx, hy = (nx - 1) / 2 * px + bx / 2 * k + 0.002, (ny - 1) / 2 * py + by / 2 * k + 0.002
        upright(B, [(hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)], z + bz * k * 0.25, z + bz * k * 0.75, tone('steel_dark'))
    blade = 0.0; n = 60
    for q in range(n):                                          # slice by slice: an aerofoil's area is about 0.685 x thickness x width squared
        (a0, b0), (a1, b1) = ends(q / n), ends((q + 1) / n); wide = ((b0 - a0).xy.length + (b1 - a1).xy.length) / 2
        blade += 0.685 * RB_HOT['section'][1] * wide ** 2 * ((a1.z + b1.z) - (a0.z + b0.z)) / 2
    return nx * ny, (bx * by * bz + blade * S['solid']) * k ** 3 * S['kg_m3']


PALLET_PIECES = {'tubes': tubes, 'triangles': triangles, 'sandwiches': sandwiches, 'cores': cores, 'bellows': bellows_stack, 'vanes': vanes}


def alloy_pallet(lod, good):
    B = Builder(); B.wound = True; S = ALLOY_PALLETS[good]
    count, each = PALLET_PIECES[S['piece']](B, lod, wooden_pallet(B, lod), S)
    B.weight = {'pieces': count, 'piece_kg': round(each, 1), 'pallet_kg': loads.PALLET_KG, 'total_kg': round(count * each + loads.PALLET_KG, 1), 'estimated_as': S['as_']}
    assert B.weight['total_kg'] <= loads.PALLET_MAX_KG, (good, B.weight)
    return B


# ------------------------------------------------------------------ plain metals on pallets
# Each metal travels as the ingots, slabs or bars of its icon, on the alloys' pallet. What its icon
# shows beside them (Lead's plate and pipe, Aluminium's billet, Silver's spoon and necklace, Gold's watch) stays on
# the icon. `scale` is metres per unit of the icon's own measurements; `at` is where each stack is, in metres; `straps` is how
# far along each stack its straps are, in the icon's units. A heavy metal makes a small load.
METAL_PALLETS = {
    'copper': {'stack': 'pyramid', 'scale': 0.1015, 'at': [(x, y) for x in (-0.160, 0.160) for y in (-0.130, 0.130)], 'straps': (0.0,), 'kg_m3': 8960},
    'tin': {'stack': 'pyramid', 'scale': 0.1085, 'at': [(x, y) for x in (-0.170, 0.170) for y in (-0.137, 0.137)], 'straps': (0.0,), 'kg_m3': 7310},
    'zinc': {'stack': 'steps', 'scale': 0.2250, 'at': [(-0.165, 0.0), (0.165, 0.0)], 'straps': (-0.36, 0.56), 'kg_m3': 7140},
    'titanium': {'stack': 'notched', 'scale': 0.1970, 'at': [(0.0, 0.0)], 'straps': (-0.90, 0.90), 'kg_m3': 4506},
    'lead': {'stack': 'slabs', 'scale': 0.1350, 'across': 4, 'apart': 1.15, 'at': [(0.0, 0.0)], 'straps': (-0.70, 0.70), 'kg_m3': 11340},
    'aluminium': {'stack': 'crossed', 'scale': 0.1680, 'at': [(0.0, 0.0)], 'straps': (-0.94, 0.94), 'kg_m3': 2700},
    'silver': {'stack': 'bars', 'scale': 0.1270, 'across': 3, 'apart': 1.50, 'at': [(0.0, 0.0)], 'straps': (-0.78, 0.78), 'kg_m3': 10490},
    'gold': {'stack': 'crossed_bars', 'scale': 0.0870, 'at': [(0.0, 0.0)], 'straps': (-0.5, 0.5), 'kg_m3': 19320},
}


def mixed(a, b, k):
    return lin(tuple(x + (y - x) * k for x, y in zip(a, b)))


def cast_piece(B, lod, levels, radius, put, colours):
    """A cast piece through rectangles (width, length, height), from the foot up, without its
    underside. put(point) places it; colours = its top, its sides and its upper edges. Near to, its edges are cut off."""
    n = len(levels) - 1; top, side, edge = colours; bm = bmesh.new()
    vs = [bm.verts.new((sx * w / 2, sy * l / 2, z)) for w, l, z in levels for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f in [(3, 2, 1, 0), tuple(4 * n + i for i in range(4))] + [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(n) for i in range(4)]:
        bm.faces.new([vs[i] for i in f])
    bm.normal_update(); flat = [f.normal.copy() for f in bm.faces]; high = levels[-1][2]
    if lod == 0:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if any(v.co.z > 1e-9 for v in e.verts)], offset=radius, offset_type='OFFSET', segments=1, affect='EDGES', clamp_overlap=True); bm.normal_update()
    for f in bm.faces:
        if f.normal.z < -0.9:
            continue
        cut = max(q.dot(f.normal) for q in flat) < 0.9995; zs = [v.co.z for v in f.verts]
        B.face([put(v.co) for v in f.verts], edge if cut and max(zs) > high - 1e-5 else top if f.normal.z > 0.9 else side)
    bm.free()


def piece_faces(levels):
    """The corners of a piece's top, near end and two long sides, in the order the icon's marks use.
    `lip` is the right side of its upper step."""
    c = [Vector((sx * w / 2, sy * l / 2, z)) for w, l, z in levels for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = len(c) - 4
    return {'top': (c[t], c[t + 1], c[t + 2], c[t + 3]), 'lip': (c[t + 1], c[t + 2], c[t - 2], c[t - 3]), 'end': (c[4], c[5], c[1], c[0]), 'side': (c[5], c[6], c[2], c[1]), 'left': (c[4], c[7], c[3], c[0])}


def face_mark(B, corners, outline, put, colour, lift, radius):
    """A mark on a piece's flat face, its outline in the face's own shares. It stops where the edges are cut off."""
    a, b, _, d = corners; mu, mv = radius * 1.1 / (b - a).length, radius * 1.1 / (d - a).length
    outline = [(min(max(u, mu), 1 - mu), max(v, mv) if colour is OPENING else min(max(v, mv), 1 - mv)) for u, v in outline]; share = rb_quad(*corners); n = (b - a).cross(d - a).normalized(); out = n if n.dot(sum(corners, Vector()) / 4 - Vector((0, 0, 0.5 * max(q.z for q in corners)))) > 0 else -n
    sign = 1 if out.dot(n) > 0 else -1
    B.patch([(u, v * sign) for u, v in outline], lambda u, v: put(share(u, v * sign) + out * lift), colour, max_edge=9.0)


def strap_path(pts, deck, off=0.002):
    """A strap pulled tight over the points (x, z): up from the deck, over them and back down."""
    lo, hi = min(x for x, _ in pts), max(x for x, _ in pts); path = []
    for p in sorted(set(pts) | {(lo, deck)}):
        while len(path) > 1 and (path[-1][0] - path[-2][0]) * (p[1] - path[-2][1]) - (path[-1][1] - path[-2][1]) * (p[0] - path[-2][0]) >= -1e-9:
            path.pop()
        path.append(p)
    path = [q for q in path if q[1] > deck + 1e-6]; mid = (lo + hi) / 2
    return [(lo - off, deck)] + [(x + (off if x > mid else -off), z + off) for x, z in path] + [(hi + off, deck)]


def metal_tones(good):
    """Its top and its sides. They are darker than its icon's, because the game's light brightens them."""
    shade, middle, _ = RB_PALETTE[RB_METAL_GOODS[good]['metal']]['ramp']
    return middle, tuple((a + b) / 2 for a, b in zip(shade, middle))


def metal_stack(good, S):
    """What one stack holds, in the icon's units: [(levels, radius, (x, y, z), turned a quarter, its marks)].
    marks = [(face, outline, colour, the furthest level that shows it, its layer)]."""
    spec = RB_METAL_GOODS[good]; top, side = metal_tones(good); cream = RB_FLAT['cream_print']; pale = mixed(top, RB_PALE_RGB, 0.55); kind = S['stack']
    plain = lambda P: ((*P['foot'], 0.0), (*P['top'], P['high']))
    if kind == 'pyramid':
        I = RB_INGOT; marks = [('top', ((0.0, 0.0), (0.48, 0.0), (0.0, 0.72)), mixed(top, cream, 0.45), 0, 0), ('end', RB_INGOT_SHINE['end'], mixed(side, cream, 0.45), 0, 0)]      # its highlights, simpler than the icon's
        return [(plain(I), I['round'], at, False, marks) for at in ((-0.5, 0.0, 0.0), (0.5, 0.0, 0.0), (0.0, 0.0, I['high']))]
    if kind == 'steps':
        out = []
        for name, at in (('lower', (-RB_ZINC['at'][0] / 2, -RB_ZINC['at'][1] / 2, 0.0)), ('upper', (RB_ZINC['at'][0] / 2, RB_ZINC['at'][1] / 2, RB_ZINC['lower']['high']))):
            P = RB_ZINC[name]; x, r, _ = P['notch']; wide = lambda z: P['foot'][0] + (P['top'][0] - P['foot'][0]) * z / P['high']
            hole = [((x + r * math.cos(math.pi * k / 8)) / wide(r * math.sin(math.pi * k / 8)) + 0.5, 1 - r * math.sin(math.pi * k / 8) / P['high']) for k in range(9)]
            out.append((plain(P), P['round'] * 0.6, at, False, [('end', hole, OPENING, 1, 0)] + ([('top', b, pale, 1, 0) for b in RB_ZINC_BANDS] if name == 'upper' else [])))
        return out
    if kind == 'notched':
        T = RB_TITANIUM; (fw, fl, _), (sw, sl, sh), _ = T['levels']; (n0, n1), nh = T['notch']; ys, (a0, a1) = T['across']
        cut = lambda mid, w0, w1, l0, l1: [(0.5 + (mid + a) / (l0 + (l1 - l0) * z / sh), 1 - z / sh) for a, z in ((-w0, 0.0), (w0, 0.0), (w1, nh), (-w1, nh))]
        marks = [('end', cut(0.0, n0, n1, fw, sw), OPENING, 1, 1)] + [(f, cut(y, a0, a1, fl, sl), OPENING, 1, 1) for f in ('side', 'left') for y in ys]
        # The sheen, on one ingot as on the icon: slanted bands over its top and down its right side.
        table = T['sheen_over_colours']; bands = 7; sheen = []
        for q in range(bands):
            mid = (q + 0.5) / bands; (k0, a), (k1, b) = next((u, v) for u, v in zip(table, table[1:]) if mid <= v[0]); rgb = tuple(x + (y - x) * (mid - k0) / (k1 - k0) for x, y in zip(a, b))
            strength = T['sheen_strength'] * min(1.0, 0.45 * (q + 1), 0.45 * (bands - q)); v0, v1 = (0.36 + 0.40 * w / bands for w in (q, q + 1))
            sheen += [('top', [(0.0, v0 - 0.06), (1.0, v0), (1.0, v1), (0.0, v1 - 0.06)], mixed(top, rgb, strength), 1, 0), ('lip', [(v0, 0.0), (v1, 0.0), (v1 + 0.02, 1.0), (v0 + 0.02, 1.0)], mixed(side, rgb, strength), 1, 0),
                      ('side', [(v0 + 0.02, 0.0), (v1 + 0.02, 0.0), (v1 + 0.08, 1.0), (v0 + 0.08, 1.0)], mixed(side, rgb, strength), 1, 0)]
        return [(T['levels'], T['round'], ((q - 1) * T['spread'], 0.0, 0.0), False, marks + (sheen if q == 2 else [])) for q in range(3)]
    if kind == 'slabs':
        w, l, h = RB_LEAD['slab']; faint = mixed(top, RB_LEAD['edge_dim'], 0.40)
        marks = [('top', [(0.0, v), (1.0, v + 0.10), (1.0, v + wide + 0.10), (0.0, v + wide)], faint, 0, 0) for v, wide in ((0.36, 0.09), (0.49, 0.03))]
        return [(((w, l, 0.0), (w, l, h)), RB_LEAD['round'], ((q - (S['across'] - 1) / 2) * S['apart'], 0.0, 0.0), False, marks) for q in range(S['across'])]
    if kind == 'crossed':
        A = RB_ALUMINIUM; low, up = A['lower'], A['upper']; turned = {'foot': up['foot'][::-1], 'top': up['top'][::-1], 'high': up['high']}; light = mixed(top, RB_PALE_RGB, 0.65)
        out = [(plain(low), low['round'], ((k - 1) * A['lower_apart'], 0.0, 0.0), False, [('end', A['glint'], light, 0, 0)]) for k in range(3)]
        across = [[(v, 1 - u) for u, v in b] for b in A['bands']]      # an upper ingot is turned, so its marks are too
        return out + [(plain(turned), up['round'], (0.0, (k - 1) * A['upper_apart'], low['high']), True, [('top', b, light, 1, 0) for b in across]) for k in range(3)]
    I, o = RB_BAR['size'], spec['options']; glow = o['glow']; warm, side_warm = o.get('warm', glow), o.get('side_warm', glow); up, down = RB_BAR['lean']; marks = []
    for a, b, on_top, on_side, far, over in [(*q, mixed(top, warm, 0.55), mixed(side, side_warm, 0.45), 1, 0) for q in RB_BAR['bands']] + [(*RB_BAR['core'], lin(glow), mixed(side, side_warm, 0.85), 0, 1)]:
        marks += [('top', [(0.97, a + 0.03 * up), (0.97, b + 0.03 * up), (0.03, b + 0.97 * up), (0.03, a + 0.97 * up)], on_top, far, over),
                  ('side', [(a, 0.04), (b, 0.04), (b + down, 0.96), (a + down, 0.96)], on_side, far, over), ('left', [(a + up, 0.04), (b + up, 0.04), (b + up + down, 0.96), (a + up + down, 0.96)], on_side, far, over)]
    marks += [('end', b, mixed(side, warm, 0.45), 0, 0) for b in RB_BAR['end_bands']]
    bar = lambda at, turned=False: (plain(I), I['round'], at, turned, marks)
    if kind == 'bars':
        return [bar(((k - (S['across'] - 1) / 2) * S['apart'], 0.0, 0.0)) for k in range(S['across'])]
    return [bar((x, 0.0, 0.0)) for x in (-1.0, 0.0, 1.0)] + [bar((0.0, y, I['high']), True) for y in (-0.55, 0.55)]


def metal_pallet(lod, good):
    B = Builder(); B.wound = True; B.sharp_deg = 2.0; S = METAL_PALLETS[good]; k = S['scale']; deck = wooden_pallet(B, lod)
    spec = RB_METAL_GOODS[good]; top, side = metal_tones(good); glow = RB_LEAD['edge_dim'] if good == 'lead' else spec.get('options', {}).get('glow', RB_FLAT['cream_print'])
    colours = (lin(top), lin(side), mixed(top, glow, 0.50)); stack = metal_stack(good, S); weights = []
    for levels, radius, (x, y, z), turned, marks in stack:
        sized = [(w * k, l * k, h * k) for w, l, h in levels]; faces = piece_faces(sized)
        for gx, gy in S['at']:
            put = (lambda p, gx=gx, gy=gy: (gx + x * k - p[1], gy + y * k + p[0], deck + z * k + p[2])) if turned else (lambda p, gx=gx, gy=gy: (gx + x * k + p[0], gy + y * k + p[1], deck + z * k + p[2]))
            cast_piece(B, lod, sized, radius * k, put, colours)
            for face, outline, colour, far, over in marks:
                if lod <= far:
                    face_mark(B, faces[face], outline, put, colour, (0.0010 + 0.0005 * over) * (1 + lod), radius * k if lod == 0 else 0.0)
        size = sum((z1 - z0) / 6 * (w0 * l0 + (w0 + w1) * (l0 + l1) + w1 * l1) for (w0, l0, z0), (w1, l1, z1) in zip(sized, sized[1:]))
        if S['stack'] == 'notched':                             # less its three notches, each across the ingot's width halfway up it
            T = RB_TITANIUM; (n0, n1), nh = T['notch']; ys, (a0, a1) = T['across']; (fw, _, _), (sw, _, sh), _ = T['levels']
            size -= ((n0 + n1) * nh * T['near_deep'] + len(ys) * (a0 + a1) * nh * (fw + (sw - fw) * nh / 2 / sh)) * k ** 3
        weights.append(size * S['kg_m3'])
    if lod == 0:                                                # straps, each pulled tight over its stack
        for gx, gy in S['at']:
            for at in S['straps']:
                pts = []
                for levels, _, (x, y, z), turned, _ in stack:
                    for w, l, h in levels:
                        w, l = (l, w) if turned else (w, l)
                        if abs(at - y) <= l / 2 + 1e-9:
                            pts += [(x + s * w / 2, z + h) for s in (-1, 1)]
                strap(B, strap_path([(gx + a * k, deck + b * k) for a, b in pts], deck), gy + at * k, wide=0.018)
    each = sorted({round(w, 1) for w in weights}); total = sum(weights) * len(S['at'])
    B.weight = {'pieces': len(stack) * len(S['at']), 'piece_kg': each[0] if len(each) == 1 else each, 'pallet_kg': loads.PALLET_KG, 'total_kg': round(total + loads.PALLET_KG, 1), 'estimated_as': good}
    assert B.weight['total_kg'] <= loads.PALLET_MAX_KG, (good, B.weight)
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
    for good in ALLOY_PALLETS:
        out[good] = {'part': alloy_pallet, 'wall_width_m': 1.0, 'shape': 'pallet', 'kwargs': {'good': good}}      # already in metres
    for good in METAL_PALLETS:
        out[good] = {'part': metal_pallet, 'wall_width_m': 1.0, 'shape': 'pallet', 'kwargs': {'good': good}}      # already in metres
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
            built = spec['part'](lod, **spec['kwargs'], **looks[look])
            if hasattr(built, 'weight'):
                report['weight'] = dict(built.weight, pickup_load_kg=round(built.weight['total_kg'] * spec['load']['count'], 1), pickup_payload_kg=loads.PAYLOAD_KG['pickup'])
            ob = built.finish('%s_%s' % (good, tag), spec['wall_width_m'])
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
