"""The Condenser, grades 2 and 3, on one 12 x 18 m plot: a tent of cooled tubes under a thick vapour pipe, large fans in its front gable, and below it a lying drum with a long window behind which two liquids part.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build condenser_plant condenser_plant_g3 --out assets/buildings/condenser_plant

After the mockups docs/plans/condenser-g2-mockup.jpg and -g3-mockup.jpg; places and sizes come from docs/plans/condenser_draft.py, the rules from docs/plans/gauntlet/condenser/brief.md. The other builder only names its grade.

How it works. Hot vapour comes in at the west edge, leaves its drops in the inlet drum, climbs behind the tent and runs along the ridge. A bent pipe in every bay lets it down into the sloping tubes, where the wind of the
fan cools it until it is liquid. The liquid gathers in a pipe along each eave: the west side runs into the condensate tank, the east side into the parting drum. There heavy tar sinks below the lighter liquor; both leave at
the east edge. The gas that is left goes out of the drum's top through a water cooler and a column, at G3 a cold tower with frosted plates, and leaves at the east edge as well. Clean condensate is pumped to the north edge.
Coolant enters at the front edge through a block that also takes it back: one pipe up to the cooler, one down.
G2: one tent on a dark steel floor with a railed walk along its east eave, two pumps, two filters, a day tank, a separator column.
G3: two tents grown into one body. In the valley stands one shared plate, and every fin of the inner slopes runs over it from tent to tent. Bodies are closed and round at every corner; nobody works here.
Colours are the owner's: stainless steel, white, off-white, dark steel; one teal motor at G2; yellow for safety only; amber and black only behind the drum's glass, icy blue only behind the tower's; no purple, no terracotta.
Moving parts: CondenserFan1, at G3 CondenserFan2, and CondenserLevel, the two liquids behind the glass. scripts/condenser_plant_model.gd moves them.
In this file: x east, y north, z up, metres from the plot's south-west corner; every height counts from the ground, the slab is T thick.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, compressor_plant_builder as comp
from compressor_plant_builder import box, bar, rod, bare, dark, enamel, disc, plate, lying, dial, tees, cradle, FLAT
drumkit = liquid.tunnel.drum
FOLDER = g.ROOT/'assets/buildings/condenser_plant'
CLEAR, SKYLIGHT, LIQUIDS, FROST, SATIN = 'Condenser_Clear', 'Condenser_Skylight', 'Machine_CondenserLiquids', 'Machine_CondenserFrost', 'Machine_CondenserSatin'      # clear glass, pale streaks of sky in it, the two liquids, the tower's frosted plates, dull metal of tubes and fins; the game lays its wear over everything whose name does not begin with "Machine_", and on thin fins that wear looks like mould
E, N = V((1, 0, 0)), V((0, 1, 0)); AIR = 1.05         # AIR: height of electricity at the edge
SMALL = .195                                          # radius of a pipe at the height PORT: its flange just clears the slab
GR = 2                                                # the grade; G is the kit's style, one higher
P = {}
SIZES = {2: dict(top=13.1, X=(4.35,), hw=3.65, h=5.35, y0=1.25, y1=13.15, n=5, zd=5.4, zp=11.25, rp=.55, R=1.76),
         3: dict(top=17.7, X=(3.3, 8.7), hw=2.7, h=5.4, y0=1.1, y1=11.9, n=4, zd=6.2, zp=11.1, rp=.48, R=1.36)}
DRUM = {2: dict(x=10.05, y0=1.7, y1=9.6, z=2.15, r=1.15, pane=(3.0, 8.4)), 3: dict(x=9.70, y0=2.2, y1=10.2, z=2.35, r=1.25, pane=(3.2, 9.2))}
ALU = '9c9a95'                                        # the pale satin aluminium of G3's fins
GALV = '92938f'                                       # the duller galvanised tubes of G2


# ------------------------------------------------------------------ small helpers
kit_steel_tube = steel_tube
def steel_tube(pts, r, bend, v=1.): kit_steel_tube([V(p) for p in pts], r, bend, v)
def lod(a, b, c): return a if near() else b if not far() else c
def steel(prof, n=48, v=1.): bright(prof, None, v, n)
def ring_(z, r, wide, t, k=0, hue=None, s=.055):
    """A flange round the local z axis: two plates with a dark joint between them, and k bolts. Seen from further away it is one plate."""
    n = 14 if r < .13 else 16 if r < .20 else 20 if r < .24 else 28 if r < .4 else 38 if r < .5 else 48
    for a, b in ((z-t, z-.012), (z+.012, z+t)) if near() else ((z-t, z+t),):
        L = [(a, r-.01), (a, r+wide), (b, r+wide), (b, r-.01)]
        if hue: tint(.9 if a > z else .8, hue); rev(METAL, L, n)
        else: steel(L, n, .82)
    if k and near(): tint(.5, DARK_ if not hue else '6f777b'); [bolts(z+q*(t+.012), r+wide*.55, k, s) for q in ((-1, 1) if r > .2 else (1,))]
def capped(a, b, r, n=20):
    """A straight steel pipe closed at both ends with small round caps."""
    a, b = V(a), V(b); L = (b-a).length; q = lod((0, 45, 90), (0, 90), (0, 90))
    with spot(a, b-a): steel([(r*.55*(1-math.sin(math.radians(90-t))), max(.004, r*math.sin(math.radians(t)))) for t in q]+[(L-r*.55*(1-math.cos(math.radians(t))), max(.004, r*math.sin(math.radians(t)))) for t in q[::-1]], n)
def flange(p, d, r, wide, t, k=0, hue=None, s=.055):
    with spot(p, d): ring_(0, r, wide, t, k, hue, s)
def taper(a, b, r0, r1):
    """A steel cone between two pipes of different width."""
    a, b = V(a), V(b)
    with spot(a, b-a): steel([(0, r0), ((b-a).length, r1)], 28); far() or [ring_(z, r, .05, .03) for z, r in ((0, r0), ((b-a).length, r1))]
def stand(x, y, z, r, w=.10):
    """A post under a pipe with a small saddle."""
    if far(): return
    prop(x, y, T, z-r-.03, w); m = dark(.8); box(m, (x, y, z-r-.02), (.26, .26, .07))
def clamp(a, b, r, w=.09):
    """A strut from a wall at `a` to a pipe at `b`, with a ring round the upright pipe."""
    if far(): return
    m = dark(.85) if GR == 2 else bare(.75); a, b = V(a), V(b); d = (b-a).normalized(); bar(m, a, b-d*r*.9, w, w*1.2); near() and flange(b, UP, r, .035, .05)
def through(p, r, hue=None):
    """Where a pipe goes through a floor: a collar above and below."""
    if far(): return
    for z in p[2]: flange((p[0], p[1], z), UP, r, .07, .025, 0, hue)
def tongue(p, d, r, k=10):
    """The flange of a pipe on a wall."""
    if far(): return
    with spot(p, d): steel([(-.03, r*1.6), (.04, r*1.6), (.05, r*1.52), (.05, r)], 28 if r > .24 else 20, .85); near() and bolts(.055, r*1.34, k, .04)
def lie(x, y0, y1, z, r, kind, ends=.26):
    """The Compressor's drum with bolted flat covers, lying from south to north."""
    with here(x, 0, 0, math.pi/2): lying(y0, y1, 0, z, r, kind, ends)
def saddle_(x, y, z, r, w=.17, half=None):
    """A drum's foot: concrete below, above it a steel cradle that follows the shell."""
    half = half or r*.72; tint(.74); block(x-half-.16, x+half+.16, y-w-.12, y+w+.12, T, .46, CON); cradle((x, z), r-.015, half, y-w, y+w, DARK_ if GR == 2 else '8e8c88', METAL if GR == 2 else COAT, .9)
    if near(): m = dark(.8); [box(m, (x+s*(half+.02), y, .49), (.20, w*2+.12, .06)) for s in (-1, 1)]; tint(.5); [box(IRON, (x+s*(half+.05), y+t*w*.8, .535), (.055, .055, .05)) for s in (-1, 1) for t in (-1, 1)]
def dished(x, y0, y1, z, r, hue, head=.40, rings=(), dark_ring=True):
    """A tank that lies from south to north between two dished heads. `hue` None is stainless steel. In it the angle 0 points up and 90 degrees east."""
    L = y1-y0; h = r*head; arc = [(h*(1-math.sin(math.pi/2*t/10)**.85), r*math.cos(math.pi/2*t/10)**.85) for t in range(11)]; prof = [(a, max(.01, b)) for a, b in arc[::-1]]+[(L-a, max(.01, b)) for a, b in arc]
    with spot((x, y0, z), 'Y'):
        if hue: c = lin(hue); smooth(COAT, prof, 56, lambda a, out, up: [q*(.90+.10*max(-1., math.cos(a)*out)) for q in c], .25)
        else: steel(prof, 56)
        for a in (h+.07, L-h-.07): ring_(a, r, .085, .055, round(r*26), DARK_ if dark_ring else None, .05)
        for a in rings: far() or (steel([(a-.04, r), (a-.04, r+.02), (a+.04, r+.02), (a+.04, r)], 48, .85) if not hue or not dark_ring else (tint(.88, hue), rev(COAT, [(a-.02, r-.005), (a-.015, r+.014), (a+.015, r+.014), (a+.02, r-.005)], 48)))


# ------------------------------------------------------------------ flat shapes in x and z, drawn out along y
def rounded(L, R, closed=True, n=None):
    """The line L of (x, z) with its corners rounded, each with its own radius from R."""
    n = n or lod(10, 5, 2); Q = [V((a, b)) for a, b in L]; out = []; k = len(Q)
    for i, p in enumerate(Q):
        if not R[i] or (not closed and i in (0, k-1)): out.append((p.x, p.y)); continue
        u, w = (Q[i-1]-p).normalized(), (Q[(i+1) % k]-p).normalized(); half = u.angle(w)/2; t = R[i]/math.tan(half); c = p+(u+w).normalized()*(R[i]/math.sin(half)); a, b = p+u*t-c, p+w*t-c; f = a.angle(b); out += [tuple(c+(a*math.sin(f*(1-q/n))+b*math.sin(f*q/n))/math.sin(f)) for q in range(n+1)]
    return out
def sides(L, closed=True):
    """For every point of the line the direction to its right, which is outside if the line runs against the clock as seen from the south."""
    out = []; k = len(L)
    for i in range(k):
        a, b = (L[i-1], L[(i+1) % k]) if closed else (L[max(0, i-1)], L[min(k-1, i+1)]); d = (V(b)-V(a)).normalized(); out.append(V((d.y, -d.x)))
    return out
def outset(L, d, closed=True): return [(p[0]+q.x*d, p[1]+q.y*d) for p, q in zip(L, sides(L, closed))]
def slab_(L, y0, y1, m, hue, v=1., r=.0, back=True, front=True):
    """A plate of the closed outline L (against the clock as seen from the south) between y0 and y1, its edges rounded with the radius r."""
    k = len(L); c = lin(hue, v); e = 1 if not r or far() else lod(4, 2, 1); steps_ = [(r*(1-math.sin(math.pi/2*i/e)), r*(1-math.cos(math.pi/2*i/e))) for i in range(e+1)] if r and not far() else [(0., 0.)]
    rows = [(y0+a, b) for b, a in steps_]+[(y1-a, b) for b, a in steps_[::-1]]; P_ = []; [P_.extend((x, y, z) for x, z in outset(L, -d)) for y, d in rows]; w = len(rows)
    faces(m, P_, [(j*k+i, j*k+k+i, j*k+k+(i+1) % k, j*k+(i+1) % k) for j in range(w-1) for i in range(k)], True, [[q*t for q in c] for t in ([1.]*k*w)])
    if front: faces(m, P_[:k], [tuple(range(k))], False, [c]*k)
    if back: faces(m, P_[-k:], [tuple(range(k))[::-1]], False, [c]*k)
def sheet_(L, y0, y1, m, cols, out=1):
    """The open line L drawn out along y as one sheet that looks to the left of its way (`out`=1) or to the right."""
    k = len(L); f = [(i, k+i, k+i+1, i+1) for i in range(k-1)]; faces(m, [(x, y, z) for y in (y0, y1) for x, z in L], f if out < 0 else [q[::-1] for q in f], True, cols*2)
def rib(root, rim, y, t, hue, v=1., deep=.22):
    """A cooling fin: a plate `2t` thick from the points `root` out to the points `rim`, round at its edge, dark at its root."""
    c = lin(hue, v); k = len(root); S_ = sides(rim, False); e = lod(((-1, .050), (-.62, .008), (.62, .008), (1, .050)), ((-1, .045), (0, 0.), (1, .045)), ((-1, 0.), (1, 0.))); P_, C_ = [], []
    rows = [(-1, None)]+list(e)+[(1, None)]
    for s, q in rows:
        for i in range(k): p = root[i] if q is None else (rim[i][0]+S_[i].x*q, rim[i][1]+S_[i].y*q); P_.append((p[0], y+s*t, p[1])); u = deep if q is None else .45 if far() else .32+.84*(1-abs(s)); C_.append([x*u for x in c])
    fs = []; w = len(rows)
    for j in range(w-1):
        for i in range(k-1):
            if j in (0, w-2) and (V(root[i])-V(root[i+1])).length < 1e-4: continue
            fs.append((j*k+i, j*k+i+1, (j+1)*k+i+1, (j+1)*k+i))
    faces(SATIN, P_, fs, True, C_)
    if not far(): [faces(SATIN, [P_[j*k+i] for j in range(w)], [tuple(range(w)) if i == 0 else tuple(range(w))[::-1]], False, [[x*.5 for x in c]]*w) for i in (0, k-1)]      # both ends closed


# ------------------------------------------------------------------ bodies with round corners
def plan(x0, x1, y0, y1, r, cuts=()):
    """The outline of a body with round corners, against the clock as seen from above, as pairs of a point and the direction outwards. `cuts` are (side, place) of extra points on the straight sides: 0 south, 1 east, 2 north, 3 west."""
    k = lod(8, 4, 2); out = []; C_ = ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)); D_ = ((0, -1), (1, 0), (0, 1), (-1, 0))
    for i, (x, y, a) in enumerate(C_):
        L = sorted((q for s, q in cuts if s == i), reverse=i > 1); out += [(V((q, y0 if i == 0 else y1)) if i in (0, 2) else V((x1 if i == 1 else x0, q)), V(D_[i])) for q in L]
        out += [(V((x+r*math.cos(t), y+r*math.sin(t))), V((math.cos(t), math.sin(t)))) for t in (math.radians(a+90*j/k) for j in range(k+1))]
    return out
def hull(L, prof, m, hue=None, v=1., lid=True, foot=False, only=None):
    """The outline L raised through the levels `prof` of (height, inset), in one smooth sheet. Without a hue it is brushed steel. `only` keeps the stretches between these pairs of points."""
    k = len(L); c = lin(hue or STEEL, v); w = len(prof); P_, C_ = [], []
    for j, (z, q) in enumerate(prof):
        for p, n in L:
            P_.append((*(p-n*q), z)); a = math.atan2(n.y, n.x); s = 1. if hue else .42+.58*glow(a); C_.append([min(1., x*s) for x in c])
    fs = [(j*k+i, j*k+(i+1) % k, j*k+k+(i+1) % k, j*k+k+i) for j in range(w-1) for i in range(k) if only is None or any(a <= i < b for a, b in only)]; faces(m, P_, fs, True, C_)
    if lid: faces(m, P_[-k:], [tuple(range(k))], False, [c]*k)
    if foot: faces(m, P_[:k], [tuple(range(k))[::-1]], False, [[x*.55 for x in c]]*k)
def roll(z1, r, d=None):
    """The levels of a rolled roof edge that ends at the height z1, `d` metres in."""
    d = d or r; n = lod(6, 3, 1); return [(z1-r+r*math.sin(math.pi/2*i/n), d*(1-math.cos(math.pi/2*i/n))) for i in range(n+1)]
def strap(L, z0, z1, d0=-.01, d1=.025, m=None):
    """A flat band round the outline L between two heights. `m` as from bare() or dark(); without it brushed steel."""
    m or bare(.85); m = COAT if m in (None, FLAT) else m; hue = STEEL if m == COAT else DARK_; hull([(p+n*d1, n) for p, n in L], [(z0, 0), (z1, 0)], m, None if m == COAT else hue, .95, False); c = lin(hue, .75)
    for z, up in ((z0, 0), (z1, 1)): k = len(L); q = [(*(p+n*d), z) for d in (d0, d1) for p, n in L]; faces(m, q, [((i, k+i, k+(i+1) % k, (i+1) % k) if up else (i, (i+1) % k, k+(i+1) % k, k+i)) for i in range(k)], False, [c]*(2*k))
def body(x0, x1, y0, y1, r, z1, round_, strip=None, seed=1, foot=.34):
    """A closed machine body of G3: steel foot, off-white walls round at every corner, a rolled roof, and a dark glass strip that runs all round."""
    L = plan(x0, x1, y0, y1, r); hull(L, [(T, .05), (foot, .05)], COAT, None, .62, False); lo = foot-.02; e = random.Random(seed); v = e.uniform(.97, 1.02)
    if strip:
        a, b = strip; hull(L, [(lo, .03), (lo+.04, 0), (a-.02, 0), (a, .02)], COAT, OX, v, False); hull([(p-n*.022, n) for p, n in L], [(a-.01, 0), (b+.01, 0)], COAT, '181c1f', 1., False); hull(L, [(b, .02), (b+.02, 0)]+roll(z1, round_), COAT, OX, v)
        if not far():
            for s in (0, 1, 2, 3):       # slim posts in the strip
                p, q = L[(s*(len(L)//4)-1) % len(L)][0], L[s*(len(L)//4)][0]; n = L[s*(len(L)//4)][1]; k = max(1, round((q-p).length/1.6)); m = bare(.8); [bar(m, (*(p.lerp(q, i/k)-n*.012), a-.01), (*(p.lerp(q, i/k)-n*.012), b+.01), .04, .03) for i in range(k+1)]
    else: hull(L, [(lo, .03), (lo+.04, 0)]+roll(z1, round_), COAT, OX, v)
    return L
def groove(L, z, d=.003):
    """A thin dark joint round a body, from near only."""
    if near(): hull([(p+n*d, n) for p, n in L], [(z-.008, 0), (z+.008, 0)], COAT, '55544f', 1., False)


# ------------------------------------------------------------------ the fans
def collar_(R, steel_):
    """The fan's ring in the front wall, looking south along the local z axis: a deep collar, a dark well, struts with the motor, and a wire guard."""
    d = .50 if steel_ else .46
    if steel_: steel([(-.02, R+.13), (d-.05, R+.13), (d, R+.09), (d+.015, R+.05), (d-.01, R)], 72, .92); far() or steel([(.0, R+.13), (.0, R+.17), (.05, R+.17), (.05, R+.13)], 72, .8)
    else:
        tint(.95, DARK_); rev(METAL, [(-.02, R+.12), (d-.10, R+.12)], 72); tint(1.15, DARK_); rev(METAL, [(d-.10, R+.12), (d-.10, R+.20), (d-.02, R+.20), (d, R+.18), (d, R+.03), (d-.05, R)], 72)
        if not far(): tint(.85, DARK_); rev(METAL, [(.0, R+.12), (.0, R+.18), (.06, R+.18), (.06, R+.12)], 72)
        near() and (tint(.55, '6f777b'), bolts(d+.01, R+.11, 28, .055))
    c = lin(STEELP if steel_ else '596267'); rev(METAL, [(.04, R-.012), (d*.55, R-.006), (d-.01 if steel_ else d-.05, R)][::-1], 64, [[x*k for x in c] for k in (.75, .34, .12)]); tint(1., '0d0f10'); disc(.045, R, 64)
    if not far(): tint(.34, '5a6266'); [rod(METAL, polar(.2, t, .075), polar(R, t, .075), .10, .05) for t in (math.pi/4+math.pi/2*j for j in range(4))]; tint(.55, '6b7276'); rev(PAINT, [(.05, .27), (.115, .27), (.115, .1)], 18)
    guard(R, d+.02, .10, steel_)
def guard(R, z, bow, steel_):
    """Thin round wires, a little domed. Far away they would only blur the blades, so they are left out."""
    if far(): return
    tint(.85, '8d9294' if steel_ else 'a6a9a8'); h = lambda r: z+bow*(1-(r/R)**2); Q = ((.45, .75) if near() else (.6,)) if steel_ else ((.26, .42, .58, .74, .90) if near() else (.45, .75)); n = 32 if near() else 16; w = .020 if near() else .030; k = (6 if near() else 3) if steel_ else (8 if near() else 4)
    for q in Q: L = [polar(R*q, math.tau*i/n, h(R*q)) for i in range(n+1)]; [rod(ZINC, a, b, w) for a, b in zip(L, L[1:])]
    for i in range(k): t = math.tau*(i+.3)/k; L = [polar(r, t, h(r)-.004) for r in ((.10, R*.55, R+.03) if near() else (.10, R+.03))]; [rod(ZINC, a, b, w) for a, b in zip(L, L[1:])]
    tint(.85, STEELP); rev(ZINC, [(h(0)-.03, .12), (h(0), .10)], 14); cover(h(0), .10, '85888a')
def blades(R, n, pale, broad, tip, hub):
    """Broad twisted blades on a round hub, seen along the local z axis. Their upper side is painted a pale steel, not polished: a polished blade flares white as it turns."""
    def draw():
        r0 = hub*.8; c_ = lin(pale); S = (0, .2, .45, .75, 1.) if near() else (0, .5, 1.) if not far() else (0, 1.); U_ = (-1, -.5, .1, .6, 1.) if near() else (-1, .1, 1.) if not far() else (-1, 1.)
        for i in range(n):
            P_, C_ = [], []
            for s in S:
                r = r0+(R-r0)*s; a = math.tau*i/n+.22*s*s; tw = math.radians(48-24*s); w = broad*(.55+.45*s**.8)
                for u in U_: x = u*w; P_.append(polar(r, a+x*math.cos(tw)/r, x*math.sin(tw)*tip+.05*(1-u*u))); C_.append([min(1., q*(.06+1.04*((u+1)/2)**1.6+.10*s)) for q in c_])
            k = len(U_); fs = [(p*k+q, (p+1)*k+q, (p+1)*k+q+1, p*k+q+1) for p in range(len(S)-1) for q in range(k-1)]; faces(SATIN, P_, fs, True, C_)
            near() and faces(SATIN, [p-UP*.02 for p in P_], [f[::-1] for f in fs], True, [[q*.45 for q in x] for x in C_])
        H = '868a8b'; tint(.62, H); rev(PAINT, [(-.08, hub), (.12, hub), (.16, hub*.86)], 28); tint(.95, H); rev(PAINT, [(.16, hub*.86), (.17, hub*.55)], 28); tint(.8, H); rev(PAINT, [(.17, hub*.55), (.22, hub*.50), (.235, hub*.40)], 24); cover(.235, hub*.40, H); near() and bolts(.175, hub*.70, 8, .04)
    return draw
def fan_y(): return P['y0']-(.29 if GR == 2 else .43)                        # where the blades' middle stands
def fan_z(): hw, h = P['hw'], P['h']; return P['zd']+hw*h/(hw+math.hypot(hw, h))+(.02 if GR == 2 else .0)


# ------------------------------------------------------------------ G2: the tent
def slope(s, x=None):
    """The sloping side `s` (-1 west, 1 east) of the tent at x: gives the point at `a` metres up from the eave, `d` metres out, at `y`; the direction up; the one outwards; its length."""
    hw, h, zd = P['hw'], P['h'], P['zd']; x = P['X'][0] if x is None else x; L = math.hypot(hw, h); up = V((-s*hw/L, 0, h/L)); out = V((s*h/L, 0, hw/L)); e = V((x+s*hw, 0, zd)); return (lambda a, d, y: e+up*a+out*d+N*y), up, out, L
def tent():
    """Round tubes in five bays on a dark ground between sloping beams; a header above and below, a pipe along the eave."""
    xc, y0, y1, n, zd = P['X'][0], P['y0'], P['y1'], P['n'], P['zd']; by = (y1-y0)/n; a0, a1 = .36, 5.26; xe = P['hw']+.28; ze = zd+.13
    for s in (-1, 1):
        q, up, out, L = slope(s); c = lin('1b2022'); order = lambda f: f if s > 0 else f[::-1]
        faces(COAT, [q(.05, 0, y0+.05), q(.05, 0, y1-.05), q(L-.12, 0, y1-.05), q(L-.12, 0, y0+.05)], [order((0, 1, 2, 3))], False, [c]*4)
        for j in range(n):
            ya, yb = y0+by*j+.15, y0+by*(j+1)-.15; k = 18; pitch = (yb-ya)/k; r = .040; base = lin(GALV); e = random.Random(10*j+s)
            if far():        # flat strips of light and shade
                m = 7; [faces(SATIN, [q(a0, .10, ya+(yb-ya)*(i+u)/m) for u in (.0, .62)]+[q(a1, .10, ya+(yb-ya)*(i+u)/m) for u in (.62, .0)], [order((0, 1, 2, 3))], False, [[x*.70 for x in base]]*4) for i in range(m)]
            else:
                A_ = [math.radians(t) for t in lod((-35, 5, 45, 90, 135, 175, 215), (-10, 55, 125, 190), ())]
                for i in range(k):
                    y = ya+pitch*(i+.5); w = len(A_); v = e.uniform(.92, 1.06); P_ = [q(a, .11+r*math.sin(t), y+r*math.cos(t)) for a in (a0, a1) for t in A_]; C_ = [[x*v*(.22+.86*max(0., math.sin(t))) for x in base] for _ in (0, 1) for t in A_]
                    faces(SATIN, P_, [(i_, i_+1, w+i_+1, w+i_) if s < 0 else (i_, w+i_, w+i_+1, i_+1) for i_ in range(w-1)], True, C_)
                m = dark(1.); [rod(m, q(a, .185, ya-.06), q(a, .185, yb+.06), .055, .045) for a in (a0+(a1-a0)*.34, a0+(a1-a0)*.68)]
            capped(q(a1, .13, ya-.05), q(a1, .13, yb+.05), .13); yc = (ya+yb)/2; top = q(a1, .13, yc); far() or capped(q(a0-.03, .12, ya-.03), q(a0-.03, .12, yb+.03), .10, 14)
            pipe([(xc, yc, P['zp']-.02), (top.x, yc, P['zp']-.02), top], .165, STEELP, bend=.30, ends=False)
            if not far():
                flange((xc+s*(P['rp']+.045), yc, P['zp']-.02), E*s, .165, .055, .03); flange((top.x, yc, top.z+.17), UP, .165, .045, .03); foot = q(a0-.03, .12, yc); steel_tube([foot, V((xc+s*xe, yc, foot.z)), V((xc+s*xe, yc, ze))], .06, .10)
        m = dark(.95)
        for j in range(n+1):
            y = y0+by*j; bar(m, q(-.02, .10, y), q(L-.30, .10, y), .18, .32)
            if not far(): tint(1.1, DARK_); bar(METAL, q(-.04, .27, y), q(L-.32, .27, y), .25, .03)
        m = dark(.85); bar(m, q(.02, .02, y0-.08), q(.02, .02, y1+.08), .20, .30)
        capped((xc+s*xe, y0-.12, ze), (xc+s*xe, y1+.12, ze), .165, 24); far() or [flange((xc+s*xe, y0+by*j, ze), N, .165, .05, .03) for j in range(1, n)]
        if not far(): m = dark(.8); [box(m, (xc+s*xe, y0+by*(j+.5)+.6, zd+.0), (.20, .08, .10)) for j in range(n)]
def ridge():
    """The thick vapour pipe on its saddles, with dark bolted flanges over every beam."""
    xc, y0, y1, n, zp, rp = P['X'][0], P['y0'], P['y1'], P['n'], P['zp'], P['rp']; by = (y1-y0)/n
    with spot((xc, y0+.05, zp), 'Y'): steel([(0, rp), (y1-y0+.35, rp)], 56); [ring_(z, rp, .15, .085, 20, DARK_, .07) for z in [.12]+[by*j-.05 for j in range(1, n+1)]]
    with spot((xc, y0+.03, zp), '-Y'):
        tint(.95, DARK_); rev(METAL, [(-.02, rp+.15), (.05, rp+.15)], 48); tint(1.15, DARK_); rev(METAL, [(.05, rp+.15), (.05, rp*.86)], 48); tint(.9, DARK_); rev(METAL, [(.05, rp*.86), (.10, rp*.80), (.13, rp*.62), (.20, rp*.56), (.23, rp*.48)], 48); cover(.23, rp*.48, DARK_, METAL); near() and (tint(.6, '8a9296'), bolts(.06, rp+.075, 20, .07))
    m = dark(.9); zr = P['zd']+P['h']
    for j in range(n+1): y = y0+by*j; y = min(max(y, y0+.10), y1-.05); box(m, (xc, y, zr-.10), (.52, .16, .42)); far() or box(m, (xc, y, zp-rp-.03), (.66, .22, .10))
def gables():
    """White sheets in the two ends: the fan's in front, one with a door behind."""
    xc, y0, y1, zd, h, hw = P['X'][0], P['y0'], P['y1'], P['zd'], P['h'], P['hw']; c = lin(OX); zr = zd+h-.24
    for y, s in ((y0-.03, -1), (y1+.03, 1)):
        L = [(xc-hw+.18, zd+.04), (xc+hw-.18, zd+.04), (xc, zr)]; q = [V((a, y, b)) for a, b in L]; faces(COAT, q, [(0, 1, 2) if s < 0 else (2, 1, 0)], False, [c]*3)
        m = dark(.9); box(m, (xc, y+s*.03, zd+.10), (2*hw-.25, .10, .20))
        for e in (-1, 1): a, b = V((xc+e*(hw-.02), y+s*.03, zd+.02)), V((xc+e*.12, y+s*.03, zd+h-.17)); bar(m, a, b, .10, .20)
        if near():
            tint(.72, OX); [box(PAINT, (xc, y+s*.004, z), (2*(hw-.18)*(1-(z-zd)/h)-.10, .012, .018)) for z in (zd+1.05, zd+3.95)]; tint(.5, '7d8488')
            for e in (-1, 1): a, b = V((xc+e*(hw-.42), y+s*.01, zd+.24)), V((xc+e*.22, y+s*.01, zd+h-.72)); k = 16; [box(PAINT, a.lerp(b, i/k), (.045, .03, .045)) for i in range(k+1)]
    with spot((xc, y0-.03, fan_z()), '-Y'): collar_(P['R'], False)
    x, y = 6.05, y1+.03; m = dark(.95); box(m, (x, y+.03, zd+1.10), (1.02, .08, 2.14)); enamel(.93); box(COAT, (x, y+.05, zd+1.08), (.88, .08, 1.98)); tint(.5, DARK_); far() or box(PAINT, (x+.32, y+.11, zd+1.02), (.05, .06, .22)); near() and [box(PAINT, (x, y+.095, zd+1.62+.09*i), (.52, .03, .035)) for i in range(4)]
DECK = (.12, 8.98, .95, 13.45); LANDING = (5.02, 14.05); Z2 = 5.35; UP2 = 7.05       # G2's floor; the landing behind the tent reaches from this x to this y; its height; x of the ladder
def deck2():
    """The steel floor that carries the tent, its legs and braces, the walk along the east eave and a landing behind."""
    x0, x1, y0, y1 = DECK; xl, yl = LANDING; z = Z2; tint(1., '474f53'); LX, LY = (.85, 4.35, 7.85), (1.5, 5.3, 9.1, 12.9)
    for a, b, c, d in ((x0, x1, y0, y1), (xl, x1, y1, yl)): block(a+.02, b-.02, c+.02, d-.02 if d == yl else d+.02, z-.05, z, PAINT)
    if near():
        tint(.55, '3a4042'); [faces(PAINT, [(a, y-.012, z+.004), (b, y-.012, z+.004), (b, y+.012, z+.004), (a, y+.012, z+.004)], [(0, 1, 2, 3)]) for a, b, L in ((8.46, x1-.05, [y0+.3*i for i in range(1, 44)]), (xl, x1-.05, [])) for y in L]; [faces(PAINT, [(x-.012, y1-.2, z+.004), (x+.012, y1-.2, z+.004), (x+.012, yl-.05, z+.004), (x-.012, yl-.05, z+.004)], [(0, 1, 2, 3)]) for x in (xl+.3*i for i in range(1, 11))]
    m = dark(1.); edge = [((x0, y0), (x1, y0)), ((x1, y0), (x1, yl)), ((x1, yl), (xl, yl)), ((xl, yl), (xl, y1)), ((xl, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for a, b in edge:
        a, b = V((*a, 0)), V((*b, 0)); u = (b-a).normalized(); o = V((u.y, -u.x, 0)); bar(m, a-o*.07+UP*(z-.20), b-o*.07+UP*(z-.20), .06, .34); far() or [bar(m, a-u*.0-o*.07+UP*q, b-o*.07+UP*q, .17, .035) for q in (z-.035, z-.37)]
    m = dark(.75); [box(m, ((x0+x1)/2, y, z-.23), (x1-x0-.2, .18, .34)) for y in LY]; [box(m, (x, (y0+y1)/2, z-.22), (.18, y1-y0-.2, .32)) for x in LX]
    for x in LX:
        for y in LY:
            tint(.74); block(x-.36, x+.36, y-.36, y+.36, T, .36, CON); m = dark(.95); box(m, (x, y, (.36+z-.38)/2), (.27, .27, z-.74)); far() or (box(m, (x, y, .39), (.56, .56, .06)), box(m, (x, y, z-.42), (.42, .42, .06)))
            if near(): tint(.5); [box(IRON, (x+i*.21, y+j*.21, .44), (.07, .07, .06)) for i in (-1, 1) for j in (-1, 1)]
    m = dark(.85)
    for x, a, b in ((.85, 1.5, 5.3), (.85, 5.3, 9.1), (7.85, 5.3, 9.1), (.85, 9.1, 12.9)): far() or [bar(m, (x, a+.10, p), (x, b-.10, q), .09, .10) for p, q in ((.62, z-.55), (z-.55, .62))]; far() and bar(m, (x, a, .6), (x, b, z-.5), .12)
    far() or [bar(m, (a+.1, 12.9, p), (b-.1, 12.9, q), .09, .10) for a, b in ((.85, 4.35),) for p, q in ((.62, z-.55), (z-.55, .62))]
    i = .06; fence([(8.50, y0+i, z), (x1-i, y0+i, z), (x1-i, yl-i, z), (UP2+.40, yl-i, z)]); fence([(UP2-.40, yl-i, z), (xl+i, yl-i, z), (xl+i, y1-.25, z)]); steps(UP2, yl+.16, T, z+1.1, 'N', .20, at=[z-.18])


# ------------------------------------------------------------------ the parting drum and what follows it
def parting():
    """A lying drum with a long window in its east side and a round one in its front head: light liquor swims on dark tar."""
    D_ = DRUM[GR]; x, y0, y1, z, r = (D_[k] for k in ('x', 'y0', 'y1', 'z', 'r')); a, b = D_['pane']; L = y1-y0; w = .50 if GR == 2 else .56; hue = DARK_ if GR == 2 else None
    with spot((x, y0, z), 'Y'):
        q = w+.20; steel([(-.0, w), (.0, q), (.015, r*.76), (.07, r*.87), (.17, r*.955), (.30, r), (L-.36, r), (L-.20, r*.95), (L-.08, r*.80), (L-.02, r*.5), (L, .01)], 64)
        ring_(.40, r, .09, .06, 32, None, .055); ring_(L-.46, r, .09, .06, 32, None, .055); far() or [steel([(u-.05, r), (u-.05, r+.018), (u+.05, r+.018), (u+.05, r)], 56, .82) for u in (a-y0-.42, b-y0+.42)]
    with spot((x, y0, z), '-Y'):         # the round window: a bolted ring, a hollow behind it
        for m_, prof, v in ((METAL, [(-.02, w+.17), (.07, w+.17)], .85), (METAL, [(.07, w+.17), (.07, w+.01)], 1.1), (METAL, [(.07, w+.01), (-.06, w)], .45)):
            if hue: tint(v, hue); rev(m_, prof, 48)
            else: steel(prof, 48, v)
        near() and (tint(.55, '7d8488'), bolts(.08, w+.09, 16, .05)); clear_disc(w+.01, .035)
    xo = r-.06; f = .62 if GR == 2 else .66; m = (dark if GR == 2 else bare)(.92)       # the long window: a trunk on the shell, one frame with four bars at one depth
    X = lambda d: x+xo+d
    for s in (-1, 1): box(m, (X(-.02), (a+b)/2, z+s*(f+.03)), (.44, b-a+.24, .07)); box(m, (X(-.02), (a+b)/2+s*((b-a)/2+.085), z), (.44, .07, 2*f+.10))
    for s in (-1, 1): box(m, (X(.215), (a+b)/2, z+s*(f-.035)), (.05, b-a+.10, .11)); box(m, (X(.215), (a+b)/2+s*((b-a)/2), z), (.05, .11, 2*f))
    k = 5; [box(m, (X(.213), a+(b-a)*i/k, z), (.05, .07 if not far() else .10, 2*f-.1)) for i in range(1, k)]
    if near(): tint(.5, '7d8488'); [box(PAINT, (X(.245), a+(b-a)*(i+.5)/14, z+s*(f-.035)), (.03, .045, .045)) for i in range(14) for s in (-1, 1)]
    if not far():
        tint(1.); faces(CLEAR, [(X(.18), a, z-f+.05), (X(.18), b, z-f+.05), (X(.18), b, z+f-.05), (X(.18), a, z+f-.05)], [(0, 1, 2, 3)]); [faces(SKYLIGHT, [(X(.184), a+u, z-f+.08), (X(.184), a+u+q, z-f+.08), (X(.184), a+u+q+.55, z+f-.08), (X(.184), a+u+.55, z+f-.08)], [(0, 1, 2, 3)]) for u, q in ((.35, .22), (.72, .09), ((b-a)*.62, .26))]
    for y in ((y0+.62, y1-1.1) if GR == 2 else (4.1, 9.05)): saddle_(x, y, z, r)
def clear_disc(r, z):
    """A clear round pane with two pale streaks of sky in it."""
    if far(): return
    n = 40 if near() else 20; tint(1.); faces(CLEAR, [polar(r, math.tau*i/n, z) for i in range(n)], [tuple(range(n))])
    for a, b in ((-.62, -.34), (-.24, -.14)): u, s = polar(1, math.radians(38)), polar(1, math.radians(128)); L = [(q, math.sqrt(max(0, 1-q*q))*.985) for q in (a, b)]; faces(SKYLIGHT, [(u*q*r+s*h*r*k)+UP*(z+.006) for q, h, k in ((L[0][0], L[0][1], -1), (L[1][0], L[1][1], -1), (L[1][0], L[1][1], 1), (L[0][0], L[0][1], 1))], [(0, 1, 2, 3)])
TALL = .72                                            # half the height of the picture of the liquids: 3 cm more on each side than any window shows
def liquids_():
    """The two liquids behind both windows, drawn round the drum's middle; the whole picture may rise and fall by 3 cm."""
    D_ = DRUM[GR]; y0, y1, r = D_['y0'], D_['y1'], D_['r']; a, b = D_['pane']; c = (y0+y1)/2; x = r+.015; at = lambda z: .5+z/(2*TALL); tint(1.); f = (.62 if GR == 2 else .66)+.02
    faces(LIQUIDS, [(x, a-c-.05, -f), (x, b-c+.05, -f), (x, b-c+.05, f), (x, a-c-.05, f)], [(0, 1, 2, 3)], False, None, [((a-c)/5.76, at(-f)), ((b-c)/5.76, at(-f)), ((b-c)/5.76, at(f)), ((a-c)/5.76, at(f))])
    w = (.50 if GR == 2 else .56)+.05; n = 32 if not far() else 14; Q = [(w*math.cos(math.tau*i/n), w*math.sin(math.tau*i/n)) for i in range(n)]; faces(LIQUIDS, [(u, y0-c-.004, v) for u, v in Q], [tuple(range(n))], False, None, [(u/5.76+.31, at(v)) for u, v in Q])


# ------------------------------------------------------------------ G2: cooler, column, tanks, pumps
def cooler2():
    x = 10.05; z = 4.85; lie(x, 2.2, 9.7, z, .62, 'paint', .24); m = dark(.95)
    for y in (4.1, 8.05): cradle_up(x, y, z, .62, 3.10, .42, .10)
    run([(x, 9.0, 3.22), (x, 9.0, z-.58)], .24, STEELP); dial((x, 6.2, z+.60)); relief((x, 6.9, z+.60))
    run([(x, 9.68, z), (x, 12.25, z)], .30, STEELP, bend=.4); flange((x, 10.95, z), N, .30, .12, .07, 14, DARK_)
def cradle_up(x, y, z, r, z0, half, w):
    """A plate that stands on the drum and holds the cooler above it."""
    m = dark(.95) if GR == 2 else bare(.7); zt = z-math.sqrt(max(.01, r*r-half*half))+.02; box(m, (x, y, (z0+zt)/2), (2*half, 2*w, zt-z0)); far() or [box(m, (x+s*(half-.02), y, (z0+zt)/2+.05), (.06, 2*w+.16, zt-z0+.06)) for s in (-1, 1)]; box(m, (x, y, zt-.02), (2*half+.10, 2*w+.14, .06))
COLUMN = (10.05, 13.2); WALK2 = 9.6
def column2():
    """The separator: what is left of the vapour rises through it and drops its last mist."""
    c = COLUMN; r = 1.; z1 = 11.30; top = upright(c, r, z1, STEELP, .56, .28, 4, (), None, 5, 60)
    with here(*c):
        wall(r+.035, 5.62, 10.05, OX, 3, 8, None, 60); far() or [(tint(.92, OX), rev(COAT, [(q-.03, r-.01), (q-.03, r+.055), (q+.03, r+.055), (q+.03, r-.01)], 48)) for q in (5.62, 10.05)]; ring_(5.45, r, .14, .07, 32, None); ring_(3.1, r, .02, .05)
    a = math.radians(-38); R = 1.46; con.walk(c, r+.045, R, WALK2, (a,), arms=[a+.5+math.tau*i/7 for i in range(7)], shell=r); con.rung_way(c, R, a, (WALK2,), r, True)
    if not far(): m = dark(.8); [bar(m, polar(r-.03, t, WALK2-.80)+V((*c, 0)), polar(R-.12, t, WALK2-.16)+V((*c, 0)), .07) for t in [a+.5+math.tau*i/7 for i in range(7)]]
    q = .28; x, y = c; ring = top+.10; run([(x, y, top-.05), (x, y, 12.72), (x, 15., 12.72), (x, 15., 1.45)], q, STEELP, (True, False), .50); flange((x, 14.1, 12.72), N, q, .10, .06, 12, DARK_); taper((x, 15., 1.45), (x, 15., 1.10), q, SMALL); run([(x, 15., 1.10), (x, 15., PORT), (11.32, 15., PORT)], SMALL, STEELP, (False, False), .36); port_at('E', 15., SMALL, STEELP, PORT); valve((10.95, 15., PORT), UP, SMALL, .34)
    for z in (3.2, 7.2, 10.5): clamp((x, y+r-.03, z), (x, 15., z), q)
    b = math.radians(-12); relief((x+.62*math.cos(b), y+.62*math.sin(b), z1+.30)); near() and manhole((x+.99*math.cos(-1.35), y+.99*math.sin(-1.35), 2.2), (math.cos(-1.35), math.sin(-1.35), 0), .30); near() and (dial((x-.1, y-.62, z1+.34)))
CATCH = (8.62, 11.2)
def blind(c, top, r):
    """The closed neck on a small vessel's dome, with a gauge on it."""
    if far(): return
    with here(*c): steel([(top-.08, r+.05), (top+.04, r+.05)], 24, .85); cover(top+.04, r+.05, '8d9294', METAL); near() and bolts(top+.045, r+.02, 6, .03)
    near() and dial((*c, top+.03))
def catch2():
    """What the column catches runs over into this pot and from there back into the drum, above the liquid that stands in it."""
    c = CATCH; r = .42; top = upright(c, r, 3.45, STEELP, .5, .09, 1, (), None, 3, 32, .12); near() and manhole((c[0], c[1]-r*.99, 1.5), (0, -1, 0), .15); x, y = COLUMN
    run([(x-.97, y, 2.90), (c[0], y, 2.90), (c[0], c[1]+r-.02, 2.90)], .11, STEELP, bend=.22, ends=(False, True)); z = 2.68; run([(c[0]+r-.02, c[1], z), (x, c[1], z), (x, 9.52, z)], .11, STEELP, bend=.22); blind(c, top, .12)
def tank():
    """The condensate tank under the west side of the tent."""
    if GR == 2:
        x, z, r = 2.4, 1.6, .95; dished(x, 2.4, 11.4, z, r, OX, .42, (3., 6.)); [saddle_(x, y, z, r) for y in (3.7, 10.1)]; relief((x, 8.2, z+r-.02)); dial((x, 5.6, z+r)); near() and manhole((x, 4.6, z+r-.01), UP, .30)
    else:
        x, z, r = 2.5, 1.75, 1.0; dished(x, 3.6, 11.2, z, r, OX, .42, (2.4, 5.2), False); [saddle_(x, y, z, r) for y in (4.9, 9.9)]; relief((x, 8.6, z+r-.02)); dial((x, 6.2, z+r)); near() and manhole((x, 5.4, z+r-.01), UP, .30)
PUMPS = (2.85, 4.35); FILTERS = ((5.75, 7.4), (5.75, 9.4))
def pumps2():
    """Two pumps, one at work and one in reserve, bring the condensate from the tank through two filters into the day tank."""
    k = .78; x = 5.75; zs = .80; h = STEELP; q = .13; xs = x-1.42*k; xo = x-.95*k; zz = zs-.98*k; zo = 1.62*k+zz
    tint(.74); block(xs-.10, x+1.62*k, PUMPS[0]-.56, PUMPS[1]+.56, T, .24, CON)
    for y, hue in zip(PUMPS, (TEALP, '41627a')): feed_pump(x, y, k, hue, math.pi/2, zz); m = dark(.8); block(x-1.43*k, x+1.43*k, y-.43*k, y+.43*k, .30, .508*k+zz, m)
    ym = sum(PUMPS)/2; run([(3.32, ym, 1.6), (3.72, ym, 1.6), (3.72, ym, zs)], q, h, (True, False), .22); run([(xs, PUMPS[0], zs), (3.72, PUMPS[0], zs), (3.72, PUMPS[1], zs), (xs, PUMPS[1], zs)], q, h, bend=.22); tees([((3.72, ym, zs), UP)], q)
    zt = 2.35; (fx, fy), (gx, gy) = FILTERS; r = .52; run([(xo, PUMPS[0], zo-.05), (xo, PUMPS[0], zt), (xo, fy, zt), (fx-r+.02, fy, zt)] if xo < fx-r else [(xo, PUMPS[0], zo-.05), (xo, PUMPS[0], zt), (xo, fy-r-.0, zt)], q, h, bend=.24); run([(xo, PUMPS[1], zo-.05), (xo, PUMPS[1], zt)], q, h, (True, False)); tees([((xo, PUMPS[1], zt), (0, 0, -1))], q)
    [valve((xo, y, 1.88), (-1, 0, 0), q, .28) for y in PUMPS]
    for i, c in enumerate(FILTERS): top = upright(c, r, 2.75, STEELP, .5, .09, 1, (), None, 4+i, 36, .14); near() and manhole((c[0]+r*.99, c[1], 1.7), (1, 0, 0), .17); blind(c, top, .14)
    run([(fx, fy+r-.02, 1.35), (fx, gy-r+.02, 1.35)], .12, h); run([(gx, gy+r-.02, 1.35), (gx, 16.05, 1.35)], .12, h); stand(gx, 12.2, 1.35, .12); stand(gx, 14.6, 1.35, .12); far() or joints([((gx, 13.2, 1.35), N)], .12, h)
def day():
    """The day tank on the north edge."""
    x0, x1, y, z, r = 4.55, 7.75, 16.75, 1.35, .72; drum_((x0, y, z), x1-x0, r, OX, ()); m = dark(.9)
    for x in (5.35, 6.95):
        tint(.74); block(x-.30, x+.30, y-.72, y+.72, T, .40, CON)
        with here(x, y, 0, math.pi/2): cradle((0, z), r-.012, r*.7, -.15, .15, DARK_, METAL, .9)
    relief((6.5, y, z+r-.02)); dial((5.9, y, z+r)); q = .17; run([(x0+.10, y, z), (3., y, z), (3., y, LOW), (3., 17.32, LOW)], q, STEELP, (True, False), .30); port_at('N', 3., q, STEELP, LOW)
def drops(a, y, z):
    """The drops that the inlet catches run south into the condensate tank."""
    run([(*a, z), (a[0], y, z)], .11, STEELP, (False, False)); far() or [flange((a[0], q, z), N, .11, .07, .05, 8) for q in (a[1]-.16,)]; valve((a[0], (a[1]+y)/2, z), UP, .11, .24)
def inlet2():
    """The vapour's own way: edge, inlet drum, up behind the tent and into the ridge pipe."""
    c = (2., 15.); r = .85; xc, zp = P['X'][0], P['zp']; port_at('W', 15., SMALL, STEELP, PORT, .20); pipe([(.18, 15., PORT), (.55, 15., PORT), (.55, 15., .92)], SMALL, STEELP, bend=.24, ends=False); taper((.55, 15., .90), (.55, 15., 1.25), SMALL, .28); run([(.55, 15., 1.25), (.55, 15., 2.05), (c[0]-r+.02, 15., 2.05)], .28, STEELP, (False, True), .40)
    top = upright(c, r, 3.0, STEELP, .55, .50, 2, (), None, 2, 48, .20)
    with here(*c): ring_(2.75, r, .06, .05, 0, DARK_)
    run([(2., 15., top-.05), (2., 15., 4.35), (xc, 15., 4.35), (xc, 15., zp), (xc, P['y1']+.38, zp)], .48, STEELP, (False, True), .78); flange((2., 15., top+.05), UP, .48, .12, .07, 18, DARK_, .06); far() or [flange((xc, 15., z), UP, .48, .12, .07, 18, DARK_, .06) for z in (6.6, 9.4)]
    clamp((xc, DECK[3]-.1, Z2-.2), (xc, 15., Z2-.2), .48, .14); clamp((xc, P['y1']+.02, 8.4), (xc, 15., 8.4), .48, .12); near() and manhole((2., 15.-r+.01, 1.7), (0, -1, 0), .24)
    drops((2.3, 14.22), 11.2, 1.0)
def drains():
    """From the eaves down: west into the tank, east into the parting drum; from the drum out to the east edge."""
    h = STEELP; D_ = DRUM[GR]; x, z, r = D_['x'], D_['z'], D_['r']; q = .16 if GR == 2 else .15; hw = P['hw']; ze = P['zd']+(.13 if GR == 2 else .12); o = .28 if GR == 2 else .26; xe, xw = P['X'][-1]+hw+o, P['X'][0]-hw-o; zf = 3.78 if GR == 2 else 4.15; tx, tz = (2.4, 1.6+.95) if GR == 2 else (2.5, 1.75+1.0)
    run([(xe, 5., ze), (xe, 5., zf), (x, 5., zf), (x, 5., z+r-.05)], q, h, (False, True), .30); run([(xw, 7., ze), (xw, 7., zf), (tx, 7., zf), (tx, 7., tz-.05)], q, h, (False, True), .30); lo = (Z2+.02, Z2-.10) if GR == 2 else (6.18, 5.69); [through((a, b, lo), q, DARK_ if GR == 2 else None) for a, b in ((xe, 5.), (xw, 7.))]
    zj = zf+(.62 if GR == 2 else 1.15)      # at G3 above the brace
    far() or joints([((xe, 5., zj), UP), ((xw, 7., zj), UP)], q, h)
    q = .19; run([(x, 3., z-r+.05), (x, 3., LOW), (11.32, 3., LOW)], q, h, (False, False), .28); port_at('E', 3., q, h, LOW); valve((11.0, 3., LOW), UP, q, .34)
def coolant():
    """Coolant in and back at the front edge: the block behind the flange holds both ways apart; one pipe climbs to the cooler, the other comes down beside it."""
    h = STEELP; q = .17; port_at('S', 7., q, h, LOW, .70 if GR == 2 else .76)
    if GR == 2:
        x = 10.05; r = .62; z = 4.85; xb = 7.34; tint(.74); block(6.62, 7.38, .66, 1.52, T, .26, CON); m = dark(.95); box(m, (7., 1.03, .63), (.60, .74, .76)); run([(xb-.05, .74, LOW), (8.72, .74, LOW), (8.72, .74, 3.74), (8.72, 3.3, 3.74), (x, 3.3, 3.74), (x, 3.3, z-r+.03)], q, h, bend=.32); zr = z-.07; xr = 8.38; q2 = .13; run([(x-r+.03, 3.0, zr), (xr, 3.0, zr), (xr, 3.0, LOW), (xr, 1.17, LOW), (xb-.05, 1.17, LOW)], q2, h, bend=.28)
        far() or (joints([((8.72, .74, 2.2), UP), ((xr, 3.0, 2.6), UP)], q, h), [quarter((8.05, y, LOW), (1, 0, 0), k) for y, k in ((.74, q), (1.17, q2))], dial((7., 1.03, 1.0)))
    else:
        x = 9.70; r = .55; z = 5.0; xb = 7.40; L = body(6.6, 7.4, .72, 1.72, .16, 1.10, .10); q2 = .13; run([(xb-.05, .98, LOW), (8.05, .98, LOW), (8.05, .98, z), (8.05, 3.4, z), (x-r+.03, 3.4, z)], q, h, bend=.36); run([(x-r+.03, 4.4, z), (7.62, 4.4, z), (7.62, 4.4, LOW), (7.62, 1.46, LOW), (xb-.05, 1.46, LOW)], q2, h, bend=.30)
        far() or joints([((8.05, .98, 2.6), UP), ((7.62, 4.4, 2.6), UP)], q, h)
def quarter(p, d, r): con.quarter_turn(p, d, r)
def electric2():
    """The switch cabinet at the north edge. A cable duct in the slab, under steel plates, leads to a leg of the floor and to the two pumps."""
    x0, x1, y0, y1 = 8.72, 10.32, 17.02, 17.94; tint(.74); block(x0-.06, x1+.06, y0-.06, .04+y1, T, .28, CON); soft(x0, x1, y0, y1, .05, [(.28, 0), (2.24, 0), (2.32, .06)], COAT, OX, .97, None, .04, ('foot',)); dark(.9); box(METAL, (9., 17.955, AIR), (.52, .07, .44)); tint(.25); [box(BLACK, (9.+.15*i, 17.988, AIR), (.10, .024, .24)) for i in (-1, 0, 1)]
    if far(): return
    w = (x1-x0)/2
    for i in range(2):
        a = x0+w*i; tint(1., OX); box(COAT, (a+w/2, y0-.012, 1.28), (w-.07, .03, 1.80)); tint(.45, DARK_); box(PAINT, (a+w-.12, y0-.045, 1.30), (.045, .04, .24)); near() and [box(PAINT, (a+w/2, y0-.03, q+.06*j), (w*.55, .02, .028)) for q in (.55, 1.75) for j in range(5)]
    X = 8.14; tint(.62, '7e8386'); [block(a, b, c, d, T, T+.03, PAINT) for a, b, c, d in ((X-.15, x0+.02, 17.18, 17.48), (X-.15, X+.15, 13.05, 17.18), (7.05, 7.35, 2.6, 12.75), (7.05, X+.15, 12.75, 13.05))]
    if near(): tint(.3); [block(X-.15, X+.15, y-.008, y+.008, T+.03, T+.034, PAINT) for y in (13.6+.6*i for i in range(6))]; [block(7.05, 7.35, y-.008, y+.008, T+.03, T+.034, PAINT) for y in (3.2+.6*i for i in range(16))]
    for o in (-.04, .05): wire([(8.02, 12.98+o, T+.02), (8.02, 12.98+o, Z2-.45)], .026)
    near() and junction((7.985, 12.9, 1.75), (1, 0, 0), 0, 1.3)
    for y in PUMPS: wire([(7.12, y+.12, T+.02), (7.12, y+.12, .95), (6.98, y+.12, 1.02), (6.6, y+.05, 1.02)], .03)
def slab2():
    ground([((10.05, 5.5), 3., .40), ((5.4, 3.7), 2., .5), ((2.4, 7.), 3., .3), ((10.05, 13.2), 1.9, .35), ((2., 15.), 1.6, .35), ((6., 16.7), 2., .3)])
    if near(): grate(11.35, 1.35); grate(11.4, 10.9)
def grate(x, y, L=.9, w=.24):
    tint(.35, '4a4f51'); block(x-w/2, x+w/2, y-L/2, y+L/2, T, T+.014, PAINT); tint(.10); [block(x-w*.38, x+w*.38, y-L/2+.05+.09*i, y-L/2+.095+.09*i, T+.014, T+.017, PAINT) for i in range(int((L-.08)/.09))]


# ------------------------------------------------------------------ G3: two tents in one body
def ground3(o=0.):
    """The dark slopes under the fins as one line from the west eave over both ridges to the east eave, with round ridges and a round valley; `o` metres further out."""
    X, hw, h, zd = P['X'], P['hw'], P['h'], P['zd']; L = [(X[0]-hw, zd), (X[0], zd+h), (sum(X)/2, zd), (X[1], zd+h), (X[1]+hw, zd)]; return outset(rounded(L, (0, .7, 1.2, .7, 0), False), -o, False)
def front3(o=0.):
    """The outline of the one front plate for both tents, against the clock."""
    X, hw, h, zd = P['X'], P['hw'], P['h'], P['zd']; L = [(X[0]-hw, zd), (X[1]+hw, zd), (X[1], zd+h), (sum(X)/2, zd), (X[0], zd+h)]; return outset(rounded(L, (.30, .30, .72, 1.2, .72)), o)
def shell3():
    """The dark ground, the front and rear plates, the brushed beams between the bays."""
    y0, y1, n = P['y0'], P['y1'], P['n']; by = (y1-y0)/n; G_ = ground3(); sheet_(G_, y0+.12, y1-.12, COAT, [lin('0d0f10')]*len(G_))
    M = front3(.05)
    for a, b, s in ((y0-.17, y0+.13, -1), (y1-.13, y1+.17, 1)):
        slab_(M, a, b, COAT, OX, 1., .10); f = a if s < 0 else b; Q = front3(-.05); k = len(Q); L = [V((p[0], f+s*.035, p[1])) for p in Q]
        if not far(): i0 = min(range(k), key=lambda i: Q[i][1]+Q[i][0]*.01); wire_ring(L, .065)
        near() and [flange((x, f+s*.0, P['zd']+.36), N*s, .02, .07, .035) for x in (P['X'][0]-P['hw']+.62, P['X'][1]+P['hw']-.62)]
        panel3(f, s)
    O = ground3(.40); w, t = .15, .055; c = lin(STEEL)
    for j in range(1, n):        # flat straps with round edges, over both tents and through the valley
        y = y0+by*j; S_ = sides(O, False); sec = lod(((-1, -1), (-1, .2), (-.8, 1), (.8, 1), (1, .2), (1, -1)), ((-1, -1), (-.8, 1), (.8, 1), (1, -1)), ((-1, 1), (1, 1))); m = len(sec); P_, C_ = [], []
        for p, q in zip(O, S_):
            tone = .24+.32*max(0., (-q).y)**2+.40*math.exp(-((p[1]-9.1)/.55)**2)
            for u, v in sec: P_.append((p[0]-q.x*v*t, y+u*w, p[1]-q.y*v*t)); C_.append([min(1., x*tone*(.62 if v < 0 else 1.)) for x in c])
        faces(COAT, P_, [(i*m+k, (i+1)*m+k, (i+1)*m+k+1, i*m+k+1) for i in range(len(O)-1) for k in range(m-1)], True, C_)
def wire_ring(L, r):
    """A round steel rod along a closed line that lies in one upright plane."""
    n = 8 if near() else 4; k = len(L); P_, C_ = [], []; c = lin(STEEL, .95)
    for i, p in enumerate(L):
        d = (L[(i+1) % k]-L[i-1]).normalized(); o = d.cross(N).normalized()
        for j in range(n): a = math.tau*j/n; q = o*math.cos(a)+N*math.sin(a); P_.append(p+q*r); C_.append([min(1., x*shine(q)) for x in c])
    faces(STAINLESS, P_, [(i*n+j, ((i+1) % k)*n+j, ((i+1) % k)*n+(j+1) % n, i*n+(j+1) % n) for i in range(k) for j in range(n)], True, C_)
def panel3(f, s):
    """Between the fans the shared plate ends in a panel with a round top and five deep fins."""
    xm = sum(P['X'])/2; zd = P['zd']; k = lod(14, 8, 5); z1 = zd+3.45; arch = lambda w, z0: [(xm-w, z0), (xm+w, z0)]+[(xm+w*math.cos(math.pi*t/k), z1+w*math.sin(math.pi*t/k)) for t in range(k+1)]; y = lambda a, b: (min(f+s*a, f+s*b), max(f+s*a, f+s*b))
    slab_(arch(.70, zd-.34), *y(-.02, .16), COAT, STEEL, .62, .04); tint(1.); L = arch(.60, zd-.26); y_ = f+s*.163; faces(COAT, [(a, y_, b) for a, b in L], [tuple(range(len(L))) if s < 0 else tuple(range(len(L)))[::-1]], False, [lin('1c2022')]*len(L))
    for i in range(5):
        e = (i-2)*.235; zt = z1+math.sqrt(.60**2-e*e)-.05; r = lod(5, 3, 1); D = .42; lo = zd-.20; t = .05
        prof = [(lo, .10*D)]+[(lo+.16*(1-math.cos(math.pi/2*q/r)), D*(.35+.65*math.sin(math.pi/2*q/r))) for q in range(r+1)]+[(zt-.22*(1-math.sin(math.pi/2*q/r)), D*(.35+.65*math.cos(math.pi/2*q/r))) for q in range(r+1)]+[(zt, .10*D)]
        upright_fin(xm+e, f+s*.15, s, prof, t)
def upright_fin(x, y, s, prof, t):
    """A fin that stands on a wall that looks south (s = -1) or north. `prof` is a list of (height, depth)."""
    c = lin(ALU); rows = lod(((-1, 0), (-1, .945), (-.7, .985), (0, 1.), (.7, .985), (1, .945), (1, 0)), ((-1, 0), (-1, .95), (0, 1.), (1, .95), (1, 0)), ((-1, 0), (-1, 1), (1, 1), (1, 0))); k = len(prof); P_, C_ = [], []
    for u, d in rows:
        for z, D in prof: P_.append((x+u*t, y+s*D*d, z)); q = .05 if d == 0 else .45 if far() else .32+.84*(1-abs(u)); C_.append([v*q for v in c])
    fs = [(j*k+i, (j+1)*k+i, (j+1)*k+i+1, j*k+i+1) for j in range(len(rows)-1) for i in range(k-1)]; faces(SATIN, P_, fs if s < 0 else [f[::-1] for f in fs], True, C_); w = len(rows)
    if not far(): [faces(SATIN, [P_[j*k+i] for j in range(w)], [tuple(range(w)) if (i == 0) == (s > 0) else tuple(range(w))[::-1]], False, [[v*.8 for v in c]]*w) for i in (0, k-1)]
DEPTH3, THICK = .40, .055                             # a fin's depth and half its thickness
def fins3():
    """Seven deep fins a bay. Those of the outer slopes end round; those of the inner slopes run down into the valley, over the shared plate and up into the other tent."""
    X, hw, h, zd, y0, y1, n = (P[k] for k in ('X', 'hw', 'h', 'zd', 'y0', 'y1', 'n')); by = (y1-y0)/n; xm = sum(X)/2; lo, hi = zd+.24, zd+h-1.52; L_ = math.hypot(hw, h); e = lod(5, 2, 1); m = 7 if not far() else 4; t = THICK if not far() else .10; D = DEPTH3
    q = lambda i: i/e*math.pi/2; way = [(lo+.22*(1-math.cos(q(i))), D*(.30+.70*math.sin(q(i)))) for i in range(e+1)]+[(hi-.30*(1-math.sin(q(i))), D*(.30+.70*math.cos(q(i)))) for i in range(e+1)]
    surf = lambda side, z: (X[side]+(1 if side else -1)*hw*(1-(z-zd)/h), z); put = lambda p, side, d: (p[0]+(1 if side else -1)*h/L_*d, p[1]+hw/L_*d)
    # The inner slopes: down on one side, round the valley and up again.
    V_ = rounded([(X[0]+hw*(1-(hi-zd)/h), hi), (xm, zd), (X[1]-hw*(1-(hi-zd)/h), hi)], (0, 1.2, 0), False, lod(9, 5, 3)); half = .50; zt = zd+3.45; top = lambda x: zt+math.sqrt(max(0., half*half-(x-xm)**2)); floor = lambda x: next((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a, b in zip(V_, V_[1:]) if a[0] <= x <= b[0]), zd); T_ = outset(V_, -D, False); high = lambda x: next((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a, b in zip(T_, T_[1:]) if a[0] <= x <= b[0]), zd)
    inner = [(hi-.30*(1-math.sin(q(i))), D*(.30+.70*math.cos(q(i)))) for i in range(e+1)][::-1]; s0 = hw/h
    left = [((X[0]+hw*(1-(z-zd)/h), z), d) for z, d in inner]; root = [p for p, _ in left]; rim = [(p[0]+h/L_*d, p[1]+hw/L_*d) for p, d in left]; xl = xm-half; mid = [(a, b) for a, b in zip(V_, T_) if a[0] > root[-1][0]+.03 and a[0] < xl-.04 and rim[-1][0]+.03 < b[0] < xl-.04]; root += [a for a, _ in mid]; rim += [b for _, b in mid]
    root += [(xl, floor(xl))]*2; rim += [(xl, high(xl)), (xl, zt)]; k = lod(7, 4, 2); C_ = [xm-half*math.cos(math.pi*i/k) for i in range(1, k)]; root += [(x, floor(x)) for x in C_]; rim += [(x, top(x)) for x in C_]
    root += [(xm+half, floor(xm+half))]*2; rim += [(xm+half, zt), (xm+half, high(xm+half))]; root += [(2*xm-a[0], a[1]) for a, _ in mid[::-1]]; rim += [(2*xm-b[0], b[1]) for _, b in mid[::-1]]; root += [(2*xm-a, b) for a, b in [p for p, _ in left][::-1]]; rim += [(2*xm-a, b) for a, b in [(p[0]+h/L_*d, p[1]+hw/L_*d) for p, d in left][::-1]]
    for j in range(n):
        ya = y0+by*j+.21; wide = by-.42
        for i in range(m):
            y = ya+wide*(i+.5)/m
            for side in (0, 1):
                W_ = [(surf(side, z), d) for z, d in way]; R_ = [p for p, _ in W_]; Q_ = [put(p, side, d) for p, d in W_]
                if side: R_, Q_ = R_[::-1], Q_[::-1]
                rib(R_, Q_, y, t, ALU, 1., .05)
            rib(root, rim, y, t, ALU, 1., .04)
    tint(.55, STEEL); block(xm-.09, xm+.09, y0+.05, y1-.05, zd+.9, 9.9, COAT)      # the shared plate; the fins run over its top
def ridge3():
    """Two vapour pipes on saddles; from each a bent pipe to both sides of every bay, a header under it, a pipe along the outer eaves."""
    X, hw, h, zd, y0, y1, n, zp, rp = (P[k] for k in ('X', 'hw', 'h', 'zd', 'y0', 'y1', 'n', 'zp', 'rp')); by = (y1-y0)/n; zh = 10.23; o = rp+.40
    for x in X:
        with spot((x, y0-.02, zp), 'Y'): steel([(0, rp), (y1-y0+.40, rp)], 52); [ring_(z, rp, .115, .075, 14, None, .06) for z in [.10]+[by*j for j in range(1, n+1)]]
        with spot((x, y0-.02, zp), '-Y'): k = lod(8, 5, 3); steel([(-.02, rp+.02), (.04, rp+.02)]+[(.04+.40*math.sin(math.pi/2*i/k), max(.01, rp*math.cos(math.pi/2*i/k)**.8)) for i in range(k+1)], 48)
        m = bare(.72)
        for j in range(n+1): y = min(max(y0+by*j, y0+.05), y1-.05); box(m, (x, y, (zd+h-1.35+zp-rp+.12)/2), (.42, .15, zp-rp+.12-(zd+h-1.35)))
        for j in range(n):
            yc = y0+by*(j+.5)
            for s in (-1, 1):
                a, b = V((x+s*o, y0+by*j+.22, zh)), V((x+s*o, y0+by*(j+1)-.22, zh)); capped(a, b, .14, 18)
                pipe([(x, yc, zp+.04), (x+s*o, yc, zp+.04), (x+s*o, yc, zh)], .165, STEELP, bend=.34, ends=False); far() or (flange((x+s*(rp+.03), yc, zp+.04), E*s, .165, .06, .035, 8, None, .035), flange((x+s*o, yc, zh+.17), UP, .165, .045, .03))
    for s, x in ((-1, X[0]-hw-.26), (1, X[1]+hw+.26)):
        r = .165
        capped((x, y0-.12, zd+.12), (x, y1+.10, zd+.12), r, 24); far() or [flange((x, y0+by*j, zd+.12), N, r, .045, .035) for j in range(1, n)]
        far() or [steel_tube([(x, y0+by*(j+.5), zd+.12), (x-s*.50, y0+by*(j+.5), zd+.12+.0)], .085, .2) for j in range(n)]
FLOOR3 = (.14, 11.86, .78, 12.17, 5.70, 6.17); LEGS3 = ((.6, 6., 11.4), (1.4, 6.45, 11.5))
def floor3():
    """The pale floor with rounded edges on round legs."""
    x0, x1, y0, y1, z0, z1 = FLOOR3; L = plan(x0, x1, y0, y1, .62); k = lod(3, 2, 1); e = .09; hull(L, [(z0+e-e*math.cos(math.pi/2*i/k), e-e*math.sin(math.pi/2*i/k)) for i in range(k+1)]+[(z1-e+e*math.sin(math.pi/2*i/k), e-e*math.cos(math.pi/2*i/k)) for i in range(k+1)], COAT, OX, 1., True, True); strap(L, 5.86, 5.92, -.01, .012) if near() else None
    tint(.98, OX); W_ = lin(OX, .98)
    for x in LEGS3[0]:
        for y in LEGS3[1]:
            lo = T if not (x == 6. and y == 6.45) else 3.46; r = .21
            with here(x, y):
                if lo == T: m = bare(.70); box(m, (0, 0, T+.03), (.86, .86, .06)); near() and (tint(.5), [box(IRON, (i*.32, j*.32, T+.09), (.075, .075, .07)) for i in (-1, 1) for j in (-1, 1)]); steel([(T+.06, .34), (T+.13, .34), (T+.20, r+.03), (T+.30, r)], 28, .8)
                else: steel([(lo, .36), (lo+.06, .36), (lo+.10, r+.03), (lo+.20, r)], 28, .8)
                smooth(COAT, [(lo+.15, r), (5.05, r), (5.45, r+.09), (5.72, r+.23)], 28, lambda a, out, up: W_, .25); far() or steel([(5.0, r), (5.0, r+.02), (5.06, r+.02), (5.06, r)], 28, .85)
    m = COAT
    for x in (.6, 11.4):
        A_ = [((x, 6.45, .62), (x, 11.5, 5.15)), ((x, 6.45, 5.15), (x, 11.5, .62))]; [tube(m, [a, b], .075, 10) if not far() else (tint(.98, OX), bar(m, a, b, .14)) for a, b in A_]
def fans3():
    for x in P['X']:
        with spot((x, P['y0']-.17, fan_z()), '-Y'): collar_(P['R'], True)
def bodies3():
    """Closed bodies on the slab: inlet, control cabinet, pump house."""
    L = body(1.13, 2.77, 13.92, 16.08, .42, 3.95, .30, (1.65, 2.35), 1); groove(L, 3.0)
    L = body(1.2, 4.9, .95, 2.6, .52, 2.2, .34, (.92, 1.36), 2, .30); L2 = body(4.6, 7.2, 3.4, 10.4, .55, 3.5, .36, (1.45, 2.05), 3); groove(L2, 2.75)
    if near():
        tint(.5, '6d7274'); [box(COAT, (3.05, .945, .42+.055*i), (1.9, .02, .022)) for i in range(5)]; tint(.62, OX); [box(PAINT, (x, 3.394, 1.0), (.014, .012, 1.0)) for x in (5.9,)]; [box(PAINT, (7.203, y, 1.0), (.012, .014, .84)) for y in (5.2, 7.0, 8.8)]; [box(PAINT, (7.203, y, 2.75), (.012, .014, 1.0)) for y in (5.2, 7.0, 8.8)]
        manhole((5.9, 8.4, 3.49), UP, .30); manhole((3.9, 1.8, 2.19), UP, .22)
TOWER = (7.3, 11.7, 13.75, 17.35, 1.2); GLASS3 = (9.85, 14.85)
def tower3():
    """The cold tower: closed and off-white, round at its corners. Behind two bent windows stand the frosted plates that part the light gases."""
    x0, x1, y0, y1, q = TOWER; lo, hi = GLASS3; cuts = ((0, 8.95), (1, 16.05), (2, 10.25)); L = plan(x0, x1, y0, y1, q, cuts); k = len(L); at = lambda x, y: min(range(k), key=lambda i: (L[i][0]-V((x, y))).length); a, b = at(8.95, y0), at(x1, 16.05); c, d = at(10.25, y1), at(x0, 16.15); open_ = ((a, b), (c, d)); rest = ((0, a), (b, c), (d, k))
    hull(L, [(1.0, 0), (lo, 0)], COAT, OX, 1., False); hull(L, [(lo, 0), (hi, 0)], COAT, OX, 1., False, False, rest); hull(L, [(hi, 0)]+roll(16.6, .70), COAT, OX, 1.)
    F_ = [(p+n*.045, n) for p, n in L]; hull(F_, [(T, 0), (.98, 0), (1.03, .05)], METAL, '5d6366', .8, False); m = dark(.9); strap(L, T, .30, .0, .10, METAL); near() and [box(m, (*(p+n*.075), .33), (.07, .07, .06), math.atan2(n.y, n.x)) for p, n in L[::2]]
    for z in (6.0, 9.36, 15.25): strap(L, z, z+.13, -.01, .03)
    for (i, j), n_ in zip(open_, (3, 2)): window3(L[i:j+1], lo, hi, n_)
    if near(): groove(L, 3.6); groove(L, 7.9)
    # The roof: an octagon of rails with a gate, a hatch and a small safety valve; the ladder in the west with hand rails across the round edge.
    a, b, c, d, e = 8.0, 11.0, 14.35, 16.55, .70; z = 16.6; O = [(a, d-e), (a+e, d), (b-e, d), (b, d-e), (b, c+e), (b-e, c), (a+e, c), (a, c+e)]; fence([(*p, z) for p in O]); yl = 15.45; steps(x0-.18, yl, T, z+1.1, 'W', .20, at=[.8, 3.2, 5.6, 8.0, 10.4, 12.8, 15.2])
    if not far():
        tint(.95, YELLOW); [bar(COAT, (x0-.18, yl+s*.24, z+1.07), (a, yl+s*.40, z+1.07), .045) for s in (-1, 1)]; tint(.9, '7e8386'); block(x0-.10, a+.1, yl-.30, yl+.30, z+.0, z+.035, PAINT); m = bare(.7); [bar(m, (x0-.08, yl+s*.28, z-.01), (a, yl+s*.28, z-.01), .05, .07) for s in (-1, 1)]; [bar(m, (x0-.06, yl+s*.28, z-.04), (x0+.10, yl+s*.28, z-.62), .05) for s in (-1, 1)]
        with here(9.7, 15.5): steel([(z-.02, .55), (z+.14, .55), (z+.17, .60), (z+.21, .60), (z+.30, .40), (z+.33, .0)], 36, .9); near() and bolts(z+.215, .56, 14, .045)
        with here(10.4, 14.95): tint(.75, IRONP); rev(PAINT, [(z-.05, .09), (z+.18, .09), (z+.20, .14), (z+.40, .14), (z+.44, .09), (z+.66, .08), (z+.70, 0)], 14)
def window3(W_, lo, hi, posts):
    """A bent window: a stack of frosted plates with round noses, in front of them clear glass, slim posts and a dark bolted frame."""
    k = len(W_); u = [0.]; [u.append(u[-1]+(q[0]-p[0]).length) for p, q in zip(W_, W_[1:])]; at = lambda d, z: [(*(p+n*d), z) for p, n in W_]; quads = lambda rows, m, uv, cols=None: faces(m, [p for r in rows for p in r], [(j*k+i, j*k+i+1, j*k+k+i+1, j*k+k+i) for j in range(len(rows)-1) for i in range(k-1)], True, cols, uv); f = .12
    m_ = 21; step = (hi-lo-2*f+.06)/m_; z0 = lo+f-.03; tint(1.)
    if near():
        quads([at(-.27, lo+.05), at(-.27, hi-.05)], FROST, [(x/2.6, .02) for _ in (0, 1) for x in u])
        for j in range(m_): z = z0+step*j; rows = ((-.27, .06, .04), (-.13, .07, .22), (-.085, .32, .50), (-.085, .66, .72), (-.13, .92, .90), (-.27, .96, .98)); quads([at(d, z+step*t) for d, t, _ in rows], FROST, [(x/2.6+.37*j, w) for _, _, w in rows for x in u])
    else: quads([at(-.09, z0), at(-.09, z0+step*m_)], FROST, [(x/2.6, w) for w in (0., m_) for x in u])
    if not far():
        quads([at(-.035, lo+f*.6), at(-.035, hi-f*.6)], CLEAR, None)
        for i in ((k//2-1, k//2+1) if k > 6 else ()): faces(SKYLIGHT, [(*(W_[j][0]-W_[j][1]*.03), z) for z in (lo+f, hi-f) for j in (i, i+1)], [(0, 1, 3, 2)])
    c = lin('596065')
    for a, b in ((lo-.03, lo+f), (hi-f, hi+.03)):            # rails below and above: front, upper and lower side
        rows = [at(-.27, a), at(.045, a), at(.045, b), at(-.27, b)]; [quads(rows[j:j+2], METAL, None, [c]*(2*k)) for j in range(3)]
    tint(1., '596065'); m = METAL; ends = [(W_[0], W_[1]), (W_[-1], W_[-2])]
    for (p, n), (q, _) in ends: d = (q-p).normalized()*.055; box(m, (*(p+d-n*.11), (lo+hi)/2), (.12, .33, hi-lo+.06), math.atan2(n.y, n.x)+math.pi/2)
    total = u[-1]
    for i in range(1, posts+1):
        s = total*i/(posts+1); j = next(j for j in range(k-1) if u[j+1] >= s-1e-6); t = (s-u[j])/(u[j+1]-u[j]); p, n = W_[j][0].lerp(W_[j+1][0], t), W_[j][1].lerp(W_[j+1][1], t).normalized(); box(m, (*(p+n*.0), (lo+hi)/2), (.055 if not far() else .09, .08, hi-lo-2*f+.04), math.atan2(n.y, n.x)+math.pi/2)
    if near(): tint(.5, '7d8488'); [box(PAINT, (*(p+n*.05), z), (.045, .045, .045), math.atan2(n.y, n.x)) for p, n in W_[1:-1] for z in (lo+f/2-.02, hi-f/2+.02)]
def cold3():
    """The cold machine on the tower's north wall and the three pipes that bring its cold to the plates."""
    L = body(8.2, 10.9, 17.02, 17.88, .16, 2.05, .13, (1.25, 1.62), 5, .30); dark(.9); box(METAL, (9., 17.925, AIR), (.52, .13, .40)); tint(.25); [box(BLACK, (9.+.15*i, 17.988, AIR), (.10, .024, .24)) for i in (-1, 0, 1)]
    dark(.45); box(METAL, (10.22, 17.885, .74), (1.08, .03, .68)); m = bare(.85); [box(m, (10.22, 17.91, .44+.10*i), (1.0, .05, .035)) for i in range(7)]; [box(m, (10.22+k*.53, 17.905, .74), (.05, .05, .68)) for k in (-1, 1)]       # where it gives its heat to the air
    for x, z in ((8.6, 5.2), (9.55, 7.2), (10.5, 9.0)):
        run([(x, 17.66, 2.0), (x, 17.66, z), (x, 17.30, z)], .13, STEELP, bend=.20, ends=(True, False)); tongue((x, 17.35, z), N, .13, 8); [clamp((x, 17.33, q), (x, 17.66, q), .13, .06) for q in (3.4, 5.9, 7.9) if q < z-.5]
SOLVENT = ((4.40, 16.15), (5.94, 16.15))
def solvents3():
    """Two vessels of solvent that washes the cold gas: from one down into the tower's plates, back into the other."""
    r = .64
    for i, c in enumerate(SOLVENT):
        top = upright(c, r, 6.3, STEELP, .5, .10, 3, (), None, 7+i, 40, .12)
        with here(*c): wall(r+.03, 2.2, 5.4, OX, 2, 3+i, None, 40); far() or [steel([(q-.03, r), (q-.03, r+.05), (q+.03, r+.05), (q+.03, r)], 40, .85) for q in (2.2, 5.4)]
        near() and manhole((c[0], c[1]-r*.99, 1.6), (0, -1, 0), .20)
    (a, y), (b, _) = SOLVENT; z = 7.25; run([(a, y, top-.05), (a, y, z), (b, y, z), (b, y, top-.05)], .11, STEELP, bend=.22); relief(((a+b)/2, y, z+.08)); run([(a+r-.02, y, .95), (b-r+.02, y, .95)], .11, STEELP, (False, False)); run([(b+r-.02, y, 1.45), (7.32, y, 1.45)], .11, STEELP); run([(b+r-.02, y, 5.75), (7.32, y, 5.75)], .11, STEELP); near() and inline(b+r+.36, y, 1.45, .11); far() or [flange((7.275, y, z), E, .11, .06, .03) for z in (1.45, 5.75)]
def inline(x, y, z, r): quarter((x, y, z), (1, 0, 0), r)
def vapour3():
    """The vapour's own way: edge, inlet body, up behind the tents, a branch to the second ridge pipe."""
    X, zp, y1 = P['X'], P['zp'], P['y1']; h = STEELP; r = .46; q = .40; y = 13.13; port_at('W', 15., SMALL, h, PORT, .60); pipe([(.55, 15., PORT), (1.16, 15., PORT)], SMALL, h, ends=False); tongue((1.13, 15., PORT), -E, SMALL)
    run([(1.95, 15., 3.92), (1.95, 15., 5.0), (1.95, y, 5.0), (X[0], y, 5.0), (X[0], y, zp), (X[0], y1+.36, zp)], r, h, (True, True), .58); zb = 9.5; run([(X[0]+.2, y, zb), (X[1], y, zb), (X[1], y, zp), (X[1], y1+.36, zp)], q, h, (False, True), .54); flange((X[0]+r+.10, y, zb), E, q, .10, .06, 14); far() or (flange((7.5, y, zb), E, q, .10, .06, 14), flange((X[0], y, 7.4), UP, r, .10, .06, 16))
    clamp((X[0], FLOOR3[3]-.05, 5.93), (X[0], y, 5.93), r, .13)
    drops((2.3, 13.95), 11.05, 1.3); tongue((2.3, 13.94, 1.3), -N, .11, 8)
def cooler3():
    x = 9.70; z = 5.0; r = .55; lie(x, 2.6, 10.4, z, r, 'paint', .22); [cradle_up(x, y, z, r, 3.40, .38, .09) for y in (4.0, 8.6)]; run([(x, 9.5, 3.50), (x, 9.5, z-r+.04)], .22, STEELP); run([(x, 10.38, z), (x, 13.78, z)], .27, STEELP); tongue((x, 13.75, z), -N, .27, 12); far() or (flange((x, 12.0, z), N, .27, .09, .055, 12), dial((x, 5.6, z+r)))
def pipes3():
    """Between tank, pump house and drum; the clean condensate goes north, the gas that is left leaves the tower at its foot."""
    h = STEELP; run([(3.48, 5.6, 1.75), (4.63, 5.6, 1.75)], .15, h, (True, False)); far() or plate((4.60, 5.6, 1.75), -E, .62, .66, .05, bare(.8)); tongue((4.55, 5.6, 1.75), -E, .15, 8); run([(7.18, 6.5, 2.35), (8.52, 6.5, 2.35)], .15, h, (False, True)); tongue((7.2, 6.5, 2.35), E, .15, 8)
    run([(5.2, 10.38, LOW), (5.2, 12.95, LOW), (3., 12.95, LOW), (3., 17.32, LOW)], .15, h, (False, False), .32); tongue((5.2, 10.4, LOW), N, .15, 8); port_at('N', 3., .15, h, LOW); quarter((3., 17.0, LOW), N, .15); far() or joints([((3., 13.6, LOW), N), ((4.2, 12.95, LOW), E)], .15, h)
    run([(6., 9.4, 5.75), (6., 9.4, 3.46)], .14, h, (False, False)); through((6., 9.4, (5.69,)), .14); tongue((6., 9.4, 3.5), UP, .14, 8)       # the valley's own condensate
    port_at('E', 15., SMALL, h, PORT, .34); tongue((11.68, 15., PORT), E, SMALL)
def electric3():
    """The cable duct in the slab from the cold machine to a leg and to the pump house, and a few boxes, each at the end of its own conduit."""
    if far(): return
    tint(.62, '7e8386'); [block(a, b, c, d, T, T+.03, PAINT) for a, b, c, d in ((6.75, 8.22, 17.46, 17.74), (6.75, 7.03, 11.2, 17.46), (6.2, 6.75, 11.2, 11.48), (6.75, 7.03, 10.42, 11.2))]
    if near():
        tint(.3); [block(6.75, 7.03, y-.008, y+.008, T+.03, T+.034, PAINT) for y in (11.8+.6*i for i in range(9))]; [junction((x, y-.21, z), (0, -1, 0), i, z-.55) for i, (x, y, z) in enumerate(((.6, 1.4, 2.6), (6., 1.4, 2.35), (11.4, 1.4, 1.9)))]; junction((8.6, 13.75, 2.6), (0, -1, 0), 1, 1.35)
    for o in (-.04, .05): wire([(6.23, 11.42+o, T+.02), (6.23, 11.42+o, 5.2)], .024)
def slab3():
    ground([((9.75, 6.), 3., .30), ((3., 1.8), 2.2, .25), ((2.5, 7.4), 2.6, .22), ((5.9, 7.), 2.4, .22), ((9.5, 15.5), 2.8, .25), ((2., 15.), 1.8, .25)])
    if near(): tint(.35, '4a4f51'); block(7.9, 11.4, .34, .52, T, T+.014, PAINT); tint(.10); [block(7.95+.09*i, 7.995+.09*i, .37, .49, T+.014, T+.017, PAINT) for i in range(38)]


# ------------------------------------------------------------------ pictures and finishes
def col(h): import numpy as np; return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def paint_liquids(path, w=1024, h=256):
    """What one sees through the drum's glass: a little dark vapour, amber liquor with swirls, a soft wavy border, and black tar below. It runs on at both sides."""
    import numpy as np
    y = ((np.arange(h)+.5)/h)[:, None]*np.ones((1, w)); x = np.ones((h, 1))*np.arange(w)[None]/w; mix = lambda a, b, t: a*(1-t[..., None])+b*t[..., None]; bend = .012*np.sin(math.tau*(3*x+.2))+.007*np.sin(math.tau*(7*x+.6)); top, low = .235+bend*.35, .545+bend
    swirl = grain(h, w, 5, 26, 3, 3); fine = grain(h, w, 14, 60, 9, 2); a = np.zeros((h, w, 3))+col('b9771f'); a = mix(a, col('7c4512'), np.clip((y-.25)/.30, 0, 1)**1.4*.75); a = mix(a, col('f0bd5c'), np.clip((swirl-.52)*4.2, 0, 1)*.75*np.clip(1.25-(y-.23)/.32, .2, 1)); a = mix(a, col('ffe3a0'), np.clip((fine-.66)*6, 0, 1)*.45)
    air = np.zeros((h, w, 3))+col('2b2016'); air = mix(air, col('6b4a22'), np.clip((y-.05)/.20, 0, 1)*.55); air = mix(air, col('a97f45'), np.clip((fine-.70)*7, 0, 1)*.5); tar = np.zeros((h, w, 3))+col('24130b'); tar = mix(tar, col('55301a'), np.clip((swirl-.55)*3.5, 0, 1)*.6)
    a = mix(air, a, np.clip((y-top)*h/2.5+.5, 0, 1)); a = mix(a, col('ffdf9a'), np.exp(-((y-top-.008)/.011)**2)*.8); a = mix(a, tar, np.clip((y-low)*h/7+.5, 0, 1)); write_png(path, a)
def paint_frost(path, w=512, h=128):
    """One frosted plate from its lower to its upper side; the picture runs on, so that a flat sheet can show the whole stack."""
    import numpy as np
    t = 1-((np.arange(h)+.5)/h)[:, None]*np.ones((1, w)); keys = ((0., '1f3a49'), (.10, '32586a'), (.28, '6b929f'), (.50, '9bbfc9'), (.68, 'd0e6eb'), (.84, 'a0c0c9'), (.94, '557b88'), (1., '1f3a49')); a = np.stack([np.interp(t, [k for k, _ in keys], [col(c)[i] for _, c in keys]) for i in range(3)], -1); ice = grain(h, w, 6, 40, 5, 3)[..., None]; write_png(path, np.clip(a*(.76+.24*ice), 0, 1))
def finishes_():
    """Clear panes that never flare white, and the two pictures that also give a little light of their own."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, colour, alpha, rough in ((CLEAR, (.16, .22, .24), .05, .60), (SKYLIGHT, (.62, .70, .73), .13, .50)):
        m = drumkit.material(name, colour); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = alpha; b.inputs['Roughness'].default_value = rough; m.surface_render_method = 'BLENDED'
    m = drumkit.material(SATIN, (1, 1, 1)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .60; b.inputs['Metallic'].default_value = .15
    for name, stem, made, light, rough in ((LIQUIDS, 'condenser_liquids', paint_liquids, .50, .85), (FROST, 'condenser_frost', paint_frost, .10, .60)):
        (FOLDER/f'{stem}.png').exists() or made(FOLDER/f'{stem}.png'); m = drumkit.material(name, (1, 1, 1)); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, stem); t.links.new(q.outputs['Color'], b.inputs['Base Color']); t.links.new(q.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = light


def main(grade=2):
    for m in (con, comp): m.plot(vars(m), grade+1, 12., 18.)
    plot(globals(), grade+1, 12., 18.); tones = dict(OX={2: 'b9b6ad', 3: 'b8b5ac'}[grade], DARK_={2: '30393f', 3: '3a3f41'}[grade]); globals().update(tones, GR=grade); vars(comp).update(tones); P.clear(); P.update(SIZES[grade])
    marks = {'Port_gas_in': (0, 15., PORT), 'Port_coolant_in': (7., 0, LOW), 'Port_gas_out': (12., 15., PORT), 'Port_liquor_out': (12., 3., LOW), 'Port_condensate_out': (3., 18., LOW), 'Port_electricity_in': (9., 18., AIR)}
    draws = {2: [slab2, deck2, tent, gables, ridge, inlet2, parting, cooler2, column2, catch2, tank, pumps2, day, drains, coolant, electric2], 3: [slab3, floor3, shell3, fins3, ridge3, fans3, bodies3, tank, parting, cooler3, tower3, cold3, solvents3, vapour3, drains, coolant, pipes3, electric3]}[grade]
    D_ = DRUM[grade]; wheel = blades(P['R']-.05, 8, '93928d', .42, .55, .34) if grade == 2 else blades(P['R']-.05, 7, '90918e', .35, .60, .28)
    moving = [(f'CondenserFan{i+1}', (x, fan_y(), fan_z()), (0, -1, 0), wheel) for i, x in enumerate(P['X'])]+[('CondenserLevel', (D_['x'], (D_['y0']+D_['y1'])/2, D_['z']), None, liquids_)]
    finish('condenser', grade, draws, marks, P['top'], moving, finishes_)
if __name__ == '__main__': main()
