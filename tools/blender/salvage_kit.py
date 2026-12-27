"""Parts for machines rebuilt from 1960s-1990s salvage: I-beams, scaffolding, corrugated sheet, lorry wheels, drums, gas
cylinders, chains and painted shells. salvage_steelworks_builder.py holds the machines and the command that runs them.

Drawing happens inside `placed(matrix)`; colours are vertex colours over the pictures of salvage_textures.py.
"""
import json, math, os, random, sys
from contextlib import contextmanager
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import process_chamber_drum_builder as drum
g = drum.g
PAINT, ZINC, RUST, BLACK, HIDE = 'Salvage_Paint', 'Salvage_Zinc', 'Salvage_Rust', 'Salvage_Black', 'Salvage_Leather'
BRICKS, FINE = 'Salvage_Brick', .17   # turns of its picture per metre: bricks 37 cm long, a little large so that they read
CON, BRICK, IRON, WOOD = 'Power_FineConcrete', 'Furnace_Brick', 'Power_ForgedIron', 'Power_Timber'
UP = V((0, 0, 1)); SQUARE = g.SQUARE
SHIFT = [0., 0.] # moves the picture on each painted plate, so that no two carry the same chips
GRAIN = [1.]     # above 1, paint chips and stains come out smaller
COARSE = {}      # for one finish only: below 1, its picture is drawn larger
PLOT = [(3., 3.)]; TOP = [12.]; BASE = [1.]   # half the plot; the size of the node being drawn
TINT = [1., 1., 1.]; PLACE = [Matrix.Identity(4)]; rnd = random.Random(7)
near = lambda: g.LOD == 'near'
far = lambda: g.LOD == 'far'


def turned(x, y, z): return Matrix((x, y, z)).transposed().to_4x4()
AXIS = {'X': turned((0, 1, 0), (0, 0, 1), (1, 0, 0)), '-X': turned((0, 1, 0), (0, 0, -1), (-1, 0, 0)), 'Y': turned((0, 0, 1), (1, 0, 0), (0, 1, 0)), '-Y': turned((1, 0, 0), (0, 0, 1), (0, -1, 0)), 'Z': Matrix.Identity(4)}
def toward(d): z = V(d).normalized(); x = (UP.cross(z) if abs(z.z) < .95 else V((1, 0, 0)).cross(z)).normalized(); return turned(x, z.cross(x), z)


def lin(h, v=1.): return [min(1., (int(h[i:i+2], 16)/255)**2.2*v) for i in (0, 2, 4)]
YELLOW, IVORY, RED, BLUE, GREEN, CRANE = 'b5863a', 'cfc8b6', '864840', '62747f', '737f6a', 'b58230'
STAIN = lin('5a3a28')
def tint(v=1., hue=None): TINT[:] = lin(hue, v) if hue else [v, v, v]
def blend(a, b, t): return [x+(y-x)*t for x, y in zip(a, b)]


@contextmanager
def placed(m):
    PLACE.append(PLACE[-1] @ m)
    yield
    PLACE.pop()
def now(): return abs(PLACE[-1].determinant())**(1/3)*BASE[0]   # how much larger than drawn this comes out
def true(p, z=0.): return placed(Matrix.Translation(V((p[0], p[1], z))) @ Matrix.Scale(1/now(), 4))   # people-sized things on an enlarged machine
def spot(p, axis='Z'): return placed(Matrix.Translation(V(p)) @ (AXIS[axis] if isinstance(axis, str) else toward(axis)))


def faces(m, pts, fs, smooth=False, cols=None, uvs=None):
    dark = .40 if m == IRON else 1.; m = ZINC if m == IRON else m   # Bare machine iron is the same steel, dark with oil.
    b = g.bm(m); b.loops.layers.float_color.get('Weathering') or b.loops.layers.float_color.new('Weathering')
    paint, uv = b.loops.layers.float_color['Weathering'], b.loops.layers.uv.active; at = PLACE[-1]; fine = (FINE if m == BRICKS else .4)*COARSE.get(m, 1.); pts = [V(p) for p in pts]; put = [at @ p for p in pts]; big = now()*GRAIN[0]; vs = [b.verts.new(p) for p in put]
    for f in fs:
        try: q = b.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.smooth = smooth; n = (pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[0]]); n = [abs(x) for x in n]; k = n.index(max(n)); a = [i for i in range(3) if i != k]
        for l, i in zip(q.loops, f):
            l[uv].uv = V(uvs[i])*COARSE.get(m, 1.)*big if uvs else V((pts[i][a[0]]*fine, pts[i][a[1]]*fine))*big; s = min(1, .74+.26*max(0, put[i].z)/1.1); c = cols[i] if cols else TINT; l[paint] = (*[min(1., x*s*dark) for x in c], 1)
g.faces = faces
box, tube, disc = g.box, g.tube, g.disc


def bar(m, a, b, w, h=None):
    """A beam that is drawn at every distance."""
    h = h or w; a, b = V(a), V(b); x, y, z = g.frame(a, b); g.hexa(m, [e+x*u*w/2+z*v*h/2 for e in (a, b) for u, v in SQUARE])
def small(m, a, b, w, h=None):
    if near(): bar(m, a, b, w, h)
def ibeam(m, a, b, h=.2, w=.13, t=.022):
    if far(): return bar(m, a, b, w, h)
    a, b = V(a), V(b); x, y, z = g.frame(a, b)
    for s in (-1, 1): bar(m, a+z*s*(h-t)/2, b+z*s*(h-t)/2, w, t)
    bar(m, a, b, t, h-2*t)
def lattice(a, b, w, h=None, pitch=.55, m=PAINT, hue=CRANE, end=1., v=.82):
    """Four corner bars laced on every side, as in a crane's jib. `w` lies across, `h` upright; `end` shrinks the far end."""
    h = h or w; a, b = V(a), V(b); x, y, z = g.frame(a, b); n = max(2, round((b-a).length/(pitch if near() else pitch*2 if not far() else 9)/2)*2)
    at = lambda i, u, k: a.lerp(b, i/n)+(x*u*w/2+z*k*h/2)*(1+(end-1)*i/n); t = .085
    for u, k in SQUARE: tint(rnd.uniform(v-.12, v+.03), hue); bar(m, at(0, u, k), at(n, u, k), t)
    if far(): return
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for j in range(4):
        p, q = ring[j], ring[(j+1) % 4]
        for i in range(n): c, d = (p, q) if (i+j) % 2 else (q, p); tint(rnd.uniform(v-.15, v), hue); bar(m, at(i, *c), at(i+1, *d), .05, .035)
        for i in (0, n): tint(v-.1, hue); bar(m, at(i, *p), at(i, *q), .09, .05)
        if near(): tint(.5); [box(IRON, at(i, *p)+(x*p[0]+z*p[1])*.045, (.04, .04, .04)) for i in range(0, n+1, 2)]
def pole(a, b, r=.032, m=ZINC, clamps=False):
    """Scaffolding tube, with a clamp near each end when asked."""
    if near(): tube(m, [a, b], r, 8)
    else: bar(m, a, b, r*1.9)
    if clamps and near():
        a, b = V(a), V(b); keep = TINT[:]; tint(.5); d = (b-a).normalized()*.045
        for t in (.06, .94): p = a+(b-a)*t; bar(IRON, p-d, p+d, r*3.1)
        TINT[:] = keep
def rev(m, rings, n=32, cols=None, turn=0., span=math.tau):
    """A surface turned round the local Z axis; each ring is (z, r) and may have its colour in `cols`.
    It faces outward where z rises, up where r shrinks. Stains run down upright shells and round lying ones."""
    n = max(3 if span < 6 else 6, round(n*g.DETAIL[g.LOD][1])); c = [cols[i] if cols else TINT[:] for i in range(len(rings))]; lying = abs(PLACE[-1].col[2].z) < .7; A = [turn+span*i/n for i in range(n+1)]
    for (z0, r0), (z1, r1), c0, c1 in zip(rings, rings[1:], c, c[1:]):
        big = max(r0, r1); L = math.hypot(z1-z0, r1-r0); side = abs(z1-z0) > .3*L; v0, v1 = (z0, z1) if side else (r0, r1)
        uv = [(t*big*.4+SHIFT[0], v*.4+SHIFT[1]) for v in (v0, v1) for t in A]; uv = [(v, u) for u, v in uv] if lying else uv
        faces(m, [(r*math.cos(t), r*math.sin(t), z) for z, r in ((z0, r0), (z1, r1)) for t in A], [(i, i+1, n+2+i, n+1+i) for i in range(n)], True, [c0]*(n+1)+[c1]*(n+1), uv)
def shell(rings, hue, n=32, v=1., m=PAINT, stain=.55, turn=0.):
    """Painted plate between two rings, stained along both seams; on big shells each plate has a shade of its own."""
    (z0, r0), (z1, r1) = rings; plates = 1 if far() or n <= 20 else 4; ts = [0, 1] if far() else [0, .12, .88, 1]
    for p in range(plates):
        base = lin(hue, v*rnd.uniform(.86, 1.04)); cols = [blend(base, STAIN, .14 if far() else stain if t in (0, 1) else 0) for t in ts]
        SHIFT[:] = [rnd.random(), rnd.random()]; rev(m, [(z0+(z1-z0)*t, r0+(r1-r0)*t) for t in ts], n/plates, cols, turn+math.tau*p/plates, math.tau/plates); SHIFT[:] = [0., 0.]
def hoop(z, r, w=.07, out=.035, m=RUST, n=32): rev(m, [(z-w/2, r-.03), (z-w/2, r+out), (z+w/2, r+out), (z+w/2, r-.03)], n)
def bolts(z, r, k, s=.035, m=IRON, turn=0.):
    if near(): [box(m, (r*math.cos(t), r*math.sin(t), z), (s, s, s*.8), t) for t in (turn+math.tau*i/k for i in range(k))]
def flange(r, w=.05, m=RUST, k=8): rev(m, [(0, 0), (0, r), (w, r), (w, 0)], 20); bolts(w, r*.82, k, .03)
def pipe_end(r, length, m=ZINC, big=None):
    """An open pipe from z = 0 up to z = length, with a flange exactly at the end and a dark bore."""
    big = big or r*1.7; flat = length-.05; rev(m, [(0, r), (length, r)], 16); keep = TINT[:]; tint(.8); rev(RUST, [(flat, r), (flat, big), (length, big), (length, r*.84)], 20)
    deep = max(.02, length-.45); tint(.35); rev(BLACK, [(length, r*.84), (deep, r*.84), (deep, 0)], 16); tint(.6); bolts(flat-.012, big*.82, 8, .03); TINT[:] = keep


def rusting(seed, much=1.):
    """Where a sheet has rusted: spots at the laps and bolts, each running down the sheet, and its lower edge. Asks for (across, down), both 0..1."""
    r = random.Random(seed); spots = [(r.random(), r.choice((0., 0., r.random()*.6, .5)), r.uniform(.05, .16), r.uniform(.12, .5), r.uniform(.45, 1.)) for _ in range(round(5*much))]
    return lambda u, t: min(1., sum(k*math.exp(-((u-a)/w)**2)*(math.exp(-(t-b)/L) if t >= b else math.exp(-((b-t)/.05)**2)) for a, b, w, L, k in spots)+.55*much*max(0, t-.86)/.14)
def corrugated(p, along, across, m=ZINC, pitch=.15, deep=.024, shift=(0., 0.), rust=None, hue='7a4a30'):
    """One sheet with its ribs running along `along`; seen from both sides. `shift` moves its picture, `rust` is where it has rusted."""
    p, along, across = V(p), V(along), V(across); W = across.length; n = along.cross(across).normalized(); n = -n if n.z < -1e-6 else n
    steps, wave = (1, [0.]) if far() else (max(2, round(W/pitch))*4, [0, 1, 0, -1]) if near() else (max(2, round(W/pitch/2))*2, [1, -1])
    height = [deep*wave[i % len(wave)] for i in range(steps+1)]; L = along.length; dark = [[x*(.72 if h < 0 else 1.) for x in TINT] for h in height]
    rows = [k/8 for k in range(9)] if rust and near() else [0, .5, 1] if rust and not far() else [0, 1]; brown = lin(hue)
    for side in (1, -1):
        pts = [p+along*t+across*(i/steps)+n*(height[i]+side*.004) for t in rows for i in range(steps+1)]; k = steps+1; f = [(a*k+i, a*k+i+1, (a+1)*k+i+1, (a+1)*k+i) for a in range(len(rows)-1) for i in range(steps)]; q = (pts[1]-pts[0]).cross(pts[k]-pts[0]).dot(n)*side
        cols = [blend(dark[i], [x*(.75 if height[i] < 0 else 1.) for x in brown], .92*rust(i/steps, t if along.z <= 0 else 1-t)) if rust else dark[i] for t in rows for i in range(k)]
        faces(m, pts, f if q > 0 else [tuple(reversed(x)) for x in f], True, cols, [(i/steps*W*.4+shift[0], (1-t)*L*.4+shift[1]) for t in rows for i in range(k)])
def cladding(p, along, across, wide=.78, rusty=.35, v=1., seed=1):
    """A row of overlapping sheets, no two alike; a long run is laid from two lengths, the upper over the lower."""
    r = random.Random(seed); p, along, across = V(p), V(along), V(across); k = max(1, round(across.length/wide)); n = along.cross(across).normalized(); n = -n if n.z < 0 else n; falls = along.z < -1e-6
    for i in range(k):
        cut = r.choice((.47, .53, .58)) if along.length > 2.4 and not far() else 1.; s = r.uniform(-.05, 0)/along.length
        for a, b in ((0., cut), (cut, 1.)) if cut < 1 else ((0., 1.),):
            upper = (a == 0) == falls; lap = .10/along.length if cut < 1 and upper else 0.; a_, b_ = (a, min(1, b+lap)) if falls else (max(0, a-lap), b); b_ += s if b_ == 1 else 0
            old = r.random() < rusty; tone = v*r.uniform(.62, 1.04) if old else v*r.uniform(.70, .98); TINT[:] = [tone, tone*r.uniform(.90, 1.), tone*r.uniform(.82, 1.)] if old else [tone]*3
            corrugated(p+along*a_+across*(i/k)+n*(.012*(i % 2)+(.012 if cut < 1 and upper else 0)), along*(b_-a_), across*(1.06 if i < k-1 else 1)/k, RUST if old else ZINC, shift=(r.random()*3, r.random()*3), rust=None if old else rusting(r.random(), r.choice((.4, .7, 1.2))))


def wheel(R, w, rim=IVORY, lug=False):
    """A road wheel with its tyre, lying round the local Z axis, centre at the origin."""
    h = w/2; q = R*.60; tint(.62); rev(BLACK, [(-h*.8, q), (-h, R*.80), (-h*.82, R*.96), (-h*.4, R), (h*.4, R), (h*.82, R*.96), (h, R*.80), (h*.8, q)], 30)
    k = 18 if lug else 26
    for i in range(k if near() else 0):
        for s in (-1, 1):
            t = math.tau*(i+.25*s)/k; a = V((R*math.cos(t), R*math.sin(t), s*h*.12)); t += .16 if lug else .02; b = V((R*.985*math.cos(t), R*.985*math.sin(t), s*h*.86)); bar(BLACK, a, b, R*(.10 if lug else .07), R*(.09 if lug else .035))
    shade = lin(rim, .9)
    for s in (-1, 1):
        rings = [(s*h*.8, q), (s*h*.72, q*.93), (s*h*.30, q*.80), (s*h*.34, q*.34), (s*h*.62, q*.30), (s*h*.62, 0)]; cols = [blend(shade, STAIN, x) for x in (.6, .3, .45, .1, .4, .5)]
        rev(PAINT, rings if s > 0 else rings[::-1], 24, cols if s > 0 else cols[::-1]); tint(.5); near() and [box(IRON, (q*.50*math.cos(t), q*.50*math.sin(t), s*h*.36), (.035, .035, .05), t) for t in (math.tau*i/8 for i in range(8))]
def sprocket(r, w=.05, m=IRON):
    rev(m, [(-w/2, 0), (-w/2, r), (w/2, r), (w/2, 0)], 20)
    if near(): [box(m, (r*1.05*math.cos(t), r*1.05*math.sin(t), 0), (r*.16, r*.14, w*.7), t) for t in (math.tau*i/16 for i in range(16))]
def chain(a, b, r0, r1, axis):
    """Both runs of a chain between two sprockets whose shafts lie along `axis`."""
    a, b = V(a), V(b); s = V(axis).cross((b-a).normalized()).normalized(); tint(.6)
    for k in (-1, 1):
        p, q = a+s*k*r0, b+s*k*r1; c = max(2, round((q-p).length/.075)) if near() else 1
        if c == 1: bar(IRON, p, q, .05, .03); continue
        for i in range(c): bar(IRON, p+(q-p)*((i+.08)/c), p+(q-p)*((i+.92)/c), .05 if i % 2 else .028, .028 if i % 2 else .045)


def barrel(x, y, hue, z, lid=True, h=.88, r=.285):
    with true((x, y), z):
        for z0, z1 in ((.02, .30), (.30, .58), (.58, h)) if not far() else ((.02, h),): shell([(z0, r), (z1, r)], hue, 20, .9, stain=.4)
        tint(.8); [hoop(k, r-.006, .035, .022, RUST, 20) for k in ((.02, .30, .58, h) if not far() else ())]
        if lid: tint(.75, hue); faces(PAINT, [((r-.01)*math.cos(math.tau*i/20), (r-.01)*math.sin(math.tau*i/20), h-.03) for i in range(20)], [tuple(range(20))]); tint(.5); near() and box(IRON, (r*.6, 0, h-.01), (.07, .07, .04))
        else: tint(.5); rev(BLACK, [(h, r-.02), (h-.12, r-.02), (h-.08, 0)], 20)
def cylinder(x, y, hue, z, h=1.42, r=.125):
    """An upright gas cylinder with its valve."""
    with true((x, y), z):
        shell([(0, r), (h*.86, r)], hue, 14, .9, stain=.35); c = lin(hue, .9)
        rev(PAINT, [(h*.86, r), (h*.94, r*.80), (h, r*.34)], 14, [c, c, blend(c, STAIN, .3)]); tint(.72); rev(RUST, [(h, .045), (h+.07, .045), (h+.07, 0)], 8)
        if near(): tube(ZINC, [(-.05, 0, h+.11), (.05, 0, h+.11)], .022, 8); tube(ZINC, [(0, 0, h+.05), (0, 0, h+.16)], .02, 6)
def gauge(p, axis, r=.07):
    if far(): return
    with spot(p, axis): tint(.6); rev(IRON, [(-.03, 0), (-.03, r), (.03, r), (.03, r*.84)], 16); tint(1., 'f0ead8'); rev(PAINT, [(.02, r*.84), (.02, 0)], 16); tint(.5); near() and box(BLACK, (r*.25, 0, .024), (r*.7, .008, .006), .6)
def handwheel(r, spokes=4, m=RUST, t=.022):
    g.torus(m, (0, 0), 0, r, t, 28, 8); [bar(m, (0, 0, 0), (r*math.cos(a), r*math.sin(a), 0), t*1.5) for a in (math.tau*i/spokes for i in range(spokes))]; rev(m, [(-.04, 0), (-.04, r*.18), (.04, r*.18), (.04, 0)], 12)
def rungs(a, b, z0, z1, m=ZINC, step=.29):
    k = 1/now(); a, b = V(a), V(b); b = a+(b-a)*k; [pole(p+UP*z0, p+UP*z1, .026*k, m) for p in (a, b)]; step *= k if near() else 2*k
    for i in range(0 if far() else int((z1-z0)/step)): z = z0+step*(i+.6); bar(m, a+UP*z, b+UP*z, .026*k)
def rail(pts, h=.95):
    k = 1/now(); h *= k; pts = [V(p) for p in pts]; tint(.8); [pole(p, p+UP*h, .024*k) for p in pts]
    for a, b in zip(pts, pts[1:]): pole(a+UP*h, b+UP*h, .026*k); far() or pole(a+UP*h*.52, b+UP*h*.52, .02*k)
def planks(x0, x1, y0, y1, z, along='x', wide=.21, t=.045, m=WOOD, seed=3, v=1.):
    r = random.Random(seed)
    if far(): tint(.75*v); return box(m, ((x0+x1)/2, (y0+y1)/2, z), (x1-x0, y1-y0, t))
    lo, hi = (y0, y1) if along == 'x' else (x0, x1); k = max(1, round((hi-lo)/wide)); w = (hi-lo)/k
    for i in range(k):
        c = lo+(i+.5)*w; e = r.uniform(0, .05); tint(r.uniform(.6, .95)*v); box(m, ((x0+x1)/2, c, z) if along == 'x' else (c, (y0+y1)/2, z), (x1-x0-e, w-.012, t) if along == 'x' else (w-.012, y1-y0-e, t))
def stone(p, s, r, m=BLACK, v=1.):
    c = r.uniform(.16, .46)*v; tint(c); turn = Matrix.Rotation(r.uniform(0, 6), 3, 'Z') @ Matrix.Rotation(r.uniform(-.7, .7), 3, 'X') @ Matrix.Rotation(r.uniform(-.7, .7), 3, 'Y'); w = [s*r.uniform(.55, .95) for _ in 'xyz']
    q = [p+turn @ V([a*k*r.uniform(.55, 1.05) for a, k in zip((x, y, z), w)]) for z in (-1, 1) for x, y in SQUARE]; faces(m, q, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def heap(x0, x1, y0, y1, top, lumps=60, size=.075, seed=5):
    """Loose coal filling a box up to top(x, y), with lumps on it."""
    r = random.Random(seed); grain = .30 if near() else .46 if not far() else 1.3; least = 10 if near() else 6 if not far() else 3; rough = .035 if max(x1-x0, y1-y0)*now() < 2 else .06; pts, cols = [], []
    n, m = max(least, round((x1-x0)*now()/grain)), max(least, round((y1-y0)*now()/grain))
    for j in range(m+1):
        for i in range(n+1): x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*j/m; pts.append((x, y, top(x, y)+(0 if far() else r.uniform(-rough, rough)))); c = r.uniform(.05, .22); cols.append([c, c, c*1.03])
    faces(BLACK, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
    for i in range(lumps if near() else lumps//2 if not far() else 0): x, y = r.uniform(x0+.05, x1-.05), r.uniform(y0+.05, y1-.05); stone(V((x, y, top(x, y)+.015)), size*r.uniform(.6, 1.3), r)


def slab(top, dirt, seed=2):
    """The plot: old concrete poured in bays of about 3 m, `dirt(x, y)` darkening it where the work is dirty."""
    r = random.Random(seed); tint(.62); ex, ey = (h-.005 for h in PLOT[0]); g.hexa(CON, [(x*ex, y*ey, z) for z in (0, top) for x, y in SQUARE]); step = .25 if near() else .5 if not far() else 1.
    n, m = round(2*ex/step), round(2*ey/step); bx, by = max(2, round(ex*2/3)), max(2, round(ey*2/3)); pts, cols = [], []; cell = [[r.uniform(.70, .90) for _ in range(bx)] for _ in range(by)]
    for j in range(m+1):
        for i in range(n+1): x, y = -ex+2*ex*i/n, -ey+2*ey*j/m; pts.append((x, y, top+.002)); c = cell[min(by-1, j*by//m)][min(bx-1, i*bx//n)]*r.uniform(.93, 1.05)*(1-.75*max(0, min(1, dirt(x, y)))); cols.append([c, c*.985, c*.955])
    faces(CON, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], False, cols)
    if near(): # The joints between pours, and cracks.
        tint(.30); [bar(CON, (-ex, -ey+2*ey*k/by, top), (ex, -ey+2*ey*k/by, top), .022, .008) for k in range(1, by)]; [bar(CON, (-ex+2*ex*k/bx, -ey, top), (-ex+2*ex*k/bx, ey, top), .022, .008) for k in range(1, bx)]
        for _ in range(round(ex*ey*.6)):
            p = V((r.uniform(-ex+.3, ex-.3), r.uniform(-ey+.3, ey-.3), top)); a = r.uniform(0, 6)
            for _ in range(5): a += r.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*r.uniform(.14, .32); q = V((max(-ex+.05, min(ex-.05, q.x)), max(-ey+.05, min(ey-.05, q.y)), top)); (q-p).length > .02 and bar(CON, p, q, .012, .008); p = q
def pier(x, y, z0, z1, w=.42, d=.42, brick=0., v=.8):
    """A concrete footing, with courses of brick on top when asked."""
    mid = z1-brick; tint(v); box(CON, (x, y, (z0+mid)/2), (w, d, mid-z0))
    if brick: tint(.85); box(BRICK, (x, y, (mid+z1)/2), (w*.86, d*.86, brick))
def near_to(p, reach): return lambda x, y: max(0, 1-math.hypot(x-p[0], y-p[1])/reach)


# ------------------------------------------------------------------ from drawings to a file
def materials(folder):
    """The salvage finishes, copied from the steelworks' iron so the exporter treats their pictures the same way."""
    for name, stem, metal in ((PAINT, 'paint', .05), (ZINC, 'zinc', .4), (RUST, 'rust', .1), (HIDE, 'leather', 0.), (BRICKS, 'brick', 0.)):
        m = bpy.data.materials['Furnace_Iron'].copy(); m.name = name; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = metal
        for n in m.node_tree.nodes:
            if n.type != 'TEX_IMAGE': continue
            kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); space = n.image.colorspace_settings.name
            n.image = bpy.data.images.load(str(folder/f'salvage_{stem}_{kind}.png'), check_existing=True); n.image.name = f'salvage_{stem}_{kind}'; n.image.colorspace_settings.name = space
    drum.material(BLACK, (.075, .073, .072)); drum.material(WOOD, (.30, .22, .15))

def pane(name='Machine_Pane'):
    """Clear glass, tinted a little, that one can see through."""
    m = drum.material(name, (.09, .17, .19)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .26; b.inputs['Roughness'].default_value = .10; m.surface_render_method = 'BLENDED'


def mesh_of(name, world, draw, lod):
    g.LOD, g.B = lod, {}; rnd.seed(name); PLACE[:] = [Matrix.Identity(4)]; BASE[0] = abs(world.determinant())**(1/3); draw(); parts = []
    for m, b in g.B.items():
        bmesh.ops.recalc_face_normals(b, faces=[k for k in b.faces if not k.smooth and len(k.edges) == 4 and all(len(e.link_faces) == 2 for e in k.edges)]); bmesh.ops.triangulate(b, faces=b.faces[:])
        t = bpy.data.meshes.new(name+'_'+lod); b.to_mesh(t); t.materials.append(bpy.data.materials[m]); o = bpy.data.objects.new('part', t); bpy.context.scene.collection.objects.link(o); parts.append(o)
    if not parts: return None
    with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts): bpy.ops.object.join()
    me = parts[0].data; bpy.data.objects.remove(parts[0]); seen = [world @ v.co for v in me.vertices]
    out = [tuple(round(c, 2) for c in p) for p in seen if abs(p.x) > PLOT[0][0]+.001 or abs(p.y) > PLOT[0][1]+.001 or not -.002 <= p.z < TOP[0]]; assert not out, (name, lod, len(out), out[:6])
    return me, max(p.z for p in seen)


def export(parts, marks, path, pictures, plot=(3., 3.), top=12.):
    """`parts` is a list of (name, parent, place inside the parent, drawing); `plot` is half its size and `top` the height it stays under."""
    PLOT[0] = plot; TOP[0] = top
    sys.path.insert(0, str(g.ROOT/'tools')); import dedupe_textures as D
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    nodes, world, report = {}, {None: Matrix.Identity(4)}, {}; scene = bpy.context.scene.collection
    for name, parent, place, draw in parts:
        world[name] = world[parent] @ place
        if name != 'Steel': e = nodes[name] = bpy.data.objects.new(name, None); scene.objects.link(e); e.parent = nodes.get(parent); e.matrix_local = place
        for lod in g.DETAIL if draw else ():
            made = mesh_of(name, world[name], draw, lod)
            if made is None: continue
            me, top = made; o = nodes[name+'_'+lod] = bpy.data.objects.new(name+'_'+lod, me); scene.objects.link(o); o.parent = nodes.get(name); me.color_attributes.active_color = me.color_attributes['Weathering']; me.color_attributes.render_color_index = me.color_attributes.active_color_index
            report[lod] = report.get(lod, 0)+len(me.polygons); report['surfaces_'+lod] = report.get('surfaces_'+lod, 0)+len(me.materials); report['height'] = max(report.get('height', 0), round(top, 2))
    for name, p in marks.items(): e = nodes[name] = bpy.data.objects.new(name, None); e.location = p; scene.objects.link(e)
    for o in nodes.values(): o.select_set(True)
    drum.keep_every_tint(); path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    base = g.ROOT/'assets/buildings/furnace'; known = {i['name']: (base/i['uri']).resolve() for i in D.read_glb(base/'furnace_g2.glb')[0]['images']}; document, binary = D.read_glb(path); uris = {}
    for i, name, _ in D.embedded_images(document, binary):
        file = known.get(name) or pictures/(name.removesuffix('.png')+'.png'); assert file.exists(), name; uris[i] = Path(os.path.relpath(file, path.parent.resolve())).as_posix()
    D.write_glb(path, *D.externalise(document, binary, uris)); print('SALVAGE', path.name, json.dumps(report))
