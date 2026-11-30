"""Game meshes for Rebirth goods, built from the same measurements as the icons.

Run headless, from the repository root:

    blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/game_export.py -- <out_dir> coal_gas

An icon model is drawn once, so it is built heavy (160-segment lathes, cut holes, ink lines).
A prop in the world is drawn many times at a few centimetres on screen, so this builds the same
object light: one merged mesh per level of detail, coloured by vertex colour from the standard's
palette (no texture, one material, one draw call), at real size with its origin on the ground.
It reads the shared part's dimensions (parts/rebirth_parts.py) and the palette
(rebirth_standard.py); it does not need the icon kit.

Writes <good>_lod0.glb, <good>_lod1.glb, <good>_lod2.glb and <good>_game.json.
"""
import sys, json, math
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

RB_ROOT = Path(__file__).resolve().parent
RB_PARTS_DIR = RB_ROOT / 'parts'
for path in (RB_ROOT / 'rebirth_standard.py', RB_PARTS_DIR / 'rebirth_parts.py'):
    exec(compile(path.read_text(), str(path), 'exec'), globals())          # dimensions and palette only; nothing is called


def lin(c8):
    return tuple((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c8) + (1.0,)


def tone(name):
    """A material's one game colour: the palette's mid tone."""
    return lin(RB_PALETTE[name]['ramp'][1])


INSIDE = lin((34, 40, 52))        # the shadowed inside of a collar
OPENING = lin((14, 18, 26))       # holes and slots, painted on
CREAM = lin(RB_CREAM)


class Builder:
    """Faces with a colour each, merged into one mesh."""
    def __init__(self):
        self.bm = bmesh.new(); self.col = self.bm.loops.layers.float_color.new('Col')

    def face(self, pts, colour):
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return
        for loop in f.loops:
            loop[self.col] = colour

    def lathe(self, profile, colours, seg, a0=0.0, a1=2 * math.pi):
        """Revolve (r, z) points about Z. colours[i] paints the band between point i and i + 1.
        A point on the axis closes the surface with a fan."""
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
                self.face(p, c)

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
            self.face([wrap(v.co.x, v.co.y) for v in f.verts], colour)
        bm2.free()

    def grid(self, u0, u1, rows, wrap, colour, nu=4):
        """A rectangle in (u, v) as a grid with a row at each v in `rows`, for painting on a wall
        whose profile changes at those heights."""
        for v0, v1 in zip(rows, rows[1:]):
            for i in range(nu):
                a, b = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu
                self.face([wrap(a, v0), wrap(b, v0), wrap(b, v1), wrap(a, v1)], colour)

    def finish(self, name, scale, sharp_deg=38.0):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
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


# ------------------------------------------------------------------ the gas bottle
def gas_bottle(lod, body, ring, collar, foot, valve, mark=None, mark_dims=None, P=None):
    """The shared squat gas bottle (RB_GAS_BOTTLE) at three levels of detail.
    lod 0: every part, rings standing proud, the collar's lip, painted hand holes, slots and mark.
    lod 1: fewer sides, rings flush, plain collar, one cylinder for the valve, no painted details.
    lod 2: a six-sided silhouette of body and collar."""
    P = P or RB_GAS_BOTTLE; B = Builder(); R = P['R']
    zb = P['bands']; bh, bp = P['band_bead']; fo, fi, fz0, fz1 = P['foot']
    go, gi, gz0, gz1 = P['collar']; flare = P['collar_flare']; s0, s1, lip = P['collar_lip']
    c_body, c_ring, c_collar, c_foot, c_valve = tone(body), tone(ring), tone(collar), tone(foot), tone(valve)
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
    if mark:
        height, centre = mark_dims
        data = json.loads((RB_PARTS_DIR / ('symbol_%s.json' % mark)).read_text())['outline']
        pts = [(x * height, centre + (y - 0.5) * height) for x, y in data[::7]]
        B.patch(pts, wall_wrap(lambda z: R, 0.008, ref=R), CREAM)
    return B


# Size in the world: the width of the bottle's wall, in metres. Real bottles of this form are about
# 0.30 to 0.38 m across; the game's is larger so that a load reads from the camera and tiles the
# pickup's bay (1.60 m wide, 1.10 m between the wheel arches): 0.53 m across the rings puts three
# touching across the bay and two touching between the arches. That makes it 0.66 m tall.
GOODS = {
    'coal_gas': {'part': gas_bottle, 'wall_width_m': 0.502,
                 # Owner, 2026-11-30: one layer, ten to a pickup, touching, all facing the same way.
                 'load': {'vehicle': 'pickup', 'count': 10, 'rows_from_cab': [3, 2, 2, 3], 'layers': 1},
                 'kwargs': dict(body='enamel_black', ring='steel_dark', collar='steel_dark', foot='steel_dark', valve='steel',
                                mark='flame', mark_dims=(0.30, 0.537))},
}


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]; out = Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
    keys = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    for good in args[1:]:
        spec = GOODS[good]; report = {'good': good, 'standard': RB_STANDARD_REVISION, 'wall_width_m': spec['wall_width_m'], 'load': spec.get('load'), 'lods': []}
        for lod in (0, 1, 2):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            tag = 'lod%d' % lod
            ob = spec['part'](lod, **spec['kwargs']).finish('%s_%s' % (good, tag), spec['wall_width_m'])
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            opts = dict(filepath=str(out / ('%s_%s.glb' % (good, tag))), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
            if 'export_vertex_color' in keys:
                opts['export_vertex_color'] = 'MATERIAL'
            bpy.ops.export_scene.gltf(**opts)
            zs = [v.co.z for v in ob.data.vertices]; xs = [v.co.x for v in ob.data.vertices]
            report['lods'].append({'lod': lod, 'triangles': len(ob.data.polygons), 'vertices': len(ob.data.vertices),
                                   'height_m': round(max(zs) - min(zs), 3), 'width_m': round(max(xs) - min(xs), 3), 'base_z': round(min(zs), 4),
                                   'bytes': (out / ('%s_%s.glb' % (good, tag))).stat().st_size})
        (out / (good + '_game.json')).write_text(json.dumps(report, indent=2))
        print('GAME', json.dumps(report))
