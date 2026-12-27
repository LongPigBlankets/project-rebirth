"""Free drafts at true scale: the Reformer in three grades (20 x 26 m), its cooler inside, and the small Heat Exchanger (2 x 6 m) between the game's
own Gas Reactor and Contactor. blender -b --factory-startup --python docs/plans/reformer_draft.py -- g1|g2|g3|exchanger OUTPUT.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
from draft_shapes import *
from draft_shapes import V
WHAT, OUT = sys.argv[sys.argv.index("--")+1:][:2]
OX = mat("casing", "a4573f", .5, .1, .08); PALE = mat("pale", "c3c6c2", .4, .3); BLUE = mat("blue", "4f7f82", .4, .2); CLAY = mat("clay", "a9aaa6", .7); GLOW = mat("glow", "ff8a2a", .5)
GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .33, .04, 1); GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3
def shell(a, b, r, m, saddle=.25):
    """A lying shell with a bolted head at each end."""
    drum(a, b, r, m, (.22, .78), saddle); a, b = V(a), V(b); d = (b-a).normalized(); L = (b-a).length
    for t in (.13, .87): p = a+d*L*t; tube([p-d*r*.10, p-d*r*.01], r*1.16, STEEL); tube([p+d*r*.01, p+d*r*.10], r*1.16, STEEL)

PURPLE = mat("purple", "46305a", .5, .05); WORN = mat("worn purple", "5a4a62", .7, 0, .34); PATCH = [mat(f"patch{i}", h, .75, .1, .45) for i, h in enumerate(("8f4a38", "7d4334", "99523d", "8a8f8d", "a89a7c", "86503a"))]; TIMBER = mat("timber", "76583b", .9); WHITE = mat("white", "d6d6cf", .4, .05)
S0, Z0, Z1 = 8., 3., 11.                        # one box of G1 and G2: 8 x 8 m, floor at 3 m, roof at 11 m
def legs(x0, x1, y0, y1, z, nx, ny, m=DARK, w=.2):
    for i in range(nx):
        for k in range(ny): x = x0+.4+(x1-x0-.8)*i/(nx-1); y = y0+.4+(y1-y0-.8)*k/(ny-1); box(x-w, x+w, y-w, y+w, .25, z, m)
def ribs(x0, x1, y0, y1, z0, z1, nx, ny, levels, w=.12, m=DARK):
    for i in range(ny+1): y = y0+(y1-y0)*i/ny; [box(x-w, x+w, y-.1, y+.1, z0-.3, z1+.2, m) for x in (x0, x1)]
    for i in range(nx+1): x = x0+(x1-x0)*i/nx; [box(x-.1, x+.1, y-w, y+w, z0-.3, z1+.2, m) for y in (y0, y1)]
    for z in levels: [box(x0-w, x1+w, y-w, y+w, z-.1, z+.1, m) for y in (y0, y1)]; [box(x-w, x+w, y0, y1, z-.1, z+.1, m) for x in (x0, x1)]
def bands(x0, x1, y0, y1, zs, h, m): [box(x0-.07, x1+.07, y0-.07, y1+.07, z, z+h, m) for z in zs]
def tubes(xs, y0, y1, top, lift, n, m=LAG):
    for x in xs:
        tube([(x, y0, top+lift), (x, y1, top+lift)], .32, m); [tube([(x, y0+.4+(y1-y0-.8)*i/(n-1), top+lift-.2), (x+.48, y0+.4+(y1-y0-.8)*i/(n-1), top+lift-.8), (x+.48, y0+.4+(y1-y0-.8)*i/(n-1), top-.1)], .09, STEEL, .3) for i in range(n)]
        [tube([(x, y, top), (x, y, top+lift-.3)], .1, DARK) for y in (y0+.6, y1-.6)]
def burners(xs, ys, z): [tube([(x, y, z-1.3), (x, y, z)], .28, STEEL) for x in xs for y in ys]; [tube([(x, ys[0]-1., z-1.4), (x, ys[-1]+1., z-1.4)], .12, YEL) for x in xs]
def flames(x0, x1, y0, y1, z, n): [box(x-.05, x+.05, y0+(y1-y0)*(i+.5)/n-.25, y0+(y1-y0)*(i+.5)/n+.25, z, z+.7, GLOW) for i in range(n) for x in (x0-.02, x1+.02)]
def deck(x0, x1, y0, y1, z, sides="WESN", m=GRATE):
    box(x0, x1, y0, y1, z-.08, z, m)
    for side, a, b in (("W", (x0, y0), (x0, y1)), ("E", (x1, y0), (x1, y1)), ("S", (x0, y0), (x1, y0)), ("N", (x0, y1), (x1, y1))):
        if side not in sides: continue
        [tube([(*a, z+h), (*b, z+h)], .04, YEL) for h in (.55, 1.1)]; n = max(2, round((V(b)-V(a)).length/1.8)); [tube([(*(V(a).lerp(V(b), i/n)), z), (*(V(a).lerp(V(b), i/n)), z+1.1)], .035, YEL) for i in range(n+1)]
def stair(x, y0, z0, z1, way=1, w=1.):
    n = round((z1-z0)/.25); run = (z1-z0)*1.05*way
    for i in range(n): y = y0+run*i/n; box(x, x+w, y-.14, y+.14, z0+(z1-z0)*(i+1)/n-.05, z0+(z1-z0)*(i+1)/n, GRATE)
    for q in (x, x+w): tube([(q, y0, z0), (q, y0+run, z1)], .09, DARK); tube([(q, y0, z0+1.05), (q, y0+run, z1+1.05)], .04, YEL)
def pump(x, y, m=RED): box(x-1.1, x+1.1, y-.5, y+.5, .25, .5, CONC); tube([(x-.9, y, 1.), (x+.1, y, 1.)], .36, m); tube([(x+.35, y, 1.), (x+.8, y, 1.)], .48, STEEL); tube([(x+.6, y, 1.3), (x+.6, y, 2.)], .15, STEEL)
def people(*P): [person(x, y) for x, y in P]
VIEW = dict(d=(.62, -1., .60)); AIM = (10., 12., 14.6); SCALE = 49

if WHAT == "g1":       # One improvised box of salvaged plate, with a boiler barrel for its cooler and a tank wagon's for its steam.
    ground(20, 26); R = random.Random(4); x0, y0 = 1.8, 9.; x1, y1 = x0+S0, y0+S0
    legs(x0, x1, y0, y1, Z0, 3, 3, RUST, .22); box(x0, x1, y0, y1, Z0, Z1, PATCH[0]); n = 5; h = (Z1-Z0)/n
    for k in range(n):                             # every plate is another piece of scrap
        q = 0.
        while q < S0-.01:
            w = min(S0-q, R.uniform(1.1, 2.3)); w = S0-q if S0-q-w < .6 else w
            for wall in range(4): m = R.choice(PATCH[:3]*3+PATCH[3:]); t = R.uniform(.03, .10); a, b, z, zz = q+.03, q+w-.03, Z0+h*k+.03, Z0+h*(k+1)-.03; box(*[(x0+a, x0+b, y0-t, y0), (x1, x1+t, y0+a, y0+b), (x0+a, x0+b, y1, y1+t), (x0-t, x0, y0+a, y0+b)][wall], z, zz, m)
            q += w
    ribs(x0-.12, x1+.12, y0-.12, y1+.12, Z0, Z1, 2, 2, (Z0, 7., Z1), .13, RUST); bands(x0-.10, x1+.10, y0-.10, y1+.10, (Z0+.35, Z1-1.15), .8, WORN)
    for a, b in (((x0, y0-.3, Z0), (x1, y0-.3, Z1)), ((x1+.3, y0, Z1), (x1+.3, y1, Z0))): tube([a, b], .10, RUST)
    tubes((3.6, 6., 8.), y0+.6, y1-.6, Z1, 1.7, 8, STEEL); tube([(3.6, y0+.7, Z1+1.7), (8., y0+.7, Z1+1.7)], .34, RUST); burners((4., 7.6), (10.6, 13., 15.4), Z0); flames(x0-.2, x1+.2, y0, y1, 4.6, 4)
    # A stack of three barrels that never matched, held by wires, and a riveted duct to it.
    box(4., 7.8, y1, 19.4, 5., 8.4, PATCH[5]); legs(4., 7.8, 17.6, 19.6, 5., 2, 2, RUST); revolve((5.9, 21.2), [(.25, 1.7), (.8, 1.35), (9., 1.35)], PATCH[1], 40); revolve((5.9, 21.2), [(9., 1.1), (15., 1.1)], PATCH[3], 40); revolve((5.9, 21.2), [(15., .9), (20.5, .9), (20.5, .7)], PATCH[2], 40); box(4.9, 6.9, 19.3, 20.6, 5.3, 8.1, PATCH[4])
    [ring((5.9, 21.2), r-.02, r+.22, z, RUST, .25) for r, z in ((1.35, 8.9), (1.1, 14.9), (.9, 18.))]; [tube([(5.9, 21.2, 17.9), q], .045, DARK) for q in ((.8, 25.4, .25), (13.2, 25.4, .25), (.8, 17.9, .25))]
    # Cooler: a locomotive boiler. Above it on a timber trestle, the barrel of a tank wagon for steam.
    tube([(x1, 11., 5.2), (14.9, 11., 5.2), (14.9, 11., 3.9)], .75, RUST, 1.1); shell((15., 4.6, 2.7), (15., 18.2, 2.7), 1.6, PATCH[1]); [tube([(15., y, 4.), (15., y, 4.9)], .5, RUST) for y in (8.4, 14.6)]
    for y in (6.4, 11.6, 16.8): [box(x-.2, x+.2, y-.2, y+.2, .25, 7.4, TIMBER) for x in (12.7, 17.5)]; box(12.3, 17.9, y-.2, y+.2, 7., 7.45, TIMBER); tube([(12.7, y, .5), (17.5, y, 7.)], .11, TIMBER)
    for x in (12.7, 17.5): box(x-.15, x+.15, 6., 17.2, 7.45, 7.75, TIMBER)
    drum((15.1, 6.2, 9.1), (15.1, 17., 9.1), 1.3, PATCH[4], (.2, .8), 7.75); tube([(15.1, 11.6, 10.3), (15.1, 11.6, 11.2)], .55, RUST); [tube([(16.4, y, 3.2), (17.9, y, 3.8), (17.9, y, 8.), (16.2, y, 8.8)], .2, STEEL, .7) for y in (8.6, 14.2)]
    # Around them: gas drum, blower, pumps, a pipe rack of scaffold, loose burner cans.
    revolve((3.6, 4.6), [(.25, 1.7), (5.2, 1.7), (6., 1.1), (6.2, 0)], WORN, 48); [ring((3.6, 4.6), 1.68, 1.86, z, RUST) for z in (1.6, 3.4, 5.1)]; tube([(3.6, 4.6, 6.1), (3.6, 4.6, 7.), (8.6, 4.6, 7.), (8.6, 4.6, 1.6), (7.6, 9.4, 1.6)], .22, YEL, .7)
    revolve((9.6, 5.6), [(.25, .3), (.25, 1.)], RUST, 24); tube([(9.4, 4.4, 1.6), (10.5, 4.4, 1.6)], 1.15, PATCH[3]); tube([(9.9, 5.4, 2.), (9.9, 7., 2.), (6., 9.4, 2.)], .4, RUST, .6); tube([(10.6, 4.4, 1.6), (12., 4.4, 1.6)], .5, DARK)
    [pump(x, 2.) for x in (12.6, 16.4)]; pump(17.4, 21.2, WORN); tube([(15., 4.9, 4.), (15., 4.9, 5.4), (15., 1., 5.4), (15., 1., 1.2), (20., 1., 1.2)], .36, YEL, .7); tube([(0, 1.2, 1.1), (10.8, 1.2, 1.1), (10.8, 1.2, 12.7), (8., 9.7, 12.7)], .26, RUST, .8)
    shell((11.6, 22.8, 1.5), (18.6, 22.8, 1.5), .95, PATCH[3]); tube([(17.6, 22.8, 2.3), (17.6, 22.8, 3.4), (17.6, 18.6, 3.4), (15.4, 18., 3.4)], .22, STEEL, .5)
    deck(x0-1.1, x0, y0, y1, Z1-.1, "W", TIMBER); deck(x0, x1, y0-1.1, y0-.1, Z0+.1, "S", TIMBER); [tube([(x1+.6, y0-.5+q, .25), (x1+.6, y0-.5+q, 12.)], .05, YEL) for q in (0, .5)]; [tube([(x1+.6, y0-.5, z*.4), (x1+.6, y0, z*.4)], .03, YEL) for z in range(1, 30)]
    people((12., 7.), (18.8, 4.2)); MARKS = dict(furnace=(5., y0, 8.), cooler=(16.6, 12., 2.7), drum=(16.4, 12., 9.1), stack=(5.9, 20.2, 17.), gas=(3.6, 2.9, 4.))
elif WHAT == "g2":     # Two boxes of the same size, welded from new plate, on one duct and one stack, with made equipment all round.
    ground(20, 26); x0 = 1.6; x1 = x0+S0
    for y0 in (1.9, 13.1):
        y1 = y0+S0; legs(x0, x1, y0, y1, Z0, 3, 3); box(x0, x1, y0, y1, Z0, Z1, OX); ribs(x0, x1, y0, y1, Z0, Z1, 4, 4, (Z0, 5.7, 8.3, Z1)); bands(x0-.06, x1+.06, y0-.06, y1+.06, (Z0+.25, Z1-.95), .8, PURPLE)
        tubes((3., 4.9, 6.8, 8.4), y0+.6, y1-.6, Z1, 1.9, 10); burners((3.2, 5.6, 8.), (y0+1.6, y0+4., y0+6.4), Z0); flames(x0-.12, x1+.12, y0, y1, 4.3, 5)
        tube([(x1, y0+2.2, 5.2), (13.2, y0+2.2, 5.2), (13.2, y0+2.2, 3.6)], .7, LAG, 1.)
        shell((13.2, y0+.6, 2.6), (13.2, y0+8., 2.6), 1.35, PURPLE); shell((13.2, y0+.9, 5.9), (13.2, y0+7.7, 5.9), 1.1, PALE, 4.1); [box(q-.14, q+.14, w-.14, w+.14, .25, 4.2, DARK) for q in (11.7, 14.7) for w in (y0+2., y0+6.6)]; [box(11.6, 14.8, w-.14, w+.14, 3.95, 4.2, DARK) for w in (y0+2., y0+6.6)]
    deck(4.6, 5.8, 9.9, 13.1, Z1, "WE"); [tube([(3., y, Z1+1.9), (8.4, y, Z1+1.9)], .38, LAG) for y in (2.7, 13.9)]; tube([(1.2, 1.3, 1.2), (1.2, 1.3, .9), (1.2, 11.5, .9), (4., 11.5, .9), (4., 11.5, 12.9), (3.2, 13.9, 12.9)], .24, DARK, .6)
    box(4.4, 7., 9.9, 13.1, 3.6, 5.6, PALE); box(4., 7.4, 21.1, 22.6, 5.4, 9., PALE); revolve((5.7, 23.7), [(.25, 1.9), (3., 1.45), (24., 1.15), (24., .95)], WHITE, 48); revolve((5.7, 23.7), [(21.2, 1.24), (23.4, 1.2)], PURPLE, 48); revolve((5.7, 23.7), [(8., 1.42), (10., 1.38)], PURPLE, 48); ring((5.7, 23.7), 1.2, 2.3, 17., GRATE); rail((5.7, 23.7), 2.25, 17.1)
    # Steam drum over both coolers, and fans over the rack.
    frame(16.2, 19., 4., 4.4, 9.); frame(16.2, 19., 11.6, 12., 9.); frame(16.2, 19., 19., 19.4, 9.); [box(q-.14, q+.14, 4., 19.4, 8.7, 9., DARK) for q in (16.3, 18.9)]; drum((17.6, 4.8, 10.7), (17.6, 14.4, 10.7), 1.15, LAG, (.2, .8), 9.); deck(15.9, 19.4, 3.6, 19.8, 9.1, "WESN"); [fan(17.6, y, 9.5, 1.15) for y in (16.2, 18.6)]; box(16.2, 19., 15., 19.8, 9.1, 9.5, PALE)
    for y in (4.4, 8., 15.6, 19.2): tube([(14.4, y, 2.9), (15.6, y, 3.4), (15.6, y, 9.6), (16.8, y, 10.4)], .18, STEEL, .6)
    [pump(17.6, y, PURPLE if i else RED) for i, y in enumerate((6., 8.6, 13.4))]; shell((17.6, 16., 1.7), (17.6, 21., 1.7), .95, WHITE); [body(10.8+2.2*i, 12.7+2.2*i, 23.2, 25.2, .25, 2.7, PALE if i else WHITE, .08) for i in range(4)]
    tube([(13.2, 3.4, 6.9), (13.2, 3.4, 8.), (13.2, 1.1, 8.), (13.2, 1.1, 1.2), (20., 1.1, 1.2)], .4, YEL, .8); tube([(0, 1.3, 1.2), (10.4, 1.3, 1.2), (10.4, 1.3, 12.9), (8.4, 2.7, 12.9)], .28, DARK, .8); stair(10.2, 10.4, .25, 5.6, 1)
    [deck(x0-1., x0, y, y+S0, Z1-.05, "W") for y in (1.9, 13.1)]; people((11.4, 2.2), (16.2, 2.6)); MARKS = dict(furnace=(5., 1.8, 8.), second=(x1, 17.4, 8.6), cooler=(13.2, 2.5, 2.6), drum=(18.7, 10., 10.7), stack=(6.7, 23.4, 15.), fans=(17.6, 18.6, 10.2))
elif WHAT == "g3":     # The large box, Tech Level 5: flush panels between stainless edges, every corner cut back, pipework closed in.
    ground(20, 26); INOX = mat("stainless", "c6cbcd", .24, .95); BRUSH = mat("brushed", "a9afb2", .38, .95); SMOOTH = mat("enamel", "a4573f", .5, .05); LILA = mat("purple enamel", "46305a", .28, .05); PANE = mat("pane", "1b2a30", .08, .3)
    x0, x1, y0, y1, cut = 1.2, 11.2, 4.6, 20.6, 1.3
    def loft(x0, x1, y0, y1, c, levels, m):
        """A closed body with cut corners in plan; levels are (height, how far it is drawn in)."""
        vs = []
        for z, q in levels: a, b, e, f = x0+q, x1-q, y0+q, y1-q; k = max(.05, c-q*.35); vs += [(a+k, e, z), (b-k, e, z), (b, e+k, z), (b, f-k, z), (b-k, f, z), (a+k, f, z), (a, f-k, z), (a, e+k, z)]
        fs = [(8*r+t, 8*r+(t+1) % 8, 8*r+8+(t+1) % 8, 8*r+8+t) for r in range(len(levels)-1) for t in range(8)]+[tuple(range(7, -1, -1)), tuple(range(8*len(levels)-8, 8*len(levels)))]
        me = bpy.data.meshes.new("loft"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("loft", me); bpy.context.collection.objects.link(o); add(o, m); b = o.modifiers.new("edge", "BEVEL"); b.width = .06; b.segments = 2; return o
    W = (x0, x1, y0, y1, cut)
    loft(x0+1., x1-1., y0+1., y1-1., .8, [(.25, 0), (1.9, 0)], BRUSH); loft(*W, [(1.7, 1.1), (3.1, 0), (12.4, 0), (15.2, 2.2)], SMOOTH)                     # plinth, then the box with its sloping shoulders
    for z0, z1, m, t in ((3.1, 3.5, INOX, .10), (3.5, 4.8, LILA, .05), (10.5, 11.8, LILA, .05), (11.8, 12.4, INOX, .10)): loft(x0-t, x1+t, y0-t, y1+t, cut, [(z0, 0), (z1, 0)], m)
    loft(x0+2.1, x1-2.1, y0+2.1, y1-2.1, .6, [(15., 0), (15.5, 0)], INOX)
    for y in (7.6, 10., 13.6, 16.6):               # flush stainless straps that run up the wall and over the shoulder
        for x, u in ((x0, -1), (x1, 1)): box(x-.07, x+.07, y-.16, y+.16, 4.8, 10.5, INOX); tube([(x+u*.02, y, 12.4), (x-u*2.15, y, 15.2)], .13, INOX)
    for x in (4.5, 7.9): box(x-.16, x+.16, y0-.07, y0+.07, 4.8, 10.5, INOX); tube([(x, y0-.02, 12.4), (x, y0+2.15, 15.2)], .13, INOX)
    for a in (7.1, 10.1, 14.1): box(x1-.02, x1+.06, a, a+2.6 if a != 10.1 else a+3., 5.6, 6.5, PANE); [box(x1+.03, x1+.075, a+.35+.65*i, a+.7+.65*i, 5.75, 6.3, GLOW) for i in range(4)]
    box(5., 7.4, y0-.06, y0+.02, 5.6, 6.5, PANE); [box(5.2+.75*i, 5.6+.75*i, y0-.075, y0-.03, 5.75, 6.3, GLOW) for i in range(3)]
    # The rows of tubes stay in sight, as the one thing that tells what it is, under a closed hood with a long window.
    loft(3.7, 8.7, 7., 18.2, .8, [(15.5, 0), (16.2, 0), (17.9, .9)], INOX); loft(3.62, 8.78, 6.92, 18.28, .8, [(15.65, 0), (16.05, 0)], LILA)
    slope = lambda t, y, o=0.: V((8.7-.9*t+o*.88, y, 16.2+1.7*t+o*.47))         # a place on the hood's east face, o metres proud of it
    def plate(t0, t1, a, b, o, m): me = bpy.data.meshes.new("plate"); me.from_pydata([slope(t, y, q) for q in (-.02, o) for t, y in ((t0, a), (t0, b), (t1, b), (t1, a))], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); q = bpy.data.objects.new("plate", me); bpy.context.collection.objects.link(q); add(q, m)
    plate(.08, .92, 8.1, 17.1, .05, BRUSH); plate(.16, .84, 8.3, 16.9, .07, PANE); [tube([slope(.18, 8.75+.7*k, .07), slope(.82, 8.75+.7*k, .07)], .09, LAG) for k in range(12)]
    # Fumes: heat recovery in the same cut shape, then a slim stainless chimney.
    loft(2.8, 9.6, 20.3, 25.2, .9, [(.25, .5), (1.6, .5), (2.4, 0), (10.8, 0), (13.4, 1.4)], INOX); loft(2.74, 9.66, 20.24, 25.26, .9, [(4., 0), (5.2, 0)], LILA); [loft(2.76, 9.64, 20.26, 25.24, .9, [(z, 0), (z+.08, 0)], DARK) for z in (7.2, 9.)]
    revolve((6.2, 22.8), [(13.2, 1.5), (14.4, 1.2), (30., 1.05), (30., .88)], INOX, 64); revolve((6.2, 22.8), [(26.2, 1.14), (29.2, 1.12)], LILA, 64); [ring((6.2, 22.8), 1.1, 1.26, z, DARK, .15) for z in (18., 22.)]
    # Cooler: the heavy purple shell stays open below; steam drum, second shell and fans sit in and on one stainless housing.
    tube([(11.1, 6.9, 7.4), (13.4, 6.9, 7.4)], .95, INOX); shell((16., 3.4, 2.7), (16., 20.4, 2.7), 1.7, LILA)
    for y in (6., 12., 18.): [loft(x-.35, x+.35, y-.35, y+.35, .12, [(.25, 0), (6., 0)], BRUSH) for x in (13.6, 18.4)]
    loft(12.9, 19.4, 3.8, 20.4, 1., [(5., .7), (5.9, 0), (9.2, 0), (11., 1.3)], INOX); loft(12.84, 19.46, 3.74, 20.46, 1., [(8.2, 0), (9., 0)], LILA); box(19.36, 19.46, 7., 17., 6.6, 7.5, PANE); [loft(12.87, 19.43, y, y+.08, .02, [(5.95, 0), (8.2, 0)], DARK) for y in (8.6, 15.4)]
    [fan(16.9, 7.+2.9*k, 11., 1.05, INOX, .5) for k in range(4)]; drum((14.6, 5.6, 11.9), (14.6, 18.2, 11.9), .95, INOX, (.2, .8), 10.9)
    [tube([(16., y, 4.), (16., y, 5.3)], .6, INOX) for y in (6.4, 17.4)]; tube([(16.1, 4.4, 6.9), (16.1, 1.8, 6.9), (16.1, 1.8, 1.3), (20., 1.8, 1.3)], .46, YEL, .9); T = (2.15, 5.65, 9.15); tube([(0, 1.5, 1.2), (1.2, 1.5, 1.2)], .3, INOX)
    # Three upright tanks along the front clean the gas before it reaches the furnace: in at the foot of the first, out over the top.
    for x, h in zip(T, (7.6, 7.6, 6.)):
        c = (x, 2.); revolve(c, [(.25, 1.65), (.55, 1.65), (.8, 1.42), (1.5, 1.42)], BRUSH, 64); revolve(c, [(1.5, 1.45)]+[(h+.85*math.sin(t*math.pi/16), 1.45*math.cos(t*math.pi/16)) for t in range(9)], INOX, 64)
        for z in (2., h-1.2): revolve(c, [(z, 1.46), (z, 1.5), (z+.9, 1.5), (z+.9, 1.46)], LILA, 64)
        tube([(x, 2., h+.7), (x, 2., 9.6)], .24, INOX); manway(c, 1.2, -1.2, 4.1)
    tube([(T[0], 2., 9.6), (T[2], 2., 9.6)], .28, INOX); tube([(3.9, 2., 9.6), (3.9, 4.8, 9.6)], .28, INOX); [tube([(a+1.3, 2., 1.1), (a+2.2, 2., 1.1)], .22, INOX) for a in T[:2]]
    # A process column in the north-east corner, 15 m to the top of its pipe: the overhead pipe comes down into a small drum, two pumps beside it.
    C = (17.4, 23.3); R = 1.5; revolve(C, [(.25, R+.35), (.6, R+.35), (.9, R+.05), (1.7, R)], BRUSH, 64); revolve(C, [(1.7, R)]+[(12.2+1.25*math.sin(t*math.pi/16), R*math.cos(t*math.pi/16)) for t in range(9)], INOX, 64)
    for z in (4.4, 8.2, 11.2): revolve(C, [(z, R+.01), (z, R+.05), (z+.9, R+.05), (z+.9, R+.01)], LILA, 64)
    for z in (3.9, 7.7, 11.): ring(C, R, R+.75, z, GRATE); rail(C, R+.72, z+.1)
    for a in (-1.2, -.1): manway(C, R-.25, a, 6.6)
    tube([(*C, 13.2), (C[0], C[1], 14.65), (14.9, C[1], 14.65), (14.9, C[1], 2.6)], .34, INOX, .8); shell((10.6, 23.3, 1.9), (15.4, 23.3, 1.9), .85, LILA)
    tube([(17.4, 19.6, 7.2), (17.4, 21.9, 7.2)], .3, INOX); [pump(x, 21.3, LILA) for x in (11.4, 14.)]; tube([(12.4, 23.3, 1.1), (12.4, 21.3, .9)], .16, INOX); tube([(14.6, 21.3, 2.), (15.6, 21.3, 2.), (15.9, 23., 2.)], .16, INOX, .4)
    deck(11.35, 12.7, 8., 19.2, 5.2, "E", BRUSH); stair(11.5, 13.2, .25, 5.2, 1)
    people((12.6, 2.2), (18.4, 3.)); MARKS = dict(furnace=(3.4, y0+1., 13.6), tanks=(2.15, .55, 5.), hood=(8.35, 9.8, 17.1), cooler=(16., 3.4, 2.4), housing=(19.4, 12., 8.6), stack=(7.2, 22.4, 24.), column=(18.4, 22.2, 9.8))
if WHAT != "exchanger":
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
    print("ON THE PLOT", [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)]); PLAIN = "plain" in sys.argv; PLAIN or pickup(6, -5.2); Q = 1600 if PLAIN else 1300; shoot(OUT, AIM, SCALE, Q, Q, MARKS, samples=28, **VIEW)      # "plain": no pickup, larger, as the layout for a mockup
else:
    ground(14, 6)
    def game(name, x, y):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[2]/name)); new = [o for o in bpy.data.objects if o not in old]; top = [o for o in new if o.parent not in new]
        far = [o for o in new if any(k in o.name.upper() for k in ("LOD1", "LOD2", "_COL", "-COL"))]; print(name, [o.name for o in new][:14])
        for o in top: o.location.x += x; o.location.y += y; o.location.z += .25
        for o in far+[o for o in new if o.name.endswith(("_far", "_medium"))]: o.hide_render = True
        for o in new:                                   # plain grey: only the exchanger is new
            if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(CLAY)
    game("assets/buildings/gas_reactor/gas_reactor_g1.glb", 3, 3); game("assets/buildings/reviewed/contactor_g1.glb", 11, 3)
    x = 7.; box(6.1, 7.9, .5, 5.5, .25, .4, DARK)
    for z, m in ((1.45, BLUE), (3.15, PALE)):
        shell((x, .45, z), (x, 5.55, z), .68, m, z-.9)
        for y in (1.05, 4.95): tube([(x, y, z), (x, y, z+.95)], .2, LAG)
    [box(x+a-.07, x+a+.07, y-.07, y+.07, .3, 4.2, DARK) for a in (-.86, .86) for y in (1.6, 4.4)]; [box(x-.93, x+.93, y-.07, y+.07, 4.1, 4.25, DARK) for y in (1.6, 4.4)]
    tube([(6., 3., .70), (6.5, 3., .70), (6.5, 3., 1.4)], .24, LAG, .3); tube([(8., 3., .70), (7.72, 3., .70), (7.72, 3., 3.1), (7.4, 3., 3.1)], .24, LAG, .3)
    for y, z in ((.0, 1.45), (6., 3.15)): tube([(x, y, z), (x, .6 if y == 0 else 5.4, z)], .17, STEEL)
    person(4.8, -.9, 0); person(9.4, -1.1, 0)
    shoot(OUT, (7, 2.6, 2.6), 19, 1300, 900, dict(hx=(7, .6, 3.9), a=(3, 0, .3), b=(11, 0, .3)), d=(-.42, -1., .62))
