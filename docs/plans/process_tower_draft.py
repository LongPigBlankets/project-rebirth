"""Free drafts of the Process Tower at true scale, grades 1 to 4 on the same 40 x 40 m.
blender -b --factory-startup --python docs/plans/process_tower_draft.py -- GRADE OUTPUT.png      python3 docs/plans/process_tower_sheet.py joins them.
Shapes only, not game models. The two towers stand as far apart as the plot allows; heights include the pipe on top."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
from draft_shapes import *
from draft_shapes import V
G, OUT = int(sys.argv[sys.argv.index("--")+1]), sys.argv[sys.argv.index("--")+2]
A, B, RA, RB = (11.4, 28.6), (31.1, 8.9), 10., 7.5
HA, HB, SLOTS = {1: (50, 40, 2), 2: (60, 45, 3), 3: (80, 60, 4), 4: (80, 60, 4)}[G]
OX = RED
if G == 2: TEAL[:] = [mat(f"t2{i}", h, .5, .1, .12) for i, h in enumerate(("6d8b8a", "728f8d"))]; CREAM[:] = [mat(f"c2{i}", h, .5, .1, .10) for i, h in enumerate(("a7aaa6", "aeb1ac"))]; OX = DARK
if G == 3: TEAL[:] = [mat("t3", "4f7f82", .32, .25)]; CREAM[:] = [mat("c3", "c9cdca", .30, .45)]; OX = STEEL
WHITE = mat("ceramic", "d9dcd8", .35); GRAPH = mat("graphite", "2c3236", .4, .3); STAIN = mat("stainless", "b4babc", .22, .95); TRIM = mat("trim", "3f8f93", .35)
AMBER = mat("amber", "e9a13a", .3); AMBER.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.95, .42, .06, 1); AMBER.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6
if G == 4: OX = STAIN
GAL = 1.25                                              # how far a gallery stands out

def dome(c, R, z0, rise, m, ribs):
    prof = [(z0+rise*math.sin(t*math.pi/24), R*math.cos(t*math.pi/24)) for t in range(13)]; revolve(c, prof, m); q = lambda r, z, a: (c[0]+(r+.04)*math.cos(a), c[1]+(r+.04)*math.sin(a), z)
    for i in range(ribs): tube([q(r, z, math.tau*i/ribs) for z, r in prof[:11]], .06, DARK if G < 4 else STAIN, .2)
    for t in (3, 6, 9)[:3 if G < 4 else 1]: z, r = prof[t]; tube([q(r, z, math.tau*i/60) for i in range(61)], .05, DARK if G < 4 else STAIN, .05)
def tower(c, R, top, rise, paint, a0, turn, seed):
    """The shell, one section for each slot. Returns the heights where the slots begin and end."""
    e = random.Random(seed); lo = 4.; shell = top-2.6 if R > 8 else top-2.; hi = shell-rise; edges = [lo+(hi-lo)*i/SLOTS for i in range(SLOTS+1)]
    revolve(c, [(0, R+1.1), (.7, R+1.1), (.7, R+.2)], CONC); revolve(c, [(.7, R*.985), (lo, R*.985)], DARK if G < 4 else GRAPH)
    for i in range(10): a = math.tau*(i+.5)/10; o = box(-.75, .75, -.12, .12, .7, 3., GLASS); o.location = (c[0]+math.cos(a)*R*.99, c[1]+math.sin(a)*R*.99, 1.95); o.rotation_euler[2] = a+math.pi/2
    for i, (s0, s1) in enumerate(zip(edges, edges[1:])):
        if G < 3:                                       # plates, riveted at G1 and welded at G2
            n = round((s1-s0)/2.4); h = (s1-s0)/n
            for j in range(n):
                g = 12; off = e.random(); q = 9
                for k in range(g):
                    b = [math.tau*((k+t/q)/g+off/g) for t in range(q+1)]; me = bpy.data.meshes.new("plate"); me.from_pydata([(c[0]+R*math.cos(t), c[1]+R*math.sin(t), z) for z in (s0+j*h, s0+(j+1)*h) for t in b], [], [(t, t+1, q+2+t, q+1+t) for t in range(q)])
                    o = bpy.data.objects.new("plate", me); bpy.context.collection.objects.link(o); add(o, paint[e.randrange(len(paint))], True)
                w = .05 if G == 1 else .025; revolve(c, [(s0+j*h-w, R), (s0+j*h-w, R+w), (s0+j*h+w, R+w), (s0+j*h+w, R)], DARK, 96, False)
        else:                                           # smooth cladding, with bright bands
            revolve(c, [(s0, R), (s1, R)], (paint[0] if G == 3 else WHITE)); n = 3
            for j in range(1, n): z = s0+(s1-s0)*j/n; revolve(c, [(z-.09, R), (z-.09, R+.05), (z+.09, R+.05), (z+.09, R)], STAIN if G == 4 else STEEL, 96, False)
            if G == 4: revolve(c, [(s0+.5, R+.03), (s0+1.5, R+.03)], TRIM)
    for z in edges:
        for u, v in ((-.45, -.05), (.05, .45)): revolve(c, [(z+u, R), (z+u, R+.4), (z+v, R+.4), (z+v, R)], OX, 96, False)
        for i in range(48 if G < 4 else 0): a = math.tau*i/48; tube([(c[0]+(R+.3)*math.cos(a), c[1]+(R+.3)*math.sin(a), z-.6), (c[0]+(R+.3)*math.cos(a), c[1]+(R+.3)*math.sin(a), z+.6)], .07, STEEL)
    for z in edges[1:]:
        ring(c, R+.35, R+GAL, z-.75, GRATE if G < 4 else GRAPH); rail(c, R+GAL-.07, z-.63, m=YEL if G < 4 else STAIN)
        for i in range(24): a = math.tau*i/24; u = V((math.cos(a), math.sin(a), 0)); tube([V((*c, z-.8))+u*(R+GAL-.05), V((*c, z-2.))+u*R], .06, DARK)
    dome(c, R, hi, rise, paint[0] if G < 4 else WHITE, 16)
    if G < 3:                                           # a stair winds up the shell; from G3 there is a lift
        zt = edges[-1]-.7; n = int(zt/.42); turn *= zt/40
        for i in range(n):
            a = a0+turn*i/n; z = zt*(i+1)/n; u = V((math.cos(a), math.sin(a), 0)); t = V((-u.y, u.x, 0)); p = V((*c, z)); q = [p+u*(R+.1)-t*.3, p+u*(R+1.15)-t*.3, p+u*(R+1.15)+t*.3, p+u*(R+.1)+t*.3]
            me = bpy.data.meshes.new("step"); me.from_pydata([*q, *[v-V((0, 0, .08)) for v in q]], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); o = bpy.data.objects.new("step", me); bpy.context.collection.objects.link(o); add(o, GRATE)
        hel = lambda r, dz: [(c[0]+r*math.cos(a0+turn*i/120), c[1]+r*math.sin(a0+turn*i/120), zt*i/120+dz) for i in range(121)]
        tube(hel(R+1.17, 1.1), .045, YEL, .1); tube(hel(R+1.17, .55), .035, YEL, .1); tube(hel(R+1.15, -.05), .10, DARK, .1)
    return edges
def spine(c, R, a, z1, w):
    """G4: the pipes down a shell run in one closed duct."""
    u = V((math.cos(a), math.sin(a), 0)); o = body(-w/2, w/2, -.8, .8, 3., z1, GRAPH, .3); o.location = (c[0]+u.x*(R+.55), c[1]+u.y*(R+.55), (3.+z1)/2); o.rotation_euler[2] = a+math.pi/2
def window(c, R, a, z0, z1):
    """G4: a tall sight glass on each slot shows the trays and the liquid on them."""
    w = .19; q = lambda r, t, z: (c[0]+r*math.cos(t), c[1]+r*math.sin(t), z)
    def strip(r, t0, t1, u, v, m): me = bpy.data.meshes.new("w"); k = 6; me.from_pydata([q(r, t0+(t1-t0)*i/k, z) for z in (u, v) for i in range(k+1)], [], [(i, i+1, k+2+i, k+1+i) for i in range(k)]); o = bpy.data.objects.new("w", me); bpy.context.collection.objects.link(o); add(o, m, True)
    strip(R+.05, a-w*7.5/R, a+w*7.5/R, z0, z1, STAIN); strip(R+.08, a-w*6/R, a+w*6/R, z0+.25, z1-.25, GRAPH); n = round((z1-z0)/1.1)
    for i in range(n): z = z0+.35+(z1-z0-.7)*i/n; strip(R+.11, a-w*5.6/R, a+w*5.6/R, z, z+.42, AMBER)

ground(40, 40); S = -math.pi/2
ea = tower(A, RA, HA, 8., TEAL, math.radians(-15), math.radians(-300), 3); eb = tower(B, RB, HB, 6., CREAM, math.radians(-170), math.radians(320), 5)
for c, R, ed, aa in ((A, RA, ea, S+.62), (B, RB, eb, S-.4)):
    for s0, s1 in zip(ed, ed[1:]):
        if G < 4: [manway(c, R, aa, s0+(s1-s0)*t) for t in (.2, .55)]
        else: window(c, R, aa-.05, s0+2., s1-2.)
# Vapour leaves the domes and goes down to the coolers in the north-east.
lag = LAG if G < 4 else STAIN
tube([(*A, HA-3.4), (*A, HA-.95), (23.4, 32.6, HA-.95), (25.4, 33.2, HA-3), (25.4, 33.2, 9.5)], .95, lag, 1.9)
tube([(*B, HB-2.6), (*B, HB-.65), (38.6, 13.4, HB-.65), (38.6, 19.6, HB-2), (38.6, 19.6, 26), (37.4, 24.6, 9.)], .65, lag, 1.5)
if G < 4:
    for y in (25., 33.): drum((23.8, y, 7.6), (39., y, 7.6), 1.9, CREAM[0], (.18, .82)); drum((24.6, y+4., 3.), (38.6, y+4., 3.), 1.5, TEAL[0], (.2, .8)); tube([(31, y, 5.8), (31, y+4, 5.), (31, y+4, 4.4)], .35, lag, .7)
# Side draws: one from every slot and one from the bottom, down to the pipe rack in the south-west.
RACK = 5.2; hues = [LAG, RED, STEEL, DARK, STEEL] if G < 3 else [STEEL, LAG, TEAL[0], STEEL, LAG]
if G < 4:
    for i in range(SLOTS+1):
        z = 7.6 if i == SLOTS else ea[SLOTS-i]-4.; a = -1.98+.13*i; p = nozzle(A, RA, a, z, .42, hues[i], 1.2); y = 13.8-.85*i
        tube([p-V((math.cos(a), math.sin(a), 0))*.1, (p.x, p.y-.5, z), (p.x, p.y-.5, RACK+.8), (p.x, y, RACK+.8), (p.x, y, RACK+.3), (1.2, y, RACK+.3)], .33, hues[i], .9)
        z = 7. if i == SLOTS else eb[SLOTS-i]-3.; a = 2.72+.13*i; p = nozzle(B, RB, a, z, .34, hues[-1-i], .9); y = 9.2-.75*i
        tube([p, (p.x-.4, p.y, z), (p.x-.4, p.y, RACK+.7), (p.x-.4, y, RACK+.7), (p.x-1.4, y, RACK+.25), (1.2, y, RACK+.25)], .26, hues[-1-i], .8)
    frame(2., 19.6, 5.4, 14.6, RACK)
    for i in range(5):
        x = 3.2+3.4*i
        if G == 1: box(x-.8, x+.8, 7.6, 11.2, .25, .6, CONC); drum((x, 7.9, 1.4), (x, 9.6, 1.4), .55, (RED, TEAL[0], STEEL)[i % 3], (.5,), .6); tube([(x, 9.6, 1.4), (x, 10.6, 1.4)], .35, DARK)
        else: box(x-1., x+1., 6.2, 11.6, .25, .6, CONC); body(x-.75, x+.75, 6.5, 9.2, .6, 2.5, TEAL[0] if i % 2 else CREAM[0], .2); tube([(x, 9.2, 1.5), (x, 11.2, 1.5)], .5, STEEL); tube([(x, 11.2, 1.5), (x, 11.25, 1.5)], .75, DARK)
        tube([(x, 10.4, 1.6), (x, 10.4, RACK)], .16, lag)
if G == 1:
    box(1.5, 10., .9, 4.3, .25, 3.3, BRICK); box(1.1, 10.4, .5, 4.7, 3.3, 3.55, DARK); [box(x, x+1.5, .84, .9, 1.3, 2.6, GLASS) for x in (4., 6., 8.)]; box(2., 3.1, .84, .9, .25, 2.5, RED)
if G == 1:                                              # the rest of the plot: every piece belongs to the oil's way through
    def shell(a, b, r, m, saddle):                      # a lying vessel with a bolted head at each end
        drum(a, b, r, m, (.22, .78), saddle); a, b = V(a), V(b); d = (b-a).normalized(); L = (b-a).length
        for t in (.12, .88): p = a+d*L*t; tube([p-d*.16, p-d*.02], r*1.14, STEEL); tube([p+d*.02, p+d*.16], r*1.14, STEEL)
    def wheel(x, y, z): tube([(x, y, z), (x, y, z+.5)], .06, DARK); revolve((x, y), [(z+.5, .22), (z+.5, .34), (z+.58, .34), (z+.58, .22)], RED, 24)
    # Crude comes in at the west edge: strainer, charge pump, desalter, big tower.
    tube([(0, 16.1, 1.1), (2.2, 16.1, 1.1)], .45, DARK, .5); revolve((2.7, 16.1), [(.25, .8), (2.1, .8), (2.5, .4), (2.5, 0)], RED, 32); box(3.7, 7.1, 15.3, 16.9, .25, .6, CONC); tube([(3.4, 16.1, 1.3), (4.6, 16.1, 1.3)], .55, STEEL); tube([(5., 16.1, 1.3), (6.9, 16.1, 1.3)], .62, TEAL[0])
    tube([(4.2, 16.1, 1.6), (4.2, 16.1, 3.4), (8., 16.1, 3.4), (8., 16.1, 5.6), (15.8, 16.1, 5.6)], .4, DARK, .7)
    frame(16.4, 23., 15.4, 17.6, 3.6); shell((15.6, 16.5, 5.6), (23.9, 16.5, 5.6), 1.4, STEEL, 1.4); tube([(16.9, 17.4, 5.2), (15.2, 19.8, 5.2)], .4, DARK)
    # Hot products warm the crude in four shells, two on two, in front of the rack.
    for y in (1.7, 3.7):
        for z, m in ((1.35, STEEL), (3.05, RED)): shell((11.2, y, z), (18.2, y, z), .72, m, z-.85)
        [tube([(x, y, 1.9), (x, y, 2.5)], .22, LAG) for x in (12.6, 16.8)]; tube([(12.6, y, 3.7), (12.6, y, 4.6), (12.6, 6.6, 4.6), (12.6, 6.6, 5.4)], .22, LAG, .5)
    # The kettle that boils the foot of the small tower, and the pit that takes the oil out of its water.
    shell((20.9, 9.6, 1.75), (20.9, 15., 1.75), 1., CREAM[0], 1.1); tube([(20.9, 13.4, 2.7), (20.9, 13.4, 4.2), (24.2, 12.9, 4.2)], .4, LAG, .6); tube([(21.8, 11., 1.2), (23., 10.6, 1.2)], .25, DARK)
    for a in ((19., 22.6, .8, 1.1), (19., 22.6, 5.3, 5.6), (19., 19.3, .8, 5.6), (22.3, 22.6, .8, 5.6), (19., 22.6, 3., 3.2)): box(*a, .25, 1.5, CONC)
    box(19.3, 22.3, 1.1, 5.3, .25, 1.1, GLASS); box(18.9, 22.7, 3.5, 4.3, 1.5, 1.6, GRATE); [tube([(18.9, y, 2.6), (22.7, y, 2.6)], .04, YEL) for y in (3.5, 4.3)]
    # Two receivers on the rack, and a valve station where the products leave at the west edge.
    for x in (3., 11.2): shell((x, 10.65, 6.6), (x+6.8, 10.65, 6.6), .78, (CREAM[0], TEAL[0])[x > 5], 1.4)
    for y, r, m in [(13.8-.85*i, .33, hues[i]) for i in range(3)]+[(9.2-.75*i, .26, hues[-1-i]) for i in range(3)]: tube([(1.2, y, RACK+.3), (.9, y, RACK+.3), (.9, y, 1.1), (0, y, 1.1)], r, m if m != YEL else STEEL, .5); box(.6, 1.2, y-.3, y+.3, 1.9, 2.5, DARK); tube([(1.2, y, 2.2), (1.6, y, 2.2)], .07, DARK); tube([(1.58, y, 2.2), (1.66, y, 2.2)], .3, RED)
    # A steel water box behind the small tower cools the last cut in a coil; transformer and switchgear stand in the corner.
    for a in ((27., 39.4, 18.6, 18.8), (27., 39.4, 22.4, 22.6), (27., 27.2, 18.6, 22.6), (39.2, 39.4, 18.6, 22.6)): box(*a, .25, 4.6, RED)
    box(27.2, 39.2, 18.8, 22.4, .25, 4.1, GLASS); [tube([(27.8, y, 4.25), (38.7, y, 4.25)], .2, STEEL) for y in (19.3, 20.1, 20.9, 21.7)]; [box(x-.1, x+.1, 18.45, 18.6, .25, 4.6, DARK) for x in (28, 30.4, 32.8, 35.2, 37.6, 39.2)]
    box(37.3, 39.5, .5, 2., .25, .5, CONC); box(37.6, 39.2, .7, 1.8, .5, 2.3, STEEL); [tube([(x, 1.25, 2.3), (x, 1.25, 3.)], .1, RED) for x in (37.9, 38.4, 38.9)]
if G in (2, 3):                                         # a bank of fans over the rack cools the products in air
    tiers = (9.2,) if G == 2 else (9.2, 13.4)
    for z in tiers: frame(2., 19.6, 5.4, 14.6, z-.8); body(1.4, 20.2, 4.8, 15.2, z-.8, z+.6, CREAM[0] if G == 2 else TEAL[0], .15); box(1.6, 20., 4.76, 4.82, z-.45, z+.25, DARK)
    [fan(3.6+3.55*i, y, tiers[-1]+.6, 1.5) for i in range(5) for y in (7.3, 12.7)]
    m = CREAM[0] if G == 2 else WHITE; body(1.2, 10.6, .7, 4.2, .25, 4., m, .15); box(2., 10., .62, .7, 2., 3.2, GLASS); box(1.2, 10.6, .66, .7, .5, .9, OX if G == 2 else TEAL[0])
    [body(11.4+1.7*i, 12.9+1.7*i, 1., 3., .25, 2.7, TEAL[0], .1) for i in range(2)]
if G == 3:                                              # a lift between the towers, with bridges to both
    x, y = 21.6, 18.6; top = ea[-1]+1.8
    for a in (-1.2, 1.2):
        for b in (-1.2, 1.2): box(x+a-.12, x+a+.12, y+b-.12, y+b+.12, .25, top, DARK)
    n = int(top/2.6)
    for i in range(n):
        z = .25+top*i/n; w = top/n
        for q0, q1 in (((-1.2, -1.2), (1.2, -1.2)), ((1.2, -1.2), (1.2, 1.2)), ((1.2, 1.2), (-1.2, 1.2)), ((-1.2, 1.2), (-1.2, -1.2))): tube([(x+q0[0], y+q0[1], z), (x+q1[0], y+q1[1], z+w)], .06, DARK); tube([(x+q0[0], y+q0[1], z+w), (x+q1[0], y+q1[1], z+w)], .06, DARK)
    body(x-1., x+1., y-1., y+1., 21., 23.6, YEL, .1); body(x-1.5, x+1.5, y-1.5, y+1.5, top, top+1.8, DARK, .1)
    for c, R, ed in ((A, RA, ea), (B, RB, eb)):
        d = (V((*c, 0))-V((x, y, 0))); L = d.length-R-GAL+.2; d = d.normalized(); s = V((-d.y, d.x, 0))
        for z in ed[1:]:
            tube([V((x, y, z-.72))+d*1.2, V((x, y, z-.72))+d*L], .5, GRATE); [tube([V((x, y, z+.35))+d*1.2+s*k, V((x, y, z+.35))+d*L+s*k], .04, YEL) for k in (-.5, .5)]
if G >= 3:                                              # the third, small tank: 2 m across, 10 m tall
    c = (17.2, 2.4); m = CREAM[0] if G == 3 else WHITE; revolve(c, [(.25, 1.5), (.5, 1.5), (.5, .9)], CONC, 40); revolve(c, [(.5, .8), (1.4, 1.), (9.1, 1.)], m, 48); revolve(c, [(9.1+.9*math.sin(t*math.pi/16), math.cos(t*math.pi/16)) for t in range(9)], m, 48)
    [revolve(c, [(z, 1.), (z, 1.08), (z+.16, 1.08), (z+.16, 1.)], OX, 48, False) for z in (1.5, 4.2, 6.8, 9.)]; tube([(c[0], c[1]+.9, 7.6), (c[0], c[1]+2., 7.6), (c[0], c[1]+2., 5.4)], .18, lag, .4); tube([(c[0]+1.12, c[1]-.2, .5), (c[0]+1.12, c[1]-.2, 9.3)], .05, YEL); tube([(c[0]+1.12, c[1]+.2, .5), (c[0]+1.12, c[1]+.2, 9.3)], .05, YEL)
if G == 4:                                              # closed machinery fills the rest of the plot and joins the towers
    spine(A, RA, -2.0, ea[-1]-1., 3.4); spine(B, RB, 2.9, eb[-1]-1., 2.6)
    body(.8, 20.6, 5., 16., .25, 9.4, GRAPH, .9); body(1.6, 19.8, 4.7, 15.4, 3.6, 7.4, WHITE, .5); box(2.4, 19., 4.62, 4.72, 4.6, 6.4, GLASS); [fan(3.7+3.5*i, y, 9.4, 1.4, STAIN, .35) for i in range(5) for y in (7.6, 12.6)]
    body(22.6, 39.4, 21., 39.4, .25, 10.6, GRAPH, 1.); body(22.2, 39.7, 22.2, 38.2, 4., 8.4, WHITE, .5); [fan(26.+4.9*i, y, 10.6, 1.9, STAIN, .35) for i in range(3) for y in (25., 30.2, 35.4) if (i, y) != (0, 35.4)]
    body(1.2, 14.2, .6, 4., .25, 4.2, WHITE, .4); box(1.9, 13.5, .52, .62, 1.7, 3.3, GLASS); box(1.4, 14., .54, .62, .7, .95, TRIM)
    x, y = 21.4, 18.8; body(x-1.6, x+1.6, y-1.6, y+1.6, .25, ea[-1]+2., WHITE, .4); box(x-.7, x+.7, y-1.66, y-1.6, 3., ea[-1], GLASS); box(x-1.66, x-1.6, y-.7, y+.7, 3., ea[-1], GLASS)
    for c, R, ed in ((A, RA, ea), (B, RB, eb)):
        d = (V((*c, 0))-V((x, y, 0))); L = d.length-R+.1; d = d.normalized(); a = math.atan2(d.y, d.x)
        for z in ed[1:]: o = body(-L/2, L/2, -1., 1., 0, 2.4, GRAPH, .25); m = V((x, y, z+.4))+d*L/2; o.location = m; o.rotation_euler[2] = a; o = box(-L/2+.3, L/2-.3, -1.04, 1.04, 0, 1., GLASS); o.location = m+V((0, 0, .1)); o.rotation_euler[2] = a
    for c, R, z in ((A, RA, 47.), (B, RB, 27.)):         # an inspection robot travels round the shell on a rail
        ring(c, R, R+.35, z, STAIN, .3); a = S-.72; u = V((math.cos(a), math.sin(a), 0)); o = body(-.9, .9, -.6, .6, 0, 1.6, OX if 0 else mat("robot", "d9822b", .4), .2); o.location = V((*c, z+.2))+u*(R+.8); o.rotation_euler[2] = a+math.pi/2
if G in (2, 3): tube([(0, 18.4, 1.4), (1.1, 18.4, 1.4), (1.1, 18.4, 6.), (3.6, 21.9, 6.)], .5, DARK, .7)
for x, y in ((10.6, 4.9), (23.6, 1.), (24.6, 2.)) if G == 1 else ((12.6, 1.6) if G < 4 else (15.2, 1.2), (20.6, 2.6), (22.4, 1.4)): person(x, y)
pickup(8, -6.6); [box(-7.4, -7., 34, 34.4, z, z+10, YEL if i % 2 == 0 else DARK) for i, z in enumerate(range(0, HA, 10))]
shoot(OUT, (17.0, 17, 32.5), 118, 1000, 1500, dict(pole=(-7.2, 34.2, HA), a=(*A, HA), b=(*B, HB), third=(17.2, 1.4, 9)))
