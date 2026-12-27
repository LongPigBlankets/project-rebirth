"""Free drafts at true scale: the Coker, one machine in three grades on 20 x 24 m, up to 40 m tall. Two drums take turns: one fills with hot residue,
the other is drilled empty with water jets and drops its coke into the pit. Every grade keeps what the one below has: G2 adds a rotary kiln that
roasts the coke (Coke G2), G3 a clean feed line (Coke G3).
blender -b --factory-startup --python docs/plans/coker_draft.py -- g1|g2|g3 OUTPUT.png [plain] [back]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
exec((HERE/"gas_reactor_draft.py").read_text().split("\nFIT =")[0].split("sys.dont_write_bytecode = True\n", 1)[1])      # shapes, and the palette without terracotta
G = int(WHAT[1]); BACK = "back" in sys.argv; PLAIN = "plain" in sys.argv
D = ((3.95, 15.7), (10.55, 15.7)); R = (2.35, 2.5, 2.6)[G-1]; ZT = 7.4; Z1 = 9.6; Z2 = (18.6, 20.4, 22.)[G-1]; ZD = Z2+1.75; TOP = (32.5, 36.5, 40.)[G-1]     # drums: table, cone, head, drilling floor
BODY = (PATCH[0], OX, SMOOTH)[G-1]; FR = (mat("worn frame", "625c56", .7, .3, .25), mat("frame steel", "646c70", .5, .35), BRUSH)[G-1]; PIPE = (RUST, LAG, INOX)[G-1]; LEVELS = ((12.2, 16.3), (11.6, 15.1, 18.6), (12., 15.9, 19.8))[G-1]; BAND = (WORN, PURPLE, LILA)[G-1]; DECK = (TIMBER, GRATE, BRUSH)[G-1]; RAILS = (YEL, YEL, BRUSH)[G-1]; RD = 3.2
at = lambda c, r, a, z: (c[0]+r*math.cos(a), c[1]+r*math.sin(a), z)
def ladder_(x, y, z0, z1, ax=0): u = (.45, 0) if ax else (0, .45); [tube([(x+u[0]*s, y+u[1]*s, z0), (x+u[0]*s, y+u[1]*s, z1)], .05, YEL) for s in (0, 1)]; [tube([(x, y, z0+.4*k), (x+u[0], y+u[1], z0+.4*k)], .03, YEL) for k in range(1, int((z1-z0)/.4))]
ZMID = ZD+(TOP-ZD)*.42
def fence(x0, x1, y0, y1, z, sides="WESN"):
    for k, a, b in (("W", (x0, y0), (x0, y1)), ("E", (x1, y0), (x1, y1)), ("S", (x0, y0), (x1, y0)), ("N", (x0, y1), (x1, y1))):
        if k in sides: n = max(1, round(math.dist(a, b)/1.6)); [tube([(*a, z+h), (*b, z+h)], .035, RAILS) for h in (.55, 1.1)]; [tube([(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, z+h) for h in (0, 1.1)], .035, RAILS) for i in range(n+1)]
def superstructure():
    """Behind the drums, a braced frame of many floors over the lying drums: it carries the drilling deck, the pipes, a stair and a lift with its hoist house."""
    X, Y = (.8, 4.85, 8.9, 12.9), (19.05, 23.3); F = (ZT+.7,)+LEVELS; w = .2; m2 = (PATCH[5], LAG, SMOOTH)[G-1]
    [box(x-w, x+w, y-w, y+w, .25, ZD-.1, FR) for x in X for y in Y]
    for i, z in enumerate(F+(ZD,)):
        [box(X[0], X[-1], y-.13, y+.13, z-.45, z-.1, FR) for y in Y]; [box(x-.13, x+.13, *Y, z-.45, z-.1, FR) for x in X]; lo = F[i-1] if i else .4
        for y in Y:
            for a, b in zip(X, X[1:]): c = (a+b)/2; i and (tube([(a, y, z-2.), (c, y, z-.4)], .09, FR), tube([(b, y, z-2.), (c, y, z-.4)], .09, FR))
        for x in (X[0], X[-1]): (tube([(x, Y[0], lo), (x, Y[1], z-.4)], .09, FR), tube([(x, Y[1], lo), (x, Y[0], z-.4)], .09, FR))
        if z < ZD: box(X[0]-.1, X[-1]+.1, Y[0]-.15, Y[1]+.5, z-.1, z, DECK); fence(X[0]-.1, X[-1]+.1, Y[0]-.15, Y[1]+.45, z, "WEN")
        if i:                      # a stair between the floors, up the outside of the rear
            a, b = (5.4, 8.3) if i % 2 else (8.3, 5.4); [tube([(a, y, lo+h), (b, y, z+h)], t, m) for y in (22.1, 22.9) for h, t, m in ((0, .09, FR), (1., .035, YEL))]; [box(a+(b-a)*k/12-.16, a+(b-a)*k/12+.16, 22.1, 22.9, lo+(z-lo)*k/12-.04, lo+(z-lo)*k/12, DECK) for k in range(1, 12)]
    # The drilling deck over everything, and the closed strip of sheet below its rear.
    box(.55, 13.75, 12.35, 19.2, ZD-.12, ZD, DECK); box(.55, 13.15, 19.2, 23.8, ZD-.12, ZD, DECK); [box(.55, 13.75, y-.13, y+.13, ZD-.45, ZD-.1, FR) for y in (12.5, 19.05)]; [box(x-.13, x+.13, 12.4, 19., ZD-.45, ZD-.1, FR) for x in (.7, 7.25, 13.6)]; fence(.55, 13.75, 12.35, 19.2, ZD, "WSE"); fence(.55, 13.15, 19.2, 23.8, ZD, "WEN")
    z0 = max(LEVELS[-1]+1.4, ZD-2.6); box(X[0]-.05, X[-1]+.05, Y[0]+.1, Y[1]+.25, z0, ZD-.12, m2); n = 30; [box(X[0]+(X[-1]-X[0])*k/n-.05, X[0]+(X[-1]-X[0])*k/n+.05, Y[1]+.25, Y[1]+.32, z0, ZD-.12, m2) for k in range(n+1)]; [box(x-.05, x+.05, Y[0]+.1+.3*k, Y[0]+.2+.3*k, z0, ZD-.12, m2) for x in (X[0]-.08, X[-1]+.08) for k in range(14)]
    if G > 1: box(X[0]+1., X[-1]-1., Y[1]+.3, Y[1]+.36, ZD-1.5, ZD-.8, PANE)
    # Lift shaft in ribbed sheet, with the hoist house on top.
    H = ZD+(3.2, 4.4, 4.8)[G-1]; box(1.05, 3.45, 19.4, 21.8, .25, H, m2); [box(x-.05, x+.05, y-.03, y+.03, .3, H, FR) for y in (19.38, 21.82) for x in [1.15+.31*k for k in range(8)]]; [box(x-.03, x+.03, y-.05, y+.05, .3, H, FR) for x in (1.03, 3.47) for y in [19.5+.31*k for k in range(8)]]
    loft(.75, 4.1, 19.1, 22.3, .1 if G < 3 else .4, [(H, 0), (H+2.1, 0), (H+2.4, .25)], (PATCH[4], PALE, SMOOTH)[G-1]); G > 1 and box(1.3, 3.6, 19.05, 19.12, H+.9, H+1.6, PANE); box(1.7, 2.8, 19.3, 19.4, ZD, ZD+2.1, STEEL)
    # A bridge joins the two derricks.
    z = ZMID; a, b = D[0][0]+2.75, D[1][0]-2.75; box(a, b, 15.1, 16.3, z-.1, z, DECK); fence(a, b, 15.1, 16.3, z, "SN"); z = TOP-3.9; [tube([(D[0][0]+1.9, y, z+q), (D[1][0]-1.9, y, z+q)], .1, FR) for y in (14.2, 17.2) for q in (0, 1.2)]; [tube([(D[0][0]+1.9+k*.93, y, z+(1.2 if k % 2 else 0)), (D[0][0]+1.9+(k+1)*.93, y, z+(0 if k % 2 else 1.2))], .06, FR) for y in (14.2, 17.2) for k in range(3)]
rail.__defaults__ = (0., math.tau, RAILS)
def drums():
    e = random.Random(4); decks = LEVELS
    for i, c in enumerate(D):
        # A thick round table on round concrete legs carries the drum; the walkways hang between slim round pillars.
        [revolve(at(c, 2.65, math.tau*(k+.5)/6, 0)[:2], [(.25, .62), (.7, .62), (.7, .46), (ZT, .46)], CONC, 24) for k in range(6)]; revolve(c, [(ZT, 1.7), (ZT, 3.3), (ZT+.7, 3.3), (ZT+.7, 1.7), (ZT, 1.7)], CONC if G < 3 else SMOOTH, 64); revolve(c, [(ZT+.7, R+.35), (ZT+.95, R+.35), (ZT+.95, R*.97), (Z1, R*.97)], FR, 48)
        revolve(c, [(5.9, .85), (Z1-.6, R*.9), (Z1, R), (Z2, R)]+[(Z2+R*.5*math.sin(t*math.pi/16), max(.6, R*math.cos(t*math.pi/16))) for t in range(1, 9)]+[(ZD+.55, .6)], BODY, 64)
        ring(c, .8, 1.3, 5.75, STEEL, .35); ring(c, .55, .95, ZD+.45, STEEL, .25); revolve(c, [(Z2-1.5, R+.01), (Z2-1.5, R+.05), (Z2-.3, R+.05), (Z2-.3, R+.01)], BAND, 64)
        if G == 1:
            [ring(c, R, R+.16, z, RUST, .2) for z in (11.2, 14.4, 16.4)]
            for a, z in ((-1.9, 11.8), (-1.2, 14.9), (-.6, 11.8), (-.2, 14.9)):
                a += .35*i; m = e.choice(PATCH[2:5]); vs = [at(c, q, a+w, z+k) for q in (R, R+.06) for k in (0, 1.4) for w in (0, .15, .3, .45)]; me = bpy.data.meshes.new("plate"); me.from_pydata(vs, [], [(8+j, 9+j, 13+j, 12+j) for j in range(3)]+[(8, 12, 4, 0), (11, 3, 7, 15), (8, 0, 3, 11), (12, 15, 7, 4)]); o = bpy.data.objects.new("plate", me); bpy.context.collection.objects.link(o); add(o, m)
        elif G == 2: [ring(c, R, R+.08, z, DARK, .1) for z in (10.8, 13.8, 18.4)]
        else: revolve(c, [(10.4, R+.35), (18.6, R+.35), (19.4, (R+.05)/.924), (19.4, R-.1)], INOX, 8, False); [tube([at(c, R+.36, math.tau*k/8, 10.4), at(c, R+.36, math.tau*k/8, 18.6)], .08, BRUSH) for k in range(8)]
        for z in decks: ring(c, R+.05, RD, z-.1, DECK); ring(c, RD-.15, RD+.02, z-.4, FR, .3); rail(c, RD-.06, z, math.pi/2+.42, math.tau*1.25-.42)
        [tube([at(c, RD+.08, a, ZT+.6), at(c, RD+.08, a, ZD-.1)], .12, FR) for a in [math.radians(q) for q in ((-165, -110, -60, -15) if i == 0 else (-165, -120, -70, -15))]]
        # The derrick, a straight square tower with platforms, and in it the drill with its water jets: low in the drum being emptied, high above the one that fills.
        q = 1.9; low = i == 1; zb = ZD+(2.6 if low else 6.9); lattice(c, ZD, TOP-1.1, q, q, 5, FR, (.15, .15, .14)[G-1])
        for z, w, k in ((ZMID, 2.75, 1), (TOP-3.9, 2.5, 0), (TOP-1.1, 2.3, 0)):
            [box(c[0]+a*q-.12, c[0]+a*q+.12, c[1]-q, c[1]+q, z-.3, z-.08, FR) for a in (-1, 1)]; x_ = c[0]; [box(x_-w, x_+w, y-.32, y+.32, z-.08, z, DECK) for y in (c[1]-w+.32, c[1]+w-.32)]; [box(x-.32, x+.32, c[1]-w, c[1]+w, z-.08, z, DECK) for x in (x_-w+.32, x_+w-.32)]; fence(x_-w, x_+w, c[1]-w, c[1]+w, z)
            if k: [tube([(c[0]+a*q, c[1]+b*q, z-1.5), (c[0]+a*(w-.1), c[1]+b*(w-.1), z-.1)], .07, FR) for a in (-1, 1) for b in (-1, 1)]
        box(c[0]-1.1, c[0]+1.1, c[1]-.35, c[1]+.35, TOP-1.1, TOP-.5, (DARK, YEL, INOX)[G-1]); tube([(c[0]-.5, c[1], TOP-.5), (c[0]+.5, c[1], TOP-.5)], .5, DARK)
        tube([(*c, ZD+.4), (*c, TOP-1.1)], .11, STEEL); box(c[0]-.55, c[0]+.55, c[1]-.55, c[1]+.55, zb, zb+1.5, (PATCH[4], YEL, INOX)[G-1]); a = 1 if i else -1; tube([(c[0]+a*2.45, c[1]-1.2, TOP-4.), (c[0]+a*2.6, c[1]-1.2, ZMID+2.6), (c[0]+a*2.95, c[1]-1.2, ZMID+1.), (c[0]+a*2.5, c[1]-1.2, ZMID+.1)], .075, DARK, .9)
        if G == 3: loft(c[0]-2.2, c[0]+2.2, c[1]-2.2, c[1]+2.2, .55, [(ZD, 0), (ZD+2.9, 0), (ZD+3.5, .4)], SMOOTH); loft(c[0]-2.23, c[0]+2.23, c[1]-2.23, c[1]+2.23, .55, [(ZD+1.2, 0), (ZD+2.3, 0)], PANE); loft(c[0]-2.25, c[0]+2.25, c[1]-2.25, c[1]+2.25, .55, [(ZD+.1, 0), (ZD+.5, 0)], LILA)
        if G == 2: box(c[0]-1.1, c[0]+.4, c[1]-3.1, c[1]-2.1, ZD, ZD+2.1, PALE); box(c[0]-1., c[0]+.3, c[1]-3.13, c[1]-3.05, ZD+1., ZD+1.8, PANE)           # the driller's cabin
        # Chute to the pit.
        x = c[0]; loft(x-1.15, x+1.15, 11.2, 12.9, .1, [(2.6, 0), (4.6, 0)], FR) if G == 3 else None; tube([(x, 15.7, 5.9), (x, 15.2, 4.9), (x, 10.9, 2.9)], .95, FR, .8)
    for z in decks: box(D[0][0]+2.9, D[1][0]-2.9, 15.1, 16.3, z-.1, z+.02, DECK)
    ladder_(D[1][0]+RD+.2, 13.9, .25, ZD+1.1); [tube([(D[1][0]+RD-.4, 13.9+q, z), (D[1][0]+RD+.2, 13.9+q, z)], .04, DARK) for z in decks+(ZD,) for q in (0, .45)]
    superstructure()
    # Vapour from both heads goes over to the column at the back; residue comes in below.
    [tube([(c[0]+.6, c[1]+1.2, Z2+.75), (c[0]+.6, 20.2, Z2+.75), (c[0]+.6, 20.2, 14.4)], .34, PIPE, .8) for c in D]; tube([(D[0][0]+.6, 20.2, 14.4), (17.6, 20.2, 14.4), (17.6, 21.2, 14.4)], .42, PIPE, .8)
def pit_():
    x0, x1, y0, y1, h = 1., 12.4, 3.6, 10.6, (2.4, 2.8, 2.8)[G-1]; m = (PATCH[5], CONC, CONC)[G-1]; pit(x0, x1, y0, y1, h, m); box(x0-.35, x1+.35, y0-.35, y0, .25, 1.1, m); heap(9.8, 7.6, 2.7, 2.3, 3); heap(4., 8., 2.2, 1.3, 4)
    # A grab on a bridge crane lifts the coke into the hopper by the pit.
    zc = (6.6, 7.2, 7.2)[G-1]; cr = (FR, YEL, YEL)[G-1]
    for x in (.62, 12.78): [revolve((x, y), [(.25, .28), (zc, .28)], FR, 20) for y in (3.6, 7.1, 10.4)]; box(x-.22, x+.22, 3.1, 10.9, zc, zc+.4, FR)
    for y in (6.3, 7.5): box(.5, 13., y-.18, y+.18, zc+.4, zc+1.1, cr)
    x = 9.6 if G > 1 else 5.4; box(x-.8, x+.8, 6., 7.8, zc+1.1, zc+1.9, (DARK, OX, INOX)[G-1]); [tube([(x+q, 6.9, zc+1.1), (x+q, 6.9, 4.7)], .045, DARK) for q in (-.3, .3)]; drum((x-.85, 6.9, 4.3), (x+.85, 6.9, 4.3), .7, DARK, ())
    loft(13.3, 15., 5.8, 8.2, .1 if G < 3 else .3, [(1.5, .55), (2.5, 0), (4.2, 0)], (PATCH[4], CREAMY, INOX)[G-1]); legs(13.35, 14.95, 5.85, 8.15, 2.6, 2, 2, FR, .12); box(13.5, 14.8, 6., 8., 4.1, 4.25, COKE)
def back():
    c = (17.6, 21.6); h = (24., 28., 31.)[G-1]; column(c, 1.45, h, (PATCH[4], LAG, INOX)[G-1], (h-4.2,), BAND, 3); tube([(*c, h), (*c, h+1.1), (c[0], 23.5, h+1.1), (c[0], 23.5, 5.2), (11.6, 23.6, 5.2), (11.6, 21.2, 5.2), (11.6, 21.2, 2.9)], .26, PIPE, .7)
    # Two lying drums part gas, light oil and sour water; heavy oil leaves the column's side.
    shell((4.3, 21.2, 1.9), (8.1, 21.2, 1.9), 1.25, TEAL); shell((9., 21.2, 1.9), (12.7, 21.2, 1.9), 1.25, (PATCH[3], WHITE, INOX)[G-1]); tube([(8., 21.2, 1.9), (9.1, 21.2, 1.9)], .22, PIPE)
    tube([(18.7, 21.2, 9.), (19.4, 20.8, 9.), (19.4, 20.2, 1.05), (20., 20.2, 1.05)], .28, PIPE, .5); [tube([(x, 21.9, 1.1), (x, 22.7, .75), (x, 24., .75)], .2, PIPE, .3) for x in (6.8, 10.6)]; tube([(9.9, 21.2, 3.), (9.9, 21.2, 3.9), (9.9, 23.2, 3.9), (9.9, 24., 3.9)], .16, YEL, .4)
def front():
    # Residue in at the west edge, a pump, and up to the feet of the drums.
    tube([(0, 1.4, 1.05), (2., 1.4, 1.05)], .3, PIPE); pump(2.8, 1.4, DARK if G < 3 else INOX); pump(5.4, 1.4, DARK if G < 3 else INOX) if G < 3 else None
    tube([(3.4, 1.4, 1.5), (3.4, 2.6, 1.5), (.3, 2.6, 1.5), (.3, 12., 1.5), (.3, 12., 6.6), (1., 13., 6.6), (3.95, 13.9, 6.6), (3.95, 14.9, 6.6)], .24, PIPE, .5); tube([(3.95, 13.2, 6.6), (10.55, 13.2, 6.6), (10.55, 14.9, 6.6)], .24, PIPE, .5)
    if G == 1:                   # where the kiln comes later: a coke yard with a loading trough, spare drums, a water tank for the jets
        tube([(14.2, 7., 1.6), (14.2, 7., 1.2), (17., 7., 1.2)], .3, FR, .3); box(13.6, 20., 6.55, 7.45, .75, .95, FR); [box(13.6, 20., y-.05, y+.05, .95, 1.35, FR) for y in (6.55, 7.45)]; box(13.7, 19.95, 6.65, 7.35, .95, 1.12, COKE); [box(x-.08, x+.08, 6.5, 7.5, .25, .8, FR) for x in (15.6, 17.6, 19.6)]
        revolve((17.3, 13.4), [(.25, 1.9), (5.6, 1.9), (6.3, .3), (6.3, 0)], PATCH[3], 48); [ring((17.3, 13.4), 1.9, 2.02, z, RUST, .14) for z in (1.4, 3., 4.6)]; ladder_(17.1, 11.42, .25, 6., 1); pump(16.4, 10.2, DARK); tube([(17.3, 10.2, 1.3), (18.7, 10.2, 1.3), (18.7, 10.2, 2.4)], .12, STEEL, .3); tube([(17.3, 15.2, 1.), (17.3, 17.4, 1.), (14.3, 17.4, 1.), (14.3, 17.4, ZD+.2), (13.4, 16.4, ZD+.2)], .13, STEEL, .3)
        [revolve((14.6+.8*k, 1.2), [(.25, .32), (1.25, .32)], (DARK, PATCH[2], TEAL, PATCH[5])[k], 20) for k in range(4)]; heap(16.6, 3.9, 1.5, 1.1, 7)
    else: kiln_()
    if G == 3: feedline()
def kiln_():
    """Coke rides up a closed conveyor, tumbles down through a long, slightly tilted, slowly turning tube, and leaves cooled at the front."""
    X = 17.3; a, b = V((X, 16.4, 6.)), V((X, 4.6, 4.9)); u = (b-a).normalized(); M = (OX, INOX)[G-2]; r = 1.35; tube([a, b], r, M, .01)
    q = lambda s: a.lerp(b, s); [tube([q(s)-u*.28, q(s)+u*.28], r+.26, STEEL) for s in (.2, .78)]; tube([q(.5)-u*.22, q(.5)+u*.22], r+.34, DARK); [tube([q(s)-u*.5, q(s)+u*.5], r+.03, BAND) for s in (.08,)]
    [tube([q(.5)+V((math.cos(k*math.tau/26)*(r+.36), 0, math.sin(k*math.tau/26)*(r+.36)))-u*.2, q(.5)+V((math.cos(k*math.tau/26)*(r+.36), 0, math.sin(k*math.tau/26)*(r+.36)))+u*.2], .07, STEEL) for k in range(26)]        # the toothed ring that turns it
    for s in (.2, .78): p = q(s); box(X-1.7, X+1.7, p.y-.7, p.y+.7, .25, p.z-2.35, CONC); [tube([V((X+t*1.0, p.y, p.z-1.62))-u*.45, V((X+t*1.0, p.y, p.z-1.62))+u*.45], .42, DARK) for t in (-1, 1)]; [box(X+t*1.-.3, X+t*1.+.3, p.y-.62, p.y+.62, p.z-2.35, p.z-1.8, DARK) for t in (-1, 1)]
    p = q(.5); box(X+.3, X+1.9, p.y-.7, p.y+.7, .25, 2.4, CONC); drum((X+1.2, p.y-.9, 2.95), (X+1.2, p.y+.9, 2.95), .5, (TEAL, INOX)[G-2], ())
    H = (CREAMY, SMOOTH)[G-2]; loft(X-1.9, X+1.9, 16.2, 18.5, .3, [(4., .5), (4.6, 0), (7.9, 0), (8.8, .7)], H); legs(X-1.7, X+1.7, 16.4, 18.3, 4.2, 2, 2, FR, .14)       # inlet hood
    loft(X-1.8, X+1.8, 2.6, 4.9, .3, [(2.7, .5), (3.3, 0), (6.4, 0), (7.1, .6)], H); loft(X-1.5, X+1.5, 2.3, 5.2, .15, [(.25, 0), (2.8, 0)], (DARK, BRUSH)[G-2]); tube([(X, 2.62, 4.9), (X, 2.4, 4.9)], .5, DARK); tube([(X, 2.42, 4.9), (X, 2.36, 4.9)], .3, GLOW)          # outlet hood, sight glass, cooler
    box(X+1.4, 20., 3.3, 4.2, .75, 1.7, FR); box(19.9, 20., 3.42, 4.08, .85, 1.5, COKE)
    # Closed conveyor from the hopper by the pit to the inlet; the hot gas leaves through a dust catcher and a short stack.
    tube([(14.15, 7., 1.7), (14.4, 17.3, 9.4)], .0, FR); A, B = V((14.35, 7.2, 1.9)), V((14.6, 17.3, 9.6)); w = (B-A).normalized(); n = V((w.y, -w.x, 0)).normalized(); s = w.cross(n)
    me = bpy.data.meshes.new("run"); me.from_pydata([p+n*i*.5+s*j*.45 for p in (A, B) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]); o = bpy.data.objects.new("run", me); bpy.context.collection.objects.link(o); add(o, (PALE, BRUSH)[G-2]); [tube([A.lerp(B, t), (A.lerp(B, t).x, A.lerp(B, t).y, .25)], .13, FR) for t in (.4, .8)]
    body(14., 15.2, 16.8, 18., 8.7, 10.6, H, .08); tube([(14.7, 17.4, 9.2), (15.4, 17.4, 8.9), (16.2, 17.4, 8.2)], .4, FR, .3)
    c = (18.2, 17.5); tube([(17.2, 17.5, 8.4), (17.2, 17.5, 9.8), (18.2, 17.5, 9.8)], .42, PIPE, .5); revolve(c, [(8.7, .3), (9.6, .85), (11.6, .85), (12., .5), (13.8, .5), (13.8, .66), (14.4, .66), (14.4, .45)], (PALE, INOX)[G-2], 32); revolve(c, [(13.8, .67), (14.4, .67)], BAND, 32)
def feedline():
    """G3: a slim tower and four fine filters clean the aromatic feed, so that the coke grows in needles."""
    c = (14.05, 21.7); revolve(c, [(.25, 1.2), (.9, 1.2), (1.1, .85), (33.4, .85), (34., .3), (34., 0)], INOX, 48); revolve(c, [(29.6, .87), (32.4, .87)], LILA, 48); [(ring(c, .85, 1.2, z, GRATE), rail(c, 1.17, z+.1, m=BRUSH)) for z in (27.4,)]; [ring(c, .85, .92, z, BRUSH, .1) for z in (6., 12., 22.)]
    loft(5.2, 12.2, .5, 2.7, .2, [(.25, 0), (.75, 0)], DARK)
    for k in range(4): p = (6.2+1.65*k, 1.6); revolve(p, [(.75, .45), (1.2, .7), (4.4, .7), (4.8, .45), (5., .18), (5.5, .18)], INOX if k % 2 else SMOOTH, 32); ring(p, .7, .76, 2.4, LILA, .5)
    tube([(6.2, 1.6, 5.5), (11.15, 1.6, 5.5), (12.95, 1.6, 5.5), (12.95, 1.6, 1.3), (12.95, 3., 1.3)], .17, INOX, .4); tube([(0, .5, .7), (5.6, .5, .7), (5.6, 1.2, 1.)], .17, INOX, .3)
box(-400, 500, -400, 500, -.3, -.02, GROUND); box(0, 20, 0, 24, -.02, .25, CONC); [box(v-.04, v+.04, 0, 24, .25, .256, DARK) for v in (5, 10, 15)]; [box(0, 20, v-.04, v+.04, .25, .256, DARK) for v in (4, 8, 12, 16, 20)]
drums(); pit_(); back(); front(); people((13.6, 1.6), (18.6, 9.), (8., 2.2) if G < 3 else (14.4, 4.)); PLAIN or pickup(5, -4.4)
MARKS = dict(drill=(D[1][0]+.6, 15., ZD+5.), drums=(D[0][0]-1.4, 13.9, 14.6), pit=(8.6, 6., 1.6), crane=(2., 6.1, (7.6, 8.1, 8.1)[G-1]), column=(18.6, 20.8, 17.), kiln=(18.6, 9., 5.8), feed=(8., .8, 4.), tower=(14.4, 20.9, 30.8))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100 for v in [w.co for w in o.evaluated_get(dg).to_mesh().vertices]]
print("ON THE PLOT", [round(f(p[i] for p in P), 2) for i in range(3) for f in (min, max)]); Q = 1600 if PLAIN else 1300; shoot(OUT, (10.4, 12., 17.2), 50, Q, Q, MARKS, samples=28, d=(-.62, 1., .6) if BACK else (.62, -1., .60))
