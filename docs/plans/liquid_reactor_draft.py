"""Free drafts at true scale: the Liquid Reactor, one machine in four grades on 18 x 18 m (owner, 27 December 2026: Tech Levels 1, 2, 4 and 5+). A stirred,
heated kettle stands in the same place at every grade, with its drive on top. G1 is timber, brick and salvage; G2 a closed steel kettle with proper pipes; G3 adds a
high-pressure vessel fed with hydrogen and a second kettle; G4 a sealed, lined section for dangerous chemicals.
blender -b --factory-startup --python docs/plans/liquid_reactor_draft.py -- g1|g2|g3|g4 OUTPUT.png [plain] [back]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
exec((HERE/"gas_reactor_draft.py").read_text().split("\nFIT =")[0].split("sys.dont_write_bytecode = True\n", 1)[1])      # shapes, and the palette without terracotta
G = int(WHAT[1]); BACK = "back" in sys.argv; PLAIN = "plain" in sys.argv; U = V((0, 0, 1))
WOOD = mat("old timber", "7d6a50", .9, 0, .15); PLANK = mat("planks", "8f7c5f", .9, 0, .2); STAVE = mat("staves", "846c4d", .85, 0, .2); OLDB = mat("old brick", "837062", .95, 0, .1); SOAP = mat("mix", "d3cdb2", .25); SACK = mat("sacks", "b7ad94", .95); CORR = mat("corrugated", "8b8f8e", .6, .4, .4); BRASS = mat("coupling", "b08a3c", .4, .7)
C = (7.2, 10.2)                                       # the kettle's middle
at = lambda c, r, a, z: V((c[0]+r*math.cos(a), c[1]+r*math.sin(a), z))
def pad(x0, x1, y0, y1): box(x0, x1, y0, y1, -.02, .25, CONC); [box(v-.04, v+.04, y0, y1, .25, .256, DARK) for v in range(int(x0)+6, int(x1), 6)]; [box(x0, x1, v-.04, v+.04, .25, .256, DARK) for v in range(int(y0)+6, int(y1), 6)]
def ladder_(x, y, z0, z1, ax=0, m=YEL): u = (.45, 0) if ax else (0, .45); [tube([(x+u[0]*s, y+u[1]*s, z0), (x+u[0]*s, y+u[1]*s, z1)], .05, m) for s in (0, 1)]; [tube([(x, y, z0+.4*k), (x+u[0], y+u[1], z0+.4*k)], .03, m) for k in range(1, int((z1-z0)/.4))]
def fence(P, z, m, h=(.55, 1.1), t=.035):
    for a, b in zip(P, P[1:]): n = max(1, round(math.dist(a, b)/1.6)); [tube([(*a, z+q), (*b, z+q)], t, m) for q in h]; [tube([(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, z+q) for q in (0, h[-1])], t, m) for i in range(n+1)]
def vat(c, r, z0, z1, m=STAVE, hoops=4, lid=True):
    """A tank of wooden staves with iron hoops."""
    n = 26
    for k in range(n): a = math.tau*k/n; w = math.pi*r/n*.96; o = box(-.07, .07, -w, w, z0, z1, m); o.location = at(c, r-.05, a, (z0+z1)/2); o.rotation_euler = (0, 0, a)
    revolve(c, [(z0, 0), (z0, r-.08), (z1-.15, r-.08), (z1-.15, 0)], m, 40); [ring(c, r-.02, r+.05, z0+(z1-z0)*(i+.5)/hoops, RUST, .1) for i in range(hoops)]
    if lid: revolve(c, [(z1, r+.1), (z1+.08, r+.1), (z1+.5, .3), (z1+.5, 0)], PLANK, 14, False)
def boards(x0, x1, y0, y1, z, m=None, hole=None, t=.09):
    """A plank floor, with a round hole for the kettle."""
    n = round((x1-x0)/.32)
    for i in range(n):
        a, b = x0+(x1-x0)*i/n+.015, x0+(x1-x0)*(i+1)/n-.015; mid = (a+b)/2; q = hole and hole[2]**2-(mid-hole[0])**2
        for u, v in (((y0, hole[1]-q**.5), (hole[1]+q**.5, y1)) if q and q > 0 else ((y0, y1),)): box(a, b, u, v, z-t, z, m or PLANK)
def paddles(c, r, z, n, m, deep=.7, bar=.1):
    for k in range(n): a = math.tau*k/n+.5; tube([(*c, z+.45), at(c, r, a, z+.12)], bar, m); [tube([at(c, r*f, a, z+.2), at(c, r*f, a, z-deep)], bar*1.5, m) for f in (.45, .72, .96)]
def motor_(p, r, L, m, up=True):
    p = V(p); d = U if up else V((1, 0, 0)); tube([p, p+d*L], r, m); tube([p+d*L, p+d*(L+.12)], r*1.08, DARK); tube([p-d*.1, p+d*.06], r*1.25, DARK); [tube([p+d*(.12+(L-.24)*k/7)-d*.03, p+d*(.12+(L-.24)*k/7)+d*.03], r*1.06, m) for k in range(8)]
def kettle(c, r, z0, z1, m, rise=.42, n=96, neck=.55): revolve(c, [(z0, .5), (z0+r*.18, r*.6), (z0+r*.36, r*.92), (z0+r*.5, r), (z1, r)]+[(z1+r*rise*math.sin(t*math.pi/16), max(neck, r*math.cos(t*math.pi/16))) for t in range(1, 9)], m, n); return z1+r*rise
def drive(c, z, h, r, m, post, mm, glass=False):
    """The stirrer's drive on a lid: a lantern of four posts in which the thick coupling turns, a gearbox and an upright motor."""
    ring(c, .3, r+.25, z, post, .18); [tube([at(c, r, math.pi/4+k*math.pi/2, z), at(c, r, math.pi/4+k*math.pi/2, z+h)], .11, post) for k in range(4)]; ring(c, .2, r+.25, z+h, post, .2)
    tube([(*c, z), (*c, z+h)], .16, STEEL); revolve(c, [(z+h*.32, 0), (z+h*.32, r*.62), (z+h*.48, r*.62), (z+h*.48, r*.35), (z+h*.54, r*.35), (z+h*.54, r*.62), (z+h*.7, r*.62), (z+h*.7, 0)], BRASS if G < 4 else INOX, 40)
    k = z+h+.2; revolve(c, [(k, 0), (k, r*.95), (k+r*.5, r*.95), (k+r*.8, r*.6), (k+r*.8, 0)], m, 40); motor_((*c, k+r*.8), r*.55, r*1.9, mm); return k+r*2.8
def gal(c, r0, r1, z, m, rl, a0=0., a1=math.tau, posts=0, foot=.25, n=None):
    if n: revolve(c, [(z-.12, r0), (z-.12, r1), (z, r1), (z, r0), (z-.12, r0)], m, n, False)
    else: ring(c, r0, r1, z-.12, m)
    ring(c, r1-.12, r1+.02, z-.34, m, .3); rail(c, r1-.06, z, a0, a1, rl); [tube([at(c, r1+.08, math.tau*(k+.5)/posts, foot), at(c, r1+.08, math.tau*(k+.5)/posts, z)], .11, m) for k in range(posts)]
def exchanger(a, b, r, m, end=STEEL):
    a, b = V(a), V(b); u = (b-a).normalized(); tube([a, b], r, m, .01); [tube([p-u*q, p+u*q], r*1.18, end) for p, q in ((a+u*.35, .07), (a+u*.55, .07), (b-u*.35, .07), (b-u*.55, .07))]
def saddle(x, y, z0, z1, w, along='x', m=CONC): box(x-.2, x+.2, y-w, y+w, z0, z1, m) if along == 'x' else box(x-w, x+w, y-.2, y+.2, z0, z1, m)
def flanged(P, r, m, bend=.5, k=1.5): tube(P, r, m, bend); P = [V(p) for p in P]; [tube([p-(q-p).normalized()*0, p+(q-p).normalized()*.12], r*k, STEEL if G > 1 else RUST) for p, q in ((P[0], P[1]), (P[-1], P[-2]))]


def g1():
    """Timber, brick and salvage: an open iron kettle over a brick fire, stirred by a lorry's engine through its rear axle."""
    r = 2.75; ZL, ZD = 4.75, 3.75                       # the kettle's lip and the timber floor round it
    revolve(C, [(.25, 3.35), (2.35, 3.35), (2.55, 3.15), (2.55, 2.5)], OLDB, 40, False); [ring(C, 3.3, 3.42, .55+.42*k, CONC, .04) for k in range(5)]
    [ring(C, 3.33, 3.45, z, RUST, .1) for z in (1.1, 2.05)]                                   # iron hoops hold the brickwork
    box(C[0]-1.0, C[0]+1.0, C[1]-3.75, C[1]-2.9, .25, 1.95, OLDB); box(C[0]-.55, C[0]+.55, C[1]-3.82, C[1]-3.7, .45, 1.35, DARK); box(C[0]-.35, C[0]+.35, C[1]-3.84, C[1]-3.8, .5, .85, GLOW)
    revolve(C, [(2.4, r*.95), (2.9, r), (ZL, r), (ZL, r+.16), (ZL+.1, r+.16), (ZL+.1, r-.1), (2.9, r-.1)], PATCH[0], 72); [ring(C, r, r+.1, z, RUST, .14) for z in (3.1, 4.25)]; revolve(C, [(ZL-.5, r-.1), (ZL-.5, 0)], SOAP, 72, False); paddles(C, r-.35, ZL-.35, 4, RUST)
    # Timber floor on posts round the kettle, with braces, a stair and a timber rail.
    x0, x1, y0, y1 = 2.6, 11.8, 5.6, 14.8
    P = [(x, y) for x in (2.8, 11.6) for y in (5.8, 10.2, 14.6)]+[(7.2, 14.6)]; [box(x-.15, x+.15, y-.15, y+.15, .25, ZD-.1, WOOD) for x, y in P]
    [box(x-.12, x+.12, y0, y1, ZD-.4, ZD-.09, WOOD) for x in (2.8, 11.6)]; [box(x0, x1, y-.12, y+.12, ZD-.68, ZD-.4, WOOD) for y in (5.8, 14.6)]
    for x in (2.8, 11.6): [tube([(x, y+s*.1, ZD-1.6), (x, y+s*1.3, ZD-.4)], .08, WOOD) for y in (5.8, 10.2, 14.6) for s in (-1, 1) if y0 < y+s*1.3 < y1]
    boards(x0, x1, y0, y1, ZD, hole=(*C, r+.12)); fence([(x1-.1, 7.2), (x1-.1, y1-.1), (x0+.1, y1-.1), (x0+.1, y0+.1), (x1-.1, y0+.1), (x1-.1, 6.0)], ZD, WOOD, (.5, 1.0), .06)
    for s in (0, 1): tube([(11.8, 6.1+s*1.0, ZD-.05), (15.0, 6.1+s*1.0, .3)], .1, WOOD); tube([(11.8, 6.1+s*1.0, ZD+.95), (15.0, 6.1+s*1.0, 1.3)], .05, WOOD); tube([(15.0, 6.1+s*1.0, .25), (15.0, 6.1+s*1.0, 1.3)], .06, WOOD)
    [box(11.95+3.05*k/13-.15, 11.95+3.05*k/13+.15, 6.05, 7.15, ZD-3.45*(k+.5)/13-.04, ZD-3.45*(k+.5)/13+.03, PLANK) for k in range(13)]
    # The drive: two timber trestles carry a beam; on it the lorry's axle, one half-shaft down into the kettle, a wheel on the other; the engine sits on the floor behind.
    H = 7.5
    for x in (3.4, 11.0): [tube([(x, C[1]+s*1.5, ZD), (x, C[1]+s*.3, H)], .15, WOOD) for s in (-1, 1)]; box(x-.1, x+.1, C[1]-.95, C[1]+.95, ZD+1.7, ZD+1.9, WOOD); tube([(x, C[1], ZD+1.8), (x+(1.5 if x < 7 else -1.5), C[1], H-.1)], .1, WOOD)
    [box(3.1, 11.3, C[1]+s*.36-.11, C[1]+s*.36+.11, H-.05, H+.33, WOOD) for s in (-1, 1)]; box(C[0]-.6, C[0]+.6, C[1]-.55, C[1]+.55, H+.33, H+.45, RUST)
    tube([(*C, ZL-.6), (*C, H+1.7)], .12, STEEL); bpy.ops.mesh.primitive_uv_sphere_add(radius=.48, location=(*C, H+.75)); add(bpy.context.object, RUST, True); tube([(*C, H+.45), (*C, H+1.5)], .2, RUST)
    revolve(C, [(H+1.5, .2), (H+1.5, .85), (H+1.78, .85), (H+1.78, .62), (H+1.62, .3), (H+1.62, 0)], DARK, 40); [tube([at(C, .35, math.tau*k/5, H+1.7), at(C, .7, math.tau*k/5, H+1.75)], .07, STEEL) for k in range(5)]
    tube([(C[0], C[1]+.4, H+.75), (C[0], 13.3, 5.35)], .1, STEEL); [tube([V((C[0], C[1]+.5+2.7*f, H+.75-2.35*f-.0))-V((0, .1, 0)), V((C[0], C[1]+.5+2.7*f, H+.75-2.35*f))+V((0, .1, 0))], .2, DARK) for f in (.02, .98)]
    body(6.7, 7.7, 13.1, 14.5, 4.45, 5.45, DARK, .08); box(6.85, 7.55, 13.3, 14.3, 5.45, 5.7, TEAL); box(6.5, 7.9, 13.2, 14.4, ZD, 4.45, WOOD); tube([(7.8, 13.9, 5.3), (8.3, 13.9, 5.3), (8.3, 13.9, 6.6)], .08, RUST, .2)
    # Brick chimney behind, with its low flue.
    box(1.0, 2.5, 15.6, 17.1, .25, 1.4, OLDB); box(1.2, 2.3, 15.8, 16.9, 1.4, 9.2, OLDB); box(1.08, 2.42, 15.68, 17.02, 9.2, 9.5, OLDB); [box(1.16, 2.34, 15.76, 16.94, z, z+.1, RUST) for z in (3.6, 6.2, 8.5)]; box(1.4, 2.1, 16., 16.7, 9.5, 9.52, DARK); tube([(4.9, 12.7, .95), (2.0, 16.3, .95)], .55, OLDB)
    # Two tanks on a brick and timber stand feed the kettle by their own weight: one of wooden staves, one a patched steel tank.
    [box(x-.35, x+.35, y-.35, y+.35, .25, 2.2, OLDB) for x in (13.5, 16.7) for y in (9.0, 12.2, 15.4)]; [box(x-.16, x+.16, 8.6, 15.8, 2.2, 2.5, WOOD) for x in (13.5, 16.7)]; boards(13.1, 17.1, 8.6, 15.8, 2.62)
    a, b = (15.1, 10.4), (15.1, 14.0); vat(a, 1.6, 2.62, 6.0); revolve(b, [(2.62, 1.55), (6.3, 1.55), (6.75, .5), (6.75, 0)], PATCH[3], 48); [ring(b, 1.55, 1.63, z, RUST, .12) for z in (3.4, 4.7, 6.1)]; tube([(*b, 6.7), (*b, 7.0)], .4, RUST)
    for c, z in ((a, 3.0), (b, 3.0)): tube([(c[0]-1.5, c[1], z), (12.3, c[1], z), (12.3, c[1], 5.5), (9.9 if c is a else 9.1, 10.9 if c is a else 12.0, 5.3)], .11, RUST, .3); tube([(12.75, c[1], z), (12.75, c[1], z+.45)], .05, RUST); ring((12.75, c[1]), .12, .2, z+.42, DARK, .05)
    # In front: a tank wagon's barrel takes the finished mix, on brick piers, with a hand pump; a timber hoist lifts sacks to the floor.
    shell((6.6, 2.6, 2.1), (13.6, 2.6, 2.1), 1.3, PATCH[2]) ; [box(x-.4, x+.4, 1.5, 3.7, .25, 1.35, OLDB) for x in (8.3, 11.9)]; [tube([(x-.1, 2.6, 2.1), (x+.1, 2.6, 2.1)], 1.36, RUST) for x in (8.3, 11.9)]; tube([(10.1, 2.6, 3.3), (10.1, 2.6, 3.7)], .45, RUST)
    tube([(C[0]+1.6, C[1]-2.3, 2.9), (C[0]+2.2, C[1]-3.9, 2.9), (C[0]+2.2, 2.6, 4.1), (C[0]+2.2, 2.6, 3.3)], .14, RUST, .4); tube([(13.7, 2.6, 1.3), (14.6, 2.6, 1.1), (15.4, 3., .9), (18., 3., .9)], .13, RUST, .3); revolve((15.6, 2.4), [(.25, .4), (.35, .4), (.35, .22), (1.5, .22), (1.5, 0)], DARK, 24); tube([(15.6, 2.4, 1.4), (16.5, 2.1, 2.0)], .05, STEEL)
    x, y = 3.4, 4.7; box(x-.17, x+.17, y-.17, y+.17, .25, 7.0, WOOD); tube([(x, y, 6.8), (x-.2, y-2.6, 7.2)], .12, WOOD); tube([(x, y, 5.2), (x-.13, y-1.8, 7.0)], .09, WOOD); tube([(x-.2, y-2.5, 7.1), (x-.2, y-2.5, 3.0)], .03, STEEL); revolve((x-.2, y-2.5), [(2.1, .38), (2.95, .45), (2.95, .4), (2.4, .33)], RUST, 24); tube([(x-.35, y-.35, 1.3), (x+.35, y-.35, 1.3)], .22, WOOD)
    e = random.Random(3); box(.5, 2.4, .6, 3.4, .25, .42, PLANK); [box(.6+.62*i, 1.18+.62*i, .7+.86*j, 1.5+.86*j, .42+.27*k, .67+.27*k, SACK) for i in range(3) for j in range(3) for k in range(1+(i+j) % 3)]
    [revolve((4.7+.75*k, .95+.12*(k % 2)), [(.25, .3), (1.15, .3), (1.15, .27), (1.1, 0)], (DARK, PATCH[2], TEAL)[k], 20) for k in range(3)]
    # A roof of old sheets over the firewood and coal.
    [box(x-.1, x+.1, y-.1, y+.1, .25, z, WOOD) for x in (4.2, 8.0, 11.8) for y, z in ((15.4, 2.95), (17.6, 2.35))]
    for k in range(27): xx = 4.0+.3*k; me = bpy.data.meshes.new("s"); h = .04*(k % 2); me.from_pydata([(xx, 15.2, 3.05+h), (xx+.3, 15.2, 3.09-h), (xx+.3, 17.85, 2.4-h), (xx, 17.85, 2.36+h)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o); add(o, CORR)
    [tube([(4.4+.02*j, 15.7+.27*i+.13*(j % 2), .45+.24*j), (7.6-.03*j, 15.7+.27*i+.13*(j % 2), .45+.24*j)], .12, WOOD) for i in range(6) for j in range(6)]; heap(10., 16.4, 1.2, 1.0, 4)
    return dict(kettle=(C[0]-2.3, C[1]-1.7, 4.4), stirrer=(C[0]+.5, C[1]-.3, H+1.6), fire=(C[0], C[1]-3.8, 1.2), feed=(16.2, 9.3, 4.6), product=(11., 1.4, 2.4), engine=(7.6, 13.4, 5.6), hoist=(3.2, 2.3, 6.9))


def g2():
    """A closed steel kettle with a steam jacket, a geared motor on top, real tanks, a condenser and flanged pipes."""
    r = 3.0; z0, z1 = 1.7, 7.0; ZG = 6.7; M = PATCH[4]; FR = mat("frame steel", "646c70", .5, .35)
    revolve(C, [(.25, 3.5), (.6, 3.5), (.6, 0)], CONC, 64); [tube([at(C, 2.6, math.tau*(k+.5)/6, .6), at(C, 2.6, math.tau*(k+.5)/6, 3.0)], .24, FR) for k in range(6)]
    top = kettle(C, r, z0, z1, OX); [ring(C, r, r+.09, z, FR, .12) for z in (3.4, 5.9)]; revolve(C, [(3.6, r+.02), (3.7, r+.2), (5.6, r+.2), (5.7, r+.02)], LAG, 72); [ring(C, r+.18, r+.23, z, STEEL, .06) for z in (4.2, 4.9)]
    ring(C, .5, 1.05, top-.05, FR, .2); T_ = drive(C, top+.15, 1.5, .78, FR, FR, TEAL)
    gal(C, r+.05, 4.35, ZG, GRATE, YEL, -.35, math.tau-.75, 8); ladder_(C[0]+4.45*math.cos(-.55), C[1]+4.45*math.sin(-.55), .25, ZG+1.1)
    a = -1.9; p = at(C, r*.62, a, z1+r*.33); q = V((math.cos(a)*.5, math.sin(a)*.5, .87)); tube([p-q*.1, p+q*.45], .55, FR); tube([p+q*.45, p+q*.55], .66, STEEL)      # the hatch
    tube([(0, 9., 1.05), (2.2, 9., 1.05), (3.3, 9.4, 1.05), (3.3, 9.4, 4.0), (4.2, 9.7, 4.0)], .2, LAG, .4)                                                                     # steam to the jacket
    # A pipe rack along the west edge, pumps under the hopper, and a skip hoist that carries solids up to the lid.
    legs(.5, 1.7, 5.6, 16.4, 3.6, 2, 4, FR, .11); [tube([(x, 4.6, 3.75), (x, 17., 3.75)], .14, m) for x, m in ((.65, LAG), (1.1, STEEL), (1.55, TEAL))]; [tube([(x, 5.2, 2.35), (x, 16.6, 2.35)], .1, STEEL) for x in (.8, 1.35)]; [box(.4, 1.8, y-.08, y+.08, 2.15, 2.28, FR) for y in (5.6, 9.2, 12.8, 16.4)]
    legs(2.0, 4.6, 1.6, 4.2, 2.6, 2, 2, FR, .14); loft(2.0, 4.6, 1.6, 4.2, .25, [(2.2, 1.0), (3.6, 0), (5.2, 0)], M); box(2.2, 4.4, 1.8, 4.0, 5.2, 5.24, SACK); box(1.95, 4.65, 1.55, 4.25, 4.95, 5.2, FR)
    P0, P1 = V((3.6, 3.2, 1.9)), V((5.9, 7.7, 9.0)); tube([P0, P1], .33, LAG, .01); tube([P1, P1+V((.25, .5, -.2)), (6.2, 8.4, 8.0)], .3, LAG, .2); motor_(P1+V((-.1, -.2, .35)), .22, .6, TEAL); tube([V((4.6, 5.2, .3)), P0.lerp(P1, .42)], .09, FR)
    tube([(0, 1., .9), (1.6, 1., .9)], .17, STEEL); pump(2.6, 1., TEAL); tube([(3.3, 1., 2.0), (3.3, 1., 1.7), (5.2, 1., 1.7), (5.2, 6.8, 1.7), (5.8, 7.6, 3.0)], .15, STEEL, .4)
    # Two upright tanks on the east side, and the condenser over the product drum in front.
    a, b = (15.3, 14.6), (15.3, 10.2)
    for c, rr, h, m in ((a, 1.9, 8.2, M), (b, 1.6, 7.0, BRUSH)): revolve(c, [(.25, rr+.2), (.55, rr+.2), (.55, rr), (h-.7, rr)]+[(h-.7+.7*math.sin(t*math.pi/16), rr*math.cos(t*math.pi/16)) for t in range(1, 9)], m, 64); [ring(c, rr, rr+.06, z, FR, .1) for z in (2.6, 5.0)]; rail(c, rr-.15, h-.55); tube([(*c, h-.1), (*c, h+.4)], .2, FR)
    ladder_(17.25, 14.4, .25, 8.6); tube([(16.9, 10.2, .3), (16.9, 10.2, .3)], .01, FR); ladder_(16.95, 10.0, .25, 7.4)
    tube([(13.45, 14.6, 1.2), (12.4, 14.6, 1.2), (12.4, 13.2, 1.2), (12.4, 13.2, 5.6), (9.8, 11.6, 5.6)], .15, STEEL, .4); tube([(13.7, 10.2, 1.2), (12.3, 10.2, 1.2), (12.3, 10.6, 1.2), (12.3, 10.6, 4.6), (10., 10.5, 4.6)], .15, STEEL, .4); pump(13.0, 12.4, DARK)
    shell((7.2, 2.7, 1.9), (13.2, 2.7, 1.9), 1.25, M); exchanger((7.0, 2.7, 4.35), (13.4, 2.7, 4.35), .75, LAG, STEEL); [box(x-.12, x+.12, 2.1, 3.3, 3.0, 3.8, FR) for x in (8.4, 12.0)]
    tube([(C[0]+1.5, C[1]-1.2, z1+1.2), (C[0]+1.5, C[1]-1.2, 9.1), (12.6, 7.2, 9.1), (12.6, 2.7, 9.1), (12.6, 2.7, 5.0)], .3, LAG, .7); tube([(7.8, 2.7, 3.7), (7.8, 2.7, 3.0)], .18, STEEL); tube([(13.3, 2.7, 1.2), (14.2, 2.7, 1.), (14.2, 3., .9), (18., 3., .9)], .17, STEEL, .3); pump(15.6, 3., TEAL)
    tube([(*C, z0+.1), (*C, 1.0), (C[0]+.4, 4.5, 1.0), (8.2, 3.9, 1.0), (8.2, 3.4, 1.4)], .2, STEEL, .4)
    # A slim reflux column behind, switchgear, and room for spares.
    c = (3.0, 15.9); column(c, .85, 11.0, BRUSH, (), DARK, 0); gal(c, .85, 1.75, 7.6, GRATE, YEL); tube([(*c, 11.0), (*c, 11.8), (5.6, 12.6, 11.8), (6.0, 11.8, 8.2)], .22, LAG, .5); ladder_(4.75, 15.7, .25, 8.6)
    [body(6.2+1.35*i, 7.45+1.35*i, 16.3, 17.4, .25, 2.4, PATCH[5] if i % 2 else PALE, .06) for i in range(4)]
    return dict(kettle=(C[0]-2.4, C[1]-2.2, 5.0), stirrer=(C[0]+.6, C[1]-.6, top+1.0), solids=(3.4, 1.5, 4.2), feed=(16.4, 13.2, 6.2), condenser=(10.2, 2., 4.5), reflux=(3.4, 15.2, 10.2))


def second(c, r, z0, z1, m, FR, mm, skin=None, h=1.25, n=96):
    top = kettle(c, r, z0, z1, m, n=n); ring(c, .4, .85, top-.05, FR, .16); t = drive(c, top+.1, h, r*.29, FR, FR, mm); return top, t
def g3():
    """The kettle in white enamel, a second one beside it, and a thick-walled vessel in which hydrogen reacts under pressure."""
    r = 3.45; z0, z1 = 2.2, 9.6; FR = DARK
    revolve(C, [(.25, 3.9), (.7, 3.9), (.7, 0)], CONC, 64); [tube([at(C, 3.0, math.tau*(k+.5)/8, .7), at(C, 3.0, math.tau*(k+.5)/8, 3.6)], .26, FR) for k in range(8)]
    top = kettle(C, r, z0, z1, OX); revolve(C, [(8.0, r+.02), (8.0, r+.06), (9.2, r+.06), (9.2, r+.02)], PURPLE, 96); [ring(C, r, r+.08, z, FR, .1) for z in (4.2, 7.6)]
    revolve(C, [(4.4, r+.02), (4.5, r+.2), (6.0, r+.2), (6.1, r+.02)], INOX, 96); ring(C, .6, 1.25, top-.05, FR, .22); drive(C, top+.17, 2.0, 1.0, OX, FR, BRUSH)
    for z in (6.3, 9.5): gal(C, r+.22, 4.75, z, GRATE, YEL, -.35, math.tau-.75, 10 if z > 9 else 0)
    ladder_(C[0]+4.85*math.cos(-.55), C[1]+4.85*math.sin(-.55), .25, 10.6)
    a = -1.95; p = at(C, r*.62, a, z1+r*.33); q = V((math.cos(a)*.5, math.sin(a)*.5, .87)); tube([p-q*.1, p+q*.4], .55, FR); tube([p+q*.4, p+q*.52], .68, STEEL)
    tube([(0, 9., 1.05), (1.4, 9., 1.05), (2.9, 9.2, 1.05), (2.9, 9.2, 5.2), (3.9, 9.6, 5.2)], .22, LAG, .4)
    # The high-pressure vessel: forged rings, a heavy bolted head, held in a slim braced frame.
    h = (14.9, 14.7); rr = 1.35; revolve(h, [(.25, rr+.4), (.6, rr+.4), (1.2, rr*.9), (2.2, rr*.9), (2.6, rr), (15.2, rr)]+[(15.2+rr*.6*math.sin(t*math.pi/16), max(.6, rr*math.cos(t*math.pi/16))) for t in range(1, 9)], INOX, 72)
    [ring(h, rr, rr+.12, z, BRUSH, .3) for z in (4.4, 6.6, 8.8, 11.0, 13.2)]; ring(h, .5, 1.05, 15.95, STEEL, .45); ring(h, .5, 1.05, 16.5, STEEL, .3); [tube([at(h, .85, math.tau*k/12, 15.9), at(h, .85, math.tau*k/12, 17.0)], .07, DARK) for k in range(12)]; revolve(h, [(13.6, rr+.02), (13.6, rr+.06), (14.8, rr+.06), (14.8, rr+.02)], PURPLE, 72)
    w = 2.1; [box(h[0]+a*w-.14, h[0]+a*w+.14, h[1]+b*w-.14, h[1]+b*w+.14, .25, 14.0, FR) for a in (-1, 1) for b in (-1, 1)]
    for lo, z in ((.4, 5.4), (5.4, 9.8), (9.8, 14.0)):
        [box(h[0]-w, h[0]+w, h[1]+b*w-.1, h[1]+b*w+.1, z-.35, z-.1, FR) for b in (-1, 1)]; [box(h[0]+a*w-.1, h[0]+a*w+.1, h[1]-w, h[1]+w, z-.35, z-.1, FR) for a in (-1, 1)]; [tube([(h[0]+w, h[1]-w*s, lo), (h[0]+w, h[1]+w*s, z-.3)], .07, FR) for s in (-1, 1)]; [tube([(h[0]-w*s, h[1]+w, lo), (h[0]+w*s, h[1]+w, z-.3)], .07, FR) for s in (-1, 1)]
        W = 2.75; [box(*k, z-.1, z, GRATE) for k in ((h[0]-W, h[0]+W, h[1]-W, h[1]-1.45), (h[0]-W, h[0]+W, h[1]+1.45, h[1]+W), (h[0]-W, h[0]-1.45, h[1]-1.45, h[1]+1.45), (h[0]+1.45, h[0]+W, h[1]-1.45, h[1]+1.45))]; e = W-.05; fence([(h[0]-e, h[1]-e), (h[0]+e, h[1]-e), (h[0]+e, h[1]+e), (h[0]-e, h[1]+e), (h[0]-e, h[1]-e)], z, YEL)
    ladder_(h[0]+.6, h[1]-2.85, .25, 15.1, 1)
    # The second kettle in front of it, the hopper, and the stacked exchangers over the product drum.
    s = (15.0, 8.2); st, sd = second(s, 2.0, 1.6, 6.2, CREAMY, FR, BRUSH); revolve(s, [(.25, 2.3), (.5, 2.3), (.5, 0)], CONC, 48); [tube([at(s, 1.7, math.tau*(k+.5)/6, .5), at(s, 1.7, math.tau*(k+.5)/6, 2.6)], .17, FR) for k in range(6)]; gal(s, 2.05, 2.85, 5.9, GRATE, YEL, posts=6); [ring(s, 2.0, 2.07, z, FR, .1) for z in (3., 4.6)]
    tube([at(C, r, .1, 5.4), (12.2, 10.6, 5.4), (12.6, 9.6, 5.2), (13.2, 8.9, 4.4)], .24, LAG, .4)
    shell((6.6, 2.4, 1.95), (12.4, 2.4, 1.95), 1.3, CREAMY); exchanger((6.2, 2.4, 4.3), (12.8, 2.4, 4.3), .72, INOX); exchanger((6.2, 2.4, 6.0), (12.8, 2.4, 6.0), .72, INOX); [box(x-.14, x+.14, y-.14, y+.14, .25, 6.9, FR) for x in (7.4, 11.6) for y in (1.0, 3.8)]; [box(x-.12, x+.12, 1., 3.8, z, z+.2, FR) for x in (7.4, 11.6) for z in (3.35, 5.05, 6.8)]
    tube([(12.2, 2.4, 6.6), (12.2, 2.4, 7.6), (12.4, 5.2, 7.6), (12.4, 12.4, 7.6), (13.7, 14.0, 7.6)], .26, INOX, .6); tube([(*h, 17.), (*h, 17.7), (12.0, 13.4, 17.7), (12.0, 13.4, 12.6), (12.0, 4.4, 12.6), (12.0, 2.4, 12.6), (12.0, 2.4, 6.7)], .0, INOX, .6); tube([(*h, 16.9), (*h, 17.8), (12.05, 14.7, 17.8), (12.05, 14.7, 1.2), (13.7, 14.7, 1.2)], .24, INOX, .6)
    legs(14.4, 17.2, .7, 3.5, 2.8, 2, 2, FR, .15); loft(14.4, 17.2, .7, 3.5, .3, [(2.3, 1.1), (3.7, 0), (5.9, 0)], PALE); loft(14.4, 17.2, .7, 3.5, .3, [(5.0, -.04), (5.6, -.04)], DARK); box(14.7, 16.9, 1.0, 3.2, 5.9, 5.94, SACK); tube([(15.8, 2.1, 2.4), (15.0, 6.0, 7.6), (15.0, 7.2, 7.2)], .3, BRUSH, .4)
    # Hydrogen compressor in the front corner, feed pumps, the rack, a stripping column and the switchgear.
    box(.5, 5.2, 2.3, 5.1, .25, .6, CONC); body(1.2, 3.0, 3.0, 4.5, .6, 2.1, BRUSH, .12); [tube([(2.1+a*.0, 3.75, 1.4), (2.1, 3.75, 1.4)], .1, DARK) for a in (0,)]; tube([(3.0, 3.75, 1.4), (4.8, 3.75, 1.4)], .62, TEAL); [tube([(1.65+.9*k, 3.75, 2.0), (1.65+.9*k, 3.75, 3.4)], .42, STEEL) for k in range(2)]; [tube([(1.65+.9*k, 3.75, 3.4), (1.65+.9*k, 3.75, 3.55)], .52, DARK) for k in range(2)]
    drum((.8, 5.6, 1.0), (.8, 8.2, 1.0), .5, INOX, ()); tube([(2.55, 3.75, 3.5), (2.55, 3.75, 4.3), (2.55, 5.2, 4.3), (1.0, 6., 4.3), (1.0, 6., 3.9)], .13, INOX, .3)
    tube([(0, 1., .9), (1.6, 1., .9)], .17, STEEL); pump(2.6, 1., DARK); pump(5.0, 1., DARK); tube([(3.2, 1., 2.), (3.2, 1., 1.8), (5.6, 1.9, 1.8), (5.6, 5.8, 1.8), (6., 7., 3.4)], .16, STEEL, .4); tube([(12.5, 2.4, 1.1), (13.4, 3., .9), (18., 3., .9)], .18, INOX, .3)
    legs(.4, 1.6, 6., 16.6, 3.9, 2, 4, FR, .11); [tube([(x, 5.2, 4.05), (x, 17.2, 4.05)], .14, m) for x, m in ((.55, LAG), (1.0, INOX), (1.45, TEAL))]
    c = (3.0, 15.8); column(c, 1.05, 15.4, INOX, (13.0,), PURPLE, 0); [gal(c, 1.05, 2.0, z, GRATE, YEL) for z in (6.4, 11.4)]; ladder_(5.0, 15.5, .25, 12.4); tube([(*c, 15.4), (*c, 16.1), (5.6, 13.6, 16.1), (6.1, 12., 11.2)], .26, INOX, .5)
    [body(6.2+1.4*i, 7.5+1.4*i, 16.2, 17.5, .25, 2.6, PALE, .08) for i in range(4)]
    return dict(kettle=(C[0]-2.7, C[1]-2.6, 7.2), stirrer=(C[0]+.7, C[1]-.8, top+1.3), high=(h[0]+1., h[1]-1.2, 12.4), second=(16.2, 6.8, 4.6), solids=(16.6, .8, 4.6), exchangers=(9., 1.6, 5.8), hydrogen=(2.1, 3.1, 3.0))


def g4():
    """Driverless: an eight-sided casing round the main kettle with a tall window on the stirrer, twin high-pressure vessels, and a sealed section with lined columns."""
    r = 4.0; H = 11.2; FR = BRUSH; oct_ = lambda c, prof, m: revolve(c, prof, m, 8, False); K = math.cos(math.pi/8)
    oct_(C, [(.25, r+.5), (.9, r+.5), (1.9, r+.1), (H-1.2, r+.1), (H, r-.7), (H, 0)], INOX); oct_(C, [(2.6, r+.18), (H-2.6, r+.18)], SMOOTH); oct_(C, [(H-2.4, r+.2), (H-1.35, r+.2)], LILA); [tube([at(C, r+.2, math.tau*k/8, 1.9), at(C, r+.2, math.tau*k/8, H-1.2)], .1, INOX) for k in range(8)]
    a = -math.pi*3/8; u = V((math.cos(a), math.sin(a), 0)); s = V((-u.y, u.x, 0)); f = V((*C, 0))+u*(r+.2)*K                       # the tall window, and behind it the lit mix with the turning blades
    def quad(w, lo, hi, d, m): me = bpy.data.meshes.new("w"); me.from_pydata([f+u*d+s*x+U*z for x, z in ((-w, lo), (w, lo), (w, hi), (-w, hi))], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("w", me); bpy.context.collection.objects.link(o); add(o, m)
    quad(1.35, 5.75, 8.65, .01, DARK); quad(1.18, 5.95, 8.45, .03, mat("lit mix", "9fb9b6", .15)); tube([f+u*.05+U*5.95, f+u*.05+U*8.45], .09, INOX); [tube([f+u*.05+s*q*1.0+U*(z+q*.3), f+u*.05-s*q*.02+U*z], .13, INOX) for z in (6.6, 7.8) for q in (-1, 1)]
    revolve(C, [(H, 3.1), (H+.3, 3.1)]+[(H+.3+1.0*math.sin(t*math.pi/16), max(1.2, 3.1*math.cos(t*math.pi/16))) for t in range(1, 9)], INOX, 96); ring(C, .8, 1.55, H+1.25, STEEL, .25)
    z = H+1.5; oct_(C, [(z, 1.6), (z+2.5, 1.6)], mat("clear", "8fa3a6", .1, .4)); [tube([at(C, 1.65, math.tau*k/8, z), at(C, 1.65, math.tau*k/8, z+2.5)], .09, INOX) for k in range(8)]; oct_(C, [(z+2.5, 1.8), (z+2.9, 1.8), (z+3.3, 1.45), (z+3.3, 0)], SMOOTH); revolve(C, [(z+3.3, .85), (z+5.1, .85), (z+5.5, .5), (z+5.5, 0)], SMOOTH, 48); ring(C, .84, .9, z+4.5, LILA, .4)
    revolve(C, [(z+.8, 1.63), (z+1.7, 1.63)], BRUSH, 8, False)
    gal(C, r-.5, 5.05, H-.9, BRUSH, BRUSH, n=None); gal(C, r+.15, 5.05, 5.4, BRUSH, BRUSH, -math.pi*3/8+.35, math.tau-math.pi*3/8-.35, 0); ladder_(C[0]+5.15, C[1]-.2, .25, H+.2)
    # Twin high-pressure vessels under one head platform.
    T2 = ((13.9, 15.1), (16.4, 15.1)); rr = 1.05
    for i, h in enumerate(T2): revolve(h, [(.25, rr+.12), (1.4, rr+.12), (1.4, rr), (19.4, rr)]+[(19.4+rr*.7*math.sin(t*math.pi/16), max(.4, rr*math.cos(t*math.pi/16))) for t in range(1, 9)], INOX, 64); revolve(h, [(17.2, rr+.02), (17.2, rr+.05), (18.4, rr+.05), (18.4, rr+.02)], LILA, 64); revolve(h, [(4., rr+.03), (4., rr+.14), (14.6, rr+.14), (14.6, rr+.03)], SMOOTH, 64); ring(h, .35, .8, 20.1, STEEL, .5)
    for z in (9.6, 16.4): loft(12.4, 17.85, 13.6, 16.7, .8, [(z-.3, .2), (z-.05, 0), (z, 0)], BRUSH); fence([(12.5, 14.4), (12.5, 15.9), (13.2, 16.6), (17.1, 16.6), (17.75, 15.9), (17.75, 14.4), (17.1, 13.7), (13.2, 13.7), (12.5, 14.4)], z, BRUSH)
    [tube([(x, y, .25), (x, y, 16.2)], .13, BRUSH) for x in (12.7, 17.6) for y in (14.2, 16.2)]; ladder_(15.0, 13.55, .25, 17.5, 1); tube([(13.9, 15.1, 20.5), (13.9, 15.1, 21.4), (16.4, 15.1, 21.4), (16.4, 15.1, 20.5)], .26, INOX, .5)
    # The second kettle, eight-sided too, and beside it the closed solids feeder.
    s2 = (14.9, 9.3); q = 2.35; oct_(s2, [(.25, q+.3), (.8, q+.3), (1.5, q), (6.7, q), (7.5, q-.6), (7.5, 0)], INOX); oct_(s2, [(2.1, q+.07), (5.2, q+.07)], SMOOTH); oct_(s2, [(5.4, q+.08), (6.3, q+.08)], LILA); drive(s2, 7.5, 1.5, .8, SMOOTH, BRUSH, SMOOTH); gal(s2, q-.3, q+.55, 6.9, BRUSH, BRUSH)
    tube([(11.0, 10., 4.6), (12.7, 9.6, 4.6)], .34, INOX)
    # The sealed section along the front: a chamfered body with a dark window strip; two lined columns wash its fumes.
    x0, x1, y0, y1 = 5.4, 14.6, .5, 4.5; loft(x0, x1, y0, y1, .7, [(.25, 0), (3.9, 0), (4.8, .7)], SMOOTH); loft(x0-.04, x1+.04, y0-.04, y1+.04, .7, [(2.1, 0), (3.2, 0)], PANE); loft(x0-.05, x1+.05, y0-.05, y1+.05, .7, [(.25, 0), (.9, 0)], BRUSH); loft(x0-.05, x1+.05, y0-.05, y1+.05, .7, [(3.4, 0), (3.75, 0)], LILA)
    for i, c in enumerate(((6.5, 2.5), (8.5, 2.5))): revolve(c, [(4.7, 1.05), (5.0, .85), (10.4+1.2*i, .85), (10.9+1.2*i, .45), (12.2+1.2*i, .45), (12.2+1.2*i, .36), (11.9+1.2*i, 0)], (SMOOTH, INOX)[i], 48); [ring(c, .85, 1.0, z, BRUSH, .14) for z in (6.6, 8.6)]; revolve(c, [(11.5+1.2*i, .46), (12.2+1.2*i, .47)], LILA, 32)
    tube([(6.5, 2.5, 10.0), (6.5, 1.3, 10.0), (8.5, 1.3, 9.6), (8.5, 1.3, 5.6), (8.5, 2.1, 5.6)], .2, INOX, .4); body(11.0, 14.0, 1.2, 3.8, 4.7, 5.9, BRUSH, .25); [fan(11.75+1.5*k, 2.5, 5.9, .62, INOX, .4) for k in range(2)]
    loft(15.3, 17.7, .5, 5.7, .6, [(.25, 0), (3.2, 0), (4.0, .5)], INOX); loft(15.26, 17.74, .46, 5.74, .6, [(1.9, 0), (2.6, 0)], DARK); revolve((16.5, 4.4), [(3.8, .75), (7.4, .75), (7.9, .3)], SMOOTH, 40); tube([(16.5, 4.4, 7.8), (16.5, 4.4, 9.1), (15.6, 7.4, 9.1), (15.4, 7.9, 7.4)], .24, INOX, .5)
    tube([(17.2, 3., .9), (18., 3., .9)], .2, INOX)
    # Closed pump and exchanger houses along the west side, with coolers on top; the slim column; the control bodies behind.
    loft(.4, 2.1, 5.2, 14.2, .4, [(.25, 0), (3.6, 0), (4.2, .3)], INOX); loft(.36, 2.14, 5.16, 14.24, .4, [(2.3, 0), (3.1, 0)], DARK); [fan(1.25, 6.4+1.65*k, 4.2, .62, BRUSH, .4) for k in range(5)]; loft(.5, 4.6, 1.9, 4.6, .5, [(.25, 0), (2.7, 0), (3.4, .5)], SMOOTH); loft(.46, 4.64, 1.86, 4.64, .5, [(1.5, 0), (2.2, 0)], PANE)
    tube([(0, 1., .9), (3.0, 1., .9), (3.0, 1.9, .9)], .2, INOX, .3); tube([(4.6, 3.6, 1.2), (5.0, 5.2, 1.2), (5.6, 6.6, 1.2)], .24, INOX, .4); tube([(0, 9., 1.05), (.5, 9., 1.05)], .24, INOX); [tube([(2.1, 7.4+2.2*k, 1.4), (3.4, 7.8+2.*k, 1.4)], .24, INOX) for k in range(3)]
    c = (2.6, 16.2); revolve(c, [(.25, 1.4), (.9, 1.4), (1.2, 1.1), (17.6, 1.1), (18.4, .4), (18.4, 0)], INOX, 64); revolve(c, [(14.8, 1.12), (16.8, 1.12)], LILA, 64); [gal(c, 1.1, 1.75, z, BRUSH, BRUSH) for z in (7.4, 13.6)]; tube([(*c, 18.3), (*c, 19.3), (5.0, 14.2, 19.3), (5.0, 13.4, 12.)], .3, INOX, .6)
    loft(5.2, 11.6, 15.9, 17.6, .4, [(.25, 0), (2.9, 0), (3.4, .4)], SMOOTH); loft(5.16, 11.64, 15.86, 17.64, .4, [(1.6, 0), (2.3, 0)], PANE)
    return dict(kettle=(C[0]-3.2, C[1]-3.4, 7.), stirrer=(C[0]+.8, C[1]-1.4, z+1.), window=tuple(f+U*7.3), high=(17.2, 14.2, 13.), second=(16.6, 7.6, 4.), sealed=(6.4, .5, 3.), washers=(8.5, 1.7, 11.), solids=(17.3, .6, 3.2))


box(-400, 500, -400, 500, -.3, -.02, GROUND); pad(0, 18, 0, 18); MARKS = (g1, g2, g3, g4)[G-1](); people(*((16.6, 5.0), (13.0, 5.0)) if G < 3 else ((13.4, 5.3), (17.6, 12.2))); PLAIN or pickup(4, -4.4)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
print("ON THE PLOT", [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)]); Q = 1600 if PLAIN else 1300
shoot(OUT, (9., 8.8, (4.3, 5.1, 7.2, 9.)[G-1] if PLAIN else 8.4), 35 if PLAIN else 41, Q*4//5 if PLAIN else Q, Q, MARKS, samples=28, d=(-.62, 1., .6) if BACK else (.62, -1., .60))
