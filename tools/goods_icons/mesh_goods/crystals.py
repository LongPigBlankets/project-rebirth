"""Crystals, shards and broken rocks for goods icons, built from numbers (used by build_scene.py).

A piece's `crystals` is {items, streak}. Each item is one flat-faced solid in the camera's own
axes, in px (x right, y up, z toward the camera), stood up along its own y axis:

  shape     one of the shapes below, with its numbers
  at, turn  where its origin goes, and [yaw, pitch, roll] in degrees (pitch tips its top toward
            the camera)
  material  a class of the spec's palette
  crease    ink only edges sharper than this many degrees (1: every edge, as a crystal; about
            24: a rock, whose other edges show only as a change of tone)
  slices    [{normal, offset, material}] cut everything beyond a plane away, leaving a flat break
  veins     [{normal, offset, width, material, on, within}] a band between two planes takes
            another material; `on` keeps it to one material's faces and `within`
            [[normal, offset], ...] ends it at other planes; or a patch, {inside: [[normal,
            offset], ...], material, on}: whatever lies below all of those planes
  facets    [{toward, cos, material}] whole faces that look one way take another material
  grooves   {count, width, tone, from, to} fine lines along the side faces (striations)
  streak    {at, width, angle} or false: one bright band
  chips     [{at, size, turn, material}] a block (half sizes) cut out of the solid, anywhere
  film      [{rank, material, bands, tilt}] a thin oxide colour over one whole face: `rank` 0 is
            the face the camera sees most of. `bands` [[share, material], ...] are the colours it
            turns through toward its longest edge, each share smaller than the last
  rim       {width, taper, faces} a bright sliver along the edge nearest the light, on that many
            of the faces that are lit
  steps     {faces, count, gap, width, tone} fine growth lines beside the shaded edge of a lit face

  scores    [{side, path, width, tone}] drawn cracks and striations on one side of a `prism`: the
            path is [[across 0..1, y], ...]

The piece is centred on the icon, or `at` [right, up] px from its middle.
`bars` are crystal bars (crystal_bar below), which become items. With `front_hosts`, only faces
that can be seen are numbered, which leaves room for more of them.

The streak goes on the best lit face the camera sees, if that face is lit at all: it is never
placed by hand. Nothing is random: "jitter" comes from a fixed formula and the item's seed.
The `mesh` shape is a generated model (a Tripo GLB) reduced to flat planes, so it can stand among
the others: {file, height, faces, planar_deg, yaw, stretch [x, z]}. Shapes may pass through each other. The icon inks the line where they meet, from the face ids.
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon


def jitter(i, seed):
    """A fixed number in 0..1 for (i, seed)."""
    v = math.sin((i + 1) * 12.9898 + seed * 78.233) * 43758.5453
    return v - math.floor(v)


def hexprism(s):
    """A prism of `sides`, radius r, length l. `bevel` narrows its ends; `point` gives it a
    pyramid tip that high, whose top is moved by `lean` [x, z]."""
    n, r, l, b = s.get('sides', 6), s['r'], s['l'], s.get('bevel', 0.0); sx, sz = s.get('squash', [1, 1]); pts = []
    for y, k in ((0, r - b), (b, r), (l - b, r), (l, r - b)) if b else ((0, r), (l, r)):
        pts += [(k * math.cos(2 * math.pi * (i + 0.5) / n) * sx, y, k * math.sin(2 * math.pi * (i + 0.5) / n) * sz) for i in range(n)]
    if s.get('point'):
        lx, lz = s.get('lean', [0, 0]); pts.append((lx, l + s['point'], lz))
    return pts


def blade(s):
    """A long flat blade: width w, thickness t, length l, bevelled long edges and a chisel end."""
    w, t, l, tip = s['w'] / 2, s['t'] / 2, s['l'], s.get('tip', s['w'] * 0.5); e = w * (1 - s.get('bevel', 0.35)); skew = s.get('skew', 0.0) * w
    pts = [(x, y, z) for y in (0, l - tip) for x, z in ((w, 0), (e, t), (-e, t), (-w, 0), (-e, -t), (e, -t))]
    return pts + [(skew + e * 0.5, l, 0), (skew - e * 0.5, l, 0)]


def tablet(s):
    """A flat plate: an outline [x, y], thickness t, its rim bevelled."""
    t, k = s['t'] / 2, s.get('rim', 0.88); o = s['outline']; cx, cy = sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)
    return [(x, y, z) for x, y in o for z in (t * 0.35, -t * 0.35)] + [(cx + (x - cx) * k, cy + (y - cy) * k, z) for x, y in o for z in (t, -t)]


def shard(s):
    """A splinter: an uneven base w x d that narrows to a sharp edge at `tip` [x, z], l high."""
    n, w, d, l, seed = s.get('sides', 5), s['w'] / 2, s['d'] / 2, s['l'], s.get('seed', 0); tx, tz = s.get('tip', [0, 0]); pts = []
    for ring, (y, k) in enumerate(((0.0, 0.92), (0.30, 1.0), (0.68, s.get('shoulder', 0.66)))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.6 * jitter(i, seed)) / n; q = k * (0.86 + 0.28 * jitter(i + 11 * ring, seed + 1))
            h = l * (y + (0.10 * (jitter(i + 5 * ring, seed + 2) - 0.5) if ring else 0))
            pts.append((w * q * math.cos(a) + tx * y * y, h, d * q * math.sin(a) + tz * y * y))
    edge = s.get('edge', 0.12) * w
    return pts + [(tx - edge, l * 0.97, tz), (tx + edge, l, tz)]


def rock(s):
    """A faceted boulder: half sizes [x, y, z], n points, each pulled in by up to `rough`."""
    (sx, sy, sz), n, seed, rough = s['size'], s.get('n', 26), s.get('seed', 0), s.get('rough', 0.22); pts = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; r = math.sqrt(max(0.0, 1 - y * y)); a = i * math.pi * (3 - math.sqrt(5)) + 0.5 * jitter(i, seed + 3)
        k = 1 - rough * jitter(i, seed); pts.append((sx * k * r * math.cos(a), sy * k * y, sz * k * r * math.sin(a)))
    return pts


def hull(s):
    return s['points']


def column(s):
    """A fluted column (scandium): flat ridges with arcs scooped in between them. Not convex."""
    n, r, l = s.get('ridges', 7), s['r'], s['l']; out = []
    for i in range(n):
        a0, step = 2 * math.pi * (i + 0.25 * (jitter(i, s.get('seed', 0)) - 0.5)) / n, 2 * math.pi / n
        flat = step * (0.34 + 0.16 * jitter(i, s.get('seed', 0) + 1)); deep = s.get('scoop', 0.22) * (0.7 + 0.6 * jitter(i, s.get('seed', 0) + 2))
        out += [(r, a0), (r, a0 + flat)]
        gap = step - flat
        out += [(r * (1 - deep * math.sin(math.pi * q)), a0 + flat + gap * q) for q in (0.25, 0.5, 0.75)]
    return [(k * math.cos(a), k * math.sin(a)) for k, a in out], l


def prism(s):
    """A straight column with any outline: `ring` [[x, z], ...] times r, from y = `from` to l."""
    return [(x * s['r'], z * s['r']) for x, z in s['ring']], s['l']


def block(s):
    """A blocky crystal, standing out along y: half sizes w (x) and d (z), l high, narrowing to
    `top` of its size. Its corners and edges are cut by planes from the seed, so every face is flat."""
    w, d, l, k, seed = s['w'], s['d'], s['l'], s.get('top', 0.72), s.get('seed', 0); cut = []
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4 + 0.5 * (jitter(i, seed) - 0.5); n = Vector((math.cos(a), 0.35 + 0.75 * jitter(i + 4, seed), math.sin(a))).normalized()
        corner = Vector((math.copysign(w, n.x), l, math.copysign(d, n.z))); cut.append((n, n.dot(corner) - (s.get('cut_min', 0.22) + s.get('cut', 0.40) * jitter(i + 8, seed)) * min(w, d) * 1.25))
    lean = Vector((0.30 * (jitter(20, seed) - 0.5), 1, 0.30 * (jitter(21, seed) - 0.5))).normalized(); cut.append((lean, lean.y * l * 0.93))
    pts = [(x * w * q, y, z * d * q) for y, q in ((0, 1), (l * 0.52, 1), (l, k)) for x, z in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    return pts, [{'normal': list(n), 'offset': o} for n, o in cut]


SHAPES = {'hexprism': hexprism, 'blade': blade, 'tablet': tablet, 'shard': shard, 'rock': rock, 'hull': hull, 'block': block}


def imported(s):
    """A generated model as a bmesh: welded, reduced to flat planes, standing on its own y = 0."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=s['file']); bm = bmesh.new()
    for o in set(bpy.data.objects) - before:
        if o.type == 'MESH':
            me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me)
        bpy.data.objects.remove(o)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    me = bpy.data.meshes.new('generated'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('generated', me); bpy.context.scene.collection.objects.link(ob)
    d = ob.modifiers.new('collapse', 'DECIMATE'); d.ratio = min(1.0, s['faces'] / len(me.polygons))
    d = ob.modifiers.new('planar', 'DECIMATE'); d.decimate_type = 'DISSOLVE'; d.angle_limit = math.radians(s['planar_deg'])
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob)
    a = math.radians(s.get('yaw', 0)); up = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))      # Blender's z up to this file's y up
    me.transform((up @ Matrix.Rotation(a, 3, 'Z')).to_4x4())
    xs, ys, zs = ([v.co[i] for v in me.vertices] for i in range(3)); k = s['height'] / (max(ys) - min(ys))
    wide, deep = s.get('stretch', [1, 1])
    me.transform(Matrix.Diagonal((k * wide, k, k * deep, 1)) @ Matrix.Translation((-(min(xs) + max(xs)) / 2, -min(ys), -(min(zs) + max(zs)) / 2)))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return bm


def chip(bm, c, material):
    """Cut a block out of the solid (exact booleans). The broken faces take `material`."""
    (hx, hy, hz), turn = c['size'], [math.radians(a) for a in c.get('turn', [0, 0, 0])]
    pose = Matrix.Translation(c['at']) @ (Matrix.Rotation(turn[2], 4, 'Z') @ Matrix.Rotation(turn[1], 4, 'X') @ Matrix.Rotation(turn[0], 4, 'Y'))
    tool = bmesh.new(); layer = tool.faces.layers.int.new('material')
    bmesh.ops.create_cube(tool, size=2.0, matrix=pose @ Matrix.Diagonal((hx, hy, hz, 1)))
    for f in tool.faces:
        f[layer] = material
    obs = []
    for name, part in (('chipped', bm), ('tool', tool)):
        bmesh.ops.recalc_face_normals(part, faces=part.faces[:]); me = bpy.data.meshes.new(name); part.to_mesh(me); part.free()
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
    mod = obs[0].modifiers.new('cut', 'BOOLEAN'); mod.object = obs[1]; mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for ob in obs:
        bpy.data.objects.remove(ob)
    out = bmesh.new(); out.from_mesh(me); bpy.data.meshes.remove(me)
    return out


def facing(m, normal, at):
    """The [yaw, pitch, roll] that put an item's y axis along `normal` and its x axis near `at`."""
    y = normal.normalized(); x = (at - y * at.dot(y)).normalized(); z = x.cross(y)
    e = (m @ Matrix((x, y, z)).transposed()).to_euler('YXZ')
    return [math.degrees(e.y), math.degrees(e.x), math.degrees(e.z)]


def crystal_bar(b):
    """A bar grown on a hot wire (hafnium), as items. Its own y axis runs along the bar to the cut end.

      length, r         the bar, and how far out its crystals start
      rings, around     rows of blocky crystals along it, and how many go round each row
      size              [along, around, out]: a typical crystal's half sizes and its height
      vary, seed        how unequal they are (0..1), and the fixed pattern
      plates            how many of the crystals carry a smaller, raised growth plate
      at, turn          where its far end goes, and which way it points
      materials         {body, core, wire, grains: [...]}
      grains            how many crystals the cut end shows, as [inner ring, outer ring]
      paint             {crystal number: film} (see `film`); rim, steps and skip for the crystals
    """
    L, R, seed, mats, vary = b['length'], b['r'], b.get('seed', 0), b['materials'], b.get('vary', 0.5)
    yaw, pitch, roll = (math.radians(a) for a in b['turn']); at = Vector(b['at'])
    m = Matrix.Rotation(roll, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Y'); along = Vector((0, 1, 0))
    cap = b.get('cap', 46); items = [{'what': 'core', 'shape': {'kind': 'hexprism', 'sides': 12, 'r': R * 1.02, 'l': L - cap}, 'at': list(at), 'turn': b['turn'],
                                      'material': mats['body'], 'crease': 40, 'streak': False}]
    n, (w, d, h), k, placed = 0, b['size'], b['around'], []
    for row in range(b['rings']):
        for i in range(k):
            n += 1; j = [jitter(n * 7 + q, seed) for q in range(7)]
            big = 1 + vary * (2 * j[0] - 1) * (1.0 if (row + i) % 2 else 0.55)
            a = 2 * math.pi * (i + 0.5 * (row % 2) + 0.42 * (j[1] - 0.5)) / k
            y = (L - cap) * (row + 0.5 + 0.40 * (j[2] - 0.5)) / b['rings']
            out = Vector((math.cos(a), 0.40 * (j[3] - 0.5), math.sin(a))).normalized(); spot = Vector((math.cos(a) * R * 0.72, y, math.sin(a) * R * 0.72))
            half = [w * big * (0.85 + 0.3 * j[4]), h * (0.62 + 0.62 * big * j[5]) + R * 0.28, d * big * (0.85 + 0.3 * j[6])]
            placed.append((n, out, spot, half, (along + Vector((math.sin(a), 0, -math.cos(a))) * 0.7 * (j[5] - 0.5))))
    for n, out, spot, (hw, hl, hd), grain in placed:
        if n in b.get('skip', []):
            continue
        hw, hl, hd = (v * q for v, q in zip((hw, hl, hd), b.get('resize', {}).get(str(n), [1, 1, 1])))
        turn = facing(m, out, grain); film = b.get('paint', {}).get(str(n), [])
        base = {'what': f'crystal {n}', 'shape': {'kind': 'block', 'w': hw, 'd': hd, 'l': hl, 'top': 0.62 + 0.22 * jitter(n, seed + 5), 'cut': b.get('cut', 0.40), 'seed': seed + n},
                'at': list(m @ spot + at), 'turn': turn, 'material': mats['body'], 'crease': 1, 'streak': False, 'film': film, 'rim': b.get('rim'), 'steps': b.get('steps')}
        items.append(base)
        if n in b.get('plates', []):                           # a raised step, still growing on the crystal's end
            s = base['shape']; off = Vector(((jitter(n, seed + 8) - 0.5) * 0.4 * hw, 0, (jitter(n, seed + 9) - 0.5) * 0.4 * hd))
            items.append({**base, 'what': f'plate {n}', 'film': [], 'steps': None,
                          'shape': {**s, 'w': hw * 0.50, 'd': hd * 0.50, 'l': hl + b.get('plate', 9), 'top': 0.86, 'seed': seed + n + 100},
                          'at': list(m @ (spot + Matrix((grain.normalized(), out, grain.normalized().cross(out))).transposed() @ off) + at)})
    inner, outer = b['grains']; split, rim, wire = b.get('split', 0.46) * R, b.get('cap_r', 1.34) * R, b.get('wire', 0.13) * R
    for ring, (count, r0, r1, lift) in enumerate(((outer, split * 0.9, rim, 0.0), (inner, wire * 0.8, split, 2.5))):
        edges = [2 * math.pi * (i + 0.85 * (jitter(i, seed + 30 + ring) - 0.5)) / count for i in range(count)]
        for i in range(count):
            a0, a1 = edges[i], edges[(i + 1) % count] + (2 * math.pi if i == count - 1 else 0); mid = (a0 + a1) / 2; q = [jitter(i * 5 + e, seed + 40 + ring) for e in range(5)]
            far = r1 * (1 - (0.0 if ring else b.get('cap_vary', 0.20) * q[0])); pts = []
            for a, rr in ((a0, r0), (a0, far * (0.90 + 0.1 * q[1])), (mid, far * 1.04), (a1, far * (0.90 + 0.1 * q[2])), (a1, r0)):
                for y, back in ((L - cap - 26, 0.90), (L - 11, 1.0), (L + 14, 0.97)):
                    rr_ = rr * back if rr > r0 else rr; pts.append((rr_ * math.cos(a), y, rr_ * math.sin(a)))
            tip = Vector((0.16 * (q[3] - 0.5), 1, 0.16 * (q[4] - 0.5))).normalized(); c = Vector(((r0 + far) / 2 * math.cos(mid), L + lift, (r0 + far) / 2 * math.sin(mid)))
            items.append({'what': f'grain {ring}.{i}', 'shape': {'kind': 'hull', 'points': pts}, 'at': list(at), 'turn': b['turn'], 'material': mats['grains'][(i * 2 + ring + (i // 3)) % len(mats['grains'])],
                          'slices': [{'normal': list(tip), 'offset': tip.dot(c)}], 'crease': 1, 'streak': False, 'rim': b.get('grain_rim')})
    items.append({'what': 'wire', 'shape': {'kind': 'hexprism', 'sides': 7, 'r': wire, 'l': L + 9}, 'at': list(at), 'turn': b['turn'], 'material': mats['wire'], 'crease': 1, 'streak': False})
    return items


def solid(item):
    """The item as a bmesh in its own axes, every face carrying its material."""
    s = item['shape']; bm = imported(s) if s['kind'] == 'mesh' else bmesh.new(); mat = bm.faces.layers.int.new('material')
    if s['kind'] == 'mesh':
        pass
    elif s['kind'] in ('column', 'prism'):
        ring, l = (column if s['kind'] == 'column' else prism)(s); low = [bm.verts.new((x, s.get('from', 0), z)) for x, z in ring]; high = [bm.verts.new((x, l, z)) for x, z in ring]
        bm.faces.new(low); bm.faces.new(high[::-1]); n = len(ring)
        for i in range(n):
            bm.faces.new((low[i], high[i], high[(i + 1) % n], low[(i + 1) % n]))
    else:
        points = SHAPES[s['kind']](s)
        if s['kind'] == 'block':
            points, cut = points; item = {**item, 'slices': cut + item.get('slices', [])}
        for p in points:
            bm.verts.new(p)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts[:], edges=bm.edges[:])
    for f in bm.faces:
        f[mat] = item['material']

    def bisect(normal, offset, clear):
        n = Vector(normal).normalized()
        return bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=n * offset, plane_no=n, clear_outer=clear)

    for c in item.get('slices', []):
        bisect(c['normal'], c['offset'], True)
        for f in bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)['faces']:
            f[mat] = c.get('material', item['material'])
    for c in item.get('chips', []):
        bm = chip(bm, c, c.get('material', item['material'])); mat = bm.faces.layers.int['material']
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for c in item.get('facets', []):
        d = Vector(c['toward']).normalized()
        for f in bm.faces:
            if f.normal.dot(d) >= c['cos']:
                f[mat] = c['material']
    for v in item.get('veins', []):
        if 'inside' in v:
            ends = [(Vector(a).normalized(), b) for a, b in v['inside']]
            for a, b in ends:
                bisect(a, b, False)
            for f in bm.faces:
                c = f.calc_center_median()
                if all(c.dot(a) < b for a, b in ends) and v.get('on', f[mat]) == f[mat]:
                    f[mat] = v['material']
            continue
        n = Vector(v['normal']).normalized(); ends = [(Vector(a).normalized(), b) for a, b in v.get('within', [])]
        for side in (-0.5, 0.5):
            bisect(n, v['offset'] + side * v['width'], False)
        for a, b in ends:
            bisect(a, b, False)
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(c.dot(n) - v['offset']) < v['width'] / 2 and all(c.dot(a) < b for a, b in ends) and v.get('on', f[mat]) == f[mat]:
                f[mat] = v['material']
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    assert s['kind'] == 'mesh' or all(not e.is_boundary for e in bm.edges), f"{item.get('what')}: the solid is open"
    return bm, mat


def clip(poly, axis, limit, keep_below):
    """The part of a flat polygon on one side of a plane."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = axis.dot(a) - limit, axis.dot(b) - limit
        if not keep_below:
            da, db = -da, -db
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            out.append(a + (b - a) * (da / (da - db)))
    return out


def area(poly):
    return sum(((b - poly[0]).cross(c - poly[0]) for b, c in zip(poly[1:], poly[2:])), Vector()).length / 2


def detail(item, bm, m, at, group, f_mat, light, lit_enough, add):
    """The finer marks: oxide films, bright rims and growth lines, each clipped to its face."""
    for c in item.get('scores', []):
        ring = prism(item['shape'])[0]; (ax, az), (bx, bz) = ring[c['side']], ring[(c['side'] + 1) % len(ring)]
        a, b = Vector((ax, 0, az)), Vector((bx, 0, bz)); n = Vector((0, 1, 0)).cross(b - a).normalized(); n = n if n.dot(a) > 0 else -n
        own = [(f, [f.verts[i].co.copy() for i in tri]) for f in bm.faces if f.normal.dot(n) > 0.9999 and abs(n.dot(f.verts[0].co) - n.dot(a)) < 0.02
               for tri in tessellate_polygon([[v.co for v in f.verts]])]      # a chipped side is not convex
        for (u0, y0), (u1, y1) in zip(c['path'], c['path'][1:]):
            p, q = a.lerp(b, u0) + Vector((0, y0, 0)), a.lerp(b, u1) + Vector((0, y1, 0)); side = n.cross(q - p).normalized() * c['width'] / 2
            for f, tri in own:                                # only where that side of the column still is
                part = [p + side, p - side, q - side, q + side]
                for e0, e1 in zip(tri, tri[1:] + tri[:1]):
                    out = (e1 - e0).cross(n)
                    if len(part) > 2 and out.length > 1e-6:
                        out = out.normalized(); out = out if out.dot(sum(tri, Vector()) / 3 - e0) < 0 else -out
                        part = clip(part, out, out.dot(e0), True)
                if len(part) > 2 and area(part) > 0.5:
                    add([m @ (v + n * 0.5) + at for v in part], group[f.index], c.get('tone', 3) + 9, f[f_mat])
    if not (item.get('film') or item.get('rim') or item.get('steps')):
        return
    faces = []
    for f in bm.faces:
        n = (m @ f.normal).normalized(); poly = [m @ v.co + at for v in f.verts]
        if n.z > 0.08:
            faces.append((area(poly) * n.z, f.index, n, poly, group[f.index], f[f_mat]))
    faces.sort(key=lambda q: (-q[0], q[1]))

    def inward(poly, n, i):
        """For edge i: its length, and the in-plane direction that points out of the face."""
        e = poly[(i + 1) % len(poly)] - poly[i]
        out = e.cross(n)
        return e.length, out.normalized() if e.length > 1e-6 else out
    def edge(poly, n, score):
        """The best of a face's longer edges."""
        size = [inward(poly, n, i)[0] for i in range(len(poly))]; long = [i for i in range(len(poly)) if size[i] >= 0.45 * max(size)]
        return max(long, key=lambda i: (round(score(i), 4), i))
    coloured = {}
    for c in item.get('film') or []:
        if c['rank'] >= len(faces):
            continue
        _, index, n, poly, g, _ = faces[c['rank']]; coloured[index] = c['material']
        add([v + n * 0.15 for v in poly], g, 0, c['material'])
        i = max(range(len(poly)), key=lambda i: (round(inward(poly, n, i)[0], 3), i)); _, out = inward(poly, n, i); tilt = math.radians(c.get('tilt', 9))
        lean = (out * math.cos(tilt) + n.cross(out) * math.sin(tilt)).normalized(); s = [lean.dot(v) for v in poly]
        for k, (share, material) in enumerate(c.get('bands', [])):   # each band lies over the one before, nearer the edge
            part = clip(poly, lean, max(s) - share * (max(s) - min(s)), False)
            if len(part) > 2 and area(part) > 4:
                add([v + n * (0.18 + 0.03 * k) for v in part], g, 0, material)
    rim = item.get('rim')
    if rim:
        lit = [q for q in faces if q[2].dot(light) > lit_enough and q[0] > rim.get('smallest', 140)][:rim['faces']]
        for _, index, n, poly, g, k in lit:
            i = edge(poly, n, lambda i: inward(poly, n, i)[1].dot(light)); _, out = inward(poly, n, i)
            a = math.radians(rim.get('taper', 5)); lean = (out * math.cos(a) + n.cross(out) * math.sin(a)).normalized()
            part = clip(poly, lean, max(lean.dot(poly[i]), lean.dot(poly[(i + 1) % len(poly)])) - rim['width'], False)
            if len(part) > 2 and area(part) > 4:
                add([v + n * 0.35 for v in part], g, 1, coloured.get(index, k))
    lines = item.get('steps')
    if lines:
        for _, index, n, poly, g, k in [q for q in faces if q[0] > lines.get('smallest', 500) and q[2].dot(light) > 0.3][:lines['faces']]:
            i = edge(poly, n, lambda i: -inward(poly, n, i)[1].dot(light)); _, out = inward(poly, n, i); along = n.cross(out)
            top = out.dot(poly[i]); q = [along.dot(v) for v in poly]; span = max(q) - min(q)
            for c in range(lines['count']):
                off = top - lines['gap'] * (c + 1); a = min(q) + span * (0.10 + 0.30 * jitter(c, index)); b = max(q) - span * (0.10 + 0.30 * jitter(c + 5, index))
                part = clip(clip(clip(clip(poly, out, off, True), out, off - lines['width'], False), along, a, False), along, b, True)
                if len(part) > 2 and area(part) > 1:
                    add([v + n * 0.45 for v in part], g, lines.get('tone', 3) + 9, coloured.get(index, k))


def build(spec, light, lit_enough):
    """(points in camera px, faces, host, paint, material): host is the face a part belongs to (ink
    runs between hosts), paint is 0, a streak (1), or a line's tone + 9."""
    co, faces, host, paint, kinds, hosts = [], [], [], [], [], 0

    def add(points, h, p, k):
        faces.append(tuple(range(len(co), len(co) + len(points)))); co.extend(points); host.append(h); paint.append(p); kinds.append(k)

    for item in spec['items'] + [i for b in spec.get('bars', []) for i in crystal_bar(b)]:
        bm, mat = solid(item); yaw, pitch, roll = (math.radians(a) for a in item.get('turn', [0, 0, 0])); at = Vector(item['at'])
        m = Matrix.Rotation(roll, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(yaw, 3, 'Y')
        bm.faces.ensure_lookup_table(); limit = math.cos(math.radians(item.get('crease', 1))); group = {}
        for f in bm.faces:                                    # faces that meet at less than the crease share a host
            if f.index in group or (spec.get('front_hosts') and (m @ f.normal).z <= 0):
                continue
            group[f.index] = hosts; stack = [f]
            while stack:
                g = stack.pop()
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index not in group and g.normal.dot(h.normal) >= limit:
                            group[h.index] = hosts; stack.append(h)
            hosts += 1
        for f in bm.faces:                                    # what the camera cannot see needs no number of its own
            group.setdefault(f.index, 0)
        best, planes = None, {}
        for f in bm.faces:
            poly = [m @ v.co + at for v in f.verts]; n = (m @ f.normal).normalized()
            add(poly, group[f.index], 0, f[mat])
            key = (group[f.index], tuple(round(v, 3) for v in n)); planes.setdefault(key, [n, 0.0]); planes[key][1] += area(poly) * max(n.z, 0.0)
        for (g, _), (n, seen) in planes.items():
            if n.z > 0.15 and n.dot(light) > lit_enough and (best is None or n.dot(light) * math.sqrt(seen) > best[0]):
                best = (n.dot(light) * math.sqrt(seen), g, n)
        streak = item.get('streak', spec.get('streak', {}))
        if best and streak is not False:
            _, g, n = best; a = math.radians(streak.get('angle', 58)); across = Vector((math.cos(a), math.sin(a), 0)); across = (across - n * across.dot(n)).normalized()
            polys = [([m @ v.co + at for v in f.verts], f[mat]) for f in bm.faces if group[f.index] == g and (m @ f.normal).normalized().dot(n) > 0.9999]
            s = [across.dot(v) for poly, _ in polys for v in poly]; lo, span = min(s), max(s) - min(s)
            start = lo + span * streak.get('at', 0.30); end = start + span * streak.get('width', 0.16)
            for poly, k in polys:
                band = clip(clip(poly, across, start, False), across, end, True)
                if len(band) > 2 and area(band) > 1:
                    add([v + n * 0.25 for v in band], g, 1, k)
        lines = item.get('grooves')
        if lines:
            along = (m @ Vector((0, 1, 0))).normalized()
            for f in bm.faces:
                n = (m @ f.normal).normalized(); poly = [m @ v.co + at for v in f.verts]
                if abs(n.dot(along)) > 0.2 or n.z < 0.1:
                    continue
                across = n.cross(along).normalized(); s = [across.dot(v) for v in poly]; q = [along.dot(v) for v in poly]
                if max(s) - min(s) < 6 * lines['width']:
                    continue
                for i in range(lines['count']):
                    mid = min(s) + (max(s) - min(s)) * (i + 1) / (lines['count'] + 1); span = max(q) - min(q)
                    a = min(q) + span * (lines.get('from', 0.1) + 0.15 * jitter(i, hosts)); b = min(q) + span * (lines.get('to', 0.9) - 0.2 * jitter(i + 7, hosts))
                    part = clip(clip(clip(clip(poly, across, mid - lines['width'] / 2, False), across, mid + lines['width'] / 2, True), along, a, False), along, b, True)
                    if len(part) > 2 and area(part) > 1:
                        add([v + n * 0.35 for v in part], group[f.index], lines.get('tone', 3) + 9, f[mat])
        detail(item, bm, m, at, group, f_mat=mat, light=light, lit_enough=lit_enough, add=add)
        bm.free()
    assert hosts < 1000, 'too many faces for the face ids'
    return co, faces, host, paint, kinds
