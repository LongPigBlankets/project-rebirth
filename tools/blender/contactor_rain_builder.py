"""The Contactor as a rain tower, grades 1 to 4, on one 12 x 18 m plot: gas climbs a square shaft of glass and a cool liquid rains down through it.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build contactor_rain contactor_rain_g2 contactor_rain_g3 contactor_rain_g4 --out assets/buildings/contactor_rain_plant

After the mockups docs/plans/contactor-rain-g1/g2/g3/g4-mockup.jpg. Places come from docs/plans/contactor_rain_draft.py. The other three builders only name their grade.
Tech Levels 2, 3, 4 and 5; nothing of this is in the game yet.

How it works. Gas comes in at the west edge, the fan house in the south-west sends it through a square duct into the foot of the tower. It climbs against the rain, passes the slatted
head, goes down the square duct on the east side into the drum that catches the last drops, through the filters and out at the east edge. Liquid comes in at the front edge into the
tank; the pump under the cooler sends it through the cooler and up the riser into the open water deck. From there it falls through the shaft into the basin. From G2 the loaded liquid
goes through the plate exchanger into the stripping column, where steam from the north edge boils it clean, and back into the tank. The retort in the north-west makes coal gas.
Machines that did not change come from the first Contactor (contactor_plant_builder.py, `con` here): `borrowed` reads such a drawing and changes places in it, in memory only.

The rain. Behind clear panes stands a lit core of wet packing with a tray on every storey. Two sheets of falling water, one behind the other, hang between the core and the panes: pictures with
holes, whose pattern repeats after exactly the length that ends the node's name (ContactorRainFall155 = 1.55 m). Each sheet is that much longer than the shaft. scripts/contactor_rain_model.gd
lets it sink by that length and start again; the head hides its upper end and the skirt below the panes its lower one. ContactorRainFoam is the splashing on the trays.
In this file: x east, y north, z up, metres from the plot's south-west corner. Sides of a square count 0 south, 1 east, 2 north, 3 west; those of G4's eight-sided tower 0 south, 1 south-east and so on.
"""
import inspect, sys, textwrap
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con
drumkit = liquid.tunnel.drum
FOLDER = g.ROOT/'assets/buildings/contactor_rain_plant'
A, S, D, TANK = con.A, con.S, con.D, con.TANK         # tower, stripping column, drum or guard bed, liquid tank
HF, K = 2.75, .80                                     # half the width of the tower's frame; what G4 cuts off its corners
CURTAIN, FOAM, PACK, POOL, CLEAR = 'Machine_Rain_Curtain', 'Machine_Rain_Foam', 'Machine_Rain_Packing', 'Machine_Rain_Pool', 'Machine_Rain_Pane'
RX, RY, XE = 8.2, 7.7, 4.4                            # the riser, and where it comes down into the main channel
SPEC = {
    1: dict(L=(3.0, 5.05, 7.1, 9.15, 11.2), top=13.5, falls=((2.9, 11.2, 2.10, 0., 110), (2.9, 11.2, 1.80, 0., 80))),
    2: dict(L=(3.1, 6.1, 9.1, 12.1), hg=2.32, head=13.75, panes=3, top=15.1, duct=(.80, 13.05), falls=((3.1, 12.1, 2.16, 0., 155), (3.1, 12.1, 1.84, 0., 110))),
    3: dict(L=(3.2, 6.45, 9.7, 12.95, 16.2), hg=2.40, head=18.2, panes=2, top=19.6, duct=(.95, 17.3), falls=((3.2, 16.2, 2.24, 0., 180), (3.2, 16.2, 1.90, 0., 130))),
    4: dict(L=(3.2, 5.7, 8.2, 10.7, 13.2), L2=(15.4, 17.5, 19.6), hg=2.40, kg=.62, top=22.4, duct=(.90, 20.4), falls=((3.2, 13.2, 2.25, .53, 135), (3.2, 13.2, 1.92, .34, 100), (15.4, 19.6, 1.48, .37, 130), (15.4, 19.6, 1.22, .22, 95)))}
P = {}
# The water keeps its colour in every light (owner, 28 December): (what its picture gives by itself, the share left to sun, moon and lamps).
OWN = {CURTAIN: (.80, .22), FOAM: (.85, .22), POOL: (.62, .38), PACK: (.46, .50)}
_faces = faces
def faces(m, p, f, soft_=False, cols=None, uv=None, *rest):
    if m in OWN: cols = [[x*OWN[m][1] for x in c] for c in cols] if cols else [[OWN[m][1]]*3]*len(p)
    return _faces(m, p, f, soft_, cols, uv, *rest)


# ------------------------------------------------------------------ parts of the first Contactor
def borrowed(f, *changes, cut=(), keep=None, first=''):
    """A drawing of the first Contactor with other places in it. `changes` are (old, new) texts; `cut` takes out what lies between two texts, the second stays; `keep` leaves only that stretch, below `first`."""
    text = textwrap.dedent(inspect.getsource(f)); head = f'def {f.__name__}():\n'
    if keep: i = text.index(keep[0]); j = text.index(keep[1], i) if keep[1] else len(text); text = head+textwrap.indent(first, '    ')+('\n' if first else '')+'    '+text[i:j].lstrip()
    for a, b in cut: i = text.index(a); text = text[:i]+(text[text.index(b, i):] if b else '')
    for a, b in changes: assert a in text, (f.__name__, a); text = text.replace(a, b)
    space = {}; exec(compile(text, f'{f.__name__} of the first Contactor', 'exec'), vars(con), space); return space[f.__name__]


# ------------------------------------------------------------------ outlines of the tower: a square, or one whose corners are cut off
def line(h, k=0., c=A):
    """The outline with half the width `h`, from the south-west round by the east. `k` is what is cut off each corner."""
    x, y = c
    if not k: return [V((x-h, y-h, 0)), V((x+h, y-h, 0)), V((x+h, y+h, 0)), V((x-h, y+h, 0))]
    return [V((*p, 0)) for p in ((x-h+k, y-h), (x+h-k, y-h), (x+h, y-h+k), (x+h, y+h-k), (x+h-k, y+h), (x-h+k, y+h), (x-h, y+h-k), (x-h, y-h+k))]
def cut_(k, d): return max(.06, k-.586*d) if k else 0.       # the cut of an outline that lies `d` further in
FLAT = '929596'                                       # flat brushed steel: painted, for the shared metal mirrors the blue sky and goes dark
def coat_of(hue, v=1.): return COAT, lin(FLAT if hue == STEELP else hue, v)
def flat_steel(q, along=0.):
    """What a flat side of brushed steel throws back: middling grey in the south, darker in the east, light on top, with a slow change from end to end."""
    n = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); a = math.atan2(n.y, n.x); up = abs(n.z); side = .80+.17*math.cos(a+math.radians(118))+.10*math.cos(2*a+.6); level = 1.02 if n.z > 0 else .30
    return [(side*(1-up)+level*up)*(1+.20*math.sin(.9*(p.x+p.y)+.75*p.z+along)) for p in q]
BANDS = ((0., 1.02), (.18, .88), (.30, .96), (.36, 1.48), (.43, 1.12), (.54, .64), (.76, .88))      # a stretch of brushed steel, as shares of its length: one narrow bright band beside a dark one
SHEET = ((0., .74), (.16, .46), (.32, .88), (.40, 1.95), (.49, 1.40), (.62, .52), (.82, .66))      # polished duct sheet: harder light and dark than on brushed frames
def steel_face(m, q, base, light=(1., 1., 1., 1.), U=None, along=0., table=BANDS):
    """A flat side of brushed steel. It is cut across its length, so that bands of light and dark can lie on it, slightly aslant; a long one repeats them every three metres."""
    q = [V(p) for p in q]; t = [a*b for a, b in zip(flat_steel(q, along), light)]; U = list(U) if U else None
    if (q[2]-q[1]).length > (q[1]-q[0]).length: q, t, U = q[1:]+q[:1], t[1:]+t[:1], U and U[1:]+U[:1]
    L, wide = (q[1]-q[0]).length, (q[2]-q[1]).length; show = lambda P_, F_, K_, U_: faces(m, P_, F_, False, K_, U_) if U_ else faces(m, P_, F_, False, K_)
    if L < .55 or wide < .07: show(q, [(0, 1, 2, 3)], [[min(1., c*w) for c in base] for w in t], U); return
    n = (q[1]-q[0]).cross(q[2]-q[0]).normalized(); k = max(1, round(L/3.)); mid = (q[0]+q[2])/2; shift = .13*math.sin(2.1*mid.x+3.7*mid.y+1.3*mid.z+5*n.x+2*n.y); keys = table if near() else tuple(table[i] for i in (0, 3, 5)); slant = min(.16*wide, .10*L/k)/L
    band = [(i+a+shift, v) for i in range(-1, k+1) for a, v in keys]
    def at(c):
        c *= k
        for (a, v), (b, w) in zip(band, band[1:]):
            if a <= c <= b: return v+(w-v)*(c-a)/(b-a)
        return 1.
    cuts = [0.]+[c/k for c, _ in band if slant+.015 < c/k < 1-slant-.015]+[1.]; lo = [c if c in (0., 1.) else c-slant for c in cuts]; hi = [c if c in (0., 1.) else c+slant for c in cuts]; mix2 = lambda a, b, c: a+(b-a)*c; w_ = len(cuts)
    P_ = [q[0].lerp(q[1], c) for c in lo]+[q[3].lerp(q[2], c) for c in hi]; K_ = [[min(1., b*mix2(t[0], t[1], a)*at(c)) for b in base] for a, c in zip(lo, cuts)]+[[min(1., b*mix2(t[3], t[2], a)*at(c)) for b in base] for a, c in zip(hi, cuts)]
    U_ = U and [tuple(mix2(U[0][i], U[1][i], c) for i in (0, 1)) for c in lo]+[tuple(mix2(U[3][i], U[2][i], c) for i in (0, 1)) for c in hi]; show(P_, [(i, i+1, w_+i+1, w_+i) for i in range(w_-1)], K_, U_)
def belt(rows, m=None, hue=None, v=1., c=A, only=None, uv=(.25, .25), flat=False):
    """Walls round an outline: `rows` are (half width, cut, height[, brightness]) from the outer foot upwards, then inwards over the top. `flat` lays the picture on level faces. Steel throws back its surroundings."""
    s = hue == STEELP and not m; own, base = coat_of(hue, v) if hue else (COAT, [v]*3); R_ = [line(r[0], r[1], c) for r in rows]; n = len(R_[0])
    for i in range(n):
        if only is not None and i not in only: continue
        j = (i+1) % n; up = 0.
        for a, b, P_, Q_ in zip(rows, rows[1:], R_, R_[1:]):
            q = [P_[i]+UP*a[2], P_[j]+UP*a[2], Q_[j]+UP*b[2], Q_[i]+UP*b[2]]; u = (P_[j]-P_[i]).normalized(); mean = (P_[i]+P_[j])/2; long = math.hypot(b[0]-a[0], b[2]-a[2]); light = [a[3] if len(a) > 3 else 1.]*2+[b[3] if len(b) > 3 else 1.]*2
            t = [1.]*4; U = [(p.x*uv[0], p.y*uv[1]) if flat else ((p-mean).dot(u)*uv[0]+.37*i, z*uv[1]) for p, z in zip(q, (up, up, up+long, up+long))]; up += long
            steel_face(own, q, base, light, U) if s else faces(m or own, q, [(0, 1, 2, 3)], False, [[min(1., x*w*l) for x in base] for w, l in zip(t, light)], U)
def plate(h, k, z, m=None, hue=None, v=1., c=A, up=True, uv=.25):
    """A level face over the whole outline."""
    p = line(h, k, c); own, base = coat_of(hue, v) if hue else (COAT, [v]*3); n = tuple(range(len(p))); faces(m or own, [q+UP*z for q in p], [n if up else n[::-1]], False, [base]*len(p), [(q.x*uv, q.y*uv) for q in p])
def girder(a, b, w, h=None, hue=None, v=1.):
    """A square beam or post. One of steel throws back bands of light, each side its own."""
    a, b = V(a), V(b); h = h or w; own, base = coat_of(hue or WHITE, v); x, y, z = g.frame(a, b); p = [e+x*i*w/2+z*j*h/2 for e in (a, b) for i, j in SQUARE]; tall = abs((b-a).z) > 1
    if hue == STEELP: [steel_face(own, [p[i] for i in f], base, along=7*a.x+5*a.y) for f in g.CUBE]; return
    for f in g.CUBE: q = [p[i] for i in f]; t = [.94, .94, 1., 1.] if tall else [1.]*4; faces(own, q, [(0, 1, 2, 3)], False, [[min(1., c*s) for c in base] for s in t])
def rail(pts, hue=None, h=1.1, w=None):
    """A railing along points: two bars, posts and a toe board."""
    w = w or (.05 if not far() else .085); P_ = [V(p) for p in pts]; tint(.95, hue or YELLOW)
    for a, b in zip(P_, P_[1:]):
        [bar(COAT, a+UP*z, b+UP*z, w) for z in ((h, h*.52) if not far() else (h,))]; near() and bar(COAT, a+UP*.07, b+UP*.07, .018, .13); k = max(1, round((b-a).length/(1.25 if near() else 2.4))); [bar(COAT, p, p+UP*h, w) for p in (a.lerp(b, i/k) for i in range(k))]
    bar(COAT, P_[-1], P_[-1]+UP*h, w)


# ------------------------------------------------------------------ the rain shaft
def core(L, hg, kg, hc, kc, v=1.):
    """What stands behind the panes: wet packing, and on every storey a tray where the water splashes."""
    for a, b in zip(L, L[1:]):
        t = b-a; belt([(hc, kc, a, .55*v), (hc, kc, a+t*.18, .85*v), (hc, kc, a+t*.62, 1.*v), (hc, kc, b, .50*v)], PACK, None, 1., uv=(1/3., 1/3.3))
    for i, z in enumerate(L):
        h = (hg(z) if callable(hg) else hg)-.02; k = cut_(kg, .02); r = hc-.02; kr = cut_(kc, .02); t = .07
        if i < len(L)-1: belt([(h, k, z+t, 1.*v), (r, kr, z+t, .72*v)], POOL, None, 1., uv=(.55, .55), flat=True)
        if i: belt([(r, kr, z-t, .20*v), (h, k, z-t, .34*v)], PACK, None, 1., uv=(.3, .3), flat=True)
        belt([(h, k, z-t), (h, k, z+t)], None, '6f7f80', .8)
        if near() and i < len(L)-1:       # the slats of the tray, seen through the water
            for s in (0, 1) if not kg else (0, 2): p = line(h-.05, 0.); a, b = (p[0], p[1]) if s == 0 else (p[1], p[2]); u = (b-a).normalized(); w = V((-u.y, u.x, 0)); L_ = (b-a).length; n = round(L_/.30); tint(.75, '8fa8a6'); [bar(COAT, a+u*(cut_(kg, .1)+.1+(L_-2*cut_(kg, .1)-.2)*(j+.5)/n)+w*.02+UP*(z+t+.006), a+u*(cut_(kg, .1)+.1+(L_-2*cut_(kg, .1)-.2)*(j+.5)/n)+w*.26+UP*(z+t+.006), .03, .02) for j in range(n)]
def shaft(L, hg, kg, hf, kf, foot_, skirt, frame_, slim, closed=(), panes=3, w=.26, hc=1.30, kc=0., crosses=False, gussets=False, v=1.):
    """One storey after the other: the frame outside, the glass box in it, the lit core within. `skirt` is where the closed wall below the panes begins, `foot_` where the posts stand."""
    n = 8 if kg else 4; G_, F_ = line(hg, kg), line(hf, kf); z0, z1 = L[0], L[-1]; core(L, hg, kg, hc, kc, v)
    belt([(hg+.02, kg, skirt), (hg+.02, kg, z0)], None, frame_); far() or [belt([(hg+.02, kg, z), (hg+.06, kg, z), (hg+.06, kg, z+.08), (hg+.02, kg, z+.08)], None, FRAME if G < 3 else STEELP, .8) for z in (skirt+.55, z0-.42)]
    for i in range(n):
        j = (i+1) % n; a, b = G_[i], G_[j]; long = (b-a).length; u = (b-a).normalized(); o = V((u.y, -u.x, 0)); k = panes if long > 1.5 else 1; p, q = F_[i], F_[j]
        if i in closed:       # a closed side: ribbed sheet from the skirt to the head
            belt([(hg, kg, z0), (hg, kg, z1)], None, frame_, .92, only=(i,)); far() or [(tint(.80, frame_ if frame_ != STEELP else 'a8a6a2'), bar(COAT, a+u*long*(t+.5)/9+o*.02+UP*z0, a+u*long*(t+.5)/9+o*.02+UP*z1, .10, .05)) for t in range(9)]
        else:
            rows = [(s, (s+e)/2, e) for s, e in zip(L, L[1:])]
            if not far(): [faces(CLEAR, [a+u*long*t/k+UP*lo, a+u*long*(t+1)/k+UP*lo, a+u*long*(t+1)/k+UP*hi, a+u*long*t/k+UP*hi], [(0, 1, 2, 3)], False, [[1.]*3]*4, [(.43*t+.31*i+.17*s+a_, .29*s+b_) for a_, b_ in ((0, 0), (.62, 0), (.62, .55), (0, .55))]) for t in range(k) for s, m, e in rows for lo, hi in ((s, m), (m, e))]
            [girder(a+u*long*t/k+o*.02+UP*z0, a+u*long*t/k+o*.02+UP*z1, .06 if t % k else .085, .06, slim, .9) for t in range(k+1)] if not far() else [girder(a+u*long*t/k+o*.02+UP*z0, a+u*long*t/k+o*.02+UP*z1, .09, .06, slim, .9) for t in range(1, k)]
            far() or [girder(a+o*.02+UP*m, b+o*.02+UP*m, .05, .055, slim, .9) for s, m, e in rows]
        far() or [girder(a+o*.02+UP*z, b+o*.02+UP*z, .07, .13, slim, .9) for z in L]
        # The frame outside.
        girder(p+UP*foot_, p+UP*z1, w, w, frame_, (1., .97, .9, .95)[i % 4]); [girder(p+UP*z, q+UP*z, w*.72, w, frame_, .98) for z in L]
        far() or [girder(a+UP*z, p+UP*z, .07, .09, frame_, .8) for z in L]
        if gussets and not far():
            for z in L:
                for c_, s in ((p, 1), (q, -1)):
                    m = c_+u*s*(w/2+.17)+o*(w*.36+.012)+UP*z; tint(.93, frame_ if frame_ != STEELP else 'b0aca6'); x = u*.19; y_ = UP*.20; g.hexa(COAT, [m+x*e+y_*f+o*d_ for d_ in (-.012, .012) for e, f in SQUARE]); near() and (tint(.55, STEELP), [g.hexa(ZINC, [m+x*.66*e+y_*.66*f+o*.012+u*.022*e2+UP*.022*f2+o*d_ for d_ in (0, .02) for e2, f2 in SQUARE]) for e, f in SQUARE])
        if crosses and long > 1.5 or crosses and kf and i % 2 == 0:
            for lo, hi in zip(L[::2], L[2::2]): s = .10*(hi-lo)/(q-p).length; girder(p+u*.10+UP*(lo+s), q-u*.10+UP*(hi-s), .13, .17, frame_, .97); girder(p+u*.10+UP*(hi-s), q-u*.10+UP*(lo+s), .12, .17, frame_, .93)
def basin(hue, rim, k=0.):
    """The open basin the shaft dips into: that closes it against the gas."""
    h = HF+.22; k = k and k+.13; belt([(h, k, T), (h, k, 1.42)], None, hue); belt([(h-.02, k, 1.42), (h+.05, k, 1.42), (h+.05, k, 1.54), (h-.21, cut_(k, .26), 1.54), (h-.21, cut_(k, .26), 1.2)], None, rim)
    belt([(h-.19, cut_(k, .26), 1.32, .8), (h-.45, cut_(k, .5), 1.32, 1.), (h-.75, cut_(k, .8), 1.32, .5)], POOL, None, 1., uv=(.6, .6), flat=True); far() or belt([(h, k, T), (h+.07, k, T), (h+.07, k, T+.10), (h, k, T+.10)], None, FRAME if G < 4 else STEELP, .8)
def slats(h, k, z0, z1, n, hue, out=.12, corner=None, v=1.):
    """The slatted band of a head: sloping blades that throw the last drops back."""
    s = (z1-z0)/n; o = cut_(k, -out) if k else 0.; n_ = n if not far() else max(2, n//2); s = (z1-z0)/n_
    for j in range(n_): a = z0+s*j; belt([(h+out, o, a+s*.05, .60), (h+out, o, a+s*.17, .82), (h, k, a+s*.80, .50)], None, hue, v); belt([(h, k, a+s*.80), (h+out, o, a+s*1.05)], None, '4a4f50', .55)
    if corner: [girder(p+UP*z0, p+UP*z1, .28, .28, corner, .95) for p in line(h+out-.12)]
def slab_(h, k, z0, z1, hue, v=1., over=.05):
    """A flat plate through the head, wider than it by `over`."""
    o = cut_(k, -over) if k else 0.; belt([(h-.5, cut_(k, .5), z0), (h+over, o, z0), (h+over, o, z1), (h-.25, cut_(k, .25), z1)], None, hue, v)
def within(poly, lo, hi):
    """The part of a level outline between two values of x."""
    for sign, at in ((1, lo), (-1, hi)):
        out = []
        for a, b in zip(poly, poly[1:]+poly[:1]):
            p, q = sign*(a.x-at), sign*(b.x-at)
            if p >= 0: out.append(a)
            if p*q < 0: out.append(a.lerp(b, p/(p-q)))
        poly = out
    return poly
CH = (-.45, .65)                                      # the main channel, measured from the tower's middle
def deck(h, k, z, hue, bays, deep=.52, wall=True):
    """The open water deck: a main channel fed by the riser, and side troughs from which the water goes down into the shaft."""
    t = .10; wall and belt([(h, k, z), (h, k, z+deep), (h-t, cut_(k, t), z+deep), (h-t, cut_(k, t), z+.05)], None, hue); beam_ = girder if hue != WOOD else lambda a, b, w, h_, _, v: con.beam(a, b, w, h_, v); poly = line(h-t+.01, cut_(k, t-.01)); x, y = A; c = lin
    for lo, hi, w, v in ((x-h, x+CH[0], .24, .80), (x+CH[1], x+h, .24, .80), (x+CH[0], x+CH[1], .37, 1.)):
        p = [q+UP*(z+w) for q in within(poly, lo, hi)]; faces(POOL, p, [tuple(range(len(p)))], False, [[v]*3]*len(p), [(q.x*.52, q.y*.52) for q in p])
    for s in CH: beam_((x+s, y-h+t, z+.28), (x+s, y+h-t, z+.28), .09, .50, hue, .97)
    for j in range(1, bays):
        q = -h+2*h*j/bays; e = h-t-max(0., abs(q)-(h-k)) if k else h-t; [beam_((x+a, y+q, z+.26), (x+b, y+q, z+.26), .07, .38, hue, .95) for a, b in ((-e, CH[0]), (CH[1], e))]
    if near(): [(tint(.35, '5b6c6d'), [box(COAT, (x+s, y-h+t+.12+(2*h-2*t-.24)*(j+.5)/18, z+.47), (.10, .14, .10)) for j in range(18)]) for s in CH]      # notches through which the channel spills
HOLE = (4.55, 5.45)                                   # where the ladder comes up through the walkway on the north side
def gallery(h, z, over, wide=.66, deep=.85, hue=None):
    """The walkway round a square head. The railing stops on both sides of the gas duct; in the north the ladder comes up through a hole, open to the west."""
    x, y = A; b, d = h+wide, h+deep; R_ = ((x-b, x+b, y-b, y-h), (x+h, x+b, y-h, y+h), (x-b, x-h, y-h, y+h), (x-b, HOLE[0], y+h, y+d), (HOLE[1], x+b, y+h, y+d))
    for q in R_: tint(1., '4b5153'); block(*q, z-.07, z, PAINT)
    if near():
        tint(.6, '3a4042')
        for x0, x1, y0, y1 in R_:
            n = round((x1-x0)/.30); [faces(PAINT, [(p, y0+.03, z+.004), (p+.022, y0+.03, z+.004), (p+.022, y1-.03, z+.004), (p, y1-.03, z+.004)], [(0, 1, 2, 3)]) for p in (x0+(x1-x0)*(i+.5)/n for i in range(n))]; m = round((y1-y0)/.30); [faces(PAINT, [(x0+.03, p, z+.004), (x1-.03, p, z+.004), (x1-.03, p+.022, z+.004), (x0+.03, p+.022, z+.004)], [(0, 1, 2, 3)]) for p in (y0+(y1-y0)*(i+.5)/m for i in range(m))]
    e = [(x-b, y-b), (x+b, y-b), (x+b, y+d), (HOLE[1], y+d), (HOLE[1], y+h), (HOLE[0], y+h), (HOLE[0], y+d), (x-b, y+d), (x-b, y-b)]; [bar(frame(.72), (*p, z-.12), (*q, z-.12), .06, .22) for p, q in zip(e, e[1:])]
    if not far(): [bar(frame(.7), (x+i*HF, y+j*HF, z-1.05), (x+i*(b-.05), y+j*((d if j > 0 else b)-.05), z-.20), .10) for i in (-1, 1) for j in (-1, 1)]; [bar(frame(.7), p, q, .08) for p, q in (((x-1.1, y-HF, z-.85), (x-1.1, y-b+.04, z-.2)), ((x+1.1, y-HF, z-.85), (x+1.1, y-b+.04, z-.2)), ((x-HF, y, z-.85), (x-b+.04, y, z-.2)))]
    r = .05; rail([(x+b-r, y+over, z), (x+b-r, y+d-r, z), (HOLE[1]+r, y+d-r, z)], hue); rail([(HOLE[1]+r, y+h+.05, z), (HOLE[1]+r, y+d-r, z), (HOLE[0]-r, y+d-r, z), (x-b+r, y+d-r, z), (x-b+r, y-b+r, z), (x+b-r, y-b+r, z), (x+b-r, y-over, z)], hue)
def trunk(pts, s, hue, joint, every=1.7, seed=1, last=True):
    """A square duct along the axes: panels of polished stainless sheet, a flange between every two, square bends, a bright bead along every edge. `hue` and `joint` are no longer used."""
    pts = [V(p) for p in pts]; e = random.Random(seed); n = len(pts)-1
    def sheet(a, b, v):
        x, y, z = g.frame(a, b); p = [q+x*i*s/2+z*j*s/2 for q in (a, b) for i, j in SQUARE]; [steel_face(STAINLESS, [p[i] for i in f], lin(STEEL, v), along=7*a.x+5*a.y+3*a.z, table=SHEET) for f in g.CUBE]
        if not far(): tint(1.5, STEEL); [bar(STAINLESS, a+(x*i+z*j)*(s/2-.004), b+(x*i+z*j)*(s/2-.004), .034) for i, j in SQUARE]
    def flange(a, b): x, y, z = g.frame(a, b); w = s+.15; p = [q+x*i*w/2+z*j*w/2 for q in (a, b) for i, j in SQUARE]; [steel_face(STAINLESS, [p[i] for i in f], lin(STEEL, .82), along=5*a.x+9*a.z, table=SHEET) for f in g.CUBE]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        u = (q-p).normalized(); a = p+u*(s/2 if i else 0); b = q-u*(s/2 if i < n-1 else 0); k = max(1, round((b-a).length/every))
        if i < n-1: sheet(q-u*s/2, q+u*s/2, 1.)
        for j in range(k): sheet(a.lerp(b, j/k), a.lerp(b, (j+1)/k), e.uniform(.86, 1.14))
        for j in range(k+1):
            if (j == 0 and i == 0) or (j == k and i == n-1 and not last): continue
            c = a.lerp(b, j/k); flange(c-u*.045, c+u*.045)
            if near():
                x, _, z = g.frame(c-u, c+u); tint(.5, STEELP); [bar(ZINC, c+x*o*(s/2+.045)*(1 if f else 0)+z*o*(s/2+.045)*(0 if f else 1)+(z if f else x)*t-u*.07, c+x*o*(s/2+.045)*(1 if f else 0)+z*o*(s/2+.045)*(0 if f else 1)+(z if f else x)*t+u*.07, .04) for f in (0, 1) for o in (-1, 1) for t in (-s*.36, 0, s*.36)]
def curb(s, z, hue):
    """Where the gas duct stands on the drum: a square neck let into the dome, whose crest is at `z`, with a bolted flange."""
    x, y = D; m = RUST if hue is None else STAINLESS; hue = hue and STEEL; e = s/2+.05; tint(.70 if hue is None else .90, hue); block(x-e, x+e, y-e, y+e, z-.32, z+.05, m); e += .055; tint(.58 if hue is None else .70, hue); block(x-e, x+e, y-e, y+e, z+.05, z+.12, m)
    if near(): tint(.5); [box(IRON, (x+i*(e-.03) if j is None else x+j*e*.7, y+j_*(e-.03) if j is not None else y+j_*e*.7, z+.135), (.045, .045, .035)) for i, j, j_ in [(i, None, k) for i in (-1, 1) for k in (-1, 0, 1)]+[(0, k, i) for i in (-1, 1) for k in (-1, 0, 1)]]
def rain(z0, z1, h, k, fall, seed=0, sides=None):
    """One sheet of falling water round the core, as long as its shaft and `fall` metres more. Origin: the tower's middle at the foot of the panes."""
    def draw(): belt([(h, k, 0.), (h, k, z1-z0+fall)], CURTAIN, None, (1., .80)[seed % 2], c=(0, 0), only=sides, uv=(1/(2.9, 2.1)[seed % 2], 1/fall))
    return draw
def foam(parts):
    """The splashing on the trays and where the riser fills the deck. Origin: the tower's middle on the ground."""
    def draw():
        for L, h, k, sides, z_ in parts:
            if z_: tint(1.); c = V((XE-A[0], RY-A[1], z_)); m = 12; [faces(FOAM, [c, c+polar(.60, math.tau*i/m), c+polar(.60, math.tau*(i+1)/m)], [(0, 1, 2)], False, [[1.]*3]*3, [((i+.5)*.05, .12), (i*.05, .80), ((i+1)*.05, .80)]) for i in range(m)]
            for z in L[:-1]: belt([(h, k, z+.05), (h, k, z+.62)], FOAM, None, 1., c=(0, 0), only=sides, uv=(1/2.9, 1/.57)); belt([(h-.02, k, z+.085), (h-.42, cut_(k, .4), z+.085, .8)], FOAM, None, 1., c=(0, 0), only=sides, uv=(1/2.1, 1/.52))
    return draw


# ------------------------------------------------------------------ machines of grades 2 and 3
def tower():
    q = SPEC[G]; L, hg, zh = q['L'], q['hg'], q['head']; f = WHITE if G == 2 else STEELP; slim = FRAME if G == 2 else '8b8984'; h = HF+.28; s, zd = q['duct']
    basin('aaa69c' if G == 2 else STEELP, FRAME if G == 2 else STEELP); shaft(L, hg, 0., HF, 0., 1.2, 1.1, f, slim, (2,), q['panes'], .26 if G == 2 else .30, 1.50, 0., False, G == 2)
    slab_(h, 0., L[-1]-.02, L[-1]+.22, FRAME if G == 2 else STEELP); slats(h, 0., L[-1]+.22, zh, 6 if G == 2 else 7, WHITE, .15, WHITE if G == 2 else STEELP); slab_(h, 0., zh, zh+.14, FRAME if G == 2 else STEELP); deck(h, 0., zh+.14, WHITE if G == 2 else STEELP, 5)
    z = L[-1]+.12; gallery(h, z, s/2+.16); steps(5.0, A[1]+h+.11, T, z+1.1, 'N', .34, True, at=[1.48, *L[:-1]])
    trunk([(A[0]+h-.12, A[1], zd), (D[0], A[1], zd), (*D, P['drum']-(.10 if G == 2 else .12))], s, f, FRAME if G == 2 else STEELP, last=False); curb(s, P['drum'], f); girder((A[0]+h-.02, A[1], zd), (A[0]+h+.20, A[1], zd), s+.34, s+.34, FRAME)
def riser(z, zt, r, hue, y0, zb, start=9.4, y1=5.7):
    """Up beside the tower and down into the main channel; clamps hold it to the frame."""
    run([(start, y0, z), (start, y1, z), (RX, y1, z), (RX, RY, z), (RX, RY, zt), (XE, RY, zt), (XE, RY, zb)], r, hue, bend=.42, ends=(True, False))
def fans():
    """The fan house: louvres in front, the motor on its roof drives the fan through a belt under a yellow guard."""
    x0, x1, y0, y1 = 1.0, 3.85, .9, 3.85; zt = 2.86 if G == 2 else 3.06; hue = WHITE if G == 2 else STEELP; m = COAT if G == 2 else STAINLESS; sk = (1.9, 1.5, .5, .05); c = .10 if G == 2 else .05
    soft(x0-.03, x1+.03, y0-.03, y1+.03, .16, [(T, 0), (.42, 0)], COAT, FRAME, .8, None, .06); soft(x0, x1, y0, y1, .16, [(.42, 0), (zt, 0), (zt+.12, .10)], m, hue if G == 2 else INOX, 1., sk, c)
    louvres(1.36, 3.50, y0, .72, zt-.36, 8, '3a4043' if G == 2 else 'b9b6ae'); z = zt+.52; frame(.7); block(1.30, 2.66, 2.14, 2.66, zt+.10, zt+.20, METAL); con.motor_on((2.48, 2.4, z), (-1, 0, 0), .33, 1.05, TEALP if G == 2 else '7f8a90')
    tint(1., YELLOW); soft(2.92, 3.16, 1.86, 2.94, .10, [(zt+.10, 0), (zt+1.02, 0)], COAT, YELLOW, 1., None, .05); hatch(V((x1, 3.1, 1.5)), V((1, 0, 0)), .46); relief((1.3, 3.4, zt+.12), 0.)
    ref.edge(0., 5., -1, .33, PIPEH); run([(.70, 5., LOW), (1.7, 5., LOW), (1.7, y1-.05, LOW)], .33, bend=.5, ends=(False, True)); joints([((1.30, 5., LOW), (1, 0, 0))], .33)
    z = 2.20; trunk([(3.0, y1-.05, z), (3.0, A[1]-2.40, z)], 1.08, hue, FRAME if G == 2 else STEELP, 1.6, 3); prop(3.0, 5.3, T, z-.60, .16); far() or box(frame(.7), (3.0, 5.3, z-.59), (1.2, .18, .10))
def louvres(x0, x1, y, z0, z1, n, hue):
    """Sloping blades in a frame on a wall that looks south."""
    tint(.5, '22282a'); block(x0, x1, y-.012, y+.01, z0, z1, COAT); tint(.8, FRAME if G < 4 else 'b0aca6'); [bar(COAT, (x0-.03, y-.05, z), (x1+.03, y-.05, z), .11, .06) for z in (z0-.02, z1+.02)]; [bar(COAT, (x, y-.05, z0-.02), (x, y-.05, z1+.02), .06, .11) for x in (x0-.03, x1+.03)]; n = n if not far() else 4; s = (z1-z0)/n
    for i in range(n): z = z0+s*i; tint(1., hue); g.hexa(COAT, [(x, y-a, z+b+c) for c in (0, .022) for x, a, b in ((x0, .13, s*.06), (x1, .13, s*.06), (x1, .015, s*.78), (x0, .015, s*.78))])
def pressed(x0, x1, y0, y1, z0, z1, hues, strap, n=3, seed=1):
    """A square tank bolted together from pressed plates, each a flat pyramid, as old water tanks are."""
    e = random.Random(seed); steel_ = hues == STEELP; d1, d2 = (.045, .10) if isinstance(hues, str) else (.03, .06)
    for s, (o, a) in enumerate((((x0, y0), (x1-x0, 0)), ((x1, y0), (0, y1-y0)), ((x1, y1), (x0-x1, 0)), ((x0, y1), (0, y0-y1)))):
        o, a = V((*o, z0)), V((*a, 0)); u = a.normalized(); out = V((u.y, -u.x, 0)); w, t = a.length/n, (z1-z0)/n
        for i in range(n):
            for j in range(n):
                hue = hues if isinstance(hues, str) else e.choice(hues); m = COAT if isinstance(hues, str) else PAINT; base = lin(FLAT if steel_ else hue, e.uniform(.90, 1.04) if m != PAINT else e.uniform(.75, 1.05)); q = lambda p, r, d: o+u*(w*(i+p))+UP*(t*(j+r))+out*d
                a_, b_ = .05, .17; R0 = [q(a_, a_, 0), q(1-a_, a_, 0), q(1-a_, 1-a_, 0), q(a_, 1-a_, 0)]; R1 = [q(b_, b_, d1), q(1-b_, b_, d1), q(1-b_, 1-b_, d1), q(b_, 1-b_, d1)]; top = q(.5, .5, d2); shift = (e.random(), e.random())
                for f in ([[R0[k], R0[(k+1) % 4], R1[(k+1) % 4], R1[k]] for k in range(4)]+[[R1[k], R1[(k+1) % 4], top] for k in range(4)] if not far() else [R0]):
                    k_ = [w*(1.+1.05*(f[1]-f[0]).cross(f[2]-f[0]).normalized().z) for w in flat_steel(f, i+2.3*j)] if steel_ else [1.]*len(f); faces(m, f, [tuple(range(len(f)))], False, [blend([min(1., c*k) for c in base], STAIN, 0. if m != PAINT else .10+.25*e.random()*(p in R0)) for k, p in zip(k_, f)], [((p-o).dot(u)*.42+shift[0], (p.z-z0)*.42+shift[1]) for p in f])
        tint(.62 if strap == RUST else .8, None if strap == RUST else STEELP if strap == STEELP else FRAME); m = RUST if strap == RUST else ZINC if strap == STEELP else METAL
        [bar(m, o+u*w*i+out*.015, o+u*w*i+out*.015+UP*(z1-z0), .085, .09) for i in range(n+1)]; [bar(m, o+UP*t*j+out*.012, o+a+UP*t*j+out*.012, .085, .085) for j in range(n+1)]
        if near(): tint(.5); [box(IRON, o+u*w*(i+f)+UP*t*j+out*.065, (.045, .045, .045)) for i in range(n) for f in (.25, .5, .75) for j in range(n+1)]
def tank():
    """In at the front edge into the tank; what is ready leaves at the east edge. Beside it a small tank for what is added."""
    x0, x1, y0, y1 = 5.55, 8.45, 1.55, 4.45; z1 = 3.10 if G == 2 else 3.65; q = .17 if G == 2 else .19; pressed(x0, x1, y0, y1, .42, z1, WHITE if G == 2 else STEELP, METAL if G == 2 else STEELP); tint(.72); [block(x0+.05, x1-.05, y-.13, y+.13, T, .42, CON) for y in (1.85, 3., 4.15)]
    tint(1., '4b5153'); block(x0-.04, x1+.04, y0-.04, y1+.04, z1, z1+.07, PAINT); near() and [(tint(.6, '3a4042'), bar(PAINT, (x0+.05+.29*k, y0, z1+.072), (x0+.05+.29*k, y1, z1+.072), .02, .012)) for k in range(10)]; z = z1+.07; rail([(x0+.05, 2.55, z), (x0+.05, y0+.05, z), (x1-.05, y0+.05, z), (x1-.05, y1-.05, z), (x0+.05, y1-.05, z), (x0+.05, 3.25, z)]); steps(x0-.14, 2.90, T, z+1.1, 'W', .12, at=(.7, 1.9, z1-.1))
    tint(.75, STEELP); block(6.7, 7.4, 3.2, 3.9, z, z+.12, ZINC); relief((6.4, 2.3, z), .6); port_at('S', 7., q); run([(7., .6, LOW), (7., y0+.02, LOW)], q, ends=(False, True)); valve((7., .78, LOW), UP, .2, .34)
    c = (4.75, 1.12); r, h = (.58, 2.5) if G == 2 else (.60, 3.15); upright(c, r, h, STEELP, .38, .12, 2, (1.4,), None, 5, None, .08); relief((*c, h+r*.36), 2.4); run([(c[0]+r-.04, c[1], LOW), (7.-q+.03, c[1], LOW)], .085, ends=(True, False)); valve((6.1, c[1], LOW), UP, .09, .22); joints([((7.-q-.36, c[1], LOW), (1, 0, 0))], .085)
COOL = {2: (8.95, 11.65, .62, 4.2, 3.40, 4.35, 1, 2, .74), 3: (8.82, 11.78, .42, 4.3, 3.53, 4.65, 2, 2, .61)}
def fan_ring(x, y, z, r, hue=None):
    """A cooler's fan without its blades: they turn, so they are parts of their own."""
    with here(x, y, z):
        m = COAT if hue else ZINC; tint(.85, hue or STEELP); rev(m, [(0, r+.12), (.07, r+.12), (.12, r+.04), (.40, r+.04), (.40, r-.02), (.05, r-.02)], 32); cover(.05, r, '1c1d1d')
        if near(): tint(.7, STEELP); g.torus(ZINC, (0, 0), .42, r*.62, .012, 24, 5); [bar(ZINC, polar(r, a, .42), polar(r, a+math.pi, .42), .022) for a in (0, math.pi/3, 2*math.pi/3)]
def rotor(r, n=6):
    def draw():
        tint(.7, STEELP); rev(ZINC, [(0, r*.22), (.24, r*.22), (.27, r*.14), (.27, 0)], 14)
        for i in range(n): a = math.tau*i/n; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.98, STEELP); g.hexa(ZINC, [u*q+s*w*r+UP*(.12+w*.30*r+d) for d in (0, .025) for q, w in ((r*.18, -.13), (r-.05, -.24), (r-.05, .24), (r*.18, .13))])
    return draw
def fan_places():
    """Where the fans of the cooler stand: (x, y, height of the roof, radius)."""
    if G == 4: return [(8.96+2.58*(i+.5)/2, .51+3.68*(j+.5)/3, 4.18, .50) for i in range(2) for j in range(3)]
    x0, x1, y0, y1, _, z, nx, ny, r = COOL[G]; return [(x0+(x1-x0)*(i+.5)/nx, y0+(y1-y0)*(j+.5)/ny, z, r) for i in range(nx) for j in range(ny)]
def cooler():
    """The pump under the cooler sends the liquid through it and up the riser."""
    x0, x1, y0, y1, zc, z1, *_ = COOL[G]; q = .17 if G == 2 else .19; run([(8.43, 3., LOW), (10.1, 3., LOW)], q, ends=(True, False)); inline_pump((10.4, 3., LOW), (1, 0, 0), .8, TEALP if G == 2 else STEELP); run([(10.7, 3., LOW), (11.4, 3., LOW)], q, ends=(False, False)); port_at('E', 3., q); valve((9.62, 3., LOW), UP, .18, .32)
    k = .8; x = 10.38; feed_pump(x, 1.5, k, TEALP if G == 2 else '5d6d7a', z=LOW-.98*k); frame(.7); block(x-1.43*k, x+1.43*k, 1.5-.42*k, 1.5+.42*k, T, .275, METAL); px = x-.95*k; run([(9.05, 3., LOW), (9.05, 1.5, LOW), (px-.36, 1.5, LOW)], q, bend=.30, ends=(True, False)); run([(px, 1.5, 1.55*k+LOW-.98*k-.03), (px, 1.5, zc-.03)], q, ends=(True, True))
    con.table(9.02, 11.58, (.72, 4.08), zc-.02, .20 if G == 2 else .24); frame(.75); far() or [bar(METAL, (x_, a, zc-1.05), (x_, a+b*.85, zc-.20), .08) for x_ in (11.58, 9.02) for a, b in ((.72, 1), (4.08, -1))]
    con.louvred(x0, x1, y0, y1, zc, z1, []); [fan_ring(*p, FRAME) for p in fan_places()]
    z = zc+.48; zd = SPEC[G]['head']+.14; zt = zd+.94 if G == 2 else zd+.98; riser(z, zt, q, None, y1-.05, zd+.30); prop(9.4, 5.7, T, z-q+.02, .12); prop(RX, 6.9, T, z-q+.02, .12); L = SPEC[G]['L']; joints([((RX, RY, a), UP) for a in (L[1]+.7, L[2]+.7)]+[((6.4, RY, zt), (1, 0, 0))], q); [con.arm((A[0]+HF+.05, RY, a), (RX-.04, RY, a)) for a in L[1:-1]]


# ------------------------------------------------------------------ grade 1: a leaning tower of old timber, glazed with the windows of houses and buses
FADE, RUSTY = con.FADE, con.RUSTY; OCHRE, BLUES, TIN = ('9a7f45', 'a08a52', '8d7444'), ('566f7f', '64808f', '4f6674'), ('74736e', '7c7a74', '696965', '777570')
lean = lambda z: 2.72-(z-1.5)*.042                    # half the width of the tower at a height
def on(j, a, z, o=0.):
    """A point on side `j`, `a` from -1 to 1 along it (seen from outside, left to right) and `o` in front of it."""
    h = lean(z); d = h+o; x, y = A; return V(((x+a*h, y-d, z), (x+d, y+a*h, z), (x-a*h, y+d, z), (x-d, y-a*h, z))[j])
def boarding(j, z0, z1, e, a0=-.96, a1=.96):
    """Boards laid across a side from post to post, one above the other."""
    n = max(1, round((z1-z0)/(.29 if near() else .58 if not far() else 9.)))
    for i in range(n):
        a, b = z0+(z1-z0)*i/n, z0+(z1-z0)*(i+.955)/n; o = e.uniform(-.012, .012); con.wood(e.uniform(.70, 1.12), e); con.board([on(j, s, z, d) for z in (a, b) for s, d in ((a0, o), (a1, o), (a1, o-.05), (a0, o-.05))], on(j, 1, a)-on(j, -1, a))
C_, G_, B_, S_, O_, U_ = 0, 2, 1, 3, 'ochre', 'blue'    # cream, green, blue and grey window frames; ochre and blue corrugated sheet
FIELDS = (((-1, -.36, .22, 1), (C_, G_, B_)), ((-1, -.08, .42, 1), (B_, O_, C_)), ((-1, -.46, .28, 1), (C_, S_, C_)), ((-1, -.24, .34, 1), (S_, G_, O_))), (((-1, -.22, .40, 1), (U_, B_, O_)), ((-1, -.50, .16, 1), (B_, C_, O_)), ((-1, -.14, .46, 1), (S_, C_, G_)), ((-1, -.38, .30, 1), (S_, B_, O_)))
def windows(L, e):
    for j in (0, 1):
        for r, (lo, hi) in enumerate(zip(L, L[1:])):
            cuts, kinds = FIELDS[j][r]; a, b = lo+.12, hi-.12; [con.beam(on(j, s, lo+.05, .02), on(j, s, hi-.05, .02), .11, .13, .82, e) for s in cuts[1:-1]]
            for p, q, kind in zip(cuts, cuts[1:], kinds):
                p, q = p+(.025 if p > -1 else .05), q-(.025 if q < 1 else .05); w = (q-p)*lean((a+b)/2)
                if isinstance(kind, str):
                    tl, tr, bl = on(j, p, b, -.01), on(j, q, b, -.01), on(j, p, a, -.01); sheets(tl, bl-tl, tr-tl, .55, 5*r+j, .10, OCHRE if kind == 'ochre' else BLUES); continue
                hue = FADE[kind]; bars = lambda u, v_, k: (tint(e.uniform(.80, 1.05), hue), bar(PAINT, u, v_, k, k))
                far() or faces(CLEAR, [on(j, s, z, -.02) for s, z in ((p, a), (q, a), (q, b), (p, b))], [(0, 1, 2, 3)], False, [[1.]*3]*4, [(.31*r+.23*j+s, z_) for s, z_ in ((p*.4, 0), (q*.4, 0), (q*.4, .5), (p*.4, .5))])
                [bars(on(j, s, a, .02), on(j, s, b, .02), .085) for s in (p, q)]; [bars(on(j, p, z, .02), on(j, q, z, .02), .085) for z in (a, b)]
                if far(): continue
                nx, nz = max(2, round(w/.42)), max(2, round((b-a)/.48)); [bars(on(j, p+(q-p)*i/nx, a, .015), on(j, p+(q-p)*i/nx, b, .015), .035) for i in range(1, nx)]; [bars(on(j, p, a+(b-a)*i/nz, .015), on(j, q, a+(b-a)*i/nz, .015), .035) for i in range(1, nz)]
def tower1():
    L = SPEC[1]['L']; zt = L[-1]; x, y = A; e = random.Random(5); h = 2.93
    belt([(h, 0, T, .42), (h, 0, T+.35, .62), (h, 0, 1.0, .74), (h, 0, 1.38, .60)], CON, None, 1.); far() or [con.beam(p+UP*T, p+UP*1.40, .16, None, .8, e) for a, b, o in ((line(h)[i], line(h)[(i+1) % 4], V(((0, -1), (1, 0), (0, 1), (-1, 0))[i]+(0,))*.03) for i in (0, 1, 2)) for p in (a.lerp(b, s)+o for s in ((.36, .69) if o.y < 0 else (.24, .69) if o.y else (.34, .68)))]
    tint(.70); belt([(h-.02, 0, 1.38), (h+.05, 0, 1.38), (h+.05, 0, 1.50), (h-.31, 0, 1.50), (h-.31, 0, 1.2)], CON, None, .66); belt([(h-.28, 0, 1.30, .8), (h-.5, 0, 1.30, .9), (h-1.0, 0, 1.30, .3)], POOL, None, 1., uv=(.6, .6), flat=True)
    core(L, lean, 0., 1.50, 0., .92); belt([(1.5, 0, 1.3), (1.5, 0, L[0])], None, '3b3a35', .5); [con.beam((x+i*lean(.3), y+j*lean(.3), T), (x+i*lean(zt), y+j*lean(zt), zt), .27, None, .84, e) for i in (-1, 1) for j in (-1, 1)]
    for j in range(4):
        [con.beam(on(j, -1, z, .05), on(j, 1, z, .05), .20, .24, e.uniform(.76, .95), e) for z in ((1.66,)+L if not far() else L)]; boarding(j, 1.78, L[0]-.12, e)
        if j > 1:
            [boarding(j, a+.12, b-.12, e) for a, b in zip(L, L[1:])]
            if not far(): [con.beam(on(j, -.95, a+.12, .05), on(j, .95, b-.12, .05), .16, .06, .95, e) for a, b in zip(L[:-1:2], L[1::2])]
    windows(L, e)
    # The platform: joists, a floor, the walkway of planks, the boarded head and its wooden troughs.
    h = 2.85; w, d = .75, .95; zg = zt+.32; [con.beam((x-h-w+.05, y+q, zt+.13), (x+h+w-.05, y+q, zt+.13), .18, .24, .8, e) for q in (-2.35, -1.2, 0, 1.2, 2.35)]; tint(.12); block(x-h+.1, x+h-.1, y-h+.1, y+h-.1, zg-.06, zg-.04, BLACK)
    for q, along, n in (((x-h-w, x+h+w, y-h-w, y-h), 'x', 3), ((x+h, x+h+w, y-h, y+h), 'y', 3), ((x-h-w, x-h, y-h, y+h), 'y', 3), ((x-h-w, HOLE[0], y+h, y+h+d), 'x', 4), ((HOLE[1], x+h+w, y+h, y+h+d), 'x', 4)):
        n = n if not far() else 1; x0, x1, y0, y1 = q; [con.plank(*((x0, x1, y0+(y1-y0)*i/n, y0+(y1-y0)*(i+.95)/n) if along == 'x' else (x0+(x1-x0)*i/n, x0+(x1-x0)*(i+.95)/n, y0, y1)), zg-.07, zg+e.uniform(-.006, .006), along, e.uniform(.72, 1.12), e) for i in range(n)]
    n = 5 if not far() else 2
    for j in range(4):       # the head's boards; its upper edge is the rim of the troughs
        c = line(h); a, b = c[j], c[(j+1) % 4]; u = (b-a).normalized(); o = V((u.y, -u.x, 0))
        for i in range(n): z0, z1 = zg+.03+1.33*i/n, zg+.03+1.33*(i+.93)/n; q = e.uniform(-.012, .012); con.wood(e.uniform(.72, 1.05), e); con.board([p+o*(q+s)+UP*z for z in (z0, z1) for p, s in ((a, 0), (b, 0), (b-u*.07, -.07), (a+u*.07, -.07))], u)
        far() or [con.beam(p+o*.03+UP*zg, p+o*.03+UP*(zg+1.36), .12, .10, .85, e) for p in (a.lerp(b, t) for t in (.02, .34, .66, .98))]
    belt([(h-.075, 0, zg+1.36), (h-.075, 0, zg)], WOOD, None, .42); deck(h, 0., zg+.86, WOOD, 5, wall=False)
    q, r = h+w-.06, h+d-.06; post = lambda p, z=zg: con.beam((*p, z-.10), (*p, z+1.12), .085, None, .9, e)
    def fence_(P_):
        for a, b in zip(P_, P_[1:]):
            a, b = V((*a, zg)), V((*b, zg)); k = max(1, round((b-a).length/1.45)); [post(a.lerp(b, i/k).xy) for i in range(k+1)] if not far() else post(a.xy); [con.beam(a+UP*z, b+UP*z, .055, .095, .95, e) for z in ((1.08, .56) if not far() else (1.08,))]
    fence_([(x+q, y+.52), (x+q, y+r), (HOLE[1]+.05, y+r)]); fence_([(HOLE[1]+.05, y+h+.1), (HOLE[1]+.05, y+r), (HOLE[0]-.05, y+r), (x-q, y+r), (x-q, y-q), (x+q, y-q), (x+q, y-.52)])
    far() or [con.beam((x+i*(h+w-.12), y+j*(h+w-.12), zg-.12), (x+i*lean(9.9), y+j*lean(9.9), 9.9), .13, None, .85, e) for i in (-1, 1) for j in (-1, 1)]; con.wood_ladder(5.0, y+h+.16, T, zg+1.1, 'N', ((2.0, .40), (5.05, .55), (7.1, .62), (9.15, .70), (zt+.1, .30)))
def tin(pts, s, hues, seed=1):
    """A square duct of old tin: sheets of slightly different age, folded seams, rusty flanges where the lengths meet, a little rust below them."""
    pts = [V(p) for p in pts]; n = len(pts)-1; e = random.Random(seed)
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        u = (q-p).normalized(); a = p-u*(s/2 if i else 0); b = q+u*(s/2 if i < n-1 else 0); L = (b-a).length; m = max(1, round(L/.95)) if not far() else 1; x, _, z = g.frame(a, b); C4 = [x*i_*s/2+z*j_*s/2 for i_, j_ in SQUARE]
        for j in range(m):
            for f in range(4):
                c, d = a+u*L*j/m, a+u*L*(j+1)/m; w = [c+C4[f], c+C4[(f+1) % 4], d+C4[(f+1) % 4], d+C4[f]]; w = w if (w[1]-w[0]).cross(w[2]-w[0]).dot(C4[f]+C4[(f+1) % 4]) > 0 else w[::-1]; base = lin(e.choice(hues), e.uniform(.80, 1.05)); o = (e.random(), e.random()); r = lambda k: ((k-a).dot(u)*.42+o[0], (k-a).dot((C4[(f+1) % 4]-C4[f]).normalized())*.42+o[1]); faces(PAINT, w, [(0, 1, 2, 3)], False, [blend(base, STAIN, e.uniform(.04, .30)) for _ in w], [r(k) for k in w])
            far() or (tint(.62, hues[0]), [bar(PAINT, a+u*L*(j+1)/m+C4[f], a+u*L*(j+1)/m+C4[(f+1) % 4], .035, .035) for f in range(4)] if j < m-1 else None)
        end = [a+C4[f] for f in range(4)]; tint(.55); far() or [bar(RUST, k, k+u*L, .045) for k in end]
        for c in [a+u*(.25+(L-.5)*f) for f in ((.42,) if i == 0 else (.36, .70))]: tint(.62); w = s/2+.05; [bar(RUST, c+(C4[f]).normalized()*w*1.414, c+(C4[(f+1) % 4]).normalized()*w*1.414, .10, .09) for f in range(4)]
def tank1():
    x0, x1, y0, y1 = 5.55, 8.45, 1.55, 4.45; e = random.Random(4); [con.beam((x0-.05, y, .29), (x1+.05, y, .29), .24, .28, .8, e) for y in (1.8, 3., 4.2)]; pressed(x0, x1, y0, y1, .43, 2.92, (FADE[2], '6b8a78', FADE[0], FADE[2], '5f8572', FADE[0]), RUST, 3, 8)
    n = 10 if not far() else 2; [con.plank(x0-.12+(x1-x0+.24)*i/n, x0-.12+(x1-x0+.24)*(i+.95)/n, y0-.12, y1+.12, 2.93, 2.99+e.uniform(0, .015), 'y', e.uniform(.72, 1.1), e) for i in range(n)]; far() or [con.beam((x0-.05, y, 3.03), (x1+.05, y, 3.03), .12, .06, .85, e) for y in (y0+.35, y1-.35)]


# ------------------------------------------------------------------ grade 4: two towers of glass, one on the other, with their corners cut off
OFF = 'aeaa9f'                                        # the pale beams and slats
def tower4():
    q = SPEC[4]; L, L2 = q['L'], q['L2']; h, k = HF+.30, K+.18; x, y = A; slim = '7f8f8d'; basin(STEELP, STEELP, K); shaft(L, q['hg'], q['kg'], HF, K, 1.2, 1.1, OFF, slim, (), 2, .28, 1.50, .42, True)
    slab_(h, k, L[-1]-.02, L[-1]+.20, OFF, .9); slats(h, k, L[-1]+.20, 14.60, 5, OFF, .16); z = 14.75; belt([(h-.2, cut_(k, .2), 14.60), (h+.12, cut_(k, -.12), 14.60), (h+.12, cut_(k, -.12), z), (1.3, .3, z)], None, STEELP, .95)
    r = line(h+.06, cut_(k, -.06)); r = [p+UP*z for p in r]; w = r[4].y; rail([(HOLE[0], w, z), r[5], r[6], r[7], r[0], r[1], r[2], r[3], r[4], (HOLE[1], w, z)], '9c9a95')
    if near(): tint(.55, STEELP); [bar(ZINC, a+UP*(z+.004), b+UP*(z+.004), .02, .012) for f in (.25, .5, .75) for o in (line(h-1.05*f+.1, cut_(k, 1.05*f-.1)),) for a, b in zip(o, o[1:]+o[:1])]
    hh, k2 = 1.9, .58; shaft(L2, 1.62, .45, hh, k2, z, z+.02, OFF, slim, (), 2, .22, .90, .22, True); h2, q2 = hh+.28, k2+.16; slab_(h2, q2, L2[-1]-.02, L2[-1]+.20, OFF, .9); slats(h2, q2, L2[-1]+.20, 20.95, 5, OFF, .14); slab_(h2, q2, 20.95, 21.09, STEELP); deck(h2, q2, 21.09, OFF, 4)
    steps(5.0, y+h+.205, T, z+1.1, 'N', .365, True, at=[1.48, *L[1:]]); steps(3.65, y+h2+.24, z, 21.75, 'N', .30, False, at=[L2[1], L2[2]+.1, 21.2]); s, zd = q['duct']; trunk([(x+h2-.1, y, zd), (D[0], y, zd), (*D, P['drum']-.12)], s, STEELP, STEELP, last=False); curb(s, P['drum'], STEELP); girder((x+h2-.02, y, zd), (x+h2+.19, y, zd), s+.30, s+.30, FRAME)
    [lamp(p.x, p.y, z, 1.7) for p in (r[0].lerp(r[7], .5),)]; junction((x+1.15, y-HF-.16, 1.9), (0, -1, 0), 0, .4)
def fans4():
    """The closed fan house, the steel tank with its railing, and the riser."""
    x0, x1, y0, y1 = 1.0, 3.9, .9, 3.85; sk = (1.9, 1.5, .5, .05); soft(x0-.02, x1+.02, y0-.02, y1+.02, .42, [(T, 0), (.55, 0)], STAINLESS, INOX, 1., None, .10); soft(x0, x1, y0, y1, .42, [(.55, 0), (2.72, 0), (3.28, .34)], COAT, WHITE, 1., sk, .15); louvres(1.55, 3.35, y0, .82, 2.52, 7, 'b9b6ae'); soft(1.45, 3.45, 1.72, 3.05, .18, [(3.24, 0), (3.60, 0), (3.80, .16)], STAINLESS, INOX, 1.1, None, .10); hatch(V((x1, 2.9, 1.6)), V((1, 0, 0)), .42)
    ref.edge(0., 5., -1, .33, PIPEH); run([(.70, 5., LOW), (1.7, 5., LOW), (1.7, y1-.05, LOW)], .33, bend=.5, ends=(False, True)); trunk([(3.0, y1-.05, 2.18), (3.0, A[1]-2.44, 2.18)], .98, STEELP, STEELP, 1.6, 3); prop(3.0, 5.3, T, 1.66, .16, STEELP)
    x0, x1, y0, y1 = 5.55, 8.45, 1.55, 4.45; z1 = 3.85; pressed(x0, x1, y0, y1, .40, z1, STEELP, STEELP); tint(.72); [block(x0+.05, x1-.05, y-.13, y+.13, T, .40, CON) for y in (1.85, 3., 4.15)]; soft(x0-.04, x1+.04, y0-.04, y1+.04, .08, [(z1, 0), (z1+.10, .04)], COAT, OFF, .95, None, .03); z = z1+.10; rail([(x0+.06, 2.55, z), (x0+.06, y0+.06, z), (x1-.06, y0+.06, z), (x1-.06, y1-.06, z), (x0+.06, y1-.06, z), (x0+.06, 3.25, z)]); steps(x0-.14, 2.90, T, z+1.1, 'W', .12, at=(.7, 1.9, z1-.1))
    with here(7., 2.9): tint(.75, STEELP); rev(ZINC, [(z-.02, .30), (z+.06, .30), (z+.06, .20), (z+.40, .20), (z+.40, .30), (z+.48, .30), (z+.48, 0)], 24)
    relief((7., 2.9, z+.46), .6); port_at('S', 7., .19); run([(7., .6, LOW), (7., y0+.02, LOW)], .19, ends=(False, True)); valve((7., .78, LOW), UP, .18, .32); [junction((7.+s*.55, y0-.05, 1.95), (0, -1, 0), i, .7) for i, s in enumerate((1.,))]
    riser(2.92, 22.15, .19, None, 4.35, 21.5, 9.3, 5.15); L = SPEC[4]['L']; joints([((RX, RY, a), UP) for a in (6.4, 9.6, 12.4, 17.0, 20.2)]+[((6.6, RY, 22.15), (1, 0, 0))], .19); [con.arm((A[0]+HF+.05, RY, a), (RX-.04, RY, a)) for a in (L[1], L[3])]; con.arm((A[0]+1.95, RY, 19.7), (RX-.04, RY, 19.7)); girder((A[0]+HF+.28, RY, 14.0), (A[0]+HF+.52, RY, 14.0), .62, .62, OFF, .95); run([(RX-.05, RY, 14.0), (A[0]+HF+.51, RY, 14.0)], .15, ends=(False, True)); far() or collar((RX, RY, 14.0), UP, .19, STEELP, 1.5, .22); prop(RX, 6.4, T, 2.74, .12, STEELP)
def column4():
    """The stripping column: bright steel with a white jacket."""
    r = 1.32; top = upright(S, r, 15.2, STEELP, .40, .34, 5, (), None, 9); q = lin(WHITE)
    with here(*S): rev(COAT, [(4.6, r), (4.6, r+.05), (9., r+.05), (13.2, r+.05), (13.2, r)], 48, [q]*5); far() or [ribbon(r+.05, z, .05, .05, ZINC if tint(.6, STEELP) is None else METAL, None, 48) for z in (4.6, 8.9, 13.2)]; bright([(top-.05, .34), (top+.10, .34), (top+.16, .28)], None, .9, 24); cover(top+.16, .28, 'a5a39e')
    a = math.radians(-45); con.walk(S, r+.05, 1.94, 12.5, (a,), arms=[math.radians(q) for q in (-110, -20, 30, 80, 130, 180, 230)], shell=r, sides=36); con.rung_way(S, 1.96, a, (12.5,), r, False); hatch(at_c(S, r-.02, math.radians(20), 13.9), polar(1, math.radians(20)), .36)


# ------------------------------------------------------------------ the materials
def write_rgba(path, a):
    """An array of rows x columns x 4 with values from 0 to 1, as a picture with holes."""
    import struct, zlib
    import numpy as np
    a = (np.clip(a, 0, 1)*255+.5).astype(np.uint8); h, w = a.shape[:2]; raw = b''.join(b'\0'+a[i].tobytes() for i in range(h)); part = lambda k, d: struct.pack('>I', len(d))+k+d+struct.pack('>I', zlib.crc32(k+d)); Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))+part(b'IDAT', zlib.compress(raw, 9))+part(b'IEND', b''))
rgb = lambda h: [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
def paint_curtain(path, n=1024):
    """Strands of falling water, thin and frayed at the top, thick at the foot, in loose groups with gaps between them. The picture runs on at all four sides."""
    import numpy as np
    e = np.random.default_rng(11); a = np.zeros((n, n)); groups = [((i+e.uniform(.15, .85))/8, e.uniform(.016, .040)) for i in range(8)]
    for i in range(185):
        big = i < 52; c, s = groups[int(e.integers(len(groups)))]; x0 = ((c+e.normal()*s) if e.random() < .80 else e.random())*n; y0 = int(e.random()*n); L = int(n*(e.uniform(.40, .90) if big else e.uniform(.05, .32))); w = e.uniform(3.4, 7.6) if big else e.uniform(1.5, 3.6); t = np.arange(L)/L
        x = x0+w*1.3*np.sin(t*e.uniform(3, 9)+e.uniform(0, 6))+e.uniform(-10, 10)*t; wide = w*(.28+.72*t**.8)*(1+.30*np.sin(t*e.uniform(12, 34)+e.uniform(0, 6))); k = e.uniform(.50, .95)*np.clip(t/.22, 0, 1)*np.clip((1-t)*L/9, 0, 1)*(.76+.24*np.sin(t*e.uniform(8, 26)+e.uniform(0, 6)))
        R_ = int(w*2.6)+3; dx = np.arange(-R_, R_+1); m = np.round(x).astype(int)[:, None]+dx; d = (m-x[:, None])/wide[:, None]; np.maximum.at(a, (((y0+np.arange(L)) % n)[:, None].repeat(len(dx), 1), m % n), k[:, None]*np.exp(-np.abs(d)**3))
    out = np.ones((n, n, 4)); lo, hi = np.array(rgb('9cbdb8')), np.array(rgb('eaf3f0')); out[..., :3] = lo+(hi-lo)*np.clip(a*1.15, 0, 1)[..., None]; out[..., 3] = np.clip(a*.92, 0, .86); write_rgba(path, out)
def paint_foam(path, w=1024, h=256):
    """White splashing, dense at its foot and torn at its upper edge."""
    import numpy as np
    t = 1-((np.arange(h)+.5)/h)[:, None]; edge = .04+.74*puffs(1, w, 1, 19, 3)*(.35+.65*puffs(1, w, 1, 57, 4)); a = np.clip((edge-t)/.26, 0, 1)*(.42+.58*puffs(h, w, 5, 90, 5)); a = np.maximum(a, .85*np.clip((puffs(h, w, 17, 130, 6)-.84)*9, 0, 1)*np.clip(1.1-1.4*t, 0, 1)); a[t[:, 0] < .02] *= .6
    out = np.ones((h, w, 4)); out[..., :3] = np.array(rgb('dfeeed')); out[..., 3] = np.clip(a*.85, 0, 1); write_rgba(path, out)
def paint_pane(path, n=256):
    """Clear glass: a breath of dark green, and two soft slanting streaks of the sky."""
    import numpy as np
    y, x = np.meshgrid(np.arange(n)/n, np.arange(n)/n, indexing='ij'); q = (x+.55*y+.06*np.sin(math.tau*y)) % 1; hump = lambda at, w: np.exp(-((((q-at+.5) % 1)-.5)/w)**2); s = np.clip(hump(.30, .075)+.6*hump(.47, .030), 0, 1)*(.45+.55*puffs(n, n, 1, 3, 2)); out = np.ones((n, n, 4)); a, b = (np.array(rgb(h)) for h in ('24484a', 'e6f3f4')); k = np.clip(s*1.6, 0, 1)[..., None]
    out[..., :3] = a*(1-k)+b*k; out[..., 3] = .085+.20*s; write_rgba(path, out)
def paint_packing(path, n=1024):
    """Wet packing: upright folds of thin sheet in blocks, teal, with runs of light on them."""
    import numpy as np
    mix = lambda a, b, t: a*(1-t[..., None])+b*np.clip(t, 0, 1)[..., None]; DEEP_, MID, LIGHT = (np.array(rgb(h)) for h in ('1d3b3a', '44706c', '9dbdb6')); y, x = np.meshgrid(np.arange(n)/n, np.arange(n)/n, indexing='ij'); a = np.broadcast_to(MID, (n, n, 3)).copy()
    fold = .5+.5*np.sin(math.tau*(22*x+.35*np.sin(math.tau*4*y)*0+(np.floor(y*4) % 2-.5)*3.2*((y*4) % 1))); a = mix(a, DEEP_, .62*fold*(.6+.4*puffs(n, n, 4, 12, 1))); a = mix(a, DEEP_, .45*puffs(n, n, 3, 9, 2)); run_ = np.clip((puffs(n, n, 3, 74, 3)-.60)*3.2, 0, 1)*np.clip(puffs(n, n, 5, 19, 4)*1.5-.3, 0, 1); a = mix(a, LIGHT, .80*run_)
    q = (y*4) % 1; a = mix(a, DEEP_*.7, .75*np.exp(-((np.minimum(q, 1-q))/.022)**2)); write_png(path, a)
def paint_pool(path, n=512):
    """Moving water seen from above: teal, with short torn ripples that catch the light. It runs on at all four sides."""
    import numpy as np
    e = np.random.default_rng(5); y, x = np.meshgrid(np.arange(n)/n, np.arange(n)/n, indexing='ij')
    def noise(lo, hi, m, slant=1.):
        out = np.zeros((n, n)); k = 0
        while k < m:
            a, b = int(e.integers(-hi, hi+1)), int(e.integers(-hi, hi+1))
            if not lo <= math.hypot(a, b*slant) <= hi: continue
            out += np.sin(math.tau*(a*y+b*x)+e.uniform(0, 6.28)); k += 1
        return out/math.sqrt(m/2)
    f, much, slow = noise(5, 13, 26, 1.7), noise(2, 5, 9), noise(1, 3, 6); line_ = np.exp(-(f/.10)**2)*np.clip(much*.8+.15, 0, 1); ragged = np.exp(-(noise(6, 16, 26, 2.2)/.16)**2)*np.clip(noise(2, 6, 9)*.9-.55, 0, 1); lo, hi, white = (np.array(rgb(h)) for h in ('234a47', '47746f', 'cfe0dc'))
    t = np.clip(.5+.32*slow+.10*f, 0, 1)[..., None]; k = np.clip(.42*line_+.85*ragged, 0, 1)[..., None]; write_png(path, (lo*(1-t)+hi*t)*(1-k)+white*k)
def finishes_():
    """The timber and brick of the kit, and the five materials of the rain; their pictures lie beside the models."""
    FOLDER.mkdir(parents=True, exist_ok=True); con.stuff()
    for name, made, colour, glow_, rough, holes in ((CURTAIN, paint_curtain, None, OWN[CURTAIN][0], .8, True), (FOAM, paint_foam, None, OWN[FOAM][0], .8, True), (PACK, paint_packing, None, OWN[PACK][0], .7, False), (POOL, paint_pool, None, OWN[POOL][0], .62, False), (CLEAR, paint_pane, None, None, .06, True)):
        m = drumkit.material(name, colour or (1, 1, 1), glow_ if isinstance(glow_, tuple) else None); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; m.surface_render_method = 'BLENDED' if holes else 'DITHERED'
        stem = made.__name__.replace('paint_', 'contactor_rain_'); (FOLDER/f'{stem}.png').exists() or made(FOLDER/f'{stem}.png'); q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, stem); t.links.new(q.outputs['Color'], b.inputs['Base Color'])
        if holes: t.links.new(q.outputs['Alpha'], b.inputs['Alpha'])
        if isinstance(glow_, float): t.links.new(q.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow_


# ------------------------------------------------------------------ the four plants
def slab(): ground([(A, 3.6, .35), ((3.4, 14.8), 3., .4), ((10., 2.4), 2.4, .4), ((9.8, 15.6), 2.6, .3), ((2.2, 2.6), 2.2, .3)])
def g2():
    con.P.update(con.P2[G], R=2.72, s_arch={2: 12.35, 3: 15.95}[G]); con.PURPLE = WHITE
    posts = "for q in (6.4, 9.0, 11.6, 13.2): m = frame(.75); [bar(m, (x_, q, T), (x_, q, 2.16), .11) for x_ in (.50, 1.42)]; bar(m, (.42, q, 2.17), (1.50, q, 2.17), .12, .12); far() or [box(m, (x_, q, T+.03), (.28, .28, .06)) for x_ in (.50, 1.42)]"
    coal = borrowed(con.coal, (posts, "for q, X_ in ((6.4, (.40, 1.16)), (9.0, (.40, 1.16)), (13.0, (.50, 1.42))): m = frame(.75); [bar(m, (x_, q, T), (x_, q, 2.16), .11) for x_ in X_]; bar(m, (X_[0]-.08, q, 2.17), (X_[1]+.08, q, 2.17), .12, .12); far() or [box(m, (x_, q, T+.03), (.22, .28, .06)) for x_ in X_]"))
    warmth = borrowed(con.warmth, ('12.2, 14.2', '12.62, 14.36'), ("(7., y0+.02, 2.1), (7., TANK[1]+(1.5 if G == 2 else 1.57), 2.1)", "(7.62, y0+.02, 2.1), (7.62, TANK[1]+1.42, 2.1)"), ('prop(7., y,', 'prop(7.62, y,'), ('valve((7., 7.3, 2.1)', 'valve((7.62, 5.6, 2.1)'), ('((7., 9.0, 2.1)', '((7.62, 10.3, 2.1)'))
    def filters(): con.filters(); P['drum'] = con.P['drum']
    return [slab, filters, tower, fans, tank, cooler, warmth, con.stripping, coal]

def g1():
    if not hasattr(con, 'pale'): con.pale = con.wood; con.wood = lambda v=1., e=None: (con.pale(v*.72, e), TINT.__setitem__(slice(None), [min(1., TINT[0]*1.10), TINT[1], TINT[2]*.88]))      # timber darker and browner than the first Contactor's
    liquid.BRICKHUE = (.44, .70, .86)
    blower = borrowed(con.blower1, ('None, .2, 7)', 'None, 0., 7)'), ("tint(.72, '6a5a4c')", "tint(.62, '57504a')"), ('A[1]-1.75', 'A[1]-2.62'), ('.40, DUCT, bend=.85', '.40, FADE[0], bend=.85'), ('(4.3, 6.1, A[1]-1.98)], .40)', '(4.5, A[1]-2.86)], .40)'))
    pumps = borrowed(con.tank1, ('r = 1.62; Z', 'r = 1.45; Z'), ("port_at('S', c[0], q, h)", "q = .15; h = RUSTY; port_at('S', c[0], q, h)"), ('(5.95, 9.4, LOW), (7., 9.4, LOW), (7., c[1]+r-.05, LOW)', '(7.18, 8.9, LOW), (7.55, 8.9, LOW), (7.55, c[1]+r-.05, LOW)'), ('valve((7., 6.6, LOW)', 'valve((7.55, 6.4, LOW)'), ('block(6.85, 7.15, y-.12', 'block(7.41, 7.69, y-.12'), ("[(9.4, 4.12, z), (9.4, 5.55, z), (X, 5.55, z), (X, 11.2, z), (X, 11.2, 13.30), (4.7, 11.2, 13.30), (4.7, 11.2, 12.33)]", "[(9.4, 4.12, z), (9.4, 5.55, z), (X, 5.55, z), (X, 7.7, z), (X, 7.7, 13.35), (4.4, 7.7, 13.35), (4.4, 7.7, 12.75)]"), ('ends=(True, True), every=3.)', 'ends=(True, False), every=3.)'), ('z, X = zc+.20, 8.42', 'z, X = zc+.20, 8.2'), ('for y in (6.6, 9.2, 11.2)]', 'for y in (6.5,)]'), ("[bar(RUST, (6.7, 11.2, q), (X-.05, 11.2, q), .08) for q in (4.3, 9.1)]", "[bar(RUST, (A[0]+2.55, 7.7, q), (X-.05, 7.7, q), .08) for q in (5.05, 9.15)]"), ("box(RUST, (X, 11.2, q), (.34, .34, .10)) for q in (4.3, 9.1)", "box(RUST, (X, 7.7, q), (.34, .34, .10)) for q in (5.05, 9.15)"), ('far() or bar(RUST, (6.76, 11.2, 3.35), (6.76, 11.2, 4.35), .08)', 'None'), cut=(('    with here(*c): riveted', '    port_at('),))
    drum = borrowed(con.drum1, ('(D[0]-r+.05, D[1], LOW), (7.75, D[1], LOW), (7.75, 8.98, LOW), (7.13, 8.98, LOW)', '(D[0]-r+.05, D[1], LOW), (8.05, D[1], LOW), (8.05, 8.45, LOW), (7.66, 8.45, LOW)'), cut=(('z = 8.35;', 'r = 1.08;'),))
    retort = borrowed(con.retort1, ('for y in (6.4, 9.0, 11.6): [beam((x, y, T), (x, y, 2.24), .13) for x in (.55, 1.45)]; beam((.42, y, 2.18), (1.58, y, 2.18), .13, .14)', 'for y, X_ in ((6.4, (.42, 1.13)), (9.0, (.42, 1.13)), (12.75, (.55, 1.45))): [beam((x, y, T), (x, y, 2.24), .13) for x in X_]; beam((X_[0]-.12, y, 2.18), (X_[1]+.12, y, 2.18), .13, .14)'), ('A[0]-2.0, A[1], LOW', 'A[0]-2.95, A[1], LOW'))
    store = borrowed(con.store1, ('x0, x1, y0, y1 = 7.35, 11.72', 'x0, x1, y0, y1 = 7.62, 11.72'), ('sheets((7.08, 17.84, 4.36)', 'sheets((7.34, 17.84, 4.36)'), ('(4.76, 0, 0)', '(4.50, 0, 0)'))
    def duct1(): tin([(A[0]+2.80, A[1], 12.05), (D[0], A[1], 12.05), (D[0], A[1], 4.98)], .72, TIN, 3); curb(.72, 5.10, None)
    return [con.slab1, tower1, blower, tank1, pumps, duct1, drum, retort, store]
def g4():
    con.PURPLE = WHITE; con.P.update(R=2.72)
    polishing = borrowed(con.polishing, ('x0, x1, y0, y1 = 8.75, 11.8, 6.0, 7.8', "P['drum'] = top; x0, x1, y0, y1 = 8.75, 11.8, 6.0, 7.8"), cut=(("a, z, r = P['arch']", "    x0, x1, y0, y1 = 8.75, 11.8, 6.0, 7.8"),))
    pumps = borrowed(con.front4, ('roof_fans(x0+.21, x1-.21, y0+.21, y1-.21, 4.18, 2, 3, gap=.02); ', ''), ('[(8.5, 3., LOW), (8.86, 3., LOW)], .26', '[(8.43, 3., LOW), (8.86, 3., LOW)], .19'), ('p = (4.85, 1.12)', 'p = (4.75, 1.10)'), ('(2.62, 0)], COAT, WHITE, 1., None, c=.05)', '(2.62, 0)], STAINLESS, INOX, .96, None, c=.05)'), ('[lamp(x, y, T, 1.5) for x, y in ((.28, .30), (8.35, .32))]', 'None'), keep=('    p = (4.85, 1.12)', None), first='c = TANK', cut=(('    z = 2.92; q = .19; zt = 19.40', None),))
    houses = borrowed(con.column4, ('(2, 3, 4), boiler)', '(2, 3, 4), boiler, STAINLESS, INOX)'), ('(A[0]+2.74, A[1], LOW)', '(A[0]+2.97, A[1], LOW)'), ('run([(TANK[0], y0+.05, 2.17), (TANK[0], TANK[1]+1.54, 2.17)], .165); [prop(TANK[0], y, T, 2.02, .11, STEELP) for y in (11.7, 5.6)]; joints([((TANK[0], 6.9, 2.17)', 'run([(7.55, y0+.05, 2.17), (7.55, TANK[1]+1.42, 2.17)], .165); [prop(7.55, y, T, 2.02, .11, STEELP) for y in (11.7, 5.6)]; joints([((7.55, 6.9, 2.17)'), keep=('    x0, x1, y0, y1 = 6.5, 8.35', None), first='q = Q3; h = 16.0')
    west = borrowed(con.west4, ('x0, x1, y0, y1 = .30, 1.38, 6.2, 12.9', 'x0, x1, y0, y1 = .26, 1.18, 6.2, 12.9'), ('soft(.58, 1.1, y', 'soft(.42, 1.0, y'), ('(.84, ', '(.72, '), ('(A[0]-2.74, A[1], LOW)', '(A[0]-2.97, A[1], LOW)'), ('((1.48, A[1], LOW)', '((1.27, A[1], LOW)'))
    def guard(): polishing(); P['drum'] = con.P['drum']
    def rings(): [fan_ring(*p) for p in fan_places()]
    return [con.slab4, guard, tower4, fans4, pumps, rings, column4, houses, west]


def main(grade=1):
    P.clear(); con.P.clear(); con.P.update(con.SIZE_[grade]); plot(globals(), grade, 12., 18.); con.plot(vars(con), grade, 12., 18.); q = SPEC[grade]
    marks = {'Port_gas_in': (0, 5., PORT), 'Port_gas_out': (12., 5., PORT), 'Port_media_in': (7., 0, LOW), 'Port_liquor_out': (12., 3., LOW), 'Port_spent_out': (1., 18., LOW)}
    if grade > 1: marks.update(Port_heat_in=(7., 18., 1.05), Port_carbon_dioxide_out=(5., 18., PORT))
    draws = {1: g1, 2: g2, 3: g2, 4: g4}[grade](); seen = {1: (0, 1), 2: (0, 1, 3), 3: (0, 1, 3), 4: None}[grade]
    moving = [(f'ContactorRain{i}Fall{cm}', (*A, z0), None, rain(z0, z1, h, k, cm/100, i, seen)) for i, (z0, z1, h, k, cm) in enumerate(q['falls'])]+[('ContactorRainFoam', (*A, 0), None, foam([(q['L'], q['falls'][0][2]+.05, q['falls'][0][3], seen, {1: 12.78, 2: 14.29, 3: 18.74, 4: None}[grade])]+([(q['L2'], q['falls'][2][2]+.05, q['falls'][2][3], seen, 21.49)] if grade == 4 else [])))]
    if grade == 1: moving += [('ContactorBlower', (con.BX, 1.71, 1.55), (0, -1, 0), con.pulley(.72, 5, '4d4640', .50)), ('ContactorEngine', (4.35, 1.71, 1.25), (0, -1, 0), con.pulley(.30, 4, '5d5a57', .14))]
    if grade > 1: moving += [(f'ContactorFan{i}', (x, y, z+.06), None, rotor(r)) for i, (x, y, z, r) in enumerate(fan_places())]
    if grade in (2, 3): moving += [('ContactorBlower', (2.48, 2.4, {2: 2.86, 3: 3.06}[grade]+.52), (1, 0, 0), con.coupling_)]
    finish('contactor_rain', grade, draws, marks, q['top'], moving, finishes_)
if __name__ == '__main__': main()
