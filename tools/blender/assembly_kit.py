"""What the four grades of Assembly share: plated bodies with seams, studs and hatches, motor housings, rotors, crates, bins and robots.

All four stand on 16 x 10 m with the goods line of the Machine Tools along the back edge, and show one thing: a rotor going into a motor's housing.
Blender's axes: X east, Y north, Z up, metres. Lengths count from the plot's south-west corner.
"""
import argparse, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_tool_kit import *
import machine_tool_kit as shop
from salvage_kit import pane as kit_pane
from roof_kit import air_unit
STAINLESS = 'Advanced_Stainless'
CLEAR = 'Assembly_Pane'                # clearer than the kit's pane, for what stands behind it is the point; a name with Glass in it would be tinted by the game
SHEEN = ((0., .92), (.30, .58), (.43, .36), (.47, .90), (.58, 1.22), (.74, 1.0), (1., .74))   # polished steel mirrors ground, horizon and sky in bands
MARKS = {'Port_parts_in': (-8, 4, .8), 'Port_assembly_out': (8, 4, .8)}
COPPER, CREAM, CHAR = 'c4855c', 'd8cda8', '2f3539'
CX, CY = 7.0, 2.95                     # the middle of the turntable in grades 2 to 4


def finishes():
    """The machine kit's finishes and brushed stainless steel."""
    advanced_materials(); m = bpy.data.materials[ALLOY].copy(); m.name = STAINLESS; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .82; folder = g.ROOT/'assets/materials/advanced'
    for n in m.node_tree.nodes:
        if n.type != 'TEX_IMAGE': continue
        kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); space = n.image.colorspace_settings.name
        n.image = bpy.data.images.load(str(folder/f'advanced_stainless_{kind}.png'), check_existing=True); n.image.name = f'advanced_stainless_{kind}'; n.image.colorspace_settings.name = space
def build(parts, name, top, marks=None):
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    finishes(); kit_pane(CLEAR); glass = bpy.data.materials[CLEAR].node_tree.nodes['Principled BSDF']; glass.inputs['Alpha'].default_value = .13; glass.inputs['Base Color'].default_value = (.20, .34, .36, 1.); export(parts, marks or MARKS, (Path(q.output)/f'{name}.glb').resolve(), Pictures(), HALF, top)


# ------------------------------------------------------------------ plated bodies
def hulk(poly, a, b, axis='Y', hue=BLUEP, v=.95, c=.16, m=None, low=.80, skin=None, hatch=(), seed=1):
    """A welded or moulded body: a convex outline drawn in (x, z), or (y, z) for axis X, carried from a to b with cut-back ends.
    `skin` = (length of a plate, its height, distance between studs, streaks per square metre) covers it in plates that differ a little in tone.
    `hatch` = [(side of the outline, from, to along the axis, from, to along the outline)] in parts of 1: small bolted lids."""
    m = m or COAT; n = len(poly); mu, mz = sum(p[0] for p in poly)/n, sum(p[1] for p in poly)/n; hu, hz = max(abs(p[0]-mu) for p in poly), max(abs(p[1]-mz) for p in poly); c = min(c, (b-a)*.3); e = random.Random(seed)
    small = [(mu+(u-mu)*(1-c/hu), mz+(z-mz)*(1-c/hz)) for u, z in poly]; P = lambda u, w, z: V((u, w, z)) if axis == 'Y' else V((w, u, z)); mid = P(mu, (a+b)/2, mz); z0, z1 = min(p[1] for p in poly), max(p[1] for p in poly); base_ = lin(hue, v)
    shade = lambda p, k=1.: [min(1., x*k*(low+(1-low)*(p.z-z0)/(z1-z0))) for x in base_]
    def put(q, k=1., mat=None):
        k = k if isinstance(k, (list, tuple)) else [k]*len(q)
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q, V((0, 0, 0)))/len(q)-mid) < 0: q, k = q[::-1], k[::-1]
        faces(mat or m, q, [tuple(range(len(q)))], False, [shade(p, w) for p, w in zip(q, k)])
    rings = [(a, small), (a+c, poly), (b-c, poly), (b, small)]
    for i, ((wa, pa), (wb, pb)) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            u, w = pa[j], pa[(j+1) % n]; s, t = pb[(j+1) % n], pb[j]; q = [P(u[0], wa, u[1]), P(w[0], wa, w[1]), P(s[0], wb, s[1]), P(t[0], wb, t[1])]
            if i != 1 or not skin or far(): put(q, 1.16 if i != 1 else 1.); continue
            plates(q, mid, put, skin, e, m == STAINLESS)
            [lid(q, mid, put, h[1:]) for h in hatch if h[0] == j]
    for w, turn in ((a, -1), (b, 1)):
        q = [P(u, w, z) for u, z in small]
        if m == STAINLESS and not far(): [put([P(u, w, z) for u, z in part], [sheen((z-z0)/(z1-z0)) for u, z in part]) for lo, hi in zip(SHEEN, SHEEN[1:]) for part in [slab_of(small, z0+(z1-z0)*lo[0], z0+(z1-z0)*hi[0])] if len(part) > 2]
        else: put(q)
        if skin and near(): [stud(p+(P(mu, w, mz)-p).normalized()*.12, P(0, 1, 0)*turn-P(0, 0, 0), put) for i in range(n) for p in (q[i].lerp(q[(i+1) % n], (k+.5)/max(1, round((q[i]-q[(i+1) % n]).length/(skin[2]*1.4)))) for k in range(max(1, round((q[i]-q[(i+1) % n]).length/(skin[2]*1.4)))))]
def sheen(t):
    return next(u+(w-u)*(t-a)/(b-a) for (a, u), (b, w) in zip(SHEEN, SHEEN[1:]) if t <= b+1e-6)
def slab_of(poly, lo, hi):
    """The part of a convex outline between two heights."""
    for s, h in ((1, lo), (-1, hi)):
        out = []
        for p, q in zip(poly, poly[1:]+poly[:1]):
            a, b = s*(p[1]-h), s*(q[1]-h)
            if a >= 0: out.append(p)
            if (a > 1e-6 and b < -1e-6) or (a < -1e-6 and b > 1e-6): k = a/(a-b); out.append((p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k))
        poly = out
    return poly
def out_of(q, mid):
    n = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); return n if n.dot(sum(q, V((0, 0, 0)))/4-mid) > 0 else -n
def stud(p, n, put, r=.021, k=.42):
    s = n.cross(UP); s = s.normalized() if s.length > .1 else V((1, 0, 0)); t = n.cross(s); put([p+n*.010+(s*u+t*w)*r for u, w in SQUARE], k)
def plates(q, mid, put, skin, e, shiny=False):
    """One side of a body, q going across (0 to 1) and along (0 to 3), in plates with dark joints."""
    long_, tall, gap, streaks = skin; n = out_of(q, mid); at_ = lambda s, t: (q[0].lerp(q[3], s)).lerp(q[1].lerp(q[2], s), t); L, H = (q[3]-q[0]).length, (q[1]-q[0]).length; i_, j_ = max(1, round(L/long_)), max(1, round(H/tall))
    if n.z < -.5: put(q); return
    for i in range(i_):
        for j in range(j_):
            tone = e.uniform(.93, 1.04); steps = SHEEN if shiny else ((0., 1.), (1., 1.))
            if q[1].z < q[0].z: steps = [(1-a, b) for a, b in steps][::-1]
            for (a, u), (b, w) in zip(steps, steps[1:]): put([at_(s, (j+t)/j_) for s, t in ((i/i_, a), (i/i_, b), ((i+1)/i_, b), ((i+1)/i_, a))], [tone*u, tone*w, tone*w, tone*u])
    w = .011 if near() else .02; line = lambda s0, t0, s1, t1, ds, dt: put([at_(s, t)+n*.007 for s, t in ((s0-ds, t0-dt), (s1-ds, t1-dt), (s1+ds, t1+dt), (s0+ds, t0+dt))], .40)
    [line(i/i_, 0, i/i_, 1, w/L, 0) for i in range(1, i_)]; [line(0, j/j_, 1, j/j_, 0, w/H) for j in range(1, j_)]
    if not near(): return
    for i in range(i_):
        for j in range(j_):
            wl, hl = L/i_, H/j_
            if min(wl, hl) < .18: continue
            ins, jns = .065/L, .065/H; k, l = max(1, round(wl/gap)), max(1, round(hl/gap)); s0, s1, t0, t1 = i/i_+ins, (i+1)/i_-ins, j/j_+jns, (j+1)/j_-jns
            spots = [(s0+(s1-s0)*u/k, t) for u in range(k+1) for t in (t0, t1)]+[(s, t0+(t1-t0)*u/l) for u in range(1, l) for s in (s0, s1)]; [stud(at_(s, t), n, put) for s, t in spots]
    if abs(n.z) < .8:  # Rain has drawn dirt down from the joints: dark at the top, fading out below.
        for _ in range(round(L*H*streaks)):
            s = e.uniform(.03, .97); a_, b_ = at_(s, 0), at_(s, 1); a_, b_ = (a_, b_) if a_.z > b_.z else (b_, a_); u = round(e.uniform(0, j_-1))/j_; l = e.uniform(.12, .45)*min(1., 1.9/H); d = (q[3]-q[0]).normalized()*e.uniform(.012, .035); p, r = a_.lerp(b_, u+.01), a_.lerp(b_, min(1., u+l)); put([p-d+n*.0055, p+d+n*.0055, r+d*.6+n*.0055, r-d*.6+n*.0055], [.70, .70, .96, .96])
def lid(q, mid, put, h):
    """A small bolted lid with a dark joint round it."""
    n = out_of(q, mid); at_ = lambda s, t: (q[0].lerp(q[3], s)).lerp(q[1].lerp(q[2], s), t); s0, s1, t0, t1 = h; p = [at_(s, t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]; o = sum(p, V((0, 0, 0)))/4; grow = lambda k, d: [o+(x-o)*(1+k/(x-o).length)+n*d for x in p]
    put(grow(.035, .011), .35); up, lo = grow(0, .032), grow(0, .008); put(up, 1.05)
    if near(): [put([lo[i], lo[(i+1) % 4], up[(i+1) % 4], up[i]], .80) for i in range(4)]; [stud(o+(x-o)*(1-.09/(x-o).length)+n*.026, n, put, .02, .45) for x in p]
def octo(cy, cz, hy, hz, cut=.42): return [(cy+u*hy, cz+v*hz) for u, v in ((-1+cut, -1), (1-cut, -1), (1, -1+cut), (1, 1-cut), (1-cut, 1), (-1+cut, 1), (-1, 1-cut), (-1, -1+cut))]
def louvres(face, at_, *k): shop.louvres(face, at_+(-.012 if face[0] == '-' else .012), *k)
def pan(x0, x1, y0, y1, z0, z1, hue, m=None, c=.05, v=1., skin=None): hulk([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, 'Y', hue, v, c, m, skin=skin)
def girder(a, b, h=.34, w=.26, hue=DARK, v=.95): tint(v, hue); ibeam(COAT, V(a), V(b), h, w, .035)
def bolts_round(r, z, k, size=.07, m=ALLOY, hue='8a9096', v=.5): tint(v, hue); near() and [box(m, (r*math.cos(t), r*math.sin(t), z), (size, size, size*.8), t) for t in (math.tau*i/k for i in range(k))]
def way(x, y0, y1=8.43, hue=DARK, w=1.1): rollers((x, y0, TOP_Z+.02), (x, y1, TOP_Z+.02), w, hue, None, COAT, .22, ALLOY)
def goods_line(hue=DARK): rollers((0, LINE, TOP_Z), (16, LINE, TOP_Z), 1.0, hue, (.3, 2.6, 4.9, 7.2, 9.5, 11.8, 14.0, 15.7), COAT, .22, ALLOY)
def electric(r, L, hue=SEA, stub=.14):
    """The shared motor round the local Z axis, closed at its near end by a shield with a shaft."""
    shop.motor(r, L, hue); tint(.80, hue); rev(COAT, [(-.005, 0), (-.03, r*.34), (.005, r*.42), (.03, r*.92), (.05, r*.97)], 28); far() or bolts_round(r*.80, .015, 8, .035); tint(.9, BRIGHT); rev(ALLOY, [(-stub, 0), (-stub, r*.15), (-.01, r*.15)], 14)
def pressure(x0, x1, y, z, r, hue, rings=5, m=None, v=.96, k=28):
    """A closed steel cylinder along X with bolted flanges."""
    m = m or COAT
    with lying((x0, y, z), 'X'):
        L = x1-x0; tint(v, hue); rev(m, [(0, 0), (0, r*.90), (.06, r), (L-.06, r), (L, r*.90), (L, 0)], 48); at_ = [.13+(L-.26)*q/(rings-1) for q in range(rings)]
        for a in at_: tint(v*.86, hue); far() or [rev(m, [(a+o, r-.01), (a+o, r+.11), (a+o+.065, r+.11), (a+o+.065, r-.01)], 48) for o in (-.07, .005)]; bolts_round(r+.055, a-.10, k, .05); bolts_round(r+.055, a+.10, k, .05)


# ------------------------------------------------------------------ the work: a housing and a rotor
def casing(x, y, z, r, L, hue, style='grid', m=None, bars_=22):
    """The housing of a big motor, its axis along X and both ends open: copper windings show at each end.
    'grid' is a cast frame of rings and bars with dark openings, 'fins' has cooling ribs along most of it, 'slots' is smooth with long slits."""
    m = m or COAT; n = 48
    with lying((x, y, z), 'X'):
        tint(.92, hue); rev(m, [(0, r*.80), (0, r), (.10, r), (.10, r*.94), (L-.10, r*.94), (L-.10, r), (L, r), (L, r*.80), (0, r*.80)], n)
        tint(.42); rev(BLACK, [(.02, r*.56), (.02, r*.80)], n); rev(BLACK, [(L-.02, r*.80), (L-.02, r*.56)], n); tint(.55, '7c7f80'); rev(ALLOY, [(L, r*.565), (0, r*.565)], 40)
        for a, s in ((0, -1), (L, 1)):                 # the windings bulge out of both ends
            tint(.95, COPPER); rev(ALLOY, [(a+s*q, r*w) for q, w in ((-.02, .59), (.05, .60), (.09, .66), (.09, .71), (.05, .77), (-.02, .78))][::-s], n)
            if near(): tint(.55, COPPER); [box(ALLOY, (r*.685*math.cos(t), r*.685*math.sin(t), a+s*.07), (r*.17, .018, .05), t+.35) for t in (math.tau*i/44 for i in range(44))]
            bolts_round(r*.93, a+s*.012, 16, .06)
        if far(): return
        lie = lambda t: (r*.97*math.cos(t), r*.97*math.sin(t))
        if style == 'grid':
            k = max(3, round(L/.52)); tint(.98, hue); [rev(m, [(a, r*.93), (a, r*1.05), (a+.07, r*1.05), (a+.07, r*.93)], n) for a in ((L-.07)*i/k for i in range(k+1))]
            [box(m, (*lie(t), L/2), (r*.13, .055, L*.98), t) for t in (math.tau*(i+.5)/bars_ for i in range(bars_))]; tint(.30, hue)
            near() and [box(BLACK, (r*.945*math.cos(t), r*.945*math.sin(t), (L-.07)*(j+.5)/k+.035), (.02, r*math.tau/bars_*.52, L/k*.52), t) for i in range(bars_) for t in (math.tau*(i+1)/bars_,) for j in range(k) if (i+j) % 3 != 1]
        elif style == 'fins':
            e = L*.62; q = 54 if near() else 22; tint(.90, hue); [box(m, (r*1.0*math.cos(t), r*1.0*math.sin(t), .10+e/2), (r*.13, .035, e-.05), t) for t in (math.tau*(i+.5)/q for i in range(q))]
            tint(.98, hue); rev(m, [(e+.08, r*.93), (e+.08, r*1.05), (L-.30, r*1.05), (L-.30, r*.93)], n); [rev(m, [(a, r*.93), (a, r*1.10), (a+.09, r*1.10), (a+.09, r*.93)], n) for a in (.0, e+.02, L-.36, L-.09)]; bolts_round(r*1.02, L-.225, 20, .06)
        else:
            tint(.98, hue); rev(m, [(.12, r*.93), (.12, r), (L-.12, r), (L-.12, r*.93)], n); [rev(m, [(a, r*.99), (a, r*1.06), (a+.08, r*1.06), (a+.08, r*.99)], n) for a in (.0, L*.5-.04, L-.08)]; tint(.32)
            near() and [box(BLACK, (r*1.001*math.cos(t), r*1.001*math.sin(t), L*q), (.02, .055, L*.30), t) for t in (math.tau*i/bars_ for i in range(bars_)) for q in (.27, .73)]
def rotor(x, y, z, k=1., slots=22):
    """3 m long: a stepped shaft, a core of steel sheets with slots, a copper ring at each end."""
    with lying((x, y, z), 'X'):
        tint(.92, BRIGHT); rev(ALLOY, [(0, 0), (0, .11*k), (.03, .13*k), (.32, .13*k), (.32, .17*k), (.42, .17*k), (.42, .15*k), (.70, .15*k), (.70, .52*k), (.72, .54*k), (2.38, .54*k), (2.40, .52*k), (2.40, .17*k), (2.62, .17*k), (2.62, .14*k), (2.97, .14*k), (3.0, .12*k), (3.0, 0)], 36)
        tint(1., COPPER); far() or [rev(ALLOY, [(a, .53*k), (a, .59*k), (a+.03, .60*k), (a+.12, .60*k), (a+.15, .59*k), (a+.15, .53*k)], 36) for a in (.72, 2.23)]; tint(.38); near() and [box(BLACK, (.542*k*math.cos(t), .542*k*math.sin(t), 1.55), (.02, .045, 1.32), t) for t in (math.tau*i/slots for i in range(slots))]
def table(R=2.0, hue=DARK, clamp='c9772b', saddle=(1.3, .75), foot=1.40, cy=CY):
    """A turntable with slots for clamps, and the cradle that holds the housing."""
    with here(CX, cy):
        tint(.9, hue); rev(COAT, [(T, R+.24), (T+.20, R+.24), (T+.24, R+.20), (T+.24, R+.04)], 60); tint(.7, STEEL); rev(ALLOY, [(T+.24, R+.06), (T+.33, R+.06), (T+.33, 0)], 60); tint(.78, '9aa0a3'); rev(ALLOY, [(T+.33, R), (.60, R), (.65, R-.05), (.65, 0)], 60)
        if not far():
            tint(.38); [box(BLACK, (R*.60*math.cos(t), R*.60*math.sin(t), .652), (R*.66, .06, .010), t) for t in (math.tau*i/12 for i in range(12))]; rev(BLACK, [(.656, R*.90), (.656, R*.905+.012)], 48); near() and [box(BLACK, ((R+.21)*math.cos(t), (R+.21)*math.sin(t), T+.245), (.06, .06, .03), t) for t in (math.tau*i/24 for i in range(24))]
    a, w = saddle; tint(.92, DARK); block(CX-a-.12, CX+a-.15, cy-w-.25, cy+w+.25, .64, .84, COAT); tint(.98, clamp)
    for s in (-1, 1): hulk([(cy+s*(w-.20), .84), (cy+s*(w+.20), .84), (cy+s*(w+.20), foot-.22), (cy+s*(w-.02), foot), (cy+s*(w-.20), foot-.02)], CX-a, CX+a-.25, 'X', clamp, 1., .04); near() and [box(ALLOY, (CX-a+.12+q*(2*a-.5), cy+s*(w+.32), .87), (.12, .10, .10)) for q in (0, .5, 1)]


# ------------------------------------------------------------------ goods and stores
def crate(x, y, z, s=(.95, .85, .62), seed=1):
    """A crate of parts: boards all round, battens at the corners and two steel straps."""
    e = random.Random(seed); X, Y, H = s; tint(.45); block(x+.03, x+X-.03, y+.03, y+Y-.03, z+.02, z+H-.03, WOOD); k = 4 if near() else 2
    if far(): return
    for i in range(k):
        h0, h1 = z+H*i/k+.006, z+H*(i+1)/k-.006
        for q0, q1, r0, r1 in ((x+.02, x+X-.02, y+.008, y+.032), (x+.02, x+X-.02, y+Y-.032, y+Y-.008), (x+.008, x+.032, y+.02, y+Y-.02), (x+X-.032, x+X-.008, y+.02, y+Y-.02)): tint(e.uniform(.95, 1.35)); block(q0, q1, r0, r1, h0, h1, WOOD)
        tint(e.uniform(1.05, 1.4)); block(x, x+X, y+Y*i/k+.006, y+Y*(i+1)/k-.006, z+H-.03, z+H, WOOD)
    tint(1.05); [block(x+a*(X-.09)-.006, x+a*(X-.09)+.096, y+b*(Y-.02)-.004, y+b*(Y-.02)+.024, z, z+H-.03, WOOD) for a in (0, 1) for b in (0, 1)]
    tint(.42); [(block(q, q+.045, y-.008, y+Y+.008, z+H, z+H+.007, IRON), block(q, q+.045, y-.010, y-.002, z, z+H, IRON), block(q, q+.045, y+Y+.002, y+Y+.010, z, z+H, IRON)) for q in (x+X*.27, x+X*.68)]
def bin_(x, y, z, w, d, h, hue, seed=1, m=PAINT, fill=('6d7276', '8d9296', '9a6a45')):
    """An open plastic or steel box of small parts."""
    e = random.Random(seed); tint(.82, hue)
    if far(): block(x, x+w, y, y+d, z, z+h, m); return
    [block(*q, z, z+h, m) for q in ((x, x+w, y, y+.02), (x, x+w, y+d-.02, y+d), (x, x+.02, y, y+d), (x+w-.02, x+w, y, y+d))]; tint(1.05, hue); block(x-.012, x+w+.012, y-.022, y+.004, z+h-.05, z+h+.004, m); c = e.choice(fill); tint(.62, c); block(x+.02, x+w-.02, y+.02, y+d-.02, z+.02, z+h*.62, ALLOY)
    for _ in range(9 if near() else 0): tint(e.uniform(.55, 1.05), c); a, b = e.uniform(x+.07, x+w-.07), e.uniform(y+.07, y+d-.07); box(ALLOY, (a, b, z+h*.64+e.uniform(0, .05)), (e.uniform(.05, .13), .045, .045), e.uniform(0, 3))
def rack(x0, x1, y0, y1, levels, n, hue, bins, m=PAINT, seed=3, top=None):
    """Shelves of bins. `levels` are the heights of the shelves; `n` bins stand on each."""
    e = random.Random(seed); hi = top or levels[-1]+.45; tint(.64, hue); [bar(m, (a, b, T), (a, b, hi), .06) for a in (x0, (x0+x1)/2, x1) for b in (y0, y1)]
    for h in levels:
        tint(.60, hue); block(x0-.02, x1+.02, y0, y1, h-.045, h, m); w = (x1-x0-.10)/n
        for i in range(n): bin_(x0+.05+w*i+.02, y0+.02, h, w-.04, y1-y0-.10, .27, bins[(i+round(h*7)) % len(bins)], e.randint(1, 999), m)
def small_motor(x, y, z, r, L, hue, pallet=True, m=None):
    """A finished motor along X on its feet, on a wooden pallet whose foot is at z."""
    if pallet: tint(.85); [block(x-.12+(L+.24)*i/4, x-.12+(L+.24)*(i+.82)/4, y-r-.08, y+r+.08, z+.07, z+.11, WOOD) for i in range(4)] if not far() else block(x-.12, x+L+.12, y-r-.08, y+r+.08, z, z+.11, WOOD); far() or [block(x-.12, x+L+.12, y+s*r-.04, y+s*r+.04, z, z+.07, WOOD) for s in (-1, 1)]; z += .11
    tint(.62, hue); far() or [block(x+a*L-.05, x+a*L+.05, y-r*.95, y+r*.95, z, z+.06, m or PAINT) for a in (.25, .72)]
    with lying((x, y, z+r+.05), 'X'): electric(r, L, hue)


# ------------------------------------------------------------------ grade 4
def robot(base, s, e, w, t, hue=ORANGE, up=1, k=1.):
    """A six-axis arm: turning base, shoulder, elbow, wrist, tool flange."""
    b, s, e, w, t = (V(q) for q in (base, s, e, w, t)); n = (e-s).cross(w-e); n = n.normalized() if n.length > .01 else V((0, 1, 0))
    def knuckle(p, r, h, c=DARK):
        with spot(p, n): tint(1., c); rev(COAT, [(-h, 0), (-h, r*.80), (-h+.05, r*.92), (-h+.05, r), (h-.05, r), (h-.05, r*.92), (h, r*.80), (h, 0)], 28); tint(.8, STEEL); far() or [rev(ALLOY, q, 20) for q in ([(h, r*.5), (h+.02, r*.5), (h+.02, 0)], [(-h-.02, 0), (-h-.02, r*.5), (-h, r*.5)])]; near() and [bolts_round(r*.66, d, 8, .035) for d in (-h-.006, h+.006)]
    with spot(b, V((0, 0, up))): tint(.95, DARK); rev(COAT, [(0, 0), (0, .58*k), (.10, .58*k), (.10, .50*k), (.20, .50*k), (.20, 0)], 36); bolts_round(.54*k, .11, 12, .05); tint(1., hue); rev(COAT, [(.20, .46*k), (abs(s.z-b.z)-.12, .38*k), (abs(s.z-b.z)+.05, .30*k), (abs(s.z-b.z)+.05, 0)], 32)
    off = n*.30*k; tint(1., hue); bar(COAT, s+off, e+off, .28*k, .44*k); bar(COAT, e-off*.1, e.lerp(w, .62), .36*k, .38*k); tint(.95, hue); bar(COAT, e.lerp(w, .60), w, .25*k, .27*k)
    if not far(): tint(.9, DARK); bar(COAT, e.lerp(w, .56), e.lerp(w, .62), .42*k, .44*k); q = (e-s); tint(.45, hue); bar(COAT, s+off*1.02+q*.24, s+off*1.02+q*.76, .285*k, .16*k)
    knuckle(s, .40*k, .46*k); knuckle(e, .32*k, .46*k); knuckle(w, .20*k, .22*k); tint(.9, STEEL); bar(ALLOY, w, t, .17*k, .17*k)
    near() and [hose([s+n*(.55+o)*k, (s+e)/2+n*(.62+o)*k+UP*.25*up, e+n*(.55+o)*k+UP*.30*up, e.lerp(w, .6)+UP*(.32+o)], .04, .12) for o in (0, .10)]
def solar(x0, x1, y0, y1, z, k):
    """Solar panels in dark frames: blue cells with a pale grid."""
    w = (x1-x0)/k
    for i in range(k):
        a = x0+w*i+.04; b = x0+w*(i+1)-.04; tint(1., DARK); block(a, b, y0, y1, z, z+.075, COAT); tint(1., '24406a'); block(a+.05, b-.05, y0+.05, y1-.05, z+.07, z+.082, COAT); tint(.95, 'b9c4cc'); r = max(2, round((y1-y0)/.62)); c = max(2, round((b-a)/.62))
        far() or [block(a+.05, b-.05, y-.009, y+.009, z+.08, z+.088, COAT) for y in (y0+(y1-y0)*q/r for q in range(1, r))]; far() or [block(x-.009, x+.009, y0+.05, y1-.05, z+.08, z+.088, COAT) for x in (a+(b-a)*q/c for q in range(1, c))]
def spool(x, y, z, r, L):
    """Copper wire on a steel spool, its axis along X."""
    with lying((x, y, z), 'X'):
        tint(.92, STEEL); rev(ALLOY, [(-.30, 0), (-.30, .12), (L+.30, .12), (L+.30, 0)], 18); [rev(ALLOY, [(a, .1), (a, r*1.18), (a+.05, r*1.18), (a+.05, .1)], 40) for a in (-.05, L)]; tint(1.2, 'dc9a68'); k = 15 if near() else 5; w = L/k
        rev(ALLOY, [(0, r)] + ([] if far() else [p for i in range(k) for p in ((w*(i+.1), r), (w*(i+.5), r*1.04), (w*(i+.9), r))]) + [(L, r)], 38)
def pane(q): tint(1.); faces(CLEAR, [V(p) for p in q], [(0, 1, 2, 3)])
def screen(x0, x1, y, k, h=1.42, hue=DARK):
    """A low glass guard."""
    tint(.9, hue); [block(q, q+.07, y-.035, y+.035, T, h, COAT) for q in (x0+(x1-x0-.07)*i/k for i in range(k+1))]; block(x0, x1, y-.04, y+.04, h-.02, h+.05, COAT); far() or block(x0, x1, y-.02, y+.02, .24, .29, COAT); pane([(x0+.07, y, .29), (x1-.07, y, .29), (x1-.07, y, h-.02), (x0+.07, y, h-.02)])


# ------------------------------------------------------------------ mouths and gears
def curtain(face, at_, u0, u1, z0, z1, hue=CHAR, k=9):
    """A dark mouth with rubber strips and a frame round it, on a wall that looks along `face`."""
    s=-1 if face[0]=='-' else 1; X=face[-1]=='x'
    def lay(d0,d1,a,b,c,d,m): lo,hi=sorted((at_+s*d0,at_+s*d1)); box(m,((lo+hi)/2,(a+b)/2,(c+d)/2),(hi-lo,b-a,d-c)) if X else box(m,((a+b)/2,(lo+hi)/2,(c+d)/2),(b-a,hi-lo,d-c))
    tint(.10); lay(0,.012,u0,u1,z0,z1,BLACK); w=(u1-u0)/k
    for i in range(k if not far() else 0): tint(.34 if i%2 else .26); lay(.012,.03,u0+w*i+.012,u0+w*(i+1)-.012,z0+.03,z1,BLACK)
    tint(.95,hue); [lay(-.02,.11,a,b,z0,z1+.12,COAT) for a,b in ((u0-.12,u0),(u1,u1+.12))]; lay(-.02,.11,u0,u1,z1,z1+.12,COAT)
def mesh(wheels):
    """Spur wheels whose axes look south, each in mesh with the one before it: (x, z, radius, teeth). Gives the angle each must stand at; the teeth are of one size."""
    inv = AXIS['-Y'].to_3x3().inverted(); ang = lambda a, b: math.atan2(*reversed((inv @ V((b[0]-a[0], 0, b[1]-a[1])))[:2])); turns = [0.]
    for o, w in zip(wheels, wheels[1:]):
        assert abs(math.hypot(w[0]-o[0], w[1]-o[1])-.955*(w[2]+o[2])) < .03; f = ((ang(o, w)-turns[-1])*o[3]/math.tau) % 1.; turns.append(ang(w, o)+(f+.5)*math.tau/w[3])
    return turns
def beside(o, r, deg):
    """Where a wheel of radius r meshes with the wheel o, in the direction `deg`."""
    d = .955*(o[2]+r); return o[0]+d*math.cos(math.radians(deg)), o[1]+d*math.sin(math.radians(deg))
def spur(r, k, w, turn, y=0., hue=BRIGHT):
    """One wheel drawn on its own axis, which looks south; y is its back."""
    with placed(Matrix.Translation(V((0, y, 0))) @ AXIS['-Y'] @ Matrix.Rotation(turn, 4, 'Z')): gearwheel(r, w, 0., ALLOY, k, hue); tint(.6, STEEL); q = .10*min(1., r/.4); rev(ALLOY, [(w, q), (w*1.45, q), (w*1.45, 0)], 16)
