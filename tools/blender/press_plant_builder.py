"""The Press, grades 1 to 4, on one 16 x 10 m plot: a giant screw press on more than half of it, astride the conveyor, with smaller machines beside it.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build press_plant press_plant_g2 press_plant_g3 press_plant_g4 --out assets/buildings/press_plant

After the mockups docs/plans/press-g1..g4-mockup.jpg; places come from docs/plans/press_draft.py, the rules from docs/plans/gauntlet/press/brief.md. Tech Levels 2, 3, 4 and 5. Owner, 28 December 2026: grades 3 and 4 have
no ladders, and the tyre mould of grade 1 is larger and stands in the open. The other three builders only name their grade; nothing of this is in the game yet.

How it works. A wheel on the crown turns the thick screw, the screw drives the ram down on a hot piece on the bed. Finished pieces roll down a chute onto the conveyor, which runs through the feet of the rear columns.
G1: two upright friction discs on one shaft, driven by a lorry's engine and a belt. The shaft slides a hand's breadth: one disc touches the lying wheel and sends it down, the other brings it up again. Wheel, screw and ram move together.
G2: two motors turn a gear ring. G3: four motors, the ring behind bars. G4: the ring in a glass drum, two robots at the bed.
From G2 on the ring stays where it is and only turns; the screw climbs in it.

Moving parts, all named Press...: Wheel (with G1's screw), Ram (with the screw from G2 on), Piece, and by grade Shaft, Pulley, Engine, Crank, Mould (G1); Pinion1.., Punch (G2; its Hoist is a part of its own but stands still); Arm, Fan (G3);
Robot1, Robot2 (G4). scripts/press_plant_model.gd moves them and repeats some of the sizes below: change both.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rolling_mill_builder as mill
from rolling_mill_builder import *
import press_finish as skin; skin.salt = salt
FOLDER = g.ROOT/'assets/buildings/press_plant'; WIDE_, DEEP_ = 16., 10.
YARDP, PLASMA, SALVAGE, PLATES, WORN_, LAMP = 'Press_Yard', 'Press_Plasma', 'Press_Salvage', 'Press_Plates', 'Press_Paint', 'Press_Lamp'      # materials whose pictures press_finish.py paints
PX, PY = 5.3, 5.5                                             # the axis of the screw
LINEY = 9.0                                                   # the conveyor's middle
TOP = {1: 13.5, 2: 13.2, 3: 15.4, 4: 17.6}
NAVY = '2a3a4b'


# ------------------------------------------------------------------ pictures
def finishes1():
    mill.finishes_(); skin.paint_all(FOLDER, G)
    if G == 4: m = drumkit.material(PLASMA, (.46, .26, .95), (.46, .20, 1.)); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.1; m = drumkit.material(LAMP, (.62, .40, .16), (1., .62, .24)); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .75
    def made(name, stem, metal, rough, normal=False, shine_=True):
        m = drumkit.material(name, (1, 1, 1), None); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        def pic(k, space='sRGB'): q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, f'press_{stem}_{k}', space); return q.outputs['Color']
        t.links.new(pic('color'), b.inputs['Base Color'])
        if normal: n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(pic('normal', 'Non-Color'), n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
        if shine_: n = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(pic('rough', 'Non-Color'), n.inputs['Color']); t.links.new(n.outputs['Green'], b.inputs['Roughness'])
    made(YARDP, f'yard_g{G}', 0., .92, False, False); made(*((SALVAGE, 'salvage') if G == 1 else (PLATES, 'plates')), .12, .6, True); made(WORN_, 'worn_'+('old', 'g2', 'g3', 'g4')[G-1], .10, .55)
def yard_p(k=.80, warm=.95):
    tint(.40, 'a59d90'); block(.004, 15.996, .004, 9.996, 0, T, CON); h = T+.003; faces(YARDP, [(.004, .004, h), (15.996, .004, h), (15.996, 9.996, h), (.004, 9.996, h)], [(0, 1, 2, 3)], False, [[k, k*warm, k*warm*warm]]*4, [(0, 0), (1, 0), (1, 1), (0, 1)])


# ------------------------------------------------------------------ shapes that all grades use
plain4 = mill.wall4
def wall4(q, f, seed, mid=None, edge=.4, k=1.):
    """The Rolling Mill's flat plate, but a paint that names a row of the plate picture gets one of its samples: worn along its own edges, dirty at its foot. A wall taller than 3.9 m is made of several plates with a lap between them; a wide one repeats the middle, mirrored each time."""
    if getattr(f, 'row', None) is None: return plain4(q, f, seed, mid, edge, k)
    q = [V(p) for p in q]; q = [q[1], q[0], q[3], q[2]] if mid is not None and (q[1]-q[0]).cross(q[3]-q[0]).dot((q[0]+q[2])/2-V(mid)) < 0 else q; la, lb = max((q[1]-q[0]).length, (q[2]-q[3]).length), max((q[3]-q[0]).length, (q[2]-q[1]).length)
    if min(la, lb) < .008: return
    if lb > 3.9 and la > .5 and f.row != skin.NEAT:
        n = max(2, round(lb/2.7)); cut = [0, *((i+random.Random(round(lb*4)+i).uniform(-.12, .12))/n for i in range(1, n)), 1]; o = (q[1]-q[0]).cross(q[3]-q[0]).normalized()
        for i, (a, b) in enumerate(zip(cut, cut[1:])): wall4(part_of(q, 0, 1, a, b), f, seed+101*i, None, edge, k)
        if not far():
            for t in cut[1:-1]: a, b = (x.lerp(y, t) for x, y in ((q[0], q[3]), (q[1], q[2]))); u = (b-a).normalized(); m = f.on(.55*k); bar(m, a+u*.02+o*.004, b-u*.02+o*.004, .05, .016); near() and row(a+u*.12+o*.012, b-u*.12+o*.012, max(2, round(la/.34)), o, .045, f, 1.1)
        return
    kind = f.row+(G > 1 and f.row < skin.NEAT and max(la, lb) < 1.5); S, T_, U, W = skin.mapped(la, lb, kind, seed, far() or max(la, lb) < .45); c = [min(1., x*k*random.Random(seed).uniform(.94, 1.04)) for x in f.plate]; n, m = len(S), len(T_)
    faces(SALVAGE if G == 1 else PLATES, [q[0].lerp(q[1], s).lerp(q[3].lerp(q[2], s), t) for t in T_ for s in S], [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(m-1) for i in range(n-1)], False, [c]*(n*m), [(u, w) for w in W for u in U])
mill.wall4 = wall4
def level(x): return ((x+.055)/1.055)**2.4
def enamel(hue, v=1., rust=.45):
    """Paint of grades 2 to 4 with its wear: `rust` 1 is much, 0 is none."""
    c = lin(hue, v); f = Paint(COAT, [x/level((.9, .88, .90, .93)[G-1]) for x in c], .25); f.row = skin.DARK if sum(c)/3 < .085 else skin.WORN if rust >= .8 else skin.USED if rust >= .4 else skin.NEAT; f.plate = [min(1., x/level(skin.LEVEL[f.row])) for x in c]; return f
def worn(hue, v):
    """Old paint of grade 1: its plates come from the row whose colour is nearest."""
    c = lin(hue, v); f = Paint(WORN_, [min(1., x/level(.9)) for x in c], .25); near_ = lambda h: sum((a-b)**2 for a, b in zip(lin(h), lin(hue))); f.row = min(range(4), key=lambda i: near_(skin.HUES[i])); f.plate = [min(1., 1.12*x/y) for x, y in zip(c, lin(skin.HUES[f.row]))]; return f
def spun(prof, f, n=40, seed=1, k=1., lit=True):
    """The Rolling Mill's turned shell; its light and dark streaks stay in one tone here and do not shift the colour."""
    e = random.Random(seed); n = max(6, round(n*lod(1., .55, .36))); u0 = e.random()
    for j, ((z0, r0), (z1, r1)) in enumerate(zip(prof, prof[1:])):
        L = math.hypot(z1-z0, r1-r0); big = max(r0, r1); lift = e.random(); wall_ = abs(z1-z0) > .4*L; P_, K, U = [], [], []
        for t, z, r in ((0, z0, r0), (1, z1, r1)):
            for i in range(n+1): a = math.tau*i/n; s = ((.80+.22*min(1.5, back(polar(1, a)))) if wall_ and lit else 1.)*k*(1. if far() or i == n else e.uniform(.93, 1.04)); P_.append(polar(r, a, z)); K.append([min(1., c*s) for c in f.base]); U.append((a*big*f.uv+u0, (lift+t*L)*f.uv))
        faces(f.m, P_, [(i, i+1, n+2+i, n+1+i) for i in range(n)], wall_, K, U)
mill.spun = spun
def wall(side, at, a, b, c, d):
    """The corners of a flat wall seen from outside: foot left, foot right, head right, head left. `a` to `b` runs along it, `c` to `d` is its height."""
    return [V(p) for p in {'S': ((a, at, c), (b, at, c), (b, at, d), (a, at, d)), 'E': ((at, a, c), (at, b, c), (at, b, d), (at, a, d)), 'N': ((b, at, c), (a, at, c), (a, at, d), (b, at, d)), 'W': ((at, b, c), (at, a, c), (at, a, d), (at, b, d))}[side]]
def part_of(q, s0, s1, t0, t1):
    """A piece of such a wall, in shares of its width and height."""
    P = lambda s, t: q[0].lerp(q[1], s).lerp(q[3].lerp(q[2], s), t); return [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]
def plate_on(q, f, seed=1, t=.045, gap=.42, s=.05, rv=None, k=1.):
    """A plate bolted onto a wall."""
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); o = [p+n*t for p in q]; c = sum(q, V((0, 0, 0)))/4-n; wall4(o, f, seed, c, .75, k)
    if far(): return
    m = f.on(.62*k); faces(m, q+o, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)])
    if near():
        u, w = (o[1]-o[0]).normalized(), (o[3]-o[0]).normalized(); d = .085; P_ = [o[0]+u*d+w*d, o[1]-u*d+w*d, o[2]-u*d-w*d, o[3]+u*d-w*d]; L = []
        for a, b in zip(P_, P_[1:]+P_[:1]): i_ = max(1, round((b-a).length/gap)); L += [a.lerp(b, i/i_) for i in range(i_)]
        rivets([(p, n, u) for p in L], s, rv or f, 1.15 if rv else 1.45)
def leg(lo, hi, z0, z1, f, seed, skip='', edge=.7):
    """A tapering column: `lo` and `hi` are (x0, x1, y0, y1) at its foot and head. It returns its four walls, S E N W."""
    P = lambda b, z: [V((b[0], b[2], z)), V((b[1], b[2], z)), V((b[1], b[3], z)), V((b[0], b[3], z))]; A_, B_ = P(lo, z0), P(hi, z1); c = (sum(A_, V((0, 0, 0)))+sum(B_, V((0, 0, 0))))/8; W_ = {s: [A_[i], A_[(i+1) % 4], B_[(i+1) % 4], B_[i]] for i, s in enumerate('SENW')}
    [wall4(q, f, seed*5+i, c, edge) for i, (s, q) in enumerate(W_.items()) if s not in skip]; return W_
def across(lo, hi, z0, z1, z):
    """The outline of such a column at the height z."""
    t = (z-z0)/(z1-z0); return [a+(b-a)*t for a, b in zip(lo, hi)]
def disc_(p, d, r, f, k=1., n=28):
    with spot(p, d): cover(0, r, f.clad or '555555', f.m) if f.clad else spun([(0, r), (0, 0)], f, n, 1, k, False)
def footing(x0, x1, y0, y1, z0, z1, k=.70):
    """A concrete footing with the slab's own concrete on it: stains and pits go on over its top and down its sides."""
    P_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; faces(YARDP, [V((*p, z1)) for p in P_], [(0, 1, 2, 3)], False, [[k*1.06, k*1.02, k*.97]]*4, [(p[0]/16, p[1]/10) for p in P_])
    for i, (p, q) in enumerate(zip(P_, P_[1:]+P_[:1])):
        a, b = ((p[0]/16, q[0]/16) if i % 2 == 0 else (p[1]/16, q[1]/16)); w = (y0 if i == 0 else y1 if i == 2 else 5.)/10+.02; h = (z1-z0)/10; faces(YARDP, [V((*p, z0)), V((*q, z0)), V((*q, z1)), V((*p, z1))], [(0, 1, 2, 3)], False, [[k*.72, k*.68, k*.63]]*2+[[k, k*.96, k*.90]]*2, [(a, w), (b, w), (b, w+h), (a, w+h)])
def vent(p, q, z0, z1, n):
    """The Rolling Mill's louvre with darker slats."""
    return mill.vent(p, q, z0, z1, n) if far() or G == 1 else louvre(p, q, z0, z1, n, '2f3336', '43484b')
def ember_(x0, x1, y0, y1, z0, z1, c=1, v=1.):
    """The glowing piece: bright sides, its top under a thin skin of scale."""
    e = .05; q = lambda a, z: [V((x0+a, y0+a, z)), V((x1-a, y0+a, z)), V((x1-a, y1-a, z)), V((x0+a, y1-a, z))]; A_, B_, C_ = q(0, z0), q(0, z1-e), q(e, z1)
    for i in range(4): j = (i+1) % 4; glow([A_[i], A_[j], B_[j], B_[i]], c, v); glow([B_[i], B_[j], C_[j], C_[i]], c, v*1.05)
    glow(C_, c, v, True)
def thread(z0, z1, r, f, pitch=.2):
    """The thick screw with its square thread."""
    if not near(): return steel_at((0, 0, 0), 'Z', [(z0, r*.94), (z1, r*.94)], .72, 28)
    P_ = []; k = int((z1-z0)/pitch)
    for i in range(k): z = z0+(z1-z0)*i/k; h = (z1-z0)/k; P_ += [(z, r), (z+h*.5, r), (z+h*.54, r*.86), (z+h*.96, r*.86)]
    bright([*P_, (z1, r)], None, .78, 26)
def spoked(r0, r1, h, n, w0, w1, f, k=1., turn=0.):
    """Tapering spokes in the plane of a wheel."""
    m = f.on(k)
    for i in range(n): a = turn+math.tau*i/n; u, s = polar(1, a), polar(1, a+math.pi/2); g.hexa(m, [u*r+s*q*x_+UP*h/2*y_ for r, q in ((r0, w0/2), (r1, w1/2)) for x_, y_ in SQUARE])
def conveyor(m, hue, v): dr.roller_table(0, 16, LINEY, m, hue, v)
def goods(L, f, seed=1):
    """Pieces on the conveyor: (x from, x to, height)."""
    for i, (a, b, h) in enumerate(L): bx(a, b, LINEY-.32, LINEY+.32, .79, .81+h, f, seed+i, '')


# ------------------------------------------------------------------ grade 1: salvage in many old paints
ZS, ZW, RD, RF = 10.95, 9.30, 2.45, 2.93                      # the shaft of the discs, the foot of the lying wheel, radii of discs and wheel
PULX, ENG, RPU, REN = 10.76, V((10.76, 2.0, 1.72)), 1.15, .50
RAM1, SLIDE = 3.28, .06
MX, MY, MR, MZ = 14.22, 6.45, 1.36, 2.62                      # the tyre mould: its middle, radius, where its lid closes on the tyre when it is up
def P1():
    B_, G_, C_, O_ = worn('62737b', .74), worn('6e7a69', .80), worn('b0a690', .82), worn('8a7350', .66); return B_, G_, C_, O_
LEA, RUB = iron_(.215, 1.40, .66), iron_(.105, 1., 1.)
def yard1(): yard_p()
def line1(): dr.roller_table(0, 16, LINEY, RUST, None, 1.15); goods([(12.7, 13.25, .22), (13.4, 13.95, .24), (14.75, 15.3, .2)], RU2); goods([(10.95, 11.6, .40)], P1()[2])
F1, F1T = (.36, 2.86, 1.12, 3.78), (.86, 2.72, 1.72, 3.42)     # front column at foot and head; the right one is its mirror
R1, R1T = (.36, 2.86, 6.45, 9.95), (.86, 2.72, 6.75, 8.95)     # rear column above the conveyor
def mirror(b): return (2*PX-b[1], 2*PX-b[0], b[2], b[3])
def columns1():
    B_, G_, C_, O_ = P1(); ZH = 7.15
    for s in (-1, 1):
        m = (lambda b: b) if s < 0 else mirror; f, h = (B_, G_) if s < 0 else (G_, B_); o = 'W' if s < 0 else 'E'; i = 'E' if s < 0 else 'W'
        lo, hi = m(F1), m(F1T); footing(lo[0]-.10, lo[1]+.10, lo[2]-.10, lo[3]+.10, T, .50); q = leg(lo, hi, .50, ZH, f, 3+s, '')
        # The rear column straddles the conveyor on two feet and is whole above it.
        z = 2.35; k = m(across(R1, R1T, .15, ZH, z)); k_ = m(R1T); qr = leg(k, k_, z, ZH, f, 13+s, '', .8); bx(k[0]-.05, k[1]+.05, k[2]-.05, min(9.97, k[3]+.05), z-.34, z+.02, DK2, 33+s, '', .8)
        a0 = m(R1); bx(a0[0], a0[1], 6.45, 8.36, T, z-.33, DK2, 43+s, 'B', .8); bx(a0[0], a0[1], 9.62, 9.95, T, z-.33, DK2, 53+s, 'B', .8)
        # Old plates over holes, angle irons on the corners, flat bars across the outer sides.
        for w, L in ((q, ((o, .14, .80, .07, .30, C_), (o, .20, .86, .36, .62, h), (o, .10, .60, .70, .90, RU2))), (qr, ((o, .10, .44, .06, .40, RU), (o, .50, .92, .30, .66, h), (o, .16, .70, .72, .92, C_), ('N', .10, .72, .12, .42, h), ('N', .30, .90, .55, .82, C_)))): [plate_on(part_of(w[c], s0, s1, t0, t1), p, round(s0*50+t0*90)+s, rv=RU) for c, s0, s1, t0, t1, p in L]
        for w in (q, qr):
            for c in 'SENW': rail_(w[c][0], w[c][3], .11, .11, RU, 1.)
            far() or [bar(RU.on(1.15), part_of(w[o], 0, 1, t, 1)[0]+V((s*.05, 0, 0)), part_of(w[o], 0, 1, t, 1)[1]+V((s*.05, 0, 0)), .10, .13) for t in (.02, .335, .66, .95)]
        # Between front and rear column: plates below, a beam above.
        x = m((.62, 2.70, 0, 0)); bx(x[0], x[1], 3.70, 6.52, .50, 1.98, DK2, 63+s, 'B', .8); y0 = wall(o, x[0] if s < 0 else x[1], 3.85, 6.40, .62, 1.86); [plate_on(part_of(y0, a, b, .04, .96), p, 71+j, rv=RU) for j, (a, b, p) in enumerate(((.02, .36, O_), (.38, .70, h), (.72, .98, RU2)))]; bx(x[0]+.3, x[1]-.12, 3.35, 6.8, 6.05, 7.12, f, 83+s, 'T', .8)
        # Tie rods hold crown and foot together.
        far() or [spun_at((PX+s*(a), y, 8.33), 'Z', [(0, .34), (.26, .34), (.26, .20), (.52, .20), (.55, .14), (.55, 0)], DK2 if a > 4 else RU, 6) for a, y in ((4.42, 2.12), (3.62, 2.12), (4.42, 8.45), (3.62, 8.45))]
def bed1():
    B_, G_, C_, O_ = P1(); body(2.75, 7.85, 1.62, 7.36, .14, [(T, 0), (1.76, 0), (1.95, .12)], DK2, 101, (), True, .8); w = wall('S', 1.62, 2.86, 7.74, .30, 1.72)
    [plate_on(part_of(w, a, b, c, d), p, 110+i, rv=RU) for i, (a, b, c, d, p) in enumerate(((.03, .24, .10, .92, C_), (.25, .40, .16, .96, B_), (.41, .60, .08, .80, RU), (.61, .76, .12, .94, C_), (.77, .97, .10, .90, B_)))]; bx(2.70, 7.90, 1.50, 1.66, 1.72, 1.86, DK, 118, '', .8); near() and row((2.8, 1.49, 1.79), (7.8, 1.49, 1.79), 12, (0, -1, 0), .06, RU)
    # The die holder: slotted blocks, wedges, the lower die.
    body(3.55, 7.05, 3.75, 7.25, .06, [(1.94, 0), (2.20, 0), (2.24, .04)], DK, 121, (), True, .8); [bx(3.72+.66*i, 4.26+.66*i, 3.86, 7.14, 2.23, 2.37, DK2, 122+i, '') for i in range(5)]; far() or [bar(RU2.on(1.1), (x, 3.66, 1.98), (x, 3.66, 2.18), .2, .18) for x in (4.0, 5.3, 6.6)]
    # Four guides for the ram between bed and crown.
    for x in (3.02, 7.58):
        for y in (4.35, 6.65): bx(x-.17, x+.17, y-.32, y+.32, 1.9, 7.14, DK2, 130+round(x+y), 'BT', .8); far() or bar(coat(STEEL).on(.62), (x+(.19 if x < 5 else -.19), y, 2.0), (x+(.19 if x < 5 else -.19), y, 7.05), .06, .30)
def chute1():
    """Finished pieces roll from the bed onto the conveyor."""
    a, b = 1.90, .93; y0, y1 = 7.42, 8.50; [steel_at((3.62, y0+(y1-y0)*(i+.5)/7, a+(b-a)*(i+.5)/7), 'X', [(0, .058), (3.36, .058)], .62, 12) for i in range(lod(7, 7, 3))]; [bar(RU.on(1.1), (x, y0-.05, a-.03), (x, y1, b-.03), .10, .20) for x in (3.56, 7.04)]
def crown1():
    B_, G_, C_, O_ = P1(); z0, z1 = 7.10, 8.30; R_ = body(.50, 10.10, 1.46, 9.12, .28, [(z0, 0), (z1-.12, 0), (z1, .12)], G_, 141, (), True, .8); faces(PLATE, [V((p.x, p.y, z0+.004)) for p in R_[0]], [tuple(range(8))[::-1]], False, [[.05, .045, .04]]*8)
    for side, at_, a, b, L in (('S', 1.46, .78, 9.82, ((.0, .115, C_), (.125, .225, RU), (.47, .60, B_), (.62, .80, C_), (.82, .985, G_))), ('E', 10.10, 1.76, 8.84, ((.02, .24, G_), (.27, .47, RU), (.50, .72, B_), (.75, .97, C_))), ('N', 9.12, .78, 9.82, ((.02, .20, B_), (.23, .38, C_), (.42, .60, RU), (.64, .80, G_), (.83, .98, B_))), ('W', .50, 1.76, 8.84, ((.03, .25, B_), (.30, .52, C_), (.56, .74, RU), (.78, .97, G_)))): [plate_on(part_of(wall(side, at_, a, b, z0+.07, z1-.18), s0, s1, .02, .98), p, 150+i+ord(side), rv=RU) for i, (s0, s1, p) in enumerate(L)]
    # A floor of planks round the wheel, with a rusty rail; the ladder goes up beside the left column.
    n = lod(22, 11, 1); e = random.Random(8); X0_, X1_ = .66, 9.94
    for i in range(n): a = X0_+(X1_-X0_)*i/n; salt.plank(a+.012, X0_+(X1_-X0_)*(i+1)/n-.012, 1.62+e.uniform(-.03, .03), 8.96+e.uniform(-.03, .03), z1-.01, z1+.045+e.uniform(-.006, .006), 'y', e.uniform(.62, .98), e)
    f = RU.on(1.15); P_ = [V(p) for p in ((1.52, 1.60, z1), (10.0, 1.60, z1), (10.0, 3.6, z1))]; Q_ = [V(p) for p in ((10.0, 7.4, z1), (10.0, 8.98, z1), (.60, 8.98, z1), (.60, 1.60, z1), (.92, 1.60, z1))]
    for L in (P_, Q_):
        for a, b in zip(L, L[1:]): k = max(1, round((b-a).length/lod(1.35, 1.35, 2.7))); [rod(f, a.lerp(b, i/k), a.lerp(b, i/k)+UP*1.08, lod(.05, .06, .09)) for i in range(k)]; [rod(f, a+UP*h, b+UP*h, lod(.05, .06, .09)) for h in lod((1.06, .56), (1.06, .56), (1.06,))]
        rod(f, L[-1], L[-1]+UP*1.08, .05)
    # Bearings of the shaft on two tall trestles, a grease box in each front corner.
    for s in (-1, 1):
        x = PX+s*3.72; h = B_ if s > 0 else B_; m = V((x, PY, 9.6))
        for a, b in ((-.17, -.13), (.13, .17)): Q = [(PY-1.45, z1), (PY+1.45, z1), (PY+.42, ZS-.05), (PY+.30, ZS+.34), (PY-.30, ZS+.34), (PY-.42, ZS-.05)]; faces_x(Q, x+a, x+b, h)
        [bx(x-.15, x+.15, PY+t-.09, PY+t+.09, z1+.04, z1+.20, DK2, 3, '') for t in (-1.2, 0, 1.2)]; [bar(DK2.on(1.2), (x, PY+t*1.02, z1+.7), (x, PY+t*.45, ZS-.5), .24, .10) for t in (-1, 1)]
        spun_at((x-.26, PY, ZS), 'X', [(0, .20), (0, .40), (.06, .44), (.46, .44), (.52, .40), (.52, .20)], RU, 24, 4, 1.05); far() or bx(x-.2, x+.2, PY-.2, PY+.2, ZS+.36, ZS+.52, DK2, 5, '')
    for x in (1.15, 9.35):
        far() or (bx(x-.42, x+.42, 1.82, 2.42, z1+.04, z1+.20, DK2, 160, ''), [spun_at((x+q, 2.12, z1+.2), 'Z', [(0, .15), (.26, .15), (.30, .10), (.42, .10), (.42, 0)], RU if q else DK, 12, 5, 1.1) for q in (-.24, .24)], steel_at((x-.40, 2.12, z1+.46), 'X', [(0, .035), (.8, .035)], .6, 8))
    spun_at((PX, PY, z0), 'Z', [(-.75, 1.0), (-.05, 1.16), (0, 1.16)], RU, 34, 6); spun_at((PX, PY, z1), 'Z', [(.03, 1.12), (.09, 1.06), (.11, .72), (.11, .50)], RU, 34, 7)
def faces_x(Q, x0, x1, f, k=1.):
    """A flat sheet cut to an outline of (y, z), from x0 to x1."""
    n = len(Q); P_ = [V((x, *q)) for x in (x0, x1) for q in Q]; m = f.on(k); faces(m, P_, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], False, None, [(p.y*f.uv, p.z*f.uv) for p in P_])
def ladder1():
    x, y = 1.22, 1.16; m = RU.on(1.0); [bar(m, (x+s*.24, y-.30, T), (x+s*.24, y+.30, 9.40), .07, .05) for s in (-1, 1)]; far() or [rod(m, (x-.24, y-.30+.60*t, T+(9.25)*t), (x+.24, y-.30+.60*t, T+9.25*t), .042) for t in ((i+.5)/lod(30, 15, 1) for i in range(lod(30, 15, 1)))]; far() or [bar(m, (x+s*.24, y+.27, 8.75), (x+s*.24, 1.62, 8.75), .05) for s in (-1, 1)]; far() or [bar(m, (x+s*.24, y-.30+.60*t, T+9.25*t), (x+s*.24, y_, T+9.25*t), .04) for s in (-1, 1) for t, y_ in ((.30, 1.42), (.62, 1.62))]
def wheel1():
    """The lying wheel, its hub and the screw below it, from the wheel's foot upwards."""
    B_ = worn('5e7374', .72); R_, h = RF, .62; n = 64; spun([(0, R_-.52), (0, R_-.06), (h, R_-.06), (h, R_-.52), (0, R_-.52)], B_, n, 5, 1.0, False); spun([(.02, R_-.07), (.0, R_), (h, R_), (h-.02, R_-.07)], LEA, n, 6, 1., False); near() and [gran.heads([(polar(R_-.29, math.tau*i/40, h), UP, polar(1, math.tau*i/40)) for i in range(40)], .07, RU.on(1.2))]
    spoked(.5, R_-.50, .36, 8, .52, .34, B_, 1., .2) if far() else [spoked(.5, R_-.50, .10, 8, .56, .40, B_, 1., .2) if False else None]
    if not far():
        for i in range(8): a = .2+math.tau*i/8; u, s = polar(1, a), polar(1, a+math.pi/2); [g.hexa(B_.on(v), [u*r+s*(o+q*x_)+UP*(.31+t*y_) for r, q in ((.5, w0), (R_-.50, w1)) for x_, y_ in SQUARE]) for o, w0, w1, t, v in ((0, .05, .04, .24, .85), (0, .27, .19, .05, 1.05))]
    spun([(-.10, .30), (-.10, .62), (.0, .66), (.72, .66), (.80, .58), (.80, .34)], B_, 26, 8, .92, False); spun([(.80, .46), (.98, .46), (.98, 0)], RU, 6, 9, 1.1, False); near() and gran.bolts(.805, .52, 14, .08, RU.on(1.2)); thread(RAM1+1.72-ZW, -.08, .46, DK, .24)
def ram1():
    """The ram: a cast block with a cream plate and old die blocks bolted under it."""
    B_, G_, C_, O_ = P1(); body(-1.95, 1.95, -1.95, 1.95, .16, [(.26, 0), (1.62, 0), (1.82, .18)], G_, 171, (), True, .8); block(-1.7, 1.7, -1.7, 1.7, .22, .27, DK.on(.8)); body(-1.62, 1.62, -1.62, 1.62, .06, [(0, .06), (.05, 0), (.27, 0)], RU, 172, (), False, .8); faces(PLATE, [V((x*1.56, y*1.56, .002)) for x, y in SQUARE], [(3, 2, 1, 0)], False, [[.12, .08, .06]]*4)
    plate_on(wall('S', -1.95, -1.45, 1.45, .48, 1.42), C_, 173, .06, .36, .07, RU); [plate_on(wall(s, a, -1.3, 1.3, .5, 1.4), p, 174, .05, .5, .06, RU) for s, a, p in (('E', 1.95, B_), ('W', -1.95, O_), ('N', 1.95, C_))]
    far() or [bx(*sorted((s*1.94, s*2.07)), y-.24, y+.24, .55, 1.45, DK2, 175, '') for s in (-1, 1) for y in (-1.15, 1.15)]; near() and [spun_at((x, y, 1.80), 'Z', [(0, .13), (.12, .13), (.12, .08), (.22, .08), (.22, 0)], RU, 6) for x in (-1.45, 1.45) for y in (-1.45, 1.45)]; spun([(1.80, .92), (2.02, .86), (2.10, .60), (2.10, .4)], DK2, 28, 9, 1.2, False)
def piece1(): ember_(-1.32, 1.32, -1.36, 1.36, 0, .27)
def shaft1():
    """The shaft with its two discs, drawn round its middle; local z runs east."""
    G2_, C_ = worn('868f7e', .80), worn('b4ab97', .84); bright([(-4.42, 0), (-4.42, .15), (-4.0, .15), (-4.0, .17), (4.4, .17), (4.4, .15), (5.16, .15)], None, .72, 22)
    for s, f in ((-1, C_), (1, G2_)):
        c = s*(RF+SLIDE+.13); spun([(c-.13, RD-.34), (c-.13, RD-.03), (c-.10, RD), (c+.10, RD), (c+.13, RD-.03), (c+.13, RD-.34), (c-.13, RD-.34)], LEA, 60, 4, 1.05, False)
        if not far(): spun([(c-.09, RD-.50), (c-.09, RD-.33), (c+.09, RD-.33), (c+.09, RD-.50), (c-.09, RD-.50)], f, 48, 5, .95, False)
        with here(0, 0, c): spoked(.22, RD-.40, .15, 8, .40, .24, f, 1.0, .1*s); spun([(-.30, .17), (-.30, .34), (-.22, .42), (.22, .42), (.30, .34), (.30, .17)], f, 22, 6, .9, False); near() and [gran.bolts(z, .34, 10, .07, RU.on(1.2), 0, 1 if z > 0 else -1) for z in (.225, -.225)]
    spun([(-4.62, 0), (-4.62, .12), (-4.42, .12)], RU, 12, 1, 1.2, False)
def pulley(r, w, spokes=0, f=None):
    f = f or DK2; spun([(-w, r-.09), (-w, r-.01), (0, r), (w, r-.01), (w, r-.09)], f, 34, 1, 1.2, False); [spun([(z, r-.09), (z+q, .16)][::s], f, 34, 2, .9, False) for z, q, s in ((-w, .06, -1), (w, -.06, 1))]; spun([(w-.07, .30), (w+.05, .28), (w+.05, 0)], RU, 16, 3, 1.3, False); spun([(-w-.05, .17), (-w-.05, .28), (-w+.07, .30)], RU, 16, 3, 1.3, False)
def belt_p():
    """The belt from the engine up to the shaft."""
    c, p = V((PY, ZS)), V((ENG.y, ENG.z)); ra, rb = RPU+.022, REN+.022; d = p-c; L = d.length; phi = math.atan2(d.y, d.x); be = math.acos((ra-rb)/L); Q = lambda c_, r, a: V((c_.x+r*math.cos(a), c_.y+r*math.sin(a))); n1, n2 = lod(9, 6, 3), lod(26, 14, 8)
    line = [Q(p, rb, phi-be+2*be*i/n1) for i in range(n1+1)]+[Q(c, ra, phi+be+(math.tau-2*be)*i/n2) for i in range(n2+1)]; line.append(line[0]); x0, x1 = PULX-.20, PULX+.20; P_, K, U, s = [], [], [], 0.; e = random.Random(4)
    for i, q in enumerate(line): s += (q-line[i-1]).length if i else 0; v = e.uniform(.85, 1.1); P_ += [V((x, *q)) for x in (x0, x1)]; K += [[.085*v, .079*v, .074*v]]*2; U += [(x*.3, s*.3) for x in (x0, x1)]
    n = len(line)-1; mid = [(p if i <= n1 else c) for i in range(n+1)]; In = [q+(V((q.x, *mid[i//2]))-q).normalized()*.018 for i, q in enumerate(P_)]; F_ = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]
    ok = (P_[F_[0][1]]-P_[F_[0][0]]).cross(P_[F_[0][2]]-P_[F_[0][0]]).dot(P_[0]-V((0, *p))) > 0; F_ = F_ if ok else [f[::-1] for f in F_]; faces(PLATE, P_, F_, False, K, U); faces(PLATE, In, [f[::-1] for f in F_], False, [[x*.6 for x in q] for q in K], U)
    far() or [faces(PLATE, [P_[2*i+j], P_[2*i+2+j], In[2*i+2+j], In[2*i+j]], [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[.05, .047, .045]]*4) for i in range(n) for j in (0, 1)]
def engine1():
    """A lorry's engine on skids, with its gearbox end towards the belt and its radiator in front."""
    B_, G_, C_, O_ = P1(); y = ENG.y; [timber(10.62, 14.12, y+q-.11, y+q+.11, T, .42, 'x') for q in (-.52, .52)]; [bx(x-.09, x+.09, y-.72, y+.72, .42, .56, RU, 180, '') for x in (11.45, 12.95)]
    body(11.35, 13.30, y-.42, y+.42, .10, [(.56, .16), (.92, .05), (1.02, 0), (1.92, 0)], B_, 181, (), True, .8); body(11.42, 13.22, y-.34, y+.34, .08, [(1.90, 0), (2.16, 0), (2.26, .07)], C_, 182, (), True, .8); far() or [spun_at((11.75+.38*i, y, 2.25), 'Z', [(0, .07), (.05, .07), (.05, 0)], RU, 8) for i in range(4)]
    spun_at((11.36, y, ENG.z), '-X', [(-.05, .46), (.10, .46), (.22, .36), (.22, .14)], DK2, 24, 3, 1.3); steel_at((PULX-.22, y, ENG.z), 'X', [(0, 0), (0, .07), (.50, .07)], .7, 10); bx(10.98, 11.14, y-.16, y+.16, .42, 1.62, DK2, 183, '')
    far() or [spun_at((11.62+.42*i, y-.40, 1.72), '-Y', [(0, .075), (.17, .075)], RU, 10) for i in range(4)]; line_pipe([(11.55, y-.60, 1.72), (12.96, y-.60, 1.72), (13.06, y-.60, 1.80), (13.06, y-.60, 3.35)], .085, RU, 10, .14, 1.1); near() and spun_at((13.06, y-.60, 3.30), 'Z', [(0, .10), (.08, .10), (.08, .07)], RU, 10)
    if near(): [spun_at((11.7+.36*i, y+.40, 1.45), 'Y', [(0, .06), (.14, .06), (.14, 0)], DK, 8) for i in range(4)]; line_pipe([(11.6, y-.46, 1.25), (12.3, y-.50, 1.32), (13.1, y-.46, 1.15)], .025, RU2, 6, .1); bx(12.1, 12.55, y-.60, y-.40, .98, 1.34, G_, 184, ''); bx(11.62, 11.95, y-.58, y-.40, .95, 1.22, RU, 185, ''); spun_at((12.85, y-.42, 1.18), '-Y', [(0, .13), (.20, .13), (.22, 0)], DK2, 12)
    # The radiator and its fan.
    spun_at((13.28, y, 1.50), 'X', [(0, .09), (.24, .09), (.24, 0)], DK, 10); far() or [bar(DK2.on(1.4), (13.46, y+.06*math.cos(a), 1.50+.06*math.sin(a)), (13.46, y+.46*math.cos(a), 1.50+.46*math.sin(a)), .05, .14) for a in (math.tau*(i+.3)/5 for i in range(5))]
    x0, x1 = 13.62, 13.84; bx(x0, x1, y-.66, y+.66, .56, .74, B_, 186, ''); bx(x0, x1, y-.66, y+.66, 2.12, 2.36, B_, 187, ''); [bx(x0, x1, y+s*.62-.05, y+s*.62+.05, .7, 2.15, B_, 188, '') for s in (-1, 1)]; block(x0+.03, x1-.03, y-.58, y+.58, .72, 2.14, DK3.on(1.1)); n = lod(22, 11, 0)
    [rod(coat(STEEL).on(.5), (x1-.02, y-.55+1.1*(i+.5)/n, .74), (x1-.02, y-.55+1.1*(i+.5)/n, 2.12), .016, .02) for i in range(n)]; far() or (spun_at((x0+.11, y, 2.36), 'Z', [(0, .09), (.09, .09), (.10, 0)], RU, 10), line_pipe([(x0+.05, y+.3, 2.20), (13.30, y+.24, 2.12), (13.05, y+.2, 2.05)], .05, RUB, 8, .12, 1.2))
def brick_(x0, x1, y0, y1, z0, z1, seed, skip='', v=1.): salt.bricks(x0, x1, y0, y1, z0, z1, seed, skip, (((11.6, 3.9, 1.9), 1.0, .5),), v)
def furnace1():
    """The heating furnace of old brick, docked to the opening between the right-hand columns; bars slide over rollers onto the bed."""
    x0, x1, y0, y1 = 10.62, 12.62, 3.95, 5.95; brick_(x0+.12, x1, y0, y1, T, 2.72, 190, 'W', 1.15)
    for a, b, z0, z1 in ((y0, 4.45, T, 2.72), (5.45, y1, T, 2.72), (4.45, 5.45, T, 1.98), (4.45, 5.45, 2.56, 2.72)): brick_(x0, x0+.12, a, b, z0, z1, 191, 'EN' if b < y1 else 'E', 1.1)
    glow([(x0+.10, 5.45, 1.98), (x0+.10, 4.45, 1.98), (x0+.10, 4.45, 2.56), (x0+.10, 5.45, 2.56)], 1, .95); glow([(x0, 4.45, 1.982), (x0+.10, 4.45, 1.982), (x0+.10, 5.45, 1.982), (x0, 5.45, 1.982)], 2, .8)
    [bx(x-.05, x+.05, y-.05, y+.05, T, 2.76, RU, 192, '') for x in (x0+.02, x1-.02) for y in (y0-.02, y1+.02)]; [bar(RU.on(1.1), (x0, y0-.05, z), (x1, y0-.05, z), .05, .11) for z in (.75, 2.62)]; [bar(RU.on(1.1), (x1+.03, y0, z), (x1+.03, y1, z), .05, .11) for z in (.75, 2.62)]; far() or [bar(RU.on(1.1), (x0, y1+.05, z), (x1, y1+.05, z), .05, .11) for z in (.75, 2.62)]
    # A stoking door in the south side, a hood of patched sheets, a short stovepipe.
    bx(11.22, 12.06, y0-.10, y0+.02, 1.10, 1.86, DK2, 193, ''); glow([(11.34, y0-.105, 1.22), (11.94, y0-.105, 1.22), (11.94, y0-.105, 1.72), (11.34, y0-.105, 1.72)], 2, .9); near() and [bar(DK.on(1.2), (11.34+.12*i, y0-.12, 1.22), (11.34+.12*i, y0-.12, 1.72), .03) for i in range(1, 5)]
    L = [(x0-.06, y0-.06), (x1+.06, y0-.06), (x1+.06, y1+.06), (x0-.06, y1+.06)]; cx, cy = (x0+x1)/2+.1, (y0+y1)/2; H = [(cx-.30, cy-.30), (cx+.30, cy-.30), (cx+.30, cy+.30), (cx-.30, cy+.30)]; c = V((cx, cy, 2.9))
    for i in range(4): p, q, r, s = V((*L[i], 2.86)), V((*L[(i+1) % 4], 2.86)), V((*H[(i+1) % 4], 3.55)), V((*H[i], 3.55)); wall4((p-UP*.14, q-UP*.14, q, p), DK2, 194+i, c, .7); wall4((p, q, r, s), (RU, TINP, RU2, TINP)[i], 198+i, c, .8); far() or rod(DK2.on(1.2), p, s, .06); near() and row(p.lerp(s, .5), q.lerp(r, .5), 5, (q-p).cross(s-p).normalized(), .05, RU2)
    bx(cx-.34, cx+.34, cy-.34, cy+.34, 3.52, 3.60, DK2, 202, ''); spun_at((cx, cy, 3.45), 'Z', [(0, .30), (.14, .22), (2.05, .20)], RU, 18, 3, 1.1); far() or [spun_at((cx, cy, z), 'Z', [(0, .20), (0, .245), (.07, .245), (.07, .20)], DK2, 18, 4, 1.2) for z in (4.1, 5.2)]; far() or [bar(RU.on(1.), (cx+.17*a, cy+.17*b, 5.45), (cx+.17*a, cy+.17*b, 5.86), .03) for a, b in SQUARE]; spun_at((cx, cy, 5.70), 'Z', [(0, .40), (.03, .40), (.24, .03), (.24, 0)], RU, 18, 5, 1.1)
    # The way of the bars.
    [bar(RU.on(1.1), (7.6, y, 2.06), (x0+.02, y, 2.06), .09, .13) for y in (4.40, 5.50)]; [steel_at((8.05+.42*i, 4.44, 2.045), 'Y', [(0, .055), (1.02, .055)], .6, 10) for i in range(0, 6, lod(1, 1, 2))]; [bx(x-.05, x+.05, y-.05, y+.05, T, 2.0, DK2, 201, '') for x in (10.42,) for y in (4.40, 5.50)]
    x = 9.05
    with here(x, 4.95, 2.095): [ember_(-.62, .62, q-.11, q+.11, 0, .20, 1, .95) for q in (-.18, .16)]
def mould1():
    """The rubber press: a steam-heated mould for lorry and tractor tyres, once the end of a boiler, in the open between two posts of channel iron."""
    B_, G_, C_, O_ = P1(); R_ = MR; footing(MX-1.55, MX+1.55, MY-1.45, MY+1.45, T, .38)
    with here(MX, MY): spun([(.38, R_*.78), (.60, R_*.78), (.60, R_), (1.62, R_), (1.62, R_+.12), (1.80, R_+.12), (1.80, R_-.16), (1.55, R_-.34), (1.55, 0)], C_, 44, 210, 1.05); far() or [spun([(z, R_-.005), (z, R_+.045), (z+.10, R_+.045), (z+.10, R_-.005)], RU, 44, 211, 1.) for z in (.70, 1.18)]; near() and gran.bolts(1.80, R_, 34, .10, RU.on(1.2)); near() and [rivets([(polar(R_+.002, math.tau*i/30, z), polar(1, math.tau*i/30), polar(1, math.tau*i/30+math.pi/2)) for i in range(30)], .05, RU) for z in (.95, 1.45)]
    far() or [plate_on([V((MX+math.cos(a+s*.16)*(R_+.01), MY+math.sin(a+s*.16)*(R_+.01), z)) for s, z in ((-1, .84), (1, .84), (1, 1.14), (-1, 1.14))], f, 212+i, .03, .3, .05, RU) for i, (a, f) in enumerate(((-2.1, B_), (-1.1, RU2), (-.2, G_)))]
    tyre_(MX, MY, 1.62, 1.12, .62)
    # Posts, cross beam and the screw jack that lifts the lid.
    for s in (-1, 1): x = MX+s*1.60; bx(x-.10, x+.10, MY-.24, MY+.24, T, 5.35, RU if s < 0 else DK2, 220+s, 'B', .8); far() or [bx(x-.13, x+.13, MY+t*.24-.03, MY+t*.24+.03, T, 5.38, DK2, 222, '') for t in (-1, 1)]; near() and [row((x+s*.10, MY+t*.13, .6), (x+s*.10, MY+t*.13, 5.2), 12, (s, 0, 0), .05, RU2) for t in (-1, 1)]; [bar(RU.on(1.1), (x, MY+t*.95, .20), (x, MY+t*.2, 1.9), .13, .12) for t in ((-1, 1) if s > 0 else (1,))]
    for t in (-1, 1): bx(MX-1.70, MX+1.70, MY+t*.24-.07, MY+t*.24+.07, 4.86, 5.36, G_, 224+t, '', .8); near() and row((MX-1.6, MY+t*.315, 4.98), (MX+1.6, MY+t*.315, 4.98), 9, (0, t, 0), .055, RU); near() and row((MX-1.6, MY+t*.315, 5.24), (MX+1.6, MY+t*.315, 5.24), 9, (0, t, 0), .055, RU)
    spun_at((MX, MY, 4.78), 'Z', [(0, .16), (0, .32), (.62, .32), (.66, .42), (.78, .42), (.86, .30), (1.30, .30), (1.36, .20), (1.36, 0)], DK2, 24, 226, 1.25); far() or [bar(DK.on(1.5), (MX+.36*math.cos(a), MY+.36*math.sin(a), 5.44), (MX+.36*math.cos(a), MY+.36*math.sin(a), 5.70), .06) for a in (math.tau*(i+.5)/6 for i in range(6))]
    # Steam comes from a coil in the furnace.
    y = MY-MR; line_pipe([(12.58, 4.66, 1.05), (MX, 4.66, 1.05), (MX, y+.04, 1.05)], .07, RU2, 10, .14); far() or (ring_of((12.67, 4.66, 1.05), 'X', .07, .06, .07, DK2, 12), ring_of((MX, y-.05, 1.05), 'Y', .07, .06, .07, DK2, 12), ring_of((13.45, 4.66, 1.05), 'X', .07, .05, .06, DK2, 12), bx(13.40, 13.50, 4.60, 4.72, T, 1.0, DK2, 227, '')); near() and (bar(DK2.on(1.2), (13.45, 4.66, 1.14), (13.45, 4.66, 1.30), .05), wheel_((13.45, 4.66, 1.28), .13, RU, 4, .03))
def lid1():
    """The lid of the mould, drawn from its lower edge; it is lifted off the tyre."""
    f = worn('5e7374', .76); R_ = MR; spun([(0, .55), (0, R_-.16), (0, R_+.12), (.18, R_+.12), (.18, R_), (.72, R_), (.98, R_*.80), (1.12, R_*.45), (1.16, .40), (1.34, .40), (1.34, .20)], f, 44, 230, 1.02); faces(PLATE, [polar(R_-.1, -math.tau*i/20, .002) for i in range(20)], [tuple(range(20))], False, [[.05, .045, .04]]*20); near() and gran.bolts(.18, R_+.05, 34, .10, RU.on(1.2)); far() or spun([(.66, R_-.005), (.66, R_+.04), (.74, R_+.04), (.74, R_-.005)], RU, 44, 231, 1.)
    steel_at((0, 0, 0), 'Z', [(1.30, .15), (2.40, .15)], .85, 16); far() or [bar(DK2.on(1.2), polar(R_-.02, a, .30), polar(R_+.125, a, .30), .34, .20) for a in (0, math.pi)]
    far() or [bar(RU.on(1.1), polar(.95, a, .82), polar(.36, a, 1.26), .10, .10) for a in (math.tau*(i+.5)/6 for i in range(6))]
def tyre_(x, y, z, R_=.60, w=.30, turn=0., lean=None):
    """A black tyre with tread blocks on its rim."""
    m = lean or Matrix.Identity(4); n = lod(26, 16, 10)
    with placed(Matrix.Translation(V((x, y, z))) @ m):
        f = RUB; spun([(w*.10, R_*.56), (0, R_*.62), (0, R_*.86), (w*.16, R_*.97), (w*.84, R_*.97), (w, R_*.86), (w, R_*.62), (w*.90, R_*.56), (w*.10, R_*.56)], f, n, 240, 1.0, False)
        if near(): k = round(R_*38); m_ = f.on(1.25); [g.hexa(m_, [polar(R_*q, a+x_*.36*math.tau/k+(.35 if h_ > .5 else -.35)*math.tau/k*(1 if q else 1), w*(h_+.17*y_)) for q in (.94, 1.0) for x_, y_ in SQUARE]) for a in (math.tau*i/k for i in range(k)) for h_ in (.28, .72)]; [spun([(w+.001, R_*q), (w+.012, R_*(q+.012)), (w+.001, R_*(q+.03))], f, n, 241, 1.7, False) for q in (.68, .78)]
def tyres1():
    e = random.Random(5)
    for x, y, k in ((13.30, 3.62, 3), (14.40, 3.55, 4)): [tyre_(x+e.uniform(-.03, .03), y+e.uniform(-.03, .03), T+.31*i, .60, .30) for i in range(k)]
    tyre_(15.32, 4.05, T, .58, .28); a = Matrix.Rotation(math.radians(72), 4, 'X'); tyre_(15.30, 3.20, T+.60, .60, .28, 0, a) if not far() else None
def bolts1():
    """The bolt maker: a small crank machine that heads bolts from rod, and what it has made."""
    B_, G_, C_, O_ = P1(); body(10.72, 12.42, 6.62, 7.86, .10, [(T, 0), (.42, 0), (.46, .10), (1.28, .10), (1.34, .02), (1.46, .02)], DK2, 250, (), True, .8); body(11.30, 12.20, 6.80, 7.70, .08, [(1.46, 0), (2.46, 0), (2.66, .16)], C_, 251, (), True, .8); body(10.82, 11.22, 6.92, 7.58, .06, [(1.46, 0), (1.92, 0), (2.0, .06)], B_, 252, (), True, .8); far() or steel_at((11.05, 7.25, 1.76), 'X', [(0, .10), (.35, .10)], .7, 10)
    near() and [row((11.36, 6.785, z), (12.14, 6.785, z), 4, (0, -1, 0), .05, RU) for z in (1.56, 2.38)]; spun_at((11.75, 6.80, 2.05), '-Y', [(-.02, .16), (.10, .16), (.10, .08)], RU, 14); far() or steel_at((9.9+.72, 7.25, 1.76), 'X', [(-.10, .035), (.42, .035)], .7, 8)
    for x, y, f in ((14.75, 1.55, B_), (15.42, 1.95, RU)):
        with here(x, y): spun([(T, .30), (.45, .30), (.46, .315), (.50, .315), (.51, .30), (.80, .30), (.81, .315), (.85, .315), (.86, .30), (1.12, .30), (1.14, .315), (1.17, .30), (1.12, .27), (1.04, .27)], f, 22, 253, 1.05); spun([(1.04, .275), (1.04, 0)], DK, 16, 1, 1.3, False)
        if near(): e = random.Random(round(x*9)); [bar(coat(STEEL).on(e.uniform(.4, .75)), p, p+V((e.uniform(-.09, .09), e.uniform(-.09, .09), .05)), .035) for p in (V((x+e.uniform(-.17, .17), y+e.uniform(-.17, .17), 1.06)) for _ in range(38))]
    [timber(10.62, 12.42, y-.07, y+.07, T, .27, 'x') for y in (6.28, 6.46)] if False else None
def crank1():
    """The bolt maker's flywheel; local z runs north."""
    spun([(-.09, .56), (-.09, .70), (.09, .70), (.09, .56), (-.09, .56)], RU2, 30, 1, 1., False); spoked(.10, .58, .09, 5, .13, .10, RU2, .9); spun([(-.13, 0), (-.13, .14), (.13, .14), (.13, .08), (.30, .08)], DK2, 12, 2, 1.3, False)
def grade1():
    draws = [yard1, line1, columns1, bed1, chute1, crown1, ladder1, belt_p, engine1, furnace1, mould1, tyres1, bolts1]; X = (1, 0, 0)
    moving = [('PressWheel', (PX, PY, ZW), None, wheel1), ('PressRam', (PX, PY, RAM1), None, ram1), ('PressPiece', (PX, PY, 2.37), None, piece1), ('PressShaft', (PX, PY, ZS), X, shaft1), ('PressPulley', (PULX, PY, ZS), X, lambda: pulley(RPU, .24)), ('PressEngine', tuple(ENG), X, lambda: pulley(REN, .24)), ('PressMould', (MX, MY, MZ), None, lid1), ('PressCrank', (11.75, 6.50, 2.05), (0, 1, 0), crank1)]
    return draws, moving, {'Port_goods_in': (0, LINEY, EDGE), 'Port_goods_out': (16., LINEY, EDGE)}


# ------------------------------------------------------------------ the great press of grades 2 to 4
X0, X1, Y0, Y1 = .3, 10.3, 1.1, 9.9                           # 10 x 8.8 m of the 16 x 10
CW, CD, YR, FOOT = 2.4, 2.5, 6.3, 8.25                        # width and depth of the front columns, where the rear ones begin, the end of their inner feet
ZC, ZT = {2: 8.0, 3: 9.0, 4: 9.4}, {2: 10.3, 3: 11.6, 4: 12.7}   # foot and head of the crown
RAMZ, BEDZ, DIEZ = 3.70, 1.85, 2.45
def strip_(q, f, t=.07, gap=.42, s=.055, k=1., rv=None):
    """A flat iron bar on a wall with one row of rivets."""
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); o = [p+n*t for p in q]; m = f.on(k); faces(m, q+o, [(4, 5, 6, 7), *((i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4))])
    if near(): a, b = ((o[0]+o[1])/2, (o[3]+o[2])/2) if (o[3]-o[0]).length > (o[1]-o[0]).length else ((o[0]+o[3])/2, (o[1]+o[2])/2); row(a, b, max(1, round((b-a).length/gap)), n, s, rv or f, 1.5 if rv is None else 1.1)
def giant(M, R, k, zc, top=False):
    """Bed, four columns, the feet that stand astride the conveyor."""
    k2 = min(k, .3); footing(X0-.14, X1+.14, Y0-.14, 8.36, T, .42)
    body(X0, X1, Y0, 7.40, k, [(.42, 0), (BEDZ-.12, 0), (BEDZ, .10)], M, 301, (), True, .5); body(X0-.05, X1+.05, Y0-.05, 7.45, k, [(.42, 0), (.86, 0), (.92, .05)], R, 302, (), False, .4)
    for a, b in ((X0, X0+CW), (X1-CW, X1)):
        q = round(a*7); d = max(0., k-.12); body(a, b, Y0, Y0+CD, k, [(BEDZ-.1, 0), (zc+.05-.095*top, 0)], M, 310+q, (), top, .5); body(a+.02, b-.02, YR+.02, FOOT, k2, [(T, 0), (2.70, 0)], R, 320+q, (), False, .5); bx(a+d, b-d, 9.60, Y1-.02, T, 2.70, R, 330+q, 'BT')
        body(a-.05, b+.05, YR-.05, Y1+.05, k, [(2.62, 0), (2.98, 0), (3.04, .05)], R, 340+q, (), True, .4); L = gran.outline(a-.05, b+.05, YR-.05, Y1+.05, k, 2.625, 0); faces(R.m, L, [tuple(range(8))[::-1]], False, [lin(GUN, .35)]*8); body(a, b, YR, Y1, k, [(3.0, 0), (zc+.05-.095*top, 0)], M, 350+q, (), top, .5)
def crown_(M, k, zc, zt, back=0., top=True):
    j = body(X0-.10, X1+.10, Y0-.12, Y1, k, [(zc, 0), (zt-.06, 0), (zt, .06)], M, 361, (), top, .5); faces(COAT, [V((p.x, p.y, zc+.004)) for p in j[0]], [tuple(range(8))[::-1]], False, [lin(GUN, .4)]*8); return j
def bolster(R, S_):
    """What lies on the bed: the bolster with slots, the lower die."""
    body(PX-2.0, PX+2.0, PY-1.95, PY+1.75, .10, [(BEDZ, 0), (2.18, 0), (2.24, .05)], R, 371, (), True, .5); [bx(PX-1.72+.70*i, PX-1.16+.70*i, PY-1.78, PY+1.6, 2.23, DIEZ, S_, 372+i, '') for i in range(5)]; near() and [spun_at((PX+a*1.86, PY+b, 2.24), 'Z', [(0, .09), (.09, .09), (.09, .05), (.16, .05), (.16, 0)], S_, 6, 1, 1.4) for a in (-1, 1) for b in (-1.5, -.5, .5, 1.4)]
def guides(R, zc):
    """Four steel ways between bed and crown on which the ram slides."""
    for s in (-1, 1):
        for y in (PY-1.15, PY+1.15): x = PX+s*2.36; bx(x-.10, x+.10, y-.42, y+.42, BEDZ, zc+.02, R, 380, 'BT'); far() or [bar(coat(STEEL).on(.85), (x-s*.11, y+t*.24, BEDZ+.02), (x-s*.11, y+t*.24, zc), .05, .16) for t in (-1, 1)]
def ram_(M, S_, k, zc, trim):
    """The ram with its upper die below and the screw above, drawn from the die's foot."""
    body(-2.02, 2.02, -2.0, 2.0, k, [(.62, 0), (3.0, 0), (3.36, .34)], M, 391, (), True, .5); body(-1.78, 1.78, -1.76, 1.76, k*.6, [(0, .10), (.08, 0), (.62, 0)], S_, 392, (), False, .4); faces(S_.m, [V((x*1.66, y*1.64, .002)) for x, y in SQUARE], [(3, 2, 1, 0)], False, [lin(GUN, .5)]*4)
    body(-2.06, 2.06, -2.04, 2.04, k, [(1.78, 0), (2.04, 0)], trim, 393, (), False, .3); spun([(3.30, 1.25), (3.46, 1.22), (3.62, 1.05), (3.62, .8)], S_, 34, 5, 1.1, False); [bx(*sorted((s*2.00, s*2.18)), y-.40, y+.40, z, z+.62, S_, 394, '') for s in (-1, 1) for y in (-1.15, 1.15) for z in (.75, 2.2)] if not far() else None
    near() and [rivets([((x, -2.0, z), (0, -1, 0), (1, 0, 0)) for x in (-1.75+.35*i for i in range(11))], .05, S_, 1.6) for z in (.78, 1.62, 2.20, 2.86)]; thread(3.6, zc+.9-RAMZ, .80, S_, .30)
def chute_(R):
    a, b = 1.80, .93; y0, y1 = 7.46, 8.50; [steel_at((PX-1.75, y0+(y1-y0)*(i+.5)/7, a+(b-a)*(i+.5)/7), 'X', [(0, .058), (3.5, .058)], .95, 12) for i in range(lod(7, 7, 3))]; [bar(R.on(1.1), (PX+s*1.80, y0-.06, a), (PX+s*1.80, y1, b), .10, .20) for s in (-1, 1)]
def deck_plate(k, zt, f, m=.10):
    L = gran.outline(X0-.10+m, X1+.10-m, Y0-.12+m, Y1-m, k, zt+.006, 0); wall4_top(L, f)
def wall4_top(L, f, k=.86, seed=3):
    """A flat top or floor: plates of about 2.4 m side by side, cut to the outline `L`, which runs against the clock."""
    L = [V(p) for p in L]; z = L[0].z; x0, x1, y0, y1 = min(p.x for p in L), max(p.x for p in L), min(p.y for p in L), max(p.y for p in L); nx, ny = (1, 1) if far() else (max(1, round((x1-x0)/2.4)), max(1, round((y1-y0)/2.4))); m = SALVAGE if G == 1 else PLATES
    def clip(Q, a, b):
        out = []; d = lambda p: (b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x)
        for p, q in zip(Q, Q[1:]+Q[:1]):
            if d(p) >= -1e-9: out.append(p)
            if (d(p) >= -1e-9) != (d(q) >= -1e-9): out.append(p.lerp(q, d(p)/(d(p)-d(q))))
        return out
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = x0+(x1-x0)*i/nx, x0+(x1-x0)*(i+1)/nx, y0+(y1-y0)*j/ny, y0+(y1-y0)*(j+1)/ny; Q = [V((a, c, z)), V((b, c, z)), V((b, d, z)), V((a, d, z))]
            for p, q in zip(L, L[1:]+L[:1]): Q = clip(Q, p, q) if (q-p).length > 1e-6 and len(Q) > 2 else Q
            Q = [p for n, p in enumerate(Q) if (p-Q[n-1]).length > 1e-5]
            if len(Q) < 3: continue
            _, _, U, W = skin.mapped(b-a, d-c, f.row, seed+7*i+13*j, True); v = k*random.Random(seed+i+9*j).uniform(.92, 1.05); t = [min(1., x*v) for x in f.plate]; faces(m, Q, [tuple(range(len(Q)))], False, [t]*len(Q), [(U[0]+(U[1]-U[0])*(p.x-a)/(b-a), W[0]+(W[1]-W[0])*(p.y-c)/(d-c)) for p in Q])
def body(x0, x1, y0, y1, cut, levels, f, seed=1, skip=(), top=True, edge=.45, k=1.):
    """The Rolling Mill's body with cut corners, with a floor of plates for its top."""
    if getattr(f, 'row', None) is None: return mill.body(x0, x1, y0, y1, cut, levels, f, seed, skip, top, edge, k)
    rows = mill.body(x0, x1, y0, y1, cut, levels, f, seed, skip, False, edge, k); top and wall4_top(rows[-1], f, .95*k, seed); return rows
def ring_wheel(R_, h, n, spokes=8):
    """The gear ring on top of the screw, drawn from its foot."""
    f = enamel('77736d', .62, .5); gear(R_-.05, R_+.10, R_-.50, n, 0, h, 0, '625f5a', 'a09b92', COAT); spun([(h, R_-.50), (0, R_-.50)], f, 60, 3, .75, False)
    if not far():
        for i in range(spokes): a = math.tau*(i+.3)/spokes; u, w = polar(1, a), polar(1, a+math.pi/2); [g.hexa(f.on(v), [u*r+w*(q*x_)+UP*(h*.5+t*y_) for r, q in ((.6, w0), (R_-.46, w1)) for x_, y_ in SQUARE]) for w0, w1, t, v in ((.09, .07, h*.42, .8), (.27, .21, .06, 1.), )]
    else: spoked(.6, R_-.48, h*.6, spokes, .5, .4, f)
def cap_(z, f, S_):
    """The dark hub and the hexagon on the screw's end."""
    spun([(-.10, .95), (z, .95), (z+.10, .85), (z+.34, .85), (z+.40, .78), (z+.40, 0)], f, 36, 4, 1.05, False); spun([(z+.40, .58), (z+.88, .58), (z+.94, .52), (z+.94, 0)], S_, 6, 5, 1.1, False); near() and gran.bolts(z+.405, .69, 16, .08, S_.on(1.4))
def piece_(): ember_(-1.32, 1.32, -1.38, 1.30, 0, .33)
def hinge_box(x0, x1, y0, y1, z0, z1, f, seed, doors=1):
    """A switch cabinet: a pale case with doors, a slot of louvres and a handle on each."""
    bx(x0, x1, y0, y1, z0, z1, f, seed, 'B'); w = (x1-x0)/doors
    if far(): return
    for i in range(doors): a, b = x0+w*i+.03, x0+w*(i+1)-.03; plate_on(wall('S', y0, a, b, z0+.06, z1-.05), f, seed+i, .02, 9., .02, None, 1.05); louvre((a+.1, y0-.02), (b-.1, y0-.02), z1-.42, z1-.16, 3); near() and bar(coat(GUN).on(1.), (b-.09, y0-.045, z0+.45), (b-.09, y0-.045, z0+.62), .03)


# ------------------------------------------------------------------ grade 2: riveted plate in the blue-grey of Assembly G2, machinery in the open
def P2(): return enamel('717e83', .70, 1.), enamel('818e93', .78, .9), enamel('43474a', .72, .9), enamel('85847f', .74, .5), enamel('c3bfb2', .88, .5)      # frame, covers, ribs, bare iron, pale cases
RR2, BAR2 = 3.05, (4.35, 2.62)
def yard2(): yard_p(.78)
def line2(): conveyor(COAT, GUN, 1.05); L = [(11.55, 12.25, .50), (13.2, 13.9, .44), (14.7, 15.25, .30)]; [salt.plank(a, b, LINEY-.32, LINEY+.32, .795, .80+h, 'x', .8) if False else bx(a, b, LINEY-.32, LINEY+.32, .79, .80+h, enamel('9a8a70', .7, .3), 401, '') for a, b, h in L]; far() or [bar(coat(GUN).on(1.), (a+(b-a)*t, LINEY-.33, .82+h), (a+(b-a)*t, LINEY+.33, .82+h), .06, .02) for a, b, h in L for t in (.25, .75)]
def frame2():
    M, C, R, S_, W_ = P2(); zc = ZC[2]; giant(M, R, .10, zc); conv = 2.98
    for a, b in ((X0, X0+CW), (X1-CW, X1)):
        for side, at_, L, z0 in (('S', Y0, (a, b), .92), ('N', Y1, (a, b), 3.04)):
            [strip_(wall(side, at_, u-.12, u+.12, z0, zc), R) for u in (a+.16, b-.16)]; [strip_(wall(side, at_, a+.28, b-.28, z-.10, z+.10), R, .05, .5) for z in ((BEDZ+.02, 5.0, zc-.62) if side == 'S' else (5.4, zc-.62))]
            [plate_on(wall(side, at_, a+.38, b-.38, c, d), C, 410+round(a+c*3), .04, .40, .05, R) for c, d in (((2.12, 4.76), (5.24, zc-.86)) if side == 'S' else ((3.2, 5.18), (5.62, zc-.86)))]
        # The sides that look into the mouth and through the press.
        o, i = ('W', 'E') if a < 5 else ('E', 'W')
        for side, x in ((o, a if a < 5 else b), (i, b if a < 5 else a)):
            for y0, y1, z0 in ((Y0, Y0+CD, .92 if side == o else BEDZ), (YR, Y1, 3.04)):
                [strip_(wall(side, x, u-.12, u+.12, z0, zc), R) for u in (y0+.15, y1-.15)]
                if side == o: [strip_(wall(side, x, y0+.27, y1-.27, z-.10, z+.10), R, .05, .5) for z in (5.0, zc-.62)]; [plate_on(wall(side, x, y0+.42, y1-.42, c, d), C, 430+round(y0*3+c), .04, .42, .05, R) for c, d in ((max(z0+1.1, 2.1) if y0 < 3 else 3.25, 4.78), (5.24, zc-.86))]
    # Bed: bolted plates to the front, dark lids to the sides; corner plates under the crown.
    [plate_on(wall('S', Y0, a, b, 1.0, 1.66), C, 450+i, .035, .3, .045, R) for i, (a, b) in enumerate(((2.86, 4.42), (4.52, 6.08), (6.18, 7.74)))]; [plate_on(wall(s, x, a, b, .98, 1.64), C if a > 5 else R, 455, .035, .3, .045, R) for s, x in (('W', X0), ('E', X1)) for a, b in ((3.8, 4.95), (5.05, 6.2))]
    for s, x in ((1, X0+CW), (-1, X1-CW)):
        for y in (Y0+.16, Y1-.30): gusset((x, y, zc), s, 'X', 1.25, .14, R)
    for x in (X0+.10, X1-.24): gusset((x, Y0+CD, zc), 1, 'Y', 1.15, .14, R); gusset((x, YR, zc), -1, 'Y', 1.15, .14, R)
def gusset(p, s, d, L, t, f):
    """A corner plate between a column and the crown, L long both ways, with a row of bolts along the column."""
    p = V(p); u = V((s, 0, 0)) if d == 'X' else V((0, s, 0)); w = V((0, 1, 0)) if d == 'X' else V((1, 0, 0)); Q = [p-u*.02+UP*.02, p+u*L+UP*.02, p+u*L-UP*.12, p+u*.12-UP*L, p-u*.02-UP*L]; m = f.on(1.); P_ = [q+w*h for h in (0, t) for q in Q]; n = 5; F_ = [tuple(range(n)), tuple(range(2*n-1, n-1, -1)), *((i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n))]
    ok = (P_[1]-P_[0]).cross(P_[2]-P_[0]).dot(w) < 0; faces(m, P_, F_ if ok else [q[::-1] for q in F_]); near() and [row(p+u*.16-UP*.15+w*h, p+u*.16-UP*(L-.1)+w*h, 5, w*o, .05, f, 1.6) for h, o in ((0, -1), (t, 1))]
def crown2():
    M, C, R, S_, W_ = P2(); zc, zt = ZC[2], ZT[2]; crown_(M, .10, zc, zt); a, b, c, d = X0-.10, X1+.10, Y0-.12, Y1
    for side, at_, lo, hi, posts, plates, vents in (('S', c, a, b, (a+.13, 2.86, 7.74, b-.13), ((3.08, 5.22), (5.38, 7.52)), ((.78, 2.42), (8.18, 9.82))), ('N', d, a, b, (a+.13, 2.86, 7.74, b-.13), ((3.08, 5.22), (5.38, 7.52)), ((.78, 2.42), (8.18, 9.82))), ('E', b, c, d, (c+.13, 3.86, 7.0, d-.13), ((4.08, 6.78),), ((1.42, 3.36), (7.46, 9.36))), ('W', a, c, d, (c+.13, 3.86, 7.0, d-.13), ((4.08, 6.78),), ((1.42, 3.36), (7.46, 9.36)))):
        [strip_(wall(side, at_, lo-.02, hi+.02, z, z+.24), R, .085) for z in (zc, zt-.27)]; [strip_(wall(side, at_, u-.13, u+.13, zc+.24, zt-.27), R, .07) for u in posts]; [plate_on(wall(side, at_, u, v, zc+.38, zt-.42), C, 470+round(u*3), .04, .40, .055, R) for u, v in plates]
        for u, v in vents: plate_on(wall(side, at_, u-.1, v+.1, zc+.40, zt-.42), R, 480, .03, .45, .04, R, .8); p, q = {'S': ((u, at_-.03), (v, at_-.03)), 'N': ((v, at_+.03), (u, at_+.03)), 'E': ((at_+.03, u), (at_+.03, v)), 'W': ((at_-.03, v), (at_-.03, u))}[side]; vent(p, q, zc+.52, zt-.55, 9)
    deck_plate(.10, zt, enamel('6d7274', .66, .9))
    # Its deck: sheets with joints, tie rods in the corners, the yellow rail.
    far() or [rod(R.on(.8), p, q, .03, .012) for p, q in ([((a+.1, y, zt+.004), (b-.1, y, zt+.004)) for y in (3.2, 5.5, 7.8)]+[((x, c+.1, zt+.004), (x, d-.1, zt+.004)) for x in (2.8, 5.3, 7.8)])]
    far() or [spun_at((x, y, zt), 'Z', [(0, .34), (.24, .34), (.24, .18), (.46, .18), (.50, .10), (.50, 0)], R, 6, 7, 1.3) for x in (X0+.42, X1-.42) for y in (Y0+.42, Y1-.42) if not (x < 3 and y < 3)]
    A_ = [V(p) for p in ((a+.08, c+.08, zt), (b-.08, c+.08, zt), (b-.08, d-.08, zt), (a+.08, d-.08, zt))]; fence([(1.80, c+.08, zt), A_[1], A_[2], A_[3], A_[0], (1.20, c+.08, zt)]); ladder((1.26, .80, 0), (1.74, .80, 0), T, zt+1.10, YELLOW, COAT); far() or [bar(coat(YELLOW).on(.9), (1.5+s*.24, .80, z), (1.5+s*.24, y, z), .05) for s in (-1, 1) for z, y in ((2.0, Y0), (4.6, Y0), (7.2, Y0), (zt-.4, c), (zt+1.06, c+.08))]
def drives2():
    """Two motors on the crown, each behind a gearbox whose small wheel turns the ring; the cooler, the white duct."""
    M, C, R, S_, W_ = P2(); zt = ZT[2]; N_ = enamel('3a4249', .66, .5); spun_at((PX, PY, zt), 'Z', [(0, 1.45), (.34, 1.45), (.40, 1.38), (.40, .7)], R, 44, 8, 1.)
    for s in (-1, 1):
        f = lambda u: PX+s*u; X = lambda u, v: sorted((f(u), f(v))); Y_ = lambda u, v: sorted((PY+s*u, PY+s*v)); bx(*X(2.95, 4.95), *Y_(-.85, 3.62), zt, zt+.16, R, 490, 'B'); bx(*X(4.20, 4.88), *Y_(-.78, .62), zt+.16, zt+1.52, N_, 491, 'B'); body(*X(2.74, 4.96), *Y_(-.86, .70), .22, [(zt+1.46, 0), (zt+2.20, 0), (zt+2.48, .28)], N_, 492, (), True, .5); L = gran.outline(*X(2.74, 4.96), *Y_(-.86, .70), .22, zt+1.465, 0); faces(COAT, L, [tuple(range(8))[::-1]], False, [lin(GUN, .5)]*8)
        near() and [row((X(2.74, 4.96)[0]+.3, PY+s*o, zt+z), (X(2.74, 4.96)[1]-.3, PY+s*o, zt+z), 7, (0, s*n, 0), .055, S_) for o, n in ((-.86, -1),) for z in (1.60, 2.10)]
        bx(*X(3.52, 4.56), *Y_(1.10, 3.30), zt+.16, zt+.86, R, 493, 'B'); ribbed_motor((f(4.04), PY+s*.68, zt+1.55), (0, s, 0), .78, 2.42, NAVY); lug((f(3.94), PY+s*2.0, zt+2.42)) if False else lug((f(3.84), PY-s*.08, zt+2.47)); near() and lug((f(4.04), PY+s*2.75, zt+2.35))
    cooler(7.72, 1.42, zt, W_, R)
    w = enamel('c4c0b4', .86, .4); line_pipe([(1.30, 8.75, zt-.02), (1.30, 8.75, zt+1.15), (3.05, 8.75, zt+1.15), (3.05, 8.75, zt-.02)], .29, w, 16, .42); far() or [ring_of(p, d, .29, .09, .06, w, 20, .9) for p, d in (((1.30, 8.75, zt+.05), 'Z'), ((3.05, 8.75, zt+.05), 'Z'), ((1.30, 8.75, zt+.70), 'Z'), ((3.05, 8.75, zt+.70), 'Z'), ((2.17, 8.75, zt+1.15), 'X'))]
def cooler(x, y, z, W_, R):
    """A pale cooler with a fan on top, 1.74 x 1.5 m."""
    bx(x, x+1.74, y, y+1.50, z, z+.10, R, 494, 'B'); body(x+.12, x+1.62, y+.12, y+1.38, .06, [(z+.10, 0), (z+.98, 0), (z+1.02, .04)], W_, 495, (), True, .5); fan_ring(x+.87, y+.75, z+.98, .46); vent((x+.27, y+.12), (x+1.47, y+.12), z+.30, z+.84, 5); vent((x+1.62, y+.28), (x+1.62, y+1.22), z+.30, z+.84, 5)
    with here(x+.87, y+.75, z+.98): fan_blades(.44)()
def pinion_(r, h, n=14):
    def draw(): gear(r-.06, r+.07, .10, n, 0, h, math.pi/n, '625f5a', 'a09b92', COAT); spun([(-.30, .13), (h+.20, .13)], coat(STEEL), 12, 1, .9, False)
    return draw
def wheel2(): M, C, R, S_, W_ = P2(); ring_wheel(RR2, .80, 84); cap_(.80, enamel('34383b', .70, .5), enamel('4a4e50', .74, .5))
def bed2(): M, C, R, S_, W_ = P2(); bolster(R, S_); guides(R, ZC[2]); chute_(R)
def ram2(): M, C, R, S_, W_ = P2(); ram_(R, enamel('585c5e', .8, .3), .10, ZC[2], S_)
def front2():
    """Four switch cabinets before the bed, a short ladder, the driver's cabin on the right-hand column."""
    M, C, R, S_, W_ = P2(); bx(2.96, 5.60, .34, .92, T, .32, R, 500, 'B'); hinge_box(3.0, 5.56, .40, .88, .32, 1.52, W_, 501, 4)
    ladder((7.12, .92, 0), (7.60, .92, 0), T, 2.75, YELLOW, COAT); far() or [bar(coat(YELLOW).on(.9), (7.36+s*.24, .92, z), (7.36+s*.24, 1.12, z), .05) for s in (-1, 1) for z in (.9, 1.7)]
    cabin_(8.02, 10.16, .26, 1.10, 3.45, 5.55, M, R); [bar(R.on(1.), (x, Y0, 2.55), (x, .42, 3.38), .11, .13) for x in (8.25, 9.93)]
def cabin_(x0, x1, y0, y1, z0, z1, f, R, roof=None):
    """The driver's cabin: a riveted sill, glass on three sides, a sloping roof. Its back is the press's column."""
    zw = z0+.95; zr = z1-.18; bx(x0-.04, x1+.04, y0-.03, y1, z0-.12, z0+.06, R, 510, ''); bx(x0, x1, y0, y1, z0+.06, zw, f, 511, 'BNT'); tint(1., GUN2); faces(COAT, [(x0+.02, y0+.02, z0+.5), (x1-.02, y0+.02, z0+.5), (x1-.02, y1, z0+.5), (x0+.02, y1, z0+.5)], [(0, 1, 2, 3)]); near() and [row((x0+.1, y0, z), (x1-.1, y0, z), 9, (0, -1, 0), .045, R, 1.2) for z in (z0+.16, zw-.12)]
    for i, (p, q) in enumerate((((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)))): p, q = V((*p, 0)), V((*q, 0)); pane((p+UP*zw, q+UP*zw, q+UP*zr, p+UP*zr), (.15+.2*i, .22, .16)); [rod(R.on(1.1), p+UP*z, q+UP*z, .09, .09) for z in (zw, zr)]; n = 3 if i == 1 else 1; [bar(R.on(1.1), p.lerp(q, j/n)+UP*zw, p.lerp(q, j/n)+UP*zr, .085) for j in range(n+1)]
    Q = [(y0-.20, zr+.02), (y1, zr+.22), (y1, zr+.36), (y0-.20, zr+.14)]; faces_x(Q, x0-.14, x1+.14, roof or R, 1.05)
    far() or (bx(x0+.25, x1-.25, y0+.01, y0+.40, zw-.10, zw+.10, coat(GUN2), 512, ''), near() and [box(coat(('c9a23a', '3f7f86', 'b9b6ab')[i % 3]).on(1.1), (x0+.4+.2*i, y0+.22, zw+.12), (.07, .07, .05)) for i in range(7)], bx((x0+x1)/2-.2, (x0+x1)/2+.2, y1-.18, y1, zw-.2, zw+.55, coat(GUN), 513, ''))
def heater2():
    """The bar heater, docked to the opening: a bar inside a thick copper coil goes straight onto the bed."""
    M, C, R, S_, W_ = P2(); y, z = BAR2; bx(10.62, 13.10, 3.74, 4.96, T, 1.72, M, 520, 'B'); bx(10.58, 13.14, 3.70, 5.0, T, .40, R, 521, 'B'); bx(10.56, 13.16, 3.68, 5.02, 1.70, 1.84, R, 522, ''); [strip_(wall('S', 3.74, u-.08, u+.08, .40, 1.70), R, .05, .3) for u in (10.74, 11.86, 12.98)]; [plate_on(wall('S', 3.74, a, b, .54, 1.56), C, 523, .03, .3, .045, R) for a, b in ((10.92, 11.70), (12.02, 12.80))]; plate_on(wall('E', 13.10, 3.95, 4.75, .54, 1.56), C, 524, .03, .3, .045, R)
    f = Paint(ZINC, lin('c98a5a', 1.25), .4); n = lod(10, 7, 4); [torus_((10.98+1.78*i/(n-1), y, z), 'X', .47, lod(.078, .10, .18), f, lod(24, 14, 9), lod(6, 5, 4)) for i in range(n)]; far() or [line_pipe([(x, y+.45, z), (x, 4.90, z-.25), (x, 4.90, 1.84)], .06, f, 8, .12) for x in (10.98, 12.76)]
    far() or [bar(coat('b9ae93').on(1.), (10.74, y+a, z+b), (12.98, y+a, z+b), .07) for a, b in ((-.42, .33), (.42, .33), (-.42, -.33), (.42, -.33))]
    far() or [steel_at((x, y-.35, 2.35), 'Y', [(0, .07), (.70, .07)], .8, 12) for x in (10.72, 13.0)]
    for x in (10.72, 13.0): bx(x-.08, x+.08, y-.56, y+.56, 1.84, 2.28, R, 525, 'B'); [bx(x-.08, x+.08, *sorted((y+s*.34, y+s*.56)), 2.28, 3.10, R, 526, '') for s in (-1, 1)]; bx(x-.08, x+.08, y-.56, y+.56, 3.06, 3.24, R, 527, '')
    with spot((8.55, y, z), 'X'): n = lod(14, 10, 6); L = 4.85; P_ = [polar(.20, math.tau*i/n+.2, h) for h in (0, L) for i in range(n)]; faces(HOT, P_, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], False, [[1.]*3]*(2*n), [((.1+.8*(i % n)/n)/6, .05+.4*(i//n)) for i in range(2*n)]); [glow([polar(.20, math.tau*i/n+.2, h) for i in ((0, 1, n//2, n//2+1) if h else (n//2+1, n//2, 1, 0))], 1) for h in (0, L)]; faces(HOT, [polar(.20, math.tau*i/n+.2, L) for i in range(n)], [tuple(range(n))], False, [[1.]*3]*n, [(.08, .2)]*n)
    [bx(x-.07, x+.07, y-.42, y+.42, BEDZ, z-.22, R, 528, 'B') for x in (8.75, 9.75)]
def rubber2():
    """The press for rubber: six heated plates between two riveted yokes on four rods, oil in rubber hoses, a cylinder on top; old air bottles beside it."""
    M, C, R, S_, W_ = P2(); x0, x1, y0, y1 = 12.42, 15.12, 5.50, 7.86; xm, ym = (x0+x1)/2, (y0+y1)/2
    for c, d in ((T, 1.32), (5.02, 6.04)):
        body(x0, x1, y0, y1, .06, [(c, 0), (d, 0)], M, 530, (), True, .5); [bx(x0-.05, x1+.05, y0-.05, y1+.05, z, z+.13, R, 531, 'B' if z < .3 else '') for z in (c, d-.09)]; [plate_on(wall('S', y0, a, b, c+.24, d-.18), C, 532, .035, .3, .05, R) for a, b in ((x0+.2, xm-.08), (xm+.08, x1-.2))]; plate_on(wall('E', x1, y0+.2, y1-.2, c+.24, d-.18), C, 533, .035, .35, .05, R); plate_on(wall('N', y1, x0+.2, x1-.2, c+.24, d-.18), C, 534, .035, .4, .05, R)
        if c > 1: faces(COAT, [V((x, y, c+.002)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0)], False, [lin(GUN, .5)]*4)
    for x in (x0+.24, x1-.24):
        for y in (y0+.24, y1-.24): steel_at((x, y, 1.32), 'Z', [(0, .135), (3.74, .135)], .85, 16); spun_at((x, y, 6.08), 'Z', [(0, .24), (.20, .24), (.20, .14), (.34, .14), (.36, .08), (.36, 0)], S_, 8, 5, 1.05)
    spun_at((xm, ym, 1.32), 'Z', [(0, .80), (.12, .80), (.12, .60), (.42, .60), (.42, 0)], S_, 30, 6); spun_at((xm, ym, 6.06), 'Z', [(0, .92), (.12, .92), (.12, .74), (.80, .74), (.88, .66), (.88, 0)], S_, 34, 7, 1.05); near() and spun_at((xm, ym, 6.95), 'Z', [(-.02, 0), (0, 0)], S_, 6); near() and [box(R.on(1.2), (xm+.58*math.cos(a), ym+.58*math.sin(a), 6.965), (.10, .10, .07)) for a in (math.tau*i/10 for i in range(10))]
    for i in range(6):
        z = 1.76+.56*i; bx(x0+.42, x1-.42, y0+.05, y1-.05, z, z+.17, R, 540+i, '', .5, 1.15); i < 5 and bx(x0+.58, x1-.58, y0+.16, y1-.16, z+.17, z+.26, coat('26282a'), 541, ''); near() and row((x0+.55, y0+.05, z+.085), (x1-.55, y0+.05, z+.085), 5, (0, -1, 0), .04, S_)
        y = y1-.62-.24*(i % 3); far() or line_pipe([(x1-.44, y, z+.09), (x1+.18, y, z+.05), (x1+.30, y, 1.9+.14*i), (x1+.30, y, 1.0), (x1+.02, y, 1.0)], .045, coat('232526'), 8, .15)
    # Bottles that keep the air for ram and brakes.
    bx(10.78, 11.82, 5.24, 8.20, T, .50, R, 550, 'B')
    for y in (5.74, 6.72, 7.70): spun_at((11.30, y, .50), 'Z', [(0, .38), (3.55, .38), (3.85, .32), (4.02, .20), (4.06, .11), (4.22, .11)], W_, 24, round(y*3), 1.02); [ring_of((11.30, y, z), 'Z', .38, .12, .03, R, 24) for z in (1.6, 3.3)]
    line_pipe([(11.30, 5.74, 4.70), (11.30, 7.70, 4.70)], .07, 'steel'); far() or [ring_of((11.30, y, 4.70), 'Y', .07, .16, .05, R, 12) for y in (5.74, 6.72, 7.70)]; line_pipe([(11.30, 7.20, 4.70), (11.30, 7.20, 5.60), (10.32, 7.20, 5.60)], .10, 'steel', bend=.22); far() or ring_of((10.40, 7.20, 5.60), 'X', .10, .08, .10, R, 16)
def punch2():
    """The punch line for magnetic cores: the coil on its cradle, straightening rolls, the punch, stacks of cores."""
    M, C, R, S_, W_ = P2(); cx, y, cz = 14.78, 1.90, 1.62; ro, ri = 1.10, .42; pr = lambda s: [p for r_ in [ri+(ro-ri)*i/lod(9, 4, 1) for i in range(lod(9, 4, 1))] for p in ((.0, r_), (s*.012, r_+.012))]
    steel_at((cx, y-.55, cz), 'Y', [*pr(1), (0, ro-.02), (.02, ro), (1.08, ro), (1.10, ro-.02), *[(1.10-a, b) for a, b in pr(1)[::-1]]], 1.0, lod(52, 30, 16)); spun_at((cx, y-.92, cz), 'Y', [(0, 0), (0, .20), (.30, .20), (.30, .40), (1.54, .40), (1.54, .20), (1.84, .20), (1.84, 0)], R, 22, 8, 1.1)
    for y_ in (y-.86, y+.68): faces_y([(cx-.72, T), (cx+.72, T), (cx+.20, cz+.12), (cx+.10, cz+.22), (cx-.10, cz+.22), (cx-.20, cz+.12)], y_, y_+.18, M); near() and [row((cx+s*.62, y_, .35), (cx+s*.2, y_, cz-.1), 5, (0, -1, 0), .045, R) for s in (-1, 1)]
    bx(12.94, 13.46, 1.38, 2.42, T, 1.62, R, 560, 'B'); [steel_at((13.04+.16*i, 1.36, 1.77+.11*(i % 2)), 'Y', [(0, .065), (1.08, .065)], .9, 12) for i in range(3)] if not far() else None; [bx(12.94, 13.46, 1.38+q, 1.46+q, 1.62, 2.0, R, 561, '') for q in (0, .96)] if not far() else None
    tint(1., STEEL); a, b = V((13.785, 0, 1.14)), V((13.44, 0, 1.87)); [faces(STAINLESS, [V((p.x, y0_, p.z)) for p, y0_ in ((a, 1.45), (b, 1.45), (b, 2.35), (a, 2.35))], [f]) for f in ((0, 1, 2, 3), (3, 2, 1, 0))]; far() or (block(12.6, 13.46, 1.45, 2.35, 1.835, 1.855, STAINLESS), bx(12.60, 12.66, 1.36, 2.44, 1.74, 1.98, R, 5601, ''))
    x0, x1, y0, y1 = 10.72, 12.62, .92, 2.82; body(x0, x1, y0, y1, .06, [(T, 0), (1.62, 0)], M, 562, (), True, .5); bx(x0-.05, x1+.05, y0-.05, y1+.05, T, .46, R, 563, 'B'); [bx(a, a+.44, y0, y1, 1.62, 2.86, M, 564, 'BT') for a in (x0, x1-.44)]; body(x0, x1, y0, y1, .06, [(2.82, 0), (3.84, 0)], M, 565, (), True, .5); [bx(x0-.05, x1+.05, y0-.05, y1+.05, z, z+.12, R, 566, '') for z in (1.54, 2.80, 3.78)]
    [plate_on(wall('S', y0, x0+.18, x1-.18, c, d), C, 567, .035, .32, .05, R) for c, d in ((.60, 1.42), (3.04, 3.68))]; [plate_on(wall('E', x1, y0+.18, y1-.18, c, d), C, 568, .035, .32, .05, R) for c, d in ((.60, 1.42), (3.04, 3.68))]; bx(x0+.44, x1-.44, y1-.30, y1, 1.62, 2.86, R, 569, 'BT', .4, .7); bx(x0+.42, x1-.42, y0+.24, y1-.32, 1.62, 1.82, S_, 570, 'B')
    bx(11.0, 11.96, 1.95, 2.45, 3.88, 3.98, R, 571, 'B'); ribbed_motor((11.0, 2.2, 4.32), 'X', .33, .80, NAVY); spun_at((11.0, 2.2, 4.32), '-X', [(0, .20), (.14, .20), (.14, 0)], R, 14) if not far() else None
    # Finished cores on a pallet.
    for a in (3.42, 3.98, 4.50): bx(13.72, 15.62, a, a+.12, T, .27, enamel('8f7d62', .6, .2), 572, 'B')
    bx(13.70, 15.64, 3.38, 4.66, .27, .34, enamel('9a876a', .62, .2), 573, 'B')
    for i in range(3): x = 13.80+.60*i; h = .84+.10*(i % 2); f = enamel('6f7375', .7, .1); [bx(x, x+.52, a, b, .34, h, f, 574+i, 'B') for a, b in ((3.50, 3.70), (3.90, 4.12), (4.32, 4.54))]; bx(x, x+.14, 3.69, 4.33, .34, h, f, 575, 'B'); far() or [bar(coat('b8894a').on(1.), (x-.01, y_, .34+(h-.34)/2), (x+.53, y_, .34+(h-.34)/2), .23, .03) for y_ in (3.6, 4.43)]
def faces_y(Q, y0, y1, f, k=1.):
    """A flat sheet cut to an outline of (x, z), from y0 to y1."""
    n = len(Q); P_ = [V((x, y, z)) for y in (y0, y1) for x, z in Q]; m = f.on(k); faces(m, P_, [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], False, None, [(p.x*f.uv, p.z*f.uv) for p in P_])
def upper2():
    """What the punch drives into the strip, drawn from its foot."""
    M, C, R, S_, W_ = P2(); bx(-.48, .48, -.60, .52, .16, 1.0, S_, 580, ''); bx(-.36, .36, -.46, .40, 0, .18, R, 581, ''); near() and row((-.4, -.60, .60), (.4, -.60, .60), 4, (0, -1, 0), .05, R)
HOIST2 = (13.35, 3.10, 7.18)
def beam2():
    """The yellow beam of the hoist on two dark brackets at the press's right-hand columns."""
    M, C, R, S_, W_ = P2(); x, z = 13.35, 7.45; w = X1
    for y in (2.35, 7.35):
        bx(w+.02, w+.16, y-.32, y+.32, 5.75, 8.0 if y > 3 else 7.98, R, 590, ''); near() and rivets([((w+.16, y+a, h), (1, 0, 0), (0, 1, 0)) for a in (-.22, .22) for h in (5.9, 6.4, 6.9, 7.4, 7.85)], .075, S_, 1.2); ibar((w+.10, y, z+.39), (x+.34, y, z+.39), .34, .24, R, 1.1); ibar((w+.12, y, 5.98), (w+2.0, y, z+.22), .20, .18, R, 1.05)
    f = coat('c9971f'); ibar((x, .72, z), (x, 8.12, z), .46, .32, f, 1., .06); far() or [bx(x-.17, x+.17, a, a+.05, z-.23, z+.23, f, 591, '') for a in (.70, 8.09)]
def hoist2():
    """The hoist with a ring of steel on its hook, drawn under the beam."""
    R = P2()[2]; o = coat('c9772b'); bx(-.26, .26, -.40, .40, -.42, -.20, o, 595, ''); far() or [spun_at((s*.10, y, .10), 'X', [(-.04, 0), (-.04, .09), (.04, .09), (.04, 0)], R, 12) for s in (-1, 1) for y in (-.28, .28)]; far() or [bx(s*.19-.02, s*.19+.02, -.34, .34, -.26, .16, o, 596, '') for s in (-1, 1)]
    spun_at((0, -.50, -.62), 'Y', [(0, 0), (0, .20), (.04, .24), (.70, .24), (.74, .20), (.74, .16), (1.02, .16), (1.02, 0)], o, 20, 5, 1.05); d = coat('2a2c2d'); [rod(d.on(1.), (s*.08, 0, -.7), (s*.06, 0, -2.75), lod(.028, .05, .10)) for s in lod((-1, 1), (-1, 1), (0,))]; body(-.16, .16, -.13, .13, .04, [(-3.10, .04), (-3.02, 0), (-2.78, 0), (-2.70, .05)], coat('c9971f'), 597, (), True); far() or bar(R.on(1.4), (0, 0, -3.28), (0, 0, -3.05), .07)
    zc = -4.30; steel_at((0, -.42, zc), 'Y', [(0, .20), (0, .48), (.84, .48), (.84, .20), (0, .20)], .95, lod(32, 20, 12)); steel_at((0, -.60, zc), 'Y', [(0, 0), (0, .07), (1.20, .07), (1.20, 0)], .8, 10); far() or [rod(d.on(1.), (0, s*.55, zc+.03), (0, s*.04, -3.24), .035) for s in (-1, 1)]
def grade2():
    zt = ZT[2]; draws = [yard2, line2, frame2, crown2, drives2, bed2, front2, heater2, rubber2, punch2, beam2]
    moving = [('PressWheel', (PX, PY, zt+.46), None, wheel2), ('PressRam', (PX, PY, RAMZ), None, ram2), ('PressPiece', (PX, PY, DIEZ), None, piece_), *((f'PressPinion{i+1}', (PX+s*(RR2+.55), PY, zt+.46), None, pinion_(.52, .84)) for i, s in enumerate((-1, 1))), ('PressPunch', (11.67, 1.95, 2.00), None, upper2), ('PressHoist', HOIST2, None, hoist2)]
    return draws, moving, {'Port_goods_in': (0, LINEY, EDGE), 'Port_goods_out': (16., LINEY, EDGE)}


# ------------------------------------------------------------------ grade 3: a grey frame under white covers
def P3(): return enamel('75736e', .68, .85), enamel('c9c2b4', .86, .6), enamel('3b3f43', .66, .6), enamel('8c8a85', .78, .45), enamel('cfcabd', .90, .5)      # frame, covers, bands, cast iron, bottles
CUT3, R3, SIX3 = .35, 3.6, (13.2, 2.65, 2.95)
def yard3(): yard_p(.80, .965)
def crates(L, f):
    for i, (a, b, h) in enumerate(L): bx(a, b, LINEY-.36, LINEY+.36, .79, .80+h, f, 601+i, ''); far() or [bar(coat(GUN).on(1.), (a+(b-a)*t, LINEY-.37, .80+h/2), (a+(b-a)*t, LINEY+.37, .80+h/2), .05, h+.03) for t in (.2, .8)]
def line3(): conveyor(COAT, GUN, 1.05); crates([(11.4, 12.2, .62), (13.2, 14.0, .62)], P3()[1])
def cover3(side, at, a, b, c, d, seed): M, W_, R, S_, B_ = P3(); t = .05 if side == 'N' and at > 9.5 else .085; plate_on(wall(side, at, a, b, c, d), W_, seed, t, .40, .05 if t < .06 else .075, R)
def frame3():
    M, W_, R, S_, B_ = P3(); zc = ZC[3]; k = CUT3; giant(M, R, k, zc)
    for a, b in ((X0, X0+CW), (X1-CW, X1)):
        for y0, y1, cut in ((Y0, Y0+CD, k), (YR, Y1, k)): body(a-.05, b+.05, y0-.05, y1+.05, cut, [(8.38, 0), (8.62, 0), (8.67, .05)], R, 610, (), True, .4); L = gran.outline(a-.05, b+.05, y0-.05, y1+.05, cut, 8.38, 0); faces(R.m, L, [tuple(range(8))[::-1]], False, [lin(GUN, .4)]*8)
        [cover3('S', Y0, a+.42, b-.42, c, d, 620+i) for i, (c, d) in enumerate(((2.05, 3.30), (3.52, 5.72), (5.94, 8.18)) if a < 5 else ((2.05, 3.18), (6.12, 8.18)))]; [cover3('N', Y1, a+.42, b-.42, c, d, 630+i) for i, (c, d) in enumerate(((3.25, 5.5), (5.72, 8.18)))]
        side, x = ('W', a) if a < 5 else ('E', b); [cover3(side, x, Y0+.47, Y0+2.03, c, d, 640+i) for i, (c, d) in enumerate(((2.05, 4.28), (6.0, 8.18)))]; [cover3(side, x, 6.78, 9.42, c, d, 650+i) for i, (c, d) in enumerate(((3.25, 5.0), (6.5, 8.18)))]
        for c, d, z0, z1 in ((Y0+.45, Y0+2.05, 4.50, 5.78), (6.80, 9.40, 5.22, 6.28)): o = .03 if a > 5 else -.03; plate_on(wall(side, x, c, d, z0, z1), R, 660, .03, 9., .04); vent(*(((x+o, c+.08), (x+o, d-.08)) if a > 5 else ((x+o, d-.08), (x+o, c+.08))), z0+.08, z1-.08, 8)
    [plate_on(wall('S', Y0, a, b, 1.02, 1.62), M, 670+i, .045, .5, .05, R, .9) for i, (a, b) in enumerate(((2.95, 4.40), (4.55, 6.05), (6.20, 7.65)))]; [plate_on(wall(s, x, a, b, 1.0, 1.62), M, 675, .045, .5, .05, R, .9) for s, x in (('W', X0), ('E', X1)) for a, b in ((3.75, 4.92), (5.05, 6.2))]
    for sg, x in ((1, X0+CW), (-1, X1-CW)):
        for y in (Y0+.42, Y1-.62): gusset((x, y, zc), sg, 'X', 1.25, .16, R)
    for x in (X0+.42, X1-.58): gusset((x, Y0+CD, zc), 1, 'Y', 1.1, .16, R); gusset((x, YR, zc), -1, 'Y', 1.1, .16, R)
def hoop3(z0, z1, f, o=.05):
    """A dark band round the crown."""
    a, b, c, d = X0-.10-o, X1+.10+o, Y0-.12-o, Y1+o; body(a, b, c, d, CUT3, [(z0, 0), (z1, 0)], f, 680, (), True, .4); L = gran.outline(a, b, c, d, CUT3, z0, 0); faces(f.m, L, [tuple(range(8))[::-1]], False, [lin(GUN, .4)]*8)
def crown3():
    M, W_, R, S_, B_ = P3(); zc, zt = ZC[3], ZT[3]; crown_(M, CUT3, zc, zt); hoop3(zc-.02, zc+.20, R); hoop3(zt-.26, zt-.05, R); a, b, c, d = X0-.10, X1+.10, Y0-.12, Y1
    for side, at_ in (('S', c), ('N', d)): [cover3(side, at_, u, v, zc+.34, zt-.38, 690+i) for i, (u, v) in enumerate(((.68, 2.68), (3.10, 5.22), (5.38, 7.50), (7.92, 9.92)))]; [strip_(wall(side, at_, x-.12, x+.12, zc+.2, zt-.26), R) for x in (2.89, 7.71)]
    for side, at_, o in (('E', b, 1), ('W', a, -1)): [cover3(side, at_, u, v, zc+.34, zt-.38, 700+i) for i, (u, v) in enumerate(((1.46, 3.48), (7.52, 9.50)))]; [strip_(wall(side, at_, y-.12, y+.12, zc+.2, zt-.26), R) for y in (3.70, 7.30)]; plate_on(wall(side, at_, 3.90, 7.10, zc+.34, zt-.38), R, 705, .03, 9., .04); p, q = (at_+o*.03, 4.0), (at_+o*.03, 7.0); vent(*((p, q) if o > 0 else (q, p)), zc+.44, zt-.48, 11)
    deck_plate(CUT3, zt, enamel('676562', .66, .9)); far() or [rod(R.on(.8), p, q, .03, .012) for p, q in ([((a+.1, y, zt+.004), (b-.1, y, zt+.004)) for y in (1.9, 9.1)]+[((x, c+.1, zt+.004), (x, d-.1, zt+.004)) for x in (1.8, 8.8)])]
    k = CUT3; a, b, c, d = a+.10, b-.10, c+.10, d-.10; P_ = [(a+k, c), (b-k, c), (b, c+k), (b, d-k), (b-k, d), (a+k, d), (a, d-k), (a, c+k)]; rail3([V((*p, zt)) for p in P_], coat(GUN2))
def rail3(P_, f):
    """A dark rail all the way round; owner, 28 December 2026: no ladders at grades 3 and 4."""
    for p, q in zip(P_, P_[1:]+P_[:1]): k = max(1, round((q-p).length/lod(1.45, 1.45, 2.9))); m = f.on(1.); [rod(m, p.lerp(q, i/k), p.lerp(q, i/k)+UP*1.08, lod(.055, .06, .09)) for i in range(k)]; [rod(m, p+UP*h, q+UP*h, lod(.055, .06, .09)) for h in lod((1.06, .56), (1.06, .56), (1.06,))]; far() or bar(m, p+UP*.05, q+UP*.05, .025, .10)
def drum3():
    """The drum over the turning ring: a grey tub, bars all round, a roof of twelve white plates between grey ribs."""
    M, W_, R, S_, B_ = P3(); zt = ZT[3]; z1, z2, zd = zt+.75, zt+1.95, zt+2.75; r_ = R3
    with here(PX, PY):
        n = lod(72, 48, 24); spun([(zt, r_), (z1, r_), (z1, r_-.16), (zt+.52, r_-.16), (zt+.52, 0)], M, n, 710, 1.); spun([(zt, r_+.07), (zt+.22, r_+.07), (zt+.22, r_)], R, n, 711, 1.1); spun([(z1-.15, r_+.05), (z1, r_+.05), (z1, r_-.02)], R, n, 712, 1.1); near() and rivets([(polar(r_+.002, math.tau*i/48, zt+.42), polar(1, math.tau*i/48), polar(1, math.tau*i/48+math.pi/2)) for i in range(48)], .06, R)
        for i in range(lod(72, 36, 12)):
            a = math.tau*i/lod(72, 36, 12); big = i % lod(6, 3, 1) == 0; p, q = polar(r_-.06, a, z1-.05), polar(r_-.06, a, z2+.04); bar(S_.on(1.), p, q, .24, .20) if big else (rod(R.on(.9), p, q, .075) if near() else bar(R.on(.9), p, q, .08))
        spun([(z2, r_-.14), (z2-.02, r_+.09), (z2+.18, r_+.09), (z2+.18, r_)], R, n, 713, 1.1); top_ = lambda q: z2+.32+(r_+.02-q)/(r_-1.23)*(zd-z2-.32)
        for i in range(12):
            a0, a1 = math.tau*i/12, math.tau*(i+1)/12; am = (a0+a1)/2; k = lod(6, 3, 2); A_ = [a0+(a1-a0)*j/k for j in range(k+1)]; e = random.Random(i+5); v = e.uniform(.93, 1.05); cols = lod(5, 3, 2); P_, K, U = [], [], []
            for j, a in enumerate(A_):
                for u in range(cols): q = r_+.04+(1.22-r_-.04)*u/(cols-1); P_.append(polar(q, a, top_(min(q, r_+.02)))); w = max(0., .22*(1-u/(cols-1))**2*e.uniform(.2, 1.4)+.10*(j in (0, k))*e.random()); K.append([min(1., x) for x in blend(W_.on(1.) and [b_*v for b_ in W_.base], lin('6b4a36', .62), min(.5, w))]); U.append((P_[-1].x*.25+i*.13, P_[-1].y*.25))
            faces(COAT, P_, [(j*cols+u, (j+1)*cols+u, (j+1)*cols+u+1, j*cols+u+1) for j in range(k) for u in range(cols-1)], False, K, U); far() or bar(S_.on(.95), polar(r_+.06, a0, z2+.36), polar(1.15, a0, zd+.05), .15, .12)
            if near(): u = polar(1, a0+math.pi/2); [box(R.on(1.1), polar(q, a0, top_(q)+.03)+u*t, (.085, .085, .06)) for q in (3.35, 2.55, 1.75) for t in (-.19, .19)]
        spun([(z2+.17, r_+.04), (z2+.33, r_+.04)], W_, n, 714, .95, False); spun([(zd-.06, 1.26), (zd+.30, 1.26), (zd+.36, 1.20), (zd+.36, 0)], S_, 48, 715); near() and gran.bolts(zd+.36, 1.0, 14, .12, R.on(1.2)); spun([(zd+.36, .72), (zd+.90, .72), (zd+.97, .65), (zd+.97, 0)], S_, 6, 716, 1.05)
    for x, y in MOT3: u = V((x-PX, y-PY, 0)); d = u.length; o = V((PX, PY, zt+.20)); bar(R.on(1.15), o+u*((r_-.05)/d), o+u, .96, .40); far() or [bar(R.on(1.35), o+u*(q/d)-u.cross(UP).normalized()*.52+UP*.03, o+u*(q/d)+u.cross(UP).normalized()*.52+UP*.03, .10, .42) for q in (3.86, 4.30)]
    for i, (x, y) in enumerate(MOT3): spun_at((x, y, zt), 'Z', [(0, .80), (.12, .80), (.12, .68), (.34, .68)], R, 24, 717+i); ribbed_motor((x, y, zt+.30), 'Z', .56, 1.42, NAVY, False); spun_at((x, y, zt+1.70), 'Z', [(0, .66), (.24, .66), (.36, .50), (.38, 0)], R, 24, 718+i, 1.15); near() and rivets([((x+.72*math.cos(a), y+.72*math.sin(a), zt+.12), (0, 0, 1), (1, 0, 0)) for a in (math.tau*j/8 for j in range(8))], .07, S_)
MOT3 = [(PX+i*3.9, PY+j*3.35) for i in (-1, 1) for j in (-1, 1)]
def wheel3(): ring_wheel(R3-.42, 1.05, 84)
def bed3(): M, W_, R, S_, B_ = P3(); bolster(R, S_); guides(R, ZC[3]); chute_(R)
def ram3(): M, W_, R, S_, B_ = P3(); ram_(enamel('4b4f51', .74, .7), enamel('55595b', .8, .5), .30, ZC[3], S_)
def front3():
    """The driver's cabin on the right-hand column; the carriage of the loading arm on the bed."""
    M, W_, R, S_, B_ = P3(); cabin_(8.02, 10.16, .26, 1.10, 3.55, 5.72, W_, R, M); [bar(R.on(1.), (x, Y0, 2.65), (x, .42, 3.48), .11, .13) for x in (8.25, 9.93)]
    for y in (1.42, 2.36): bx(2.82, 7.78, y, y+.12, BEDZ-.01, BEDZ+.11, S_, 720, ''); far() or [bx(x-.1, x+.1, y-.08, y+.20, BEDZ-.01, BEDZ+.03, R, 721, '') for x in (3.1, 4.6, 6.1, 7.5)]
    bx(3.62, 5.18, 1.28, 2.62, BEDZ+.10, 2.22, R, 722, ''); bx(3.76, 5.04, 1.40, 2.50, 2.22, 3.18, M, 723, ''); plate_on(wall('S', 1.40, 3.88, 4.92, 2.32, 3.08), W_, 724, .05, .28, .05, R); [plate_on(wall(s, x, 1.52, 2.38, 2.32, 3.08), W_, 725, .05, .28, .05, R) for s, x in (('W', 3.76), ('E', 5.04))]; ribbed_motor((3.72, 1.95, 3.42), 'X', .20, .62, NAVY); far() or bx(3.78, 4.44, 1.80, 2.10, 3.17, 3.26, R, 726, '')
    spun_at((4.40, 2.50, 2.76), 'Y', [(-.02, .30), (.08, .30), (.08, .16)], R, 18)
def arm3():
    """The boom with its tongs, drawn from the carriage's front: it holds the piece and draws back before the stroke."""
    M, W_, R, S_, B_ = P3(); steel_at((0, -.75, 0), 'Y', [(0, 0), (0, .145), (1.72, .145)], .95, 14); bx(-.40, .40, .92, 1.12, -.17, .17, R, 727, ''); spun_at((0, .80, 0), 'Y', [(0, .15), (0, .22), (.14, .22), (.14, .15)], R, 16); [bar(R.on(1.1), (s*.32, 1.10, 0), (s*.27, 1.66, -.04), .10, .22) for s in (-1, 1)]; far() or [spun_at((s*.32, 1.08, -.20), 'Z', [(0, 0), (0, .07), (.40, .07), (.40, 0)], S_, 10) for s in (-1, 1)]
def heater3():
    M, W_, R, S_, B_ = P3(); x0, x1, y0, y1 = 10.62, 12.30, 5.06, 6.32; body(x0, x1, y0, y1, .16, [(T, 0), (3.10, 0), (3.26, .14)], M, 730); body(x0-.05, x1+.05, y0-.05, y1+.05, .16, [(T, 0), (.52, 0), (.56, .05)], R, 731); body(x0-.04, x1+.04, y0-.04, y1+.04, .16, [(2.92, 0), (3.10, 0)], R, 732)
    cover3('S', y0, x0+.24, x1-.24, .74, 2.76, 733); cover3('E', x1, y0+.22, y1-.22, .74, 2.76, 734); bx(X1+.04, x0+.05, 5.26, 6.12, 1.98, 2.86, R, 735, 'E'); [glow([(X1+.03, 5.98, 2.10), (X1+.03, 5.40, 2.10), (X1+.03, 5.40, 2.74), (X1+.03, 5.98, 2.74)], 1, .9)]
    [bx(8.72, X1+.05, y, y+.10, BEDZ, 2.12, R, 736, 'B') for y in (5.26, 6.02)]; [steel_at((8.92+.36*i, 5.34, 2.08), 'Y', [(0, .075), (.70, .075)], .8, 12) for i in range(lod(4, 4, 2))]
    with here(9.55, 5.69, 2.155): ember_(-.60, .60, -.20, .20, 0, .34, 1, .97)
def six_rams(c, R_, r_, M, dark, S_):
    """Six rams that close on one hot cube from all sides; hinge pins and lugs tie each to its four neighbours."""
    c = V(c); W6 = [V(q) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for u in W6:
        spun_at(c, u, [(R_*.165, r_*.26), (R_*.28, r_*.42), (R_*.40, r_*.62), (R_*.40, r_), (R_*.80, r_), (R_*.80, r_*1.10), (R_*.95, r_*1.10), (R_*.99, r_*1.0), (R_*.99, 0)], M, lod(34, 20, 10), 740, 1.02); far() or spun_at(c, u, [(R_*.56, r_-.005), (R_*.56, r_*1.06), (R_*.64, r_*1.06), (R_*.64, r_-.005)], dark, lod(34, 20, 10), 741, 1.1)
        if near():
            with spot(c, u): gran.bolts(R_*.99, r_*.80, 10, r_*.17, dark.on(1.2)); spun([(R_*.99, r_*.38), (R_*1.02, r_*.34), (R_*1.02, 0)], M, 18, 742, .9)
    for i, u in enumerate(W6):
        for v in W6[i+1:]:
            if abs(u.dot(v)) < .1: q = u.cross(v); p_ = c+(u+v)*(R_*.635); m = dark.on(1.25); rod(m, p_-q*(r_*.62), p_+q*(r_*.62), r_*.34); far() or [bar(M.on(.92), c+u*(R_*.62)+v*(r_*.80)+q*k, p_+q*k, r_*.26, r_*.40) for k in (-r_*.38, r_*.38)]; far() or bar(M.on(.92), c+v*(R_*.62)+u*(r_*.80), p_, r_*.30, r_*.40)
    h = R_*.17; glow_box(c, h)
def glow_box(c, h):
    with here(*c): ember_(-h, h, -h, h, -h, h, 1, 1.)
def cubic3():
    """The press with six rams that makes diamond from carbon, its hoses and the manifold they come from; four bottles of gas."""
    M, W_, R, S_, B_ = P3(); c = SIX3; body(11.86, 14.54, 1.32, 3.98, .20, [(T, 0), (.62, 0), (.68, .06)], R, 750); far() or [bar(R.on(1.2), (c[0]+i*1.05, c[1]+j*1.02, .66), (c[0]+i*.62, c[1]+j*.62, 2.30), .22, .22) for i in (-1, 1) for j in (-1, 1)]; spun_at((c[0], c[1], .66), 'Z', [(0, .95), (.12, .95), (.12, .84), (.40, .84)], R, 28, 751, 1.1); six_rams(c, 2.05, .77, S_, R, S_)
    x0, x1, yb = 10.66, 12.02, 6.56; bx(x0, x1, yb-.13, yb+.13, 3.34, 3.72, R, 752, ''); [bx(x-.07, x+.07, yb-.07, yb+.07, .5, 3.36, R, 753, 'BT') for x in (x0+.14, x1-.14)]; f = coat('222425')
    for i in range(5): a, b = -.52+.26*i, -.32+.16*i; y = c[1]+math.sqrt(.85**2-b*b)-.04; line_pipe([(c[0]+b, y, 4.62), (c[0]+b, y+.34, 4.78), (c[0]+(a+b)/2-.25, c[1]+1.75, 4.78), (11.34+a, 6.05, 4.34), (11.34+a, yb, 4.20), (11.34+a, yb, 3.70)], .052, f, 8, .30, 1.1); far() or (spun_at((11.34+a, yb, 3.72), 'Z', [(0, .10), (.12, .10), (.12, .06)], S_, 10), spun_at((c[0]+b, y-.03, 4.62), 'Y', [(0, .08), (.13, .08), (.13, .05)], R, 10))
    bx(10.55, 12.10, 6.40, 8.22, T, .50, R, 754, 'B')
    for x in (10.97, 11.68):
        for y in (7.02, 7.80): spun_at((x, y, .50), 'Z', [(0, .32), (5.0, .32), (5.30, .26), (5.46, .16), (5.50, .10), (5.72, .10)], B_, 22, round(x*7+y*3), 1.02); [ring_of((x, y, z), 'Z', .32, .11, .03, R, 20) for z in (2.0, 4.2)]
        line_pipe([(x, 7.02, 6.24), (x, 7.80, 6.24)], .065, 'steel')
    far() or [bar(R.on(1.), (11.32, 6.75, z+.05), (11.32, 8.08, z+.05), .10, .08) for z in (2.0, 4.2)]; line_pipe([(11.68, 7.41, 6.24), (10.97, 7.41, 6.24), (10.97, 7.41, 7.15), (X1+.02, 7.41, 7.15)], .105, 'steel', bend=.24); far() or ring_of((X1+.10, 7.41, 7.15), 'X', .105, .09, .10, R, 16)
FAN3 = (14.25, 6.74, 5.62)
def vacuum3():
    """The vacuum chamber for sealed windows and coated bolts: grey with white covers, a round door to the front, its pumps under one large fan."""
    M, W_, R, S_, B_ = P3(); x0, x1, y0, y1 = 12.72, 15.78, 5.20, 8.26; body(x0, x1, y0, y1, .42, [(T, 0), (4.20, 0), (4.66, .46)], M, 760); body(x0-.05, x1+.05, y0-.05, y1+.05, .42, [(T, 0), (.58, 0), (.63, .05)], R, 761); body(x0-.04, x1+.04, y0-.04, y1+.04, .42, [(4.02, 0), (4.20, 0), (4.24, .04)], R, 762)
    [cover3('E', x1, c, d, .84, 3.84, 763) for c, d in ((5.70, 6.68), (6.80, 7.78))]; cover3('N', y1, 13.22, 14.20, .84, 3.84, 764); plate_on(wall('N', y1, 14.32, 15.28, .84, 3.84), R, 765, .03, .5, .04); vent((15.22, y1+.03), (14.38, y1+.03), 1.0, 3.68, 10); [cover3('W', x0, c, d, .84, 3.84, 766) for c, d in ((6.75, 7.75),)]
    q = (14.25, y0, 2.35); spun_at(q, '-Y', [(-.02, 1.22), (.10, 1.22), (.10, 1.10), (.16, 1.12), (.28, 1.12), (.30, 1.06), (.36, .78), (.40, .40), (.40, 0)], S_, lod(44, 26, 14), 767, 1.05)
    if near(): [box(R.on(1.2), (q[0]+1.17*math.cos(a), y0-.13, q[2]+1.17*math.sin(a)), (.09, .08, .09)) for a in (math.tau*i/18 for i in range(18))]; [box(R.on(1.2), (q[0]+.94*math.cos(a), y0-.34, q[2]+.94*math.sin(a)), (.08, .06, .08)) for a in (math.tau*(i+.5)/12 for i in range(12))]
    bx(12.98, 13.24, y0-.34, y0+.02, 1.88, 2.82, R, 768, ''); far() or bar(R.on(1.1), (13.10, y0-.32, 2.35), (13.70, y0-.42, 2.35), .16, .12); wheel_((q[0], y0-.52, q[2]), .30, R, 5, .05) if near() else None; far() or spun_at((q[0], y0-.38, q[2]), '-Y', [(0, .07), (.18, .07), (.18, 0)], R, 10)
    x, y, z = FAN3; body(x-1.06, x+1.06, y-1.06, y+1.06, .22, [(4.64, 0), (5.62, 0), (5.68, .06)], R, 770); far() or plate_on(wall('S', y-1.06, x-.55, x+.55, 4.82, 5.46), R, 771, .04, 9., .05, None, 1.2); fan_ring(x, y, z, .88)
def grade3():
    zt = ZT[3]; draws = [yard3, line3, frame3, crown3, drum3, bed3, front3, heater3, cubic3, vacuum3]
    moving = [('PressWheel', (PX, PY, zt+.72), None, wheel3), ('PressRam', (PX, PY, RAMZ), None, ram3), ('PressPiece', (PX, PY, DIEZ), None, piece_), ('PressArm', (4.40, 2.50, 2.66), None, arm3), ('PressFan', FAN3, None, fan_blades(.86))]
    return draws, moving, {'Port_goods_in': (0, LINEY, EDGE), 'Port_goods_out': (16., LINEY, EDGE)}


# ------------------------------------------------------------------ grade 4: cut white shells, glass, two robots
def P4(): return enamel('cdc2b1', .75, .30), enamel('d2c9ba', .78, .22), enamel('33373a', .64, .15), enamel('a09f9b', .84, .3), enamel('b9b8b3', .90, .1)      # shells, covers, bands, bare steel, pale parts
ORANGE4 = 'cb470c'
CUT4, SKIRT, OVAL = .85, 1.05, (13.15, 6.75, 2.45, 3.75, .75, 5.25, 7.35)      # OVAL: its middle in x and z, half width, half height of its straight sides, thickness, from y to y
BOTS = ((3.45, 2.12, -.30), (7.15, 2.12, .30))                # x and y of the robots, and how far each looks aside towards the piece
def yard4(): yard_p(.84, .975)
def line4(): conveyor(COAT, GUN, 1.05); crates([(11.5, 12.3, .62), (13.4, 14.2, .62)], P4()[1])
def seam(p, q, out=None, side=None):
    """The joint of two shells; with `out` also the small bolts beside it, on the `side` where the shell goes on."""
    if not near(): return
    p, q = V(p), V(q); rod(coat('8a8071').on(.52), p, q, .020, .010); L = (q-p).length
    if out is not None and L > .3: o = V(out).normalized(); w = V(side).normalized()*.085; row(p+w+o*.004, q+w+o*.004, max(2, round(L/.52)), o, .042, coat('8b7a66'), .75)
def hatch(q, f, seed, t=.03): plate_on(q, f, seed, t, 9., .035, coat(GUN))
def frame4():
    M, W_, R, S_, B_ = P4(); zc = ZC[4]; k = CUT4; giant(M, R, k, zc, True)
    for a, b in ((X0, X0+CW), (X1-CW, X1)):
        for y0, y1 in ((Y0, Y0+CD), (YR, Y1)):
            for z0, z1, o in ((8.30, 8.66, .045), (2.20, 2.34, .035)) if y0 < 3 else ((8.30, 8.66, .045),): body(a-o, b+o, y0-o, y1+o, k, [(z0, 0), (z1, 0), (z1+.04, o)], R, 810, (), True, .3); L = gran.outline(a-o, b+o, y0-o, y1+o, k, z0, 0); faces(R.m, L, [tuple(range(8))[::-1]], False, [lin(GUN, .4)]*8)
            [[seam(p, q, (q-p).cross(UP), UP*w) for p, q in zip(L, L[1:]+L[:1])] for z, w in ((4.02, -1), (6.10, 1)) for L in (gran.outline(a-.004, b+.004, y0-.004, y1+.004, k, z, 0),)]
        # Dark strips on the front, tall vents on the outer sides and at the back, cable boxes.
        m = (a+b)/2; plate_on(wall('S', Y0, m-.26, m+.26, 2.62, 8.02), R, 820, .035, .6, .04, S_); side, x = ('W', a) if a < 5 else ('E', b); plate_on(wall('N', Y1, m-.30, m+.30, 3.5, 7.9), R, 821, .03, 9., .04); vent((m+.24, Y1+.03), (m-.24, Y1+.03), 3.6, 7.8, 18)
        for c, d, z0, z1 in ((Y0+k+.08, Y0+CD-k-.08, 2.62, 8.02), (YR+k+.12, Y1-k-.12, 3.5, 7.9)): o = .03 if a > 5 else -.03; plate_on(wall(side, x, c, d, z0, z1), R, 822, .03, 9., .04); vent(*(((x+o, c+.06), (x+o, d-.06)) if a > 5 else ((x+o, d-.06), (x+o, c+.06))), z0+.08, z1-.08, lod(20, 9, 1))
    [plate_on(wall('S', Y0, a, b, 1.02, 1.60), R, 830+i, .035, 9., .04) for i, (a, b) in enumerate(((3.02, 4.42), (4.60, 6.0), (6.18, 7.58)))]; [vent((a+.1, Y0-.035), (b-.1, Y0-.035), 1.1, 1.52, 3) for a, b in ((3.02, 4.42), (4.60, 6.0), (6.18, 7.58))]
    far() or [plate_on(wall('E', X1, a, b, 1.0, 1.60), W_, 835, .03, 9., .035, R) for a, b in ((3.75, 4.92), (5.05, 6.2))]; far() or [plate_on(wall('W', X0, a, b, 1.0, 1.60), W_, 836, .03, 9., .035, R) for a, b in ((3.75, 4.92), (5.05, 6.2))]
def crown4():
    M, W_, R, S_, B_ = P4(); zc, zt = ZC[4], ZT[4]; a, b, c, d = X0-.22, X1+.22, Y0-.20, Y1; lo = body(a, b, c, d, SKIRT, [(zc-.05, .10), (zc+.80, 0), (zt-.85, 0), (zt, .80)], M, 840, (), True, .4); faces(COAT, lo[0], [tuple(range(8))[::-1]], False, [lin(GUN, .5)]*8)
    body(a-.04, b+.04, c-.04, d+.04, SKIRT, [(zc+1.12, 0), (zc+1.48, 0), (zc+1.52, .04)], R, 841, (), True, .3); L = gran.outline(a-.04, b+.04, c-.04, d+.04, SKIRT, zc+1.12, 0); faces(R.m, L, [tuple(range(8))[::-1]], False, [lin(GUN, .4)]*8)
    plate_on(wall('S', c, 3.35, 7.25, zc+1.74, zc+2.32), R, 842, .03, 9., .04); vent((3.45, c-.03), (7.15, c-.03), zc+1.80, zc+2.26, 5); plate_on(wall('N', d, 3.35, 7.25, zc+1.74, zc+2.32), R, 843, .03, 9., .04); vent((7.15, d+.03), (3.45, d+.03), zc+1.80, zc+2.26, 5)
    A_, B_2, C_ = (gran.outline(a-.004, b+.004, c-.004, d+.004, SKIRT, z, i) for z, i in ((zc+.80, 0), (zt-.85, 0), (zt+.004, .80))); [(seam(A_[i], B_2[i]), seam(B_2[i], C_[i]), seam(B_2[i], B_2[(i+1) % 8], (B_2[(i+1) % 8]-B_2[i]).cross(UP), -UP)) for i in range(8)]; [seam(B_2[i].lerp(B_2[i+1], t), A_[i].lerp(A_[i+1], t), (B_2[i+1]-B_2[i]).cross(UP), B_2[i+1]-B_2[i]) for i in (0, 2, 4, 6) for t in (.16, .84)]; [seam(B_2[i].lerp(B_2[i+1], t), C_[i].lerp(C_[i+1], t)) for i in (0, 2, 4, 6) for t in (.16, .84)]
    for t, L_, k in ((.5, .30, 0), (.27, .16, 2), (.73, .16, 2), (.5, .30, 4), (.27, .16, 6), (.73, .16, 6), (.5, .30, 1), (.5, .30, 7)): far() or hatch(part_of([B_2[k], B_2[(k+1) % 8], C_[(k+1) % 8], C_[k]], t-L_/2, t+L_/2, .30, .72), W_, 845+k)
    # Work lamps on brackets under the skirt, in front of the glass.
    for x in (3.55, 7.05): far() or (bx(x-.44, x+.44, Y0-.20, Y0+.14, zc-.50, zc-.30, coat(GUN), 846, 'B'), faces(LAMP, [(x-.38, Y0-.205, zc-.47), (x+.38, Y0-.205, zc-.47), (x+.38, Y0-.205, zc-.33), (x-.38, Y0-.205, zc-.33)], [(0, 1, 2, 3)], False, [[1.]*3]*4), faces(LAMP, [(x-.38, Y0+.10, zc-.505), (x+.38, Y0+.10, zc-.505), (x+.38, Y0-.17, zc-.505), (x-.38, Y0-.17, zc-.505)], [(0, 1, 2, 3)], False, [[1.]*3]*4), [bar(coat(GUN).on(1.), (x+t, Y0-.02, zc-.32), (x+t, Y0-.02, zc-.02), .06) for t in (-.3, .3)])
R4, ZD4 = 3.6, 16.0
def drum4():
    """The glass drum over the ring, twelve dark posts, a white lid with the bright cap of the screw."""
    M, W_, R, S_, B_ = P4(); zt = ZT[4]; r_ = R4; n = lod(72, 48, 24)
    with here(PX, PY):
        spun([(zt-.02, r_+.10), (zt+.16, r_+.10), (zt+.20, r_+.02)], R, n, 850, 1.1); spun([(zt+.10, r_), (zt+.62, r_), (zt+.62, r_-.20), (zt+.30, r_-.24), (zt+.30, 0)], M, n, 851); spun([(zt+.58, r_+.03), (zt+.72, r_+.03), (zt+.72, r_-.12)], R, n, 852, 1.1); z0, z1 = zt+.72, ZD4-.62
        for i in range(12):
            a0, a1 = math.tau*i/12, math.tau*(i+1)/12; bar(R.on(1.1), polar(r_-.01, a0, z0-.08), polar(r_-.01, a0, z1+.08), .16, .15); k = lod(2, 1, 1)
            for j in range(k): p, q = polar(r_-.06, a0+(a1-a0)*j/k), polar(r_-.06, a0+(a1-a0)*(j+1)/k); pane((p+UP*z0, q+UP*z0, q+UP*z1, p+UP*z1), (.2, .3, .16) if (i+j) % 2 else None)
        spun([(z1, r_-.12), (z1, r_+.03), (z1+.13, r_+.03), (z1+.13, r_)], R, n, 853, 1.1); spun([(z1+.13, r_+.02), (ZD4+.06, r_+.02), (ZD4+.34, r_-.32), (ZD4+.46, r_*.42), (ZD4+.46, 0)], M, n, 854); [seam(polar(r_-.32, a, ZD4+.345), polar(r_*.42, a, ZD4+.465), UP, polar(1, a+math.pi/2)) for a in (math.tau*(i+.5)/6 for i in range(6))]
        far() or [plate_on([polar(q, a+s*w, ZD4+.35+(3.28-q)*.066) for s, q, w in ((-1, 3.0, .13), (1, 3.0, .13), (1, 2.35, .15), (-1, 2.35, .15))], W_, 855+i, .025, 9., .035, coat(GUN)) for i, a in enumerate((-.9, 1.2, 3.3))]
        spun([(ZD4+.44, .98), (ZD4+.56, .98), (ZD4+.58, .82)], R, 40, 856, 1.1); steel_at((0, 0, 0), 'Z', [(ZD4+.50, .84), (ZD4+1.24, .84), (ZD4+1.44, .62), (ZD4+1.44, 0)], 1.0, 44); spun([(ZD4+.84, .845), (ZD4+.84, .87), (ZD4+.94, .87), (ZD4+.94, .845)], R, 40, 857, 1.1)
def wheel4(): ring_wheel(R4-.56, 1.10, 72, 8); spun([(-.40, 1.0), (1.30, 1.0), (1.36, .94), (1.36, 0)], coat(GUN2), 34, 3, 1.1, False)
def bed4(): M, W_, R, S_, B_ = P4(); bolster(R, S_); guides(R, ZC[4]); chute_(R); switch4()
def switch4():
    """The switch box of the robots on the right front column, its conduit goes into the dark band below; a second box feeds the lamps."""
    if far(): return
    f = coat('5a6063'); x = X1-CW/2; y = Y0-.035; bx(x-.19, x+.19, y-.17, y, 3.30, 3.95, f, 861, 'N'); near() and [box(coat(h).on(1.1), (x+u, y-.18, z), (.07, .04, .07)) for h, u, z in (('b3342a', -.09, 3.80), ('4f8f58', .09, 3.80), ('c9a23a', -.09, 3.64), ('c9ccca', .09, 3.64))]; near() and bx(x-.12, x+.12, y-.185, y-.165, 3.38, 3.55, coat('20272b'), 862, '')
    line_pipe([(x+.05, y-.08, 3.32), (x+.05, y-.08, 2.30)], .035, 'steel', 6); line_pipe([(x-.07, y-.08, 3.32), (x-.07, y-.08, 2.30)], .028, 'steel', 6)
    x = X0+CW/2; bx(x-.15, x+.15, y-.13, y, 5.30, 5.72, f, 863, 'N'); line_pipe([(x, y-.07, 5.70), (x, y-.07, 8.32)], .03, 'steel', 6); line_pipe([(x, y-.07, 5.32), (x, y-.07, 2.30)], .03, 'steel', 6); near() and [ring_of((x, y-.07, z), 'Z', .03, .025, .06, coat(GUN), 8) for z in (3.2, 4.4, 6.4, 7.4)]
def ram4():
    """The ram: one bright steel block with cut edges, a dark band, the die under it."""
    M, W_, R, S_, B_ = P4(); body(-2.02, 2.02, -2.0, 2.0, .55, [(.62, .10), (.74, 0), (3.0, 0), (3.36, .34)], Paint(COAT, lin('a09f9b', 1.0), .25), 860, (), True, .0); body(-1.78, 1.78, -1.76, 1.76, .30, [(0, .08), (.08, 0), (.64, 0)], R, 861, (), False, .2); faces(R.m, [V((x*1.5, y*1.48, .002)) for x, y in SQUARE], [(3, 2, 1, 0)], False, [lin(GUN, .5)]*4)
    body(-2.06, 2.06, -2.04, 2.04, .55, [(1.70, 0), (2.02, 0)], R, 862, (), False, .2); far() or [bx(*sorted((s*2.00, s*2.18)), y-.36, y+.36, z, z+.62, R, 863, '') for s in (-1, 1) for y in (-1.15, 1.15) for z in (.85, 2.2)]; steel_at((0, 0, 0), 'Z', [(3.30, 1.25), (3.50, 1.25), (3.62, 1.10), (3.62, .8)], .9, 34); thread(3.6, ZC[4]+.9-RAMZ, .80, S_, .30)
def glass4():
    """Glass that stays put: a screen over the front of the mouth, panes in both side openings. The robots and the bars go in below it."""
    M, W_, R, S_, B_ = P4(); zc = ZC[4]; f = R; y = Y0+.42; x0, x1, z0 = 2.74, 7.86, 5.72; bar(f.on(1.15), (x0, y, z0), (x1, y, z0), .16, .22)
    for i in range(3): a, b = x0+(x1-x0)*i/3, x0+(x1-x0)*(i+1)/3; pane((V((a, y, z0)), V((b, y, z0)), V((b, y, zc)), V((a, y, zc))), (.15+.2*i, .22, .14)); bar(f.on(1.15), (a, y, z0), (a, y, zc), .11)
    bar(f.on(1.15), (x1, y, z0), (x1, y, zc), .11)
    for sg, x in ((-1, X0+.55), (1, X1-.55)):
        a, b, z0 = Y0+CD-.02, YR+.02, 3.88; bar(f.on(1.15), (x, a, z0), (x, b, z0), .18, .20)
        for i in range(2): p, q = a+(b-a)*i/2, a+(b-a)*(i+1)/2; c, d = (p, q) if sg > 0 else (q, p); pane((V((x, c, z0)), V((x, d, z0)), V((x, d, zc)), V((x, c, zc))), (.2+.25*i, .25, .14)); bar(f.on(1.15), (x, p, z0), (x, p, zc), .11)
        bar(f.on(1.15), (x, b, z0), (x, b, zc), .11); far() or bar(f.on(1.15), (x, a, 6.6), (x, b, 6.6), .09)
def bots4():
    """The robots' feet on the bed."""
    M, W_, R, S_, B_ = P4()
    for x, y, t in BOTS: spun_at((x, y, BEDZ), 'Z', [(0, .56), (.07, .56), (.09, .44), (.30, .42), (.34, .38), (.34, 0)], R, 26, 870, 1.15); near() and rivets([((x+.50*math.cos(a), y+.50*math.sin(a), BEDZ+.07), (0, 0, 1), (1, 0, 0)) for a in (math.tau*i/8 for i in range(8))], .06, S_)
def robot4(turn):
    """What turns on a robot's foot: shoulder, two arms, wrist and jaws. It looks along +y, `turn` aside."""
    def draw():
        O = ORANGE4; S, E_, H = (0, .52), (-.22, 1.72), (1.12, 1.46)
        with placed(Matrix.Rotation(turn, 4, 'Z')):
            tint(1., O); rev_orange([(0, .34), (.20, .34), (.24, .28), (.24, 0)]); [g.hexa(dr.ARM, [V((s*.24+x*.05, y*.20, .22+(z+1)*.24)) for z in (-1, 1) for x, y in SQUARE]) for s in (-1, 1)]
            dr.link3(S, E_, .44, .34, O); dr.link3(E_, H, .36, .24, O); dr.link3(H, (1.52, .74), .26, .20, O); tint(1., GUN); bx(-.20, .20, 1.44, 1.64, .52, .76, coat(GUN), 871, ''); far() or [bar(coat(GUN2).on(1.), (s*.17, 1.60, .56), (s*.17, 1.98, .36), .07, .12) for s in (-1, 1)]
            near() and line_pipe([(.20, -.10, .60), (.25, -.42, 1.30), (.22, -.12, 1.95), (.20, .55, 1.80), (.18, 1.05, 1.62)], .032, coat('1f2223'), 6, .18, 1.2)
    return draw
def rev_orange(prof):
    n = lod(22, 14, 8); c = lin(ORANGE4)
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]): faces(dr.ARM, [polar(r, math.tau*i/n, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], False, [c]*(2*n))
def track(a, b, prof, f, n, dark=.16):
    """Sweeps a cross-section round the oval: `prof` has (how far in from the outer edge, y, 1 for a ridge and 0 for a groove)."""
    cx, cz = OVAL[0], OVAL[1]; A_ = [(math.pi*i/n, 1) for i in range(n+1)]+[(math.pi+math.pi*i/n, -1) for i in range(n+1)]; k = len(prof); P_, K = [], []
    for t, s in A_:
        c, si = math.cos(t), math.sin(t); shine = .60+.36*max(0., .30*c+.95*si)+.42*math.exp(-((t-1.05)/.20)**2)+.20*math.exp(-((t-2.35)/.16)**2)+(.16*math.exp(-((t)/.10)**2) if s > 0 else 0)
        for q, y, ridge in prof: P_.append(V((cx+(a-q)*c, y, cz+s*b+(a-q)*si))); v = shine*(1. if ridge else dark); K.append([min(1., x*v) for x in f.base])
    m = len(A_); faces(f.m, P_, [(i*k+j, i*k+(j+1) % k, ((i+1) % m)*k+(j+1) % k, ((i+1) % m)*k+j) for i in range(m) for j in range(k)], False, K)
def oval4():
    """The press that squeezes with gas from all sides: a vessel wound with steel strip stands in an oval wound with steel band, which holds its lids shut."""
    M, W_, R, S_, B_ = P4(); cx, cz, a, b, w, ya, yb = OVAL; f = Paint(STAINLESS, lin('b1b1ae', .90), .25); nr, nl = lod(11, 7, 0), lod(7, 5, 0); prof = []
    # Outer edge with its turns, back, inner edge, front with its layers.
    if far(): prof = [(0, ya, 1), (0, yb, 1), (w, yb, 1), (w, ya, 1)]
    else:
        d = (yb-ya)/nr; prof += [p for i in range(nr) for p in ((.05, ya+d*i, 0), (0, ya+d*(i+.16), 1), (0, ya+d*(i+.84), 1))]+[(.05, yb, 0)]; e = (w-.05)/nl; prof += [p for i in range(nl) for p in ((.05+e*(i+.14), yb+.035, 1), (.05+e*(i+.86), yb+.035, 1), (.05+e*(i+1), yb, 0))]; prof += [p for i in range(nl) for p in ((w-e*i, ya, 0), (w-e*(i+.14), ya-.035, 1), (w-e*(i+.86), ya-.035, 1))]
    track(a, b, prof, f, lod(18, 10, 5)); r_ = a-w-.015; n = lod(20, 12, 6); z0, z1 = cz-b+.42, cz+b-.42
    for s in (-1, 1): Q = [(cx+r_*math.cos(t), cz+s*b+s*r_*math.sin(t)) for t in (math.pi*i/n for i in range(n+1))]+[(cx-r_, cz+s*(b-.42)), (cx+r_, cz+s*(b-.42))]; faces_y(Q if s > 0 else Q[::-1], ya+.14, yb-.14, R, 1.1)
    # The saddles under the oval.
    low = lambda x: cz-b-math.sqrt(max(0., (a+.0)**2-(x-cx)**2)); [faces_y([(x0, T), (x1, T), (x1, low(x1)+.02), (x0, low(x0)+.02)], y, y+.34, R, 1.1) for x0, x1 in ((cx-1.95, cx-.95), (cx+.95, cx+1.95)) for y in (ya+.10, yb-.44)]; bx(cx-2.05, cx+2.05, ya-.02, yb+.02, T, .30, R, 880, 'B')
    q = (cx, (ya+yb)/2)
    with here(*q):
        for z in (z0, z1-.62): spun([(z, 1.30), (z+.06, 1.40), (z+.56, 1.40), (z+.62, 1.30)], W_, 48, 881); spun([(z+.62, 1.30), (z+.62, .9)], W_, 48, 881); spun([(z, .9), (z, 1.30)], W_, 48, 881)
        za, zb = z0+.62, z1-.62; k = lod(30, 14, 1); h = (zb-za)/k; steel = [p for i in range(k) for p in ((za+h*i, 1.17), (za+h*(i+.12), 1.23), (za+h*(i+.80), 1.23), (za+h*(i+.94), 1.17))] if not far() else [(za, 1.22)]; bright([*steel, (zb, 1.17)], None, .98, 40); [spun([(z, 1.20), (z, 1.30), (z+.24, 1.30), (z+.24, 1.20)], R, 44, 882, 1.1) for z in (za+(zb-za)*.32, za+(zb-za)*.66)]
    # Argon for it, from seven bottles behind.
    bx(10.62, 15.76, 7.64, 8.36, T, .46, R, 883, 'B')
    for i in range(7): x = 10.97+.735*i; steel_at((x, 8.0, .46), 'Z', [(0, .30), (4.7, .30), (4.96, .25), (5.10, .15), (5.12, .08), (5.34, .08)], .95 if i % 2 else 1.05, 22); far() or spun_at((x, 8.0, 5.62), 'Z', [(0, .10), (.16, .10), (.16, .055), (.26, .055)], coat('b8894a'), 10)
    far() or [bar(R.on(1.), (10.66, y, z), (15.72, y, z), .06, .10) for z in (1.7, 4.1) for y in (7.69, 8.31)]; far() or [bar(R.on(1.), (x, y, .4), (x, y, 4.15), .08) for x in (10.68, 15.70) for y in (7.69, 8.31)]; line_pipe([(10.97, 8.0, 5.86), (15.38, 8.0, 5.86)], .065, 'steel'); zl, zm = z1-.31, za+(zb-za)*.66+.12; line_pipe([(cx, 8.0, 5.86), (cx, 8.0, zl), (cx, 7.66, zl)], .075, 'steel', bend=.18); far() or (ring_of((cx, 7.75, zl), 'Y', .075, .09, .09, R, 14), bar(R.on(1.2), (cx, 7.56, zm), (cx, 8.0, zm), .10, .10), ring_of((cx, 8.0, zm), 'Z', .075, .04, .12, R, 12)); far() or [spun_at((x, 8.0, 5.86), d, [(-.02, .085), (.05, .085), (.08, .05), (.08, 0)], R, 12) for x, d in ((10.97, '-X'), (15.38, 'X'))]
def side4():
    """The heater for both presses, the small press of six rams, three domes in which diamond grows from gas."""
    M, W_, R, S_, B_ = P4(); x0, x1, y0, y1 = 10.66, 12.46, 3.22, 4.86; body(x0, x1, y0, y1, .26, [(T, 0), (2.92, 0), (3.20, .26)], M, 890); body(x0-.04, x1+.04, y0-.04, y1+.04, .26, [(T, 0), (.48, 0), (.52, .04)], R, 891); hatch(wall('S', y0, x0+.36, x1-.36, .85, 2.62), W_, 892); hatch(wall('E', x1, y0+.36, y1-.36, .85, 2.62), W_, 893)
    bx(X1+.04, x0+.05, 3.68, 4.52, 1.98, 2.86, R, 894, 'E'); glow([(X1+.03, 4.40, 2.10), (X1+.03, 3.80, 2.10), (X1+.03, 3.80, 2.74), (X1+.03, 4.40, 2.74)], 1, .9); [bx(8.72, X1+.05, y, y+.10, BEDZ, 2.12, R, 895, 'B') for y in (3.70, 4.42)]; [steel_at((8.92+.36*i, 3.78, 2.08), 'Y', [(0, .075), (.66, .075)], .9, 12) for i in range(lod(4, 4, 2))]
    with here(9.55, 4.11, 2.155): ember_(-.60, .60, -.20, .20, 0, .34, 1, .97)
    c = (14.42, 3.74, 1.92); body(13.55, 15.29, 2.92, 4.56, .28, [(T, 0), (.46, 0), (.52, .05)], R, 896); far() or [bar(R.on(1.2), (c[0]+i*.66, c[1]+j*.62, .5), (c[0]+i*.38, c[1]+j*.38, 1.5), .12) for i in (-1, 1) for j in (-1, 1)]; spun_at((c[0], c[1], .5), 'Z', [(0, .56), (.10, .56), (.10, .48), (.24, .48)], R, 24, 897, 1.1); six_rams(c, 1.22, .46, W_, R, S_)
    far() or [(line_pipe([(c[0]-.44, y, 2.99), (13.60, y, 3.10), (13.10, y, 3.00), (12.80, y, 2.76), (x1-.02, y, 2.76)], .035, coat('222425'), 6, .16, 1.1), spun_at((x1-.01, y, 2.76), 'X', [(0, .06), (.08, .06), (.08, .04)], R, 10), spun_at((c[0]-.42, y, 2.99), '-X', [(0, .06), (.14, .06), (.14, .04)], R, 10)) for y in (c[1]-.16, c[1], c[1]+.16)]
    x0, x1, y0, y1 = 10.70, 15.76, .44, 2.36; body(x0, x1, y0, y1, .32, [(T, 0), (1.10, 0), (1.22, .10)], M, 898); body(x0-.03, x1+.03, y0-.03, y1+.03, .32, [(T, 0), (.40, 0), (.44, .03)], R, 899); [hatch(wall('S', y0, a, b, .52, .98), W_, 900+i) for i, (a, b) in enumerate(((11.15, 12.10), (12.75, 13.70), (14.35, 15.30)))]; hatch(wall('E', x1, 1.0, 1.8, .52, .98), W_, 903)
    for i in range(3):
        x, y = 11.62+1.61*i, 1.40; spun_at((x, y, 1.20), 'Z', [(0, .76), (.10, .76), (.12, .70), (.20, .70), (.20, 0)], R, 34, 904, 1.1); near() and rivets([((x+.72*math.cos(a), y+.72*math.sin(a), 1.31), (0, 0, 1), (1, 0, 0)) for a in (math.tau*j/12 for j in range(12))], .055, S_)
        with here(x, y): k = lod(16, 10, 6); [pane((polar(.60, a0, 1.38), polar(.60, a1, 1.38), polar(.60, a1, 1.98), polar(.60, a0, 1.98)), None) for a0, a1 in ((math.tau*j/k, math.tau*(j+1)/k) for j in range(k))]; spun([(1.38, .30), (1.50, .30), (1.52, .24), (1.52, 0)], S_, 20, 905); blob([(1.52, .22), (1.58, .36), (1.70, .40), (1.82, .32), (1.90, .14), (1.92, 0)]); [bar(R.on(1.2), polar(.64, a, 1.38), polar(.64, a, 2.0), .05) for a in (math.tau*(j+.5)/6 for j in range(6))] if not far() else None
        steel_at((x, y, 0), 'Z', [(1.94, .60), (1.94, .70), (2.08, .70), (2.08, .63), (2.20, .60), (2.34, .52), (2.46, .38), (2.54, .20), (2.56, 0)], 1.0, 34); spun_at((x, y, 2.52), 'Z', [(0, .13), (.14, .13), (.14, .09), (.26, .09)], R, 14); bx(x-.17, x+.17, y-.14, y+.14, 2.74, 3.04, R, 906, ''); far() or line_pipe([(x+.17, y, 2.90), (x+.42, y, 2.90), (x+.42, y+.62, 2.90), (x+.42, y+.78, 2.70), (x+.42, y+.78, 1.18)], .035, 'steel', 6, .10)
def blob(prof):
    n = lod(18, 12, 6)
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]): faces(PLASMA, [polar(r, math.tau*i/n, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], True, [[1.]*3]*(2*n))
def grade4():
    zt = ZT[4]; draws = [yard4, line4, frame4, crown4, drum4, bed4, glass4, bots4, oval4, side4]
    moving = [('PressWheel', (PX, PY, zt+1.02), None, wheel4), ('PressRam', (PX, PY, RAMZ), None, ram4), ('PressPiece', (PX, PY, DIEZ), None, piece_), *((f'PressRobot{i+1}', (x, y, BEDZ+.34), None, robot4(t)) for i, (x, y, t) in enumerate(BOTS))]
    return draws, moving, {'Port_goods_in': (0, LINEY, EDGE), 'Port_goods_out': (16., LINEY, EDGE)}


# ------------------------------------------------------------------ building
def main(grade=1):
    style = {1: 1, 2: 3, 3: 3, 4: 4}[grade]
    for m in (con, gran, dr, rain, mill, *((salt, salt.elec, salt.tank) if grade == 1 else ())): m.plot(vars(m), style, WIDE_, DEEP_)
    plot(globals(), style, WIDE_, DEEP_); globals()['G'] = dr.G = mill.G = grade
    if grade > 1: was = g.bm; g.bm = lambda m: was(WORN_ if m == COAT else m)      # everything that asks for the shared enamel gets the worn paint
    if grade == 1: salt.tank.measure(1); gran.CLEAR, gran.GLARE = CLEAR, GLARE; con.WOOD = salt.tank.WOOD = salt.TIMBER; con.wood = salt.wood_
    else:
        gran.measure(2); gran.MOT, gran.DARK, gran.CLEAR, gran.GLARE = NAVY, GUN, CLEAR, GLARE; gran.lean(); lean_ = {k: vars(gran)[k] for k in ('bar', 'fence', 'ladder', 'collar', 'motor_up', 'motor_on')}; [vars(m).update(lean_) for m in (dr, mill)]; globals().update(lean_)
    g.DETAIL.update(near=(0., 1.), medium=(.05, .49), far=(.11, .31)); draws, moving, marks = globals()[f'grade{grade}'](); finish('press_plant', grade, draws, marks, TOP[grade], moving, finishes1)
if __name__ == '__main__': main()
