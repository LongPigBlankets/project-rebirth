"""Shared rig, materials and shapes for Rebirth goods icons, built on the Carbon and Capital kit.

Executed into the kit's namespace by render.py, after the kit files and rebirth_standard.py.
Units: a body diameter D = 1 unless a part says otherwise.
"""
import math, json, bmesh
from pathlib import Path
from mathutils import Vector


# ------------------------------------------------------------------ rig
def rb_setup(view='front'):
    """The kit's rig, then Rebirth's camera view, light and reflection direction. Call first in
    every builder. Sets RB_VIEW (camera axes in world space), the sun and the kit's SUN_DIR
    (which its shade-mask pass reads)."""
    setup_icon_rig(RB_RENDER_RES)
    euler = rb_camera_euler_deg(view)
    cam = bpy.data.objects['Camera']; cam.data.type = 'ORTHO'
    cam.rotation_euler = tuple(math.radians(a) for a in euler)
    M = cam.rotation_euler.to_matrix()
    right, up, back = M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, 1))
    to_world = lambda c: (right * c[0] + up * c[1] + back * c[2]).normalized()
    g = globals()
    g['RB_VIEW'] = {'name': view, 'euler_deg': euler, 'right': right, 'up': up, 'back': back,
                    'facing': math.radians(RB_VIEWS[view]['yaw'])}
    sun_dir = to_world(RB_LIGHT_CAM)
    g['SUN_DIR'] = tuple(sun_dir)
    bpy.data.objects['Light'].rotation_euler = (-sun_dir).to_track_quat('-Z', 'Y').to_euler()
    return RB_VIEW


def frame_collection(col, margin=0.06):
    """Replaces the kit's isometric framing: centre and scale from the extents projected on the
    current view's own axes."""
    right, up, back = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']
    pts = [ob.matrix_world @ v.co for ob in col.objects if ob.type == 'MESH' for v in ob.data.vertices]
    cols = [p.dot(right) for p in pts]; hts = [p.dot(up) for p in pts]
    c0, c1, h0, h1 = min(cols), max(cols), min(hts), max(hts)
    mean = sum(pts, Vector()) / len(pts)
    target = mean + right * ((c0 + c1) / 2 - mean.dot(right)) + up * ((h0 + h1) / 2 - mean.dot(up))
    span = max(c1 - c0, h1 - h0) * (1 + 2 * margin)
    cam = bpy.data.objects['Camera']
    cam.location = target + back * 26.0
    cam.data.ortho_scale = span
    return {'span': round(span, 3), 'target': [round(t, 3) for t in target]}


# ------------------------------------------------------------------ materials
def rb_lin(c8):
    """8-bit sRGB -> linear."""
    return tuple((v / 255) / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c8)


def rb_toon(name, lights=None, tones=None):
    """A palette material. Matte: three flat steps. Gloss: two flat steps, then the standard's
    reflections laid over them: bars of the paper cream or of the material's lit tone. `lights`
    names the reflections to use (all of them when None). All steps are hard-edged.
    `tones=3` gives shade, mid and lit in every style, for goods drawn with more detail; its
    'lit' reflections are then a third of the way from the lit tone to the paper cream."""
    spec = RB_PALETTE[name]; shade, mid, lit = spec['ramp']
    if tones == 3:
        steps = ((RB_THREE_TONE[0], rb_lin(shade)), (RB_THREE_TONE[1], rb_lin(mid)), (9.0, rb_lin(lit)))
        if not spec['gloss']:
            return pw_toon_rgb('rb_%s__t3' % name, steps)
        return rb_reflections(pw_toon_rgb('rb_%s__t3%s' % (name, '' if lights is None else '_' + '_'.join(lights)), steps), lights,
                              tuple(a * 0.65 + b * 0.35 for a, b in zip(lit, RB_CREAM)), False)
    flat = RB_STYLE == 'flat'
    if flat:
        shade = lit = mid                                # one tone per material
    if not spec['gloss']:
        return pw_toon_rgb('rb_' + name, ((0.70, rb_lin(shade)), (0.95, rb_lin(mid)), (9.0, rb_lin(lit))))
    m = pw_toon_rgb('rb_' + name + ('' if lights is None else '__' + '_'.join(lights)), ((RB_GLOSS_SHADE_BELOW, rb_lin(shade)), (9.0, rb_lin(mid))))
    return rb_reflections(m, lights, lit, flat)


def rb_reflections(m, lights, lit, flat):
    """Lay the standard's reflections over a toon material."""
    nt = m.node_tree
    emis = next(n for n in nt.nodes if n.type == 'EMISSION'); ramp = next(n for n in nt.nodes if n.type == 'VALTORGB')
    geo = nt.nodes.new('ShaderNodeNewGeometry')

    def along(axis):
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = tuple(axis)
        nt.links.new(geo.outputs['Normal'], d.inputs[0])
        return d.outputs['Value']

    def calc(op, a, b=None, c=None, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif v is not None:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def over(below, factor, colour):
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
        nt.links.new(factor, mix.inputs[0]); nt.links.new(below, mix.inputs[6])
        mix.inputs[7].default_value = (*rb_lin(colour), 1.0)
        return mix.outputs[2]

    # The normal's azimuth to screen left of the camera and its elevation above level (radians),
    # and the height within the part (0 at its bottom, 1 at its top).
    level_back = Vector((RB_VIEW['back'].x, RB_VIEW['back'].y, 0.0)).normalized()
    azimuth = calc('ARCTAN2', along(-RB_VIEW['right']), along(level_back))
    elevation = calc('ARCSINE', along((0.0, 0.0, 1.0)))
    tex = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tex.outputs['Generated'], sep.inputs[0]); height = sep.outputs['Z']

    colour = ramp.outputs['Color']
    for light in RB_REFLECTION:
        if lights is not None and light['name'] not in lights:
            continue
        e0, e1 = (math.radians(v) for v in light['elevation'])
        lo, hi = (math.radians(v) for v in light['azimuth'])
        if 'azimuth_top' in light:                      # the bar leans: its limits slide with elevation
            lo1, hi1 = (math.radians(v) for v in light['azimuth_top'])
            t = calc('DIVIDE', calc('SUBTRACT', elevation, e0), e1 - e0)
            lo = calc('MULTIPLY_ADD', t, lo1 - lo, lo); hi = calc('MULTIPLY_ADD', t, hi1 - hi, hi)
        inside = calc('MULTIPLY',
                      calc('MULTIPLY', calc('GREATER_THAN', azimuth, lo), calc('LESS_THAN', azimuth, hi)),
                      calc('MULTIPLY', calc('GREATER_THAN', elevation, e0), calc('LESS_THAN', elevation, e1)))
        if 'height' in light:
            g0, g1 = light['height']
            inside = calc('MULTIPLY', inside, calc('MULTIPLY', calc('GREATER_THAN', height, g0), calc('LESS_THAN', height, g1)))
        colour = over(colour, inside, RB_CREAM if (flat or light['tone'] == 'cream') else lit)
    nt.links.new(colour, emis.inputs['Color'])
    return m


def rb_flat(name):
    return pw_flat('rb_' + name, rb_lin(RB_FLAT[name]))


# ------------------------------------------------------------------ helpers
def rb_az(deg_from_facing):
    """Azimuth about Z (degrees, mathematical) of a direction given relative to the side that
    faces the camera: 0 = toward the camera, positive = toward screen right."""
    return math.degrees(RB_VIEW['facing']) - 90.0 + deg_from_facing


def rb_wrap(r, z0):
    """(u, v) -> world on a Z cylinder of radius r: u is arc length from the side facing the
    camera (growing to screen right), v is height above z0."""
    def f(u, v):
        th = RB_VIEW['facing'] + u / r
        return Vector((r * math.sin(th), -r * math.cos(th), z0 + v))
    return f


def rb_line(ob):
    """A tagged line at the standard interior weight (ink_width 0 = the exporter's weight)."""
    ob['ink_width'] = 0
    return ob


def rb_ring_line(K, name, z, r, label):
    return rb_line(pw_circle_z(K, name, (0.0, 0.0), z, r, label))


def rb_print(K, name, outline, wrap, mat, label, max_edge=0.03, shadow=None):
    """A printed mark: a closed 2D outline filled, refined until no edge is longer than
    max_edge, then wrapped onto the surface. No ink, no dots; it takes the host's label so no
    boundary line is drawn round it."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0.0)) for x, y in outline]
    es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
    for _ in range(6):
        long_edges = [e for e in bm.edges if e.calc_length() > max_edge]
        if not long_edges:
            break
        bmesh.ops.subdivide_edges(bm, edges=long_edges, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for v in me.vertices:
        v.co = wrap(v.co.x, v.co.y)
    ob = K.obj(name, me, mat, False); noink(ob); ob['part_label'] = label
    if shadow is None:
        pw_clean_water(ob); ob.pass_index = 73                 # a print: no dots
    else:                                                      # an opening: in shadow, so it carries dots
        attr = me.attributes.new('icon_shade_occlusion', 'FLOAT', 'CORNER')
        for d in attr.data:
            d.value = shadow
    return ob


def rb_rounded_rect(u0, u1, v0, v1, r, n=8):
    """A rounded rectangle's outline in the (u, v) plane."""
    pts = []
    for cx, cy, a in ((u1 - r, v1 - r, 0.0), (u0 + r, v1 - r, 90.0), (u0 + r, v0 + r, 180.0), (u1 - r, v0 + r, 270.0)):
        pts += [(cx + r * math.cos(math.radians(a + 90.0 * k / n)), cy + r * math.sin(math.radians(a + 90.0 * k / n))) for k in range(n + 1)]
    return pts


def rb_symbol(name, height, half_gap=None):
    """A traced symbol (parts/symbol_<name>.json), scaled to `height`, centred on u = 0, v = 0.
    With `half_gap` it is cut off level that far above and below its centre."""
    data = json.loads((RB_PARTS_DIR / ('symbol_%s.json' % name)).read_text())
    g = half_gap or height
    return [(x * height, min(g, max(-g, (y - 0.5) * height))) for x, y in data['outline']]


def rb_on_surface(K, ob, wrap, label):
    """Lay a flat mesh (local x, y) on a surface as a print: no ink, no dots."""
    for v in ob.data.vertices:
        v.co = wrap(v.co.x, v.co.y)
    noink(pw_clean_water(ob)); ob['part_label'] = label; ob.pass_index = 73
    return ob


def rb_formula_label(K, name, text, wrap_at, centre, label, dims):
    """A cream panel with an inked edge and a chemical formula in the ink colour. `wrap_at(lift)`
    returns the surface wrap at that height above the surface; `dims` = (panel width, panel
    height, corner radius, lettering's greatest width, lettering's height)."""
    w, h, r, tw, th = dims
    at = lambda lift: (lambda u, v: wrap_at(lift)(u, v + centre))
    outline = rb_rounded_rect(-w / 2, w / 2, -h / 2, h / 2, r)
    rb_print(K, name + '_panel', outline, at(0.005), rb_flat('cream_print'), label)
    dense = []
    for a, b in zip(outline, outline[1:] + outline[:1]):       # short steps, so the edge follows the curve
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.02))
        dense += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    rb_line(tagged_line(K, name + '_edge', [tuple(at(0.007)(u, v)) for u, v in dense], label, closed=True))
    word = formula_mesh(K.col, name + '_text', text, rb_flat('ink_print'), tw, th, chemical=True)
    return rb_on_surface(K, word, at(0.010), label)


def rb_patch(K, name, u0, u1, v0, v1, wrap, mat, label, n=10):
    """A rectangular print (a slot, a plate) wrapped onto a cylinder."""
    vs = [tuple(wrap(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * j)) for j in (0, 1) for i in range(n + 1)]
    fs = [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]
    ob = mesh(K, name, vs, fs, mat, False); pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
    return ob


def rb_arc_line(K, name, z, r, a0_deg, a1_deg, label, n=96):
    pts = [(r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * k / n)), r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * k / n)), z) for k in range(n + 1)]
    return rb_line(tagged_line(K, name, pts, label))


def rb_recess(name):
    """The inside of a hollow part: the material's shade tone (its one tone in the flat style),
    flat, with no reflection."""
    return pw_flat('rb_' + name + '_recess', rb_lin(RB_PALETTE[name]['ramp'][1 if RB_STYLE == 'flat' else 0]))


def rb_collar(K, name, r_out, r_in, z0, z1, gap_half_deg, mat, inside_mat, label, flare=0.0, corner=0.0, lip=None, holes=(), n=260):
    """A valve collar as on a real gas cylinder, in one piece: a wall right round the back with
    a gap toward the camera. `flare` tilts the wall outward (its radius grows by that much from
    z0 to z1); `corner` rounds the two top corners at the gap; `lip` = (start, end, amount)
    makes the upper part of the wall stand out on the outside: between those two fractions of
    the wall's height the outer face steps outward by `amount`, and stays out to the top.
    `holes` are cut right through the wall: each is (angle from the camera-facing side, width,
    z0, z1, corner radius), so a hole at the back shows the background and a side hole shows the
    collar's inside. Faces that look inward, the gap's two cut ends and the holes' cut faces
    take `inside_mat` and sit in shadow, so they carry dots."""
    a0, a1 = math.radians(rb_az(gap_half_deg)), math.radians(rb_az(360.0 - gap_half_deg))
    s0, s1, amount = lip or (0.0, 1.0, 0.0)

    def outer(f):                                         # outer radius at fraction f of the wall's full height
        t = min(1.0, max(0.0, (f - s0) / (s1 - s0)))
        return r_out + flare * f + amount * t * t * (3.0 - 2.0 * t)
    inner = lambda f: r_in + flare * f
    radius = lambda z: outer((z - z0) / (z1 - z0))
    rows = [0.0] + [s0 + (s1 - s0) * k / 6 for k in range(7)] + [1.0] if lip else [0.0, 1.0]
    L = len(rows) + 2
    vs = []; tops = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; c, s_ = math.cos(a), math.sin(a)
        run = min(a - a0, a1 - a) * r_out                     # distance along the wall from the nearer cut end
        top = z1 if run >= corner else z1 - corner + math.sqrt(max(0.0, corner ** 2 - (corner - run) ** 2))
        tops.append(top); h = (top - z0) / (z1 - z0)          # this section's height as a fraction of the full wall
        ring = [(outer(f * h) if f < 1.0 else outer(h), z0 + f * (top - z0)) for f in rows] + [(inner(h), top), (r_in, z0)]
        vs += [(r * c, r * s_, z) for r, z in ring]
    fs = [(L * i + k, L * i + (k + 1) % L, L * (i + 1) + (k + 1) % L, L * (i + 1) + k) for i in range(n) for k in range(L)]
    fs += [tuple(range(L)), tuple(L * n + k for k in range(L - 1, -1, -1))]
    ob = mesh(K, name, vs, fs, mat, False); ob['part_label'] = label
    me = ob.data; me.materials.append(inside_mat)
    for k, (az, width, hz0, hz1, hr) in enumerate(holes):       # cut each hole with a rounded bar pushed through the wall
        a = math.radians(rb_az(az)); out = Vector((math.cos(a), math.sin(a), 0.0)); side = Vector((-math.sin(a), math.cos(a), 0.0))
        outline = rb_rounded_rect(-width / 2, width / 2, hz0, hz1, hr); count = len(outline)
        cvs = [tuple(out * d + side * u + Vector((0.0, 0.0, v))) for d in (r_in - 0.2, r_out + flare + amount + 0.2) for u, v in outline]
        cfs = [(j, (j + 1) % count, count + (j + 1) % count, count + j) for j in range(count)] + [tuple(range(count - 1, -1, -1)), tuple(range(count, 2 * count))]
        cutter = mesh(K, '%s_cutter_%d' % (name, k), cvs, cfs, inside_mat, False)
        mod = ob.modifiers.new('hole', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cutter; mod.solver = 'EXACT'
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    pw_smooth(ob, 35); noink(ob); me = ob.data
    shadow = me.attributes.get('icon_shade_occlusion') or me.attributes.new('icon_shade_occlusion', 'FLOAT', 'CORNER')
    for poly in me.polygons:
        radial = Vector((poly.center.x, poly.center.y, 0.0))
        turn = poly.normal.dot(radial.normalized()) if radial.length > 1e-6 else 1.0
        if poly.material_index == 1 or turn < -0.5 or (abs(turn) < 0.5 and abs(poly.normal.z) < 0.5):   # cut faces, inward faces, the gap's ends
            poly.material_index = 1
            for li in poly.loop_indices:
                shadow.data[li].value = RB_RECESS_SHADOW
    # Ink: each cut end (the outer profile and the inner corner), the top edge (outer and inner),
    # the underside of the lip, and each hole's outline on both faces of the wall. The exporter
    # drops whatever is hidden.
    angle = lambda i: a0 + (a1 - a0) * i / n
    for k, i in enumerate((0, n)):
        c, s_ = math.cos(angle(i)), math.sin(angle(i)); h = (tops[i] - z0) / (z1 - z0)
        prof = [((outer(f * h) if f < 1.0 else outer(h)) + E, z0 + f * (tops[i] - z0)) for f in rows]
        rb_line(tagged_line(K, '%s_end_%d0' % (name, k), [(r * c, r * s_, z) for r, z in prof], label))
        rb_line(tagged_line(K, '%s_end_%d1' % (name, k), [((r_in - E) * c, (r_in - E) * s_, z0), ((inner(h) - E) * c, (inner(h) - E) * s_, tops[i])], label))
    for j_ in (0, 1):
        pts = []
        for i in range(n + 1):
            h = (tops[i] - z0) / (z1 - z0); r = outer(h) + E if j_ == 0 else inner(h) - E
            pts.append((r * math.cos(angle(i)), r * math.sin(angle(i)), tops[i] + E))
        rb_line(tagged_line(K, '%s_edge_%d' % (name, j_), pts, label))
    if lip:                                                     # broken where a hole interrupts the wall
        runs = [[]]
        for i in range(n + 1):
            h = (tops[i] - z0) / (z1 - z0); f = s0 + (s1 - s0) * 0.5; r = outer(f * h) + E; z = z0 + f * (tops[i] - z0)
            in_hole = any(hz0 < z < hz1 and abs((angle(i) - math.radians(rb_az(az)) + math.pi) % (2 * math.pi) - math.pi) < math.asin(min(1.0, width / 2 / r))
                          for az, width, hz0, hz1, hr in holes)
            if in_hole:
                if runs[-1]:
                    runs.append([])
            else:
                runs[-1].append((r * math.cos(angle(i)), r * math.sin(angle(i)), z))
        for k, pts in enumerate(run for run in runs if len(run) > 1):
            rb_line(tagged_line(K, '%s_lip_%d' % (name, k), pts, label))
    for k, (az, width, hz0, hz1, hr) in enumerate(holes):
        centre = math.radians(rb_az(az))
        for j_ in (0, 1):
            pts = []
            for u, v in rb_rounded_rect(-width / 2, width / 2, hz0, hz1, hr):
                r = radius(v) + E if j_ == 0 else inner((v - z0) / (z1 - z0)) - E
                a = centre + math.asin(max(-1.0, min(1.0, u / r)))
                pts.append((r * math.cos(a), r * math.sin(a), v))
            rb_line(tagged_line(K, '%s_hole_%d%d' % (name, k, j_), pts, label, closed=True))
    return ob


def rb_arc_tube(K, name, r_out, r_in, z0, z1, a0_deg, a1_deg, mat, label, n=48):
    """A closed arc of tube wall about the Z axis (a guard upright, a handle post)."""
    a0, a1 = math.radians(a0_deg), math.radians(a1_deg); vs = []
    ring = [(r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0)]
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        vs.extend((r * math.cos(a), r * math.sin(a), z) for r, z in ring)
    fs = [(k * 4 + j, k * 4 + (j + 1) % 4, (k + 1) * 4 + (j + 1) % 4, (k + 1) * 4 + j) for k in range(n) for j in range(4)]
    fs += [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)]
    ob = mesh(K, name, vs, fs, mat, False); ob['part_label'] = label
    return pw_smooth(ob, 35)                         # smooth walls, crisp tops, bottoms and ends


# ------------------------------------------------------------------ gas bottle (squat, LPG type)
# Proportions measured on the approved 2D butane canister (WPA Style/Butane canister.png); the
# wall's width is D = 1. A squat body: two deep domes with a short straight wall between them
# and a weld band on each seam, a broad foot ring, and a wide collar with a hand hole each side.
RB_GAS_BOTTLE = {
    'R': 0.5,                               # wall radius
    'foot': (0.4075, 0.37, 0.0, 0.17),      # foot ring: outer r, inner r, z0, z1
    'foot_slots': (0.203, 0.18, 0.006, 0.07),    # slot centres at +-u, slot width, z0, z1
    'z_dome': 0.134, 'r_dome': 0.41,        # where the lower dome leaves the foot ring
    'z_body': 0.358, 'z_shoulder': 0.716,   # the straight wall between the two seams
    'z_top': 0.966, 'r_top': 0.30,          # the flat crown under the collar
    'bands': (0.358, 0.716),                # a raised ring on each seam (centre heights)
    'band_bead': (0.054, 0.028),            # a ring's height and how far it stands proud; its section is half-round
    'collar': (0.385, 0.347, 0.88, 1.32),   # collar wall: outer r at its foot, inner r, z0 (buried in the shoulder), z1
    'collar_gap': 25.5,                     # half-angle of the gap toward the camera
    'collar_flare': 0.034,                  # the wall tilts outward: its radius grows by this much to the top
    'collar_corner': 0.055,                 # radius of the two rounded top corners at the gap
    'collar_lip': (0.50, 0.64, 0.045),      # the upper part stands out on the outside: start and end of the step (fractions of the wall's height), how far
    'hand_holes': ((49.5, -49.5, 180.0), 0.225, 0.985, 1.24, 0.036),   # three identical holes, two at the sides and one at the back: angles from the camera-facing side, width, z0, z1, corner radius
    'valve': {'nut': (0.078, 0.96, 1.075), 'stem': (0.046, 0.96, 1.17), 'knob': (0.11, 1.162, 1.25), 'ridges': (9, 0.012)},   # (r, z0, z1)
}


# Every good that comes in the shared bottle: its colours and its mark. The icon and the game
# prop both read this table, so they cannot drift apart. Colours are palette names. Owner,
# 2026-11-30: every body is one solid colour and every collar is dark grey; fuels carry a flame
# and chemicals a formula. Fuel Gas alone has silver rings and a body-coloured foot.
RB_BOTTLE_DARK_TRIM = dict(band='steel_dark', guard='steel_dark', foot='steel_dark', valve='steel')
RB_BOTTLE_LABEL = (0.58, 0.250, 0.035, 0.490, 0.185)     # panel width, height, corner; lettering's greatest width, height
RB_BOTTLE_MARK_Z = 0.537                                # the middle of the straight wall
RB_BOTTLE_FLAME = 0.345                                 # taller than the gap between the rings (0.304) and cut off level at both, so it meets each with a wide edge
RB_BOTTLED_GASES = {
    'coal_gas':  {'revision': 'coal_gas_v25', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_black'),
                  'mark': {'symbol': 'flame', 'height': RB_BOTTLE_FLAME, 'fill': 'cream_print'}},
    'fuel_gas':  {'revision': 'fuel_gas_v2', 'colours': dict(body='enamel_yellow', band='steel', guard='steel_dark', foot='enamel_yellow', valve='steel'),
                  'mark': {'symbol': 'flame', 'height': RB_BOTTLE_FLAME, 'fill': 'ink_print'}},
    'acetylene': {'revision': 'acetylene_v1', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_brown'), 'mark': {'formula': 'C2H2'}},
    'ammonia':   {'revision': 'ammonia_v1', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_green'), 'mark': {'formula': 'NH3'}},
    'ethane':    {'revision': 'ethane_v1', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_blue'), 'mark': {'formula': 'C2H6'}},
    'chlorine':  {'revision': 'chlorine_v2', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_lime'), 'mark': {'formula': 'Cl2'}},
    'fluorine':  {'revision': 'fluorine_v1', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_lavender'), 'mark': {'formula': 'F2'}},
    'phosgene':  {'revision': 'phosgene_v2', 'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_orange'), 'mark': {'formula': 'COCl2'}},
}


def rb_bottled_gas(good, view='front', spec=None, name=None):
    """Build one good from RB_BOTTLED_GASES: the shared bottle in its colours, with its mark."""
    spec = spec or RB_BOTTLED_GASES[good]; name = name or good
    rb_setup(view); K = Kit(open_collection('ICON_' + name))
    b = rb_gas_bottle(K, **spec['colours']); mark = spec['mark']; body = b['labels']['body']
    if 'formula' in mark:
        rb_formula_label(K, name + '_label', mark['formula'], lambda lift: rb_wrap(b['R'] + lift, 0.0), RB_BOTTLE_MARK_Z, body, RB_BOTTLE_LABEL)
    else:
        half_gap = (b['P']['bands'][1] - b['P']['bands'][0] - b['P']['band_bead'][0]) / 2      # the wall between the two rings
        rb_print(K, name + '_' + mark['symbol'], rb_symbol(mark['symbol'], mark['height'], half_gap), rb_wrap(b['R'] + 0.002, RB_BOTTLE_MARK_Z), rb_flat(mark['fill']), body)
    info = rb_contract(K, b['hosts'], 'shared squat gas bottle, %s, marked %s' % (', '.join('%s %s' % kv for kv in spec['colours'].items()), mark.get('formula') or mark['symbol']), spec['revision'])
    info['dimensions'] = {'bottle': dict(b['P']), 'mark': dict(mark)}
    return info


def rb_gas_bottle(K, body='enamel_black', band='steel_dark', guard='steel_dark', foot='steel_dark', valve='steel', P=RB_GAS_BOTTLE):
    """The squat welded gas bottle shared by coal gas, fuel gas and other bottled gases: foot
    ring with two slots, a squat domed shell with a weld band on each seam, a one-piece collar
    with a gap toward the camera, an outward lip and three hand holes, and a valve with a hexagon nut and
a ridged cap. Returns the structural
    hosts and the labels, so a good only adds its colours and its mark."""
    L = {'body': 1, 'band': 2, 'guard': 3, 'valve': 4, 'foot': 5}
    R = P['R']; hosts = []
    body_m = rb_toon(body, lights=('wall', 'shoulder', 'belly', 'edge'))      # no relief line: the crown stays plain
    band_m = rb_toon(band, lights=('relief',)) if RB_PALETTE[band]['gloss'] else rb_toon(band)
    guard_m = rb_toon(guard or body, lights=('relief',))                        # the collar takes only the line along its upper edges
    foot_m, valve_m = rb_toon(foot), rb_toon(valve)
    bore_m = rb_flat('bore')

    # Foot ring, with two slots on the side facing the camera.
    fo, fi, fz0, fz1 = P['foot']
    ring = tube_z(K, 'rb_foot_ring', (0.0, 0.0), fo, fi, fz0, fz1, foot_m, L['foot']); hosts.append(ring.name)
    su, sw, sz0, sz1 = P['foot_slots']
    for k, u in enumerate((-su, su)):
        rb_patch(K, 'rb_foot_slot_%d' % k, u - sw / 2, u + sw / 2, sz0, sz1, rb_wrap(fo + 0.004, 0.0), bore_m, L['foot'])

    # Shell: bottom dome, straight wall, elliptical shoulder, flat crown.
    prof = [(0.0, P['z_dome']), (P['r_dome'], P['z_dome'])]
    for k in range(1, 13):
        t = k / 12 * math.pi / 2
        prof.append((P['r_dome'] + (R - P['r_dome']) * math.sin(t), P['z_dome'] + (P['z_body'] - P['z_dome']) * (1 - math.cos(t))))
    prof += [(R, P['z_body'] + 0.012), (R, P['z_shoulder'] - 0.012), (R, P['z_shoulder'])]   # loops that keep the wall's normals level
    for k in range(1, 13):
        t = k / 12 * math.pi / 2
        prof.append((P['r_top'] + (R - P['r_top']) * math.cos(t), P['z_shoulder'] + (P['z_top'] - P['z_shoulder']) * math.sin(t)))
    prof.append((0.0, P['z_top']))
    shell = pw_lathe_z(K, 'rb_shell', prof, body_m, (0.0, 0.0), 160); shell['part_label'] = L['body']; hosts.append(shell.name)

    # Raised rings on the seams: half-round beads. The reflection's relief line runs along the
    # upper edge of each and the underside falls into the shade step.
    bead_h, bead_p = P['band_bead']
    for k, zc in enumerate(P['bands']):
        prof = [(0.0, zc - bead_h / 2)] + [(R + bead_p * math.cos(math.radians(a)), zc + bead_h / 2 * math.sin(math.radians(a))) for a in range(-90, 91, 15)] + [(0.0, zc + bead_h / 2)]
        b = pw_lathe_z(K, 'rb_band_%d' % k, prof, band_m, (0.0, 0.0), 160)
        b['part_label'] = L['band']; pw_clean_water(b); hosts.append(b.name)

    # Collar: one piece, continuous round the back, tilted outward, with a gap toward the camera,
    # an upper part that stands out on the outside, and three identical hand holes cut through it.
    go, gi, gz0, gz1 = P['collar']
    angles, hw, hz0, hz1, hr = P['hand_holes']
    collar = rb_collar(K, 'rb_collar', go, gi, gz0, gz1, P['collar_gap'], guard_m, rb_recess(guard or body), L['guard'],
                       flare=P['collar_flare'], corner=P['collar_corner'], lip=P['collar_lip'],
                       holes=[(a, hw, hz0, hz1, hr) for a in angles])
    hosts.append(collar.name)

    # Valve: stem, hexagon nut and a round cap with ridges.
    V = P['valve']
    stem = pw_lathe_z(K, 'rb_valve_stem', [(0.0, V['stem'][1]), (V['stem'][0], V['stem'][1]), (V['stem'][0], V['stem'][2]), (0.0, V['stem'][2])], valve_m, (0.0, 0.0), 64)
    stem['part_label'] = L['valve']; pw_clean_water(stem); hosts.append(stem.name)
    r, z0, z1 = V['nut']
    nut = noink(K.cyl('rb_valve_nut', 0.0, 0.0, (z0 + z1) / 2, r, z1 - z0, valve_m, axis='Z', segments=6, smooth=False))
    nut['part_label'] = L['valve']; pw_clean_water(nut); hosts.append(nut.name)
    r, z0, z1 = V['knob']
    knob = pw_lathe_z(K, 'rb_valve_knob', [(0.0, z0), (r - 0.012, z0), (r, z0 + 0.012), (r, z1 - 0.012), (r - 0.012, z1), (0.0, z1)], valve_m, (0.0, 0.0), 96)
    knob['part_label'] = L['valve']; pw_clean_water(knob); hosts.append(knob.name)
    count, width = V['ridges']
    for k in range(count):                               # grooves between the ridges, on the side facing the camera
        u = (r + 0.003) * math.radians(-72.0 + 144.0 * k / (count - 1))
        rb_patch(K, 'rb_valve_groove_%d' % k, u - width / 2, u + width / 2, z0 + 0.016, z1 - 0.016, rb_wrap(r + 0.003, 0.0), bore_m, L['valve'], n=2)
    rb_ring_line(K, 'rb_nut_top', V['nut'][2] + E, V['nut'][0] * 0.9, L['valve'])
    rb_ring_line(K, 'rb_knob_base', V['knob'][1] - E, V['knob'][0] * 0.95, L['valve'])
    return {'hosts': hosts, 'labels': L, 'R': R, 'P': P}


def rb_contract(K, hosts, description, revision):
    """The kit's render contract with the Rebirth standard applied: view, ink, two line weights
    (given on the 512 canvas, stored in the exporter's 800 px units) and the stipple rule."""
    info = contract(K, hosts, description)
    info['revision'] = revision; info['standard'] = RB_STANDARD_REVISION; info['view'] = RB_VIEW['name']
    info['outline']['component_boundaries'] = True
    info['outline']['ink_rgb'] = list(RB_INK_RGB)
    info['outline']['standard_weights'] = {k: v * 800.0 / RB_CANVAS for k, v in RB_LINE_PX.items()}
    info['stipple']['spacing_fraction'] = RB_STIPPLE['pitch_fraction']
    info['stipple']['dot_radius_fraction'] = RB_STIPPLE['dot_radius_fraction']
    info['stipple']['strength'] = RB_STIPPLE['strength']
    info['stipple']['levels'] = [list(level) for level in RB_STIPPLE['levels']]
    return info


# ------------------------------------------------------------------ storage sphere
# A pressure storage sphere as stood on a plant, made bold: a solid ball on six short legs with
# pads, a girdle where the legs meet it, one flanged outlet on top and one pipe down the side.
# The ball's width is D = 1.
RB_STORAGE_SPHERE = {
    'R': 0.5, 'zc': 0.575,                  # the ball's radius and the height of its centre
    'leg_lat': 36.0,                        # the legs meet the ball this many degrees below its equator
    'leg_az': (0.0, 60.0, 120.0, 180.0, 240.0, 300.0),   # legs, from the camera-facing side
    'leg_r': 0.042, 'pad': (0.082, 0.045),  # leg radius; pad radius and height
    'girdle': (0.070, 0.052),               # height of the girdle's section and how far it stands proud: it covers the legs' tops
    'outlet': {'neck': (0.075, 1.045, 1.155), 'flange': (0.125, 1.105, 1.155)},  # (r, z0, z1)
    'pipe': (0.036, 0.562, 1.215, 0.10),    # pipe radius, how far out it drops, height of its top run, bend radius
}


def rb_storage_sphere(K, body='enamel_aqua', trim='steel_dark', P=RB_STORAGE_SPHERE):
    """The storage sphere. Returns the hosts, labels and `on_ball(lift)`, which lays (u, v)
    measured on the picture plane onto the ball, so a mark is not distorted in any view."""
    L = {'body': 1, 'girdle': 2, 'legs': 3, 'outlet': 4, 'pipe': 5, 'pads': 6}
    R, zc = P['R'], P['zc']; hosts = []
    body_m = rb_toon(body, lights=('shoulder', 'edge'))                    # nothing low on the ball, where the mark goes
    trim_m = rb_toon(trim, lights=('relief',))
    prof = [(0.0, zc - R)] + [(R * math.cos(math.radians(a)), zc + R * math.sin(math.radians(a))) for a in range(-87, 88, 3)] + [(0.0, zc + R)]
    ball = pw_lathe_z(K, 'rb_ball', prof, body_m, (0.0, 0.0), 160); ball['part_label'] = L['body']; hosts.append(ball.name)
    lat = math.radians(P['leg_lat']); rl, zl = R * math.cos(lat), zc - R * math.sin(lat)
    gh, gp = P['girdle']
    sec = [(0.0, zl - gh / 2)] + [(rl + gp * math.cos(math.radians(a)), zl + gh / 2 * math.sin(math.radians(a))) for a in range(-90, 91, 15)] + [(0.0, zl + gh / 2)]
    girdle = pw_lathe_z(K, 'rb_girdle', sec, trim_m, (0.0, 0.0), 160); girdle['part_label'] = L['girdle']; pw_clean_water(girdle); hosts.append(girdle.name)
    pr, ph = P['pad']
    for k, az in enumerate(P['leg_az']):
        a = math.radians(rb_az(az)); x, y = rl * math.cos(a), rl * math.sin(a)
        leg = pw_lathe_z(K, 'rb_leg_%d' % k, [(0.0, ph - 0.01), (P['leg_r'], ph - 0.01), (P['leg_r'], zl), (0.0, zl)], trim_m, (x, y), 48)
        leg['part_label'] = L['legs']; hosts.append(leg.name)
        pad = pw_lathe_z(K, 'rb_pad_%d' % k, [(0.0, 0.0), (pr, 0.0), (pr, ph), (0.0, ph)], trim_m, (x, y), 64)
        pad['part_label'] = L['pads']; hosts.append(pad.name)
    for part in ('neck', 'flange'):
        r, z0, z1 = P['outlet'][part]
        ob = pw_lathe_z(K, 'rb_outlet_' + part, [(0.0, z0), (r, z0), (r, z1), (0.0, z1)], trim_m, (0.0, 0.0), 96)
        ob['part_label'] = L['outlet']; hosts.append(ob.name)
    # One pipe: up out of the flange, across to screen right, and down to the ground.
    r, reach, top, bend = P['pipe']
    out = Vector((RB_VIEW['right'].x, RB_VIEW['right'].y, 0.0)).normalized(); up = Vector((0.0, 0.0, 1.0)); z0 = P['outlet']['flange'][2] - 0.02
    arc = lambda c, a0, a1: [c + (out * math.cos(math.radians(a0 + (a1 - a0) * k / 12)) + up * math.sin(math.radians(a0 + (a1 - a0) * k / 12))) * bend for k in range(13)]
    path = [up * z0] + arc(out * bend + up * (top - bend), 180, 90) + arc(out * (reach - bend) + up * (top - bend), 90, 0) + [out * reach]
    pipe = noink(K.sweep('rb_pipe', path, r, trim_m, seg=48)); pipe['part_label'] = L['pipe']; hosts.append(pipe.name)
    pad = pw_lathe_z(K, 'rb_pipe_foot', [(0.0, 0.0), (r * 1.8, 0.0), (r * 1.8, ph), (0.0, ph)], trim_m, (out.x * reach, out.y * reach), 64)
    pad['part_label'] = L['pads']; hosts.append(pad.name)
    centre = Vector((0.0, 0.0, zc))

    def on_ball(lift):
        rr = R + lift
        return lambda u, v: centre + RB_VIEW['right'] * u + RB_VIEW['up'] * v + RB_VIEW['back'] * math.sqrt(max(0.0, rr * rr - u * u - v * v))
    return {'hosts': hosts, 'labels': L, 'on_ball': on_ball, 'P': P}


# The olefins' mark: an R on a single bond to a double bond. The sphere icon and the bottle prop share it.
RB_OLEFIN_MARK = {
    'letter': ('R', -0.178, -0.150, 0.23),      # the letter, its middle (u, v) and height
    'bonds': ((-0.070, -0.075), (0.100, 0.045), (0.300, -0.095)),        # next to the R, middle carbon, end carbon
    'width': 0.042, 'apart': 0.082, 'short': 0.10,       # line width; the second line of the double bond: how far away, and how much shorter at the middle carbon
    'box': (-0.272, 0.322, -0.268, 0.072),      # the whole mark: u from and to, v from and to
}


def rb_olefin_strokes():
    """The mark's bonds as two open lines."""
    M = RB_OLEFIN_MARK; a, b, c = M['bonds']
    d = Vector((c[0] - b[0], c[1] - b[1])); n = Vector((d.y, -d.x)).normalized() * M['apart']; k = M['short']
    return [a, b, c], [(b[0] + n.x + d.x * k, b[1] + n.y + d.y * k), (c[0] + n.x, c[1] + n.y)]


def rb_polyline_outline(points, width):
    """An open polyline drawn `width` thick, with mitred corners, as one closed outline."""
    P = [Vector(p) for p in points]; dirs = [(b - a).normalized() for a, b in zip(P, P[1:])]
    left, right = [], []
    for i, p in enumerate(P):
        before, after = dirs[max(0, i - 1)], dirs[min(len(dirs) - 1, i)]
        n0, n1 = Vector((-before.y, before.x)), Vector((-after.y, after.x))
        m = (n0 + n1).normalized(); m *= (width / 2) / max(0.3, m.dot(n0))
        left.append(tuple(p + m)); right.append(tuple(p - m))
    return left + right[::-1]
