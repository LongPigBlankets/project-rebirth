"""What the Machine Tools of grades 1 to 4 share: logs and boards, roller tables, belts and pulleys, bars, gears and swarf.

All four stand on 16 x 10 m and are laid out alike. Goods run along the back edge: in at the west end, out at the east end, 0.8 m up, 1 m from
the edge, and nothing stands behind that line. Waste leaves in the middle of the east edge. A machine that is not beside the line reaches it by
a conveyor of its own, or stands in a closed housing with a tunnel to it.
Blender's axes: X east, Y north, Z up, metres. Lengths count from the plot's south-west corner.
"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advanced_kit import *
from mixer_builder import motor, funnel, conveyor, PEARL, SEA

T = .15; HALF = (8., 5.); PLOT_AT = Matrix.Translation(V((-8., -5., 0)))
LINE, OUT, TOP_Z = 9., 5., .8          # the goods line, the waste trough, and the height of both
MARKS = {'Port_stock_in': (-8, 4, .8), 'Port_product_out': (8, 4, .8), 'Port_waste_out': (8, 0, .8)}
BARK, SAPWOOD, BRIGHT, STEEL_, SWARF = '6b4a33', 'c99a62', 'b3b9bc', '868e92', 'a9b0b3'


def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def here(x, y, z=0., turn=0.): return placed(Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(turn, 4, 'Z'))
def lying(p, axis='Y'): return placed(Matrix.Translation(V(p)) @ AXIS[axis])
def block(x0, x1, y0, y1, z0, z1, m=CON): box(m, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))
def drumlike(p, axis, r, a, b, m, n=24):
    """A closed cylinder from a to b along an axis through p."""
    with lying(p, axis): rev(m, [(a, 0), (a, r), (b, r), (b, 0)], n)
def rod(p, axis, r, a, b, m=IRON, n=14): drumlike(p, axis, r, a, b, m, n)


# ------------------------------------------------------------------ wood
def log(a, b, r, seed=1, cut=None):
    """A log along X, rough bark outside and rings on its ends; `cut` leaves off all that lies north of that offset."""
    e = random.Random(seed); n = 26 if near() else 14 if not far() else 7; (x0, y, z), (x1, _, _) = a, b; bark, wood = lin(BARK, .95), lin(SAPWOOD, 1.); ring_ = []
    for i in range(n): t = math.tau*i/n; k = 1+(0 if far() else e.uniform(-.035, .035)); ring_.append((r*k*math.cos(t), r*k*math.sin(t)))
    if cut is not None: ring_ = [(min(u, cut), v) for u, v in ring_]
    k = 1 if far() else 12 if near() else 4; xs = [x0+(x1-x0)*i/k for i in range(k+1)]; pts, cols = [], []; streak = [e.uniform(.45, 1.25) for _ in range(n)]
    for x in xs:
        s = 1 if x in (x0, x1) else e.uniform(.97, 1.03)
        for u, v in ring_: pts.append((x, y+(u*s if cut is None or u < cut-.01 else u), z+v*s)); c = streak[(len(pts)-1) % n]*(1 if far() else e.uniform(.62, 1.3)); cols.append([q*c for q in bark])
    faces(CON, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k) for i in range(n)], cut is None, cols)
    if cut is not None: h = math.sqrt(r*r-cut*cut); tint(.95, SAPWOOD); g.hexa(CON, [(x, y+q, z+s*h) for q in (cut-.004, cut+.003) for x, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))])
    for x, s in ((x0, -1), (x1, 1)):
        for k, v in ((1., .8), (.80, 1.), (.62, .86), (.45, 1.), (.2, .8)) if near() else ((1., 1.),):
            q = [(x+s*.004*(2-k), y+u*k, z+w*k) for u, w in ring_]; tint(v, SAPWOOD); faces(CON, q, [tuple(range(n)) if s > 0 else tuple(reversed(range(n)))])
def board(L, w, t, x=0., y=0., z=0., v=1.): tint(v, SAPWOOD); box(CON, (x, y, z), (L, w, t))
def pile(x0, x1, y0, y1, layers, seed=2, z0=T):
    """Boards stacked to dry, with laths between the layers."""
    e = random.Random(seed); tint(.6); [box(WOOD, (x, (y0+y1)/2, z0+.07), (.14, y1-y0, .14)) for x in (x0+.3, x1-.3)]; k = max(2, round((y1-y0)/.22))
    for j in range(layers):
        z = z0+.18+j*.085
        for i in range(k if not far() else 1): w = (y1-y0)/(k if not far() else 1); board(x1-x0-e.uniform(0, .10), w-.02, .058, (x0+x1)/2, y0+w*(i+.5), z, e.uniform(.78, 1.04))
        if near(): tint(.7); [box(WOOD, (x, (y0+y1)/2, z+.042), (.05, y1-y0, .027)) for x in (x0+.3, x1-.3)]


# ------------------------------------------------------------------ conveyors
def rollers(a, b, w, hue=RED, legs=None, m=PAINT, step=.40, roll=ZINC, deep=.17, r=.055):
    """A roller table from a to b; the heights in a and b are those of the rollers' tops, where goods lie. `legs` gives distances from a."""
    a, b = V(a), V(b); L = math.hypot(b.x-a.x, b.y-a.y); fall = (b.z-a.z)/L; z = lambda x: a.z+fall*x
    with here(a.x, a.y, 0, math.atan2(b.y-a.y, b.x-a.x)):
        tint(.72, hue); [bar(m, (0, s*(w/2+.045), z(0)-deep/2+.015), (L, s*(w/2+.045), z(L)-deep/2+.015), .07, deep) for s in (-1, 1)]
        k = max(2, round(L/(step if not far() else 1.3))); tint(.74)
        for i in range(k): x = L*(i+.5)/k; tube(roll, [(x, -w/2, z(x)-r), (x, w/2, z(x)-r)], r, 10 if near() else 6)
        for x in legs if legs is not None else [.25+(L-.5)*i/max(1, round(L/2.4)) for i in range(max(1, round(L/2.4))+1)]:
            tint(.64, hue); [bar(m, (x, s*(w/2+.045), T), (x, s*(w/2+.045), z(x)-deep+.02), .08) for s in (-1, 1)]; far() or bar(m, (x, -w/2-.045, T+.2), (x, w/2+.045, T+.2), .05); tint(.55)
            near() and [box(IRON, (x, s*(w/2+.045), T+.012), (.17, .17, .024)) for s in (-1, 1)]
def trough(x0, hue='8f8a80', fill=SWARF, m=ZINC, w=.70, curls=0, y=OUT, open_to=None):
    """The open trough that takes waste to the east edge; its south wall starts at `open_to`, where something empties into it."""
    x1 = 16.; z = TOP_Z; tint(.90, hue) if m == COAT else tint(.74); box(m, ((x0+x1)/2, y, z-.20), (x1-x0, w, .04)); [box(m, ((a+x1)/2, y+s*(w/2-.015), z-.05), (x1-a, .03, .30)) for s, a in ((-1, open_to or x0), (1, x0))]; box(m, (x0+.015, y, z-.05), (.03, w, .30))
    for x in [x0+.15+(x1-x0-.3)*i/max(1, round((x1-x0)/1.7)) for i in range(max(1, round((x1-x0)/1.7))+1)]: tint(.85, hue) if m == COAT else tint(.62); q = COAT if m == COAT else RUST; box(q, (x, y, z-.26), (.09, w+.10, .08)); [bar(q, (x, y+s*(w/2+.02), T), (x, y+s*(w/2+.02), z-.26), .07) for s in (-1, 1)]
    if not far():
        e = random.Random(7); n = max(4, round((x1-x0)*4)); u = w/2-.05; q = [(x0+.05+(x1-x0-.06)*i/n, y+s*u, z-.13+(.10 if s == 0 else 0)+e.uniform(0, .025)) for i in range(n+1) for s in (-1, 0, 1)]; tint(1., fill); faces(CON if fill != SWARF else ZINC, q, [(3*i+j, 3*i+3+j, 3*i+4+j, 3*i+1+j) for i in range(n) for j in range(2)], True)
    else: tint(1., fill); box(CON if fill != SWARF else ZINC, ((x0+x1)/2, y, z-.12), (x1-x0-.08, w-.08, .06))
    curls and shavings(x0+.15, x1-.1, y-w/2+.12, y+w/2-.12, z-.02, curls)
def shavings(x0, x1, y0, y1, z, k, seed=5, r=.05):
    """Curls of turned metal."""
    e = random.Random(seed)
    for i in range(k if near() else k//3 if not far() else 0):
        x, y, t, s = e.uniform(x0, x1), e.uniform(y0, y1), e.uniform(0, 6), e.uniform(.7, 1.4)*r; tint(e.uniform(.75, 1.1), BRIGHT); p = [V((x+s*2.2*(j/5-.5)*math.cos(t)-s*math.sin(j*1.3)*math.sin(t), y+s*2.2*(j/5-.5)*math.sin(t)+s*math.sin(j*1.3)*math.cos(t), z+s*(1+math.cos(j*1.3))*.8)) for j in range(6)]
        w = V((0, 0, .014)); q = [u+k*w for u in p for k in (-1, 1)]; n = len(p)-1; f = [(2*j, 2*j+2, 2*j+3, 2*j+1) for j in range(n)]; faces(ALLOY, q, f); faces(ALLOY, q, [t[::-1] for t in f])


# ------------------------------------------------------------------ belts and wheels
def pulley(z, r, w=.20, hue=RED, spokes=True):
    """Round the local Z axis, its middle at z."""
    tint(.72, hue); rev(PAINT, [(z-w/2, .05), (z-w/2, r-.03), (z-w/2+.01, r), (z+w/2-.01, r), (z+w/2, r-.03), (z+w/2, .05)], 30); tint(.30)
    for i in range(4 if spokes and near() and r > .2 else 0): a = math.tau*i/4+.4; [box(BLACK, (r*.56*math.cos(a), r*.56*math.sin(a), z+s*(w/2+.002)), (r*.32, r*.32, .008), a) for s in (-1, 1)]
def belt(a, ra, b, rb, axis='Y', w=.15, hue=None):
    """A flat belt round two pulleys whose shafts lie along `axis`; a and b are their middles."""
    a, b = V(a), V(b); s = V((0, 1, 0)) if axis == 'Y' else V((1, 0, 0)); L = (b-a).length; d = (b-a)/L; n = d.cross(s).normalized(); k = 10 if near() else 5; t = .014; ra += t/2+.004; rb += t/2+.004; tint(.30)
    lean = math.asin((ra-rb)/L); up = lambda q, c: n*q*math.cos(c)+d*math.sin(c)       # where a straight run leaves the wheels
    for q in (-1, 1): flat(a+up(q, lean)*ra, b+up(q, lean)*rb, s, w, t)
    for c, r, q in ((a, ra, -1), (b, rb, 1)):
        half = math.pi/2+(lean if q < 0 else -lean); p = [c+(d*q*math.cos(u)+n*math.sin(u))*r for u in (-half+2*half*i/k for i in range(k+1))]; [flat(u, v, s, w, t) for u, v in zip(p, p[1:])]
def flat(a, b, s, w, t):
    """A strip from a to b whose width lies along s."""
    n = (V(b)-V(a)).cross(s).normalized(); g.hexa(HIDE, [e+s*u*w/2+n*v*t/2 for e in (V(a), V(b)) for u, v in SQUARE])
def gearwheel(r, h, z=0., m=ALLOY, k=24, hue=BRIGHT, hub=True):
    tint(.92, hue); rev(m, [(z, .0), (z, r*.92), (z+h, r*.92), (z+h, r*.74), (z+h*.7, r*.70), (z+h*.7, r*.34), (z+h*1.12, r*.30), (z+h*1.12, r*.14), (z+h*.8, r*.14), (z+h*.8, 0)], 30)
    if not far(): [box(m, (r*.955*math.cos(t), r*.955*math.sin(t), z+h/2), (r*.13, r*math.tau/k*.5, h*.98), t) for t in (math.tau*i/k for i in range(k))]
def bars(x0, x1, y, n, rows, r, z0=T+.20, hue=STEEL_, seed=3):
    """Round bars lying along X in a cradle; y is the middle."""
    e = random.Random(seed); w = 2.06*r*n
    for x in (x0+.35, x1-.35): tint(.6); bar(RUST, (x, y-w/2-.14, z0-.05), (x, y+w/2+.14, z0-.05), .10, .10); [bar(RUST, (x, y+s*(w/2+.06), T), (x, y+s*(w/2+.06), z0+1.85*r*rows), .08) for s in (-1, 1)]
    for j in range(rows):
        for i in range(n-(j % 2)): u = y-w/2+r*1.03+2.06*r*(i+.5*(j % 2)); tint(e.uniform(.78, 1.05), BRIGHT if e.random() < .5 else hue); rod((0, u, z0+r+1.74*r*j), 'X', r, x0+e.uniform(0, .10), x1-e.uniform(0, .10), ALLOY, 14)
def slats(x0, x1, y0, y1, hue=GREEN, m=PAINT, z=TOP_Z):
    """A broad conveyor of steel slats that runs north to the goods line."""
    tint(.45); block(x0, x1, y0+.06, y1-.02, z-.12, z-.05, m); k = max(3, round((y1-y0-.1)/(.16 if near() else .3 if not far() else .8)))
    for i in range(k): tint(.78 if i % 2 else .70); a = y0+.05+(y1-y0-.08)*i/k; block(x0+.02, x1-.02, a, a+(y1-y0-.08)/k-.025, z-.05, z, ALLOY if m == COAT else ZINC)
    for x in (x0-.05, x1+.05): tint(.72, hue); block(x-.04, x+.04, y0, y1, z-.20, z+.05, m); [bar(m, (x, y, T), (x, y, z-.20), .09) for y in (y0+.25, (y0+y1)/2, y1-.25)]
    tint(.62, hue); [bar(m, (x0, y, .35), (x1, y, .35), .06) for y in (y0+.25, y1-.25)]
    tint(.6); rod((0, y0+.10, z-.12), 'X', .09, x0-.02, x1+.02, IRON, 14)
def roll_(x0, x1, y, z, r, m=ALLOY, neck=.45):
    """A turned roll along X with its necks."""
    n = min(.5, (x1-x0)*.13)
    with lying((0, y, z), 'X'): tint(.92, BRIGHT); rev(m, [(x0, 0), (x0, r*neck), (x0+n, r*neck), (x0+n, r*.7), (x0+n+.10, r*.72), (x0+n+.16, r), (x1-n-.16, r), (x1-n-.10, r*.72), (x1-n, r*.7), (x1-n, r*neck), (x1, r*neck), (x1, 0)], 36)


# ------------------------------------------------------------------ grades 3 and 4
def filter_house(x0, x1, y0, y1, low, high, body, leg, spout=.95, w=.22):
    """A filter on legs over a hopper; what it catches leaves by the spout."""
    cx, cy = (x0+x1)/2, (y0+y1)/2
    for x in (x0+.09, x1-.09):
        for y in (y0+.09, y1-.09): tint(.85, leg); bar(COAT, (x, y, T), (x, y, low+.05), .14); tint(.6); box(CON, (x, y, T+.03), (.28, .28, .07))
    far() or [(tint(.8, leg), bar(COAT, (x0+.09, y, .35), (x1-.09, y, low-.10), .06), bar(COAT, (x1-.09, y, .35), (x0+.09, y, low-.10), .06)) for y in (y0+.09, y1-.09)]
    funnel(COAT, body, (cx-w, cx+w, cy-w, cy+w), spout, (x0+.02, x1-.02, y0+.02, y1-.02), low, .85); tint(.94, body); block(x0, x1, y0, y1, low, high, COAT); tint(.78, body); block(x0-.05, x1+.05, y0-.05, y1+.05, high, high+.10, COAT); tint(.74, leg); block(x0-.03, x1+.03, y0-.03, y1+.03, low-.05, low+.07, COAT)
    if not far(): # ribs, and a door with its hinges
        tint(.80, body); [bar(COAT, (x, y, low+.1), (x, y, high), .05, .05) for x in (x0+(x1-x0)*i/3 for i in (0, 1, 2, 3)) for y in (y0-.012, y1+.012)]; [bar(COAT, (x, y, low+.1), (x, y, high), .05, .05) for x in (x0-.012, x1+.012) for y in (y0+(y1-y0)*i/2 for i in (0, 1, 2))]; tint(.5); near() and [box(COAT, (x0+(x1-x0)*(i+.5)/9, y0-.02, high-.35-.05*j), (.12, .012, .018)) for i in range(9) for j in range(4)]
def mill(r, h, k=10, hue=BRIGHT, tip='c08a35', deep=None):
    """A face mill round the local Z axis, its teeth down at z = 0."""
    tint(.85, hue); rev(ALLOY, [(.05, 0), (.05, r*.62), (.10, r*.93), (h, r*.93), (h+.04, r*.70), (h+.12, r*.45), (h+.12, 0)], 40)
    for i in range(k if not far() else 0): t = math.tau*i/k; tint(.75, hue); box(ALLOY, (r*.93*math.cos(t), r*.93*math.sin(t), h*.5), (r*.18, r*.17, h*.9), t); tint(.9, tip); box(ALLOY, (r*.98*math.cos(t), r*.98*math.sin(t), h*.25), (r*.14, r*.10, h*.5+.02), t)
def fluted(r, h, k=6, tip='c08a35'):
    """A long cutter with twisted edges."""
    tint(.8, tip); rev(ALLOY, [(0, 0), (0, r*.80), (h, r*.80), (h, 0)], 24); n = 10 if near() else 5
    for i in range(k if not far() else 0):
        for j in range(n):
            t, u = math.tau*i/k+1.5*j/n, math.tau*i/k+1.5*(j+1)/n; tint(1., tip); bar(ALLOY, (r*.90*math.cos(t), r*.90*math.sin(t), h*j/n), (r*.90*math.cos(u), r*.90*math.sin(u), h*(j+1)/n), r*.24, r*.17)
def hose(pts, r, bend, hue=DARK, m=COAT):
    """A flexible duct with its rings."""
    duct(pts, r, bend, m, hue)
def cable_chain(pts, w=.22, h=.09):
    """Cables that follow a slide, in their jointed carrier."""
    p = [V(q) for q in pts]; tint(.42); L = 0
    for a, b in zip(p, p[1:]):
        n = 1 if far() else max(1, round((b-a).length/(.12 if near() else .4))); [bar(BLACK, a.lerp(b, (i+.06)/n), a.lerp(b, (i+.94)/n), w, h) for i in range(n)]
def lockers(x0, x1, y0, y1, h, k, hue, base=DARK):
    """A row of electrical cabinets whose doors face south."""
    tint(.80, base); block(x0-.03, x1+.03, y0+.02, y1, T, T+.16, COAT); w = (x1-x0)/k
    for i in range(k):
        a = x0+w*i; tint(.93 if i % 2 else .97, hue); block(a+.012, a+w-.012, y0+.02, y1, T+.16, h, COAT); tint(.97, hue); far() or block(a+.05, a+w-.05, y0, y0+.03, T+.24, h-.08, COAT)
        if near(): tint(.45, hue); [block(a+w*.32, a+w*.68, y0-.006, y0+.002, z+.045*j, z+.02+.045*j, COAT) for z in (h-.62, .55) for j in range(5)]; tint(.5); block(a+w-.12, a+w-.085, y0-.03, y0, 1.15, 1.40, ALLOY)
    tint(.85, hue); block(x0-.01, x1+.01, y0, y1+.01, h, h+.05, COAT)
def steel_block(x0, x1, y0, y1, z0, h, v=.7):
    """Rough steel, still dark from the furnace."""
    tint(v, '6e6a68'); block(x0, x1, y0, y1, z0, z0+h, ALLOY); tint(v*.8, '6e6a68'); far() or [block(x0+.02, x1-.02, y0+.02, y1-.02, z0+h, z0+h+.012, ALLOY)]
def casting(L, w, h):
    """An engine block being machined, drawn from the middle of its foot: bright where the cutter has been, with its bores."""
    tint(.62, STEEL_); block(-L/2, L/2, -w/2, w/2, 0, h-.05, ALLOY); tint(.55, STEEL_); block(-L/2-.05, L/2+.05, -w/2-.04, w/2+.04, 0, .10, ALLOY); tint(.95, BRIGHT); block(-L/2-.02, L/2+.02, -w/2-.02, w/2+.02, h-.05, h, ALLOY); n = 3
    for i in range(n):
        x = L*(i-(n-1)/2)*.30
        with here(x, 0, h): tint(.30); rev(BLACK, [(.004, L*.115), (.004, 0)], 22); tint(1., BRIGHT); far() or rev(ALLOY, [(0, L*.135), (.012, L*.135), (.012, L*.115), (.004, L*.115)], 22)
    far() or [(tint(.35), rod((x, 0, h*.45), 'Y', L*.075, s*(w/2)-.004, s*(w/2)+.004, BLACK, 16)) for x in (-L*.25, L*.25) for s in (-1, 1)]; tint(.45); near() and [box(BLACK, (a*L*.44, b*w*.40, h+.002), (.05, .05, .006)) for a in (-1, -.33, .33, 1) for b in (-1, 1)]
