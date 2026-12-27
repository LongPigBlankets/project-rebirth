"""Free drafts at true scale: the Gas Reactor, one machine in three grades on 18 x 18 m, up to 25 m tall, and a G2 with
both attachments beside it. Every grade keeps what the one below has and adds a piece: G2 a regenerator and a solids feeder, G3 a high-pressure stage.
blender -b --factory-startup --python docs/plans/gas_reactor_draft.py -- g1|g2|g3|fitted OUTPUT.png"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
exec((HERE/"cracker_draft.py").read_text().split("\nground(20, 26)")[0].split("sys.dont_write_bytecode = True\n", 1)[1])      # the shapes and paints of the Cracker's drafts
# Owner, 27 December: no terracotta. Stainless steel, cream, off-white, white and dark metal; purple, yellow and teal only by exception.
OX = mat("white paint", "dcdcd6", .42, .05); SMOOTH = mat("off-white enamel", "d9d4c6", .3, .05); CREAMY = mat("cream", "cbbf9f", .55, .03); TEAL = mat("teal", "3f7476", .4, .15); RUST = mat("worn dark metal", "4a4744", .7, .35, .22); TIMBER = mat("dark plate", "55524d", .8, .2, .15)
PATCH = [mat(f"scrap{i}", h, .7, .08, q) for i, (h, q) in enumerate((("c9bd9f", .42), ("4a4744", .3), ("d8d6cd", .3), ("b9b6ab", .4), ("d3c9ae", .45), ("8b8f8f", .35)))]; RED = mat("grey", "8d9292", .5, .2); import draft_shapes; draft_shapes.RED = mat("pickup", "5b6063", .5, .2)
GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.1; GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .22, .02, 1)
FIT = WHAT == "fitted"; G = 2 if FIT else int(WHAT[1]); AIM = (9., 8.6, 10.6); SCALE = 41
C = (7.4, 10.); R = 4.1; TOP = (20.6, 23., 25.)[G-1]; Z0 = 4.4                         # the vessel: 8.2 m across, in the same place at every grade
def pad(x0, x1, y0, y1): box(x0, x1, y0, y1, -.02, .25, CONC); [box(v-.04, v+.04, y0, y1, .25, .256, DARK) for v in range(int(x0)+6, int(x1), 6)]; [box(x0, x1, v-.04, v+.04, .25, .256, DARK) for v in range(int(y0)+6, int(y1), 6)]
def bay(side, t, m=YEL):
    """A closed flange where an attachment of 6 m bolts on; three to a side."""
    p, q = {"W": ((.9, t, 1.05), (.05, t, 1.05)), "E": ((17.1, t, 1.05), (17.95, t, 1.05)), "N": ((t, 17.1, 1.05), (t, 17.95, 1.05))}[side]; p, q = V(p), V(q); u = (q-p).normalized()
    tube([p, q], .34, LAG if G > 1 else RUST); tube([q-u*.22, q-u*.02], .58, m); box(p.x-.3, p.x+.3, p.y-.3, p.y+.3, .25, .8, DARK)
def octa(r, prof, m): return revolve(C, prof, m, 8, False)
def reactor():
    box(C[0]-5.3, C[0]+5.3, C[1]-5.3, C[1]+5.3, .25, .55, CONC); BODY = (PATCH[0], OX, INOX)[G-1]; TRIM = (WORN, PURPLE, LILA)[G-1]; PIPE = (RUST, LAG, INOX)[G-1]; FR = (RUST, DARK, BRUSH)[G-1]; H = TOP-(3.4 if G < 3 else 3.)       # H: where the round head begins
    revolve(C, [(.5, R*.98), (1., R*.98), (1., R*.9), (Z0, R*.9)], FR, 64); [box(C[0]+R*.9*math.cos(a)-.55, C[0]+R*.9*math.cos(a)+.55, C[1]+R*.9*math.sin(a)-.55, C[1]+R*.9*math.sin(a)+.55, 1.1, 3.1, PANE) for a in (-1.57, 0.)]
    revolve(C, [(Z0-.2, R*.92), (Z0, R+.02), (H-1.6, R+.02)]+[(H-1.6+2.6*math.sin(t*math.pi/16), max(1., (R+.02)*math.cos(t*math.pi/16))) for t in range(1, 9)], BODY, 96); revolve(C, [(H+.8, 1.15), (H+1.5, 1.15), (H+1.5, 1.4), (H+1.8, 1.4), (H+1.8, 0)], PIPE, 48)
    for z in (H-3.4,)*(G < 3): revolve(C, [(z, R+.03), (z, R+.08), (z+1.3, R+.08), (z+1.3, R+.03)], TRIM, 96)
    if G == 1:                                     # riveted hoops and odd plates, over a boiler shell
        [ring(C, R, R+.2, z, RUST, .22) for z in (6.8, 9.2, 11.6, 14.)]; e = random.Random(5)
        for a, z in ((-1.9, 7.2), (-1.35, 9.6), (-.75, 7.2), (-.3, 12.), (-1.1, 12.), (-.1, 9.6), (.3, 7.2)):
            m = e.choice(PATCH[2:5]); vs = [(C[0]+q*math.cos(a+w), C[1]+q*math.sin(a+w), z+k) for q in (R, R+.07) for k in (0, 1.9) for w in (0, .1, .2, .3)]; me = bpy.data.meshes.new("plate"); me.from_pydata(vs, [], [(8+i, 9+i, 13+i, 12+i) for i in range(3)]+[(8, 12, 4, 0), (11, 3, 7, 15), (8, 0, 3, 11), (12, 15, 7, 4)]); o = bpy.data.objects.new("plate", me); bpy.context.collection.objects.link(o); add(o, m)
    if G == 2: [ring(C, R, R+.09, z, DARK, .1) for z in (7.8, 10.4, 13., 15.6)]
    if G == 3:                                     # an eight-sided stainless casing with cut shoulders; the round vessel shows only at its head
        octa(0, [(1.2, 5.2), (3.6, 5.2), (4.6, 4.75), (17.6, 4.75), (18.7, 4.5)], INOX); octa(0, [(5.2, 4.8), (15.4, 4.8)], SMOOTH); [tube([(C[0]+4.82*math.cos(k*math.tau/8), C[1]+4.82*math.sin(k*math.tau/8), z) for z in (4.6, 17.6)], .13, INOX) for k in range(8)]; octa(0, [(15.7, 4.85), (17., 4.85)], LILA)
    # What tells it apart: a tall sight glass on the glowing bed, facing the front.
    a = -1.178 if G == 3 else -1.05; r = (4.75*math.cos(math.pi/8) if G == 3 else R); u = V((math.cos(a), math.sin(a), 0)); s = V((-u.y, u.x, 0)); w = (.5, .6, .8)[G-1]
    for z, h in (((6.9, 1.2), (11., 1.2)), ((6.2, 1.6), (9.9, 2.6), (14.6, 1.6)), ((5.8, 2.), (8.1, 1.7), (11.3, 1.9), (13.5, 1.8)))[G-1]:
        for grow, out, m in ((.22, .14, FR), (0., .20, GLOW)):
            q = [V((*C, 0))+u*(r+o_)+s*x for o_ in (-.35, out) for x in (-w-grow, w+grow)]; me = bpy.data.meshes.new("glass"); me.from_pydata([(p.x, p.y, zz) for zz in (z-grow, z+h+grow) for p in q], [], [(2, 3, 7, 6), (0, 2, 6, 4), (3, 1, 5, 7), (6, 7, 5, 4), (0, 1, 3, 2)]); o = bpy.data.objects.new("glass", me); bpy.context.collection.objects.link(o); add(o, m)
    # Feed gas goes round the foot in a ring and in through many nozzles.
    RR = R+(1.15 if G < 3 else 1.55); zr = 3.; P = [(C[0]+RR*math.cos(t*math.tau/40), C[1]+RR*math.sin(t*math.tau/40), zr) for t in range(41)]; tube(P, .42, PIPE, .01); N = (6, 10, 8)[G-1]
    [tube([(C[0]+q*math.cos(t*math.tau/N+.3), C[1]+q*math.sin(t*math.tau/N+.3), z) for q, z in ((RR, zr), (RR, zr+1.5), (R-.2, zr+1.9))], .2, PIPE, .4) for t in range(N)]
    # Blower: a big snail casing with its motor, in the front corner.
    b = (3.3, 2.5); drum((b[0], b[1]-.95, 2.35), (b[0], b[1]+.95, 2.35), 1.85, (PATCH[3], WHITE, INOX)[G-1], ()); tube([(b[0], b[1]-1.05, 2.35), (b[0], b[1]-.6, 2.35)], .75, DARK)
    tube([(b[0], b[1]+.7, 2.35), (b[0]+.0, b[1]+1.5, 2.35)], .3, STEEL); tube([(b[0]+1.3, b[1], 3.4), (b[0]+2.6, b[1], 3.4), (C[0]-.9, C[1]-RR, zr)], .55, PIPE, .9); box(.6, 6., .7, 4.4, .25, .5, CONC); tube([(0, 2.5, 1.05), (.9, 2.5, 1.05), (.9, 1.2, 1.05), (b[0], 1.2, 2.35), (b[0], 1.7, 2.35)], .4, PIPE, .5)
    # Hot gas leaves over the top, down through the cooler, a slim upright, into the drum at the front where liquids drop out.
    K = (15.5, 8.4); kh = (13.4, 15.6, 17.4)[G-1]; tube([(*C, H+1.6), (*C, TOP-.62), (K[0], K[1], TOP-.62), (K[0], K[1], kh)], .62, PIPE, 1.7)
    if G < 3: column(K, 1.55, kh+.4, (PATCH[4], LAG)[G-1], (), TRIM, 2)
    else: revolve(K, [(.25, 2.1), (1.2, 2.1), (1.8, 1.85), (kh-1., 1.85), (kh+.3, .8)], INOX, 8, False); [revolve(K, [(z, 1.9), (z+1.1, 1.9)], LILA, 8, False) for z in ()]
    y = 2.6; shell((7.4, y, 2.3), (13., y, 2.3), 1.35, TEAL); tube([(K[0], K[1]-1.4, 2.1), (K[0], 6.5, 2.1), (12.2, 6.5, 2.1), (12.2, 3.8, 2.1)], .42, PIPE, .5); tube([(8.6, y, 3.5), (8.6, y, 4.5), (8.6, 4.4, 4.5), (17.3, 4.9, 4.5), (17.3, 4.9, 1.05), (18., 4.9, 1.05)], .36, PIPE, .7); tube([(10.2, y, 1.), (10.2, .6, .65), (10.2, 0, .65)], .2, DARK, .3)
    F = (14.9, 14.4)
    if G == 1:                                     # where G2 adds its machines, G1 only has a pump, loose drums and a store of catalyst
        pump(15.8, 2.6, DARK); [revolve((14.6+.8*k, 1.), [(.25, .32), (1.25, .32)], (DARK, PATCH[2], TEAL, PATCH[5])[k], 20) for k in range(4)]; box(13.4, 16.6, 13., 16., .25, .4, TIMBER); [box(13.5+1.1*a, 14.4+1.1*a, 13.1+1.*k, 13.9+1.*k, .4, 1.25+.85*(a == 1), (PATCH[4], TIMBER)[k % 2]) for a in range(3) for k in range(3)]
    else:                                          # a regenerator burns the used catalyst clean, a hopper and a closed screw bring solids
        M = (CREAMY, SMOOTH)[G-2]; T = (17.5, 19.)[G-2]; drum_up(F, 1.95, 3.6, 5.6, T-4., M); [revolve(F, [(z, 1.97), (z, 2.02), (z+1., 2.02), (z+1., 1.97)], TRIM, 64) for z in ()]; [box(F[0]+a*1.95-.15, F[0]+a*1.95+.15, F[1]+q*1.95-.15, F[1]+q*1.95+.15, .25, 9.6, FR) for a in (-1, 1) for q in (-1, 1)]
        for z in (6., 9.8): ring(F, 1.9, 2.75, z, FR if G == 3 else GRATE); rail(F, 2.7, z+.1, m=BRUSH if G == 3 else YEL)
        tube([(*F, T-2.4), (*F, T+1.6)], .55, PIPE); revolve(F, [(T+1.6, .55), (T+1.6, .75), (T+2.4, .75), (T+2.4, .5)], TRIM, 32); tube([(F[0]-1.2, F[1]-.6, T-5.), (C[0]+3., C[1]+1.8, T-1.6)], .5, M); tube([(F[0]-1.4, F[1]-.6, 6.), (C[0]+3.4, C[1]+1.6, 4.2)], .5, M)
        legs(13.9, 17.4, .5, 4., 3., 2, 2, FR, .16); [loft(13.9, 17.4, .5, 4., .3 if G == 2 else .8, lv, m) for lv, m in (([(2.6, 1.3), (4., 0), (6.6, 0)], (PALE, INOX)[G-2]), ([(5.5, -.05), (6.2, -.05)], DARK))]; box(14.4, 16.9, 1., 3.5, 6.5, 6.66, COKE); tube([(15.6, 2.3, 2.3), (10.2, 7.1, 8.4)], .48, PIPE)
    if G == 3:                                     # the high-pressure stage: a closed set of pumps under a row of slim forged bottles
        loft(.4, 2.2, 4.9, 15.8, .4, [(.25, 0), (3., 0), (3.5, .3)], INOX); loft(.36, 2.24, 4.86, 15.84, .4, [(2., 0), (2.7, 0)], DARK); [revolve((1.3, 5.9+1.75*k), [(3.4, .62), (8.6, .62), (9.2, .4), (9.5, .16), (9.9, .16)], INOX if k % 2 else SMOOTH, 32) for k in range(6)]; tube([(1.3, 5.9, 9.9), (1.3, 14.65, 9.9), (1.3, 14.65, 9.9)], .16, INOX); tube([(1.3, 5.9, 9.9), (1.3, 5.2, 9.9), (4.2, 7.2, 9.9)], .16, INOX)
    # Frame and decks: salvaged girders at G1, a full steel frame at G2, only slim walkways at G3.
    if G < 3:
        Q = 5.35; top = H-1.2; L = (9.4, top) if G == 1 else (8.4, 13.2, top)
        [box(C[0]+a*Q-w, C[0]+a*Q+w, C[1]+b_*Q-w, C[1]+b_*Q+w, .25, top+.1, FR) for w in (.2,) for a in (-1, 1) for b_ in (-1, 1)]
        for i, z in enumerate(L):
            for a in (-1, 1): box(C[0]+a*Q-.13, C[0]+a*Q+.13, C[1]-Q, C[1]+Q, z-.35, z-.08, FR); box(C[0]-Q, C[0]+Q, C[1]+a*Q-.13, C[1]+a*Q+.13, z-.35, z-.08, FR)
            ring(C, R+.1, Q+.35, z-.08, TIMBER if G == 1 else GRATE); rail(C, Q+.3, z)
            z1 = L[i-1] if i else .4
            if G == 2: tube([(C[0]+Q, C[1]-Q, z1), (C[0]+Q, C[1]+Q, z-.3)], .09, FR); tube([(C[0]+Q, C[1]+Q, z1), (C[0]+Q, C[1]-Q, z-.3)], .09, FR)
        if G == 1: tube([(C[0]+Q, C[1]-Q, .4), (C[0]+Q, C[1]+Q, 9.)], .11, RUST); tube([(C[0]-Q, C[1]-Q, 9.4), (C[0]+Q, C[1]-Q, top-.3)], .11, RUST)
        lx = C[0]+Q+.55; [tube([(lx, C[1]-4.6+q, .25), (lx, C[1]-4.6+q, top+1.1)], .05, YEL) for q in (0, .5)]; [tube([(lx, C[1]-4.6, z*.4), (lx, C[1]-4.1, z*.4)], .03, YEL) for z in range(1, int(top/.4)+2)]
    else:
        for z in (10.2, 18.): revolve(C, [(z, 4.7), (z, 5.85), (z+.12, 5.85), (z+.12, 4.7)], BRUSH, 8, False); rail(C, 5.75, z+.1, m=BRUSH)
        lx = C[0]+5.95; [tube([(lx, C[1]-.25+q, .25), (lx, C[1]-.25+q, 19.2)], .05, YEL) for q in (0, .5)]; [tube([(lx, C[1]-.25, z*.4), (lx, C[1]+.25, z*.4)], .03, YEL) for z in range(1, 48)]
    [body(3.+1.9*i, 4.7+1.9*i, 16.2, 17.4, .25, 2.5, (PATCH[3], PALE, INOX)[G-1], .08) for i in range(4)]
    if G < 3: shell((1.1, 14.9, 1.5), (1.1, 8., 1.5), .8, (PATCH[3], WHITE)[G-1])
    return dict(vessel=(C[0]-R*.72, C[1]-R*.72, 14.), glass=tuple(V((*C, (7.4, 10.6, 9.4)[G-1]))+u*(r+.3)), regen=(F[0]+1.4, F[1]-1.4, 13.6), feeder=(16.6, .5, 5.), high=(1.3, 5.3, 7.6), ring=(C[0]+RR*.25, C[1]-RR, 3.), blower=(b[0], b[1]-.9, 2.6), cooler=(K[0]+1.2, K[1]-1.2, 10.), drum=(9.6, 1.25, 2.6), top=(11., 11.4, TOP-.3))
if not FIT:
    box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 18, 0, 18); MARKS = reactor(); MARKS["over"] = MARKS.pop("top"); bay("E", 15.); people((12.4, .8), (17.4, 11.6)); pickup(4, -4.4)
else:
    AIM = (3.6, 9., 9.); SCALE = 48; box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 18, 0, 18); pad(-12, 0, 0, 18); pad(18, 20, 12, 18); [box(*q, .25, .27, YEL) for q in ((-.08, .08, 0, 18), (17.92, 18.08, 12, 18))]
    MARKS = reactor(); MARKS.pop("top"); old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parents[1]/"assets/buildings/steelworks/salvage/compressor_beam.glb")); new = [o for o in bpy.data.objects if o not in old]
    for o in [o for o in new if o.parent not in new]: o.location.x += -6; o.location.y += 9; o.location.z += .02
    for o in new:
        if any(k in o.name.lower() for k in ("medium", "far", "lod1", "lod2", "col")): o.hide_render = True
    print("COMPRESSOR", [(o.name, o.type, o.hide_render) for o in new][:20])
    # Heat Exchanger, 2 x 6 m, as drafted before.
    x = 19.; box(18.1, 19.9, 12.5, 17.5, .25, .4, DARK)
    for z, m in ((1.45, BLUE), (3.15, PALE)): shell((x, 12.45, z), (x, 17.55, z), .68, m, z-.9)
    MARKS = dict(reactor=MARKS["vessel"], compressor=(-6., 3., 6.), exchanger=(19.6, 13., 3.4)); people((-1.2, 1.2), (12.4, .8)); pickup(4, -4.4)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.hide_render and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
print("ON THE PLOT", [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)]); shoot(OUT, AIM, SCALE, 1300, 1300, MARKS, samples=28, **VIEW)
