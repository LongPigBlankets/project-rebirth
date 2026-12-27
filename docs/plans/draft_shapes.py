"""Shapes shared by the free drafts in this folder (process_tower_draft.py, reformer_draft.py). Not for game models.
X east, Y north, Z up, metres from the plot's south-west corner."""
import bpy, json, math, random
from bpy_extras.object_utils import world_to_camera_view as see
from mathutils import Vector as V
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def mat(name, hexa, rough=.6, metal=0., rust=0., scale=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    lin = lambda h: tuple(((int(h[i:i+2], 16)/255)**2.2) for i in (0, 2, 4))+(1,)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Base Color"].default_value = lin(hexa)
    if rust:
        t = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale*.22); no = n.new("ShaderNodeTexNoise"); no.inputs["Detail"].default_value = 9; no.inputs["Scale"].default_value = 1.6
        r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .64-rust*.25; r.color_ramp.elements[1].position = .80-rust*.15; r.color_ramp.elements[0].color = lin(hexa); r.color_ramp.elements[1].color = lin("6b4a3a")
        l.new(t.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], no.inputs[0]); l.new(no.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
    return m
TEAL = [mat(f"teal{i}", h, .62, 0, .34) for i, h in enumerate(("6f8f8c", "7c9a95", "64827f", "87968f"))]
CREAM = [mat(f"cream{i}", h, .62, 0, .30) for i, h in enumerate(("b9b39c", "aaa58f", "c2bca6"))]
DARK = mat("dark", "3c4145", .6, .2); STEEL = mat("steel", "8b9194", .42, .7, .15); RUST = mat("rust", "80503a", .8, .1); CONC = mat("concrete", "9c988e", .9); GRATE = mat("grate", "5a5f60", .6, .5)
YEL = mat("yellow", "d0a32c", .6); BRICK = mat("brick", "8c5442", .9); LAG = mat("lagging", "b9bcbb", .35, .7); RED = mat("oxide", "8a4636", .6, 0, .2); GROUND = mat("ground", "8d846f", 1.); PERSON = mat("person", "d2622a", .8); GLASS = mat("glass", "27343a", .1)
def add(ob, m, smooth=False):
    ob.data.materials.append(m)
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    return ob
def box(x0, x1, y0, y1, z0, z1, m): bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object; o.scale = (x1-x0, y1-y0, z1-z0); return add(o, m)
def revolve(c, prof, m, n=96, sm=True):
    vs = [(c[0]+r*math.cos(math.tau*i/n), c[1]+r*math.sin(math.tau*i/n), z) for z, r in prof for i in range(n)]
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    me = bpy.data.meshes.new("rev"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("rev", me); bpy.context.collection.objects.link(o); add(o, m, sm)
    if sm: bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=.6); o.select_set(False)
    return o
def tube(pts, r, m, bend=1.):
    c = bpy.data.curves.new("tube", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; s = c.splines.new("POLY"); P = [V(p) for p in pts]; out = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]):
        k = min(bend, (b-a).length/2.01, (d-b).length/2.01); p, q = b+(a-b).normalized()*k, b+(d-b).normalized()*k
        out += [(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in (i/6 for i in range(7))]
    out.append(P[-1]); s.points.add(len(out)-1)
    for q, p in zip(s.points, out): q.co = (*p, 1)
    o = bpy.data.objects.new("tube", c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def drum(a, b, r, m, saddles=(.2, .8), foot=0.):
    a, b = V(a), V(b); d = b-a; L = d.length; o = revolve((0, 0), [(0, 0), (.0, r*.35), (r*.12, r*.72), (r*.38, r), (L-r*.38, r), (L-r*.12, r*.72), (L, r*.35), (L, 0)], m, 48); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d); o.location = a
    h = d.normalized()
    for t in saddles:
        p = a+d*t; w = .3; w2 = r*.8
        if abs(h.x) > .5: box(p.x-w, p.x+w, p.y-w2, p.y+w2, foot, p.z-r*.55, CONC)
        elif abs(h.y) > .5: box(p.x-w2, p.x+w2, p.y-w, p.y+w, foot, p.z-r*.55, CONC)
def ring(c, r0, r1, z, m, t=.12): revolve(c, [(z, r0), (z, r1), (z+t, r1), (z+t, r0), (z, r0)], m, 96, False)
def rail(c, r, z, a0=0., a1=math.tau, m=YEL):
    n = max(6, int((a1-a0)*r/1.6)); P = [(c[0]+r*math.cos(a0+(a1-a0)*i/n), c[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    for h in (.55, 1.1): tube([(x, y, z+h) for x, y in P], .035, m, .1)
    for x, y in P: tube([(x, y, z), (x, y, z+1.1)], .035, m)

def nozzle(c, R, a, z, r, m, out=1.1):
    u = V((math.cos(a), math.sin(a), 0)); p = V((*c, z)); tube([p+u*(R-.1), p+u*(R+out)], r, m); tube([p+u*(R+.02), p+u*(R+.12)], r*1.55, RED); tube([p+u*(R+out-.35), p+u*(R+out-.22)], r*1.45, STEEL); return p+u*(R+out)
def manway(c, R, a, z):
    u = V((math.cos(a), math.sin(a), 0)); p = V((*c, z)); tube([p+u*(R-.1), p+u*(R+.45)], .75, DARK); tube([p+u*(R+.45), p+u*(R+.6)], .92, STEEL)
def person(x, y, z=.25): tube([(x, y, z), (x, y, z+1.45)], .22, PERSON); bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(x, y, z+1.68)); add(bpy.context.object, CREAM[0], True)


def body(x0, x1, y0, y1, z0, z1, m, cut=.5):
    """A closed panel body with cut-back edges."""
    o = box(x0, x1, y0, y1, z0, z1, m); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.select_set(False)
    b = o.modifiers.new("cut", "BEVEL"); b.width = cut; b.segments = 2; return o
def fan(x, y, z, r, m=None, rim=.7):
    """An air cooler's fan, blowing up out of a deck at height z."""
    revolve((x, y), [(z, r*1.02), (z+rim, r*1.06), (z+rim, r), (z, r*.98)], m or STEEL, 40); revolve((x, y), [(z+.05, 0), (z+.05, r)], DARK, 40); revolve((x, y), [(z+.45, 0), (z+.45, r*.2), (z+.2, r*.2)], STEEL, 20)
    for i in range(6): a = math.tau*i/6; tube([(x+r*.15*math.cos(a), y+r*.15*math.sin(a), z+.32), (x+r*.93*math.cos(a), y+r*.93*math.sin(a), z+.32)], .13, LAG)
def frame(x0, x1, y0, y1, z, m=None, step=6.):
    """Posts, beams and braces under a deck."""
    m = m or DARK; n = max(1, round((x1-x0)/step)); X = [x0+(x1-x0)*i/n for i in range(n+1)]
    for x in X: [box(x-.18, x+.18, y-.18, y+.18, .25, z, m) for y in (y0, y1)]; box(x-.15, x+.15, y0, y1, z-.4, z, m)
    for y in (y0, y1): box(x0, x1, y-.12, y+.12, z-.4, z, m); [(tube([(a, y, .4), (b, y, z-.4)], .07, m), tube([(b, y, .4), (a, y, z-.4)], .07, m)) for a, b in zip(X, X[1:])]
def ground(w, d): box(-400, 500, -400, 500, -.3, -.02, GROUND); box(0, w, 0, d, -.02, .25, CONC); [box(v-.04, v+.04, 0, d, .25, .256, DARK) for v in range(5, w, 5)]; [box(0, w, v-.04, v+.04, .25, .256, DARK) for v in range(5, d, 5)]
def pickup(x, y): box(x, x+5, y, y+2, .55, 1.3, RED); box(x+1.6, x+3.6, y+.1, y+1.9, 1.3, 2.1, GLASS); [tube([(x+q, y+w, .42), (x+q, y+w+.3, .42)], .42, DARK) for q in (1., 4.) for w in (-.1, 1.8)]
def shoot(out, aim, scale, w, h, marks, d=(-.50, -1., .62), samples=48):
    sc = bpy.context.scene; wo = bpy.data.worlds.new("w"); sc.world = wo; wo.use_nodes = True; n = wo.node_tree.nodes["Background"].inputs; n[0].default_value = (.62, .72, .84, 1); n[1].default_value = .75
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(-32))); L = bpy.context.object.data; L.energy = 3.6; L.angle = .02; L.color = (1, .93, .82)
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co); sc.camera = co; cam.type = "ORTHO"; cam.ortho_scale = scale; d = V(d).normalized(); co.location = V(aim)+d*220; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.clip_end = 800
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); top = max((o.matrix_world @ V(v)).z for o in bpy.data.objects if o.type in ("MESH", "CURVE") for v in o.evaluated_get(dg).bound_box)
    json.dump(dict(top=top, **{k: tuple(see(sc, co, V(p)))[:2] for k, p in marks.items()}), open(out+".json", "w")); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
