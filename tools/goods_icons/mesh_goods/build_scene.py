"""Build a goods icon made of generated meshes as one 3D scene, and render its passes.

Run by make.py, headless:

    blender -b --factory-startup --python-exit-code 1 --python build_scene.py -- <good.json> <work_dir> <out.blend>

Every piece is placed under one orthographic camera. A piece is turned so that the view it was
fitted from becomes the scene camera's view, sized so that its outline fills its place on the
icon, and then slid along the camera's axis until it rests on the ground (z = 0). Sliding along
the axis of an orthographic camera does not change the picture, so the layout on the icon and
the layout on the ground are both right.

Writes, per piece, <work>/<piece>_{normal,depth}.npy at the working resolution, whole (as if the
other pieces were not there), <work>/visible.npy (which piece the camera really sees) and
<work>/scene.json (placement, ground contact, overlaps). The saved .blend carries live materials
that show the flat tones and marks, Freestyle outlines (each piece's own contour, drawn when it is
rendered, from any angle) and the fold lines as real curves on the mesh.
Dots and the final ink are 2D and belong to compose.py.
"""
import bpy, bmesh, sys, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

spec_path, work, blend = sys.argv[sys.argv.index('--') + 1:][:3]
SPEC = json.loads(Path(spec_path).read_text()); ROOT = Path(spec_path).parent
PX = SPEC['metres_per_px']; REF = SPEC['reference_size']; SUPER = 4; RES = REF * SUPER
LIGHT_CAM = Vector((-0.50, 0.55, 0.67)).normalized()          # RB_LIGHT_CAM in rebirth_standard.py
INK = (16, 32, 56)                                            # RB_INK_RGB


def linear(rgb):
    return tuple((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb) + (1.0,)


def basis(yaw, elevation, roll=0.0):
    """Screen right, screen up and toward-the-camera, as fit_view.py defines them."""
    y, e = math.radians(yaw), math.radians(elevation)
    t = Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
    r = Vector((math.cos(y), math.sin(y), 0.0)); u = t.cross(r)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    return c * r - s * u, s * r + c * u, t


def smooth_line(points, steps=8):
    """A Catmull-Rom curve through the points, dense enough to follow the mesh."""
    q = [np.array(v, float) for v in points]; q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in range(steps):
            s = k / steps
            out.append(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3))
    return out + [q[-2]]


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.name = SPEC['good']; sc.unit_settings.system = 'METRIC'
R, U, T = basis(SPEC['camera']['yaw'], SPEC['camera']['elevation'])
CAM = Matrix((R, U, T)).transposed()
L_WORLD = CAM @ LIGHT_CAM
collection = bpy.data.collections.new('ICON_' + SPEC['good']); sc.collection.children.link(collection)


def import_mesh(p):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ROOT / p['mesh']))
    bm = bmesh.new()
    for o in set(bpy.data.objects) - before:
        if o.type == 'MESH':
            me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me)
        bpy.data.objects.remove(o)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(p['name']); bm.to_mesh(me); bm.free()
    if p.get('reduce'):                                       # a few broad planes, for rocks
        ob = bpy.data.objects.new('reduce', me); sc.collection.objects.link(ob)
        m = ob.modifiers.new('collapse', 'DECIMATE'); m.ratio = min(1.0, p['reduce']['faces'] / len(me.polygons))
        m = ob.modifiers.new('planar', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(p['reduce']['planar_deg'])
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.name = p['name']; bpy.data.objects.remove(ob)
    return me


def closed_curve(points, steps=6):
    """A closed Catmull-Rom curve through the points; list a point twice for a sharp corner."""
    q = [np.array(v, float) for v in points]; n = len(q); out = []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        if np.allclose(b, c):
            continue
        for k in range(steps):
            s = k / steps
            v = 0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3)
            out.append((float(v[0]), float(v[1])))
    return out


def solid_mesh(p):
    """A closed, faceted rock built from its outline: rings that step in from the outline to a
    peak, toward the camera and, flatter, away from it. With `ground`, a flat patch lying on the
    ground instead. Coordinates only, nothing random: the same spec always gives the same mesh."""
    s = p['solid']; r, u, t = basis(*p['view']); pts = [(x, -y) for x, y in (closed_curve(s['outline']) if s.get('smooth') else s['outline'])]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts.reverse()                                         # anticlockwise as the camera sees it
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    p['bbox'] = [min(xs), -max(ys), max(xs) - 1, -min(ys) - 1]
    if s.get('ground'):
        co = [(x, y, -y * u.z / t.z) for x, y in pts]; faces = [tuple(range(len(pts)))]
    else:
        px, py = s['peak'][0], -s['peak'][1]; n = len(pts)
        d = s.get('depth', 0.42 * min(max(xs) - min(xs), max(ys) - min(ys)))
        co, faces = [], []
        for inset, z in ((0.35, -0.45), (0.0, 0.0), (0.25, 0.5), (0.6, 0.88)):
            co += [(x + (px - x) * inset, y + (py - y) * inset, z * d) for x, y in pts]
        for k in range(3):
            faces += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
        front, back = len(co), len(co) + 1; co += [(px, py, d), (px, py, -0.6 * d)]
        faces += [(3 * n + i, 3 * n + (i + 1) % n, front) for i in range(n)] + [((i + 1) % n, i, back) for i in range(n)]
    me = bpy.data.meshes.new(p['name']); me.from_pydata([tuple(r * x + u * y + t * z) for x, y, z in co], [], faces)
    me.update(); assert not me.validate(), p['name'] + ': invalid mesh'
    return me


def cubes_mesh(p):
    """Interlocked cubes joined into one solid (an exact boolean union), every face kept apart so
    it shades flat. Each cube: centre [right, up, toward the camera] in px, size, and turn [yaw,
    pitch, roll] in degrees as the camera sees it. A panel is a flat shape in one tone lying just
    over a cube's face, in that face's own 0..1 coordinates, for a mirror-like reflection.
    A cut takes a box out of the joined solid: `at` is its middle in the cube's own -1..1
    coordinates, `size` its three sides in px and `turn` its angle against the cube. With `slice`
    it is one flat break instead, `depth` px in from the corner `at`, facing `slice`. A crack is a
    line across a face that narrows to nothing at both ends (`width` px in the middle), with an
    optional bright `lip` along its lower right side; `width` below about 1.2 reads as a groove.
    Faces carry `host` (which cube face they belong to) and `paint` (a panel's tone + 1, a crack's
    tone + 9, or 0)."""
    s = p['cubes']; r, u, t = basis(*p['view']); frames = []
    to_model = Matrix((r, u, t)).transposed()
    for c in s['items']:
        yaw, pitch, roll = (math.radians(a) for a in c['turn'])
        m = Matrix.Rotation(roll, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Y')
        frames.append((Vector(c['centre']), m, Vector([c['size'] / 2] * 3), 1))
    for c in s.get('cuts', []):
        centre, m, half, _ = frames[c['cube']]
        if 'slice' in c:                                      # a large box whose near face is the break
            n = Vector(c['slice']).normalized(); size = 5.0 * c['depth']      # no bigger than the break needs
            corner = Vector([a * h for a, h in zip(c['at'], half)])
            frames.append((centre + m @ (corner + n * (size / 2 - c['depth'])), m @ n.to_track_quat('Z', 'Y').to_matrix(), Vector([size / 2] * 3), -1))
            continue
        yaw, pitch, roll = (math.radians(a) for a in c['turn'])
        turn = Matrix.Rotation(roll, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Y')
        frames.append((centre + m @ Vector([a * h for a, h in zip(c['at'], half)]), m @ turn, Vector(c['size']) / 2, -1))
    assert len(frames) * 6 < 127, 'too many cubes and cuts for the face ids'
    # each face: its outward normal, then its own right and up
    sides = {'front': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), 'back': ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
             'right': ((1, 0, 0), (0, 0, -1), (0, 1, 0)), 'left': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
             'top': ((0, 1, 0), (1, 0, 0), (0, 0, -1)), 'bottom': ((0, -1, 0), (1, 0, 0), (0, 0, 1))}
    names = list(sides); joined = None
    reach = lambda h, n: abs(Vector(n).dot(h))                # how far a face lies from its box's middle
    for k, (centre, m, h, sign) in enumerate(frames):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0)
        bm.transform(Matrix.Translation(centre) @ m.to_4x4() @ Matrix.Diagonal((*h, 1.0)))
        me = bpy.data.meshes.new('cube'); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new('cube', me); sc.collection.objects.link(ob)
        if joined is None:
            joined = ob; continue
        b = joined.modifiers.new('join', 'BOOLEAN'); b.operation = 'UNION' if sign > 0 else 'DIFFERENCE'; b.solver = 'EXACT'; b.object = ob
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(joined.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        joined.modifiers.clear(); joined.data = me; bpy.data.objects.remove(ob)
    co, faces, host, paint = [], [], [], []
    for f in joined.data.polygons:                            # which cube face each piece of the union lies in
        best = min(((f.normal * sign - m @ Vector(sides[n][0])).length
                    + abs((f.center - centre).dot(m @ Vector(sides[n][0])) - reach(h, sides[n][0])) / max(h), k * 6 + i)
                   for k, (centre, m, h, sign) in enumerate(frames) for i, n in enumerate(names))
        assert best[0] < 1e-2, 'a face of the solid belongs to no cube or cut'
        faces.append(tuple(range(len(co), len(co) + len(f.vertices)))); host.append(best[1]); paint.append(0)
        co += [joined.data.vertices[v].co.copy() for v in f.vertices]
    bpy.data.objects.remove(joined)
    xs, ys = [v.x for v in co], [v.y for v in co]; mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    layers = [dict(g, lift=0.25) for g in s.get('panels', [])]
    for g in s.get('cracks', []):
        side = 2 * frames[g['cube']][2].x; line = [Vector((x * side, y * side)) for x, y in g['line']]

        def strip(shift, width):
            left, right = [], []
            for i, v in enumerate(line):
                along = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized(); across = Vector((-along.y, along.x))
                w = 0.0 if i in (0, len(line) - 1) and not (i == 0 and g.get('open')) else width / 2
                mid = v + shift; left.append((mid + across * w) / side)
                if w:
                    right.append((mid - across * w) / side)
            return [[min(max(v.x, 0.0), 1.0), min(max(v.y, 0.0), 1.0)] for v in left + right[::-1]]
        if 'lip' in g:
            layers.append(dict(cube=g['cube'], face=g['face'], tone=g['lip'], lift=0.3, crack=True, shape=strip(Vector((0.71, -0.71)) * g['width'] * 0.6, g['width'] * 0.7)))
        layers.append(dict(cube=g['cube'], face=g['face'], tone=g['tone'], lift=0.4, crack=True, shape=strip(Vector((0, 0)), g['width'])))
    for g in layers:
        if sum(v[0] * w[1] - w[0] * v[1] for v, w in zip(g['shape'], g['shape'][1:] + g['shape'][:1])) < 0:
            g['shape'].reverse()                              # anticlockwise, so it faces out
        centre, m, half, _ = frames[g['cube']]; h = half.x; n, a, b = (m @ Vector(v) for v in sides[g['face']])
        facing = n.dot(LIGHT_CAM)                             # these normals are in the camera's own axes
        if g['tone'] == 0 and facing <= SPEC['tone_steps'][2]:
            raise SystemExit(f"a bright streak on cube {g['cube']}'s {g['face']} face, which is in shade (light {facing:.2f})")
        faces.append(tuple(range(len(co), len(co) + len(g['shape'])))); host.append(g['cube'] * 6 + names.index(g['face'])); paint.append(g['tone'] + (9 if g.get('crack') else 1))
        co += [centre + n * (h + g['lift']) + a * ((x * 2 - 1) * h) + b * ((y * 2 - 1) * h) for x, y in g['shape']]
    c = REF / 2
    p['bbox'] = [c + min(xs) - mx, c - max(ys) + my, c + max(xs) - mx - 1, c - min(ys) + my - 1]
    me = bpy.data.meshes.new(p['name']); me.from_pydata([tuple(to_model @ v) for v in co], [], faces); me.update()
    for f, pt in zip(me.polygons, paint):                     # panels must face out of their cube
        if pt:
            k = host[f.index]; assert f.normal.dot(to_model @ (frames[k // 6][1] @ Vector(sides[names[k % 6]][0]))) > 0.99, 'a panel faces inward'
    for name, values in (('host', host), ('paint', paint)):
        me.attributes.new(name, 'INT', 'FACE').data.foreach_set('value', values)
    return me


def crystals_mesh(p):
    """Crystals, shards and rocks (crystals.py), as one mesh of separate flat faces."""
    sys.path[:0] = [str(Path(__file__).resolve().parent)]
    import crystals
    r, u, t = basis(*p['view']); to_model = Matrix((r, u, t)).transposed()
    for item in p['crystals']['items']:
        if 'file' in item['shape']:
            item['shape']['file'] = str(ROOT / item['shape']['file'])
    co, faces, host, paint, kinds = crystals.build(p['crystals'], LIGHT_CAM, SPEC['tone_steps'][1])
    body = [v for f, q in zip(faces, paint) if not q for v in f]; xs, ys = [co[v].x for v in body], [co[v].y for v in body]
    mx, my, c = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, REF / 2
    right, up = p['crystals'].get('at', [0, 0]); mx, my = mx - right, my - up      # off the middle, beside another piece
    assert max(max(xs) - min(xs), max(ys) - min(ys)) < REF - 8, 'too big for the icon canvas'
    xs, ys = [v.x for v in co], [v.y for v in co]
    p['bbox'] = [c + min(xs) - mx, c - max(ys) + my, c + max(xs) - mx - 1, c - min(ys) + my - 1]
    me = bpy.data.meshes.new(p['name']); me.from_pydata([tuple(to_model @ v) for v in co], [], faces); me.update()
    for name, values in (('host', host), ('paint', paint), ('kind', kinds)):
        me.attributes.new(name, 'INT', 'FACE').data.foreach_set('value', values)
    return me


def load_piece(p):
    me = crystals_mesh(p) if 'crystals' in p else cubes_mesh(p) if 'cubes' in p else solid_mesh(p) if 'solid' in p else import_mesh(p)
    me.materials.clear()
    for f in me.polygons:
        f.use_smooth = not (p.get('reduce') or p.get('solid') or p.get('cubes') or p.get('crystals')); f.material_index = 0
    me.update()
    r, u, t = basis(*p['view'])
    to_view = Matrix((r, u, t))                               # model space to its own camera's space
    co = np.array([to_view @ v.co for v in me.vertices])
    # camera-space normals are taken before the piece is sized: the approved shading used them
    corner = np.array([to_view @ n.vector for n in me.corner_normals], np.float32)
    point = np.array([to_view @ v.normal for v in me.vertices], np.float32)
    x0, y0, x1, y1 = p['bbox']; lo, hi = co.min(0), co.max(0)
    sx, sy = (x1 + 1 - x0) * PX / (hi[0] - lo[0]), (y1 + 1 - y0) * PX / (hi[1] - lo[1])
    size = Vector((sx, sy, (sx + sy) / 2))
    cx, cy = ((x0 + x1 + 1) / 2 - REF / 2) * PX, (REF / 2 - (y0 + y1 + 1) / 2) * PX
    mid = (lo + hi) / 2
    cam_co = (co - mid) * np.array(size) + np.array((cx, cy, 0.0))
    world = cam_co @ np.array(CAM).T
    # along the camera axis, onto the ground, or `sink` px further for something standing in water
    slide = -world[:, 2].min() / T.z - p.get('sink', 0) * PX
    cam_co[:, 2] += slide; world = world + slide * np.array(T)
    origin = Vector(((world[:, 0].min() + world[:, 0].max()) / 2, (world[:, 1].min() + world[:, 1].max()) / 2, 0.0))
    me.vertices.foreach_set('co', (world - np.array(origin)).astype(np.float32).ravel()); me.update()
    ob = bpy.data.objects.new(p['name'], me); ob.location = origin; collection.objects.link(ob)
    uv = me.uv_layers.new(name='IconProjection')
    loop_v = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loop_v)
    flat = np.stack([cam_co[:, 0] / PX / REF + 0.5, cam_co[:, 1] / PX / REF + 0.5], 1)[loop_v]
    uv.data.foreach_set('uv', flat.astype(np.float32).ravel())
    return ob, dict(piece=p, corner=corner, point=point, cam=cam_co, scale=[float(sx), float(sy)], loop_v=loop_v)


objects = {}
for p in SPEC['pieces']:
    objects[p['name']] = load_piece(p)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- camera and passes
cam = bpy.data.objects.new('Icon camera', bpy.data.cameras.new('Icon camera')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = REF * PX; cam.data.clip_end = 10
cam.matrix_world = Matrix.Translation(T * 3.0) @ CAM.to_4x4()
sc.render.resolution_x = sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.film_transparent = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.render_aa = 'OFF'
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'VERTEX'; sh.show_cavity = sh.show_shadows = sh.show_object_outline = False


def set_pass(me, rgba):
    a = me.color_attributes.get('pass') or me.color_attributes.new('pass', 'FLOAT_COLOR', 'CORNER')
    a.data.foreach_set('color', np.asarray(rgba, np.float32).ravel())
    me.color_attributes.active_color = a; me.color_attributes.render_color_index = me.color_attributes.find('pass')


def shoot(name):
    path = f'{work}/{name}.exr'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path); buf = np.empty(RES * RES * 4, np.float32); img.pixels.foreach_get(buf); bpy.data.images.remove(img)
    np.save(f'{work}/{name}.npy', buf.reshape(RES, RES, 4)[::-1].astype(np.float32)); Path(path).unlink()


for name, (ob, d) in objects.items():
    for other, (o, _) in objects.items():
        o.hide_render = other != name
    n = len(d['loop_v']); one = np.ones((n, 1), np.float32)
    set_pass(ob.data, np.hstack([0.5 + 0.5 * d['corner'], one])); shoot(name + '_normal')
    z = d['cam'][:, 2]; z = ((z - z.min()) / (z.max() - z.min()))[d['loop_v']][:, None]
    set_pass(ob.data, np.hstack([z, z, z, one])); shoot(name + '_depth')
    if 'cubes' in d['piece']:
        ids = np.zeros((n, 4), np.float32); ids[:, 3] = 1
        for f in ob.data.polygons:
            ids[list(f.loop_indices), :2] = ((ob.data.attributes['host'].data[f.index].value + 1) / 128, ob.data.attributes['paint'].data[f.index].value / 16)
        set_pass(ob.data, ids); shoot(name + '_faces')
    if 'crystals' in d['piece']:
        ids = np.ones((n, 4), np.float32); at = ob.data.attributes
        for f in ob.data.polygons:
            ids[list(f.loop_indices), :3] = ((at['host'].data[f.index].value + 1) / 1024, at['paint'].data[f.index].value / 16, at['kind'].data[f.index].value / 64)
        set_pass(ob.data, ids); shoot(name + '_faces')
for i, (name, (ob, d)) in enumerate(objects.items()):
    ob.hide_render = False
    set_pass(ob.data, np.tile(np.array([(i + 1) / 16, 0, 0, 1], np.float32), (len(d['loop_v']), 1)))
shoot('visible')

# ---------------------------------------------------------------- where no direct light arrives
if SPEC.get('trace_light'):
    bm = bmesh.new()
    for ob, _ in objects.values():
        me = ob.data.copy(); me.transform(ob.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    tree = BVHTree.FromBMesh(bm); bm.free()
    half = RES // 2; step = REF * PX / half; dark = np.zeros((half, half), np.float32)
    seen = np.load(f'{work}/visible.npy')[::2, ::2, 0] > 0.01
    for j, i in zip(*np.nonzero(seen)):
        start = R * ((i + 0.5 - half / 2) * step) + U * ((half / 2 - j - 0.5) * step) + T * 3.0
        at, normal, _, _ = tree.ray_cast(start, -T)
        if at is None:
            continue
        if normal.dot(T) < 0:
            normal = -normal
        # turned away from the light, or something stands between (clear of the panels just above a face)
        if normal.dot(L_WORLD) <= 0 or tree.ray_cast(at + normal * PX, L_WORLD)[0] is not None:
            dark[j, i] = 1.0
    np.save(f'{work}/unlit.npy', dark); print('UNLIT %.1f%% of what the camera sees' % (100 * dark.sum() / max(seen.sum(), 1)))

# ---------------------------------------------------------------- how the pieces sit together
trees = {}
for name, (ob, _) in objects.items():
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); trees[name] = BVHTree.FromBMesh(bm); bm.free()
names = list(objects); overlaps = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        overlaps[f'{names[i]} / {names[j]}'] = len(trees[names[i]].overlap(trees[names[j]]))

# ---------------------------------------------------------------- live materials for the .blend
classes = sorted(int(k) for k in SPEC['palette']); rows = [SPEC['palette'][str(c)] for c in classes]
seen = []
for p in SPEC['pieces']:                                      # pieces painted alike share their rows, as in compose.py
    colours = p.get('marks', {}).get('colours', [])
    if colours and colours not in seen:
        seen.append(colours); rows += [[c] * 4 for c in colours]
ROWS = 16; assert len(rows) <= ROWS
palette = bpy.data.images.new('icon_palette', 4, ROWS); px = np.ones((ROWS, 4, 4), np.float32)
for j, ramp in enumerate(rows):
    for i, c in enumerate(ramp[:4]):
        px[j, i, :3] = np.array(c, np.float32) / 255
palette.pixels.foreach_set(px.ravel()); palette.pack()


def piece_material(name):
    """Tone from the smoothed normal against the camera-fixed light, held between the control
    map's limits; colour from the palette at (tone, material). Emission: no scene lights."""
    m = bpy.data.materials.new('icon_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N, link = nt.nodes.new, nt.links.new

    def math_node(op, a, b=None):
        node = N('ShaderNodeMath'); node.operation = op
        for k, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                node.inputs[k].default_value = v
            else:
                link(v, node.inputs[k])
        return node.outputs[0]
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'IconProjection'
    control = N('ShaderNodeTexImage'); control.interpolation = 'Closest'; control.extension = 'EXTEND'
    control.image = bpy.data.images.load(f'{work}/{name}_control.png'); control.image.name = name + '_control'
    control.image.colorspace_settings.name = 'Non-Color'; control.image.pack()
    link(uv.outputs[0], control.inputs[0])
    split = N('ShaderNodeSeparateColor'); link(control.outputs[0], split.inputs[0])
    row, low, high = (math_node('ROUND', math_node('MULTIPLY', split.outputs[k], 255.0 / 16.0)) for k in range(3))
    attr = N('ShaderNodeAttribute'); attr.attribute_name = 'icon_normal'
    unit = N('ShaderNodeVectorMath'); unit.operation = 'NORMALIZE'; link(attr.outputs['Vector'], unit.inputs[0])
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = L_WORLD
    link(unit.outputs[0], dot.inputs[0]); cos = dot.outputs['Value']
    steps = [math_node('LESS_THAN', cos, s) for s in SPEC['tone_steps']]
    tone = math_node('ADD', math_node('ADD', steps[0], steps[1]), steps[2])
    tone = math_node('MINIMUM', math_node('MAXIMUM', tone, low), high)
    at = N('ShaderNodeCombineXYZ')
    link(math_node('DIVIDE', math_node('ADD', tone, 0.5), 4.0), at.inputs[0])
    link(math_node('DIVIDE', math_node('ADD', row, 0.5), float(ROWS)), at.inputs[1])
    colour = N('ShaderNodeTexImage'); colour.image = palette; colour.interpolation = 'Closest'; link(at.outputs[0], colour.inputs[0])
    emit = N('ShaderNodeEmission'); link(colour.outputs[0], emit.inputs[0])
    out = N('ShaderNodeOutputMaterial'); link(emit.outputs[0], out.inputs[0])
    return m


ink = bpy.data.materials.new('icon_ink'); ink.use_nodes = True; nt = ink.node_tree; nt.nodes.clear()
e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = linear(INK)
o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])

folds = {}
for name, (ob, d) in objects.items():
    me = ob.data
    if me.color_attributes.get('pass'):
        me.color_attributes.remove(me.color_attributes['pass'])
    # the 2D pass averages the normals over a few pixels; here they are averaged over the mesh
    edges = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', edges); edges = edges.reshape(-1, 2)
    co = np.array([v.co for v in me.vertices]); length = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1).mean()
    n = d['point'].astype(np.float64)
    for _ in range(int(round((SPEC['normal_blur_px'] * PX / length) ** 2 * 2)) + 1):
        acc = n.copy(); np.add.at(acc, edges[:, 0], n[edges[:, 1]]); np.add.at(acc, edges[:, 1], n[edges[:, 0]])
        n = acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-9)
    a = me.attributes.new('icon_normal', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', (n @ np.array(CAM).T).astype(np.float32).ravel())
    me.materials.append(piece_material(name))
    if 'cubes' in d['piece']:                                 # panels: one flat colour per tone
        for k, rgb in enumerate(SPEC['palette']['0'] + SPEC.get('extra_tones', [])):
            m = bpy.data.materials.new(f'icon_panel_{k}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
            e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = linear(rgb)
            o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); me.materials.append(m)
        me.polygons.foreach_set('material_index', [v.value % 8 for v in me.attributes['paint'].data])
    if 'crystals' in d['piece']:                              # one flat colour per material and tone
        slots, at, pick = {}, me.attributes, []; steps = SPEC['tone_steps']; to_cam = CAM.transposed()
        for f in me.polygons:
            q = at['paint'].data[f.index].value; light = (to_cam @ f.normal).dot(LIGHT_CAM)
            tone = (q - 1) % 8 if q else sum(light <= v for v in steps); key = (at['kind'].data[f.index].value, tone)
            if key not in slots:
                ramp = SPEC['palette'][str(key[0])]
                m = bpy.data.materials.new('icon_%d_%d' % key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
                e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = linear(ramp[min(tone, len(ramp) - 1)])
                o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
                slots[key] = len(me.materials); me.materials.append(m)
            pick.append(slots[key])
        me.polygons.foreach_set('material_index', pick)
    ob['source'] = d['piece'].get('mesh', 'built from its outline'); ob['fitted_view'] = d['piece']['view']
    if d['piece'].get('edge'):
        pts = []
        for x, y in smooth_line(d['piece']['edge']['line']):
            start = R * ((x - REF / 2) * PX) + U * ((REF / 2 - y) * PX) + T * 2.0
            hit = trees[name].ray_cast(start, -T)[0]
            if hit is not None:
                pts.append(hit + T * (1.5 * PX))
        curve = bpy.data.curves.new(name + '_fold', 'CURVE'); curve.dimensions = '3D'; curve.bevel_depth = SPEC['inner_px'] * PX / 2
        s = curve.splines.new('POLY'); s.points.add(len(pts) - 1)
        for k, v in enumerate(pts):
            s.points[k].co = (*v, 1)
        line = bpy.data.objects.new(name + '_fold', curve); curve.materials.append(ink); collection.objects.link(line)
        folds[name] = [len(pts), len(smooth_line(d['piece']['edge']['line']))]

sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
# outlines: one set per piece, so every piece has its own contour where it is in front
sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'
layer = bpy.context.view_layer; layer.use_freestyle = True; style = layer.freestyle_settings
style.crease_angle = math.radians(150) if any('cubes' in p or 'crystals' in p for p in SPEC['pieces']) else 0
for ls in list(style.linesets):
    style.linesets.remove(ls)
for name, (ob, _) in objects.items():
    group = bpy.data.collections.new('OUTLINE_' + name); sc.collection.children.link(group); group.objects.link(ob)
    ls = style.linesets.new('outline ' + name)
    for flag in ('silhouette', 'border', 'crease', 'contour', 'suggestive_contour', 'ridge_valley', 'material_boundary', 'edge_mark'):
        if hasattr(ls, 'select_' + flag):
            setattr(ls, 'select_' + flag, False)
    ls.select_external_contour = False; ls.select_contour = True; ls.select_crease = 'cubes' in objects[name][1]['piece'] or 'crystals' in objects[name][1]['piece']; ls.select_by_collection = True; ls.collection = group; ls.visibility = 'VISIBLE'
    ls.linestyle.color = linear(INK)[:3]; ls.linestyle.thickness = SPEC['outer_px'] * SUPER
sc['revision'] = SPEC['revision']; sc.render.filepath = '//' + SPEC['good'] + '_preview.png'
sc.render.filepath = f'{work}/preview_icon.png'; bpy.ops.render.render(write_still=True)
home = cam.matrix_world.copy()
for tag, yaw, el in (('side', 135, 25), ('low', 45, 8), ('top', 45, 85)):
    r, u, t = basis(yaw, el); m = Matrix((r, u, t)).transposed()
    centre = sum((o.matrix_world @ Vector(c) for o, _ in objects.values() for c in o.bound_box), Vector()) / (8 * len(objects))
    cam.matrix_world = Matrix.Translation(centre + t * 3.0) @ m.to_4x4()
    sc.render.filepath = f'{work}/preview_{tag}.png'; bpy.ops.render.render(write_still=True)
cam.matrix_world = home; sc.render.filepath = '//' + SPEC['good'] + '_preview.png'

info = {'good': SPEC['good'], 'revision': SPEC['revision'], 'overlapping_triangle_pairs': overlaps, 'fold_points_on_mesh': folds, 'pieces': {}}
for name, (ob, d) in objects.items():
    z = [(ob.matrix_world @ v.co).z for v in ob.data.vertices]
    info['pieces'][name] = {'triangles': sum(len(f.vertices) - 2 for f in ob.data.polygons), 'size_m': [round(v, 4) for v in ob.dimensions],
                            'lowest_point_m': round(min(z), 6), 'stretch': round(d['scale'][0] / d['scale'][1], 4), 'location_m': [round(v, 4) for v in ob.location]}
Path(f'{work}/scene.json').write_text(json.dumps(info, indent=1))
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
print('SCENE DONE', json.dumps(info))
