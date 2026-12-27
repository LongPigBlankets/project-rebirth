"""The Coker, grades 1 to 3, on one 20 x 24 m plot: it cooks the heaviest oil in two tall drums until only coke is left.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build coker coker_g2 coker_g3 --out assets/buildings/coker

After the mockups docs/plans/coker-g1/g2/g3-mockup.jpg, approved on 27 December 2026 with plain steel panels on the drums of G3, and the owner's two
photos of real cokers for the square derricks and the frame behind. Places come from docs/plans/coker_draft.py. The other two builders only name their grade.

How it works. Hot residue comes in at the south-west corner and runs along the west side to the feet of the drums. G1 has one drum (owner, 27 December:
"strip it down to a single tower in G1"), which is filled and emptied by turns; from G2 there are two, and one fills while the other is drilled empty: its drill comes down from the derrick and cuts the coke with water jets, and the coke slides down a chute into the pit. Vapour leaves both
heads for the oil column in the north-east; heavy oil leaves the column at the east edge. What the column's top gives off is parted in the two lying drums
into light oil, water and fuel gas, which leave at the north edge. A crane lifts the coke from the pit onto a slide that leads into the hopper.
G1 sends it out by an open trough. The room beside its one drum holds what was recovered elsewhere: a tank wagon's barrel for spare residue, a riveted boiler
that catches the steam and oil when the drum is cooled, lorry radiators on scaffolding that turn vapour into liquid, a lorry engine that blows air through
them, and three propane tanks for the gas. G2 adds a rotary kiln: a closed conveyor carries the coke up to its high end, it tumbles through the turning tube and
falls into the cooler. G3 adds the clean feed line: four filters and a slim tower, from which the drums make needle coke.
Colours are the owner's: stainless steel, cream, off-white, white and dark metal; purple, yellow and teal only by exception; no terracotta.
Moving parts: CokerDrill0/1 with CokerRope0/1 above them, CokerBridge > CokerTrolley > CokerCable and CokerGrab > CokerJaw0/1, and from G2 CokerKiln and
CokerPinion. In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gas_reactor_builder as gas
from gas_reactor_builder import *
ref, towers = gas.ref, gas.towers
G, W, D = 1, 20., 24.
TWO = AT = ((3.95, 15.7), (10.55, 15.7))              # the drums; G1 has only the first
IN_Y, OUT_Y, OIL_Y, FEED_X = 1., 5., 21., 5.          # residue in (west), coke out (east), heavy oil out (east), clean feed in (south, G3)
NAPHTHA_X, WATER_X, GAS_X = 7., 11., 15.              # all three at the north edge
ZT, Z1, RD, Q = 7.4, 9.6, 3.2, 1.9                    # the tables, the drums' cones, edge of the walkways, half a derrick
X, Y = (.8, 4.85, 8.9, 12.9), (19.05, 23.3)           # posts of the frame behind
PIT = (1.75, 11.9, 3.9, 10.5); RAILX = (1.15, 12.5); ZC = 7.2; HOP = (13.35, 14.95, 3.9, 6.1)
COL = (17.6, 21.6); LAD_X = 12.5
A, B = V((17.45, 16.4, 6.)), V((17.45, 4.6, 4.9)); TUBE, WIDE = 1.35, 1.85; TEETH, SMALL = 48, 12      # the kiln's axis, the tube's radius at its ends and in the middle, the teeth of its two wheels
TYRES = (.2, .8); SHOULDERS = ((2.95, 3.75), (8.1, 8.9)); RING = WIDE+.35


def setup(grade):
    gas.setup(grade); v = globals(); v.update({k: getattr(gas, k) for k in ('PAINT', 'ZINC', 'PLUM', 'DARKP', 'STEELP', 'GREYP', 'FLANGE', 'RAIL', 'SEAM', 'BODY', 'CREAM', 'PIPEH', 'TEALP', 'BAND', 'IRONP')}); i = grade-1
    v.update(G=grade, R=(2.3, 2.4, 2.4)[i], Z2=(18.6, 20.4, 22.)[i], TOP=(32.5, 36.5, 40.)[i], LEVELS=((12.2, 16.3), (11.6, 15.1, 18.6), (12., 15.9, 19.8))[i], FRH=('4a433e', '56626a', STEELP)[i], SHEET=('8b8d8a', 'a4a9aa', 'b5b2a8')[i], COLH=(24., 28., 31.)[i], HEAD_Z=(11.3, 13.15, 13.75)[i], AT=(((3.95, 15.7),), TWO, TWO)[i], X=((.8, 4.85, 7.1), (.8, 4.85, 8.9, 12.9), (.8, 4.85, 8.9, 12.9))[i], DE=(7.35, 13.75, 13.75)[i], DR=(7.35, 13.15, 13.15)[i], LAD_X=(5.9, 12.5, 12.5)[i], STAIR=((4.05, 6.85), (5.3, 8.4), (5.3, 8.4))[i], CRANEH=('4d4036', 'b98a1f', 'b98a1f')[i])
    v['ZD'] = v['Z2']+1.75; v['ZMID'] = v['ZD']+(v['TOP']-v['ZD'])*.42; v['HIGH'] = v['TOP']-3.5; v['LOWEST'] = v['ZD']+(2.0, 2.0, 4.0)[i]
    if grade == 2: v['BODY'] = gas.BODY = 'bdbcb7'
def fr(v=.9):
    """Colour and finish of the steel frame; at G1 every beam has rusted a little differently."""
    if G == 1: TINT[:] = blend(lin(FRH, v*rnd.uniform(.85, 1.15)), lin('5f4232'), rnd.uniform(0, .45)); return PAINT
    tint(v*rnd.uniform(.97, 1.03), FRH); return PAINT if G == 2 else ZINC
def solid(m, poly, y0, y1):
    """A plate or block with the outline `poly` in x and z."""
    pts = [V((x, y, z)) for y in (y0, y1) for x, z in poly]; n = len(poly); mid = sum(pts, V((0, 0, 0)))/len(pts); fs = [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    faces(m, pts, [f if (pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[1]]).dot(sum((pts[i] for i in f), V((0, 0, 0)))/len(f)-mid) > 0 else f[::-1] for f in fs])
def ribbed(x0, x1, y0, y1, z0, z1, sides='SENW', seed=1):
    """A closed body in ribbed sheet."""
    e = random.Random(seed); C_ = {'S': ((x0, y0), (x1, y0)), 'E': ((x1, y0), (x1, y1)), 'N': ((x1, y1), (x0, y1)), 'W': ((x0, y1), (x0, y0))}; pitch = .30 if G > 1 else .42
    for s in sides:
        a, b = (V((*p, z0)) for p in C_[s]); k = max(1, round((b-a).length/1.3)) if G == 1 else 1
        for i in range(k): tint(e.uniform(.72, 1.02) if G == 1 else .95, SHEET); corrugated(a.lerp(b, i/k), UP*(z1-z0), (b-a)/k, PAINT if G > 1 else ZINC, pitch, .035, (e.random(), e.random()), rusting(e.random(), .9) if G == 1 else None)
    if not far():
        m = fr(.8)
        for s in sides: a, b = C_[s]; [bar(m, (*a, z), (*b, z), .10) for z in (z0, z1)]; bar(m, (*a, z0), (*a, z1), .10)
def plate_(x0, x1, y0, y1, z, hole=None):
    """A steel floor, with an opening where a stair comes up."""
    tint({1: .62, 2: .95, 3: .60}[G], {1: '6a6662', 2: '4a5256', 3: None}[G]); m = PAINT if G < 3 else ZINC; t = .08
    if hole and not far(): a, b, c, d = hole; [block(*q, z-t, z, m) for q in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c), (a, b, d, y1)) if q[1]-q[0] > .02 and q[3]-q[2] > .02]
    else: block(x0, x1, y0, y1, z-t, z, m)
def cross(p, q, r, s, w=.12):
    """Two crossed braces in the panel p-q-r-s."""
    m = fr(.8); bar(m, p, r, w, w*.6); bar(m, q, s, w, w*.6)
def steel_pipe(*a, **k): pipe(*a, **{'hue': PIPEH, **k})


# ------------------------------------------------------------------ the drums
def tables():
    for c in AT:
        with here(*c):
            for a in (0, 58, 122, 180, 238, 302):
                p = polar(2.65, math.radians(a)); tint((.56, .74, .86)[G-1])
                with here(p.x, p.y): rev(CON, [(T, .62), (.6, .62), (.6, .44), (ZT, .44)], 20)
            tint((.60, .78, .92)[G-1]); rev(CON, [(ZT, 1.7), (ZT, 3.25), (ZT+.06, 3.3), (ZT+.64, 3.3), (ZT+.7, 3.25), (ZT+.7, 1.7), (ZT, 1.7)], 56)
            c0 = lin(IRONP, .85); rev(PAINT, [(ZT+.7, R+.34), (ZT+.84, R+.34), (ZT+.84, R-.02), (Z1, R-.02)], 48, [c0, c0, blend(c0, STAIN, .4 if G == 1 else .05), c0]); near() and bolts(ZT+.88, R+.2, 24, .10)
            if not far(): tint(.68, IRONP); [bar(PAINT, polar(R+.08, q, ZT+.85), polar(R+.08, q, Z1-.25), .05, .18) for q in (math.tau*(i+.5)/16 for i in range(16))]
            # The cone below and the bolted lid that opens when the coke comes out.
            tint(.75, BODY if G < 3 else STEELP); rev(PAINT if G < 3 else ZINC, [(6.35, .86), (Z1-.7, R*.92)], 40); tint(.62, IRONP); rev(PAINT, [(6.0, .86), (6.0, 1.12), (6.14, 1.12), (6.14, .9), (6.2, .9), (6.2, 1.12), (6.36, 1.12), (6.36, .84)], 36); near() and bolts(5.96, 1.0, 18, .09)
def smooth_panels(w, z0, z1):
    """Eight flat sides in plain brushed steel, each mirroring sky and ground in soft upright bands; narrow edges, and one fine joint every two metres."""
    c = lin('b6bcbe'); e = w*math.tan(math.pi/8); n = 6 if near() else 3 if not far() else 1; rows = 4 if not far() else 1; rnd_ = random.Random(3)
    for k in range(8):
        a = math.tau*k/8; d = polar(w, a); t = V((-math.sin(a), math.cos(a), 0)); near_ = lambda u: a+(u-.5)*.75; tone = lambda q: .62+.75*max(0, math.cos(q+1.45))**10+.55*max(0, math.cos(q-.3))**8+.6*max(0, math.cos(q-2.7))**10+.5*max(0, math.cos(q+2.9))**10
        for j in range(rows):
            lo, hi = z0+(z1-z0)*j/rows, z0+(z1-z0)*(j+1)/rows; v = rnd_.uniform(.97, 1.03); pts = [d+t*e*(2*i/n-1)+UP*z for z in (lo, hi) for i in range(n+1)]; faces(STAINLESS, pts, [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [[min(1., x*tone(near_(i/n))*v) for x in c] for _ in (0, 1) for i in range(n+1)], [((k*2.07+e*2*i/n)*.4, z*.4) for z in (lo, hi) for i in range(n+1)])
            if j and not far(): tint(.42, '6d7476'); bar(COAT, d+t*(.02-e)+UP*lo, d+t*(e-.02)+UP*lo, .012, .035)
        tint(.9, '9ba1a3'); far() or bar(STAINLESS, d+t*e+UP*z0, d+t*e+UP*z1, .075)
def drum_(i):
    c = AT[i]; band = (Z2-1.55, Z2-.35)
    with here(*c):
        if G == 1:
            hoops = (11.0, 14.3, 16.5); runs = streaks(R, hoops+(Z2, 15.4, 12.9), 5+i, 46); towers.courses(R, Z1-.02, Z2, 5, BODY, 7+4*i, runs)
            for z in hoops: tint(.75, '3d3935'); rev(PAINT, [(z-.10, R-.02), (z-.10, R+.08), (z+.10, R+.08), (z+.10, R-.02)], 50); near() and [box(IRON, polar(R+.10, math.tau*k/24, z), (.05, .08, .08), math.tau*k/24) for k in range(24)]
            hz = head(R, Z2, R*.5, .62, BODY, 9+i, streaks(R, (Z2+.6, Z2+1.), 8+i, 24)); wrap(R, *band, BAND, 3+i)
        elif G == 2:
            towers.courses(R, Z1-.02, Z2, 5, BODY, 7+4*i, [])
            for z in (10.6, 13.6, 17.4): tint(.8, IRONP); far() or rev(PAINT, [(z-.06, R-.02), (z-.06, R+.05), (z+.06, R+.05), (z+.06, R-.02)], 50)
            hz = head(R, Z2, R*.5, .62, BODY, 9+i); wrap(R, *band, BAND, 3)
        else:
            q = lin(BODY); rev(COAT, [(Z1-.02, R), (Z1+.6, R)], 48, [q]*2); rev(COAT, [(19.3, R), (Z2, R)], 56, [q]*2); hz = head(R, Z2, R*.5, .62, BODY, 9); wrap(R, *band, BAND, 3)
            w = 2.5; L = lambda levels, v=1., skin=None: loft(-w, w, -w, w, w*(2-math.sqrt(2)), levels, STAINLESS, INOX, v, skin, seed=5+i)
            foot = L([(10.0, .34), (10.5, 0)], 1.3); lid = L([(18.9, 0), (19.45, .30)], 1.3); smooth_panels(w, 10.5, 18.9); far() or [trim(q, .06, '9ba1a3', ends=e_) for q, e_ in ((foot, (False, False)), (lid, (False, True)))]
            # The one cable duct, from the foot to the drill cabin.
            a = math.radians(-67.5); tint(.9, GREYP); g.hexa(COAT, [polar(r, a, z)+V((-math.sin(a), math.cos(a), 0))*s for z in (ZT+.75, ZD-.1) for r, s in ((2.3, -.17), (2.78, -.17), (2.78, .17), (2.3, .17))])
        neck(hz, .62, IRONP if G < 3 else STEELP, .4); m = PAINT if G < 3 else ZINC; tint(.8, IRONP if G < 3 else STEELP); rev(m, [(hz+.2, .58), (ZD+.30, .58), (ZD+.30, .86), (ZD+.46, .86), (ZD+.46, .2)], 32); near() and bolts(ZD+.48, .74, 14, .07)
    if G == 1: [patch(c, R, a+.3*i, z, w, h, hue) for a, z, w, h, hue in ((-1.95, 11.35, 1.1, 1.5, 'cbc4b0'), (-1.25, 14.55, 1.0, 1.4, '8d8d88'), (-.62, 9.8, 1.1, 1.0, 'c9c6bd'), (-.35, 12.7, 1.0, 1.3, '9a988f'), (-2.3, 14.6, .9, 1.4, 'a59a80'))]
    # Walkways, joined to each other, to the frame behind and to the ladder in front; slim round pillars against their edge.
    inner = R+.10 if G < 3 else 2.76; last = i == len(AT)-1; gates = (math.pi/2,)+((math.radians(-52.5),) if last else (0.,))+((math.pi,) if i else ())
    for z in LEVELS: gallery(c, inner if z < 19 or G < 3 else R+.05, RD, z, 36, gates, R if G < 3 else None)
    m = PAINT if G < 3 else ZINC; hue = IRONP if G == 1 else FRH
    with here(*c):
        for k, q in enumerate(math.radians(a) for a in ((-160, -112, -68, -20), (-160, -112, -72, -20))[last]):
            p = polar(RD+.09, q); tint(.85, hue)
            with here(p.x, p.y):
                rev(m, [(ZT+.6, .115), (ZD-.12, .115)], 12); 
                if far(): continue
                tint(.7, hue); rev(m, [(ZT+.68, .24), (ZT+.76, .24), (ZT+.76, .11)], 12); near() and [rev(m, [(z-.34, .115), (z-.34, .16), (z+.02, .16), (z+.02, .115)], 12) for z in LEVELS]
def chutes():
    for x, y in AT:
        a, b = V((x, y-.35, 5.55)), V((x, 10.35, 3.05)); u = (b-a).normalized(); hue = IRONP if G < 3 else STEELP; m = PAINT if G < 3 else ZINC
        tint(.8, hue)
        with here(x, y): rev(m, [(4.75, 0), (4.75, .9), (5.98, .9)], 28)
        tube(m, [a, b], .82, 24)
        with spot(b, u):
            tint(.7, hue); rev(m, [(-.16, .8), (-.16, .98), (0, .98), (0, .76)], 28); tint(.10); rev(BLACK, [(-.02, .78), (-.03, 0)], 24)
        if far(): continue
        for t in (.28, .62):
            with spot(a.lerp(b, t), u): tint(.65, hue); rev(m, [(-.06, .8), (-.06, .93), (.06, .93), (.06, .8)], 28)
        p = a.lerp(b, .62); n = fr(.8); [bar(n, (x+s*.98, p.y, T), (x+s*.98, p.y, p.z+.1), .16) for s in (-1, 1)]; bar(n, (x-1.05, p.y, p.z-.95), (x+1.05, p.y, p.z-.95), .16)


# ------------------------------------------------------------------ the frame behind, the drilling deck and the derricks
def frame_():
    """A braced frame of many floors over the lying drums. It carries the drilling deck, the pipes, stairs and a lift with its hoist house."""
    F = (ZT+.7,)+LEVELS; w = .30
    for x in X:
        for y in Y:
            m = fr(.85); ibeam(m, (x, y, T), (x, y, ZD-.1), w, w, .05) if near() else bar(m, (x, y, T), (x, y, ZD-.1), w); tint(.72); box(CON, (x, y, .30), (.7, .7, .3)); 
    for i, z in enumerate(F+(ZD,)):
        lo = F[i-1] if i else .4; m = fr(.85); [ibeam(m, (X[0], y, z-.26), (X[-1], y, z-.26), .34, .24, .04) if near() else bar(m, (X[0], y, z-.26), (X[-1], y, z-.26), .24, .34) for y in Y]; far() or [bar(fr(.8), (x, Y[0], z-.26), (x, Y[1], z-.26), .2, .30) for x in X]
        if i and not far():
            for y in Y:
                for a, b in zip(X, X[1:]): c = (a+b)/2; m = fr(.8); bar(m, (a, y, z-2.), (c, y, z-.4), .13); bar(m, (b, y, z-2.), (c, y, z-.4), .13)
        for x in (X[0], X[-1]):
            if G == 1 and i == 0 and x > 1: [bar(fr(.8), (x, y, 5.2), (x, y+s*1.5, z-.42), .16) for y, s in ((Y[0], 1), (Y[1], -1))]; continue        # the lying drum sticks out here
            cross((x, Y[0], lo), (x, Y[1], lo), (x, Y[1], z-.42), (x, Y[0], z-.42), .16)
        hole = None
        if i:                       # stairs between the floors, on alternate sides
            a, b = STAIR if i % 2 else STAIR[::-1]; y0, y1 = 22.15, 22.95; q = (min(a+(b-a)*.35, b), max(a+(b-a)*.35, b)); hole = (*q, y0-.05, y1+.05); m = fr(.8)
            [bar(m, (a, y, lo+.05), (b, y, z-.02), .06, .24) for y in (y0, y1)]; tint(.95, RAIL); far() or [bar(PAINT, (a, y, lo+e), (b, y, z+e), .05) for y in (y0, y1) for e in (.55, 1.05)]
            n = round((z-lo)/.24); tint(.6, IRONP); far() or [box(PAINT, (a+(b-a)*k/n, (y0+y1)/2, lo+(z-lo)*k/n), (.24, y1-y0, .04)) for k in range(1, n) if near() or k % 3 == 0]; far() and bar(PAINT, (a, 22.55, lo), (b, 22.55, z), .7, .10)
        if z < ZD:
            plate_(X[0]-.1, X[-1]+.1, Y[0]-.15, Y[1]+.5, z, hole); x0, x1, y0, y1 = X[0]-.1, X[-1]+.1, Y[0]-.15, Y[1]+.45; [fence([(*p, z), (*q_, z)]) for p, q_ in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)))]
            gaps = (x0,)+tuple(c[0]+s*.45 for c in AT for s in (-1, 1))+(x1,) if i else (x0, x1); [fence([(a_, y0, z), (b_, y0, z)]) for a_, b_ in zip(gaps[::2], gaps[1::2])]
        else:
            plate_(.55, DR, 19.2, 23.8, ZD, hole); plate_(.55, DE, 12.35, 19.2, ZD); L0, L1 = LAD_X-.42, LAD_X+.42
            fence([(L0, 12.4, ZD), (.6, 12.4, ZD), (.6, 23.75, ZD), (DR-.05, 23.75, ZD)]+([(DR-.05, 19.2, ZD), (DE-.05, 19.2, ZD)] if G > 1 else [])+[(DE-.05, 12.4, ZD), (L1, 12.4, ZD)]); n = q[0]-.1, q[1]+.1; far() or fence([(n[0], 22.0, ZD), (n[1], 22.0, ZD)])
            for y in (12.5, 15.7, 18.9): m = fr(.85); cut_ = [.6]+[c[0]+s*.9 for c in AT for s in (-1, 1)]+[DE-.05]; bar(m, (.6, y, ZD-.28), (DE-.05, y, ZD-.28), .22, .38) if y != 15.7 or far() else [bar(m, (a_, y, ZD-.28), (b_, y, ZD-.28), .22, .38) for a_, b_ in zip(cut_[::2], cut_[1::2])]
            far() or [bar(fr(.8), (x, 12.4, ZD-.25), (x, 19., ZD-.25), .2, .30) for x in ((.7, 7.25, 13.6) if G > 1 else (.7, DE-.15))]
    # The closed strip of ribbed sheet under the deck, a store for drill rods and hoses.
    z0 = max(LEVELS[-1]+1.4, ZD-2.6); ribbed(X[0]-.22, X[-1]+.22, Y[0]+.25, Y[1]+.22, z0, ZD-.12, seed=4); fr(.7); block(X[0]-.2, X[-1]+.2, Y[0]+.27, Y[1]+.2, z0-.06, z0, PAINT)
    if G > 1: tint(1., '20292d'); block(X[0]+1., X[-1]-1., Y[1]+.26, Y[1]+.31, ZD-1.45, ZD-.75, COAT); tint(.9, STEELP); far() or [bar(ZINC, (x, Y[1]+.33, ZD-1.5), (x, Y[1]+.33, ZD-.7), .06) for x in [X[0]+1.+1.26*k for k in range(9)]]
    # The lift: a shaft in ribbed sheet with the hoist house on top.
    H = ZD+(3.2, 4.4, 4.8)[G-1]; ribbed(1.05, 3.45, 19.4, 21.8, T, H, seed=9); hue = (CREAM, 'a9aaa4', BODY)[G-1]; body = loft(.72, 3.95, 19.05, 22.3, .10 if G < 3 else .42, [(H, 0), (H+2.0, 0), (H+2.35, .28)], COAT, hue, .95, (1.3, 1.2, .4, .15 if G == 1 else .03), seed=6); far() or trim(body[1:], .08, '4a5052' if G < 3 else '9ba1a3', PAINT if G < 3 else STAINLESS, (True, True))
    tint(1., '20292d'); far() or (block(1.4, 3.3, 19.02, 19.06, H+.85, H+1.5, COAT), block(3.94, 3.98, 19.7, 21.6, H+.85, H+1.5, COAT)); tint(.7, IRONP if G < 3 else STEELP); [block(1.65, 2.85, 19.30, 19.38, z, z+2.1, PAINT if G < 3 else ZINC) for z in F[1:]+(ZD,)]; far() or [block(3.48, 3.54, 19.9, 21.2, z, z+2.1, PAINT if G < 3 else ZINC) for z in (T,)]
def derricks():
    zt = TOP-1.1; bays = 5
    for i, (cx, cy) in enumerate(AT):
        legs_ = [(cx+a*Q, cy+b*Q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Z_ = [ZD+(zt-ZD)*k/bays for k in range(bays+1)]
        for p in legs_: m = fr(.9); bar(m, (*p, ZD), (*p, zt), .26); far() or (fr(.7), box(PAINT if G < 3 else ZINC, (*p, ZD+.05), (.55, .55, .08)))
        for a, b in zip(legs_, legs_[1:]+legs_[:1]):
            for z0, z1 in zip(Z_, Z_[1:]):
                bar(fr(.85), (*a, z1-.1), (*b, z1-.1), .15, .18); cross((*a, z0), (*b, z0), (*b, z1-.1), (*a, z1-.1), .12 if not far() else .16)
                if near(): c = (V((*a, (z0+z1)/2-.05))+V((*b, (z0+z1)/2-.05)))/2; fr(.75); box(PAINT if G < 3 else ZINC, c, (.34, .16, .34) if abs(a[1]-b[1]) < .1 else (.16, .34, .34))
        for z, w, k in ((ZMID, 2.75, 1), (TOP-3.9, 2.55, 0), (zt, 2.35, 0)):
            for a, b, c, d in ((-w, w, -w, -w+.72), (-w, w, w-.72, w), (-w, -w+.72, -w+.72, w-.72), (w-.72, w, -w+.72, w-.72)): plate_(cx+a, cx+b, cy+c, cy+d, z)
            side = 1 if i == 0 else -1; e = w-.05; gap = ((cx+side*e, cy-.6), (cx+side*e, cy+.6)) if k and len(AT) > 1 else None; k = k if gap else 0; brace_ = 1.3 if w > 2.7 else .8; ring_ = [(cx-side*e, cy-e), (cx+side*e, cy-e)]+([gap[0]] if k else []); ring2 = ([gap[1]] if k else [ring_[-1]])+[(cx+side*e, cy+e), (cx-side*e, cy+e), (cx-side*e, cy-e)]
            fence([(*p, z) for p in ring_]); fence([(*p, z) for p in ring2])
            if not far(): [bar(fr(.8), (cx+a*Q, cy+b*Q, z-brace_), (cx+a*(w-.12), cy+b*(w-.12), z-.10), .11) for a in (-1, 1) for b in (-1, 1)]
        # Guide rails for the drill, held at every bay.
        m = fr(.75); [bar(m, (cx+s*.80, cy, ZD+.02), (cx+s*.80, cy, zt), .14, .18) for s in (-1, 1)]; far() or [bar(fr(.8), (cx+s*.86, cy, z-.1), (cx+s*Q, cy, z-.1), .12) for z in Z_[1:] for s in (-1, 1)]
        winch(cx, cy, zt)
        # The water pipe runs up one leg; from its top the hose goes over the upper platform and down to the drill.
        s = 1 if i == 0 else -1; px, py = cx+s*(Q+.24), cy-Q-.05; zr = ZMID-.5; pipe([(px, py, ZD+.25), (px, py, zr)], .10, PIPEH, ends=False); far() or [(tint(.6, IRONP), bar(PAINT, (px, py, z), (cx+s*Q, cy-Q, z), .07)) for z in (ZD+1.5, zr-.6)]
        o = cx-s*2.72; tint(.9); far() or cable([(px, py, zr), (px, cy-2.93, zr+.35), (px, cy-2.95, ZMID+1.6), (px-s*.2, cy-2.72, TOP-4.6), (px-s*.4, cy-2.62, TOP-2.4), (cx+s*.45, cy-.7, TOP-1.75), (cx+s*.25, cy-.12, TOP-1.6)], .075, .4)
        if G == 2:
            x0, x1, y0, y1 = cx-1.3, cx+.4, 12.75, 13.7; tint(1., 'a9aaa4'); block(x0, x1, y0, y1, ZD, ZD+2.15, COAT); tint(.8, 'a9aaa4'); block(x0-.08, x1+.08, y0-.08, y1+.03, ZD+2.15, ZD+2.24, COAT); tint(1., '20292d'); block(x0+.16, x1-.16, y0-.03, y0+.01, ZD+.95, ZD+1.85, COAT); far() or (block(x1-.01, x1+.03, y0+.15, y1-.15, ZD+.95, ZD+1.85, COAT), tint(.7, IRONP), bar(PAINT, ((x0+x1)/2, y0-.04, ZD+.95), ((x0+x1)/2, y0-.04, ZD+1.85), .05))
        if G == 3:
            k = 2.2; cab_ = loft(cx-k, cx+k, cy-k, cy+k, .55, [(ZD, 0), (ZD+2.85, 0), (ZD+3.45, .42)], COAT, BODY, 1., (1.7, 1.5, .4, .02), seed=3+i); trim(cab_[1:], .06, '9ba1a3', ends=(True, False)); k += .025; loft(cx-k, cx+k, cy-k, cy+k, .55, [(ZD+1.2, 0), (ZD+2.25, 0)], COAT, '1c2428', 1., (1.1, 2., .1, .02)); k += .01; loft(cx-k, cx+k, cy-k, cy+k, .55, [(ZD+.12, 0), (ZD+.42, 0)], COAT, BAND, 1., None)
            with here(cx, cy): tint(.85, STEELP); rev(ZINC, [(ZD+3.40, .72), (ZD+3.58, .72), (ZD+3.62, .60), (ZD+3.80, .60), (ZD+3.80, .34)], 28); tint(.12); rev(BLACK, [(ZD+3.79, .34), (ZD+3.70, .1)], 20)      # where the drill rod goes in
            tint(.85, STEELP); far() or [block(cx-.5, cx+.5, cy-2.26, cy-2.23, ZD+.05, ZD+1.15, ZINC)]
    if len(AT) < 2: return
    # A bridge between the derricks half-way up, and a truss that stiffens them near the top.
    a, b = AT[0][0]+2.75, AT[1][0]-2.75; y = AT[0][1]; plate_(a, b, y-.6, y+.6, ZMID); [fence([(a, y+s*.57, ZMID), (b, y+s*.57, ZMID)]) for s in (-1, 1)]; z = TOP-3.5; a, b = AT[0][0]+Q, AT[1][0]-Q
    for s in (-1, 1) if not far() else (): m = fr(.85); [bar(m, (a, y+s*Q, z+q), (b, y+s*Q, z+q), .14) for q in (0, 1.2)]; [bar(m, (a+(b-a)*k/3, y+s*Q, z+(1.2 if k % 2 else 0)), (a+(b-a)*(k+1)/3, y+s*Q, z+(0 if k % 2 else 1.2)), .09) for k in range(3)]
def winch(x, y, z):
    """The rope drum that lifts the drill, on the top platform."""
    hue = {1: '4d4a46', 2: 'b98a1f', 3: STEELP}[G]; m = PAINT if G < 3 else ZINC; fr(.8); block(x-1.5, x+1.5, y-.75, y-.45, z-.02, z+.08, PAINT if G < 3 else ZINC); block(x-1.5, x+1.5, y+.45, y+.75, z-.02, z+.08, PAINT if G < 3 else ZINC); tint(.9, hue); block(x-1.05, x+1.15, y-.62, y+.62, z+.08, z+.20, m)
    for s in (-1, 1): q = V((x+s*.72, y, 0)); solid_x(m, [(y-.55, z+.2), (y+.55, z+.2), (y+.34, z+.98), (y-.34, z+.98)], q.x-.06, q.x+.06)
    with spot((x-.66, y, z+.60), 'X'): tint(.30, '3a3d3f'); rev(PAINT if G < 3 else COAT, [(0, .42), (1.32, .42)] if not near() else [(q, .42 if k % 2 else .385) for k, q in enumerate([1.32*j/22 for j in range(23)])], 24)
    with spot((x+.78, y, z+.60), 'X'): tint(.8, '4b5357'); rev(PAINT, [(0, .30), (.62, .30), (.70, .2), (.70, 0)], 20)
def solid_x(m, poly, x0, x1):
    """As `solid`, with the outline in y and z."""
    with placed(Matrix.Rotation(math.pi/2, 4, 'Z')): solid(m, poly, -x1, -x0)
def ladder_way():
    """One ladder from the ground to the drilling deck, with a landing at every walkway."""
    y = 12.13; ladder((LAD_X-.24, y, 0), (LAD_X+.24, y, 0), T, ZD+1.1, YELLOW, PAINT if G == 1 else COAT, (0, -1, 0))
    for z in LEVELS:
        plate_(LAD_X-.42, LAD_X+.42, 12.26, 13.32, z); far() or [fence([(LAD_X+s*.42, 12.3, z), (LAD_X+s*.42, 13.1, z)]) for s in (-1, 1)]; far() or [bar(fr(.8), (LAD_X+s*.36, 12.3, z-.12), (LAD_X+s*.36, 13.6, z-.12), .08, .14) for s in (-1, 1)]
    for z in (4.4, 7.6): tint(.6, IRONP); far() or [bar(PAINT, (LAD_X+s*.24, y, z), (LAD_X+s*.24-.3, 13.45, max(z, ZT+.2)), .07) for s in (-1, 1)] if z > 7 else None
    if len(AT) < 2: return
    a, b = AT[0][0]+RD-.12, AT[1][0]-RD+.12; far() or [plate_(a, b, 15.3, 16.1, z+.01) for z in LEVELS]


# ------------------------------------------------------------------ pit, crane, hopper
def pit_():
    x0, x1, y0, y1 = PIT; t = .3; h, back_ = (2.3, 2.6, 2.6)[G-1], 2.0; step = 1.7 if not far() else 99; e = random.Random(5)
    for a, b, c, d, top in ((x0-t, x1+t, y0-t, y0, 1.35), (x0-t, x0, y0, y1, h), (x1, x1+t, y0, y1, h), (x0-t, x1+t, y1, y1+t, back_)):
        n = max(1, round(max(b-a, d-c)/step))
        for i in range(n):
            u = lambda p, q, k: p+(q-p)*k/n; box_ = (u(a, b, i), u(a, b, i+1), c, d) if b-a > d-c else (a, b, u(c, d, i), u(c, d, i+1)); tint(e.uniform(.52, .80) if G == 1 else e.uniform(.76, .86)); block(*box_, T, top, CON)
        fr(.7); far() or block(a-.03, b+.03, c-.03, d+.03, top, top+.07, PAINT)          # steel over the edge, where the grab knocks
    if G == 1 and not far(): [(tint(.8, SHEET), corrugated((x1+t+.02, 4.3+1.5*i, T), UP*(h-.2), (0, 1.35, 0), ZINC, .22, .03, (i*.3, .2), rusting(i*.13+.1, 1.))) for i in (0, 2)]
    cones = ((9.0, 7.2, 2.6, 2.1), (4.2, 8.2, 2.6, 2.7), (6.6, 5.9, 1.6, .9)) if G == 1 else ((9.4, 8.0, 2.5, 2.7), (4.2, 8.2, 2.5, 2.6), (6.8, 6.0, 1.8, 1.1))
    heap(x0, x1, y0, y1, lambda x, y: T+.18+max(0, *(q*(1-math.hypot(x-a, y-b)/(r*1.35)) for a, b, r, q in cones)), 170, .16, 3)
def crane_way():
    """The runway on round posts that carries the crane over the pit."""
    m = PAINT if G < 3 else ZINC
    for x in RAILX:
        for y in (3.75, 7.1, 10.4):
            with here(x, y): tint(.74); rev(CON, [(T, .34), (.5, .34), (.5, 0)], 16); fr(.85); rev(m, [(.5, .19), (ZC-.05, .19), (ZC-.05, .30), (ZC, .30)], 16)
        q = fr(.85); ibeam(q, (x, 3.3, ZC+.18), (x, 10.95, ZC+.18), .36, .28, .05); tint(.55, STEELP); far() or bar(ZINC, (x, 3.3, ZC+.385), (x, 10.95, ZC+.385), .07, .05); far() or [bar(fr(.8), (x, 7.1+s*1.3, ZC-.02), (x, 7.1+s*.1, ZC-1.3), .11) for s in (-1, 1)]
def bridge():
    m = PAINT if G < 3 else COAT; L = (RAILX[1]-RAILX[0])/2; hue = CRANEH
    for s in (-1, 1): tint(.95, hue); box(m, (0, s*.62, .52), (2*L+.5, .30, .62)); far() or (tint(.75, hue), box(m, (0, s*.62, .85), (2*L+.5, .38, .05)), box(m, (0, s*.62, .19), (2*L+.5, .38, .05))); tint(.5, STEELP); far() or box(ZINC, (0, s*.62, .895), (2*L, .06, .05))
    for s in (-1, 1): tint(.8, hue); box(m, (s*L, 0, .22), (.30, 2.2, .26)); far() or [cyl((s*L-.09, y, .13), 'X', .13, .18, '3a3d3f') for y in (-.9, .9)]
    if G > 1 and near(): tint(.95, hue); [bar(m, (-L, .84, z), (L, .84, z), .04) for z in (1.35, 1.85)]; [bar(m, (-L+2*L*k/9, .84, .85), (-L+2*L*k/9, .84, 1.85), .04) for k in range(10)]; tint(.5); box(ZINC, (0, .86, .87), (2*L, .35, .04))
def cyl(p, axis, r, L, hue, m=None, n=18):
    with spot(p, axis): tint(.9, hue); rev(m or PAINT, [(0, 0), (0, r), (L, r), (L, 0)], n)
def trolley():
    hue = {1: '4f5653', 2: 'b0b1ab', 3: STEELP}[G]; m = PAINT if G < 3 else ZINC; fr(.75); [box(PAINT if G < 3 else ZINC, (0, s*.62, .14), (1.7, .22, .16)) for s in (-1, 1)]; far() or [cyl((x, s*.62-.05, .09), 'Y', .09, .1, '3a3d3f') for x in (-.6, .6) for s in (-1, 1)]; fr(.7); [box(PAINT if G < 3 else ZINC, (s*.7, 0, .14), (.2, 1.4, .16)) for s in (-1, 1)]
    tint(.95, hue); box(m, (-.05, -.42, .58), (1.25, .55, .72)); cyl((-.72, .22, .55), 'X', .27, 1.4, '3a3d3f'); far() or [box(m, (x, .22, .42), (.07, .6, .44)) for x in (-.72, .68)]
def rope_pair(d):
    def draw(): tint(.25, '3a3d3f'); [bar(PAINT if G < 3 else COAT, (s*d, 0, 0), (s*d, 0, -1), .045) for s in (-1, 1)]
    return draw
def drill_rope(): tint(.25, '3a3d3f'); m = PAINT if G < 3 else COAT; [bar(m, (s*.18, 0, 0), (s*.18, 0, -1), .05) for s in (-1, 1)]; far() or tube(BLACK, [(.25, -.12, 0), (.25, -.12, -1)], .07, 8)
def grab():
    """The head of the grab; the jaws hang from it."""
    m = PAINT if G < 3 else ZINC; hue = '3f4040' if G < 3 else STEELP; tint(.9, hue); box(m, (0, 0, -.12), (.95, .42, .24)); far() or [cyl((x, -.08, .06), 'Y', .13, .16, '4a4d4f') for x in (-.26, .26)]
    if not far(): tint(.75, hue); [bar(m, (s*.42, y, -.2), (s*.52, y, -.78), .07) for s in (-1, 1) for y in (-.24, .24)]; tube(ZINC, [(0, 0, -.2), (0, 0, -.72)], .07, 10)
    tint(.7, hue); box(m, (0, 0, -.72), (.36, .72, .16))
def jaw(s):
    def draw():
        m = PAINT if G < 3 else ZINC; hue = '35383a' if G < 3 else STEELP; tint(.95, hue); outline = [(0, .02), (s*.52, .04), (s*.76, -.16), (s*.70, -.44), (s*.40, -.66), (s*.02, -.74)]; solid(m, outline, -.40, .40)
        if near(): tint(.6, hue); [box(m, (s*.09, y, -.74), (.16, .09, .16)) for y in (-.3, 0, .3)]; [bar(m, (s*.76, y, -.16), (s*.70, y, -.44), .05) for y in (-.38, 0, .38)]
    return draw
def hopper():
    """Coke slides from the pit's edge, under the crane's rail, into this hopper."""
    x0, x1, y0, y1 = HOP; xm, ym = (x0+x1)/2, (y0+y1)/2; m, hue = (COAT, CREAM) if G < 3 else (STAINLESS, INOX); body = loft(x0, x1, y0, y1, .10 if G < 3 else .28, [(1.75, .52), (2.7, 0), (4.2, 0)], m, hue, .95 if G < 3 else 1.3, (1.2, 1.3, .4, .25 if G == 1 else .03), seed=8); far() or trim(body, .08, {1: '4b4743', 2: '4a5052', 3: '9ba1a3'}[G], PAINT if G < 3 else STAINLESS, (False, True))
    heap(x0+.12, x1-.12, y0+.12, y1-.12, lambda x, y: 4.31+.32*max(0, 1-math.hypot(x-xm, y-ym)/1.1), 40, .12, 6)
    for x in (x0+.06, x1-.06):
        for y in (y0+.06, y1-.06): bar(fr(.85), (x, y, T), (x, y, 3.2), .16); tint(.7); far() or box(CON, (x, y, .24), (.36, .36, .2))
    far() or [bar(fr(.8), a, b, .08) for a, b in (((x0+.06, y0+.06, .5), (x1-.06, y0+.06, 1.9)), ((x1-.06, y0+.06, .5), (x0+.06, y0+.06, 1.9)))]
    a, b = V((11.0, ym, 5.45)), V((13.75, ym, 4.32)); hue = IRONP if G < 3 else STEELP; mm = PAINT if G < 3 else ZINC; tint(.75, hue); bar(mm, a, b, 1.5, .07); [bar(mm, a+V((0, s*.75, .2)), b+V((0, s*.75, .2)), .06, .5) for s in (-1, 1)]; tint(.7, hue); bar(mm, a+V((.0, -.75, .22)), a+V((.0, .75, .22)), .06, .45)
    if not far(): tint(.13); bar(BLACK, a+V((.3, 0, .06)), b+V((-.2, 0, .06)), 1.25, .06); e = random.Random(4); near() and [stone(a.lerp(b, e.uniform(.15, .95))+V((0, e.uniform(-.55, .55), .10)), .13, e) for _ in range(26)]
    z_ = lambda x: 5.45-(x-11.)*1.13/2.75; [bar(fr(.8), (12.05, ym+s*.72, PIT_TOP()), (12.05, ym+s*.72, z_(12.05)), .13) for s in (-1, 1)]
def PIT_TOP(): return (2.3, 2.6, 2.6)[G-1]


# ------------------------------------------------------------------ oil and gas
def joints(ps, r):
    far() or [collar(p, d, r, SEAM if G == 1 else PIPEH, 1.42, .07) for p, d in ps]
def residue():
    r = .24; hue = '4b5054' if G < 3 else STEELP; mouth((0, IN_Y, LOW), (-1, 0, 0), r, PIPEH)
    # Through the pumps, along the west side, up to the feet of both drums.
    steel_pipe([(.06, IN_Y, LOW), (1.55, IN_Y, LOW), (1.55, IN_Y, .98), (2.0, IN_Y, .98)], r, bend=.35, ends=False); valve((.85, IN_Y, LOW+.06), (0, 0, 1), .24, .46)
    pump(3.3, IN_Y, math.pi/2, .95, hue, False); px = 3.3-.95*.95; pumps = [(px, 1)]
    if G < 3: pump(6.7, IN_Y, math.pi/2, .95, hue, False); pumps.append((6.7-.95*.95, 2)); steel_pipe([(1.55, IN_Y, .98), (1.55, .28, .98), (5.05, .28, .98), (5.05, IN_Y, .98), (5.4, IN_Y, .98)], .18, bend=.3, ends=False)
    zp = 2.05; steel_pipe([(px, IN_Y, 1.4), (px, IN_Y, zp), (px, 2.75, zp), (.45, 2.75, zp), (.45, 12.6, zp), (.45, 12.6, 7.05), (AT[-1][0]+(0 if G == 2 else 3.1 if G > 2 else 5.9), 12.6, 7.05)]+([(9.85, 13.3, 7.05), (9.85, 13.3, 3.2)] if G == 1 else []), r, bend=.55, ends=False)
    if G < 3: steel_pipe([(pumps[1][0], IN_Y, 1.4), (pumps[1][0], IN_Y, zp), (pumps[1][0], 2.75, zp), (px-.1, 2.75, zp)], .18, bend=.4, ends=False)
    if G == 2: cap((AT[1][0], 12.6, 7.05), 'X', r, ZINC if PIPEH == STEELP else PAINT)
    for c in AT: steel_pipe([(c[0], 12.6, 7.05), (c[0], 14.75, 7.05)], .18, ends=False); joints([((c[0], 13.0, 7.05), (0, 1, 0)), ((c[0], 14.55, 7.05), (0, 1, 0))], .18); valve((c[0], 13.7, 7.11), (0, 0, 1), .20, .34)
    joints([((px, IN_Y, 1.55), UP), ((.45, 5.2, zp), (0, 1, 0)), ((.45, 9., zp), (0, 1, 0)), ((.45, 12.6, 4.4), UP), ((2.3, 12.6, 7.05), (1, 0, 0)), ((7.25, 12.6, 7.05), (1, 0, 0))], r)
    if not far(): [(tint(.62, IRONP), bar(PAINT, (.45, y, T), (.45, y, zp-.22), .13), box(PAINT, (.45, y, zp-.25), (.45, .16, .06))) for y in (4., 6.9, 9.8)]; [(tint(.62, IRONP), bar(PAINT, (x, 12.6, 7.3), (x, 13.1, ZT+.05), .08)) for x in ((3.2, 9.8) if G > 1 else (3.2,))]; gauge((px-.0, IN_Y-.28, 1.75), '-Y', .13)
def vapour():
    """From both heads over to the frame, down through its floors and across to the oil column."""
    xs = (4.08, 10.75); r = .32; y = 20.25; z = Z2+R*.5-.35
    for x, c in zip(xs, AT): top = ZD-.92; steel_pipe([(x, 16.95, Z2+.55), (x, 16.95, top), (x, y, top), (x, y, HEAD_Z)], r, bend=.55, ends=False); joints([((x, 16.95, Z2+.98 if G < 3 else Z2+.98), UP), ((x, 18.5, top), (0, 1, 0)), ((x, y, (HEAD_Z+top)/2), UP), ((x, y, HEAD_Z+.75), UP)], r)
    R_ = .38; steel_pipe([(xs[0]-.35, y, HEAD_Z), (COL[0], y, HEAD_Z), (COL[0], COL[1]-1.40, HEAD_Z)], R_, bend=.5, ends=False); cap((xs[0]-.35, y, HEAD_Z), '-X', R_, ZINC if PIPEH == STEELP else PAINT); joints([((x, y, HEAD_Z), (1, 0, 0)) for x in ((7.4, 13.4, 16.1) if G > 1 else (6.2, 8.6, 11.2, 14.4, 16.1))], R_); G > 1 and gleam((13.5, y, HEAD_Z), (16.0, y, HEAD_Z), R_, .8)
def column_():
    r = 1.45; h = COLH; decks = (8.5, (15.6, 16.5, 17.5)[G-1], h-4.1); a = math.radians(-52); m = PAINT
    if G == 1:
        with here(*COL):
            hoops = (6.6, 12.4, 18.4); runs = streaks(r, hoops+(h-1.2, h-4., 10.), 6, 44); tint(.72); rev(CON, [(T, 1.85), (.42, 1.85), (.42, 0)], 32); tint(.6, '3d3935'); rev(PAINT, [(.42, 1.7), (.56, 1.7), (.56, 1.4)], 36); near() and bolts(.58, 1.6, 20, .08); towers.courses(r, .5, h-1.2, 6, CREAM, 14, runs); top = head(r, h-1.2, .95, .40, CREAM, 4, runs)
            for z in hoops: tint(.6, '3d3935'); far() or rev(PAINT, [(z-.07, r-.02), (z-.07, r+.06), (z+.07, r+.06), (z+.07, r-.02)], 44)
            wrap(r, h-3.95, h-3.1, BAND, 6); neck(top, .36, '3d3935', .3)
        [patch(COL, r, *q) for q in ((-1.3, 11., .9, 1.1, 'c9c6bd'), (-.7, 5.4, .9, 1.2, '9a988f'), (-1.7, 17.6, .8, 1., 'cbc4b0'))]
    else: top = can(*COL, r, 1.2, h-.75, ((h-3.1, .85),) if G == 2 else ((h-3.2, 1.2),), 12, .36)
    [gallery(COL, r+.10, 2.32, z, 28, (a,), r) for z in decks]; way_up(COL, 2.32, a, decks, True, r)
    if not far():
        with here(*COL): [towers.manway(r, math.radians(-100), z, .40) for z in (3.2, decks[0]+1.1, decks[1]+1.1)]
    # What leaves the top comes down at the back into the second lying drum; heavy oil leaves the side for the east edge.
    k = .24; p = V((*COL, 0))+polar(1.83, math.radians(135)); zt = top+1.0; zc = 7.35 if G == 1 else 4.55; steel_pipe([(*COL, top+.1), (*COL, zt), (p.x, p.y, zt), (p.x, p.y, zc)]+([(p.x, 22.6, zc), (9.0, 22.6, zc)] if G == 1 else [(p.x, 22.9, 4.55), (10.1, 22.9, 4.55), (10.1, 21.2, 4.55), (10.1, 21.2, 3.0)]), k, bend=.5, ends=False); joints([((p.x, p.y, z), UP) for z in [zt-1.2]+[(6.4 if G > 1 else 9.9)+4.6*i for i in range(round((h-(9 if G > 1 else 12))/4.6))]]+([((14.8, 22.9, 4.55), (1, 0, 0)), ((10.1, 21.2, 3.2), UP)] if G > 1 else [((14.9, 22.6, zc), (1, 0, 0))]), k)
    far() or [(tint(.6, IRONP), bar(PAINT, V((*COL, z))+polar(r, math.radians(135)), (p.x, p.y, z), .10)) for z in ((5.6, 11.9, 20.) if G > 1 else (8.0, 12.4, 19.5))]
    x = 19.5; steel_pipe([(COL[0]+1.38, OIL_Y, 5.6), (x, OIL_Y, 5.6), (x, OIL_Y, LOW), (W-.06, OIL_Y, LOW)], .19, bend=.32, ends=False); mouth((W, OIL_Y, LOW), (1, 0, 0), .19, PIPEH); joints([((x, OIL_Y, 4.6), UP), ((x, OIL_Y, 2.4), UP)], .19); valve((x, OIL_Y-.05, 1.55), (0, -1, 0), .20, .36)
def receivers():
    """Under the frame two lying drums part light oil, water and gas."""
    y, z, r = 21.2, 1.95, 1.2; f = (.15, .85)
    if G == 1: old_tank((4.3, y, z), 3.8, r, TEALP, 'X', [(1.3, .3, .2), (2.6, -.3, .2)], 4, .55, '3f382f', feet=f); old_tank((9.05, y, z), 3.6, r, 'a3a49e', 'X', [(1.1, .4, .2), (2.8, .3, .2)], 5, .6, '5b4a3c', feet=f)
    else: vessel((4.3, y, z), 3.8, r, TEALP, 'X', feet=f, seed=4); vessel((9.05, y, z), 3.6, r, BODY if G == 2 else STEELP, 'X', feet=f, seed=5)
    steel_pipe([(7.95, y, z), (9.2, y, z)], .22, ends=False); joints([((8.42, y, z), (1, 0, 0)), ((8.72, y, z), (1, 0, 0))], .22)
    for x in (NAPHTHA_X-.0, WATER_X): steel_pipe([(x, y+.2, 1.0), (x, y+.2, LOW), (x, D-.06, LOW)], .17, bend=.22, ends=False); mouth((x, D, LOW), (0, 1, 0), .17, PIPEH); valve((x, 22.95, LOW+.05), (0, 0, 1), .19, .34)
    steel_pipe([(12.0, y, z+r-.1), (12.0, y, 3.65), (12.0, 22.9, 3.65), (GAS_X, 22.9, 3.65), (GAS_X, 22.9, PORT), (GAS_X, D-.06, PORT)], .17, bend=.32, ends=False); mouth((GAS_X, D, PORT), (0, 1, 0), .17, PIPEH); joints([((12.0, y, 3.3), UP), ((13.8, 22.9, 3.65), (1, 0, 0)), ((GAS_X, 22.9, 2.), UP)], .17); valve((GAS_X, 22.85, 1.25), (0, -1, 0), .17, .3)
    far() or gauge((8.05, 19.98, 2.3), '-Y', .14)
def jets():
    """Water under high pressure for the drills: at G1 from a tank in the yard, later from the water that the lying drum parts from the oil."""
    zb = ZD+.27; y = AT[0][1]-Q-.05; ends_ = [AT[0][0]+Q+.24]+[c[0]-Q-.24 for c in AT[1:]]
    if G == 1:
        c = (17.3, 13.0); runs = streaks(1.9, (2., 3.9, 5.6), 3, 26)
        with here(*c):
            tint(.72); rev(CON, [(T, 2.15), (.36, 2.15), (.36, 0)], 40); towers.courses(1.9, .36, 5.6, 3, 'b1aa98', 19, runs); [(tint(.6, '3d3935'), rev(PAINT, [(z-.07, 1.88), (z-.07, 1.97), (z+.07, 1.97), (z+.07, 1.88)], 44)) for z in (.5, 2.1, 3.85, 5.55) if not far()]
            q = lin('b1aa98', .95); rev(PAINT, [(5.58, 1.98), (5.66, 1.98), (6.15, .35), (6.15, 0)], 40, [blend(q, STAIN, .35), q, blend(q, STAIN, .25), q]); near() and [bar(PAINT, polar(1.95, a, 5.67), polar(.35, a, 6.17), .06) for a in (math.tau*k/10 for k in range(10))]
        a = math.radians(-112); p = V((*c, 0))+polar(1.98, a); s = V((-math.sin(a), math.cos(a), 0))*.22; ladder(p+polar(.16, a)-s, p+polar(.16, a)+s, T, 5.9, YELLOW, PAINT); [patch(c, 1.9, *q) for q in ((-.9, 1.4, .9, 1.1, '9a988f'), (-1.35, 3.2, 1., .9, 'c9c6bd'))]
        pump(16.0, 9.3, 0, .9, '5b6468', False); px, py = 16.0, 9.3+.95*.9; pipe([(16.0, 10.55, .88), (16.0, 11.4, .88)], .17, PIPEH, ends=False); collar((16.0, 11.2, .88), (0, 1, 0), .25, SEAM, 1.5, .05)
        xr, yr = 7.66, 13.6; pipe([(px, py, 1.3), (px, py, 2.9), (14.3, py, 2.9), (14.3, 11.35, 2.9), (xr, 11.35, 2.9), (xr, yr, 2.9), (xr, yr, zb+.05), (ends_[0], yr, zb+.05)], .11, PIPEH, bend=.3, ends=False)
        far() or [(tint(.62, IRONP), bar(PAINT, (xr, yr, z-.05), (6.86, 14.36, z-.05), .08)) for z in LEVELS]; far() or [(tint(.62, IRONP), bar(PAINT, (x, 11.35, T), (x, 11.35, 2.8), .11)) for x in (13.6, 10.6)]
    else:
        x = 7.25; pump(x, 13.0, 0, .95, '4b5054', False); steel_pipe([(x, 14.35, .93), (x, 19.55, .93), (8.56, 19.55, .93), (8.56, 21.2, .93), (8.56, 21.2, 1.8)], .13, bend=.3, ends=False); steel_pipe([(x, 13.9, 1.35), (x, 13.9, zb), ], .11, ends=False); steel_pipe([(ends_[0], y+.0, zb), (x, y, zb), (x, 13.9, zb-.05)], .11, bend=.15, ends=False); steel_pipe([(ends_[1], y, zb), (x, y, zb)], .11, ends=False)


# ------------------------------------------------------------------ G1's trough, the kiln, the feed line
def coke_yard():
    y = OUT_Y; tint(.7, IRONP); bar(PAINT, (13.75, y, .68), (W, y, .68), .84, .06); [bar(PAINT, (13.75, y+s*.42, .88), (W, y+s*.42, .88), .06, .46) for s in (-1, 1)]; heap(13.8, W-.2, y-.38, y+.38, lambda x, yy: .84+.14*max(0, 1-abs(yy-y)/.4), 60, .10, 9)
    [(bar(fr(.8), (x, y+s*.40, T), (x, y+s*.40, .68), .10)) for x in (15.6, 17.6, 19.6) for s in (-1, 1)]; far() or [bar(fr(.8), (x, y-.42, .6), (x, y+.42, .6), .10) for x in (15.6, 17.6, 19.6)]; tint(.7, IRONP); block(13.75, 14.55, y-.5, y+.5, 1.1, 1.8, PAINT)
    heap(15.2, 18.4, 1.7, 3.9, lambda x, yy: T+.01+max(0, 1.05*(1-math.hypot((x-16.8)/1.55, (yy-2.8)/1.1))), 70, .15, 7)
    [barrel(x, yy, h, T) for x, yy, h in ((14.4, .75, '5b5e5e'), (15.1, .95, 'a9a79f'), (15.8, .72, '2c5558'), (16.5, .98, '7b7d7a'))]
def recovered():
    """G1: what was found elsewhere and made to serve. Every piece is joined to the way of the oil or the gas."""
    # A tank wagon's barrel on its sleepers takes the residue that the drum has no room for.
    y, L = 13.3, 6.2; old_tank((8.3, y, 2.0), L, 1.25, '8f8570', 'X', [(1.5, .5, .3), (3.1, .3, .3), (3.1, -.4, .3), (5., .7, .2)], 8, .8, '5a3b2a', feet=(-9, -9), low=False)
    for x in (9.6, 13.2): [(tint(.8), block(x-.45, x-.12, y-1.25+q, y+1.25-q, T+.24*k, T+.23+.24*k, WOOD), block(x+.12, x+.45, y-1.25+q, y+1.25-q, T+.24*k, T+.23+.24*k, WOOD)) for k, q in ((0, 0), (1, .12), (2, .3))]; tint(.7, IRONP); solid_x(PAINT, [(y-1.1, .86), (y+1.1, .86), (y+1.0, 1.5), (y+.6, 1.02), (y-.6, 1.02), (y-1.0, 1.5)], x-.2, x+.2); far() or bands_(x, y, 2.0, 1.27)
    with here(11.4, y, 0): tint(.7, '8f8570'); rev(PAINT, [(3.15, .46), (3.55, .46), (3.55, .56), (3.62, .56), (3.68, .3), (3.68, 0)], 24)
    climb(12.2, y-1.25, T, 3.1, 'S', False); tint(.6, IRONP); far() or [bar(PAINT, (8.9, y+s*.42, 3.28), (13.9, y+s*.42, 3.28), .30, .05) for s in (-1, 1)]
    # An old riveted boiler on end: steam and oil go there when the drum is cooled down.
    c = (9.5, 16.75); r = 1.15; runs = streaks(r, (3.4, 5.9, 8.2), 9, 20)
    with here(*c):
        tint(.72); rev(CON, [(T, 1.55), (.45, 1.55), (.45, 0)], 28); [(fr(.8), bar(PAINT, polar(1.02, a, .45), polar(1.02, a, 1.7), .20)) for a in (math.tau*(k+.5)/4 for k in range(4))]; tint(.6, '6b5f50'); rev(PAINT, [(1.25, .12), (1.5, .8), (1.7, r)], 32); towers.courses(r, 1.68, 8.0, 4, '7f7667', 23, runs); top = head(r, 8.0, .75, .34, '7f7667', 5, runs); neck(top, .3, '3d3935', .3)
        for z in (1.72, 3.26, 6.42, 8.0): tint(.55, '3d3935'); far() or rev(PAINT, [(z-.08, r-.02), (z-.08, r+.07), (z+.08, r+.07), (z+.08, r-.02)], 40)
        towers.manway(r, math.radians(-70), 4.8, .42)
    [patch(c, r, *q) for q in ((-1.0, 2.1, .8, .9, 'c9c6bd'), (-.3, 5.2, .8, 1.1, '9a988f'), (-2.0, 6.6, .8, 1., 'b3a78c'))]
    steel_pipe([(c[0], 20.25, HEAD_Z), (c[0], c[1], HEAD_Z), (c[0], c[1], top+.3)], .28, bend=.5, ends=False); joints([((c[0], 19.6, HEAD_Z), (0, 1, 0)), ((c[0], 18.0, HEAD_Z), (0, 1, 0)), ((c[0], c[1], top+.9), UP)], .28); valve((c[0], 18.8, HEAD_Z+.1), (0, 0, 1), .24, .5)
    steel_pipe([(c[0], c[1]-.9, 2.6), (c[0], 15.0, 2.6), (c[0], 15.0, 2.0), (c[0], 14.4, 2.0)], .18, bend=.25, ends=False); joints([((c[0], c[1]-1.22, 2.6), (0, 1, 0))], .25)
    # A length of an old crane's jib holds up the long vapour pipe.
    lattice((13.75, 20.25, T+.1), (13.75, 20.25, HEAD_Z-.55), .85, None, 1.1, PAINT, '5a5148', 1., .85); tint(.7, IRONP); box(PAINT, (13.75, 20.25, HEAD_Z-.48), (1.0, 1.0, .12)); tint(.72); box(CON, (13.75, 20.25, .28), (1.3, 1.3, .26))
    radiators(); engine(); propane()
def sheets(p, along, across, seed):
    """Corrugated sheets that overlap, some of them rusty."""
    e = random.Random(seed); p, along, across = V(p), V(along), V(across); k = max(1, round(across.length/.85))
    for i in range(k): old = e.random() < .3; tint(e.uniform(.62, .98)); corrugated(p+across*(i/k)+UP*(.012*(i % 2)), along*e.uniform(.96, 1.), across*(1.05 if i < k-1 else 1.)/k, RUST if old else ZINC, .21, .03, (e.random()*3, e.random()*3), None if old else rusting(e.random(), .8))
def bands_(x, y, z, r):
    with spot((x-.06, y, z), 'X'): tint(.5, IRONP); rev(PAINT, [(0, r-.03), (0, r+.03), (.12, r+.03), (.12, r-.03)], 36)
def radiators():
    """Eight lorry radiators on scaffolding over the second lying drum: vapour comes in above, and what turns liquid runs down into the drum."""
    z = 5.2; xs, ys = (8.65, 11.45, 14.35), (18.75, 23.25)
    for x in xs:
        for y in ys: tint(rnd.uniform(.6, .9), '8d918f'); tube(ZINC, [(x, y, T), (x, y, z+1.1 if y < 20 else 8.3)], .06, 8); far() or (tint(.7), box(WOOD, (x, y, T+.04), (.5, .3, .08)))
    if not far():
        tint(.75, '8d918f'); [tube(ZINC, [(xs[0]-.3, y, q), (xs[-1]+.2, y, q)], .05, 6) for y in ys for q in (2.6, z-.12)]; [tube(ZINC, [(x, ys[0]-.2, q), (x, ys[1]+.2, q)], .05, 6) for x in xs for q in (z-.2,)]; [tube(ZINC, [(a, y, .4), (b, y, z-.3)], .045, 6) for y, a, b in ((ys[0], xs[1], xs[2]), (ys[1], xs[0], xs[1]), (ys[1], xs[2], xs[1]))]
    planks(xs[0]-.25, xs[-1]+.25, ys[0]-.2, ys[1]+.25, z, 'x', .30, .07, v=.62)
    fence([(xs[0]-.2, ys[1]+.2, z+.03), (xs[0]-.2, ys[0]-.15, z+.03), (xs[-1]+.2, ys[0]-.15, z+.03), (xs[-1]+.2, 19.6, z+.03)])
    for j, yy in enumerate((20.75, 22.6)):
        e = random.Random(j+2); far() or None; top, low = 7.35, 5.62
        for i in range(4):
            x = 9.45+1.08*i; hue = e.choice(('3b4a44', '4a3f38', '3d4245', '56504a', '6a6459')); tint(.9, hue); box(PAINT, (x, yy, (top+low)/2), (.98, .20, 1.24)); tint(.24, '4a4a46'); block(x-.41, x+.41, yy-.125, yy-.10, 5.98, 6.98, PAINT)
            if near(): tint(.55, '8b8d88'); [box(ZINC, (x-.38+.076*k, yy-.13, 6.48), (.014, .02, .98)) for k in range(11)]
            tint(.7, hue); far() or [tube(PAINT, [(x+.0, yy, a), (x+.0, yy, b)], .09, 8) for a, b in ((7.05, top), (low, 5.9))]
            if not far():
                with spot((x, yy+.10, 6.48), 'Y'): tint(.6, '3a3d3f'); rev(PAINT, [(0, .46), (.20, .46), (.20, .42), (.04, .42)], 20); [box(PAINT, polar(.2, math.tau*k/5+i, .12), (.36, .12, .03), math.tau*k/5+i) for k in range(5 if near() else 0)]
        if j == 0: steel_pipe([(9.1, yy, top), (13.3, yy, top), (13.3, 22.6, top)], .16, bend=.25, ends=False); cap((9.1, yy, top), '-X', .16, PAINT)
        else: cap((9.0, yy, top), '-X', .24, PAINT)
        steel_pipe([(12.9, yy, low), (9.1, yy, low)], .13, ends=False); [cap((x, yy, low), d, .13, PAINT, 10) for x, d in ((9.1, '-X'), (12.9, 'X'))]; steel_pipe([(9.95, yy, low), (9.95, yy, 4.2), (9.95, 21.2, 3.9), (9.95, 21.2, 3.0)], .13, bend=.3, ends=False)
    # Old sheets keep the north wind off and a tilted roof keeps the rain from the fans.
    sheets((xs[0]-.1, ys[1]+.12, z+.1), (0, 0, 2.1), (3.2, 0, 0), seed=5); sheets((xs[0]-.45, 21.6, 8.05), (0, 2.1, .38), (6.3, 0, 0), seed=8); tint(.75, '8d918f'); far() or [tube(ZINC, [(x, 21.6, z), (x, 21.6, 8.0)], .05, 6) for x in xs]; far() or [tube(ZINC, [(xs[0]-.4, y, q), (xs[-1]+.2, y, q)], .045, 6) for y, q in ((21.6, 7.98), (ys[1], 8.28))]
def engine():
    """The engine and frame of a lorry; its belt turns a blower that sends air up a duct to the radiators."""
    x0, y = 10.9, 16.75; tint(.72, '4a4038'); [block(x0, x0+3.6, y+s*.42-.05, y+s*.42+.05, .62, .82) for s in (-1, 1)]; far() or [block(x, x+.12, y-.42, y+.42, .64, .78) for x in (x0+.05, x0+1.7, x0+3.4)]; tint(.75); [block(x, x+.25, y-.65, y+.65, T, .62, WOOD) for x in (x0+.35, x0+2.9)]
    tint(.9, '4d5a4c'); block(x0+.45, x0+1.75, y-.34, y+.34, .85, 1.55); tint(.8, '3a3d3f'); block(x0+.55, x0+1.65, y-.26, y+.26, 1.55, 1.78); tint(.75, '4a3f38'); block(x0+.02, x0+.18, y-.5, y+.5, .82, 1.85); tint(.2); far() or block(x0-.01, x0+.02, y-.42, y+.42, .92, 1.75, BLACK)
    if near(): [cyl((x0+.62+.2*k, y-.36, 1.45), '-Y', .05, .14, '6a4a3a') for k in range(6)]; tube(PAINT, [(x0+.6, y-.5, 1.45), (x0+1.75, y-.5, 1.45), (x0+1.95, y-.5, 1.7), (x0+1.95, y-.5, 3.3)], .07, 10); cyl((x0+1.95, y-.5, 2.2), 'Z', .13, .7, '6b4636')
    snail(x0+2.75, y-.2, 1.72, .46, '8a8272'); tint(.85, '8d918f'); tube(ZINC, [(x0+2.95, y-.05, 2.3), (x0+2.95, y+.4, 3.2), (x0+2.95, 18.3, 4.1), (x0+2.95, 19.3, 5.7), (x0+2.95, 19.9, 6.2)], .26, 14, .5) if not far() else None
    for a, b in (((x0-.25, y-1.15), (x0+3.95, y+.95)),):         # a lean-to on poles over the engine
        P_ = [(a[0], a[1], 3.15), (b[0], a[1], 3.15), (a[0], b[1], 3.75), (b[0], b[1], 3.75)]; tint(.8, '8d918f'); [tube(ZINC, [(px, py, T), (px, py, pz)], .05, 8) for px, py, pz in P_]; far() or [tube(ZINC, [P_[i], P_[j]], .045, 6) for i, j in ((0, 1), (2, 3), (0, 2), (1, 3))]; sheets((a[0]-.15, a[1]-.25, 3.12), (0, b[1]-a[1]+.45, .75), (1.75, 0, 0), seed=11)
def propane():
    """Three upright propane tanks, no two painted alike, even out the pressure of the gas."""
    y = 16.95; xs = (15.9, 17.3, 18.7); e = random.Random(4)
    for i, x in enumerate(xs):
        hue = ('b1aa98', '8d8d88', 'c4bfb0')[i]; runs = streaks(.6, (2., 3.4, 4.6), 12+i, 9)
        with here(x, y):
            tint(.72); box(CON, (0, 0, .24), (1.5, 1.5, .2)); tint(.6, IRONP); [bar(PAINT, polar(.52, a, .3), polar(.5, a, 1.1), .12) for a in (math.tau*(k+.5)/3 for k in range(3))]; q = lin(hue, .8); rev(PAINT, [(.78, .1), (.88, .4), (1.05, .6)], 24, [blend(q, STAIN, .4)]*3); rev(PAINT, [(1.05, .6), (2.2, .6), (3.4, .6), (4.6, .6)], 24, [blend(q, STAIN, .3), q, blend(q, STAIN, .2), q]); rev(PAINT, [(4.6, .6), (4.78, .42), (4.88, .1), (4.88, 0)], 24, [q, blend(q, STAIN, .2), q, q]); far() or [(tint(.55, hue), rev(PAINT, [(z-.03, .6), (z-.03, .625), (z+.03, .625), (z+.03, .6)], 24)) for z in (1.05, 2.85, 4.6)]
        steel_pipe([(x, y, 4.8), (x, y, 5.35)], .09, ends=False); valve((x, y, 5.05), (0, -1, 0), .11, .2)
    steel_pipe([(GAS_X, 22.9, 3.65), (GAS_X, y, 3.65), (GAS_X, y, 5.35), (xs[-1]+.2, y, 5.35)], .13, bend=.3, ends=False); cap((xs[-1]+.2, y, 5.35), 'X', .13, PAINT, 12); joints([((GAS_X, 20.4, 3.65), (0, 1, 0))], .25)
def axis_(): return (B-A).normalized()
def mesh_():
    """Where the small wheel stands beside the ring: its direction from the axis, and that direction's angle as the turning parts are drawn."""
    u = axis_(); side = V((1, 0, 0)); up = side.cross(u).normalized(); up = up if up.z > 0 else -up; a = math.radians(-54); d = side*math.cos(a)+up*math.sin(a); m = toward(u).to_3x3(); q = m.transposed() @ d; return d, math.atan2(q.y, q.x)
def kiln_tube():
    """Drawn along Z from its high end: narrow at both ends, wide in the middle, where the coke stays longest. It turns, so its shine is not painted on."""
    L = (B-A).length; m, hue = (COAT, BODY) if G == 2 else (STAINLESS, INOX); e = random.Random(6); (a0, a1), (b0, b1) = SHOULDERS; cuts_ = [(0, TUBE), (a0, TUBE), (a1, WIDE), ((a1+b0)/2, WIDE), (b0, WIDE), (b1, TUBE), (L-1.4, TUBE), (L, TUBE)]
    for (a, p), (b, q) in zip(cuts_, cuts_[1:]): c = lin(hue, e.uniform(.95, 1.02)*(1. if G == 2 else 1.5)); rev(m, [(a, p), (b, q)], 48, [c, c])
    if not far(): tint(.72, hue); [rev(m, [(a-.04, w-.02), (a-.04, w+.03), (a+.04, w+.03), (a+.04, w-.02)], 48) for a, w in cuts_[1:-1]]
    tint(1., BAND); rev(COAT, [(.75, TUBE), (.75, TUBE+.025), (1.75, TUBE+.025), (1.75, TUBE)], 48)
    for s in TYRES: tint(.85, STEELP); rev(ZINC, [(L*s-.26, TUBE), (L*s-.26, TUBE+.26), (L*s+.26, TUBE+.26), (L*s+.26, TUBE)], 56); near() and [box(ZINC, polar(TUBE+.06, math.tau*k/14, L*s+q), (.16, .22, .14), math.tau*k/14) for k in range(14) for q in (-.36, .36)]
    t = mesh_()[1]; tint(.55, '3a3d3f'); rev(PAINT, [(L*.5-.20, WIDE), (L*.5-.20, WIDE+.27), (L*.5+.20, WIDE+.27), (L*.5+.20, WIDE)], 56); far() or [box(PAINT, polar(RING-.01, t+math.tau*k/TEETH, L*.5), (.17, .15, .36), t+math.tau*k/TEETH) for k in range(TEETH)]
def pinion():
    t = mesh_()[1]+math.pi; tint(.6, '3a3d3f'); w = RING*SMALL/TEETH; rev(PAINT, [(-.22, 0), (-.22, w-.09), (.22, w-.09), (.22, 0)], 20); far() or [box(PAINT, polar(w-.02, t+math.tau*(k+.5)/SMALL, 0), (.17, .13, .40), t+math.tau*(k+.5)/SMALL) for k in range(SMALL)]
def pinion_at(): return A.lerp(B, .5)+mesh_()[0]*RING*(1+SMALL/TEETH)
def kiln():
    u = axis_(); xk = A.x; L = (B-A).length; m = PAINT if G < 3 else ZINC; side = V((1, 0, 0)); up = side.cross(u); up = up if up.z > 0 else -up
    for s in TYRES:
        p = A.lerp(B, s); far_ = 2.05; top = p.z-far_*math.sin(math.radians(57))-.52; tint(.76 if G == 2 else .86); block(xk-1.75, xk+1.75, p.y-.75, p.y+.75, T, top, CON); tint(.7, STEELP); block(xk-1.6, xk+1.6, p.y-.62, p.y+.62, top, top+.10, m)
        for t in (-1, 1):
            q = p+(side*t*math.cos(math.radians(57))-up*math.sin(math.radians(57)))*far_
            with spot(q-u*.42, u): tint(.65, '4a4d4f'); rev(PAINT, [(0, 0), (0, .43), (.84, .43), (.84, 0)], 24); tint(.7, STEELP); far() or rev(ZINC, [(-.22, 0), (-.22, .12), (1.06, .12), (1.06, 0)], 12)
            far() or [(tint(.75, IRONP if G < 3 else STEELP), box(m, q+u*k+V((0, 0, -.16)), (.42, .16, .56))) for k in (-.56, .56)]
    # Motor and gearbox turn the small wheel that drives the toothed ring.
    q = pinion_at(); zf = q.z-.74; tint(.76 if G == 2 else .86); block(q.x-.62, q.x+.72, q.y-2.35, q.y+.9, T, zf, CON); tint(.95, TEALP if G == 2 else STEELP); block(q.x-.39, q.x+.39, q.y-.93, q.y-.31, zf, q.z+.43, COAT if G == 2 else ZINC); cyl(q+u*1.0, u, .36, 1.1, '5b6468'); near() and [box(PAINT, q+u*1.5+V((.37*math.cos(a), 0, .37*math.sin(a))), (.05, .8, .05)) for a in (math.tau*k/12 for k in range(12))]; tint(.6); tube(ZINC, [q-u*.75, q+u*.35], .10, 12); tint(.7, IRONP); block(q.x-.2, q.x+.2, q.y+.53, q.y+.71, zf, q.z+.14, PAINT); block(q.x-.4, q.x+.4, q.y-2.2, q.y-1.0, zf, q.z-.36, PAINT)
    # The high end: coke drops in from the conveyor, hot gas leaves through a dust catcher and a short stack.
    hm, hue, thue = (COAT, CREAM, '4a5052') if G == 2 else (COAT, BODY, '9ba1a3'); hood = loft(xk-1.9, xk+1.9, 16.2, 18.5, .32, [(4.0, .5), (4.6, 0), (7.9, 0), (8.75, .7)], hm, hue, 1., (1.35, 1.3, .3, .03), seed=4); far() or trim(hood, .07, thue, PAINT if G < 3 else STAINLESS)
    [bar(fr(.85), (xk+a*1.5, y, T), (xk+a*1.5, y, 4.75), .22) for a in (-1, 1) for y in (16.55, 18.15)]; far() or [(bar(fr(.8), (xk-1.5, y, .5), (xk+1.5, y, 4.2), .10), bar(fr(.8), (xk+1.5, y, .5), (xk-1.5, y, 4.2), .10)) for y in (18.15,)]
    seal = lambda p, d: far() or cyl(p, d, TUBE+.17, .28, '3a3d3f', n=48); seal(A-u*-.0+u*.02, u); seal(B-u*.30, u)
    c = (17.75, 17.5)
    with here(*c):
        tint(.9, STEELP); prof = [(8.6, .34), (9.6, .85), (11.4, .85), (12.0, .50), (13.8, .50)]; bright(prof, None, 1., 32) if not far() else rev(ZINC, prof, 24); far() or [(tint(.75, STEELP), rev(ZINC, [(z-.05, .84), (z-.05, .91), (z+.05, .91), (z+.05, .84)], 32)) for z in (9.6, 11.4)]; tint(1., BAND); rev(COAT, [(13.7, .50), (13.7, .66), (14.4, .66), (14.4, .46)], 32); tint(.12); rev(BLACK, [(14.4, .46), (13.2, .44), (13.2, 0)], 24)
    # The low end: the hood with a sight glass, and below it the cooler that hands the coke out at the edge.
    out_ = loft(xk-1.8, xk+1.8, 2.5, 4.9, .32, [(2.7, .5), (3.25, 0), (6.4, 0), (7.1, .62)], hm, hue, 1., (1.35, 1.3, .3, .03), seed=9); far() or trim(out_, .07, thue, PAINT if G < 3 else STAINLESS)
    if G == 2: tint(.95, '3d464b'); block(xk-1.5, xk+1.5, 2.25, 5.75, T, 2.62, COAT); tint(.8, '3d464b'); block(xk-1.58, xk+1.58, 2.17, 5.83, 2.62, 2.74, COAT)
    else: cool = loft(xk-1.5, xk+1.5, 2.25, 5.75, .18, [(T, 0), (2.62, 0), (2.76, .1)], STAINLESS, INOX, 1., (1.5, 1.3, .2, .02), seed=2); trim(cool, .05, '9ba1a3', ends=(False, True))
    if near(): tint(.4, '3a3d3f'); [block(xk-1.1, xk+1.1, 2.20, 2.26, .7+.16*j, .78+.16*j, COAT) for j in range(9)]
    hue2 = {2: '33383a', 3: 'a2a8aa'}[G]; mm = PAINT if G < 3 else ZINC
    with spot((xk, 2.50, 4.9), '-Y'):
        tint(.9, hue2); rev(mm, [(-.1, .46), (.08, .46), (.08, .60), (.20, .60), (.22, .56), (.22, .42), (.10, .36)], 32); tint(1.); rev(MELT, [(.10, .40), (.11, 0)], 24); far() or (tint(1.), rev(PANE, [(.16, .40), (.17, 0)], 24)); tint(.55); bolts(.22, .52, 12, .055)
    x0, y = xk+1.5, OUT_Y; tint(.8, IRONP if G < 3 else STEELP); block(x0-.05, W, y-.5, y+.5, .62, .72, m); [block(x0-.05, W, y+s*.47-.04, y+s*.47+.04, .72, 1.45, m) for s in (-1, 1)]; block(x0-.05, W-.12, y-.51, y+.51, 1.45, 1.53, m); heap(x0, W-.25, y-.42, y+.42, lambda x, yy: .98, 30, .10, 3); bar(fr(.8), (W-.25, y, T), (W-.25, y, .62), .3, .14)
    conveyor()
def conveyor():
    """A closed belt from the hopper up to the kiln's high end."""
    a, b = V((14.15, 4.9, 1.35)), V((14.55, 17.3, 9.55)); d = (b-a).normalized(); side = V((d.y, -d.x, 0)).normalized(); up = side.cross(d); up = up if up.z > 0 else -up; m, hue = (COAT, 'a9aaa4') if G == 2 else (STAINLESS, INOX); n = 8 if near() else 4 if not far() else 1; e = random.Random(3); L = (b-a).length
    for i in range(n): tint(e.uniform(.88, 1.0), hue); p, q = a+d*(L*i/n), a+d*(L*(i+1)/n-(.03 if not far() else 0)); g.hexa(m, [r_+side*s*.46+up*h for r_ in (p, q) for s, h in ((-1, -.40), (1, -.40), (1, .34), (-1, .34))])
    if not far(): tint(.7, IRONP if G < 3 else STEELP); mm = PAINT if G < 3 else ZINC; [bar(mm, a+side*s*.50+up*h, b+side*s*.50+up*h, .08) for s in (-1, 1) for h in (-.42, .36)]; [bar(mm, a+d*(L*i/n)+side*s*.49-up*.4, a+d*(L*i/n)+side*s*.49+up*.36, .06) for i in range(1, n) for s in (-1, 1)]
    for t in (.42, .72): p = a.lerp(b, t); q = fr(.85); [bar(q, (p.x+s*.62, p.y, T), (p.x+s*.50, p.y, p.z-.35), .16) for s in (-1, 1)]; far() or [bar(fr(.8), (p.x-.6, p.y, p.z*k), (p.x+.6, p.y, p.z*(k+.25)), .08) for k in ((.1, .4) if t < .5 else (.1, .35, .6))]; bar(q, (p.x-.55, p.y, p.z-.45), (p.x+.55, p.y, p.z-.45), .16)
    hue2 = CREAM if G == 2 else BODY; box_ = loft(13.95, 15.15, 16.7, 18.0, .12 if G == 2 else .22, [(8.55, 0), (10.5, 0), (10.75, .15)], COAT, hue2, 1., (1.3, 1.3, .2, .02), seed=7); far() or trim(box_, .06, '4a5052' if G == 2 else '9ba1a3', PAINT if G < 3 else STAINLESS); steel_pipe([(14.6, 17.45, 9.0), (15.35, 17.45, 8.75), (16.15, 17.45, 7.7)], .34, bend=.3, ends=False); joints([((15.42, 17.45, 8.66), (.6, 0, -.8))], .34)
    if near(): tint(.8, YELLOW); [bar(COAT, a+d*(L*k/14)+side*.62+up*.34, a+d*(L*k/14)+side*.62+up*1.3, .04) for k in range(2, 15)]; bar(COAT, a+d*(L*2/14)+side*.62+up*1.3, b+side*.62+up*1.3, .045); bar(COAT, a+d*(L*2/14)+side*.62+up*.85, b+side*.62+up*.85, .035)
def feedline():
    """G3: filters and a slim tower clean the aromatic feed, so that the coke grows in needles."""
    c = (14.1, 21.6); h = 33.3; r = .85; tip = 34.2
    with here(*c):
        tint(.80); rev(CON, [(T, 1.25), (.36, 1.25), (.36, 0)], 32); tint(.85, STEELP); rev(ZINC, [(.36, 1.12), (.52, 1.12), (1.0, r)], 32); near() and bolts(.56, 1.02, 12, .08); e = random.Random(2)
        cuts_ = [1.0]+([4.1*k for k in range(1, 8)] if not far() else [])+[29.6, 32.3, h]
        for a, b in zip(cuts_, cuts_[1:]):
            if a == 29.6: q = lin(BAND); rev(COAT, [(a, r), (a, r+.02), (b, r+.02), (b, r)], 40, [q]*4)
            else: bright([(a, r), (b, r)], None, e.uniform(.95, 1.02), 40)
            tint(.75, STEELP); far() or rev(ZINC, [(b-.05, r-.01), (b-.05, r+.05), (b+.05, r+.05), (b+.05, r-.01)], 40)
        bright([(h, r), (tip, .10), (tip+.02, 0)], None, 1., 40)
    gallery(c, r+.06, 1.40, 27.4, 24, (math.radians(-90),), r); way_up(c, 1.40, math.radians(-90), (27.4,), False, r) if False else None
    with here(*c): far() or ladder(polar(r+.14, math.radians(-90))+V((-.2, 0, 0)), polar(r+.14, math.radians(-90))+V((.2, 0, 0)), ZD, 27.4+1.1, STEELP, ZINC)
    # Four filters on one base.
    base = loft(5.7, 12.0, .5, 2.6, .22, [(T, 0), (.62, 0), (.70, .06)], COAT, '3a3f42', 1., (1.6, 1., .2, .02)); XS = [6.6+1.5*k for k in range(4)]; y = 1.55; zm = 5.35
    for i, x in enumerate(XS):
        with here(x, y):
            prof = [(.68, .40), (1.1, .62), (4.1, .62)]+[(4.1+.42*math.sin(t*math.pi/12), max(.12, .62*math.cos(t*math.pi/12))) for t in range(1, 6)]+[(4.9, .12)]; q = lin(BODY); bright(prof, None, 1., 32) if i % 2 else rev(COAT, prof, 32, [q]*len(prof)); tint(1., BAND); rev(COAT, [(2.35, .62), (2.35, .645), (2.85, .645), (2.85, .62)], 32); tint(.7, STEELP); far() or rev(ZINC, [(4.02, .61), (4.02, .69), (4.16, .69), (4.16, .61)], 32); near() and [bar(ZINC, polar(.55, a, .68), polar(.60, a, 1.3), .09) for a in (math.tau*(k+.5)/4 for k in range(4))]
        steel_pipe([(x, y, 4.85), (x, y, zm)], .10, ends=False); valve((x, y-.0, 5.02), (0, -1, 0), .11, .2)
    # In at the south edge and through the base; over the tops, back along the east side of the pit to the tower, and from there to the drums.
    steel_pipe([(FEED_X, .06, LOW), (FEED_X, 1.55, LOW), (5.75, 1.55, LOW)], .17, bend=.3, ends=False); mouth((FEED_X, 0, LOW), (0, -1, 0), .17, PIPEH); valve((FEED_X, .62, LOW+.05), (0, 0, 1), .17, .30)
    k = .15; steel_pipe([(XS[0]-.3, y, zm), (13.0, y, zm), (13.0, y, LOW), (13.0, 8., LOW), (13.62, 8., LOW), (13.62, 21.0, LOW), (13.62, 21.0, 2.2), (13.75, 21.2, 2.2)], k, bend=.35, ends=False); cap((XS[0]-.3, y, zm), '-X', k, ZINC); joints([((x+.75, y, zm), (1, 0, 0)) for x in XS]+[((13., y, 3.2), UP), ((13., 5., LOW), (0, 1, 0)), ((13.62, 11., LOW), (0, 1, 0)), ((13.62, 16., LOW), (0, 1, 0))], k); far() or [(tint(.7, STEELP), bar(ZINC, (x, yy, T), (x, yy, LOW-.13), .12)) for x, yy in ((13., 3.4), (13., 6.6), (13.62, 10.), (13.62, 14.), (13.62, 18.))]
    steel_pipe([(13.65, 20.95, 5.6), (13.65, 12.6, 5.6), (13.65, 12.6, 7.05), (13.4, 12.6, 7.05)], .18, bend=.3, ends=False); joints([((13.65, y_, 5.6), (0, 1, 0)) for y_ in (14.8, 18.1)], .18); far() or [(tint(.7, STEELP), bar(ZINC, (13.65, y_, T), (13.65, y_, 5.4), .12)) for y_ in (18.6,)]


# ------------------------------------------------------------------ the whole
def yard_():
    for z, pts in ((ZD, ((.7, 12.5), (DE-.15, 18.9), (.7, 23.6), (DR-.15, 23.6))),): [lamp(x, y, z, 2.3) for x, y in pts]
    hue = {1: '7f8482', 2: 'a9aaa4', 3: 'a9adab'}[G]; cabinets(1.3, 4.3, 22.3, 23.0, 2.2, 4, hue)
COUNT = '--count' in sys.argv
def weight(): return sum(len(f.verts)-2 for b in g.B.values() for f in b.faces)
def fixed():
    with here(-W/2, -D/2):
        ref.W, ref.D = W, D; ground([((6.8, 7), 7., .9), ((6.8, 12), 5., .6), ((16.8, 3), 3.2, .7), ((17.5, 10), 3.5, .4), ((8, 21), 6., .5), ((3, 1.5), 3, .5)])
        for draw in (tables,)+tuple((lambda i=i: drum_(i)) for i in range(len(AT)))+(chutes, frame_, derricks, ladder_way, pit_, crane_way, hopper, residue, vapour, column_, receivers, jets, yard_)+((coke_yard, recovered) if G == 1 else (kiln,))+((feedline,) if G == 3 else ()): was = weight(); draw(); COUNT and print('WEIGHT', G, g.LOD, draw.__name__.replace('<lambda>', 'drum'), weight()-was)
def drill_():
    """The drive that turns the drill rod, with the rod below it; it rides between two rails. Its origin is the foot of the drive."""
    m, hue = {1: (PAINT, '6c6a62'), 2: (PAINT, 'b98a1f'), 3: (ZINC, STEELP)}[G]; tint(.95, hue); box(m, (0, 0, .72), (1.02, .86, 1.0)); tint(.7, IRONP if G < 3 else STEELP); [box(m, (s*.62, 0, .72), (.18, .44, 1.3)) for s in (-1, 1)]; box(m, (0, 0, 1.34), (.7, .5, .24))
    if not far(): tint(.8, '4b5357'); cyl((-.0, -.43, .75), '-Y', .26, .42, '4b5357'); tint(.6, IRONP); [box(PAINT, (x, 0, z), (1.08, .9, .06)) for x in (0,) for z in (.24, 1.2)]
    with here(0, 0): tint(.75, STEELP); rev(ZINC, [(-.42, .11), (-.40, .24), (.22, .24)], 16)
    L = HIGH-ZD-.35; tint(.7, STEELP); tube(ZINC, [(0, 0, -.4), (0, 0, -L)], .11, 12 if near() else 6); near() and [(tint(.6, STEELP), rev(ZINC, [(-z-.12, .11), (-z-.12, .16), (-z+.12, .16), (-z+.12, .11)], 12)) for z in (3., 6., 9.) if z < L]; tint(.5); rev(PAINT, [(-L-.35, 0), (-L-.35, .26), (-L, .26), (-L+.12, .11)], 14)
def parts_():
    """Everything as it stands in the mockups: the drill on the right low, the one on the left high, the grab over the pit."""
    off = V((-W/2, -D/2, 0)); at = lambda p: Matrix.Translation(V(p)+off); Mv = lambda x, y, z: Matrix.Translation(V((x, y, z))); out = [('Steel', None, Matrix.Identity(4), fixed)]
    for i, c in enumerate(AT):
        z = HIGH if i == 0 and G > 1 else LOWEST+.6; top = TOP-1.1+.18; k = top-(z+1.46); out += [(f'CokerDrill{i}', None, at((*c, z)), drill_), (f'CokerRope{i}', None, at((*c, top)) @ Matrix.Diagonal((1, 1, k, 1)), drill_rope)]
    x = 5.0 if G == 1 else 9.0; mid = (RAILX[0]+RAILX[1])/2; drop = 2.6 if G < 3 else 2.4
    out += [('CokerBridge', None, at((mid, 6.9, ZC+.36)), bridge), ('CokerTrolley', 'CokerBridge', Mv(x-mid, 0, .91), trolley), ('CokerCable', 'CokerTrolley', Mv(0, 0, .3) @ Matrix.Diagonal((1, 1, drop+.3, 1)), rope_pair(.26)), ('CokerGrab', 'CokerTrolley', Mv(0, 0, -drop-.12), grab)]
    out += [(f'CokerJaw{i}', 'CokerGrab', Mv(0, 0, -.72) @ Matrix.Rotation(-s*.35, 4, 'Y'), jaw(s)) for i, s in enumerate((-1, 1))]
    if G > 1: u = axis_(); out += [('CokerKiln', None, at(A) @ toward(u), kiln_tube), ('CokerPinion', None, at(pinion_at()) @ toward(u), pinion)]
    return out
def main(grade):
    setup(grade); marks = {'Port_liquid_in': (-W/2, IN_Y-D/2, LOW), 'Port_coke_out': (W/2, OUT_Y-D/2, .8), 'Port_heavy_oil_out': (W/2, OIL_Y-D/2, LOW), 'Port_naphtha_out': (NAPHTHA_X-W/2, D/2, LOW), 'Port_water_out': (WATER_X-W/2, D/2, LOW), 'Port_gas_out': (GAS_X-W/2, D/2, PORT)}
    if grade == 3: marks['Port_clean_feed_in'] = (FEED_X-W/2, -D/2, LOW)
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--count', action='store_true'); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    fab.finishes(); export(parts_(), marks, (Path(q.output)/f'coker_g{G}.glb').resolve(), Pictures(), (W/2, D/2), TOP+.12)
if __name__ == '__main__': main(1)
