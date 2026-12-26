"""The grade 2 and grade 3 Mixers, each on 16 x 20 m like grade 1 (owner, 26 December 2026). They blend any two or more goods: concrete, acids, fuels, paint, resins.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/mixer_builder.py -- --grade 2 --output assets/buildings/mixer
Add --check to turn every moving part through its path and list what it meets, without writing a file.

Finish after the mockups mixer_g2_tipping_pot-v1.png and mixer_g3_tower-v1.png in .asset-image/concepts/steelworks-g1; shapes after the
drafts in docs/plans/mixer-drafts-2.jpg, which the owner enlarged twice (26 December 2026: larger drums and silos, then this plot).

Grade 2 (Tech Level 3). The pot, its frames and its lift are drawn for a 7 m pot and come out 1.4 times as large, 9.8 m; belts, pipes and houses
keep their own size. A belt brings loose goods from the west edge (0.8 m) to a skip, which a winch hoists behind the pot and tips into a chute
over the rim. Liquids come in at the north edge (0.65 m), pass the dosing house, climb a post and run along a swinging arm into the pot. The pot is open, so that the arms
which stir it can be seen (owner, 26 December 2026). A liquid leaves by the drain under the pot, which stays upright, and by a pump to the east edge
(0.65 m). For something thick the low mouth opens first and the mix runs down a slide into the hopper; only then does a geared wheel lean the pot 30
degrees to clear the cone, or an open pot would spill over its rim. A belt takes the mix east (0.8 m).

Grade 3 (Tech Level 5). A bucket elevator lifts dry goods from the covered pit into two silos; liquids wait in two alloy tanks. All four are weighed out
into a closed drum with a stirrer. Below it a flap feeds the covered belt and a separate pipe feeds the pump. A scrubber washes the fumes. In front stands an open vat with turning arms for paint,
cleaners, feeds and other calm liquids, filled from the two tanks. The pumps stand in the hall on the east side, the pit in a shed (owner's draft,
docs/plans/mixer-g3-halls-draft.jpg).
Blender's axes: X east, Y north, Z up, metres. Lengths count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advanced_kit import *
from arc_furnace_builder import cabin as control_room

T = .15; HALF = (8., 10.); PLOT_AT = Matrix.Translation(V((-8., -10., 0)))
FLAME, SAND, WET, SEA = 'b05c38', 'c2a26c', '6f7273', '4d7490'
PEARL, SATIN = 'ddd9cf', 'a8926a'   # white paint; the smooth coat of alloy drums and tanks
def at(x, y, z=0.): return Matrix.Translation(V((x-HALF[0], y-HALF[1], z)))
def here(x, y, z=0.): return placed(Matrix.Translation(V((x, y, z))))
def lying(p): return placed(Matrix.Translation(V(p)) @ AXIS['X'])          # local Z then runs east
def block(x, y, w, d, z1, z0=T, v=.80): tint(v); box(CON, (x, y, (z0+z1)/2), (w, d, z1-z0))
def plate(m, hue, p, z0, z1, v=1.): tint(v, hue); g.hexa(m, [(x, y, z) for z in (z0, z1) for x, y in p])
def funnel(m, hue, low, z0, high, z1, v=.9):
    """An open square hopper; `low` and `high` are (x0, x1, y0, y1)."""
    q = lambda r, z, e: [V((x, y, z)) for x, y in ((r[0]-e, r[2]-e), (r[1]+e, r[2]-e), (r[1]+e, r[3]+e), (r[0]-e, r[3]+e))]; tint(v, hue)
    a, b = q(low, z0, 0), q(high, z1, 0); faces(m, a+b, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]); tint(v*.72, hue); a, b = q(low, z0, -.02), q(high, z1, -.02); faces(m, a+b, [(4+i, 4+(i+1) % 4, (i+1) % 4, i) for i in range(4)])
    tint(v*.8, hue); c = q(high, z1, .02); [bar(m, c[i], c[(i+1) % 4], .07, .07) for i in range(4)]; c = q(low, z0, .01); far() or [bar(m, c[i], c[(i+1) % 4], .05, .06) for i in range(4)]
def motor(r, L, hue=SEA, m=COAT):
    """A finned electric motor along the local Z axis, from 0 to L."""
    n = 24; tint(.62, hue); rev(m, [(0, r*1.18), (.07, r*1.18), (.07, r)], n); tint(.92, hue); rev(m, [(.07, r), (L-.16, r)], n); k = 22 if near() else 12
    if not far(): tint(.78, hue); [bar(m, (r*1.03*math.cos(t), r*1.03*math.sin(t), .10), (r*1.03*math.cos(t), r*1.03*math.sin(t), L-.20), .022, .07) for t in (math.tau*i/k for i in range(k))]
    tint(.50, hue); rev(m, [(L-.18, r*1.07), (L, r*1.02), (L, r*.80)], n); tint(.2); rev(BLACK, [(L-.05, r*.82), (L-.05, 0)], n); bolts(.08, r*1.09, 8, .045)
def conveyor(a, b, y, w=.62, hue=DARK, feet=(), m=COAT, load=None):
    """A flat belt from `a` to `b`, both (x, height of the belt); it carries `load` when asked."""
    (x0, z0), (x1, z1) = a, b; z = lambda x: z0+(z1-z0)*(x-x0)/(x1-x0); h = w/2+.05
    tint(.34); g.hexa(BLACK, [(x, y+s*w/2, z(x)+d) for d in (-.12, 0) for x, s in ((x0+.02, -1), (x1-.02, -1), (x1-.02, 1), (x0+.02, 1))]); tint(.92, hue)
    for s in (-1, 1): bar(m, (x0, y+s*h, z0-.04), (x1, y+s*h, z1-.04), .05, .22)
    if not far():
        k = max(2, round((x1-x0)/.8)); tint(.6, STEEL)
        for i in range(k+1): x = x0+.10+(x1-x0-.20)*i/k; tube(ALLOY, [(x, y-h-.04, z(x)-.10), (x, y+h+.04, z(x)-.10)], .05, 8)
    for x in feet: tint(.85, hue); [bar(m, (x, y+s*h, T), (x, y+s*h, z(x)-.14), .09) for s in (-1, 1)]; far() or bar(m, (x, y-h, T+.25), (x, y+h, T+.25), .06); tint(.55); [box(IRON, (x, y+s*h, T+.015), (.20, .20, .03)) for s in (-1, 1)]
def spread(x0, x1, y, z0, z1, w, hue, h=.10, seed=3):
    """Loose goods lying on a belt."""
    n = max(2, round((x1-x0)/(.10 if near() else .3 if not far() else 2.))); r = random.Random(seed); c = lin(hue, 1.); pts, cols = [], []
    for i in range(n+1):
        for u, k in ((-1, 0), (-.45, .8), (0, 1), (.45, .8), (1, 0)): e = 0 if far() else r.uniform(-.012, .012); pts.append((x0+(x1-x0)*i/n, y+u*w/2*(1 if far() else r.uniform(.9, 1.)), z0+(z1-z0)*i/n+.004+h*k*(1 if far() else r.uniform(.8, 1.1))+e*k)); v = r.uniform(.84, 1.05); cols.append([q*v for q in c])
    faces(CON, pts, [(5*i+j, 5*i+5+j, 5*i+6+j, 5*i+1+j) for i in range(n) for j in range(4)], True, cols)
def inlet_flange(p, axis, r, hue=None):
    with spot(p, axis): tint(.95, hue or STEEL); pipe_end(r, .40, ALLOY, r*1.55)
def valve(p, axis, r=.15, hue=REDP):
    with spot(p, axis): tint(.72, DARK); rev(COAT, [(-.16, r*1.4), (-.12, r*1.75), (-.08, r*1.4), (.08, r*1.4), (.12, r*1.75), (.16, r*1.4)], 16); tint(.7, STEEL); far() or tube(ALLOY, [(0, 0, 0), (0, r*2.7, 0)], .025, 6)
    with spot(V(p)+(PLACE_OUT(axis)*r*2.7), tuple(PLACE_OUT(axis))): tint(.95, hue); handwheel(r*1.1, 4, COAT, .02)
def PLACE_OUT(axis): return (AXIS[axis] if isinstance(axis, str) else toward(axis)).col[1].to_3d()
def cabinet(x, y, w=.62, d=1.1, h=1.95, hue=DARK):
    """A control cabinet with its doors to the west, on a plinth."""
    block(x, y, w+.10, d+.10, T+.12); tint(.95, hue); box(COAT, (x, y, (T+.12+h)/2), (w, d, h-T-.12)); s = -1
    if far(): return
    tint(.5, hue); box(COAT, (x+s*(w/2+.003), y, (T+.12+h)/2), (.012, .018, h-T-.22)); tint(.5); [box(ALLOY, (x+s*(w/2+.02), y+q, 1.05), (.03, .03, .22)) for q in (-.07, .07)]; tint(1., SAFETY); box(COAT, (x+s*(w/2+.004), y+.28, 1.55), (.01, .16, .16))
    if near(): tint(.35, hue); [box(COAT, (x+s*(w/2+.004), y+q, .42+.06*i), (.012, .30, .025)) for q in (-.27, .27) for i in range(4)]; [tint(1., c) or box(COAT, (x+s*(w/2+.012), y-.28+.12*i, 1.55), (.02, .05, .05)) for i, c in enumerate(('3c8a4a', 'b0392c'))]
def pump(x, y, z, L=1.0, hue=SEA):
    """A pump and its motor in line with a pipe that runs east at height z."""
    block(x, y, L+.15, .74, T+.16); tint(.75, hue); box(COAT, (x, y, (T+.16+z-.18)/2), (L*.8, .42, z-.18-T-.16))
    with lying((x-L/2, y, z)): tint(.90, hue); rev(COAT, [(0, .22), (.05, .27), (.30, .27), (.36, .22)], 22); tint(.75, STEEL); rev(ALLOY, [(-.05, .25), (0, .25), (0, 0)], 20)
    with spot((x-L/2+.18, y+.02, z+.24), 'Z'): tint(.8, hue); rev(COAT, [(0, .13), (.10, .13), (.10, 0)], 14)
    with lying((x-L/2+.36, y, z)): motor(.21, L-.36, hue)

def surface(R_, z, hue, arms, seed=4, light=1.):
    """The mix seen from above: a dished, swirling surface with lighter streaks trailing behind the arms."""
    n = 72 if near() else 36 if not far() else 16; k = 22 if near() else 11 if not far() else 4; r_ = random.Random(seed); c = lin(hue, light); hi = lin('e4e8e0', 1.); pts, cols = [], []
    for j in range(k+1):
        r = R_*(.06+.94*j/k)
        for i in range(n):
            t = math.tau*i/n; ph = t*arms+5.4*r/R_; s = max(0, math.cos(ph))**7*(.25+.75*min(1, r/R_*1.4)); v = (.80+.20*r/R_)*r_.uniform(.97, 1.03)
            pts.append((r*math.cos(t), r*math.sin(t), z-.10*(1-r/R_)**2+.035*s)); cols.append([(a*(1-.6*s)+b*.6*s)*v for a, b in zip(c, hi)])
    faces(COAT, pts, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(k) for i in range(n)], True, cols)
    tint(.6, hue); rev(COAT, [(z-.09, R_*.065), (z-.09, 0)], n)


def arms_(R_, z, n=4, hue=ORANGE):
    """The turning arms, above the mix, each with paddles that reach down into it."""
    tint(.75, STEEL); rev(ALLOY, [(z-.45, .20), (z+.55, .20)], 20); tint(.95, hue); rev(COAT, [(z-.10, .42), (z+.16, .42), (z+.16, 0)], 26)
    for i in range(n):
        with placed(Matrix.Rotation(math.tau*i/n, 4, 'Z')):
            tint(1., hue); bar(COAT, (.30, 0, z+.03), (R_-.22, 0, z+.03), .17, .17); bar(COAT, (.30, 0, z+.42), (R_*.62, 0, z+.10), .09)
            for q in (.34, .60, .86):
                x = R_*q; tint(.85, DARK); bar(COAT, (x, 0, z), (x, 0, z-.55), .09); tint(1., hue)
                g.hexa(COAT, [(x+a*.30, a*.13+b*.025, zz) for zz in (z-.62, z-.20) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

def hall(x0, x1, y0, y1, low, high, wall=PEARL, base='5f7684', rise='X', bays=4, doors=(), windows=(), roof='6f787d'):
    """A works hall of fitted panels on a dark base, its single-pitch roof climbing along `rise`, with skylights, gutters and vents.
    Doors and windows are (side, from, to, z0, z1); sides are W, E, S, N."""
    cx, cy, w, d = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0; z = lambda x, y: low+(high-low)*((x-x0)/w if rise == 'X' else (y-y0)/d); block(cx, cy, w+.16, d+.16, T+.18)
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; tint(.94, wall); g.hexa(COAT, [(x, y, T+.18) for x, y in q]+[(x, y, z(x, y)) for x, y in q]); tint(.95, base); box(COAT, (cx, cy, T+.62), (w+.05, d+.05, .90))
    for x, y in q: tint(.95, DARK); bar(COAT, (x, y, T+.18), (x, y, z(x, y)), .16, .16)
    if not far():
        for side in 'WESN':
            L = d if side in 'WE' else w; k = max(2, round(L/1.15))
            for i in range(1, k): p = L*i/k; x, y = {'W': (x0-.012, y0+p), 'E': (x1+.012, y0+p), 'S': (x0+p, y0-.012), 'N': (x0+p, y1+.012)}[side]; tint(.72, wall); bar(COAT, (x, y, T+1.08), (x, y, z(min(max(x, x0), x1), min(max(y, y0), y1))-.05), .045, .045)
    e = .22; r = [(x0-e, y0-e), (x1+e, y0-e), (x1+e, y1+e), (x0-e, y1+e)]; tint(.95, roof); g.hexa(COAT, [(x, y, z(x, y)+h) for h in (0, .14) for x, y in r])
    if not far():
        L = d if rise == 'X' else w; k = max(3, round(L/.62))
        for i in range(k+1):
            p = -e+(L+2*e)*i/k; a, b = ((x0-e, y0+p), (x1+e, y0+p)) if rise == 'X' else ((x0+p, y0-e), (x0+p, y1+e)); tint(.82, roof); bar(COAT, (*a, z(*a)+.17), (*b, z(*b)+.17), .05, .07)
    L = d if rise == 'X' else w; tint(1.)
    for i in range(bays):                                               # skylights
        p = L*(i+.5)/bays
        for f0, f1 in ((.22, .72),):
            c = [(x0+w*f0, y0+p-.42), (x0+w*f1, y0+p-.42), (x0+w*f1, y0+p+.42), (x0+w*f0, y0+p+.42)] if rise == 'X' else [(x0+p-.42, y0+d*f0), (x0+p+.42, y0+d*f0), (x0+p+.42, y0+d*f1), (x0+p-.42, y0+d*f1)]
            tint(.9, STEEL); g.hexa(ALLOY, [(x, y, z(x, y)+h) for h in (.12, .25) for x, y in c]); m_ = [sum(v[0] for v in c)/4, sum(v[1] for v in c)/4]; tint(1.); g.hexa(GLASS, [(m_[0]+(x-m_[0])*.88, m_[1]+(y-m_[1])*.88, z(m_[0]+(x-m_[0])*.88, m_[1]+(y-m_[1])*.88)+h) for h in (.24, .265) for x, y in c])
    for kind, group in (('door', doors), ('window', windows)):
        for side, a, b, za, zb in group:
            o = .03; m_ = (a+b)/2; c, n = {'W': ((x0-o, m_), 0), 'E': ((x1+o, m_), 0), 'S': ((m_, y0-o), 1), 'N': ((m_, y1+o), 1)}[side]; size = lambda t, grow, zz: ((b-a+grow, t, zz) if n else (t, b-a+grow, zz)); zc = (za+zb)/2
            tint(.95, DARK); box(COAT, (*c, zc), size(.10, .20, zb-za+.20))
            if kind == 'window': tint(1.); box(GLASS, (*c, zc), size(.14, 0, zb-za)); tint(.95, DARK); far() or [box(COAT, ((c[0]+(a+(b-a)*i/k-m_)) if n else c[0], c[1] if n else c[1]+(a+(b-a)*i/k-m_), zc), (.07, .18, zb-za) if n else (.18, .07, zb-za)) for k in (max(2, round((b-a)/1.1)),) for i in range(1, k)]
            else:
                tint(1., SEA); box(COAT, (*c, zc), size(.14, 0, zb-za)); tint(.72, SEA); far() or [box(COAT, (*c, za+.25*i), size(.165, 0, .035)) for i in range(1, int((zb-za)/.25)+1)]
def skid(x, y, L=1.5, hue=SEA, turn=0.):
    """A motor and a fan or compressor on one frame."""
    with placed(Matrix.Translation(V((x, y, 0))) @ Matrix.Rotation(turn, 4, 'Z')):
        block(0, 0, L+.3, 1.0, T+.16); tint(.9, DARK); box(COAT, (0, 0, T+.25), (L, .7, .18))
        with lying((-.05, 0, .86)): motor(.32, L*.5, hue)
        with lying((-L/2, 0, .86)): tint(.95, STEEL); rev(ALLOY, [(0, .20), (0, .52), (.38, .52), (.38, .20)], 30); tint(.6); rev(BLACK, [(-.005, .20), (-.005, 0)], 14)
        tint(.95, STEEL); tube(ALLOY, [(-L/2+.19, 0, 1.3), (-L/2+.19, 0, 1.95)], .15, 14)
def tall_tank(x, y, R_, h, hue=SATIN):
    with here(x, y):
        tint(.8); rev(CON, [(T, R_+.22), (T+.25, R_+.22), (T+.25, 0)], 44); z0 = T+.25; k = 3; c = lin(hue, .97); [shell([(z0+(h-z0)*i/k, R_), (z0+(h-z0)*(i+1)/k, R_)], hue, 48, 1., COAT, .14, .5*i) for i in range(k)]
        rev(COAT, [(h, R_), (h+.35, R_*.55), (h+.45, .2), (h+.45, 0)], 48, [c]*4); [ring(z0+(h-z0)*i/k, R_, .10, .045, COAT, DARK, 48) for i in range(k+1)]; tint(.7, STEEL); rev(ALLOY, [(h+.45, .16), (h+.8, .16), (h+.8, 0)], 16)
        far() or arc_rail(R_-.12, h+.05, 0, math.tau, .85); u = V((-.35, -1, 0)).normalized(); n = V((-u.y, u.x, 0)); ladder(u*(R_+.12)-n*.22, u*(R_+.12)+n*.22, T, h+.9, DARK, COAT, u)
    gauge((x+R_*.5, y-R_*.87-.03, 1.7), '-Y', .13)


# ================================================================== grade 2
class G2:
    K = 1.4; BIG = Matrix.Translation(V((-.4, 2.4, T*(1-1.4)))) @ Matrix.Scale(1.4, 4)   # from the drawing's metres to the plot's
    X, Y, Z, R = 6., 4.4, 6.15, 3.5; LEAN = 30.; LEVEL = .95; SLIDE = ((.25, 3.60), (2.90, 1.95)); top = 17.2; LIFT_Y, LIP, RIM, HOIST = 8.45, 8.72, 1.05, 9.72; WINCH = 11.78
    HINGE = (6., 8.44, 10.50); ARM = (10., 9.0, 8.95); INLET = V((7.2, 5.6)); BELT, DRAIN = 4.6/1.4, 1.
    def pot(s):
        R = s.R; shell([(-1.70, R), (-.02, R)], FLAME, 64, 1., COAT, .34, .4); shell([(-.02, R), (1.50, R)], FLAME, 64, 1.02, COAT, .34); c = lin(FLAME, .95); rev(COAT, [(-3.15, .60), (-2.95, .95), (-1.70, R)], 64, [blend(c, STAIN, .5), blend(c, STAIN, .2), c])
        ring(-1.68, R, .16, .055, COAT, DARK, 64, .95); [ring(z, R, .10, .045, COAT, DARK, 64, .95) for z in (.10, .85)]
        tint(.86, DARK); rev(COAT, [(1.46, R-.02), (1.46, R+.18), (1.72, R+.18), (1.72, R-.02)], 64); tint(.52, DARK); far() or rev(COAT, [(1.585, R+.181), (1.60, R+.184), (1.615, R+.181)], 64); tint(.9, FLAME); rev(COAT, [(1.70, R-.03), (-1.70, R-.03), (-2.95, .90)], 64)   # the inside
        for k in range(44 if near() else 0): t = math.tau*k/44; tint(.55); box(IRON, ((R+.10)*math.cos(t), (R+.10)*math.sin(t), 1.59), (.07, .07, .36), t)
        # Two beams across the rim carry the motor.
        tint(.95, DARK); [ibeam(COAT, (-R-.12, q*.34, 1.98), (R+.12, q*.34, 1.98), .36, .18) for q in (-1, 1)]; tint(.8, DARK); box(COAT, (0, 0, 2.18), (1.2, 1.0, .05)); tint(.95, DARK); rev(COAT, [(2.20, .52), (2.34, .52), (2.34, .40), (2.72, .38), (2.72, 0)], 28)
        with here(0, 0, 2.72): motor(.38, 1.0)
        # Trunnions, stiffened where they join the pot; the east one carries the gear wheel.
        for q in (-1, 1):
            tint(.90, DARK); box(COAT, (q*(R-.02), 0, 0), (.22, 1.70, 1.36)); far() or [box(COAT, (q*(R+.10), y, 0), (.10, .07, 1.30)) for y in (-.72, .72)]
            with lying((0, 0, 0)): a, b = sorted((q*(R+.05), q*4.79)); tint(.80, STEEL); rev(ALLOY, [(a, 0), (a, .30), (b, .30), (b, 0)], 24)
        with lying((4.79, 0, 0)):
            tint(.60, STEEL); rev(ALLOY, [(0, .98), (0, 1.11), (.20, 1.11), (.20, .98), (0, .98)], 44); rev(ALLOY, [(.02, .30), (.02, .42), (.18, .42), (.18, 0)], 24); [tint(.66, DARK) or bar(COAT, (.38*math.cos(t), .38*math.sin(t), .10), (1.0*math.cos(t), 1.0*math.sin(t), .10), .17, .08) for t in (math.tau*i/6 for i in range(6))]
            k = 48 if near() else 0; tint(.55, STEEL); [box(ALLOY, (1.14*math.cos(t), 1.14*math.sin(t), .10), (.09, .075, .19), t) for t in (math.tau*i/k for i in range(k))]
        # The mouth, low in the front wall, and the rails its cover slides on.
        with spot((0, -3.25, -.78), (0, -1, 0)): c = lin(FLAME, .9); rev(COAT, [(0, .80), (.40, .80)], 36, [blend(c, STAIN, .4), c]); tint(.75, DARK); rev(COAT, [(.36, .80), (.36, .92), (.46, .92), (.46, .74)], 36); tint(.10); rev(BLACK, [(.40, .79), (.275, .79), (.275, 0)], 36)
        for z in (.14, -1.70): tint(.85, DARK); bar(COAT, (-.95, -3.79, z), (2.70, -3.79, z), .09, .06); [bar(COAT, (x, -3.79, z), (x, -math.sqrt(R*R-x*x)+.05 if z > -1.6 else -math.sqrt(R*R-x*x)+.12, z), .06, .06) for x in (-.93, .93, 2.62)]
        # Drain: a valve and an elbow that goes back, clear of the hopper.
        tint(.80, REDP); rev(COAT, [(-3.42, .24), (-3.36, .34), (-3.28, .34), (-3.22, .24), (-3.10, .30)], 20); tint(.85, STEEL); tube(ALLOY, [(0, 0, -3.35), (0, .30, -3.55), (0, .80, -3.62), (0, .80, -3.82)], .16, 16, .14); 
        with here(0, .80, -3.87): tint(.70, STEEL); rev(ALLOY, [(0, 0), (0, .26), (.05, .26), (.05, .16)], 20)
    def nozzles(s): return [V((s.INLET.x-s.X+d.x, s.INLET.y-s.Y+d.y)) for d in (s.side()*.17, s.side()*-.17)]
    def side(s): a = s.INLET-V(s.ARM[:2]); a.normalize(); return V((-a.y, a.x))
    def gate(s):
        """The round cover of the mouth; local origin on the mouth's axis."""
        with spot((0, 0, 0), (0, -1, 0)): tint(.86, DARK); rev(COAT, [(0, 0), (0, .87), (.06, .87), (.06, 0)], 36); tint(.70, DARK); far() or rev(COAT, [(.06, .80), (.09, .80), (.09, .70), (.06, .70)], 36); [bar(COAT, (.78*math.cos(t), .78*math.sin(t), .08), (-.78*math.cos(t), -.78*math.sin(t), .08), .10, .05) for t in (0, math.pi/2)]; bolts(.07, .75, 12, .05)
        tint(.7, STEEL); far() or [tube(ALLOY, [(-.22, -.08, z), (-.22, -.17, z), (.22, -.17, z), (.22, -.08, z)], .022, 6, .05) for z in (0,)]
    def stirrer(s):
        """Arms over the mix, and a shaft with a pair of blades low in the pot."""
        arms_(s.R-.12, 1.28); tint(.8, STEEL); rev(ALLOY, [(-2.45, 0), (-2.45, .13), (.9, .13)], 18); tint(.95, ORANGE); [g.hexa(COAT, [(q*x, q*(y+(z+1.3)*.35), z) for z in (-1.45, -1.05) for x, y in ((.1, -.03), (2.5, -.03), (2.5, .03), (.1, .03))]) for q in (-1, 1)]
    def mix(s): surface(s.R-.05, 0., '9aa19c', 4)
    def fall(s):
        """What drops from the mouth, one metre long; the game stretches it down to the slide."""
        n = 9; r = random.Random(2); k = 6 if near() else 3 if not far() else 1; c = lin(WET, 1.); pts, cols = [], []
        for i in range(k+1):
            for j in range(n): a = math.tau*j/n; e = r.uniform(.9, 1.06); pts.append(((.52-.06*i/k)*math.cos(a)*e, .15*math.sin(a)*e, -i/k)); cols.append([q*r.uniform(.9, 1.05) for q in c])
        faces(CON, pts, [(j+i*n, (j+1) % n+i*n, (j+1) % n+(i+1)*n, j+(i+1)*n) for i in range(k) for j in range(n)], True, cols)
    def machine(s):
        X, Y, Z = s.X, s.Y, s.Z
        if True:
            for q in (-1, 1):
                x = X+q*4.35; feet = (Y-2.30, Y+2.10); far() or tint(1.)
                for y in feet: block(x, y, .85, .85, T+.20); tint(.60); box(IRON, (x, y, T+.22), (.62, .62, .04)); tint(.95, DARK); e = -1 if y < Y else 1; a, b = V((x, y, T+.22)), V((x, Y+e*.34, Z-.30)); bar(COAT, a, b, .34, .30); tint(.72, DARK); far() or [bar(COAT, a+V((k*.175, 0, 0)), b+V((k*.175, 0, 0)), .03, .36) for k in (-1, 1)]
                tint(.88, DARK); ibeam(COAT, (x, Y-1.75, 2.1), (x, Y+1.62, 2.1), .26, .18); tint(.95, DARK); box(COAT, (x, Y, Z-.52), (.52, 1.15, .20))
                with lying((x-.21, Y, Z)): tint(.78, DARK); rev(COAT, [(0, .31), (0, .50), (.42, .50), (.42, .31)], 26); bolts(-.01, .42, 8, .06); bolts(.43, .42, 8, .06)
                tint(.70); near() and [box(IRON, (x, Y+k*.48, Z-.40), (.16, .12, .10)) for k in (-1, 1)]
                if q < 0:
                    with lying((x-.50, Y, Z)): tint(.80, DARK); rev(COAT, [(0, 0), (0, .36), (.08, .44), (.29, .44)], 26)
            # The drive: a motor and its pinion under the gear wheel, on a column.
            x = X+4.35; tint(.90, DARK); box(COAT, (x+.10, Y, 3.30), (.36, .42, 2.20)); box(COAT, (x+.18, Y, 4.43), (.80, 1.2, .08)); tint(.86, SEA); box(COAT, (x+.16, Y, 4.78), (.44, .62, .62))
            with lying((x+.36, Y, 4.86)): tint(.62, STEEL); rev(ALLOY, [(0, .06), (.08, .06), (.08, .155), (.28, .155), (.28, 0)], 16)
            with spot((x+.16, Y+.30, 4.74), 'Y'): motor(.20, .62)
            # Hopper under the mouth, with one wall drawn out to reach the belt.
            funnel(ZINC, 'c4c8c8', (X-.34, X+.34, s.BELT-.27, s.BELT+.27), .92, (X-.88, X+.88, 2.66, 4.36), 1.78); tint(.90, DARK); L = [(X+a, y) for a in (-1.02, 1.02) for y in (2.40, 4.50)]; [ibeam(COAT, (x, y, T), (x, y, 1.62), .14, .12) for x, y in L]; [bar(COAT, (X-1.02, y, 1.60), (X+1.02, y, 1.60), .10, .12) for y in (2.40, 4.50)]; [bar(COAT, (X+a, 2.40, 1.60), (X+a, 4.50, 1.60), .10, .12) for a in (-1.02, 1.02)]
            far() or [bar(COAT, (X+a, y, 1.60), (X+a*.84, y+e, 1.66), .06) for a in (-1.02, 1.02) for y, e in ((2.40, .27), (4.50, -.15))]
            # The slide from the mouth to the hopper: clear of the mouth's path when the pot leans.
            (ya, za), (yb, zb) = s.SLIDE; at_ = lambda y: za+(zb-za)*(y-ya)/(yb-ya); w = lambda y: .95-.22*(y-ya)/(yb-ya); tint(.9, 'c4c8c8'); g.hexa(ZINC, [(X+q*w(y), y, at_(y)+h) for h in (-.04, 0) for q, y in ((-1, ya), (1, ya), (1, yb), (-1, yb))]); tint(.78, 'c4c8c8')
            for q in (-1, 1): g.hexa(ZINC, [(X+q*w(y)+e, y, at_(y)+h) for h in (-.04, .13) for e, y in ((-.02, ya), (.02, ya), (.02, yb), (-.02, yb))])
            for q in (-1, 1): block(X+q*.80, .62, .40, .40, T+.12); tint(.95, DARK); bar(COAT, (X+q*.80, .62, T+.12), (X+q*.80, .62, at_(.62)-.12), .12); bar(COAT, (X+q*.80, .40, at_(.40)-.10), (X+q*.80, 2.50, at_(2.50)-.10), .08, .12); far() or bar(COAT, (X+q*.80, .62, 1.0), (X+q*1.02, 2.40, 1.45), .07)
            tint(.95, DARK); bar(COAT, (X-.86, .62, at_(.62)-.17), (X+.86, .62, at_(.62)-.17), .09)
            # Drain, back of the hopper: it receives the elbow of the upright pot.
            y = Y+.80; z0 = Z-3.87; tint(.74, STEEL)
            with here(X, y, z0-.05): rev(ALLOY, [(-.05, .16), (-.05, .26), (.045, .26), (.045, .15)], 20); tint(.12); rev(BLACK, [(.03, .15), (.03, 0)], 14)
            y = s.LIFT_Y; tint(.95, DARK); [ibeam(COAT, (X+q*.76, y, T), (X+q*.76, y, 11.45), .20, .14) for q in (-1, 1)]; tint(.85, DARK); [ibeam(COAT, (X-.76, y, z), (X+.76, y, z), .13, .11) for z in (2.4, 4.8, 7.2, 11.42)]; [block(X+q*.76, y, .55, .55, T+.10) for q in (-1, 1)]; block(X, 9.25, 1.7, 1.2, T+.08)
            for q in (-1, 1): tint(.80, DARK); bar(COAT, (X+q*.90, y+.0, 7.2), (X+q*.90, 9.75, T), .11); block(X+q*.90, 9.75, .34, .34, T+.10)   # stays behind the lift
            tint(.80, DARK); box(COAT, (X, y, 11.52), (1.95, .62, .06)); [box(COAT, (X+q*.62, y, s.WINCH-.06), (.07, .44, .46)) for q in (-1, 1)]
            with lying((X-.58, y, s.WINCH)): tint(.62, STEEL); rev(ALLOY, [(0, .26), (.05, .26), (.05, .19), (1.11, .19), (1.11, .26), (1.16, .26)], 20); far() or [rev(ALLOY, [(.12+.09*i, .19), (.165+.09*i, .215), (.21+.09*i, .19)], 16) for i in range(10)]
            with lying((X+.66, y, s.WINCH)): motor(.20, .62)
            # Liquids: two pipes with valves climb the post to the swivel of the arm.
            ax, ay, az = s.ARM; block(ax, ay, .60, .60, T+.10); tint(.95, DARK); tube(COAT, [(ax, ay, T), (ax, ay, az-.28)], .11, 14); y = ay+.32
            tint(.72, DARK); far() or [box(COAT, (ax, y-.08, z), (.72, .10, .07)) for z in (2.6, 4.6, 6.6)]; rev_at(ax, ay, [(az-.30, .20), (az-.30, .27), (az-.18, .27), (az-.18, .20)])
    def yard(s):
        """Belts, pipes and houses, at their own size in metres of the plot."""
        X = 8.; cy = 9.68; M = s.BIG @ V((s.X, s.Y+.80, s.Z-3.92)); tint(.92, STEEL)
        tube(ALLOY, [(X, cy, M.z+.05), (X, cy, .65), (9.4, 10.3, .65), (12.3, 10.3, .65), (12.3, 8.2, .33), (12.3, 5.6, .33), (12.3, 4.9, .65), (12.3, 4.0, .65)], .17, 18, .28); block(10.8, 10.3, .40, .46, .45)   # it dips under the belt
        conveyor((X-1.0, 1.08), (15.98, .80), 7., .80, feet=(7.3, 10.2, 13.0, 15.7))
        # Goods in: the belt runs through the shed and climbs a little, to drop into the skip.
        conveyor((.02, .80), (X-1.05, 1.76), 15., .62, feet=(.30, 6.35)); spread(.03, .50, 15., .80, .87, .42, SAND, .09); spread(5.95, X-1.10, 15., 1.62, 1.755, .42, SAND, .09, 5)
        W, B, F = '8e989b', '46545b', '565d62'
        hall(.55, 5.95, 12.95, 19.35, 3.3, 4.5, W, B, 'Y', 3, (('S', 1.0, 3.2, T+.2, 2.8), ('W', 16.7, 18.7, T+.2, 2.8)), (('S', 3.7, 5.5, 1.75, 2.7), ('E', 16.3, 18.6, 1.75, 2.9)), F)
        for x, d in ((.55, -1), (5.95, 1)): z = 1.18 if d < 0 else 1.92; tint(.12); box(BLACK, (x, 15., z), (.12, 1.10, .95)); tint(.95, DARK); [box(COAT, (x+d*.02, 15.+e*.60, z), (.16, .10, 1.10)) for e in (-1, 1)]; box(COAT, (x+d*.02, 15., z+.55), (.16, 1.30, .10))
        fan_case(2.0, 18.0, 4.12, .42, .50, STEEL)
        # The dosing house: valves and small pumps for the two liquids, which leave it by the south wall and climb the post.
        hall(10.35, 15.65, 16.05, 19.10, 3.0, 3.7, W, B, 'Y', 3, (('W', 16.7, 18.3, T+.2, 2.5),), (('S', 10.7, 12.6, 1.6, 2.4), ('E', 16.6, 18.6, 1.6, 2.5)), F)
        a = s.BIG @ V(s.ARM); y = 15.45
        for x, q, hue in ((13., -1, STEEL), (15., 1, SEA)):
            m = COAT if hue == SEA else ALLOY; xx = a.x+q*.34; tint(.92, hue); tube(m, [(x, 19.6, .65), (x, 19.0, .65)], .10, 12); inlet_flange((x, 19.6, .65), 'Y', .10, hue); tube(m, [(xx, 16.1, 2.1), (xx, y, 2.1), (xx, y, a.z-.77), (a.x+q*.14, a.y+.07, a.z-.28)], .115, 14, .20); valve((xx, y, 3.2), 'Z', .115)
            tint(.7, DARK); rev_flange((xx, 16.0, 2.1), .22)
        # The pump house over the drain's pump, and the cabin from which the pot is watched.
        hall(10.55, 15.62, .38, 4.30, 2.75, 3.45, W, B, 'Y', 3, (('S', 11.0, 13.0, T+.2, 2.45),), (('S', 13.5, 15.2, 1.55, 2.3), ('E', 1.7, 3.8, 1.55, 2.5), ('W', 1.2, 3.4, 1.55, 2.4)), F)
        tint(.92, STEEL); tube(ALLOY, [(15.4, s.DRAIN, .65), (15.6, s.DRAIN, .65)], .16, 16); inlet_flange((15.6, s.DRAIN, .65), 'X', .16)
        control_room(.65, 4.35, .55, 3.15, 2.85, W, DARK); skid(8.1, 18.3, 1.7, SEA); cabinet(9.55, 16.9, hue=F); cabinet(1.15, 5.0, hue=F)
        for x, y in ((5.6, 1.2), (5.6, 4.0), (10.0, 5.3)): tint(1., SAFETY); rev_at(x, y, [(T, .065), (1.05, .065), (1.05, 0)], COAT, 14); tint(.25); far() or rev_at(x, y, [(.78, .067), (.90, .067)], BLACK, 14)
    def fixed(s):
        spots = [near_to((0, -3), 3.2), near_to((-1., 5.2), 2.4), near_to((6.0, -3), 1.8)]; slab(T, lambda x, y: .06+.55*max(f(x, y) for f in spots), 9)
        with placed(PLOT_AT):
            with placed(s.BIG): s.machine()
            s.yard()
    def arm(s):
        """The swinging arm; local origin on its post, drawn where it stands while the pot is filled."""
        a = s.INLET-V(s.ARM[:2]); L = a.length; d = a.normalized(); n = s.side(); w = lambda t, k, z: V((d.x*t+n.x*k, d.y*t+n.y*k, z))
        tint(.80, DARK); rev(COAT, [(-.18, .0), (-.18, .24), (.30, .24), (.30, 0)], 22); tint(.85, DARK); tube(COAT, [(0, 0, .3), (0, 0, 1.0)], .06, 10); far() or bar(COAT, (0, 0, .97), w(L*.70, 0, .16), .035)
        for k, hue in ((.17, STEEL), (-.17, SEA)): tint(.92, hue); tube(COAT if hue == SEA else ALLOY, [w(.15, k, .06), w(L, k, .06), w(L, k, -.10)], .075, 12, .12); tint(.45); tube(BLACK, [w(L, k, -.08), w(L, k, s.Z-s.ARM[2]+2.45-.73*((V((s.INLET.x-s.X, s.INLET.y-s.Y))+n*k).length-1)/2.5+.27)], .062, 10)
        tint(.80, DARK); far() or [box(COAT, w(L*t, 0, .06), (.10, .52, .10), math.atan2(d.y, d.x)) for t in (.30, .62, .92)]
    def chute(s):
        """The plate from the skip to the lid, hung from its upper end; local origin at the hinge."""
        d = V((0, -math.cos(.80), -math.sin(.80))); u = V((0, -math.sin(.80), math.cos(.80))); L = 2.28
        tint(.90, 'a9aeb0'); g.hexa(ZINC, [d*t+u*h+V((x, 0, 0)) for h in (-.03, .0) for t, x in ((0, -.52), (0, .52), (L, .40), (L, -.40))])
        for q in (-1, 1): tint(.82, 'a9aeb0'); g.hexa(ZINC, [d*t+u*h+V((q*x+e, 0, 0)) for h in (-.03, .24) for t, x, e in ((0, .52, -.015), (0, .52, .015), (L, .40, .015), (L, .40, -.015))])
        tint(.7, STEEL); tube(ALLOY, [(-.66, 0, -.05), (.66, 0, -.05)], .035, 8)
    def skip(s):
        """The carriage that runs on the lift's posts; local origin on the bucket's lip."""
        tint(.95, SAFETY); [bar(COAT, (q*.635, -.06, -.45), (q*.635, -.06, .58), .045, .11) for q in (-1, 1)]; bar(COAT, (-.655, -.06, .56), (.655, -.06, .56), .07, .09)
        tint(.6, STEEL); far() or [tube(ALLOY, [(q*.60, 0, -.03), (q*.645, 0, -.03)], .05, 8) for q in (-1, 1)]; far() or [box(BLACK, (q*.668, -.16, z), (.03, .10, .14)) for q in (-1, 1) for z in (-.38, .48)]
    def bucket(s):
        a = [(-.55, .02), (.55, .02), (.55, 1.00), (-.55, 1.00)]; b = [(-.46, .10), (.46, .10), (.46, .80), (-.46, .80)]; tint(.95, SAFETY); q = [V((x, y, -.72)) for x, y in b]+[V((x, y, 0)) for x, y in a]; faces(PAINT, q, [(3, 2, 1, 0)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)])
        tint(.42, SAFETY); q = [V((x*.95, .06+y*.93, -.67)) for x, y in b]+[V((x*.955, .035+y*.945, 0)) for x, y in a]; faces(PAINT, q, [(0, 1, 2, 3)]+[(4+i, 4+(i+1) % 4, (i+1) % 4, i) for i in range(4)]); tint(.80, SAFETY); [bar(PAINT, (*a[i], 0), (*a[(i+1) % 4], 0), .05, .07) for i in range(4)]
    def rope(s): tint(.55); [bar(IRON, (q*.38*s.K, 0, -1), (q*.38*s.K, 0, 0), .05) for q in (-1, 1)]
    def stream(s):
        """The mix on the slide, and where it drops into the hopper."""
        (ya, za), (yb, zb) = s.SLIDE; n = 14 if near() else 6 if not far() else 2; r = random.Random(3); c = lin(WET, 1.); pts, cols = [], []; at_ = lambda y: za+(zb-za)*(y-ya)/(yb-ya)
        for i in range(n+1):
            y = .32+(yb-.32)*i/n
            for u, k in ((-1, 0), (-.5, .8), (0, 1), (.5, .8), (1, 0)): pts.append((s.X+u*(.86-.20*i/n), y, at_(y)+.004+.13*k*r.uniform(.75, 1.1))); cols.append([q*r.uniform(.84, 1.05) for q in c])
        for u, k in ((-1, 0), (-.5, .8), (0, 1), (.5, .8), (1, 0)): pts.append((s.X+u*.55, yb+.22, 1.30+.05*k)); cols.append(c)
        faces(CON, pts, [(5*i+j, 5*i+1+j, 5*i+6+j, 5*i+5+j) for i in range(n+1) for j in range(4)], True, cols)
        tint(1., WET); g.hexa(CON, [(x, y, z) for z, e in ((1.12, .5), (1.45, .82)) for x, y in ((s.X-e*.74, s.BELT-.20), (s.X+e*.74, s.BELT-.20), (s.X+e*.74, s.BELT+.3+e*.75), (s.X-e*.74, s.BELT+.3+e*.75))])
    def load(s): spread(7.4, 16., 7., 1.067, .80, .66, WET, .14)
    def parts(s):
        X, Y, Z = s.X, s.Y, s.Z; W = s.WINCH; at = lambda x, y, z=0.: Matrix.Translation(V((x, y, z)))
        p = [('Steel', None, Matrix.Identity(4), s.fixed), ('MixerPot', None, at(X, Y, Z), s.pot), ('MixerGate', 'MixerPot', Matrix.Translation(V((0, -3.72, -.78))), s.gate), ('MixerBlades', 'MixerPot', Matrix.Identity(4), s.stirrer), ('MixerMix', 'MixerPot', Matrix.Translation(V((0, 0, s.LEVEL))), s.mix), ('MixerFall', None, at(X, .7, 4.7), s.fall),
                ('MixerArm', None, at(*s.ARM), s.arm), ('MixerChute', None, at(*s.HINGE), s.chute), ('MixerSkip', None, at(X, s.LIP, s.RIM), s.skip), ('MixerBucket', 'MixerSkip', Matrix.Identity(4), s.bucket),
                ('MixerRope', None, at(X, s.LIP-.06, W), s.rope), ('MixerStream', None, Matrix.Identity(4), s.stream)]
        k = Matrix.Scale(s.K, 4)
        def big(draw):
            def run():
                with placed(k): draw()
            return run
        def place(n, up, m):
            q = m.to_translation() if up else PLOT_AT @ (s.BIG @ m.to_translation()); return Matrix.Translation(q*s.K if up else q) @ (Matrix.Diagonal((1, 1, s.K*(W-s.RIM-.56), 1)) if n == 'MixerRope' else Matrix.Identity(4))
        return [q if q[0] == 'Steel' else (q[0], q[1], place(q[0], q[1], q[2]), q[3] if q[0] == 'MixerRope' else big(q[3])) for q in p]+[('MixerBelt', None, PLOT_AT, s.load)]
    def marks(s): return {'Port_loose_in': (-8, 5, .8), 'Port_feed_in': (5, 10, .65), 'Port_additive_in': (7, 10, .65), 'Port_mix_out': (8, -9, .65), 'Port_batch_out': (8, -3, .8)}
    def poses(s):
        """(what moves, its place, what it must miss, where that stands), step by step."""
        turn = lambda a, axis: Matrix.Rotation(math.radians(a), 4, axis); home = {n: m for n, p, m, _ in s.parts()}; parked = {'MixerChute': home['MixerChute'] @ turn(43, 'X'), 'MixerArm': home['MixerArm'] @ turn(39.5, 'Z')}
        for a in range(0, 31, 2): m = home['MixerPot'] @ turn(a, 'X'); yield f'pot {a}', {'MixerPot': m, 'MixerGate': m @ Matrix.Translation(V((1.7*(a > 0), -3.72, -.78))*s.K)}, {'Steel': home['Steel'], 'MixerSkip': home['MixerSkip'], 'MixerBucket': home['MixerSkip'], 'MixerRope': home['MixerRope'], **parked}
        for a in range(0, 44, 6): yield f'chute {a}', {'MixerChute': home['MixerChute'] @ turn(a, 'X')}, {n: home[n] for n in ('Steel', 'MixerPot', 'MixerRope', 'MixerSkip')}
        for a in range(0, 41, 5): yield f'arm {a}', {'MixerArm': home['MixerArm'] @ turn(a, 'Z')}, {n: home[n] for n in ('MixerPot',)}
        up = lambda h, a=0: (lambda h: {'MixerSkip': Matrix.Translation(V((0, 0, h))) @ home['MixerSkip'], 'MixerBucket': Matrix.Translation(V((0, 0, h))) @ home['MixerSkip'] @ turn(a, 'X')})(h*s.K); rest = {n: home[n] for n in ('Steel', 'MixerPot', 'MixerChute', 'MixerArm')}
        for i in range(19): yield f'skip {s.HOIST*i/18:.1f}', up(s.HOIST*i/18), rest
        for a in range(0, 75, 8): yield f'bucket {a}', up(s.HOIST, a), rest
def rev_flange(p, r):
    with spot(p, 'Y'): rev(COAT, [(-.06, 0), (-.06, r), (.06, r), (.06, 0)], 18)
def rev_at(x, y, rings, m=COAT, n=20):
    with here(x, y): rev(m, rings, n)


def check(s):
    from mathutils.bvhtree import BVHTree
    PLOT[0], TOP[0] = (20., 20.), 40.; made = {}
    import salvage_kit as kit
    for name, parent, place, draw in s.parts(): made[name] = mesh_of(name, Matrix.Translation(V((0, 0, 9.))), draw, 'near')[0]
    def tree(name, m): me = made[name]; return BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    still = {}
    for label, moving, others in s.poses():
        hit = {}
        for a, m in moving.items():
            t = tree(a, m)
            for b, k in others.items():
                key = (b, tuple(tuple(r) for r in k)); u = still.setdefault(key, None) or still.setdefault(key+('t',), tree(b, k)); found = t.overlap(u)
                if found: c = [sum((u_ := made[b].polygons[j]).center[i] for j in {f[1] for f in found})/len({f[1] for f in found}) for i in range(3)]; p = k @ V(c); hit[a, b] = (len(found), tuple(round(x+d, 2) for x, d in zip(p, (*HALF, 0))))
        print('CHECK', label, hit or 'clear')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', default=''); p.add_argument('--grade', type=int, required=True); p.add_argument('--check', action='store_true'); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if q.grade == 3: from mixing_tower import G3
    s = {2: G2}.get(q.grade) or G3; s = s(); advanced_materials()
    if q.check: check(s)
    else: export(s.parts(), s.marks(), (Path(q.output)/{2: 'mixer_tipping_pot.glb', 3: 'mixer_tower.glb'}[q.grade]).resolve(), Pictures(), HALF, s.top)
