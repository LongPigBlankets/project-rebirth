"""Roofs, roof windows and small works halls for the newer modules (26 December 2026).

A roof is folded sheets, each a little different in tone, under a ridge cap, with edge trims and a gutter. A roof window is a hole in those sheets
with a raised kerb, glazing bars and clear glass, and the hall below it is hollow, with a floor and a few things on it.
Blender's axes: X east, Y north, Z up, metres.
"""
from advanced_kit import *
T, GRIME = .15, '3d3b36'          # the top of every slab; what gathers on a roof


def slope(p, down, across):
    """The frame of a roof whose high corner is `p`: x across it, y down it, z straight out of it. `down` and `across` are its two edges."""
    d, a = V(down), V(across).normalized(); n = a.cross(d.normalized()); assert n.z > 0; return Matrix.Translation(V(p)) @ turned(a, d.normalized(), n), V(across).length, d.length


def sheets(W, L, hue, holes=(), m=None, width=.93, ribs=3, high=.050, seed=1, v=1.):
    """Folded sheets over x 0..W and y 0..L of a roof's frame, leaving out the `holes` (x0, x1, y0, y1)."""
    m = m or COAT; r = random.Random(seed); n = max(1, round(W/width)); w = W/n; pitch = w/ribs; grime = lin(GRIME)
    if far(): holes = ()
    for i in range(n):
        tone = v*r.uniform(.84, 1.02); hue_ = lin(hue, tone); xs = [(w*i, 0.)]
        for k in range(ribs if near() else 1 if not far() else 0):
            q = pitch if near() else w; x = w*i+q*k; e = 1. if near() else 1.6; xs += [(x+q-.115*e, 0.), (x+q-.085*e, high), (x+q-.030*e, high), (x+q, 0.)]
        if far(): xs.append((w*(i+1), 0.))
        xs = sorted(set(xs+[(q, 0.) for h in holes for q in h[:2] if w*i < q < w*(i+1)])); rise = lambda x: next((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a, b in zip(xs, xs[1:]) if a[0] <= x <= b[0]), 0.)
        lap = L*r.choice((.46, .52, .58)); ys = sorted({0., L*.12, lap-.012, lap, L*.88, L} | {q for h in holes for q in (h[2], h[3], min(L, h[3]+.7))}) if not far() else [0., L]
        soot = [r.uniform(.0, .22) for _ in xs]
        for (xa, za), (xb, zb), sa, sb in zip(xs, xs[1:], soot, soot[1:]):
            for ya, yb in zip(ys, ys[1:]):
                cx, cy = (xa+xb)/2, (ya+yb)/2
                if any(h[0] <= cx <= h[1] and h[2] <= cy <= h[3] for h in holes): continue
                up = .010 if yb <= lap and not far() else 0.; pts, cols = [], []       # the upper sheet lies over the lower one
                for x, z, s_ in ((xa, za, sa), (xb, zb, sb)):
                    for y in (ya, yb):
                        t = .05+.20*(y/L)**2+s_*(y/L); t += .30 if abs(y-lap) < .001 and yb > lap else 0
                        for h in holes:
                            if h[0]-.05 < x < h[1]+.05 and h[3]-.01 <= y < h[3]+.7: t += .30*(1-(y-h[3])/.7)
                        pts.append((x, y, z+up)); cols.append(blend([c*(1.06 if z > 0 else .97) for c in hue_], grime, min(.6, t)))
                faces(m, pts, [(0, 2, 3, 1)], False, cols, [(p[0]*.4, p[1]*.4) for p in pts])


def window(x0, x1, y0, y1, hue=DARK, deep=.42, open_=False, frame=None):
    """A roof window in a roof's frame: kerb, flashing, glazing bars and clear panes; one may stand open."""
    frame = frame or COAT; w, d = x1-x0, y1-y0; cx, cy = (x0+x1)/2, (y0+y1)/2
    if far(): tint(1.); box(GLASS, (cx, cy, .07), (w, d, .14)); return
    tint(.62, STEEL); [box(COAT, c, s) for c, s in (((cx, y1+.11, .062), (w+.30, .20, .014)), ((cx, y0-.11, .062), (w+.30, .20, .014)))]
    for s in (-1, 1):
        tint(.95, hue); box(frame, (cx+s*(w/2+.03), cy, .07), (.075, d+.13, .22)); box(frame, (cx, cy+s*(d/2+.03), .07), (w-.01, .075, .22))
        tint(.92, WHITE); box(COAT, (cx+s*(w/2-.012), cy, -deep/2-.02), (.02, d, deep)); box(COAT, (cx, cy+s*(d/2-.012), -deep/2-.02), (w-.05, .02, deep))     # the light well below
        tint(1.0, STEEL); box(COAT, (cx+s*(w/2+.02), cy, .195), (.075, d+.13, .03)); box(COAT, (cx, cy+s*(d/2+.02), .195), (w-.03, .075, .03))
    long_x = w > d; n = max(1, round(max(w, d)/.78)); cells = [(i/n, (i+1)/n) for i in range(n)]
    for i, (a, b) in enumerate(cells):
        q = (x0+w*a, x0+w*b, y0, y1) if long_x else (x0, x1, y0+d*a, y0+d*b); lift = open_ and i == n//2
        if i: tint(1.0, STEEL); box(COAT, (q[0], cy, .195), (.045, d, .035)) if long_x else box(COAT, (cx, q[2], .195), (w, .045, .035))
        if lift:   # hinged at the top, held by a stay
            h = .26 if not long_x else .30; tint(1.); g.hexa(PANE, [(x, y, z+e) for e in (0, .012) for x, y, z in ((q[0]+.03, q[2]+.03, .21), (q[1]-.03, q[2]+.03, .21), (q[1]-.03, q[3]-.03, .21+h), (q[0]+.03, q[3]-.03, .21+h))])
            tint(1.0, STEEL); [bar(COAT, (x, q[2]+.03, .215), (x, q[3]-.03, .215+h), .035, .03) for x in (q[0]+.03, q[1]-.03)]; bar(COAT, (q[0]+.03, q[3]-.03, .215+h), (q[1]-.03, q[3]-.03, .215+h), .035, .03); bar(COAT, ((q[0]+q[1])/2, q[3]-.03, .2), ((q[0]+q[1])/2, q[3]-.05, .2+h), .02)
        else: tint(1.); box(PANE, ((q[0]+q[1])/2, (q[2]+q[3])/2, .198), (q[1]-q[0]-.02, q[3]-q[2]-.02, .012))


def edges(W, L, hue=DARK, gutter=True, ridge=True, pipe=None):
    """What closes a roof: a cap along the top, a trim down each side and a gutter along the foot."""
    tint(.95, hue)
    if ridge: box(COAT, (W/2, .09, .062), (W+.10, .30, .035)); box(COAT, (W/2, -.045, .0), (W+.10, .035, .17))
    [box(COAT, (x, L/2, .02), (.055, L+.06, .15)) for x in (-.02, W+.02)]
    if gutter and not far(): tint(.80, hue); box(COAT, (W/2, L+.075, -.075), (W+.10, .13, .018)); box(COAT, (W/2, L+.145, -.03), (W+.10, .018, .11)); box(COAT, (W/2, L+.012, -.03), (W+.10, .018, .11)); [box(COAT, (x, L+.08, -.03), (.018, .13, .11)) for x in (-.05, W+.05)]
    elif gutter: tint(.80, hue); box(COAT, (W/2, L+.08, -.03), (W+.10, .14, .11))


def air_unit(x, y, z, w=1.05, d=.80, h=.52, hue=WHITE):
    """A rooftop cooling unit on two rails: a white case with slats round it and a fan in its lid."""
    tint(.75, DARK); [box(COAT, (x+s*w*.32, y, z+.04), (.08, d+.16, .08)) for s in (-1, 1)]; tint(.95, hue); cap_box((x, y, z+.08+h/2), (w, d, h), .05, COAT, hue)
    if far(): return
    tint(.46, hue); [box(COAT, (x, y+s*(d/2+.003), z+.18+.065*i), (w*.80, .012, .022)) for s in (-1, 1) for i in range(int((h-.2)/.065)+1)]; [box(COAT, (x+s*(w/2+.003), y, z+.18+.065*i), (.012, d*.72, .022)) for s in (-1, 1) for i in range(int((h-.2)/.065)+1)]
    with spot((x-w*.12, y, z+.08+h)):
        r = d*.36; tint(.8, DARK); rev(COAT, [(0, r+.04), (.05, r+.03), (.05, r-.01)], 28); tint(.14); rev(BLACK, [(.012, r), (.012, 0)], 28); tint(.75, DARK)
        [g.hexa(COAT, [(q*math.cos(t+e), q*math.sin(t+e), zz) for zz in (.016, .024) for q, e in ((.05, -.3), (r*.92, -.18), (r*.92, .22), (.05, .5))]) for t in (math.tau*i/5 for i in range(5))]; tint(.62, STEEL); near() and [g.torus(COAT, (0, 0), .05, q*r, .009, 26, 4) for q in (.4, .75)]; near() and [bar(COAT, (r*math.cos(t), r*math.sin(t), .05), (-r*math.cos(t), -r*math.sin(t), .05), .014) for t in (0, math.pi/2)]


def panel_walls(q, foot, top, hue, holes, thick=.10):
    """Four walls round the corners `q` (from the south-west, going round), up to `top(x, y)`, with openings {side: [(from, to, z0, z1)]}."""
    names = 'SENW'; mid = sum((V((*p, 0)) for p in q), V((0, 0, 0)))/4
    for i, side in enumerate(names):
        a, b = V((*q[i], 0)), V((*q[(i+1) % 4], 0)); L = (b-a).length; u = (b-a)/L; n = V((-u.y, u.x, 0)); n = n if n.dot(mid-a) > 0 else -n; axis = 0 if side in 'SN' else 1
        cut = [(min(abs(e-a[axis]), abs(f-a[axis])), max(abs(e-a[axis]), abs(f-a[axis])), z0, z1) for e, f, z0, z1 in (holes.get(side, ()) if not far() else ())]; xs = sorted({0., L} | {c for h in cut for c in h[:2]}); lin_ = lambda x, v: lin(hue, v)
        for x0, x1 in zip(xs, xs[1:]):
            own = [h for h in cut if h[0]-.001 <= x0 and x1 <= h[1]+.001]; spans, z = [], foot; roof = top((a+u*x0).x, (a+u*x0).y)
            for h in sorted(own, key=lambda h: h[2]): spans.append((z, h[2])); z = h[3]
            if z < roof-.01: spans.append((z, None))
            for z0, z1 in spans:
                if z1 is not None and z1-z0 < .005: continue
                p = [a+u*x0, a+u*x1, a+u*x1+n*thick, a+u*x0+n*thick]; hi = [z1 if z1 is not None else top(k.x, k.y) for k in p]; pts = [k+UP*z0 for k in p]+[k+UP*h for k, h in zip(p, hi)]; c = lambda z: lin(hue, .78+.18*min(1, max(0, (z-foot)/3.)))
                faces(COAT, pts, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], False, [c(k.z) for k in pts])


def contents(x0, x1, y0, y1, seed=3, clear=()):
    """What one sees through the windows: a pale floor, racks and crates; `clear` are places (x0, x1, y0, y1) kept free."""
    if far(): return
    r = random.Random(seed); tint(.72); box(CON, ((x0+x1)/2, (y0+y1)/2, T+.19), (x1-x0-.22, y1-y0-.22, .03)); k = 0
    n = int((x1-x0-.6)/.95); m = int((y1-y0-.6)/.95)
    for i in range(n):
        for j in range(m):
            x, y = x0+.75+.95*i, y0+.75+.95*j
            if (i in (0, n-1) or j == m-1) and r.random() < .75 and not any(a-.45 < x < b+.45 and c-.45 < y < d+.45 for a, b, c, d in clear):
                h = r.choice((.5, .8, 1.25)); tint(r.uniform(.7, 1.), r.choice((ORANGE, WHITE, STEEL, '7a6a4c', BLUEP))); box(COAT, (x, y, T+.20+h/2), (.72, .66, h))


def hall(x0, x1, y0, y1, low, high, wall='d9d6cd', base='5f7684', rise='X', bays=4, doors=(), windows=(), roof='7f898e', lights=None, trim=DARK, seed=5, clear=(), openings=()):
    """A works hall of fitted panels on a dark base, its single-pitch roof climbing along `rise` (X east, Y north), hollow, with roof windows and a gutter.
    Doors and windows are (side, from, to, z0, z1), sides W, E, S, N. `lights` are the roof windows (x0, x1, y0, y1) in plan; without them there are `bays`."""
    cx, cy, w, d = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0; X = rise == 'X'; z = lambda x, y: low+(high-low)*((x-x0)/w if X else (y-y0)/d); tint(.8); box(CON, (cx, cy, (T+T+.18)/2), (w+.16, d+.16, .18))
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; L = d if X else w; o = .03; hole = {}
    for s, a, b, za, zb in (*windows, *openings): hole.setdefault(s, []).append((a, b, za, zb))
    low_ = {s: [(a, b, max(T+.17, za), min(T+1.07, zb)) for t, a, b, za, zb in openings if t == s and za < T+1.] for s in 'WESN'}
    panel_walls(q, T+.18, lambda x, y: z(x, y)-.02, wall, hole); panel_walls([(x0-.03, y0-.03), (x1+.03, y0-.03), (x1+.03, y1+.03), (x0-.03, y1+.03)], T+.17, lambda x, y: T+1.07, base, low_, .05); contents(x0, x1, y0, y1, seed, clear)
    for x, y in q: tint(.95, trim); bar(COAT, (x, y, T+.18), (x, y, z(x, y)-.02), .15, .15)
    if not far():
        for side in 'WESN':
            l = d if side in 'WE' else w; k = max(2, round(l/1.15)); taken = [(a, b) for s, a, b, _, _ in (*windows, *doors, *openings) if s == side]
            for i in range(1, k):
                p = l*i/k; x, y = {'W': (x0-.010, y0+p), 'E': (x1+.010, y0+p), 'S': (x0+p, y0-.010), 'N': (x0+p, y1+.010)}[side]; c = y if side in 'WE' else x
                h = z(min(max(x, x0), x1), min(max(y, y0), y1))
                if not any(a-.12 < c < b+.12 for a, b in taken): tint(.60, wall); box(COAT, (x, y, (T+1.03+h)/2), (.035, .035, h-T-1.13))
    # The roof, from its high edge down.
    e = .24; g_ = (high-low)/(w if X else d); a = V((x1+e, y0-e, high+g_*e)) if X else V((x1+e, y1+e, high+g_*e)); run = (w if X else d)+2*e; down = V((-run, 0, -g_*run)) if X else V((0, -run, -g_*run)); across = V((0, d+2*e, 0)) if X else V((-w-2*e, 0, 0)); M, W_, L_ = slope(a, down, across); long_ = L_/run
    if lights is None: lights = [((x0+w*.24, x0+w*.72, y0+L*(i+.5)/bays-.42, y0+L*(i+.5)/bays+.42) if X else (x0+L*(i+.5)/bays-.42, x0+L*(i+.5)/bays+.42, y0+d*.24, y0+d*.72)) for i in range(bays)]
    cut = [(c-(y0-e), f-(y0-e), (x1+e-b)*long_, (x1+e-a_)*long_) if X else (x1+e-b, x1+e-a_, (y1+e-f)*long_, (y1+e-c)*long_) for a_, b, c, f in lights]
    with placed(M):
        tint(.55, trim); far() or [box(COAT, (W_/2, L_*k, -.055), (W_-.5, .08, .08)) for k in (.06, .94)]
        with placed(Matrix.Translation(V((0, 0, .02)))): sheets(W_, L_, roof, cut, seed=seed); edges(W_, L_, trim); [window(*c, open_=i == len(cut)-1 and len(cut) > 1) for i, c in enumerate(cut)]
    if not far(): # A pipe from the gutter to the ground, at a corner of the low side.
        p = V((x0-e-.09, y1-.10, 0)) if X else V((x0+.10, y0-e-.09, 0)); s = V((x0-.09, y1-.10, 0)) if X else V((x0+.10, y0-.09, 0)); h = z(x0, y1) if X else z(x0, y0); tint(.80, trim); tube(COAT, [p+UP*(h-g_*e-.08), p+UP*(h-g_*e-.22), s+UP*(h-g_*e-.52), s+UP*(T+.25)], .045, 8, .06)
    for kind, group in (('door', doors), ('window', windows)):
        for side, a, b, za, zb in group:
            m_ = (a+b)/2; c, n = {'W': ((x0-o, m_), 0), 'E': ((x1+o, m_), 0), 'S': ((m_, y0-o), 1), 'N': ((m_, y1+o), 1)}[side]; size = lambda t, grow, zz: ((b-a+grow, t, zz) if n else (t, b-a+grow, zz)); zc = (za+zb)/2
            if kind == 'window':
                tint(.95, trim); at = lambda along: (c[0]+along, c[1]) if n else (c[0], c[1]+along)
                [box(COAT, (*c, zz), size(.13, .16, .08)) for zz in (za-.03, zb+.03)]; [box(COAT, (*at(k*((b-a)/2+.035)), zc), (.08, .13, zb-za) if n else (.13, .08, zb-za)) for k in (-1, 1)]
                if far(): tint(1.); box(GLASS, (*c, zc), size(.10, 0, zb-za)); continue
                k = max(2, round((b-a)/1.0)); [box(COAT, (*at((b-a)*(i/k-.5)), zc), (.05, .10, zb-za) if n else (.10, .05, zb-za)) for i in range(1, k)]; tint(1.); box(PANE, (*c, zc), size(.012, 0, zb-za))
            else:
                tint(.95, trim); box(COAT, (*c, zc+.05), size(.10, .20, zb-za+.10)); tint(1., '4f7f9e'); box(COAT, (*c, zc), size(.14, 0, zb-za)); tint(.72, '4f7f9e'); far() or [box(COAT, (*c, za+.25*i), size(.165, 0, .035)) for i in range(1, int((zb-za)/.25)+1)]


def flat_roof(x0, x1, y0, y1, z, hue, trim=None, panels=False, unit=None, seed=9):
    """The roof of a small cabin: sheets with a slight fall to the back, or fitted panels, inside a raised edge, with a cooling unit."""
    e = .18; w, d = x1-x0+2*e, y1-y0+2*e; cx, cy = (x0+x1)/2, (y0+y1)/2; trim = trim or hue; tint(.9, trim); box(COAT, (cx, cy, z+.05), (w-.04, d-.04, .10))
    if panels:
        r = random.Random(seed); n, m = max(2, round(w/1.15)), max(2, round(d/1.15)); tint(.34, hue); box(COAT, (cx, cy, z+.115), (w-.12, d-.12, .03))
        for i in range(n):
            for j in range(m): tint(r.uniform(.84, .97), hue); box(CERAMIC if far() is False else COAT, (cx-w/2+.09+(w-.18)*(i+.5)/n, cy-d/2+.09+(d-.18)*(j+.5)/m, z+.14), ((w-.18)/n-.025, (d-.18)/m-.025, .03))
    else:
        M, W_, L_ = slope((x0-e+.05, y0-e+.05, z+.19), (0, d-.10, -.08), (w-.10, 0, 0))
        with placed(M): sheets(W_, L_, hue, seed=seed)
    tint(.98, trim); [box(COAT, (cx+s*(w/2-.03), cy, z+.12), (.07, d, .27)) for s in (-1, 1)]; [box(COAT, (cx, cy+s*(d/2-.03), z+.12), (w-.13, .07, .27)) for s in (-1, 1)]
    if unit: air_unit(*unit, z+.17)
