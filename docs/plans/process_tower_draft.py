"""Free draft of the Process Tower G1 at true scale: 40 x 40 m, one tower 20 m across and 50 m tall, one 15 m across and 40 m tall.
blender -b --factory-startup --python docs/plans/process_tower_draft.py -- OUTPUT.png
Shapes only, not a game model. X east, Y north, Z up, metres from the plot's south-west corner."""
import bpy, math, random, sys
from mathutils import Vector as V
OUT = sys.argv[sys.argv.index("--")+1]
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

def tower(c, R, top, cuts, dome, paint, a0, turn, seed):
    e = random.Random(seed); lo = 4.; revolve(c, [(0, R+1.1), (.7, R+1.1), (.7, R+.2)], CONC)
    revolve(c, [(.7, R*.985), (lo, R*.985)], DARK)                                     # the skirt, with doors
    for i in range(10):
        a = math.tau*(i+.5)/10; p = V((math.cos(a), math.sin(a), 0)); o = box(-.75, .75, -.12, .12, .7, 3., GLASS); o.location = (c[0]+p.x*R*.99, c[1]+p.y*R*.99, 1.95); o.rotation_euler[2] = a+math.pi/2
    z = lo; k = 0; course = 2.4; edges = [lo, *cuts, top-dome]
    for s0, s1 in zip(edges, edges[1:]):                                               # one slot after another
        n = round((s1-s0)/course); h = (s1-s0)/n
        for j in range(n):
            g = 12; off = e.random()
            for i in range(g):
                m = paint[e.randrange(len(paint))]; q = 9; b = [math.tau*((i+t/q)/g+off/g) for t in range(q+1)]
                me = bpy.data.meshes.new("plate"); me.from_pydata([(c[0]+R*math.cos(t), c[1]+R*math.sin(t), zz) for zz in (s0+j*h, s0+(j+1)*h) for t in b], [], [(t, t+1, q+2+t, q+1+t) for t in range(q)]); o = bpy.data.objects.new("plate", me); bpy.context.collection.objects.link(o); add(o, m, True)
            revolve(c, [(s0+j*h-.05, R), (s0+j*h-.05, R+.05), (s0+j*h+.05, R+.05), (s0+j*h+.05, R)], DARK, 96, False)
    for z in edges:                                                                    # flanges where a slot begins, with a gallery
        revolve(c, [(z-.45, R), (z-.45, R+.45), (z-.05, R+.45), (z-.05, R)], RED, 96, False); revolve(c, [(z+.05, R), (z+.05, R+.45), (z+.45, R+.45), (z+.45, R)], RED, 96, False)
        for i in range(48): a = math.tau*i/48; tube([(c[0]+(R+.32)*math.cos(a), c[1]+(R+.32)*math.sin(a), z-.6), (c[0]+(R+.32)*math.cos(a), c[1]+(R+.32)*math.sin(a), z+.6)], .07, STEEL)
    for z in edges[1:]:
        ring(c, R+.4, R+1.75, z-.75, GRATE); rail(c, R+1.68, z-.63)
        for i in range(24): a = math.tau*i/24; u = V((math.cos(a), math.sin(a), 0)); tube([V((*c, z-.8))+u*(R+1.7), V((*c, z-2.2))+u*R], .06, DARK)
    prof = [(top-dome+dome*math.sin(t*math.pi/2/12), R*math.cos(t*math.pi/2/12)) for t in range(13)]; revolve(c, prof, paint[0])
    for i in range(16): a = math.tau*i/16; tube([(c[0]+(r+.04)*math.cos(a), c[1]+(r+.04)*math.sin(a), z) for z, r in prof[:11]], .06, DARK, .2)
    for t in (3, 6, 9): z, r = prof[t]; tube([(c[0]+(r+.04)*math.cos(math.tau*i/60), c[1]+(r+.04)*math.sin(math.tau*i/60), z) for i in range(61)], .05, DARK, .05)
    # A stair winds up the shell from the ground to the highest gallery.
    zt = edges[-1]-.7; n = int(zt/.42)
    for i in range(n):
        a = a0+turn*i/n; z = zt*(i+1)/n; u = V((math.cos(a), math.sin(a), 0)); t = V((-u.y, u.x, 0)); p = V((*c, z)); q = [p+u*(R+.1)-t*.3, p+u*(R+1.4)-t*.3, p+u*(R+1.4)+t*.3, p+u*(R+.1)+t*.3]
        me = bpy.data.meshes.new("step"); me.from_pydata([*q, *[v-V((0, 0, .08)) for v in q]], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); o = bpy.data.objects.new("step", me); bpy.context.collection.objects.link(o); add(o, GRATE)
    hel = lambda r, dz: [(c[0]+r*math.cos(a0+turn*i/90), c[1]+r*math.sin(a0+turn*i/90), zt*i/90+dz) for i in range(91)]
    tube(hel(R+1.42, 1.1), .045, YEL, .1); tube(hel(R+1.42, .55), .035, YEL, .1); tube(hel(R+1.4, -.05), .10, DARK, .1)
    return edges
def nozzle(c, R, a, z, r, m, out=1.1):
    u = V((math.cos(a), math.sin(a), 0)); p = V((*c, z)); tube([p+u*(R-.1), p+u*(R+out)], r, m); tube([p+u*(R+.02), p+u*(R+.12)], r*1.55, RED); tube([p+u*(R+out-.35), p+u*(R+out-.22)], r*1.45, STEEL); return p+u*(R+out)
def manway(c, R, a, z):
    u = V((math.cos(a), math.sin(a), 0)); p = V((*c, z)); tube([p+u*(R-.1), p+u*(R+.45)], .75, DARK); tube([p+u*(R+.45), p+u*(R+.6)], .92, STEEL)
def person(x, y, z=.25): tube([(x, y, z), (x, y, z+1.45)], .22, PERSON); bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(x, y, z+1.68)); add(bpy.context.object, CREAM[0], True)

A, B = (13., 27.), (30., 10.5); S, W_, E_, N_ = -math.pi/2, math.pi, 0., math.pi/2
box(-400, 500, -400, 500, -.3, -.02, GROUND); box(0, 40, 0, 40, -.02, .25, CONC); [box(v-.04, v+.04, 0, 40, .25, .256, DARK) for v in range(5, 40, 5)]; [box(0, 40, v-.04, v+.04, .25, .256, DARK) for v in range(5, 40, 5)]
tower(A, 10., 47.4, (22.,), 8., TEAL, math.radians(-15), math.radians(-300), 3); tower(B, 7.5, 38., (18.,), 6., CREAM, math.radians(-170), math.radians(320), 5)
for c, R, zs, aa in ((A, 10., (6.5, 13., 25., 31., 36.), S+.62), (B, 7.5, (6.5, 12., 21., 26., 29.5), S-.4)): [manway(c, R, aa, z) for z in zs]
# Overhead vapour: out of each dome, down to a cooler and a receiver on the east and the north-east.
tube([(13, 27, 46.8), (13, 27, 49.05), (24.6, 31.5, 49.05), (27, 32.5, 47), (27, 32.5, 9.5)], .95, LAG, 1.9)
tube([(30, 10.5, 37.5), (30, 10.5, 39.35), (38.6, 14.5, 39.35), (38.6, 20.4, 38), (38.6, 20.4, 26), (37.2, 24.5, 9.)], .65, LAG, 1.5)
for y in (24.5, 32.5): drum((24.5, y, 7.6), (38.8, y, 7.6), 1.9, CREAM[1], (.18, .82))
for y in (24.5, 32.5): [ring((26.5+4.3*i, y), 0, .01, .2, DARK) for i in range(1)]; drum((24.8, y+4., 3.0), (38.4, y+4., 3.0), 1.5, TEAL[1], (.2, .8)); tube([(31, y, 5.8), (31, y+4, 5.), (31, y+4, 4.4)], .35, LAG, .7)
box(24, 39.4, 20.9, 22.1, 5.0, 5.12, GRATE); [tube([(x, 21.5, .25), (x, 21.5, 5.)], .12, DARK) for x in (24.4, 31.5, 39)]; [tube([(24, y, 5.7), (39.4, y, 5.7)], .04, YEL) for y in (20.95, 22.05)]
# Side draws: one from every slot, down the shell to the pipe rack on the south-west, each with its own colour.
RACKZ = 5.2; cols = [LAG, RED, STEEL, DARK]
for i, (z, a) in enumerate(((36.5, -1.98), (27., -1.85), (18.5, -1.72), (8.5, -1.59))):
    p = nozzle(A, 10., a, z, .42, cols[i], 1.2+.0*i); y = 13.6-1.0*i; tube([p-V((math.cos(a), math.sin(a), 0))*.1, (p.x, p.y-.5, z), (p.x, p.y-.5, RACKZ+.8), (p.x, y, RACKZ+.8), (p.x, y, RACKZ+.3), (1.2, y, RACKZ+.3)], .36, cols[i], .9)
for i, (z, a) in enumerate(((29.5, 2.75), (22., 2.9), (15., 3.05), (7.5, 3.2))):
    p = nozzle(B, 7.5, a, z, .34, cols[3-i], 1.0); y = 9.6-.9*i; tube([p, (p.x-.4, p.y, z), (p.x-.4, p.y, RACKZ+.7), (p.x-.4, y, RACKZ+.7), (p.x-.4-1., y, RACKZ+.25), (1.2, y, RACKZ+.25)], .28, cols[3-i], .8)
for x in (2., 8., 14., 19.5):
    for y in (6.2, 14.2): box(x-.18, x+.18, y-.18, y+.18, .25, RACKZ, DARK)
    box(x-.15, x+.15, 6., 14.4, RACKZ-.4, RACKZ, DARK)
for x0, x1 in ((2, 8), (8, 14), (14, 19.5)): tube([(x0, 6.2, .4), (x1, 6.2, RACKZ-.4)], .07, DARK); tube([(x1, 6.2, .4), (x0, 6.2, RACKZ-.4)], .07, DARK)
# Pumps under the rack, a control hut and the crude feed.
for i in range(5):
    x = 3.2+3.4*i; box(x-.8, x+.8, 8.2, 11.8, .25, .6, CONC); drum((x, 8.5, 1.4), (x, 10.2, 1.4), .55, (RED, TEAL[0], STEEL)[i % 3], (.5,), .6); tube([(x, 10.2, 1.4), (x, 11.2, 1.4)], .35, DARK); tube([(x, 11., 1.6), (x, 11., RACKZ)], .16, LAG)
box(1.5, 10., 1.2, 4.6, .25, 3.3, BRICK); box(1.1, 10.4, .8, 5.0, 3.3, 3.55, DARK); [box(x, x+1.5, 1.14, 1.2, 1.3, 2.6, GLASS) for x in (4., 6., 8.)]; box(2., 3.1, 1.14, 1.2, .25, 2.5, RED)
tube([(0, 19., 1.4), (1.2, 19., 1.4), (1.2, 19., 6.), (4.7, 22.9, 6.)], .5, DARK, .7)
for x, y in ((12.5, 2.6), (16, 4.6), (21.5, 3.), (22.5, 17.5), (35, 21.5)): person(x, y, 5.12 if y == 21.5 else .25)
# A pickup and a 10 m pole outside the plot, for scale.
box(8, 13, -6.6, -4.6, .55, 1.3, RED); box(9.6, 11.6, -6.5, -4.7, 1.3, 2.1, GLASS); [tube([(x, y, .42), (x, y+.3, .42)], .42, DARK) for x in (9., 12.) for y in (-6.7, -4.8)]
[box(-5.4, -5.1, 30, 30.3, z, z+5, YEL if i % 2 == 0 else DARK) for i, z in enumerate(range(0, 50, 5))]
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .72, .84, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(-32))); bpy.context.object.data.energy = 3.6; bpy.context.object.data.angle = .02; bpy.context.object.data.color = (1, .93, .82)
cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co); sc.camera = co; cam.type = "ORTHO"; cam.ortho_scale = 70; aim = V((17.5, 17, 20)); d = V((-.50, -1., .62)).normalized(); co.location = aim+d*160; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.clip_end = 600
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1500, 1500; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
top = max((o.matrix_world @ V(v)).z for o in bpy.data.objects if o.type in ("MESH",) for v in o.bound_box); print("highest mesh", round(top, 2))
from bpy_extras.object_utils import world_to_camera_view as see
import json; bpy.context.view_layer.update(); json.dump({k: tuple(see(sc, co, V(p)))[:2] for k, p in dict(a0=(23, 27, 13), a1=(23, 27, 31), b0=(37.5, 10.5, 11), b1=(37.5, 10.5, 25), pole=(-5.2, 30, 50), top_a=(13, 27, 50), top_b=(30, 10.5, 40)).items()}, open(OUT+".json", "w"))
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
