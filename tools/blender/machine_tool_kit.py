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
import mixer_builder as mixer
from mixer_builder import funnel, PEARL, SEA
import advanced_kit

COAT, ALLOY = 'Advanced_Enamel', 'Advanced_Turned'
PANE = 'Machine_Pane'                    # glass one can see through     # a smooth coat and turned steel of their own; the older ones look like bark at this size

T = .15; HALF = (8., 5.); PLOT_AT = Matrix.Translation(V((-8., -5., 0)))
LINE, OUT, TOP_Z = 9., 5., .8          # the goods line, the waste trough, and the height of both
MARKS = {'Port_stock_in': (-8, 4, .8), 'Port_product_out': (8, 4, .8), 'Port_waste_out': (8, 0, .8)}
BARK, SAPWOOD, BRIGHT, STEEL_, SWARF = '6b4a33', 'c99a62', 'b3b9bc', '868e92', 'a9b0b3'


def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def here(x, y, z=0., turn=0.): return placed(Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(turn, 4, 'Z'))
def lying(p, axis='Y'): return placed(Matrix.Translation(V(p)) @ AXIS[axis])
def block(x0, x1, y0, y1, z0, z1, m=CON):
    if m == COAT and min(x1-x0, y1-y0, z1-z0) > .16: return plated([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    box(m, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))
def machine_materials():
    """The advanced ones, and the two that belong to the Machine Tools."""
    advanced_materials(); folder = g.ROOT/'assets/materials/advanced'
    for name, stem, metal in ((COAT, 'enamel', .04), (ALLOY, 'turned', .60)):
        m = bpy.data.materials['Furnace_Iron'].copy(); m.name = name; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = metal
        for n in m.node_tree.nodes:
            if n.type != 'TEX_IMAGE': continue
            kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); space = n.image.colorspace_settings.name
            n.image = bpy.data.images.load(str(folder/f'advanced_{stem}_{kind}.png'), check_existing=True); n.image.name = f'advanced_{stem}_{kind}'; n.image.colorspace_settings.name = space
    m = drum.material(PANE, (.09, .17, .19)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .26; b.inputs['Roughness'].default_value = .10; m.surface_render_method = 'BLENDED'
def plated(p, c=.03, m=None, low=.80, high=.93):
    """A welded body from eight corners, the lower four first and each four in order round. Its edges are rounded and catch the light,
    its sides darken toward the foot and its top is the lightest, so that large plain faces do not look like cut card."""
    m = m or COAT; p = [V(q) for q in p]; mid = sum(p, V((0, 0, 0)))/8; hue = TINT[:]; z0, z1 = min(q.z for q in p), max(q.z for q in p); tone = lambda z: low+(high-low)*(z-z0)/max(.01, z1-z0)
    sides = [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]; c = min(c, .22*min((p[a]-p[b]).length for a, b in ((0, 1), (1, 2), (0, 4)))); inner = {}
    def put(q, shade):
        a, b, d = q[0], q[1], q[2]
        if (b-a).cross(d-a).dot(sum(q, V((0, 0, 0)))/len(q)-mid) < 0: q, shade = q[::-1], shade[::-1]
        faces(m, q, [tuple(range(len(q)))], False, [[min(1., x*k) for x in hue] for k in shade])
    for i, f in enumerate(sides):
        q = []
        for j, v in enumerate(f):
            a, b = p[f[j-1]]-p[v], p[f[(j+1) % 4]]-p[v]; u = p[v] if not near() else p[v]+a.normalized()*c+b.normalized()*c; inner[i, v] = u; q.append(u)
        put(q, [high*1.06]*4 if i == 1 else [low*.8]*4 if i == 0 else [tone(u.z) for u in q])
    if not near(): return
    for i in range(6):
        for k in range(i+1, 6):
            e = [v for v in sides[i] if v in sides[k]]
            if len(e) == 2: put([inner[i, e[0]], inner[i, e[1]], inner[k, e[1]], inner[k, e[0]]], [min(1.12, tone(inner[i, v].z)*1.22) for v in (e[0], e[1], e[1], e[0])])
    for v in range(8): put([inner[i, v] for i in range(6) if (i, v) in inner], [min(1.12, tone(p[v].z)*1.22)]*3)
def turned_out(q, mid, v, hue, m=None):
    """One flat plate that faces away from `mid`, whichever way round its corners were given."""
    q = [V(p) for p in q]
    if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q, V((0, 0, 0)))/len(q)-V(mid)) < 0: q = q[::-1]
    tint(v, hue); faces(m or COAT, q, [tuple(range(len(q)))])
def cover(face, at_, u0, u1, z0, z1, hue, v=.9, m=None, screws=True, out=.022):
    """A bolted cover plate with a dark joint round it. `face` is 'x', '-x', 'y', '-y' or 'z': the way it looks; `at_` is where the wall behind it lies.
    u runs along the wall; on top ('z') u is x and the other pair is y."""
    s = -1 if face[0] == '-' else 1; a = face[-1]
    def lay(d0, d1, in_, m):
        lo, hi = sorted((at_+s*d0, at_+s*d1)); q = (u0+in_, u1-in_, z0+in_, z1-in_)
        box_ = (lo, hi)+q if a == 'x' else q[:2]+(lo, hi)+q[2:] if a == 'y' else q+(lo, hi); box(m, tuple((box_[2*i]+box_[2*i+1])/2 for i in range(3)), tuple(box_[2*i+1]-box_[2*i] for i in range(3)))
    if far(): return
    tint(.30); lay(-.01, .004, 0., BLACK); tint(v, hue); lay(0., out, .018, m or COAT)
    if near() and screws:
        tint(.40, '8a9096'); w, h = u1-u0, z1-z0
        for u in (u0+.07, u1-.07) if w < 1.3 else (u0+.07, (u0+u1)/2, u1-.07):
            for z in (z0+.07, z1-.07) if h < 1.3 else (z0+.07, (z0+z1)/2, z1-.07): d = at_+s*(out+.006); box(ALLOY, (d, u, z) if a == 'x' else (u, d, z) if a == 'y' else (u, z, d), (.035, .035, .035))
def louvres(face, at_, u0, u1, z0, z1, hue, v=.5):
    """Slits that let a cabinet breathe."""
    s = -1 if face[0] == '-' else 1; k = max(2, round((z1-z0)/.09))
    if far(): return
    tint(.28); q = lambda z, h, d, m: block(*sorted((at_-s*.01, at_+s*d)), u0, u1, z, z+h, m) if face[-1] == 'x' else block(u0, u1, *sorted((at_-s*.01, at_+s*d)), z, z+h, m); q(z0, z1-z0, .005, BLACK); tint(v+.35, hue); near() and [q(z0+(z1-z0)*i/k+.02, (z1-z0)/k*.5, .03, COAT) for i in range(k)]
def joint(x0, x1, y0, y1, z, hue, v=.86, out=.07, h=.09, turn=False):
    """Two flanges bolted together all round, where one welded body stands on another; the joint lies at z."""
    if far(): return
    tint(.25); block(x0-out+.02, x1+out-.02, y0-out+.02, y1+out-.02, z-.012, z+.012, BLACK); tint(v, hue); [block(x0-out, x1+out, y0-out, y1+out, a, b, COAT) if h > .16 else box(COAT, ((x0+x1)/2, (y0+y1)/2, (a+b)/2), (x1-x0+2*out, y1-y0+2*out, b-a)) for a, b in ((z-h, z-.012), (z+.012, z+h))]
    if near():
        tint(.40, '8a9096'); d = out*.55; nx, ny = max(2, round((x1-x0)/.32)), max(2, round((y1-y0)/.32)); spots = [(x0+(x1-x0)*i/nx, y) for i in range(nx+1) for y in (y0-d, y1+d)]+[(x, y0+(y1-y0)*i/ny) for i in range(1, ny) for x in (x0-d, x1+d)]
        [box(ALLOY, (x, y, z+s*(h+.015)), (.055, .055, .035)) for x, y in spots for s in (-1, 1)]
def motor(r, L, hue=SEA):
    """The shared electric motor, with a grille over its fan."""
    mixer.motor(r, L, hue, COAT); tint(.42, '6a7075'); far() or [rev(ALLOY, [(L-.045, a), (L-.025, a), (L-.025, a+r*.09), (L-.045, a+r*.09)], 24) for a in (0, r*.28, r*.55)]
def duct(pts, r, bend=None, m=None, hue=STEEL, v=1., seams=1.6, n=None): advanced_kit.duct(pts, r, bend, m or ALLOY, hue, v, seams, n)
def conveyor(a, b, y, w=.62, hue=DARK, feet=(), m=None, load=None): mixer.conveyor(a, b, y, w, hue, feet, m or COAT, load)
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
    for i in range(5 if spokes and not far() and r > .2 else 0): # round holes, dark inside, with a lighter rim
        a = math.tau*i/5+.4; q, c = r*.56, r*.165
        for s in (-1, 1):
            face = z+s*(w/2+.003); ring_ = [(q*math.cos(a)+c*math.cos(math.tau*j/12), q*math.sin(a)+c*math.sin(math.tau*j/12), face) for j in range(12)]; faces(BLACK, ring_, [tuple(range(12)) if s > 0 else tuple(reversed(range(12)))])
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
def passes(a, b, r, e, top=1.02):
    """The marks of each pass of the tool along a turned surface: (place, radius, shade), bright bands with a fine groove between them."""
    out = []; k = 0 if far() else max(3, round((b-a)/.24))
    for i in range(k): u, w, v = a+(b-a)*i/k, a+(b-a)*(i+1)/k, e.uniform(top*.82, top); out += [(u+.006, r, v), (w-.014, r, v*.96), (w-.010, r-.007, .60), (w, r-.007, .60)]
    return out
def roll_(x0, x1, y, z, r, m=ALLOY, neck=.45):
    """A turned roll along X with its necks."""
    n = min(.5, (x1-x0)*.13)
    e = random.Random(4); a, b = x0+n+.16, x1-n-.16; shade = lambda v: lin(BRIGHT, v)
    ends = lambda s, x: [(x, 0, .70), (x, r*neck, .80), (x+s*n, r*neck, .92), (x+s*n, r*.7, .62), (x+s*(n+.10), r*.72, .82), (x+s*(n+.16), r, .90)]
    path = ends(1, x0)+passes(a, b, r, e)+ends(-1, x1)[::-1]
    with lying((0, y, z), 'X'): rev(m, [(q[0], q[1]) for q in path], 36, [shade(q[2]) for q in path])


# ------------------------------------------------------------------ grades 3 and 4
def filter_house(x0, x1, y0, y1, low, high, body, leg, spout=.95, w=.22):
    """A filter on legs over a hopper; what it catches leaves by the spout."""
    cx, cy = (x0+x1)/2, (y0+y1)/2
    for x in (x0+.09, x1-.09):
        for y in (y0+.09, y1-.09): tint(.85, leg); bar(COAT, (x, y, T), (x, y, low+.05), .14); tint(.6); box(CON, (x, y, T+.03), (.28, .28, .07))
    far() or [(tint(.8, leg), bar(COAT, (x0+.09, y, .35), (x1-.09, y, low-.10), .06), bar(COAT, (x1-.09, y, .35), (x0+.09, y, low-.10), .06)) for y in (y0+.09, y1-.09)]
    funnel(COAT, body, (cx-w, cx+w, cy-w, cy+w), spout, (x0+.02, x1-.02, y0+.02, y1-.02), low, .85); tint(.94, body); block(x0, x1, y0, y1, low, high, COAT); tint(.78, body); block(x0-.05, x1+.05, y0-.05, y1+.05, high, high+.10, COAT); tint(.74, leg); block(x0-.03, x1+.03, y0-.03, y1+.03, low-.05, low+.07, COAT)
    w = (x1-x0-.12)/2                      # two doors to change the bags on each long side, vents at the ends, a hatch on top
    for f, q in (('-y', y0), ('y', y1)): [cover(f, q, x0+.06+w*i+.03, x0+.06+w*(i+1)-.03, low+.18, high-.40, body, .97) for i in (0, 1)]; louvres(f, q, x0+.16, x1-.16, high-.32, high-.08, body)
    for f, q in (('-x', x0), ('x', x1)): cover(f, q, y0+.12, y1-.12, low+.18, high-.95, body, .97); louvres(f, q, y0+.22, y1-.22, high-.82, high-.20, body)
    cover('z', high+.10, x0+.25, x1-.25, y0+.22, y1-.22, body, .88)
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
