"""The Compressor, grades 2 to 4, on one 12 x 18 m plot: a great wheel or fast snail shells press air in front, and behind them a tall funnel with four large fans in its open mouth throws the heat away.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build compressor_plant compressor_plant_g3 compressor_plant_g4 --out assets/buildings/compressor_plant

After the mockups docs/plans/compressor-g2..4-mockup.jpg; places and sizes come from docs/plans/compressor_draft.py. The other two builders only name their grade.

How it works. Air comes in through the louvres of the house under the funnel, is pressed in the large stage, cooled in the drum above it, pressed again in the small stage, and led back
to the finned block, where the four fans take its last heat. It then rests in the tank, goes along the east edge to two dryers that work in turn, and leaves at the east edge.
Coolant enters at the front and is pumped into the drums; what comes out warm is sprayed in the finned block and leaves as vapour through the funnel.
G2: an electric motor turns an open flywheel of 5 m by five belts; its crank drives one large piston in the west and one small one in the east.
G3: two rows of pistons, the wheel in a closed case behind a round window, and a carbon dioxide line along the front edge: pump, heater, way out.
G4: four snail shells on two shafts with fast motors of their own in the hull; the wheel, of carbon, spins in a vacuum behind its window and stores power.
Colours are the owner's: stainless steel, cream, off-white and dark metal; motors teal; yellow for safety only; no purple, no terracotta.
Moving parts: CompressorWheel, CompressorFan1..4, at G2 CompressorPulley as well, at G2 and G3 the piston rods CompressorRodWest1.. and CompressorRodEast1... scripts/compressor_plant_model.gd turns them.
In this file: x east, y north, z up, metres from the plot's south-west corner; every height counts from the ground, the slab is T thick.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con
drumkit = liquid.tunnel.drum
CLEAR, SKYLIGHT = 'Compressor_Clear', 'Compressor_Skylight'      # the clear panes, and the pale streaks of sky in them
E, N = V((1, 0, 0)), V((0, 1, 0)); AIR = 1.05                    # height of electricity, heat and air at the edge
SIZES = {2: dict(top=13.35, zc=3.0, wheel=(6., 4.9), rows=(8.2,), zi=6.75, house=(.6, 7.7, 12.4, 17.6), cut=.1, zb=4.7, zf=7.4, zt=13.2, R=1.33, mouth=(.15, 8.2, 11.4, 17.87), climb=13.2, pipe=6.92, line=2.35),
         3: dict(top=15.15, zc=3.0, wheel=(6., 4.95), rows=(7.75, 10.95), zi=6.8, house=(.5, 7.75, 12.95, 17.75), cut=.3, zb=5.6, zf=8.6, zt=15.0, R=1.34, mouth=(.15, 8.3, 11.4, 17.87), climb=14.0, pipe=8.08, line=2.35),
         4: dict(top=16.95, zc=3.2, wheel=(6., 4.95), rows=(7.6, 11.0), zi=6.95, house=(.4, 7.8, 12.95, 17.8), cut=.5, zb=5.8, zf=9.2, zt=16.8, R=1.35, mouth=(.15, 8.4, 11.4, 17.87), climb=13.5, pipe=8.6, line=2.35)}
P = {}
FLAT, SHINE = 'flat steel', [1.]                                 # not a material: `box` and `bar` paint such parts with bands of light
BANDS = ((0., 1.02), (.18, .88), (.30, .96), (.36, 1.48), (.43, 1.12), (.54, .64), (.76, .88))      # along a stretch of brushed steel
THROW = .20                                                      # half the way of a piston rod


# ------------------------------------------------------------------ small helpers
def corners(x0, x1, y0, y1, k): return [(x0+k, y0), (x1-k, y0), (x1, y0+k), (x1, y1-k), (x1-k, y1), (x0+k, y1), (x0, y1-k), (x0, y0+k)]
def dark(v=.8): tint(v, DARK_); return METAL
def bare(v=.8): tint(v, STEELP); SHINE[0] = v; return FLAT
def flat_steel(q, v):
    """A flat side of brushed steel, painted: the shared metal would only mirror the sky there. Its sides differ by where they look; each stretch of about 3 m carries one narrow bright band beside a dark one, slightly aslant (after `steel_face` of the glass Contactor)."""
    q = [V(p) for p in q]; q = q[1:]+q[:1] if (q[2]-q[1]).length > (q[1]-q[0]).length else q; L, wide = (q[1]-q[0]).length, (q[2]-q[1]).length; n = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); a = math.atan2(n.y, n.x); up = abs(n.z)
    base = lin('929596', v*.92*((.80+.17*math.cos(a+math.radians(118))+.10*math.cos(2*a+.6))*(1-up)+(1.02 if n.z > 0 else .30)*up))
    if L < .55 or wide < .07: return faces(COAT, q, [(0, 1, 2, 3)], False, [base]*4)
    k = max(1, round(L/3.)); mid = (q[0]+q[2])/2; shift = .13*math.sin(2.1*mid.x+3.7*mid.y+1.3*mid.z+5*n.x+2*n.y); keys = BANDS if near() else tuple(BANDS[i] for i in (0, 3, 5)); lean = min(.16*wide, .10*L/k)/L
    marks = [((i+c+shift)/k, w) for i in range(-1, k+1) for c, w in keys]
    def at(c):
        for (c0, w0), (c1, w1) in zip(marks, marks[1:]):
            if c0 <= c <= c1: return w0+(w1-w0)*(c-c0)/(c1-c0)
        return 1.
    cuts = [0.]+[c for c, _ in marks if lean+.015 < c < 1-lean-.015]+[1.]; go = lambda c, d: c if c in (0., 1.) else c+d; w = len(cuts)
    faces(COAT, [q[0].lerp(q[1], go(c, -lean)) for c in cuts]+[q[3].lerp(q[2], go(c, lean)) for c in cuts], [(i, i+1, w+i+1, w+i) for i in range(w-1)], False, [[min(1., b*at(c)) for b in base] for c in cuts]*2)
def steel_box(P_): [flat_steel([P_[i] for i in f], SHINE[0]) for f in g.CUBE]
kit_box, kit_bar, kit_rod = box, bar, rod
def box(m, c, s, rot=0.):
    if m != FLAT: return kit_box(m, c, s, rot)
    r = Matrix.Rotation(rot, 3, 'Z'); steel_box([V(c)+r@V((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for z in (-1, 1) for x, y in SQUARE])
def rod(m, a, b, w, h=None): return bar(m, a, b, w, h) if m == FLAT else kit_rod(m, a, b, w, h)
def bar(m, a, b, w, h=None):
    if m != FLAT: return kit_bar(m, a, b, w, h)
    h = h or w; a, b = V(a), V(b); x, y, z = g.frame(a, b); steel_box([e+x*u*w/2+z*v*h/2 for e in (a, b) for u, v in SQUARE])
def enamel(v=1.): tint(v, OX); return COAT
def disc(z, r, n=40, m=PAINT, up=1):
    k = max(8, round(n*g.DETAIL[g.LOD][1])); L = tuple(range(k)); faces(m, [polar(r, math.tau*i/k, z) for i in range(k)], [L if up > 0 else L[::-1]])
def plate(p, d, w, h, t=.05, m=None):
    """A flat plate on a wall that looks along `d`."""
    with spot(p, d): box(m or METAL, (0, 0, t/2), (w, h, t))
def field(q, hue, v=1., m=None, seed=0, much=.0, n=(5, 4)):
    """A plate between ribs, its corners counted from below left as one looks at it. Under the rib above it a faint stain runs down, more at G2 than later."""
    m = m or COAT; a, b, c, d = (V(p) for p in q); i, j = n if near() else (2, 2) if not far() else (1, 1); e = random.Random(seed); base = lin(hue, v*e.uniform(.965, 1.02)); s = [e.uniform(0, 1)**2 for _ in range(i+1)]; P_, C_ = [], []
    for y in range(j+1):
        for x in range(i+1): u, t = x/i, y/j; P_.append(a.lerp(b, u).lerp(d.lerp(c, u), t)); C_.append([k*(.94+.08*t) for k in blend(base, STAIN, much*(s[x]*max(0., t-.25)/.75+.35*max(0., .3-t)/.3) if not far() else much*.2)])
    faces(m, P_, [(y*(i+1)+x, y*(i+1)+x+1, (y+1)*(i+1)+x+1, (y+1)*(i+1)+x) for y in range(j) for x in range(i)], False, C_)
def louvre(p0, p1, z0, z1, pitch, posts, hue, trim, m=None, core='15191b', out=.11, wide=.13):
    """Sloping blades in a frame, on a wall that runs from p0 to p1 with its outside on the right."""
    p0, p1 = V((*p0, 0)), V((*p1, 0)); u = (p1-p0).normalized(); o = V((u.y, -u.x, 0)); q = lambda s, z, d: p0.lerp(p1, s)+UP*z+o*d; L = (p1-p0).length; m = m or BLACK; k = max(3, round((z1-z0-.12)/(pitch*(1. if near() else 2. if not far() else 3.6)))); h = (z1-z0-.12)/k
    tint(1., core); faces(COAT, [q(0, z0, .012), q(1, z0, .012), q(1, z1, .012), q(0, z1, .012)], [(0, 1, 2, 3)]); c = lin(hue)
    for i in range(k):
        z = z0+.06+h*i; faces(m, [q(0, z, out), q(1, z, out), q(1, z+h*.86, .02), q(0, z+h*.86, .02)], [(0, 1, 2, 3)], False, [c, c, [x*.38 for x in c], [x*.38 for x in c]])
        near() and faces(PAINT, [q(0, z-.028, out), q(1, z-.028, out), q(1, z, out), q(0, z, out)], [(0, 1, 2, 3)], False, [[x*1.6 for x in c]]*4)
    w = out+.05; b = bare(.85) if trim == STEELP else (tint(.85, trim), METAL)[1]; r = rod if not near() else bar
    [r(b, q(0, z, w/2-.01), q(1, z, w/2-.01), .10, w) for z in (z0, z1)]; [r(b, q(s, z0, w/2), q(s, z1, w/2), wide) for s in [wide/2/L]+[i/(posts+1) for i in range(1, posts+1)]+[1-wide/2/L]]
def cap_plate(p, d, r):
    """Where a pipe enters a wall of fins: a blank steel plate with its flange."""
    with spot(p, d): tint(.72, STEELP); box(ZINC, (0, 0, .10), (r*3.5, r*3.5, .16)); near() and [box(IRON, (i*r*1.45, j*r*1.45, .19), (.06, .06, .04)) for i in (-1, 1) for j in (-1, 1)]
def dial(p, turn=0.):
    """A gauge on a short stem, looking south-east."""
    if far(): return
    p = V(p); tint(.6, STEELP); bar(ZINC, p, p+UP*.30, .045); gauge(p+UP*.42+V((.04, -.04, 0)), (.7, -.7, .15), .13)
def post(x, y, z, r, w=.10):
    """A stand under a pipe: post, foot and a saddle."""
    if far(): return
    prop(x, y, T, z-r-.04, w); frame(.7); box(METAL, (x, y, z-r-.03), (.26, .26, .06))
def tees(L, r):
    """Where a branch leaves a pipe: a thick ring round its root."""
    for p, d in L: far() or collar(V(p)+V(d).normalized()*(r*1.02+.10), d, r, STEELP, 1.36, .045)


# ------------------------------------------------------------------ house, finned block and funnel
def around(q, o=0.):
    """The funnel's outline at the part `q` of its height, 0 at the finned block and 1 at the rim, `o` metres further out."""
    (a, b, c, d), k = P['block'], P['cut']; t = P['mouth']; m = lambda u, v: u+(v-u)*q; return corners(m(a, t[0])-o, m(b, t[1])+o, m(c, t[2])-o, m(d, t[3])+o, k*(1+.4*q))
def house():
    """The intake: louvres in the west and north, a door in the east, a railed roof round the block."""
    x0, x1, y0, y1 = P['house']; k, zb = P['cut'], P['zb']; trim = DARK_ if G < 4 else STEELP
    soft(x0, x1, y0, y1, k, [(T, 0), (zb-.36, 0), (zb-.36, -.12), (zb-.08, -.12), (zb, -.04)], COAT, OX, 1., None, .10, ('foot',)); far() or [dark(.75), [bar(METAL, (*a, .32), (*b, .32), .09, .34) for a, b in zip(corners(x0, x1, y0, y1, k), corners(x0, x1, y0, y1, k)[1:]+corners(x0, x1, y0, y1, k)[:1])]]
    c = max(.32, k+.16); s = '5e6264' if G == 4 else '2f3436'; louvre((x0, y1-c), (x0, y0+c), .95, zb-.62, .19, 2, s, trim); louvre((x1-c, y1), (x0+c, y1), .95, zb-.62, .19, 3, s, trim)
    tint(1., '262928'); faces(PAINT, [(*p, zb+.012) for p in corners(x0+.05, x1-.05, y0+.05, y1-.05, k)], [tuple(range(8))])
    if near():
        tint(.55, '3a4042'); X0, X1, Y0, Y1 = P['block']
        for i in range(1, round((x1-x0)/.6)): x = x0+.6*i; [faces(PAINT, [(x-.012, a, zb+.02), (x+.012, a, zb+.02), (x+.012, b, zb+.02), (x-.012, b, zb+.02)], [(0, 1, 2, 3)]) for a, b in ((y0+.08, Y0), (Y1, y1-.08))]
    y = {2: 15.0, 3: 16.85, 4: 15.4}[G]; dark(.8) if G < 4 else bare(.8)           # the door to the filters
    if not far(): m = METAL; box(m, (x1+.02, y, 1.42), (.06, 1.06, 2.2)); enamel(.93); box(COAT, (x1+.04, y, 1.40), (.07, .92, 2.02)); tint(.45, DARK_); box(PAINT, (x1+.10, y-.34, 1.35), (.06, .05, .22)); near() and [box(PAINT, (x1+.085, y, 1.95+.09*i), (.03, .56, .035)) for i in range(4)]
    y = P['climb']; i = .12; q = corners(x0+i, x1-i, y0+i, y1-i, k); z = zb+.01; line = [(x1-i, y+.40), *q[3:], *q[:3], (x1-i, y-.40)]; line = [(*p, z) for p in line]
    if line[-1][1] < line[-2][1]+.05: line.pop(-2)
    fence(line); steps(x1+.30, y, T, zb+1.1, 'E', .30 if k else .3)
def block_():
    """The finned block: the last heat of the air goes into the wind of the fans."""
    X0, X1, Y0, Y1 = P['block']; zb, zf, k = P['zb'], P['zf'], P['cut']; trim = DARK_ if G < 4 else STEELP; s = '3a4043' if G < 4 else '5a6063'
    soft(X0, X1, Y0, Y1, k, [(zb, 0), (zf+.10, 0)], COAT, OX, 1., None, .05, ('top', 'foot')); c = max(.20, k+.05); a, b = zb+.26, zf-.16
    louvre((X0+c, Y0), (X1-c, Y0), a, b, .145, 2, s, trim); louvre((X1, Y0+c), (X1, Y1-c), a, b, .145, 1, s, trim); louvre((X1-c, Y1), (X0+c, Y1), a, b, .145, 2, s, trim); louvre((X0, Y1-c), (X0, Y0+c), a, b, .145, 1, s, trim)
    L = corners(X0-.03, X1+.03, Y0-.03, Y1+.03, k); m = (dark if G < 4 else bare)(.8); [bar(m, (*p, z), (*q, z), .14, h) for z, h in ((zf+.02, .22), (zb+.09, .15)) for p, q in zip(L, L[1:]+L[:1])]
def funnel():
    """It widens evenly from the block to the rim: pale plates between ribs."""
    z0, z1 = P['zf']+.10, P['zt']; Q = (0., 1/3, 2/3, 1.); z = lambda q: z0+(z1-z0)*q; much = {2: .75, 3: .10, 4: .03}[G]; big = lambda i: 3 if i % 2 == 0 else 1
    for i in range(8):
        for r, (a, b) in enumerate(zip(Q, Q[1:])):
            A_, B_ = around(a), around(b); A_, B_ = [(V((*A_[(i+j) % 8], z(a))), V((*B_[(i+j) % 8], z(b)))) for j in (0, 1)]; n = big(i) if not far() else 1
            for c in range(n): u = lambda t, h: A_[h].lerp(B_[h], t/n); field([u(c, 0), u(c+1, 0), u(c+1, 1), u(c, 1)], CORNER.get(i, OX), 1., None, 100*i+10*r+c, much, (9 if G == 2 else 4, 4) if n > 1 else (1, 3))
    ribs = (dark, METAL) if G < 4 else (bare, FLAT); m = ribs[1]; w = .13
    for q in Q[1:3]: ribs[0](.80); L = [(*p, z(q)) for p in around(q, .03)]; [bar(m, a, b, .11, .14) for a, b in zip(L, L[1:]+L[:1])]
    lo, hi = around(0, .03), around(1, .03)
    for i in range(8):
        ribs[0](.86); bar(m, (*lo[i], z0), (*hi[i], z1-.05), w, w)
        if i % 2 == 0:
            for j in range(1, 3): t = j/3; a, b = V((*lo[i], z0)).lerp(V((*lo[(i+1) % 8], z0)), t), V((*hi[i], z1-.05)).lerp(V((*hi[(i+1) % 8], z1-.05)), t); bar(m, a, b, .10, .12)
    ribs[0](.92); L = [(*p, z1-.10) for p in around(1, .01)]; [bar(m, a, b, .20, .20) for a, b in zip(L, L[1:]+L[:1])]
    if near():      # bolts where the ribs of the rim meet
        tint(.5, DARK_); [box(PAINT, V(a).lerp(V(b), t)+UP*.105, (.05, .05, .02)) for a, b in zip(L, L[1:]+L[:1]) for t in [(j+.5)/max(1, round((V(b)-V(a)).length/.55)) for j in range(max(1, round((V(b)-V(a)).length/.55)))]]
DEEP = .56                                                       # from the rim down to the floor in the mouth
def fans():
    """The middles of the four fans: as far apart as the leaning walls allow at the height of the floor."""
    z0, z1 = P['zf']+.10, P['zt']; L = around(1-DEEP/(z1-z0), -.10); x0, x1, y0, y1 = L[7][0], L[2][0], L[0][1], L[4][1]; r = P['R']+.09; gx = (x1-x0-4*r)/3.6; gy = (y1-y0-4*r)/3
    return [(x, y) for y in (y0+gy+r, y1-gy-r) for x in (x0+gx+r, x1-gx-r)]
def mouth_():
    """The open mouth: pale inner walls, a dark floor, four collars that stand on it and end level with the rim, a hatch between them."""
    z0, z1 = P['zf']+.10, P['zt']; q = 1-DEEP/(z1-z0); a, b = around(q, -.10), around(1, -.10); zd = z1-DEEP; R = P['R']; steel_ = G == 4
    for i in range(8): j = (i+1) % 8; field([(*a[j], zd), (*a[i], zd), (*b[i], z1-.02), (*b[j], z1-.02)], OX, .86, None, i, .10 if G == 2 else .03, (4, 2) if i % 2 == 0 else (1, 1))
    tint(1., '73726f' if steel_ else '202426'); faces(ZINC if steel_ else PAINT, [(*p, zd) for p in a], [tuple(range(8))])
    x, y = (a[7][0]+a[2][0])/2, (a[0][1]+a[4][1])/2
    if near(): tint(.55, '3a3f41'); [box(PAINT, (x+s*u, y, zd+.008), (.03, a[4][1]-a[0][1]-.1, .012)) for s in (-1, 1) for u in (.62,)]
    if not far():
        box((bare if steel_ else dark)(.95), (x, y, zd+.06), (.86, .86, .12)); tint(1.1, '6a7276'); box(PAINT, (x, y, zd+.14), (.78, .78, .05)); tint(.9, YELLOW); near() and [bar(PAINT, (x-.15, y-.25, zd+.23), (x+.15, y-.25, zd+.23), .035), bar(PAINT, (x-.15, y-.25, zd+.16), (x-.15, y-.25, zd+.23), .035), bar(PAINT, (x+.15, y-.25, zd+.16), (x+.15, y-.25, zd+.23), .035)]
    for i, (cx, cy) in enumerate(fans()):
        with here(cx, cy, z1):
            f = -DEEP; hue = STEELP if steel_ else '3f4548'
            if steel_: bright([(f, R+.05), (-.06, R+.05), (-.03, R+.08), (.03, R+.08), (.05, R+.05), (.03, R)], None, .80, 56)
            else: tint(.80, hue); rev(METAL, [(f, R+.05), (-.06, R+.05), (-.03, R+.08), (.03, R+.08)], 56); tint(1.15, hue); rev(METAL, [(.03, R+.08), (.05, R+.05), (.03, R)], 56)
            c = lin(hue); rev(METAL, [(.03, R), (-.16, R-.005), (f+.02, R-.01)], 56, [[x*.75 for x in c], [x*.28 for x in c], [x*.10 for x in c]]); tint(1., '0c0e0f'); disc(f+.022, R, 56)
            if not far(): tint(.30, '5a6266'); [rod(METAL, polar(.2, t, -.45), polar(R, t, -.45), .10, .06) for t in (math.pi/4+math.pi/2*j for j in range(4))]; tint(.6, TEALP); rev(PAINT, [(f+.03, .26), (-.36, .26), (-.36, .1)], 16)
            if near(): tint(.7, STEELP if steel_ else hue); [box(METAL, polar(R+.10, t, f+.05), (.12, .10, .10), t) for t in (math.tau*j/8 for j in range(8))]
            guard(R, .06, .15)
def guard(R, z, top):
    """Thin round wires over a fan, a little domed. Far away they would only blur the blades, so they are left out."""
    if far(): return
    tint(.75, 'a8a49b' if G < 4 else '6f7375'); h = lambda r: z+(top-z)*(1-(r/R)**2); rings = (.30, .55, .80) if near() else (.55,); n = 24 if near() else 14; w = .020 if near() else .030; k = 8 if near() else 4
    for q in rings: L = [polar(R*q, math.tau*i/n, h(R*q)) for i in range(n+1)]; [rod(ZINC, a, b, w) for a, b in zip(L, L[1:])]
    for i in range(k): t = math.tau*(i+.35)/k; L = [polar(r, t, h(r)-.004) for r in ((.10, R*.55, R+.02) if near() else (.10, R+.02))]; [rod(ZINC, a, b, w) for a, b in zip(L, L[1:])]
    tint(.8, STEELP); rev(ZINC, [(top-.03, .13), (top, .11), (top, 0)], 12)
FAN_Z = -.17                                                     # the blades' middle below the rim
def fan_():
    """Seven broad twisted blades on a round hub; their lower edge goes first and lifts the air. They are painted, not polished: a polished blade flares white as it turns."""
    R = P['R']-.05; n = 7; r0 = .25; pale = lin({2: '9f9b91', 3: 'a5a39c', 4: '9d9c99'}[G]); S = (0, .22, .5, .78, 1.) if near() else (0, .5, 1.) if not far() else (0, 1.); U_ = (-1, -.45, .2, 1.) if near() else (-1, .1, 1.) if not far() else (-1, 1.)
    for i in range(n):
        P_, C_ = [], []
        for s in S:
            r = r0+(R-r0)*s; a = math.tau*i/n+.30*s*s; tw = math.radians(46-24*s); w = .17+.17*s**.8
            for u in U_: x = u*w; P_.append(polar(r, a+x*math.cos(tw)/r, x*math.sin(tw)+.06*(1-u*u))); C_.append([min(1., c*(.50+.40*(u+1)/2+.18*s)) for c in pale])
        k = len(U_); fs = [(p*k+q, (p+1)*k+q, (p+1)*k+q+1, p*k+q+1) for p in range(len(S)-1) for q in range(k-1)]; faces(PAINT, P_, fs, True, C_); near() and faces(PAINT, [p-UP*.02 for p in P_], [f[::-1] for f in fs], True, [[c*.45 for c in x] for x in C_])
    tint(.85, 'a9a69e'); rev(PAINT, [(-.20, .30), (.02, .30), (.10, .22), (.12, 0)], 24); near() and bolts(.105, .16, 6, .04)


# ------------------------------------------------------------------ the great wheel
def disc_hub(z, r, hue, v=1.):
    tint(v, hue); rev(ZINC, [(z-.03, r), (z, r-.03), (z, 0)], 28)
def wheel2():
    """An open flywheel of 5 m. Local x looks east, y up, z south."""
    c = '42494d'; R, w = 2.47, .36; tint(.82, c); k = 72
    rev(METAL, [(w, 2.10), (w, R-.05)], k); tint(1.05, 'a9acab'); rev(ZINC, [(w, R-.06), (w+.012, R-.04), (w-.02, R)], k); tint(.62, c); rev(METAL, [(-w, R-.05), (-w, 2.10)], k); tint(.55, c); rev(METAL, [(-w, 2.12), (w, 2.12)][::-1], k); rev(METAL, [(-w, R-.05), (-w+.02, R), (-.30, R), (-.30, R-.05), (.30, R-.05), (.30, R), (w-.02, R)], k)
    if near(): tint(1.0, '8d9496'); rev(ZINC, [(w+.004, 2.16), (w+.004, 2.12)][::-1], k)
    for i in range(8):
        a = math.tau*i/8; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.80, c); g.hexa(METAL, [u*r+s*h*q+V((0, 0, z)) for z in (-.07, .07) for r, h, q in ((.50, .20, -1), (2.13, .145, -1), (2.13, .145, 1), (.50, .20, 1))])
        if not far():      # raised edges make it an I-profile
            for q in (-1, 1): tint(1.0, c); a_, b_ = u*.50+s*q*.20, u*2.13+s*q*.145; bar(METAL, a_, b_, .055, .30)
    tint(.70, c); rev(METAL, [(-.40, .30), (-.40, .60), (-.30, .66), (.30, .66), (.40, .60), (.40, .30)], 36); near() and bolts(.41, .52, 10, .07); disc_hub(.43, .44, 'c4c2bd')
    tint(.9, 'bab7b1'); rev(ZINC, [(-1.44, .19), (.62, .19)], 20); rev(ZINC, [(.62, .19), (1.18, .19)], 20); rev(ZINC, [(1.17, .20), (1.17, .37), (1.24, .37)], 28); disc_hub(1.27, .37, 'd2cfc8', 1.05); tint(.4); near() and [box(IRON, polar(.24, t, 1.275), (.06, .06, .03)) for t in (math.tau*i/6 for i in range(6))]
def wheel3():
    """Six broad pale spokes that one can follow behind the window."""
    R, w = 2.38, .30; c = '8b9092'; tint(.75, c); rev(ZINC, [(-w, 2.02), (w, 2.02)][::-1], 64); rev(ZINC, [(-w, R-.04), (-w+.04, R), (w-.04, R)], 64); tint(1.1, c); rev(ZINC, [(w-.04, R), (w, R-.04), (w, 2.02)], 64); tint(.6, c); rev(ZINC, [(-w, 2.02), (-w, R-.04)], 64)
    for i in range(6):
        a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); tint(1.12, 'c3c1bb'); g.hexa(ZINC, [u*r+s*h*q+V((0, 0, z)) for z in (-.10, .10) for r, h, q in ((.42, .24, -1), (2.04, .37, -1), (2.04, .37, 1), (.42, .24, 1))])
        if not far(): [(tint(.80, '9a9c9b'), bar(ZINC, u*.45+s*q*.21, u*2.03+s*q*.33, .06, .26)) for q in (-1, 1)]
    tint(.75, c); rev(ZINC, [(-.34, .3), (-.34, .56), (.34, .56), (.38, .50)], 32); disc_hub(.40, .50, 'cfccc6', 1.05); tint(1., 'bab7b1'); rev(ZINC, [(.38, .26), (.46, .26), (.49, .20), (.49, 0)], 24); near() and bolts(.405, .39, 10, .06); rev(ZINC, [(-.60, .2), (-.3, .2)], 14)
def wheel4():
    """A carbon rotor with two polished rings; the weave shows as sectors of two greys, so that one sees it turn."""
    R = 1.90; n = 48 if near() else 24; k = 24 if near() else 12; tone = lambda i: (.105 if i % 2 else .060)
    for i in range(k):
        a, b = math.tau*i/k, math.tau*(i+1)/k; m = max(1, n//k); A_ = [a+(b-a)*j/m for j in range(m+1)]
        for r0, r1, v in ((.50, .98, .8), (1.04, 1.52, 1.), (1.58, R-.05, 1.2)): q = tone(i+(r0 > 1)+(r0 > 1.5)); tint(1.); P_ = [polar(r, t, .20) for r in (r0, r1) for t in A_]; w = m+1; faces(CARBON_, P_, [(j, w+j, w+j+1, j+1) for j in range(m)], False, [[q*v*(1.4 if p < w else 1.)]*3 for p in range(2*w)])
    for r in (1.01, 1.55): tint(1.15, 'cfccc6'); rev(ZINC, [(.18, r+.035), (.235, r+.03), (.235, r-.03), (.18, r-.035)], 60)
    tint(.09); rev(CARBON_, [(-.20, R-.03), (-.17, R), (.17, R), (.20, R-.05)], 64); disc(-.20, R-.03, 64, CARBON_, -1)
    tint(1., 'b7b4ae'); rev(ZINC, [(.18, .54), (.30, .52), (.42, .34), (.42, .30)], 36); disc_hub(.45, .32, 'dad7d0', 1.05); far() or [(tint(.55, '8b8f91'), box(ZINC, polar(.42, t, .33), (.09, .07, .06), t)) for t in (math.tau*i/8 for i in range(8))]; near() and bolts(.45, .20, 6, .05); tint(.8, 'b7b4ae'); rev(ZINC, [(-.62, .14), (-.18, .14)], 14)
def pulley_():
    r = .40; tint(.85, '4d565b'); rev(METAL, [(-.36, 0), (-.36, r+.04), (-.31, r+.04), (-.31, r-.02), (.31, r-.02), (.31, r+.04), (.36, r+.04), (.36, 0)], 28); tint(1., 'b9b6ae'); rev(ZINC, [(.36, .13), (.72, .13)], 12); disc_hub(-.38, .1, 'b9b6ae'); far() or [(tint(.55, '3b4245'), box(METAL, polar(.25, t, .365), (.11, .07, .02), t)) for t in (math.tau*i/5 for i in range(5))]
def belts():
    """Five belts from the wheel's rim to the motor's pulley, on the true tangents. They run on the spot, so they are drawn once and stand still."""
    (x, y), z = P['wheel'], P['zc']; c, p = V((x, 0, z)), V((*MOTOR[:1], 0, MOTOR[1])); R, r = 2.45, .405; v = p-c; L = v.length; a0 = math.atan2(v.z, v.x); k = math.acos((R-r)/L); d = lambda a: V((math.cos(a), 0, math.sin(a))); n, m = (30, 7) if near() else (16, 4) if not far() else (9, 2)
    line = [c+d(a0+k+(math.tau-2*k)*i/n)*R for i in range(n+1)]+[p+d(a0-k+2*k*i/m)*r for i in range(m+1)]; line.append(line[0]); t = .055; loops = 5 if not far() else 1; w = .085 if not far() else .56
    for j in range(loops):
        o = y+(.118*(j-(loops-1)/2)); A_ = []
        for i, q in enumerate(line):
            u = ((line[(i+1) % (len(line)-1)] if i < len(line)-1 else line[1])-(line[i-1] if i else line[-2])).normalized(); out = V((u.z, 0, -u.x)); A_ += [q+N*(o-w/2), q+N*(o+w/2), q+out*t+N*(o+w/2), q+out*t+N*(o-w/2)]
        tint(1.); s = 1; faces(BLACK, A_, [(4*i+a, 4*i+b, 4*i+4+b, 4*i+4+a) for i in range(len(line)-1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))], True, [[.105]*3, [.105]*3, [.20]*3, [.20]*3]*len(line))
MOTOR = (1.35, 1.55)                                             # x and height of the motor's shaft
def drive2():
    """The open wheel's bearings, and the electric motor on its plinth."""
    (x, y), z = P['wheel'], P['zc']; tint(.72); block(x-2.4, x+2.4, y-.62, y+.75, T, .34, CON); block(x-.95, x+.95, 3.66, 4.20, T, .58, CON); m = dark(.95)
    for s in (-1, 1):
        a, b = V((x+s*.68, 4.0, .58)), V((x+s*.20, 4.0, z-.16)); bar(m, a, b, .20, .26); box(m, (x+s*.68, 4.0, .61), (.40, .42, .07)); near() and [box(IRON, (x+s*.68+i*.14, 4.0+j*.15, .66), (.055, .055, .05)) for i in (-1, 1) for j in (-1, 1)]
    far() or bar(m, (x-.44, 4.0, 1.55), (x+.44, 4.0, 1.55), .14, .16)
    with spot((x, 4.0, z), '-Y'):
        dark(.95); rev(METAL, [(-.25, .20), (-.25, .42), (-.20, .46), (.20, .46), (.25, .42), (.25, .20)], 28); near() and bolts(.24, .415, 8, .05)
        if not far(): [box(METAL, (s*.40, 0, 0), (.30, .16, .30)) for s in (-1, 1)]; tint(.8, STEELP); near() and [box(ZINC, (s*.47, .12, 0), (.09, .12, .09)) for s in (-1, 1)]
    with spot((x, 6.37, z), '-Y'): dark(.9); rev(METAL, [(0, .62), (.10, .62), (.16, .50), (.16, .20)], 32); near() and bolts(.11, .56, 12, .055)
    mx, mz = MOTOR; tint(.72); block(mx-.80, mx+.80, 1.95, 4.28, T, .62, CON); con.motor_on((mx, 4.12, mz), (0, -1, 0), .70, 1.90, TEALP); m = dark(.85); [box(m, (mx, q, .75), (1.30, .22, .26)) for q in (2.55, 3.75)]; far() or [box(m, (mx+s*.50, q, .92), (.14, .20, .34)) for q in (2.55, 3.75) for s in (-1, 1)]
    with spot((mx, 4.12, mz), 'Y'): dark(.8); rev(METAL, [(-.01, .84), (.03, .80), (.07, .60), (.08, .12)], 28)
    fence([(2.75, 3.15, T), (8.75, 3.15, T), (8.75, 5.70, T)])
def pane(c, y, r):
    """A clear round pane: only its rim and two pale streaks of sky tell that it is there."""
    if far(): return
    n = 40 if near() else 24
    with spot((c[0], y, c[1]), '-Y'):
        tint(1.); faces(CLEAR, [polar(r, math.tau*i/n, 0) for i in range(n)], [tuple(range(n))])
        for a, b in ((-.62, -.34), (-.24, -.14)):          # chords from upper left to lower right
            u, s = polar(1, math.radians(38)), polar(1, math.radians(128)); L = [(q, math.sqrt(max(0, 1-q*q))*.985) for q in (a, b)]; faces(SKYLIGHT, [(u*q*r+s*h*r*k)+V((0, 0, .006)) for q, h, k in ((L[0][0], L[0][1], -1), (L[1][0], L[1][1], -1), (L[1][0], L[1][1], 1), (L[0][0], L[0][1], 1))], [(0, 1, 2, 3)])
def casing(R, win, y0, y1, hollow, back, inner):
    """The wheel's closed case: a round shell, a window in a bolted steel ring, a lit hollow with a dark back wall behind it."""
    (x, _), z = P['wheel'], P['zc']; D = y1-y0; c = lin(OX); n = 72
    with spot((x, y0, z), 'Y'):
        smooth(COAT, [(0, win+.04), (0, R-.22), (.06, R-.08), (.20, R), (D-.12, R), (D, R-.12), (D, .3)], 150 if near() else n, lambda a, out, up: [q*(.92+.10*max(0, math.cos(a)*out)) for q in c], .25)
        tint(.60, 'a19e99'); rev(ZINC, [(.16, win), (-.05, win), (-.07, win+.03)], n); tint(.88, 'a9a6a1'); rev(ZINC, [(-.07, win+.03), (-.07, win+.17)], n); tint(.7, 'a19e99'); rev(ZINC, [(-.07, win+.17), (.02, win+.18)], n); near() and bolts(-.08, win+.10, 28, .06)
        cols = [lin(inner, k) for k in (1.05, .80)]; rev(COAT, [(.18, hollow), (D-.16, hollow)][::-1], n, cols[::-1]); rev(COAT, [(.18, hollow), (.18, win)], n, cols); tint(1., back); disc(D-.15, hollow, n, COAT, -1)
        if near():
            for r in (hollow*.55, hollow*.80): tint(1.6, back); rev(COAT, [(D-.155, r-.02), (D-.155, r+.02)], n)
        if not far(): tint(3.2, 'f4f1e6'); [box(PAINT, polar(hollow-.05, t, D*.5), (.05, .60, .16), t) for t in (-.5, .5)]     # two lamps under the crown
    pane((x, z), y0+.06, win)
def cradle(c, r, half, y0, y1, hue, m, v):
    """The case's foot: its upper side follows the round case from below and ends inside the shell, so that nothing of it stands in the hollow behind the window."""
    n = 16 if near() else 8 if not far() else 4; a = math.asin(half/r); A_ = [(c[0]+r*math.sin(-a+2*a*i/n), c[1]-r*math.cos(-a+2*a*i/n)) for i in range(n+1)]; tint(v, hue); w = n+1
    for y, s in ((y0, 1), (y1, -1)): f = [(i, i+1, w+i+1, w+i) for i in range(n)]; faces(m, [(x, y, T) for x, _ in A_]+[(x, y, z) for x, z in A_], f if s > 0 else [q[::-1] for q in f])
    for (x, z), s in ((A_[0], -1), (A_[-1], 1)): q = [V((x, y1, T)), V((x, y0, T)), V((x, y0, z)), V((x, y1, z))]; faces(m, q if s < 0 else q[::-1], [(0, 1, 2, 3)])
def cover3():
    """The belts' closed cover: it runs from the case down to the motor on the belts' own tangents."""
    (x, y), z = P['wheel'], P['zc']; c, p = V((x, 0, z)), V((MOTOR[0], 0, MOTOR[1])); R, r = 2.66, .70; v = p-c; a0 = math.atan2(v.z, v.x); k = math.acos((R-r)/v.length); d = lambda a: V((math.cos(a), 0, math.sin(a))); n = 14 if near() else 8 if not far() else 5; y0, y1 = 4.50, 5.36; b = .07
    T_ = [a0-k+2*k*i/n for i in range(n+1)]; A_ = [c+d(a)*R for a in T_]; B_ = [p+d(a)*r for a in T_]; Bi = [p+d(a)*(r-b) for a in T_]; Ai = [c+d(a)*(R-b) for a in T_]; m = lin(OX, .985); at = lambda L, y: [q+N*y for q in L]; w = n+1
    for y_, s in ((y0, 1), (y1, -1)): f = [(i, i+1, w+i+1, w+i) for i in range(n)]; faces(COAT, at(Ai, y_)+at(Bi, y_), f if s > 0 else [q[::-1] for q in f], False, [m]*(2*w))
    for (La, ya), (Lb, yb) in (((Bi, y0), (B_, y0+b)), ((B_, y0+b), (B_, y1-b)), ((B_, y1-b), (Bi, y1))): faces(COAT, at(La, ya)+at(Lb, yb), [(i, i+1, w+i+1, w+i)[::-1] for i in range(n)], True, [m]*(2*w))
    for i, s in ((0, 1), (n, -1)):
        for (La, Lb, ya), (Lc, Ld, yb) in (((Ai, Bi, y0), (A_, B_, y0+b)), ((A_, B_, y0+b), (A_, B_, y1-b)), ((A_, B_, y1-b), (Ai, Bi, y1))): q = [La[i]+N*ya, Lb[i]+N*ya, Ld[i]+N*yb, Lc[i]+N*yb]; faces(COAT, q if s > 0 else q[::-1], [(0, 1, 2, 3)], False, [m]*4)
    with spot((p.x, y0, p.z), '-Y'): bright([(-.02, .52), (.05, .52), (.08, .48), (.08, .16)], None, .85, 32); near() and bolts(.085, .42, 12, .05)
def drive3():
    (x, y), z = P['wheel'], P['zc']; casing(2.72, 1.95, 4.35, 5.50, 2.54, '1c2022', '8f908c'); cover3(); tint(.72); loft(x-2.5, x+2.5, 4.12, 5.72, .2, [(T, 0), (.36, 0)], CON, 'b9b6ae', .72, None); cradle((x, z), 2.64, 1.62, 4.62, 5.24, DARK_, METAL, .9)
    with spot((x, 5.48, z), 'Y'): dark(.9); rev(METAL, [(0, .62), (.10, .62), (.16, .40), (.70, .40), (.76, .62), (.86, .62)], 28)
    mx, mz = MOTOR; tint(.72); block(mx-.80, mx+.80, 2.20, 4.05, T, .62, CON); con.motor_on((mx, 4.05, mz), (0, -1, 0), .66, 1.62, TEALP); m = dark(.85); [box(m, (mx, q, .75), (1.20, .20, .26)) for q in (2.75, 3.70)]; far() or [box(m, (mx+s*.46, q, .92), (.14, .20, .34)) for q in (2.75, 3.70) for s in (-1, 1)]; bare(.8); 
    with spot((mx, 4.05, mz), 'Y'): bare(.75); rev(ZINC, [(-.01, .80), (.03, .76), (.08, .24), (.44, .24)], 24)
    fence([(2.75, 3.12, T), (8.75, 3.12, T), (8.75, 5.70, T)])
def drive4():
    (x, y), z = P['wheel'], P['zc']; casing(2.72, 1.98, 4.30, 5.60, 2.30, '252b2d', 'd3dad8'); cradle((x, z), 2.62, 2.05, 4.40, 5.52, OX, COAT, .97)
    m = bare(.55); [box(m, (x, y_, .40), (4.24, .06, .50)) for y_ in (4.385, 5.535)]; [box(m, (x+s*2.075, 4.96, .40), (.06, 1.20, .50)) for s in (-1, 1)]
    banded(.45, 2.65, 2.45, 5.35, .42, 2.55, 3.0, .42, OX, (1.25, 1.90), c=.07); tint(.9); m = bare(.75); box(m, (3.32, 4.95, .88), (1.50, .44, .38)); far() or [box(m, (q, 4.95, .88), (.07, .56, .50)) for q in (2.70, 3.92)]
    with spot((x, 5.58, z), 'Y'): bright([(0, .60), (.09, .60)], None, .8, 28)
    if near(): manhole((1.55, 3.4, 2.98), UP, .28); junction((.45, 4.6, 2.2), (-1, 0, 0), 0, .5); tint(.55, DARK_); [box(PAINT, (1.55, 2.49, .55+.08*i), (1.0, .05, .035)) for i in range(5)]


# ------------------------------------------------------------------ pistons
def crank(y0, y1, z1):
    """The crankcase: a cast body with round covers on both sides, a railed deck on top and the ladder to it."""
    x0, x1 = 4.6, 7.4; tint(.74); loft(x0-.26, x1+.26, y0-.04, y1+.10, .12, [(T, 0), (.50, 0), (.50, .16)], CON, 'c4beb0', .72, None); soft(x0, x1, y0, y1, .28, [(.50, -.10), (.86, -.10), (.92, 0), (z1-.30, 0), (z1, .16)], COAT, OX, 1., None, .10, ('foot',))
    for y in P['rows']:
        for x, d in ((x0, (-1, 0, 0)), (x1, (1, 0, 0))):
            with spot((x, y, P['zc']), d): (dark if G == 2 else bare)(.85); m = METAL if G == 2 else ZINC; rev(m, [(-.05, 1.14), (.11, 1.14), (.14, 1.11), (.14, .16)], 40); near() and bolts(.15, 1.02, 18, .065)
    if not far():
        for x in (x0+.75, x1-.75):
            with spot((x, y0 if G == 2 else y1, 1.75), '-Y' if G == 2 else 'Y'): dark(.9) if G == 2 else bare(.85); m = METAL if G == 2 else ZINC; rev(m, [(0, .42), (.07, .42), (.10, .38), (.10, 0)], 24); near() and bolts(.105, .33, 10, .05)
    tint(1., '262928'); block(x0+.26, x1-.26, y0+.26, y1-.26, z1-.02, z1+.015, PAINT); a, b, c, d, z = x0+.24, x1-.24, y0+.24, y1-.24, z1
    if G == 2: q = 6.; fence([(q-.40, d, z), (a, d, z), (a, 9.05, z)]); fence([(a, 7.35, z), (a, c, z), (b, c, z), (b, 7.35, z)]); fence([(b, 9.05, z), (b, d, z), (q+.40, d, z)]); steps(q, y1+.24, .25, z+1.1, 'N', .24)
    else: q = 9.35; fence([(b, q+.40, z), (b, 10.12, z)]); fence([(b, 8.58, z), (b, q-.40, z)]); fence([(a, 8.58, z), (a, 10.12, z)]); fence([(a, 6.92, z), (a, c, z), (b, c, z), (b, 6.92, z)]); fence([(a, 11.78, z), (a, d, z), (b, d, z), (b, 11.78, z)]); steps(x1+.24, q, .50, z+1.1, 'E', .24)
def stage(x0, s, L, y, r, stay, end, foot_):
    """A piston lying along x: its cylinder from x0 outwards, the open yoke between it and the crankcase, a foot."""
    z = P['zc']; steel_ = G > 2; q = [(0, r*.30), (0, r*1.16), (.15, r*1.16), (.15, r*.97), (.33, r*.97), (.37, r*1.06), (L-.62, r*1.06), (L-.58, r*.97), (L-.47, r*.97), (L-.47, r*1.16), (L-.385, r*1.16), (L-.385, r*.9)]; h = [(L-.355, r*.9), (L-.355, r*1.16), (L-.27, r*1.16), (L-.27, r*.93), (L-.07, r*.74), (L, r*.44)]
    with spot((x0, y, z), (s, 0, 0)):
        if steel_: bright(q, None, .92, 48); bright(h, None, .92, 48); cover(L, r*.44, '7b7975')
        else: tint(1., OX); rev(COAT, q, 48); rev(COAT, h, 48); tint(.93, OX); disc(L, r*.44, 24, COAT)
        dark(.55); rev(METAL, [(L-.385, r*1.10), (L-.355, r*1.10)], 40); near() and (bolts(L-.25, r*1.05, 18, .075), bolts(.165, r*1.07, 18, .06))
        far() or [(dark(.85), rev(METAL, [(a-.04, r*1.05), (a-.04, r*1.10), (a+.04, r*1.10), (a+.04, r*1.05)], 40)) for a in (.55, L-.82)]
    n = 3 if r > 1 else 2; k = r*.15
    for i in range(n) if not far() else ():       # the caps over the valves, up on both flanks
        a = .52+k*1.35+(L-1.24-k*2.7)*(i/(n-1))
        for t in (48, 132):
            u = V((0, math.cos(math.radians(t)), math.sin(math.radians(t))))
            with spot(V((x0+s*a, y, z))+u*(r*1.05), u): dark(.8); rev(METAL, [(-.06, k), (.10, k), (.10, k*1.4), (.13, k*1.4), (.13, k)], 18); tint(.95, 'b9b6ae'); rev(ZINC, [(.13, k*1.36), (.19, k*1.36), (.20, k*1.28), (.20, 0)], 18); near() and bolts(.205, k*1.02, 6, .045)
    m = (dark if not steel_ else bare)(.8); m = METAL if not steel_ else ZINC; [tube(m, [(end, y+i*stay, z+j*stay), (x0+s*.05, y+i*stay, z+j*stay)], .10, 12) for i in (-1, 1) for j in (-1, 1)]
    dark(.75); box(METAL, ((end+x0)/2, y, z-.36), (abs(x0-end)+.10, .62, .12)); tint(.72); fx, fw, fd = foot_; block(fx-fw-.10, fx+fw+.10, y-fd-.10, y+fd+.10, T, .42, CON); m = dark(.85); zt = z-r*.96
    for i in (-1, 1): box(m, (fx, y+i*fd*.72, (.42+zt)/2), (fw*2, .16, zt-.42))
    box(m, (fx, y, zt-.10), (fw*2, fd*1.75, .44)); box(m, (fx, y, .46), (fw*2.3, fd*2.1, .08)); far() or box(m, (fx, y, 1.15), (fw*1.2, fd*1.3, .14))
def rod_(L):
    """The bright rod and the crosshead that slides on its guide."""
    def draw():
        tint(1., 'c9c6c0'); tube(ZINC, [(-L, 0, 0), (L, 0, 0)], .105, 14); dark(.95); box(METAL, (0, 0, -.02), (.32, .52, .52)); tint(.9, 'c9c6c0'); far() or [box(ZINC, (0, i*.27, 0), (.20, .05, .20)) for i in (-1, 1)]
    return draw
LARGE = dict(x0=3.6, s=-1, L=2.65, r=1.18, stay=.70, end=4.48); SMALL = dict(x0=8.35, s=1, L=2.6, r=.82, stay=.56, end=7.52)
def pistons():
    crank(6.35 if G == 2 else 6.30, 10.05 if G == 2 else 12.08, 4.55)
    for y in P['rows']: stage(y=y, foot_=(2.1 if G == 2 else 1.55, .26, .72), **LARGE); stage(y=y, foot_=(9.0, .20, .46), **SMALL)


# ------------------------------------------------------------------ snail shells of G4
def snail_(c, side, end, way, R, t0, t1, up):
    """A turbo stage on an axis along x. Air enters in the middle of its outer side and leaves on the tangent; the shell widens towards the way out, which is at the angle `end`."""
    c = V(c); n, k = (44, 18) if near() else (24, 12) if not far() else (14, 8); P_, C_ = [], []; q_ = lin(STEEL, .98)
    for i in range(n+1):
        a = end-way*math.tau*(1-i/n); t = t0+(t1-t0)*i/n; q = R+t*.55; u = V((0, math.cos(a), math.sin(a)))
        for j in range(k): b = math.tau*j/k; o = u*math.cos(b)+E*math.sin(b); P_.append(c+u*q+o*t); C_.append([min(1., x*shine(o)) for x in q_])
    faces(STAINLESS, P_, [((i*k+j, i*k+(j+1) % k, i*k+k+(j+1) % k, i*k+k+j) if way > 0 else (i*k+j, i*k+k+j, i*k+k+(j+1) % k, i*k+(j+1) % k)) for i in range(n) for j in range(k)], True, C_)
    u = V((0, math.cos(end), math.sin(end))); w = V((0, -math.sin(end), math.cos(end)))*way; o = c+u*(R+t1*.55); steel_tube([o-w*.03, o+w*up], t1, .3, .95)
    with spot(c, (side, 0, 0)):
        bright([(-.36, R+.04), (-.10, R+.12), (.10, R+.06), (.24, R*.80), (.36, .50), (.48, .42), (.86, .40)], None, .95, 48); far() or bright([(.10, R+.03), (.12, R+.09), (.18, R+.05), (.18, R*.9)], None, .8, 48); bright([(.76, .40), (.76, .55), (.84, .55), (.84, .40)], None, .8, 32); near() and (bolts(.19, R*.97, 22, .055), bolts(.85, .48, 10, .05))
    with spot(c, (-side, 0, 0)): bright([(-.36, .2), (.30, R+.02), (.34, R-.05), (.52, R*.70), (.60, .68), (1.02, .68)], None, .85, 40)
    return o+w*up
WEST, EAST_ = 2.95, 9.10
def turbo():
    """Two long hulls in one, each with a fast motor on magnetic bearings, and a snail shell at both ends of either shaft."""
    x0, x1, y0, y1 = 4.1, 7.9, 5.78, 12.32; banded(x0, x1, y0, y1, .7, 4.65, 5.2, .5, OX, (2.55, 3.5), c=.08); z = P['zc']-.2
    for y in P['rows']:
        for x, d in ((x0, (-1, 0, 0)), (x1, (1, 0, 0))):
            with spot((x, y, z), d): bright([(-.05, 1.08), (.12, 1.08), (.16, 1.03), (.30, .80), (.36, .66)], None, .9, 40); near() and bolts(.13, .96, 18, .065)
        snail_((WEST, y, z), -1, math.pi, -1, .90, .14, .45, 1.); snail_((EAST_, y, z), 1, 0., -1, .94, .14, .42, 1.); tint(.72); block(WEST-.55, WEST+.55, y-.85, y+.85, T, .40, CON); block(EAST_-.75, EAST_+.75, y-.80, y+.80, T, .30, CON); m = bare(.72)
        for i in (-1, 1): box(m, (WEST, y+i*.62, .95), (.34, .18, 1.12)); box(m, (EAST_+i*.55, y, .92), (.16, .44, 1.26))
        box(m, (WEST, y, 1.42), (.40, 1.42, .22)); box(m, (EAST_, y, 1.49), (1.26, .48, .20))
        far() or manhole((6., y, 5.19), UP, .34)
    if near():
        junction((x0+.02, 9.3, 4.25), (-1, 0, 0), 1, .55)


# ------------------------------------------------------------------ coolers, tanks and dryers
def lying(x0, x1, y, z, r, kind, ends=.26):
    """A lying drum with a bolted flat cover at each end. `kind` is lag (aluminium sheets with rolled laps), steel or paint."""
    L = x1-x0; e = random.Random(round(y*10)); a, b = ends+.20, L-ends-.20
    with spot((x0, y, z), 'X'):
        if kind == 'lag':
            n = max(3, round((b-a)/.95)); W_ = (b-a)/n
            for i in range(n): bright([(a+W_*i, r+(.010 if i % 2 else 0)), (a+W_*(i+1), r+(.010 if i % 2 else 0))], 'cfd0d0', e.uniform(.95, 1.08), 48); far() or (i and bright([(a+W_*i-.03, r), (a+W_*i-.02, r+.026), (a+W_*i+.02, r+.026), (a+W_*i+.03, r)], 'd6d6d4', 1.1, 48)); near() and (tint(.75, 'b9babb'), [box(ZINC, polar(r+.012, .9+.25*q, a+W_*i), (.03, .03, .03)) for q in range(5)])
        elif kind == 'steel': bright([(a, r), (b, r)], None, 1., 48); far() or [bright([(q-.02, r), (q-.015, r+.012), (q+.015, r+.012), (q+.02, r)], None, .8, 48) for q in (a+(b-a)/3, a+2*(b-a)/3)]
        else: c = lin(OX); smooth(COAT, [(a, r), (b, r)], 56, lambda t, out, up: c, .25); far() or [(tint(.90, OX), rev(COAT, [(q-.02, r), (q-.015, r+.012), (q+.015, r+.012), (q+.02, r)], 48)) for q in (a+(b-a)/3, a+2*(b-a)/3)]
        for at, s in ((0, 1), (L, -1)):
            pr = [(at+s*q, k) for q, k in ((ends+.20, r), (ends+.20, r*1.13), (ends+.115, r*1.13), (ends+.115, r*.9))]; hd = [(at+s*q, k) for q, k in ((ends+.085, r*.9), (ends+.085, r*1.13), (ends, r*1.13), (ends, r*.99), (.05, r*.97), (0, r*.90))]
            order = lambda Q: Q if Q[0][0] <= Q[-1][0] else Q[::-1]
            if kind == 'paint': tint(.98, OX); rev(COAT, order(pr), 48); rev(COAT, order(hd), 48); disc(at, r*.90, 48, COAT, -s)
            else: bright(order(pr), None, .85, 48); bright(order(hd), None, .85, 48); cover(at, r*.90, '8a8884', None, 0, -s)
            dark(.5); rev(METAL, [(at+min(s*(ends+.085), s*(ends+.115)), r*1.08), (at+max(s*(ends+.085), s*(ends+.115)), r*1.08)], 40)
            if near(): bolts(at+s*(ends+.22), r*1.075, 22, .06); bolts(at+s*(ends-.02), r*1.075, 22, .06); bolts(at-s*.015, r*.74, 14, .055)
def seat(x, y, z, r, z0, w=.16):
    """A box column under a drum, its top cut to the drum's round."""
    m = dark(.9) if G < 4 else bare(.75); zt = z-r*.62; box(m, (x, y, (z0+zt)/2), (w*2, r*1.5, zt-z0)); box(m, (x, y, z0+.04), (w*2.8, r*1.7, .08)); box(m, (x, y, zt), (w*2.4, r*1.9, .14))
    if not far(): [box(m, (x, y+s*r*.78, zt+.14), (w*2.2, .16, .30)) for s in (-1, 1)]
def coolers():
    zi = P['zi']
    if G < 4:
        r = .82 if G == 2 else .80
        for i, y in enumerate(P['rows']): lying(1.2, 10.9, y, zi, r, 'lag' if G == 2 else ('paint', 'steel')[i]); [seat(x, y, zi, r, 4.55) for x in (5.05, 6.95)]; relief((6., y, zi+r)); dial((3.6, y, zi+r-.02)); G > 2 and dial((8.2, y, zi+r-.02))
    else:
        for i, y in enumerate(P['rows']): y -= 1.15; lying(1.75, 9.6, y, zi, .85, ('paint', 'steel')[i]); [seat(x, y, zi, .85, 5.19) for x in (4.95, 7.05)]; relief((6., y, zi+.85)); dial((4.2, y, zi+.83))
def tank():
    """The air tank: it evens out the strokes."""
    if G == 2: c = (9.95, 14.6); r, z1, z = 1.42, 9.3, 8.7; top = upright(c, r, z1, OX, .46, .11, 4, (3.4, 6.0), None, 5)
    else:
        c = (9.90, 15.35); r, z1, z = 1.50, 9.8, 9.2; top = upright(c, r, z1, STEELP, .46, .11, 3, (), None, 5)
        with here(*c): wall(r+.035, 3.0, 8.2, OX, 3, 8, None, 60); tint(.9, OX); [rev(COAT, [(q-.03, r-.01), (q-.03, r+.06), (q+.03, r+.06), (q+.03, r-.01)], 48) for q in (3.0, 8.2)]
    a = math.radians(-118); R = r+.56; con.walk(c, r+.03, R, z, (a,), arms=[a+.5+math.tau*i/7 for i in range(7)], shell=r); con.rung_way(c, R, a, (z,), r, False)
    m = dark(.8); far() or [bar(m, polar(r-.03, t, z-.95)+V((*c, 0)), polar(R-.15, t, z-.16)+V((*c, 0)), .08) for t in [a+.5+math.tau*i/7 for i in range(7)]]
    relief((*c, top)); far() or manhole((c[0]+r*math.cos(-.62)*.99, c[1]+r*math.sin(-.62)*.99, 1.95), (math.cos(-.62), math.sin(-.62), 0), .30)
TWO = ((9.70, 14.35), (9.70, 16.65))
def towers4():
    """Two slim tanks with one walkway."""
    r, z1, z = .88, 10.9, 9.75
    for i, c in enumerate(TWO):
        top = upright(c, r, z1, STEELP, .50, .11, 3, (), None, 5+i, 44)
        with here(*c): wall(r+.035, 2.7, 9.0, OX, 3, 8+i, None, 48); tint(.9, OX); [rev(COAT, [(q-.03, r-.01), (q-.03, r+.06), (q+.03, r+.06), (q+.03, r-.01)], 44) for q in (2.7, 9.0)]; bright([(z-.30, r), (z-.30, r+.07), (z-.12, r+.07)], None, .8, 44)
        relief((*c, top)); far() or manhole((c[0]+r*.985, c[1], 1.95) if i else (c[0]+r*.70, c[1]-r*.70, 1.95), (1, 0, 0) if i else (.7, -.7, 0), .26)
    x0, x1, y0, y1 = 8.70, 11.10, 13.10, 17.90; L = corners(x0, x1, y0, y1, .85); tint(1., '4b5153'); n = 8
    for zz, up in ((z, 1), (z-.07, -1)): faces(PAINT, [(*p, zz) for p in L], [tuple(range(8)) if up > 0 else tuple(range(8))[::-1]])
    m = bare(.8); [bar(m, (*a, z-.10), (*b, z-.10), .06, .24) for a, b in zip(L, L[1:]+L[:1])]; far() or [bar(m, (c[0]+sx*(r-.05), c[1]+sy*.5, z-.18), (c[0]+sx*(r+.02 if sx < 0 else 1.32), c[1]+sy*.5, z-.18), .08, .14) for c in TWO for sx in (-1, 1) for sy in (-1, 1)]
    if near(): tint(.55, '3a4042'); [faces(PAINT, [(x-.012, y0+.3, z+.006), (x+.012, y0+.3, z+.006), (x+.012, y1-.3, z+.006), (x-.012, y1-.3, z+.006)], [(0, 1, 2, 3)]) for x in (x0+.6*i for i in range(1, 4))]
    i = .06; q = corners(x0+i, x1-i, y0+i, y1-i, .85); y = 15.5; fence([(*p, z) for p in ((x1-i, y+.40), *q[3:], *q[:3], (x1-i, y-.40))]); steps(x1+.15, y, T, z+1.1, 'E', .15, True, at=[z-.12])
BOTTLES = ((10.35, 1.5), (10.35, 4.45)); SPLIT = 3.42       # where the air from the tank divides between them
def dryers():
    """Two bottles that take the last water out of the air, one at work while the other dries. The four valves that change them over sit in the pipes below and above."""
    r, z1 = (.52, 3.35) if G == 2 else (.54, 3.75); hue = OX if G == 2 else STEELP; m = METAL
    for i, c in enumerate(BOTTLES):
        with here(*c):
            q = [(1.02, .14), (1.06, r*.55), (1.16, r*.88), (1.32, r)]
            if G == 2: tint(.92, OX); rev(COAT, q, 28)
            else: bright(q, None, .7, 32)
            wall(r, 1.32, z1, hue, 2, 3+i, None, 32); top = dome(r, z1, r*.52, .10, hue, 32); dark(.9); [rev(m, [(z-.04, r-.01), (z-.04, r+.035), (z+.04, r+.035), (z+.04, r-.01)], 28) for z in (1.42, z1-.10)]
            for a in (math.pi/4+math.pi/2*j for j in range(4)): dark(.85); bar(m, polar(r-.03, a, T), polar(r-.03, a, 1.75), .085); far() or box(m, polar(r-.03, a, T+.025), (.22, .22, .05)); near() and math.cos(a)*math.cos(a+math.pi/2) > 0 and bar(m, polar(r-.03, a, .62), polar(r-.03, a+math.pi/2, .62), .04)
    zt = top+.42; x = BOTTLES[0][0]; q = .115; ya, yb = BOTTLES[0][1], BOTTLES[1][1]; low = .60; hue = STEELP; w = P['air']
    run([(x, ya, top-.06), (x, ya, zt), (x, yb, zt), (x, yb, top-.06)], q, hue, bend=.22); run([(x, ya, 1.06), (x, ya, low), (x, yb, low), (x, yb, 1.06)], q, hue, bend=.20, ends=(False, False))
    run([(x, 3., zt-.05), (x, 3., AIR), (12-.70, 3., AIR)], w, hue, (False, False), .34); tees([((x, 3., zt), (0, 0, -1))], w); port_at('E', 3., w, hue, AIR); post(11.45, 3., AIR, w)
    for y in (2.25, 3.72): changeover((x, y, zt), (0, 1, 0), q)
    for y, side in ((2.45, 1), (3.79, -1)): changeover((x, y, low), (0, 1, 0), q, False, side)
def changeover(p, d, r, up=True, side=1):
    """A valve that a small drive turns: body, teal drive, on top of the pipe or, close to the ground, beside it."""
    p = V(p); [collar(p+V(d)*k, d, r, STEELP, 1.55, .035) for k in (-.15, .15)]
    with spot(p, d): dark(.95); rev(METAL, [(-.13, r*1.05), (-.09, r*1.5), (.09, r*1.5), (.13, r*1.05)], 16)
    if far(): return
    o = UP if up else V((side, 0, 0)); tint(.6, STEELP); bar(ZINC, p+o*r, p+o*(r+.20), .06); tint(1., TEALP); q = p+o*(r+.29); box(PAINT, q, (.20, .30, .18) if up else (.18, .30, .20)); near() and (tint(1., 'd8d5cc'), box(PAINT, q+(V((0, 0, .10)) if up else o*.10), (.09, .09, .03) if up else (.03, .09, .09)))
changeover = liquid.fitting(changeover)
def dryers4():
    banded(9.75, 11.45, .70, 4.80, .36, 1.70, 2.05, .33, OX, (.62, 1.10), c=.07); x = 10.6
    for y in (1.65, 2.75, 3.85):
        with here(x, y): bright([(2.02, .30), (2.26, .30), (2.30, .27), (2.30, .22), (2.34, .20)], None, .9, 28); cover(2.34, .20, '8a8884'); near() and bolts(2.305, .245, 8, .04)
    with spot((11.45, 3., AIR), 'X'): bright([(-.03, .40), (.05, .40), (.07, .36), (.07, .20)], None, .8, 28); near() and bolts(.075, .31, 8, .05)
    w = P['air']; pipe([(11.45, 3., AIR), (11.42, 3., AIR)][::-1], w, STEELP, ends=False); port_at('E', 3., w, STEELP, AIR, .56)
    if near(): manhole((9.75, 3.2, 1.42), (-1, 0, 0), .20); junction((9.75, 1.7, 1.52), (-1, 0, 0), 1, .35); dial((x, .98, 1.93))


# ------------------------------------------------------------------ what runs along the front edge
def oil():
    """G2: the oil set that keeps the bearings and the rods wet: tank, small teal pump, two filters."""
    x0, x1, y0, y1 = .45, 2.30, .40, 1.45; dark(.8); block(x0-.05, x1+.05, y0-.05, y1+.05, T, .30, METAL); soft(x0, x1, y0, y1, .05, [(.30, 0), (1.08, 0), (1.14, .04)], COAT, OX, .98, None, .05, ('foot',)); motor_up((x0+.38, .92), 1.14, .19, .56, TEALP)
    for x in (x0+.92, x0+1.32):
        with here(x, .92): bright([(1.12, .13), (1.62, .13), (1.66, .16), (1.72, .16), (1.74, .10)], None, .85, 20); cover(1.74, .10, '7b7975')
    if not far(): tint(.75, STEELP); tube(ZINC, [(x0+.92, .84, 1.50), (x0+.92, .66, 1.50), (x0+1.32, .66, 1.50), (x0+1.32, .84, 1.50)], .04, 8, .08); near() and manhole((x0+1.60, .75, 1.13), UP, .13); plate((1.05, y0, .75), (0, -1, 0), .5, .3, .03)
    q = .05; v = 3.93; pipe([(1.77, 1.44, .80), (1.77, 1.74, .80), (1.77, 1.74, .22), (2.40, 1.74, .22), (2.40, v, .22), (4.92, v, .22), (4.92, v, 3.), (5.56, v, 3.)], q, STEELP, bend=.12, ends=False)
def coolant():
    """Coolant from the front edge through its pump into the front drum, on to the second one, and warm into the spray of the finned block."""
    q = .15; h = STEELP; zi = P['zi']; r = {2: .82, 3: .80, 4: .85}[G]; y0 = P['rows'][0]-(1.15 if G == 4 else 0); port_at('S', 7., q, h, LOW)
    if G == 2:
        k = .8; x = 5.56; y = 1.5; zz = LOW-.98*k; feed_pump(x, y, k, TEALP, -math.pi/2, zz); dark(.7); block(x-1.52*k, x+1.50*k, y-.50*k, y+.50*k, T, .28, METAL); run([(7., .68, LOW), (7., y, LOW), (x+1.42*k, y, LOW)], q, h, bend=.22, ends=(False, True)); a = x+.95*k; zo = 1.62*k+zz
        run([(a, y, zo-.03), (a, y, 1.62), (9.22, y, 1.62), (9.22, 6.30, 1.62), (9.22, 6.30, zi), (9.22, y0-r+.03, zi)], q, h, bend=.30); [post(9.22, u, 1.62, q) for u in (2.9, 5.2)]; valve((7.7, y, 1.62), UP, q, .30); post(8.5, y, 1.62, q); far() or joints([((9.22, 6.30, 4.3), UP), ((9.22, 4.1, 1.62), (0, 1, 0))], q, h)
    else:
        x = 9.24 if G == 3 else 9.15; yb = {3: 2.62, 4: 2.95}[G]; yc = {3: 6.05, 4: 4.98}[G]; pipe([(7., .68, LOW), (7., yb, LOW), (7.55, yb, LOW)], q, h, bend=.30, ends=False); inline_pump((7.95, yb, LOW), (1, 0, 0), .72, TEALP); run([(8.35, yb, LOW), (x, yb, LOW), (x, yc, LOW), (x, yc, zi), (x, y0-r+.03, zi)], q, h, bend=.30, ends=(False, True)); valve((x, (yb+yc)/2+.2, LOW), UP, q, .30); far() or joints([((x, yc, 2.2), UP), ((x, yc, 4.6), UP)], q, h)
        y1 = P['rows'][1]-(1.15 if G == 4 else 0); xl = 8.55 if G == 3 else 8.40; run([(xl, y0+r-.03, zi), (xl, y1-r+.03, zi)], q, h)
    X0, X1, Y0, Y1 = P['block']; yw = (y0 if G == 2 else y1)+r-.03; x = 3.95; zp = P['pipe']-.0
    cap_plate((x, Y0, zi if G == 2 else zp), (0, -1, 0), q); L = [(x, yw, zi), (x, Y0-.15, zi)] if G == 2 else [(x, yw, zi), (x, 12.30, zi), (x, 12.30, zp), (x, Y0-.15, zp)]
    if G == 2: L = [(x, yw, zi), (x, 10.6, zi), (x, 10.6, zp), (x, Y0-.15, zp)] if zp-zi > .5 else [(x, yw, zi), (x, Y0-.15, zi)]
    run(L, q, h, bend=.26)
HEATER = (3.30, 8.40, 1.75, 1.62, .44)
def co2():
    """From G3: carbon dioxide in at the west edge, a pump with three plungers, the drum where steam heats it, and out at the front."""
    x0, x1, y, z, r = HEATER; h = STEELP; q = .16; w = .20; port_at('W', 1., w, h, PORT, .45)
    if G == 3:
        dark(.8); block(.70, 2.80, .45, 1.55, T, .32, METAL); soft(.75, 2.75, .50, 1.50, .06, [(.32, 0), (1.22, 0), (1.30, .05)], COAT, OX, .98, None, .05, ('foot',)); pipe([(.44, 1., PORT), (.78, 1., PORT)], w, h, ends=False)
        for x in (1.10, 1.62, 2.14):
            with here(x, 1.): bright([(1.28, .17), (1.72, .17), (1.76, .21), (1.86, .21), (1.88, .17)], None, .85, 24); cover(1.88, .17, '4c4e4e')
        far() or (tint(.75, STEELP), tube(ZINC, [(1.10, 1.20, 1.60), (1.10, 1.34, 1.60), (2.14, 1.34, 1.60), (2.14, 1.20, 1.60)], .05, 8, .10), tube(ZINC, [(1.62, 1.18, 1.60), (1.62, 1.34, 1.60)], .05, 8)); a = 2.75; near() and (plate((1.75, .50, .8), (0, -1, 0), .55, .32, .03), dial((2.48, .75, 1.26)))
    else:
        banded(.60, 2.90, .42, 2.02, .34, 1.62, 1.95, .32, OX, (.72, 1.16), c=.07); a = 2.90; pipe([(.44, 1., PORT), (.63, 1., PORT)], w, h, ends=False); near() and (manhole((1.75, 1.22, 1.93), UP, .24), dial((2.45, .85, 1.90)))
        with spot((.60, 1., PORT), '-X'): bright([(-.02, .34), (.04, .34), (.05, .20)], None, .8, 24)
    ya = 1.28; run([(a-.03, ya, 1.0), (a+.22, ya, 1.0), (a+.22, y, 1.0), (a+.22, y, z), (x0+.02, y, z)], .10, h, bend=.13, ends=(True, False)) if a+.22 < x0 else None
    lying(x0, x1, y, z, r, 'steel', .16); m = dark(.85) if G < 4 else bare(.75)
    for x in (4.15, 7.55): box(m, (x, y, (T+z-r*.7)/2+.06), (.20, .52, z-r*.7-T)); box(m, (x, y, z-r*.86), (.26, .74, .20)); box(m, (x, y, T+.03), (.40, .80, .06))
    relief((6.45, y, z+r-.02), -.6); dial((5.4, y, z+r-.02)); port_at('S', 5., w, h, AIR); run([(5., .68, AIR), (5., y, AIR), (5., y, z-r+.04)], w, h, (False, False), .30); valve((5., .95, AIR), UP, w, .32)
    pipe([(7., y, z-r+.04), (7., y, LOW+.13)], .05, STEELP, ends=False)         # what the steam turns into drains through a trap into the coolant pipe below
    with here(7., y): bright([(.90, .05), (.92, .10), (1.06, .10), (1.08, .05)], None, .7, 16)
    run([(x1-.03, y, z), (9., y, z), (9., y, LOW), (9., .68, LOW)], q, h, (True, False), .22); port_at('S', 9., q, h, LOW); quarter((9., .95, LOW), (0, -1, 0), q)
def quarter(p, d, r): con.quarter_turn(p, d, r)


# ------------------------------------------------------------------ the air's own pipes
def air():
    h = STEELP; zc, zi = P['zc'], P['zi']; Y = P['rows']; X0, X1, Y0, Y1 = P['block']; zp = P['pipe']; y0 = P['house'][2]; line = P['line']; w = P['air']; xi = {2: 6.35, 3: 6.20, 4: 6.0}[G]      # xi: where the pressed air enters the finned block
    if G < 4:
        for y in Y: run([(2.15, y, zc+1.20), (2.15, y, zi-.76)], .42, h if G > 2 else OX); run([(9.75, y, zi-.76), (9.75, y, zc+.84)], .32, h if G > 2 else OX)
    if G == 2:
        run([(2.15, 12.43, zc), (2.15, 9.40, zc)], .50, h); far() or joints([((2.15, 10.95, zc), (0, 1, 0))], .50, h); q = .24; L = [(9.90, 8.2, 2.16), (9.90, 8.2, .82), (9.90, 11.55, .82), (xi, 11.55, .82), (xi, 11.55, zp), (xi, Y0-.15, zp)]; run(L, q, h, bend=.42); cap_plate((xi, Y0, zp), (0, -1, 0), q); post(8.3, 11.55, .82, q); post(9.90, 10.0, .82, q); far() or joints([((xi, 11.55, 2.6), UP), ((xi, 11.55, 4.9), UP), ((9.2, 11.55, .82), (1, 0, 0))], q, h)
        tx, ty, tr = 9.95, 14.6, 1.42
    elif G == 3:
        run([(2.60, 12.98, .95), (2.60, Y[0], .95), (2.60, Y[0], 1.80)], .40, h, bend=.60); run([(2.60, Y[1], .95), (2.60, Y[1], 1.80)], .36, h, (False, True)); tees([((2.60, Y[1], 1.27), UP)], .34); [post(2.60, y, .95, .40) for y in (9.0, 12.2)]
        q = .24; L = [(9.90, Y[0], 2.16), (9.90, Y[0], .82), (9.90, 12.50, .82), (9.90, 12.50, 2.35), (7.95, 12.50, 2.35), (7.95, 12.50, zp), (xi, 12.50, zp), (xi, Y0-.15, zp)]; run(L, q, h, bend=.42); run([(9.90, Y[1], .82), (9.90, Y[1], 2.16)], q, h, (False, True)); tees([((9.90, Y[1], .82), UP)], q); cap_plate((xi, Y0, zp), (0, -1, 0), q); [post(9.90, y, .82, q) for y in (9.3, 12.0)]; far() or joints([((7.95, 12.50, z), UP) for z in (2.8, 5.4)], q, h)
        tx, ty, tr = 9.90, 15.35, 1.50
    else:
        z = zc-.2; xw = 1.38
        run([(xw, 12.98, .95), (xw, Y[0], .95), (xw, Y[0], z), (WEST-.82, Y[0], z)], .39, h, bend=.52); run([(xw, Y[1], .95), (xw, Y[1], z), (WEST-.82, Y[1], z)], .37, h, (False, True), bend=.52); tees([((xw, Y[1], .98), UP)], .37); [post(xw, y, .95, .39) for y in (9.3, 12.3)]
        for y in Y:
            yd = y-1.15; run([(WEST, y-.90-.45*.55, z+.97), (WEST, y-.90-.45*.55, zi-.80)], .45, h); run([(9.55, yd, zi), (10.95, yd, zi), (10.95, y, zi), (10.95, y, z), (EAST_+.82, y, z)], .36, h, bend=.50); far() or joints([((10.95, y, 4.9), UP)], .36, h)
        q = .28; yo = .94+.42*.55; ys = Y[0]+yo; run([(EAST_, ys, z-.97), (EAST_, ys, .80), (EAST_, 12.62, .80), (8.35, 12.62, .80), (8.35, 12.62, zp), (xi, 12.62, zp), (xi, Y0-.15, zp)], q, h, bend=.40); run([(EAST_, Y[1]+yo, .80), (EAST_, Y[1]+yo, z-.97)], q, h, (False, True)); cap_plate((xi, Y0, zp), (0, -1, 0), q); far() or joints([((8.35, 12.62, z_), UP) for z_ in (2.8, 5.6)], q, h)
        tx, ty, tr = TWO[0][0], TWO[0][1], .88+.035
    cap_plate((X1, ty, zp), (1, 0, 0), .24); run([(X1+.15, ty, zp), (tx-tr+.03, ty, zp)], .24, h)
    if G < 4: run([(tx, ty-tr+.03, line), (tx, 12.35 if G == 2 else 13.05, line), (11.55, 12.35 if G == 2 else 13.05, line), (11.55, SPLIT, line), (11.55, SPLIT, .60), (BOTTLES[0][0], SPLIT, .60)], w, h, (True, False), .30); tees([((BOTTLES[0][0], SPLIT, .60), E)], w); [post(11.55, y, line, w) for y in (5.6, 8.8, 11.6)]; far() or joints([((11.55, y, line), (0, 1, 0)) for y in (7.2, 10.2)], w, h)
    else:
        run([(tx+.85, ty, line), (11.58, ty, line), (11.58, 5.35, line), (10.6, 5.35, line), (10.6, 5.35, 1.4), (10.6, 4.77, 1.4)], w, h, bend=.38); [post(11.58, y, line, w) for y in (6.4, 9.6, 12.8)]; far() or joints([((11.58, y, line), (0, 1, 0)) for y in (8.0, 11.2)], w, h); a, b = TWO; run([(tx, a[1]+.85, 1.65), (tx, b[1]-.85, 1.65)], .24, h, (False, False)); far() or joints([((tx, 15.5, 1.65), (0, 1, 0))], .24, h)


# ------------------------------------------------------------------ electricity and the slab
def electric():
    """The switch cabinet at the west edge and the cables from it."""
    x1 = .86 if G < 4 else .68; y0, y1 = (6.32, 7.62) if G < 4 else (6.10, 7.30); tint(.72); block(.03, x1+.08, y0-.06, y1+.06, T, .28, CON); soft(.06, x1, y0, y1, .05, [(.28, 0), (2.22, 0), (2.30, .06)], COAT, OX, .97, None, .04, ('foot',)); yp = 7.
    dark(.9); box(METAL, (.045, yp, AIR), (.07, .52, .44)); tint(.25); [box(BLACK, (.012, yp+.15*i, AIR), (.024, .10, .24)) for i in (-1, 0, 1)]
    if far(): return
    n = 2; w = (y1-y0)/n
    for i in range(n):
        a = y0+w*i; tint(1.0, OX); box(COAT, (x1+.012, a+w/2, 1.28), (.03, w-.07, 1.80)); tint(.45, DARK_); box(PAINT, (x1+.045, a+w-.12, 1.30), (.04, .045, .24)); near() and [box(PAINT, (x1+.03, a+w/2, q+.06*j), (.02, w*.55, .028)) for q in (.55,) for j in range(5)]
    tint(1., '1c2326'); box(COAT, (x1+.03, y0+w*.45, 1.80), (.02, .30, .20)); tint(1.05, YELLOW); near() and box(PAINT, (x1+.03, y0+w*1.45, 1.80), (.015, .16, .16))
    if G < 4:           # a tray on low feet to the motor's terminal box
        ye = 3.4; x = .42; m = bare(.62); bar(m, (x, y0+.02, .62), (x, ye, .62), .26, .05); [bar(m, (x, q, T), (x, q, .60), .07) for q in (4.1, 5.4)]; [wire([(x+o, y0+.02, .67), (x+o, ye+.25, .67), (x+o, ye, .74), (x+.18+o, ye-.02, .98)], .032) for o in (-.07, 0., .07)]
    else: m = bare(.62); bar(m, (.40, y0+.02, .42), (.40, 5.34, .42), .24, .05); [wire([(.40+o, y0+.02, .47), (.40+o, 5.34, .47)], .032) for o in (-.06, .06)]
def slab(): ground([((6., 4.9), 2.6, .45), ((2.1, 8.2), 1.6, .4), ((9.6, 8.2), 1.6, .4), ((7., 1.4), 1.2, .45), ((10.35, 3.), 1.8, .35), ((9.9, 12.3), 1.5, .3), ((1.4, 3.), 1.6, .4)])
def lights():
    x0, x1, y0, y1 = P['house']; z = P['zb']; lamp(x0+.25, y0+.25, z+.01, 1.9); lamp(x1-.25, y0+.25, z+.01, 1.9) if P['climb'] > y0+1.2 else None
def finishes_():
    """The panes are clear and only dimly shiny, so that they never flare white; paler sheets give them a little sky."""
    for name, colour, alpha, rough in ((CLEAR, (.20, .30, .34), .08, .55), (SKYLIGHT, (.55, .64, .68), .12, .50)):
        m = drumkit.material(name, colour); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alpha; b.inputs['Roughness'].default_value = rough; m.surface_render_method = 'BLENDED'


def main(grade=2):
    plot(globals(), grade, 12., 18.); con.plot(vars(con), grade, 12., 18.); globals()['G'] = grade; P.clear(); P.update(SIZES[grade]); x0, x1, y0, y1 = P['house']; P['block'] = (x0+.65, x1-.65, y0+.6, y1-.6); P['air'] = .18
    globals().update(OX={2: 'b4ac9b', 3: 'b4b1a8', 4: 'b1aca1'}[grade], DARK_={2: '41474a', 3: '383d3f', 4: '3a3f41'}[grade], CARBON_=CARBON, CORNER={1: 'cabcaa', 5: 'c4b6a4'})     # these two cut corners get neither sun nor fill light and would turn green
    marks = {'Port_electricity_in': (0, 7., AIR), 'Port_air_out': (12., 3., AIR), 'Port_coolant_in': (7., 0, LOW)}
    if grade > 2: marks.update(Port_gas_in=(0, 1., PORT), Port_heat_in=(5., 0, AIR), Port_supercritical_out=(9., 0, LOW))
    tower = [house, block_, funnel, mouth_]
    draws = {2: [slab, *tower, drive2, belts, pistons, coolers, tank, dryers, oil, coolant, air, electric, lights], 3: [slab, *tower, drive3, pistons, coolers, tank, dryers, co2, coolant, air, electric, lights], 4: [slab, *tower, drive4, turbo, coolers, towers4, dryers4, co2, coolant, air, electric, lights]}[grade]
    (x, y), z = P['wheel'], P['zc']; moving = [('CompressorWheel', (x, y, z), (0, -1, 0), {2: wheel2, 3: wheel3, 4: wheel4}[grade])]+[(f'CompressorFan{i+1}', (*c, P['zt']+FAN_Z), None, fan_) for i, c in enumerate(fans())]
    if grade == 2: moving.append(('CompressorPulley', (MOTOR[0], y, MOTOR[1]), (0, -1, 0), pulley_))
    if grade < 4:
        for i, y in enumerate(P['rows']): moving += [(f'CompressorRodWest{i+1}', (4.04-i*THROW, y, z), None, rod_(.70)), (f'CompressorRodEast{i+1}', (7.93+i*THROW, y, z), None, rod_(.68))]      # the second row stands a quarter turn further
    finish('compressor', grade, draws, marks, P['top'], moving, finishes_)
if __name__ == '__main__': main()
