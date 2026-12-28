"""Shared shapes for chemical plants on a plot of any size. All of them come from modules the owner has approved, so a new plant that uses them
matches those in finish: the Liquid Reactors first of all, then the Gas Reactors, Reformers, Process Towers, Mixers and the salvage kit.

    from plant_kit import *
    plot(globals(), style=3, width=18., depth=12.)
    finish('contactor', 3, [ground, tower, pumps], {'Port_gas_in': (0, 9., PORT)}, top=18., moving=[('ContactorFan', (4., 5., 9.), None, fan)])

STYLE is the look, not the grade: 1 salvage of wood, brick and patched plate (Tech Levels 1 and 2), 2 clean painted and stainless steel (2 and 3),
3 a full modern plant (4), 4 cased and driverless (5 and up). It sets every colour below, so call `plot` before drawing and never write a hue by hand
if a name exists for it: BODY CREAM WHITE STEELP (stainless) GREYP DARKP FRAME TEALP BAND (purple) RAIL PIPEH SEAM; materials PAINT ZINC STAINLESS COAT CON IRON METAL WOOD.
In every drawing: x east, y north, z up, metres from the plot's south-west corner; T is the top of the slab; draw with near(), far() in mind.

Pipes      run(pts, r, hue) pipe with flanges at its ends · pipe(...) without · joints(places) · valve(p, away, r) · inline_pump(p, d) · feed_pump(x, y)
           port_at(edge, at, r, hue, z) the last piece at 'W' 'E' 'S' 'N' · into_ground · rack_(x0, x1, ys, z, pipes) · bore(p, d, r) where a pipe enters masonry
Vessels    column(c, r, h, hue, decks, a, band) upright with round walkways · drum_(p, L, r, hue) lying · standing(c, r, h, hue, seed, gate) tank · exchanger(p, L, r)
           upright(c, r, z1, hue) on a bolted skirt, from wall, lid and belt · top_condenser · hatch · nozzle · relief safety valve · bright(profile) polished shell
           smooth(m, profile, n, paint) any turned shape in one sheet · cover(z, r, hue) the flat round end of a motor, drum or tube
Access     gas.gallery round walkway · pillars round posts under it · ringrail · gas.way_up caged ladder on a walkway · ref.fence railing along points
           steps(x, y, z0, z1, side, hold) straight ladder; `hold` = (x, y, r) of a round wall, or one length for each upright, lets its brackets reach the wall
Drives     lantern stirrer drive in an open frame · coupling · motor_up · gas.snail fan housing · gas.pump
Cased      soft(...) body with bevelled corners · octo eight-sided · cased(...) low pump house · glazed(...) house with a band of glass one can look through · junction box
           roof_fans(x0, x1, y0, y1, z, nx, ny) the largest fans that stand inside a flat roof and apart; it returns the area of their blades
Steel      Polished steel is painted: `glow` gives a broad dark band and a narrow bright one towards the south and south-east, where the game's camera stands. Every shape
           above uses it, in a neutral grey (STEEL). plot() also puts the shapes of this file into the older builders, so their columns, drums and pipes get them.
Copper     copper_and_liquor(folder) in `prepare` paints and loads the pictures · copper(x0, x1, y0, y1, z0, z1) flat bar with bands and worn edges · copper_plate(x, y, z0, z1, w, t)
Liquid     liquor(x0, x1, y0, y1, z) the surface of an open basin, with swirls, dark along the walls
Further    wire(pts, r) a cable that stays in the middle and far versions · banded(...) cased body whose dark strip and frame lie in the wall · frame_posts(line, z0, z1)
           steel_cover(...) / steel_lid(...) flat covers of neutral brushed steel with bands · pillow(...) a lid with round corners and shoulders in one smooth sheet
Salvage    beam timber · brickwork · round_bricks · sheets coloured recovered plate · staves · strap · mended barrels as in liquid.product1 and liquid.feed_stand
"""
import argparse, math, random, sys
import bpy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import liquid_reactor_builder as liquid
from liquid_reactor_builder import *
gas, ref, towers = liquid.gas, liquid.ref, liquid.towers
EDGES = {'W': (-1, 0), 'E': (1, 0), 'S': (0, -1), 'N': (0, 1)}
SIZE = [18., 18.]


def plot(caller, style, width, depth):
    """Sets the size of the plot and the colours of a style, here and in the builder that asks."""
    SIZE[:] = [width, depth]; vars(liquid).update(W=width, DEPTH=depth); liquid.setup(style)
    for m in (liquid, gas, ref, towers):       # the older builders' files stay as they are; only their copies in memory get the shapes and greys of this one
        vars(m).update({k: f for k, f in SHAPES.items() if k in vars(m)}); vars(m).update({k: NEUTRAL[h] for k, h in vars(m).items() if isinstance(h, str) and h in NEUTRAL})
    towers.collar.__defaults__ = tuple(NEUTRAL.get(h, h) for h in towers.collar.__defaults__); ref.mirror = plates_; towers.stripe = stripe; liquid.collar = collar; towers.tube = old_tube if style == 1 else plain_tube
    names = ('G', 'PAINT', 'ZINC', 'PLUM', 'DARKP', 'STEELP', 'INOX', 'GREYP', 'FLANGE', 'RAIL', 'SEAM', 'BODY', 'CREAM', 'PIPEH', 'TEALP', 'BAND', 'IRONP', 'WHITE', 'METAL', 'FRAME', 'W')
    for v in (caller, globals()): v.update({n: vars(liquid)[n] for n in names})

# ------------------------------------------------------------------ polished steel
STEEL = 'b8b3af'
NEUTRAL = {'9da3a5': 'a09c98', '949a9c': '97938f', '8f9597': '96928e', 'b0b5b7': STEEL, 'b6bcbe': STEEL, 'a2a8aa': 'a5a29d', '8d9494': '93908b', '4a5256': '4c4e4e', '353b3e': '393a3a', '3c4245': '3f4040', '3d4245': '3f4040'}
def lobe(a, at, e): return max(0, math.cos(a-math.radians(at)))**e
def glow(a):
    """What upright steel throws back towards `a` (radians, 0 = east). The game looks from the south and south-east, so a broad dark band and a narrow bright one face that way."""
    light = .62+1.50*lobe(a, -50, 110)+.42*lobe(a, -126, 16)+.30*lobe(a, 14, 24)+.95*lobe(a, 49, 70)+1.05*lobe(a, 106, 16)+.45*lobe(a, 200, 20)
    return light*(1-.70*lobe(a, -84, 26))*(1-.62*lobe(a, -17, 30))*(1-.45*lobe(a, 152, 20))*(1-.4*lobe(a, 75, 60))
def shine(n):
    """What it throws back in any direction: a thin bright line along the upper side of what lies, a dark one below it."""
    up = n.z; over = .36+.46*max(0, up)**3+1.05*math.exp(-((up-.80)/.09)**2)+.20*math.exp(-((up-.28)/.13)**2)+.15*max(0, -up)**3
    return glow(math.atan2(n.y, n.x))*(1-abs(up))+over*abs(up)
def smooth(m, prof, n, paint, fine=.4):
    """A shape turned round the local z axis in one sheet, so that no rings show; only a fold of more than 40 degrees stays sharp. `prof` is a list of (z, r) and `paint(angle, out, up)`
    gives the colour for a normal that points `out` from the axis and `up` along it."""
    n = max(8, round(n*g.DETAIL[g.LOD][1])); A_ = [math.tau*i/n for i in range(n+1)]; P_ = [V((r, z)) for z, r in prof]; D_ = [(b-a).normalized() for a, b in zip(P_, P_[1:])]
    cuts = [0]+[i for i in range(1, len(D_)) if D_[i-1].angle(D_[i]) > .7]+[len(D_)]
    for lo, hi in zip(cuts, cuts[1:]):
        pts, cols, uvs = [], [], []
        for j in range(lo, hi+1):
            d = D_[max(lo, j-1)]+D_[min(hi-1, j)]; d.normalize(); r, z = P_[j]; along = z if abs(D_[lo].y) > .3 else r
            for a in A_: pts.append((r*math.cos(a), r*math.sin(a), z)); cols.append(paint(a, d.y, -d.x)); uvs.append((a*max(P_[lo].x, P_[hi].x)*fine, along*fine))
        faces(m, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(hi-lo) for i in range(n)], True, cols, uvs)
def bright(rings, hue=None, v=1., n=48, turn=0.):
    """A turned body of polished steel, standing or lying. `turn` is no longer used: the bands keep to the compass."""
    c = lin(hue or STEEL, v); at = PLACE[-1].to_3x3().normalized(); stands = abs(at.col[2].z) > .7
    def paint(a, out, up):
        u = (at @ V((math.cos(a)*out, math.sin(a)*out, up))).normalized(); s = 0.
        if stands: k = min(1, abs(up))**1.6; w = at @ V((math.cos(a), math.sin(a), 0)); s = glow(math.atan2(w.y, w.x))*(1-k)+(.62 if u.z > 0 else .30)*k
        else: s = shine(u)
        return [min(1., x*s) for x in c]
    smooth(STAINLESS, rings, n, paint)
def polished(prof, n=72, turn=0.): bright(prof, None, 1., n)
def polished_head(r, z0, rise, neck): prof = [(z0+rise*math.sin(e), r*math.cos(e)) for e in (math.acos(neck/r)*t/9 for t in range(10))]; bright(prof, None, 1., 80); return prof[-1][0]
def plates_(q, mid, z0, z1):
    """What a flat steel plate throws back, for reformer_builder.loft and soft: dark towards the south and east, bright on the corners between."""
    n = (PLACE[-1].to_3x3() @ (q[1]-q[0]).cross(q[2]-q[0])).normalized(); a = math.atan2(n.y, n.x); face = .66+.24*math.cos(4*(a+math.pi/4))+.12*math.cos(a+2.)
    if abs(n.z) > .2: return [(face*(1-abs(n.z))+.80*abs(n.z))*(1.02+.34*(p.z-z0)/max(.1, z1-z0)) for p in q]
    return [face*(.62+.80*max(0, min(1, ((p.z-z0)/max(.1, z1-z0)-.12)/.5))**1.6) for p in q]
def steel_tube(pts, r, bend, v=1.):
    """A smooth stainless pipe that mirrors its surroundings, bends included."""
    line = liquid.fillet(pts, bend, 6 if near() else 3 if not far() else 1); n = max(6, round((26 if r > .3 else 20 if r > .2 else 14 if r > .1 else 10)*(1. if near() else .6 if not far() else .45))); c = lin(STEEL, v); at = PLACE[-1].to_3x3()
    d = [(b-a).normalized() for a, b in zip(line, line[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]; x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K = [], []
    for p, t in zip(line, along):
        x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
        for i in range(n): a = math.tau*i/n; m = x*math.cos(a)+y*math.sin(a); P_.append(p+m*r); q = shine((at @ m).normalized()); K.append([min(1., q*z) for z in c])
    faces(STAINLESS, P_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(line)-1) for i in range(n)], True, K)
def collar(p, d, r, hue=None, wide=1.42, t=.07):
    hue = hue or liquid.SEAM
    if not liquid.steel(hue): return towers.collar(p, d, r, hue, wide, t)
    if far() or (r < .25 and not near()): return
    keep = TINT[:]
    with spot(p, d): tint(.50, STEEL); rev(STAINLESS, [(-t, r*.98), (-t, r*wide), (t, r*wide), (t, r*.98)], 20 if r > .2 else 16 if r > .12 else 12)
    TINT[:] = keep
collar = liquid.fitting(collar)


# ------------------------------------------------------------------ vessels, their ends and lids
def lid(prof, hue, n=60, v=1., m=None):
    """A painted lid in one smooth sheet; `prof` is a list of (z, r)."""
    q = lin(hue, v); smooth(m or COAT, prof, n, lambda a, out, up: [x*(.90+.10*max(0, up)) for x in q], .25)
def cover(z, r, hue=None, m=None, bars=0, up=1):
    """The flat round end of a motor, a drum or a tube, facing along the local z axis (`up`=-1: against it). One flat face: a turned one shines like a lamp. `bars` draws a fan's grille."""
    n = 24 if near() else 14 if not far() else 10; tint(1., hue or DARKP); L = tuple(range(n)); faces(m or PAINT, [polar(r, math.tau*i/n, z) for i in range(n)], [L if up > 0 else L[::-1]])
    if bars and near(): tint(.45, DARKP); [bar(PAINT, polar(r*.24, a, z+up*.006), polar(r*.94, a, z+up*.006), .022, .018) for a in (math.tau*i/bars for i in range(bars))]; tint(.8, DARKP); box(PAINT, (0, 0, z+up*.012), (r*.40, r*.40, .024))
def motor_up(c, z, r, L, hue):
    """An upright finned motor under a dark fan cover."""
    m = PAINT if hue != STEELP else ZINC
    with here(*c, z):
        tint(.9, hue); rev(m, [(0, r*1.2), (.07, r*1.2), (.09, r), (L, r)], 24); tint(.75, DARKP); rev(PAINT, [(L, r), (L, r*1.07), (L+.13, r*1.05), (L+.16, r*.98)], 24); cover(L+.16, r*.98, DARKP, None, 14)
        if far(): return
        tint(1., hue); [box(m, polar(r*1.05, a, L*.51), (r*.17, .035, L*.84), a) for a in (math.tau*i/(18 if near() else 9) for i in range(18 if near() else 9))]; tint(.7, hue); box(m, (r*1.12, 0, L*.35), (r*.5, r*.62, r*.7))
def exchanger(p, L, r, hue=STEELP, turn=0.):
    """A lying tube heat exchanger: a bright shell between two thick bolted heads with flat ends."""
    with spot(p, 'X'):
        bright([(.55, r), (L-.55, r)], None, 1.05, 40); far() or [bright([(z-.03, r), (z-.03, r+.03), (z+.03, r+.03), (z+.03, r)], None, .7, 32) for z in (L*.36, L*.64)]
        for a, s in ((0, 1), (L, -1)):
            q = [(a, r*.93), (a+s*.05, r*1.0), (a+s*.42, r*1.0)]; bright(q if s > 0 else q[::-1], None, .9, 32); cover(a, r*.93, '6f6e6b', None, 0, -s); near() and bolts(a-s*.02, r*.80, 16, .06)
            for o in (.40, .55): z = a+s*o; bright([(z-.06, r), (z-.06, r*1.20), (z+.06, r*1.20), (z+.06, r)], None, .8, 32)
            near() and bolts(a+s*.475, r*1.12, 20, .07)
def drum_(p, L, r, hue, feet=(.2, .8), v=.95, seed=1):
    """liquid_reactor_builder.drum_, but a steel one mirrors its surroundings from end to end."""
    if hue != STEELP: return liquid_drum(p, L, r, hue, feet, v, seed)
    h = r*.46; arc = [(h*(1-math.sin(t*math.pi/16)), r*math.cos(t*math.pi/16)) for t in range(9)]
    with spot(p, 'X'): bright([(z, max(.01, q)) for z, q in arc[::-1]]+[(L-z, max(.01, q)) for z, q in arc], None, 1., 40); far() or [bright([(z-.04, r), (z-.04, r*1.07+.03), (z+.04, r*1.07+.03), (z+.04, r)], None, .75, 32) for a in (h+.10, L-h-.10) for z in (a-.05, a+.05)]; near() and [bolts(a+.10, r*1.04+.015, round(r*14), .05) for a in (h+.10, L-h-.10)]
    [towers.saddle(p[0]+L*f, p[1], p[2], r, 'X') for f in feet]
def way_up(at, r, a, stops, cage=True, hold=None):
    """A ladder on the outside of the walkways whose edge has the radius `r`. The brackets to the shell of radius `hold` start inside it: beside the ladder's middle a round wall falls away."""
    gas_way_up(at, r, a, stops, cage, math.sqrt(hold*hold-.24*.24)-.03 if hold else None)
def stripe(R, z0, z1, hue, sides=72):
    """A painted band that lies 2 cm proud of its shell at every distance."""
    tint(1., hue); o = .02 if near() else .03; rev(PAINT, [(z0, R-.02), (z0, R+o), (z1, R+o), (z1, R-.02)], sides)
def old_tube(m, pts, r, n=12, bend=None, cap=True):
    """A pipe of recovered metal: chipped paint, brown where it is joined and along its underside. The picture runs along the pipe; projected from three sides, as before, its chips became squares."""
    if m != PAINT: return plain_tube(m, pts, r, n, bend)
    line = liquid.fillet([V(p) for p in pts], bend or r*2.2, 6 if near() else 3 if not far() else 1); corners = [V(p) for p in pts]; step = .22 if near() else .6 if not far() else 9.; fine = [line[0]]
    for a, b in zip(line, line[1:]): k = max(1, round((b-a).length/step)); fine += [a.lerp(b, i/k) for i in range(1, k+1)]
    n = max(6, round(n*g.DETAIL[g.LOD][1])); e = random.Random(round(sum(sum(p) for p in line)*100)); s0, s1 = e.random(), e.random(); d = [(b-a).normalized() for a, b in zip(fine, fine[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]
    x = (V((0, 0, 1)) if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K, U, L = [], [], [], 0.; base = TINT[:]; at = PLACE[-1].to_3x3()
    for i, (p, t) in enumerate(zip(fine, along)):
        L += (p-fine[i-1]).length if i else 0; x = (x-t*x.dot(t)).normalized(); y = t.cross(x); near_joint = min((p-c).length for c in corners); rust = .55*max(0, 1-near_joint/(r*1.6+.12))
        for j in range(n+1): a = math.tau*j/n; m_ = x*math.cos(a)+y*math.sin(a); P_.append(p+m_*r); low = max(0, -(at @ m_).z); K.append(blend(base, STAIN, min(.7, (rust+.35*low)*e.uniform(.5, 1.1)))); U.append((a*r*.5+s0, L*.5+s1))
    w = n+1; faces(PAINT, P_, [(i*w+j, i*w+j+1, (i+1)*w+j+1, (i+1)*w+j) for i in range(len(fine)-1) for j in range(n)], True, K, U)
    if cap: faces(PAINT, P_[:n], [tuple(range(n))[::-1]], False, K[:n]); faces(PAINT, P_[-w:-1], [tuple(range(n))], False, K[-w:-1])
liquid_drum, gas_way_up, plain_tube = liquid.drum_, gas.way_up, towers.tube
SHAPES = {f.__name__: f for f in (glow, shine, bright, polished, polished_head, steel_tube, motor_up, exchanger, drum_, way_up)}

# ------------------------------------------------------------------ an upright vessel on a skirt: wall, belts and lid with one and the same number of sides, so that nothing gapes between them
def sides_of(r): return 36 if r < .8 else 44 if r < 1.45 else 48 if r < 1.7 else 60
def compass(a):
    """The direction on the ground of the local angle `a`."""
    w = PLACE[-1].to_3x3() @ V((math.cos(a), math.sin(a), 0)); return math.atan2(w.y, w.x)
def skin(r, zs, col, m, gap=None, n=60, uv=.25):
    """A round upright wall in one smooth sheet; `col(angle, height)` paints it. `gap` is (angle, half its width in radians, foot, top) of a hole for a window."""
    n = max(12, round(n*g.DETAIL[g.LOD][1])); zs = list(zs)
    if gap:
        a, h, lo, hi = gap; k = max(2, round(n*h/math.pi)); A_ = [a+h+(math.tau-2*h)*i/n for i in range(n+1)]+[a+math.tau-h+2*h*i/k for i in range(1, k+1)]; zs = sorted({*zs, *(q for q in (lo, hi) if zs[0] < q < zs[-1])})
    else: A_ = [math.tau*i/n for i in range(n+1)]
    w = len(A_); hole = lambda i, j: gap and i >= n and zs[j] >= lo-1e-6 and zs[j+1] <= hi+1e-6
    faces(m, [polar(r, a, z) for z in zs for a in A_], [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(len(zs)-1) for i in range(w-1) if not hole(i, j)], True, [col(a, z) for z in zs for a in A_], [(a*r*uv, z*uv) for z in zs for a in A_])
def wall(r, z0, z1, hue, n=3, seed=1, gap=None, sides=None, v=1., laps=(.035, .02)):
    """The shell of a vessel from style 2 on: courses of steel or enamel, each with a shade of its own, a weld between two and a faint stain below it. `laps` is the width and height of the upright seams."""
    e = random.Random(seed); h = (z1-z0)/n; metal = hue == STEELP; sides = sides or sides_of(r); base = lin(STEEL if metal else hue, v)
    for j in range(n):
        lo, hi = z0+h*j, z0+h*(j+1); k = e.uniform(.94, 1.05) if metal else e.uniform(.97, 1.02); q = e.uniform(0, 6)
        def col(a, z):
            t = (z-lo)/h
            if metal: s = glow(compass(a))*k*(1-.10*max(0, 1-t/.08)); return [min(1., x*s) for x in base]
            s = max(0, t-.55)/.45*(.10 if liquid.G < 3 else .04)*(.5+.5*math.sin(a*7+q)*math.sin(a*17+2*q)); return blend([x*k for x in base], STAIN, s)
        skin(r, [lo, hi] if far() else [lo, lo+h*.08, hi] if metal else [lo, lo+h*.08, lo+h*.55, hi], col, STAINLESS if metal else COAT, gap, sides, .4 if metal else .25)
        if j and not far(): tint(.50 if metal else .82, STEELP if metal else hue); ribbon(r, lo, .022, .014, ZINC if metal else PAINT, gap, sides)
        if near() and h > 1.2:       # the upright weld of each course
            for i in range(3):
                a = q+math.tau*i/3; b = (a-gap[0]+math.pi) % math.tau-math.pi if gap else 9
                if abs(b) > (gap[1]+.08 if gap else 0): tint(.55 if metal else .84, STEELP if metal else hue); bar(ZINC if metal else PAINT, polar(r+.002, a, lo), polar(r+.002, a, hi), *laps)
def ribbon(r, z, h, out, m, gap=None, n=60):
    """A narrow raised ring; it stops on both sides of the window if it would cross it."""
    n = min(n, 44) if liquid.G == 3 else n      # style 3 has the most vessels, so each ring gets fewer corners
    if gap and gap[2]-.2 < z < gap[3]+.2: k = max(8, round(n*g.DETAIL[g.LOD][1])); q = [polar(r+out/2, gap[0]+gap[1]+.03+(math.tau-2*gap[1]-.06)*i/k, z) for i in range(k+1)]; [bar(m, a, b, out+.02, 2*h) for a, b in zip(q, q[1:])]
    else: rev(m, [(z-h, r-.02), (z-h, r+out), (z+h, r+out), (z+h, r-.02)] if h > .03 else [(z-h, r-.004), (z, r+out), (z+h, r-.004)], n)
BOW = .80                                             # below 1 a lid has rounder shoulders and a flatter top than an ellipse
def dome(r, z, rise, neck, hue, n=None, v=1.):
    """A round lid that ends at a neck. Returns the height of the neck."""
    n = n or sides_of(r); end = math.acos((neck/r)**(1/BOW)); k = 12 if near() else 7 if not far() else 4; prof = [(z+rise*math.sin(end*t/k)**BOW, r*math.cos(end*t/k)**BOW) for t in range(k+1)]
    if hue == STEELP: bright(prof, None, v, n)
    else: lid(prof, hue, n, v)
    return prof[-1][0]
def on_dome(r, z, rise, q):
    """The height of such a lid at the distance `q` from its middle."""
    return z+rise*max(0, 1-(q/r)**(2/BOW))**(BOW/2)
def upright(c, r, z1, hue, k=.5, neck=.24, n=3, hoops=(), band=None, seed=1, sides=None, foot=.26, purple=None):
    """An upright vessel on a skirt that is bolted to the slab. Returns the height of its neck."""
    sides = sides or sides_of(r); shiny = hue == STEELP
    with here(*c):
        tint(.76); rev(CON, [(T, r+foot+.14), (.36, r+foot+.14), (.36, 0)], 36); tint(.6 if shiny else .75, STEELP if shiny else liquid.FRAME); rev(ZINC if shiny else liquid.METAL, [(.36, r+foot), (.46, r+foot), (.46, r+foot-.12)], sides); near() and bolts(.49, r+foot-.06, round(r*16), .06)
        if shiny: bright([(.46, r+foot-.12), (1.12, r)], None, .85, sides)
        else: rev(liquid.METAL, [(.46, r+foot-.12), (1.12, r)], sides)
        wall(r, 1.1, z1, hue, n, seed, None, sides); top = dome(r, z1, r*k, neck, hue, sides)
        if band: stripe(r, *band, purple or BAND, sides)
        if not far(): tint(.55 if shiny else .72, STEELP if shiny else liquid.FRAME); [ribbon(r, z, .055, .06, ZINC if shiny else liquid.METAL, None, sides) for z in (*hoops, z1)]
    return top
def steps(x, y, z0, z1, out, hold=.2, cage=False, every=2.4, at=None):
    """A straight ladder whose middle is at x, y; one stands on its side `out`. Its arms are `hold` long: one length, one for each upright (seen along the rung from the left), or (x, y, r) of a
    round wall behind it, which they reach wherever they stand. `at` lists their heights if there is something to hold on to only here and there."""
    u = V((*EDGES[out], 0)); s = V((-u.y, u.x, 0))*.24; p = V((x, y, 0)); ladder(p-s, p+s, z0, z1, YELLOW, COAT, tuple(u) if cage else None); n = max(1, round((z1-1.1-z0)/every))
    def reach(q):
        if not isinstance(hold, (tuple, list)): return hold
        if len(hold) == 2: return hold[0 if q < 0 else 1]
        d = p+s*q-V((hold[0], hold[1], 0)); k = d.dot(u); return k-math.sqrt(max(0., k*k-(d.length_squared-hold[2]**2)))+.04
    if not far(): tint(.7, liquid.FRAME); [bar(liquid.METAL, p+q*s+UP*z, p+q*s-u*reach(q)+UP*z, .05) for z in at or [z0+.5+(z1-1.4-z0-.5)*i/n for i in range(n+1)] for q in (-1, 1)]


# ------------------------------------------------------------------ roofs and houses
def fan(x, y, z, r, hue):
    """A cooler's fan: a dark ring on the casing, bright blades and a guard. Its ring reaches 12 cm further than `r`."""
    with here(x, y, z):
        tint(.85, hue); m = COAT if hue != STEELP else ZINC; rev(m, [(0, r+.12), (.07, r+.12), (.12, r+.04), (.38, r+.04), (.38, r-.02), (.05, r-.02)], 32); cover(.05, r, '1c1d1d'); tint(.6, STEELP); rev(ZINC, [(.05, r*.24), (.31, r*.24)], 14); cover(.31, r*.24, '6b6b69')
        for i in range(6): a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.95, STEELP); g.hexa(ZINC, [u*q+s*w*r+UP*(.22+w*.32*r+d) for d in (0, .025) for q, w in ((r*.2, -.15), (r-.06, -.26), (r-.06, .26), (r*.2, .15))])
        if near(): tint(.7, STEELP); g.torus(ZINC, (0, 0), .40, r*.62, .012, 24, 5); [bar(ZINC, polar(r, a, .40), polar(r, a+math.pi, .40), .022) for a in (0, math.pi/3, 2*math.pi/3)]
def roof_fans(x0, x1, y0, y1, z, nx, ny, hue=None, most=9., gap=.05):
    """nx times ny fans on the flat part of a roof between x0, x1, y0 and y1: as large as fits, inside its edge and apart from each other. Returns the area of their blades in square metres,
    which should never fall from one grade to the next. With a `hue` the ring is painted, without it is steel."""
    r = min((x1-x0)/nx, (y1-y0)/ny)/2-gap/2-(.12 if hue else .10); r = min(r, most)
    for i in range(nx):
        for j in range(ny): p = (x0+(x1-x0)*(i+.5)/nx, y0+(y1-y0)*(j+.5)/ny, z); fan(*p, r, hue) if hue else fan_(*p, r)
    return nx*ny*math.pi*(r-.06)**2
def glazed(x0, x1, y0, y1, cut, z1, z2, back, strip, seed, open_, inside, m=COAT, hue=None):
    """A closed house with a stainless foot and a band of glass all round. Through the sides in `open_` (0 = south, 2 = east, 4 = north) one sees `inside`; behind the others stands a dark wall.
    The sill is the top of the wall, the dark floor begins behind the pane: two surfaces never share a plane."""
    hue = hue or liquid.WHITE; L = lambda lv, m_, h_, v_=1., skin_=None, o=0., skip=(): soft(x0-o, x1+o, y0-o, y1+o, cut, lv, m_, h_, v_, skin_, .14, skip, seed); sk = (1.9, 1.5, .5, .05); a0, b0 = strip
    L([(T, .05), (.72, .05)], STAINLESS, INOX, 1.1); a = L([(.72, 0), (a0, 0)], m, hue, 1., sk, 0., ('top',)); b = L([(b0, 0), (z1, 0), (z2, back)], m, hue, 1., sk, 0., ('foot',)); seam(a[1]); seam(b[0])
    if far(): L([(a0, .06), (b0, .06)], COAT, '1c2326', .9); return
    R_ = [V(p) for p in ((x0+cut, y0), (x1-cut, y0), (x1, y0+cut), (x1, y1-cut), (x1-cut, y1), (x0+cut, y1), (x0, y1-cut), (x0, y0+cut))]; mid = V(((x0+x1)/2, (y0+y1)/2)); put = lambda i, d, z: (lambda p: V((p.x, p.y, z)))(R_[i % 8].to_2d()+(mid.to_2d()-R_[i % 8].to_2d()).normalized()*d); n8 = tuple(range(8))
    for z, k, up in ((a0, .20, 1), (b0, .10, 0)):
        tint(k, '39454a'); faces(COAT, [put(i, .06, z) for i in range(8)], [n8 if up else n8[::-1]]); tint(.9 if up else .4, hue)
        for i in range(8): q = [put(i, 0., z), put(i+1, 0., z), put(i+1, .06, z), put(i, .06, z)]; faces(m, q if up else q[::-1], [(0, 1, 2, 3)])
    for i in range(8):
        if i not in open_: tint(.16, '4a585e'); [faces(COAT, [put(i, d, a0), put(i+1, d, a0), put(i+1, d, b0), put(i, d, b0)], [f]) for d, f in ((.32, (0, 1, 2, 3)), (.34, (3, 2, 1, 0)))]
        tint(1.); q = [put(i, .06, a0), put(i+1, .06, a0), put(i+1, .06, b0), put(i, .06, b0)]; faces(PANE, q, [(0, 1, 2, 3)]); tint(.75, STEELP); n = max(1, round((q[1]-q[0]).length/1.05)); [bar(STAINLESS, q[0].lerp(q[1], t/n), q[3].lerp(q[2], t/n), .05) for t in range(n+1)]
    inside()


# ------------------------------------------------------------------ bare copper, liquid surfaces and thin cables
COPPER, LIQUOR_ = 'Plant_Copper', 'Plant_Liquor'
EXTRA = {}                                            # pictures that lie with their own plant: name without ending -> folder
SHEET_ = 1024                                         # the copper picture's side in pixels; a strip of it is 3 m of bar
ROWS = {'bar': (0, 96), 'old': (96, 192), 'edge': (192, 224), 'rod': (224, 256), 'sheet': (256, 384), 'fresh': (384, 704), 'raw': (704, 1024)}      # strips that run on without end; the last two hold four plates side by side
LIGHTER = dict(bar=1.08, old=1.12, edge=1.05, rod=1.10, sheet=1.0, fresh=1.42, raw=1.38)      # vertex colours can only darken, so the picture itself is light
def write_png(path, a):
    """Saves an array of rows x columns x 3 with values from 0 to 1."""
    import struct, zlib
    import numpy as np
    a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0'+a[i].tobytes() for i in range(h)); part = lambda k, d: struct.pack('>I', len(d))+k+d+struct.pack('>I', zlib.crc32(k+d))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))+part(b'IDAT', zlib.compress(raw, 9))+part(b'IEND', b''))
def puffs(h, w, ky, kx, seed):
    """Soft noise from 0 to 1 with ky x kx cells that runs on at both sides."""
    import numpy as np
    q = np.random.default_rng(seed).random((ky+1, kx)); q = np.concatenate([q, q[:, :1]], 1); y, x = np.linspace(0, ky, h, endpoint=False), np.linspace(0, kx, w, endpoint=False); i, j = y.astype(int), x.astype(int); f = lambda t: t*t*(3-2*t); u, v = f(y-i)[:, None], f(x-j)[None]
    return (q[i][:, j]*(1-v)+q[i][:, j+1]*v)*(1-u)+(q[i+1][:, j]*(1-v)+q[i+1][:, j+1]*v)*u
def grain(h, w, ky, kx, seed, more=2):
    """`puffs` in several sizes on top of each other, for spots with ragged edges."""
    q = sum(puffs(h, w, ky*2**i, kx*2**i, seed+100*i)*.5**i for i in range(more+1)); return q/sum(.5**i for i in range(more+1))
def paint_copper(path):
    """Copper as metal, not as paint: a dark and a bright band along every bar, worn bright edges, dull spots, green in the old one; plates with upright streaks, bright rims and, if fresh, a wet dark foot."""
    import numpy as np
    A = np.zeros((SHEET_, SHEET_, 3)); col = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)]); DEEP_, DULL, WARM, LIGHT, WORN, GREEN = map(col, ('2e1a12', '6d4330', '996444', 'd49a7c', 'f3cdb4', '6f8f7c'))
    mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]; hump = lambda t, at, w: np.exp(-((t-at)/w)**2); H = lambda k: ROWS[k][1]-ROWS[k][0]; down = lambda n: ((np.arange(n)+.5)/n)[:, None]
    def bar_(k, seed, green):
        h = H(k); t = 1-down(h); w = .05*(puffs(1, SHEET_, 1, 7, seed)-.5)+t; a = np.broadcast_to(DULL, (h, SHEET_, 3)).copy(); a = mix(a, DEEP_, .80*np.clip(hump(w, .14, .17)+.95*hump(w, .47, .10), 0, 1)); a = mix(a, LIGHT, np.clip((.72*hump(w, .68, .075)+.22*hump(w, .30, .05))*(.65+.7*puffs(h, SHEET_, 1, 11, seed+1)), 0, 1)); a = mix(a, WARM, .55*hump(w, .84, .07))
        a = mix(a, DEEP_, .50*np.clip((grain(h, SHEET_, 3, 40, seed+2)-.60)*6, 0, 1))
        if green: a = mix(a, GREEN*.8, .60*np.clip((grain(h, SHEET_, 3, 24, seed+4)-.57)*6, 0, 1)*(.30+.70*(1-t)))
        return mix(a, WORN, .85*np.clip((t-.955)/.02, 0, 1)*(.55+.45*puffs(1, SHEET_, 1, 40, seed+6)))
    def plate_(h, w, seed, fresh):
        t = 1-down(h); x = ((np.arange(w)+.5)/w)[None]; n = lambda ky, kx, i: puffs(h, w, ky, kx, seed*10+i); a = np.broadcast_to(np.array(col('9c674d') if fresh else col('74493a')), (h, w, 3)).copy(); at = .30+.12*((seed*7) % 5)
        a = mix(a, DEEP_, (.42 if fresh else .55)*np.clip(1.6*n(2, 13, 0)*n(1, 6, 1)+.55*hump(x, (at+.42) % 1, .13), 0, 1)); a = mix(a, LIGHT, np.clip((.85 if fresh else .50)*hump(x+.05*(n(3, 1, 2)-.5), at, .085)*(.45+.55*t)+.42*np.clip(n(1, 34, 3)-.62, 0, 1)*2, 0, 1))
        if fresh: wet = np.clip((.40+.34*n(1, 11, 4)-t)/.22, 0, 1); a = mix(a, col('54301f'), .66*wet); a = mix(a, LIGHT, .35*wet*np.clip(n(1, 40, 5)-.74, 0, 1)*4)
        else: a = mix(a, DEEP_, .45*np.clip((grain(h, w, 5, 4, seed*10+6, 3)-.56)*5, 0, 1)); a = mix(a, GREEN*.8, .34*np.clip((grain(h, w, 4, 4, seed*10+7, 3)-.62)*7, 0, 1))
        d = np.minimum(np.minimum(x, 1-x)*w, np.minimum(t, 1-t)*h); return mix(a, WORN if fresh else LIGHT, (.9 if fresh else .8)*np.clip((5.5-d)/2.5, 0, 1))
    put = lambda k, a: A.__setitem__(slice(*ROWS[k]), a); put('bar', bar_('bar', 3, False)); put('old', bar_('old', 40, True))
    for k, seed in (('edge', 70), ('rod', 80)):
        t = 1-down(H(k)); a = np.broadcast_to(DULL*.72, (H(k), SHEET_, 3)).copy(); a = mix(a, DEEP_, .5*np.clip((puffs(H(k), SHEET_, 2, 70, seed)-.55)*3, 0, 1)); e = np.minimum(t, 1-t) if k == 'edge' else 1-t; a = mix(a, WORN, .9*np.clip((.20-e)/.08, 0, 1)*(.45+.55*puffs(1, SHEET_, 1, 50, seed+1))); put(k, mix(a, LIGHT, .5*hump(t, .52, .10)) if k == 'rod' else a)
    h = H('sheet'); a = np.broadcast_to(col('a2664a'), (h, SHEET_, 3)).copy(); x = np.arange(SHEET_)/SHEET_; a = mix(a, LIGHT, .62*np.clip(np.sin(math.tau*(x*1+.06*puffs(h, SHEET_, 2, 4, 91)))**4, 0, 1)); a = mix(a, DEEP_, .16*np.clip((grain(h, SHEET_, 3, 22, 92, 3)-.52)*5, 0, 1)); put('sheet', a)
    for k, fresh in (('fresh', True), ('raw', False)): put(k, np.concatenate([plate_(H(k), SHEET_//4, i+1+4*fresh, fresh) for i in range(4)], 1))
    for k, v in LIGHTER.items(): A[slice(*ROWS[k])] *= v
    write_png(path, A)
def paint_liquor(path, bumps):
    """Dull blue-green liquor with slow swirls that catch the light, and the same swirls as bumps, so that the game's sky glints in them."""
    import numpy as np
    n = 512; y, x = np.meshgrid(np.arange(n)/n, np.arange(n)/n, indexing='ij'); w = lambda ky, kx, p: np.sin(math.tau*(ky*y+kx*x)+p); u = .16*w(1, 1, .4)+.11*w(2, -1, 2.1)+.06*w(-1, 3, 4.)+.035*w(4, 3, .8); v = .15*w(-1, 1, 1.1)+.10*w(1, 2, 3.2)+.06*w(3, -1, 5.)+.035*w(-3, 5, 2.6)
    f = .30*w(1, 2, .3)+.26*w(2, -1, 1.9)+.20*w(-2, 3, 4.4)+.15*w(3, 2, 2.7)+.12*w(4, -3, .9)+.08*w(5, 5, 3.3)+.07*w(-7, 3, 5.1); f = np.roll(f, 40, 0)+u*.8        # lines of equal height of one field: they curl round each other and never cross
    much = .5+.5*w(2, 1, 1.2)*w(1, -2, .5)+.25*w(3, -4, 2.2); ridge = lambda p: 1-np.abs(np.sin(math.pi*p)); lines = ridge(3.4*f+.7*v); height = .5*f+.5*lines**3
    k = np.clip(lines**9*np.clip(much*1.5-.25, 0, 1)+.45*ridge(6.8*f+.5)**14*np.clip(much*2-1., 0, 1), 0, 1); c = lambda h_: np.array([int(h_[i:i+2], 16)/255 for i in (0, 2, 4)]); low = .5+.5*np.sin(math.tau*(u*3+v*2))*w(1, -1, .7); C = c('142f33')*(1-low[..., None])+c('375d60')*low[..., None]; k = k*.45; write_png(path, C*(1-.80*k[..., None])+c('cfe9e6')*.80*k[..., None])
    gx, gy = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*n*.010, (np.roll(height, -1, 0)-np.roll(height, 1, 0))*n*.010; m = np.stack([-gx, gy, np.ones_like(gx)], -1); write_png(bumps, m/np.linalg.norm(m, axis=-1, keepdims=True)*.5+.5)
def plant_picture(folder, name, space='sRGB'):
    EXTRA[name] = Path(folder); q = bpy.data.images.load(str(Path(folder)/(name+'.png')), check_existing=True); q.name = name; q.colorspace_settings.name = space; return q
def copper_and_liquor(folder):
    """The two materials, for `prepare`. Their pictures are painted once, into `folder` (the plant's own, below assets/buildings), and found there afterwards."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); P_ = [folder/f'plant_{k}.png' for k in ('copper_color', 'liquor_color', 'liquor_normal')]
    P_[0].exists() or paint_copper(P_[0]); P_[1].exists() and P_[2].exists() or paint_liquor(*P_[1:])
    for name, stem, metal, rough in ((COPPER, 'copper', .55, .50), (LIQUOR_, 'liquor', 0., .48)):
        m = liquid.tunnel.drum.material(name, (1, 1, 1)); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(folder, f'plant_{stem}_color'); t.links.new(q.outputs['Color'], b.inputs['Base Color'])
        if stem == 'liquor': q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(folder, 'plant_liquor_normal', 'Non-Color'); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs['Color'], n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
def strip_uv(k, along, up):
    """Where a point lies in the copper picture: `along` in metres, or 0 to 1 across one of the four plates; `up` from 0 to 1 across the strip."""
    a, b = ROWS[k]; return along, 1-(b-1.5-(b-a-3)*up)/SHEET_
def copper(x0, x1, y0, y1, z0, z1, v=1., skin='bar', open_=(), hue='ffffff', seed=0):
    """A flat bar of bare copper along the axes. Its broad sides show the bands of `skin` ('bar', 'old' with some green, 'rod', 'sheet'), its narrow ones dull metal between two worn edges.
    `open_` leaves out faces: 0 below, 1 above, 2 south, 3 east, 4 north, 5 west."""
    lo, hi = (x0, y0, z0), (x1, y1, z1); e = random.Random(round(1e3*(x0+2*y0+3*z0))+seed); c = lin(hue, v)
    for f, (n, s) in enumerate(((2, 0), (2, 1), (1, 0), (0, 1), (1, 1), (0, 0))):       # the axis across the face, and which end of it
        if f in open_: continue
        a, b = [i for i in range(3) if i != n]; L = lambda i: hi[i]-lo[i]
        if L(b) > L(a): a, b = b, a                    # a runs along the bar
        k = 'edge' if L(b) < .046 and skin != 'rod' else skin; flip = b != 2 and n != 2 and s; at = e.random(); q, uv = [], []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = [0, 0, 0]; p[n] = hi[n] if s else lo[n]; p[a] = hi[a] if i else lo[a]; p[b] = hi[b] if j else lo[b]; q.append(V(p)); uv.append(strip_uv(k, at+i*L(a)/3, 1-j if flip else j))
        out = V([(1 if s else -1) if i == n else 0 for i in range(3)]); w = (q[1]-q[0]).cross(q[2]-q[0]).dot(out) > 0; dark = .62 if f == 0 else 1.; faces(COPPER, q, [(0, 1, 2, 3) if w else (3, 2, 1, 0)], False, [[x*dark for x in c]]*4, uv)
def copper_plate(x, y, z0, z1, w, t, fresh=False, v=1., seed=0, cut=0., shoulder=(0., 0.), foot=True):
    """A thin upright plate across x, `w` broad along y. `cut` is the part of its height that lies out of sight below z0; `shoulder` = (in, down) takes its upper corners off, away from a bar beside them."""
    k = 'fresh' if fresh else 'raw'; n = (seed*3+1) % 4; c = lin('ffffff', v); a, d = shoulder; up = lambda z: cut+(1-cut)*(z-z0)/(z1-z0); line = [(-w/2, z0), (w/2, z0), (w/2, z1)] if not a else [(-w/2, z0), (w/2, z0), (w/2, z1-d), (w/2-a, z1), (-w/2+a, z1), (-w/2, z1-d)]
    if not a: line.append((-w/2, z1))
    m = len(line); L = tuple(range(m))
    for s in (-1, 1): faces(COPPER, [(x+s*t, y+q, z) for q, z in line], [L if s > 0 else L[::-1]], False, [c]*m, [strip_uv(k, (n+.006+.988*(.5+s*q/w))/4, up(z)) for q, z in line])
    for i, ((q, z), (r, u)) in enumerate(zip(line, line[1:]+line[:1])):
        if i or foot: d_ = math.hypot(r-q, u-z)/3; b = 1.5 if fresh else 1.; faces(COPPER, [(x-t, y+q, z), (x+t, y+q, z), (x+t, y+r, u), (x-t, y+r, u)], [(0, 1, 2, 3)], False, [[min(1., p*b) for p in c]]*4, [strip_uv('edge', o, j) for o, j in ((0, 0), (0, 1), (d_, 1), (d_, 0))])
def liquor(x0, x1, y0, y1, z, v=1., wall=None, seed=0):
    """An open liquid between four walls: swirls and streaks of light in the middle, dark along the walls; with the hue of a `wall`, that shows through at the very edge."""
    c = [v]*3; dark = [v*.42]*3; rim = blend(lin(wall), [.02, .06, .07], .45) if wall else dark; e = random.Random(seed+round(17*x0+31*y0)); o = (e.random(), e.random()); w = min(x1-x0, y1-y0); D_ = (0., .02, min(.16, w*.16), min(.42, w*.38)) if not far() else (0., .16*w); K_ = (rim, dark, [v*.8]*3, c) if not far() else (dark, c)
    P_, C_ = [], []
    for d, k in zip(D_, K_): P_ += [(x0+d, y0+d, z), (x1-d, y0+d, z), (x1-d, y1-d, z), (x0+d, y1-d, z)]; C_ += [k]*4
    n = len(D_); faces(LIQUOR_, P_, [(4*j+i, 4*j+(i+1) % 4, 4*j+4+(i+1) % 4, 4*j+4+i) for j in range(n-1) for i in range(4)]+[tuple(4*n-4+i for i in range(4))], False, C_, [(p[0]/1.3+o[0], p[1]/1.3+o[1]) for p in P_])
def wire(pts, r, hue='3a3d3f', v=.4, m=None, fine=True):
    """A cable at every distance: round from near, three-sided further away, where `tube` would leave it out. Without `fine` it is three-sided from near as well, for long thin loops."""
    tint(v, hue)
    if near() and fine: return tube(m or PAINT, pts, r, 6)
    r = max(r, .028 if not far() else .045) if not near() else r; pts = [V(p) for p in (pts[::2]+([] if len(pts) % 2 else pts[-1:]) if len(pts) > 5 and not near() else pts)]; q = (pts[-1]-pts[0]).normalized(); a = q.cross(UP).normalized() if abs(q.z) < .98 else V((1, 0, 0)); b = q.cross(a); P_ = [p+(a*math.cos(t)+b*math.sin(t))*r for p in pts for t in (0, math.tau/3, 2*math.tau/3)]
    faces(m or PAINT, P_, [(3*i+j, 3*i+(j+1) % 3, 3*i+3+(j+1) % 3, 3*i+3+j) for i in range(len(pts)-1) for j in range(3)], True)
def banded(x0, x1, y0, y1, cut, z1, z2, back, hue, strip, m=None, seed=3, deep=.02, c=.16):
    """`cased` with its dark strip only `deep` behind the wall and a frame that touches it all round, so that nothing shows between them at the corners. Returns the frame's outline."""
    m = m or COAT; L = lambda lv, m_, h_, v_=1., skin=None, o=0., skip=(): soft(x0-o, x1+o, y0-o, y1+o, cut, lv, m_, h_, v_, skin, c, skip, seed); sk = (2.1, 1.5, .5, .05); a0, b0 = strip
    L([(T, .05), (.75, .05)], STAINLESS, INOX, 1.15); a = L([(.75, 0), (a0, 0)], m, hue, 1., sk); g_ = L([(a0, deep), (b0, deep)], COAT, '1c2326', .9, None, 0., ('top', 'foot')); b = L([(b0, 0), (z1, 0), (z2, back)], m, hue, 1., sk); seam(a[1]); seam(b[0])
    if not far(): frame_posts(g_[0], a0, b0)
    return g_[0]
def frame_posts(line, z0, z1, wide=1.5, w=.045):
    """Slim posts on a dark strip: they stand on its own outline, half sunk in it, at both ends of every long side and in between."""
    tint(.8, STEELP)
    for p, q in zip(line, line[1:]+line[:1]):
        L = (q-p).length; n = max(1, round(L/wide))
        if L > .5: [bar(STAINLESS, V((*p.lerp(q, i/n).xy, z0)), V((*p.lerp(q, i/n).xy, z1)), w) for i in range(n+1)]
def pillow(x0, x1, y0, y1, z0, z1, r, hue, v=1., m=None):
    """A lid with round corners and a round shoulder of radius `r` in one smooth sheet: nothing of it is faceted."""
    k, j = (6, 5) if near() else (3, 2) if not far() else (1, 1); c = lin(hue, v); C_ = [(x1-r, y1-r, 0), (x0+r, y1-r, 1), (x0+r, y0+r, 2), (x1-r, y0+r, 3)]
    row = lambda d, z: [(x+(r-d)*math.cos(math.pi/2*(q+i/k)), y+(r-d)*math.sin(math.pi/2*(q+i/k)), z) for x, y, q in C_ for i in range(k+1)]; prof = [(0., z0)]+[(r*(1-math.cos(math.pi/2*i/j)), z1-r+r*math.sin(math.pi/2*i/j)) for i in range(j+1)]
    d = min(r*.98, prof[-1][0]); prof[-1] = (d, z1); P_ = [p for q in prof for p in row(*q)]; n = 4*(k+1); T_ = [.86+.14*(q[1]-z0)/(z1-z0) for q in prof for _ in range(n)]
    faces(m or COAT, P_, [(a*n+i, a*n+(i+1) % n, a*n+n+(i+1) % n, a*n+n+i) for a in range(len(prof)-1) for i in range(n)], True, [[x*t for x in c] for t in T_]); faces(m or COAT, P_[-n:], [tuple(range(n))], False, [c]*n)
def steel_lid(x0, x1, y0, y1, z, cut=.05, v=1., along='x', at=.30, seed=1):
    """The flat top of a steel cover: neutral brushed grey with a dark and a bright band across it, never the blue of the sky. `along` is the way the bands follow each other."""
    if along == 'y':
        def put(q): return [(b, a, h) for a, b, h in q][::-1]
        x0, x1, y0, y1 = y0, y1, x0, x1
    else: put = lambda q: q
    L = x1-x0; tone = lambda t: .50+.13*math.sin(5.1*t+seed)+.50*math.exp(-((t-at)/.075)**2)-.26*math.exp(-((t-at-.20)/.085)**2)+.24*math.exp(-((t-at-.46)/.05)**2); n = 14 if near() else 7 if not far() else 1; X = sorted({x0, x0+cut, x1-cut, x1, *(x0+cut+(L-2*cut)*i/n for i in range(n+1))}); g_ = lin('cdc9c1', v)
    back = lambda x: max(0., cut-(x-x0), cut-(x1-x)); P_ = [p for x in X for p in ((x, y0+back(x), z), (x, y1-back(x), z))]; C_ = [[q*(tone((x-x0)/L) if not far() else .55) for q in g_] for x in X for _ in (0, 1)]
    for i in range(len(X)-1): faces(COAT, put([P_[2*i], P_[2*i+2], P_[2*i+3], P_[2*i+1]]), [(0, 1, 2, 3)], False, [C_[2*i], C_[2*i+2], C_[2*i+3], C_[2*i+1]])
def steel_cover(x0, x1, y0, y1, z0, z1, cut=.05, v=1., along='x', at=.30, seed=1, fold=.022, grip=True):
    """A flat cover of brushed steel: upright sides, a crisp folded edge that catches the light, a banded top and a handle."""
    a = .62*v; line = lambda o, z: [(x0+cut+o*.4, y0+o, z), (x1-cut-o*.4, y0+o, z), (x1-o, y0+cut+o*.4, z), (x1-o, y1-cut-o*.4, z), (x1-cut-o*.4, y1-o, z), (x0+cut+o*.4, y1-o, z), (x0+o, y1-cut-o*.4, z), (x0+o, y0+cut+o*.4, z)]
    rows = [(0., z0, a*.75), (0., z1-fold, a), (0., z1-fold, 1.15*v), (fold, z1, 1.25*v)]; g_ = lin('cdc9c1')
    for (o, z, p), (u, w, q) in ((rows[0], rows[1]), (rows[2], rows[3])):
        A_, B_ = line(o, z), line(u, w); [faces(COAT, [A_[i], A_[(i+1) % 8], B_[(i+1) % 8], B_[i]], [(0, 1, 2, 3)], False, [[min(1., c*p) for c in g_]]*2+[[min(1., c*q) for c in g_]]*2) for i in range(8)]
    steel_lid(x0+fold, x1-fold, y0+fold, y1-fold, z1, cut*.9, v, along, at, seed)
    if grip and not far():
        x, y = (x0+x1)/2, (y0+y1)/2; w, d = ((min(.30, (x1-x0)*.3), 0) if x1-x0 >= y1-y0 else (0, min(.30, (y1-y0)*.3))); tint(.45, DARKP); bar(PAINT, (x-w, y-d, z1+.055), (x+w, y+d, z1+.055), .028); near() and [bar(PAINT, (x+s*w, y+s*d, z1), (x+s*w, y+s*d, z1+.055), .028) for s in (-1, 1)]

# ------------------------------------------------------------------ small parts: bars without ends, toothed wheels, springs, bolted lids, loose grains
def rod(m, a, b, w, h=None):
    """A bar whose ends lie in other parts, so that they need no faces."""
    a, b = V(a), V(b); x, y, z = g.frame(a, b); h = (h or w)/2; w /= 2; faces(m, [e+x*u*w+z*v*h for e in (a, b) for u, v in SQUARE], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def gear(r0, r1, hub, n, z0, z1, turn, hue, worn, m=PAINT):
    """A toothed wheel round the local z axis from the radius `hub` outwards, a tooth at the angle `turn`."""
    if far(): tint(1., hue); return rev(m, [(z0, hub), (z0, (r0+r1)/2), (z1, (r0+r1)/2), (z1, hub)], 76 if n > 40 else 30)
    k = n; p = math.tau/k; line = [(r, turn+p*(i+q)) for i in range(k) for q, r in ((-.29, r0), (-.13, r1), (.13, r1), (.29, r0))]; k_ = len(line); c, w = lin(hue), lin(worn); low = [polar(hub, a, 0) for _, a in line]
    for z, up in ((z0, 0), (z1, 1)): P_ = [polar(r, a, z) for r, a in line]+[q+UP*z for q in low]; faces(m, P_, [((i, (i+1) % k_, k_+(i+1) % k_, k_+i) if not up else (k_+i, k_+(i+1) % k_, (i+1) % k_, i)) for i in range(k_)], False, [c]*(2*k_))
    P_ = [polar(r, a, z) for z in (z0, z1) for r, a in line]; faces(m, P_, [(i, (i+1) % k_, k_+(i+1) % k_, k_+i) for i in range(k_)], False, [w if i % 4 in (1, 2) else c for i in range(k_)]*2)
def spring(c, z0, z1, r, m=PAINT):
    """A coil spring, dark, as a stack of rings with gaps between them."""
    n = 3 if near() else 2; h = (z1-z0)/n; tint(.9, '3a3f42')
    with here(*c): [rev(m or PAINT, [(z0+h*(i+.22), r), (z0+h*(i+.70), r), (z0+h*(i+.70), r*.5)], 10) for i in range(n)]; tint(.5, '2b2f31'); rod(m or PAINT, (0, 0, z0), (0, 0, z1), r*.8)
def manhole(p, d, r):
    """A small bolted lid on a wall, with a handle."""
    if far(): return
    with spot(p, d): tint(.7, STEELP); rev(ZINC, [(-.06, r), (.05, r), (.05, r+.05), (.08, r+.05)], 16); tint(.95, STEELP); rev(ZINC, [(.085, r+.05), (.12, r+.05), (.15, r*.8), (.15, 0)], 16); near() and (bolts(.13, r+.01, 10, .035), tint(.6, STEELP), bar(ZINC, (-r*.4, 0, .19), (r*.4, 0, .19), .03))
_P = (1+5**.5)/2; ICO = [V(q).normalized() for q in ((-1, _P, 0), (1, _P, 0), (-1, -_P, 0), (1, -_P, 0), (0, -1, _P), (0, 1, _P), (0, -1, -_P), (0, 1, -_P), (_P, 0, -1), (_P, 0, 1), (-_P, 0, -1), (-_P, 0, 1))]       # a ball of 20 faces
ICF = ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1))
OCT = [V(q) for q in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; OCF = ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5))
def grains(P_, r=(.036, .056), seed=1, v=1., m=PAINT):
    """Single round grains at these places, `r` their smallest and largest radius; fewer and larger ones from further away."""
    e = random.Random(seed); D, F = (ICO, ICF) if near() else (OCT, OCF); P_ = P_ if near() else P_[::2] if not far() else P_[::12]; k = 1. if near() else 1.3 if not far() else 2.; vs, fs, cs, uv = [], [], [], []
    for p in P_: q = e.uniform(*r)*k; n = len(vs); t = v*e.uniform(.86, 1.); vs += [V(p)+d*q for d in D]; cs += [[t*(.72+.28*max(-.4, d.z)) for _ in range(3)] for d in D]; uv += [(.5+d.x*.012, .5+d.y*.012) for d in D]; fs += [tuple(n+j for j in f) for f in F]
    vs and faces(m, vs, fs, True, cs, uv)


# ------------------------------------------------------------------ the plot
def port_at(edge, at, r, hue=None, z=None, inner=.7):
    """The last piece of a pipe at an edge of the plot, with its open flange exactly on the edge. `at` is the distance along that edge from the south-west."""
    dx, dy = EDGES[edge]; e = V((SIZE[0] if dx > 0 else 0 if dx < 0 else at, SIZE[1] if dy > 0 else 0 if dy < 0 else at, liquid.LOW if z is None else z)); d = V((dx, dy, 0)); hue = hue or PIPEH
    pipe([e-d*inner, e-d*.06], r, hue, ends=False); mouth(tuple(e), (dx, dy, 0), r, hue)
def ground(dirt=()):
    """The slab of 3 m bays with its joints. `dirt` is a list of ((x, y), reach, strength) for stains under machines; salvage plants also get cracks."""
    w, d = SIZE; style = liquid.G; e = random.Random(3+style); k = {1: 1., 2: .6}.get(style, .4); blot = {1: .11, 2: .05}.get(style, .03); light = {1: .92, 2: 1.}.get(style, 1.04); step = .6 if near() else 1.2 if not far() else 3.
    tint(.62); block(.004, w-.004, .004, d-.004, 0, T, CON); nx, ny = math.ceil(w/step), math.ceil(d/step); bay = [[e.uniform(.72, .84) for _ in range(math.ceil(w/3)+1)] for _ in range(math.ceil(d/3)+1)]; pts, cols = [], []
    for j in range(ny+1):
        for i in range(nx+1):
            x, y = min(w-.01, max(.01, step*i)), min(d-.01, max(.01, step*j)); q = sum(s*near_to(p, r)(x, y) for p, r, s in dirt)*k+blot*(1+math.sin(x*1.3+2*math.sin(y*.9))*math.sin(y*1.7+1.4*math.sin(x*.7)))
            c = bay[int(y/3)][int(x/3)]*light*e.uniform(.93, 1.05)*(1-.8*min(1, q)); pts.append((x, y, T+.003)); cols.append([c, c*.98, c*.945])
    faces(CON, pts, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], False, cols)
    if far(): return
    tint(.28); [bar(CON, (.01, 3*n, T), (w-.01, 3*n, T), .05, .014) for n in range(1, math.ceil(d/3))]; [bar(CON, (3*n, .01, T), (3*n, d-.01, T), .05, .014) for n in range(1, math.ceil(w/3))]
    for _ in range({1: 26, 2: 6}.get(style, 0) if near() else 0):
        p = V((e.uniform(1, w-1), e.uniform(1, d-1), T)); a = e.uniform(0, 6)
        for _ in range(5): a += e.uniform(-.7, .7); q = p+V((math.cos(a), math.sin(a), 0))*e.uniform(.3, .8); q = V((max(.1, min(w-.1, q.x)), max(.1, min(d-.1, q.y)), T)); (q-p).length > .05 and e.random() < .75 and bar(CON, p, q, e.uniform(.008, .018), .010); p = q
class Pictures(liquid.Pictures):
    """Finds a picture; the timber's lies with the stores."""
    def __truediv__(self, name): return EXTRA[name.removesuffix('.png')]/name if name.removesuffix('.png') in EXTRA else g.ROOT/'assets/buildings/storage'/name if name.startswith('timber_storage') else super().__truediv__(name)
def grey_timber(name):
    """Weathered boards with their grain, for `prepare`. The shared timber is dark and warm before any tint; this one takes grey from the tint."""
    m = bpy.data.materials['Furnace_Iron'].copy(); m.name = name; m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.
    for n in m.node_tree.nodes:
        if n.type != 'TEX_IMAGE': continue
        kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); space = n.image.colorspace_settings.name; stem = f'timber_storage_Storage_Timber_{kind.capitalize()}'
        n.image = bpy.data.images.load(str(g.ROOT/'assets/buildings/storage'/(stem+'.png')), check_existing=True); n.image.name = stem; n.image.colorspace_settings.name = space
def finish(stem, grade, draws, marks, top, moving=(), prepare=None):
    """Builds the model in its three versions, or with --audit follows every pipe. `marks` and `moving` are in plot coordinates; a moving part is
    (name, place, direction of its own z axis or None, drawing) and is drawn round its own origin, so that the game can turn or slide it there."""
    w, d = SIZE; p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--audit', action='store_true'); p.add_argument('--count', action='store_true')
    q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); names = [getattr(f, '__name__', '?').replace('<lambda>', f'part{i}') for i, f in enumerate(draws)]
    def fixed():
        with here(-w/2, -d/2):
            for name, draw in zip(names, draws):
                liquid.OWNER[0] = name; was = liquid.weight(); before = {k: len(b.faces) for k, b in g.B.items()}; draw()
                if liquid.AUDIT: liquid.PIECES.append((name, {k: (before.get(k, 0), len(b.faces)) for k, b in g.B.items()}))
                if q.count: print('WEIGHT', g.LOD, name, liquid.weight()-was)
    if q.audit: liquid.AUDIT = True; g.LOD = 'near'; g.B.clear(); fixed(); liquid.follow(); return
    middle = V((w/2, d/2, 0)); parts = [('Steel', None, Matrix.Identity(4), fixed)]+[(n, None, Matrix.Translation(V(at)-middle) @ (toward(V(axis)) if axis else Matrix.Identity(4)), draw) for n, at, axis, draw in moving]
    fab.finishes(); prepare and prepare(); export(parts, {n: tuple(V(at)-middle) for n, at in marks.items()}, (Path(q.output)/f'{stem}_g{grade}.glb').resolve(), Pictures(), (w/2, d/2), top+.3)
