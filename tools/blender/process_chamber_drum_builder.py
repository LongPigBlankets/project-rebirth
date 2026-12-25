"""The Process Chamber, grade 1: a riveted drum on a 40 x 40 m plot, with a lid that swings up 90 degrees.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/process_chamber_drum_builder.py -- --output assets/buildings/steelworks/chamber

Owner's rulings (24 Dec 2026): a large drum at least 12 m tall whose lid opens to 90 degrees now and then, on the 40 x 40 m
plot, with junk, storage and busy pipework round it, filling the plot.
How it works. Liquid iron arrives at 0.8 m, below the bath, so a hoist lifts it in a pan and tips it in while the lid is
open. Two stacks of iron blocks on cables, wound round quarter wheels on the hinge, balance the lid. Loose carbon goes up a
bucket lift and down a chute. Blast enters through a ring of nozzles, hot gas from the Heat Source under the hearth, and
smoke leaves over the dust catcher to the stack. Water from the high tank cools the rim.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot. The troughs for liquid iron and steel
are separate models (iron_runner_builder.py).
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade_one_furnace_builder as g

CON, REF, SHEET, IRON, WORK, SOOT, HOT, BRICK = g.CON, g.REF, g.SHEET, g.IRON, g.WORK, g.SOOT, g.HOT, g.BRICK
RUST, WOOD, EMBER = 'Furnace_Iron', 'Power_Timber', 'Furnace_Ember'
UP, O = V((0, 0, 1)), (0., 0.)
R, BASE, PLINTH = 12.4, 13.6, 14.2      # shell, brick base, concrete under it
MOUTH, LID = 7.8, 8.25                  # the opening and the lid over it
FOOT, SHOULDER, CROWN, RIM = 3.4, 12.9, 13.9, 14.6
BATH = 9.4
HINGE = V((0, 9.9, 17.))
WHEEL, WX, WY = 3.1, 4.3, 13.           # the quarter wheels, and where the cables hang
TRAVEL = WHEEL*math.pi/2
CABLE_FOOT = .95
DIAG = V((-math.sqrt(.5), math.sqrt(.5), 0)); SIDE = V((math.sqrt(.5), math.sqrt(.5), 0))
HOIST = {'foot': (23.2, .92), 'bend': (14.2, 15.95), 'top': (9.75, 15.95)}  # the pan's axle: distance from the middle, height
PAN_LONG, PAN_WIDE = 2.7, 2.2
g.DETAIL = {'near': (0., 1.), 'medium': (.075, .6), 'far': (.15, .4)}
TINT = [1., 1., 1.]
near = lambda: g.LOD == 'near'
far = lambda: g.LOD == 'far'


def tint(v=1., warm=0., cool=0.): TINT[:] = [v*(1+warm), v*(1-warm*.08), v*(1-warm*.52+cool)]
def grime(p): return .80+.20*min(1, max(0, p[2])/2.5) if p[2] < 2.5 else 1.
def faces(m, pts, fs, smooth=False):
    b = g.bm(m); uv = b.loops.layers.uv.active; col = b.loops.layers.float_color.get('Weathering') or b.loops.layers.float_color.new('Weathering')
    uv = b.loops.layers.uv.active; vs = [b.verts.new(p) for p in pts]; k3 = .28 if m in (CON,) else .4
    for f in fs:
        try: q = b.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.smooth = smooth; q.normal_update(); n = [abs(x) for x in q.normal]; k = n.index(max(n)); a = [i for i in range(3) if i != k]
        for l in q.loops: l[uv].uv = (l.vert.co[a[0]]*k3, l.vert.co[a[1]]*k3); s = grime(l.vert.co); l[col] = (*[min(1., c*s) for c in TINT], 1)
g.faces = faces
box, beam, tube, lathe, shell, disc, hexa, collar, sides, torus = g.box, g.beam, g.tube, g.lathe, g.shell, g.disc, g.hexa, g.collar, g.sides, g.torus
def at(r, a, z=0.): a = math.radians(a); return V((r*math.cos(a), r*math.sin(a), z))
def hoop(z, r, b=.1, out=.1, m=IRON, n=72): lathe(m, O, [(z-b, r-.05), (z-b, r+out), (z+b, r+out), (z+b, r-.05)], n, False)
def plate(m, r0, r1, z0, z1, a0, a1, steps):
    pts = [at(r, a0+(a1-a0)*i/steps, z) for r, z in ((r0, z0), (r1, z1)) for i in range(steps+1)]; n = steps+1
    faces(m, pts, [(i, i+1, n+i+1, n+i) for i in range(steps)], True)
def arc(m, r, z, a0, a1, w, step=6.):
    """A pipe bent round the drum."""
    if w < .15 and far(): return
    n = max(4, round(abs(a1-a0)/(step if near() else step*1.7 if not far() else step*3))); k = 6 if w < .06 or far() else 8 if w < .2 or not near() else 14
    pts = [at(r+w*math.cos(math.tau*j/k), a0+(a1-a0)*i/n, z+w*math.sin(math.tau*j/k)) for i in range(n+1) for j in range(k)]
    faces(m, pts, [(i*k+j, (i+1)*k+j, (i+1)*k+(j+1) % k, i*k+(j+1) % k) for i in range(n) for j in range(k)], True)
def lattice(p, z0, z1, w, leg=.16, brace=.08, bay=2.2, base=True):
    if far(): leg = max(leg, .16)
    sq = [V((p[0]+x*w/2, p[1]+y*w/2, 0)) for x, y in g.SQUARE]; n = max(1, round((z1-z0)/bay)); h = (z1-z0)/n
    for q in sq:
        beam(IRON, q+UP*z0, q+UP*z1, leg)
        if base: box(CON, q+UP*(z0+.12), (.55, .55, .34))
    for i in range(n+1):
        for j in range(4):
            a, b = sq[j], sq[(j+1) % 4]
            if i: beam(IRON, a+UP*(z0+h*i), b+UP*(z0+h*i), brace)
            if i < n: beam(IRON, (a if i % 2 else b)+UP*(z0+h*i), (b if i % 2 else a)+UP*(z0+h*(i+1)), brace*.85)


# ------------------------------------------------------------------ the drum
def drum():
    rnd = random.Random(4); tint(.72)
    lathe(CON, O, [(.0, PLINTH), (.42, PLINTH), (.42, BASE-.1)], 64, False)
    box(CON, (0, 13.55, .27), (13.2, 2.3, .54)); tint(.80, .04)
    # The brick base: battered foot, iron hoops and stout ribs that carry the shell down.
    steps = [(BASE, .42, 2.5), (BASE-.36, 2.5, 2.8), (BASE-.72, 2.8, 3.1), (R+.12, 3.1, FOOT)]
    for i, (r, z0, z1) in enumerate(steps): lathe(BRICK, O, [(z0, r), (z1, r)]+([(z1, steps[i+1][0])] if i < 3 else []), 72, False)
    tint(.66)
    for z in (.62, 1.55, 2.42): hoop(z, BASE, .11, .1)
    for i in range(24):
        a = 7.5+15*i
        if abs((a-241+180) % 360-180) < 9 or abs((a-310+180) % 360-180) < 6 or abs((a-120.5+180) % 360-180) < 9: continue # tap, slag notch, heat flue
        d, e = at(1, a), at(.13, a+90); k = [d*(BASE-.05)+UP*.42, d*(BASE+.45)+UP*.42, d*(R+.3)+UP*(FOOT+.35), d*(R-.02)+UP*(FOOT+.35)]
        hexa(IRON, [k[0]-e, k[1]-e, k[1]+e, k[0]+e, k[3]-e, k[2]-e, k[2]+e, k[3]+e])
    # The shell: five courses of lapped plate, each plate its own shade, with joint straps, hoops and tall ribs.
    n = 5; h = (SHOULDER-FOOT)/n; count = 18
    for c in range(n):
        z0 = FOOT+h*c; r = R+(.035 if c % 2 else 0.); heat = max(0., 1-abs(z0+h/2-7.4)/4.5)
        for i in range(count):
            a = 360/count*(i+.5*(c % 2)); v = rnd.uniform(.66, 1.0); tint(v, .16*heat+(rnd.uniform(.3, .65) if rnd.random() < .4 else rnd.uniform(.05, .22))); plate(RUST if rnd.random() < .74 else IRON, r, r, z0, z0+h, a, a+360/count, 4 if near() else 3 if not far() else 2)
            if not far(): # A covering strap over each upright joint.
                d, e = at(1, a), at(1, a+90); tint(v*.86); m = (z0+h/2); box(IRON, d*(r+.015)+UP*m, (.06, .34, h-.24), math.radians(a))
    tint(.62)
    for c in range(n+1): hoop(FOOT+h*c+(0 if c else .1), R, .13 if c in (0, n) else .09, .12)
    for i in range(16):
        a = 11.25+22.5*i
        if 60 < a < 120: continue
        d, e = at(1, a), at(1, a+90)
        for z0, z1 in ((FOOT+.2, SHOULDER-.1),):
            beam(IRON, d*(R+.14)+UP*z0, d*(R+.14)+UP*z1, .12, .34); beam(IRON, d*(R+.33)+UP*z0, d*(R+.33)+UP*z1, .34, .07)
    # The shoulder: sloping plates with radial stiffeners up to a heavy collar round the mouth.
    for i in range(count): tint(rnd.uniform(.56, .84), rnd.choice((.08, .2, .5))); plate(RUST, R+.06, MOUTH+.75, SHOULDER, CROWN, 20*i, 20*i+20, 4 if near() else 3 if not far() else 2)
    tint(.50)
    for i in range(18):
        a = 20*i; beam(IRON, at(R-.1, a, SHOULDER+.12), at(MOUTH+.8, a, CROWN+.1), .14, .24)
    lathe(IRON, O, [(CROWN-.1, MOUTH+.85), (RIM-.12, MOUTH+.85), (RIM-.12, MOUTH+.55), (RIM, MOUTH+.55), (RIM, MOUTH+.18)], 64, False)
    tint(.55, .05); lathe(REF, O, [(RIM, MOUTH+.2), (RIM, MOUTH), (12.5, MOUTH), (12.2, MOUTH+.5), (11.9, R-1.5), (BATH-.4, R-1.7)], 64, False)
    if not far():
        tint(.40)
        for i in range(32): a = 11.25*i; box(SOOT, at(MOUTH-.004, a, 13.55), (.02, .05, 1.9), math.radians(a)) # joints of the lining blocks
        hoop(13.6, MOUTH-.03, .02, .03, SOOT)
        # Rail and ladder at human size.
        tint(.75)
        for i in range(40):
            a = 9*i
            if 58 < a < 122 or abs(a-135) < 13: continue
            beam(WORK, at(R-.05, a, SHOULDER), at(R-.05, a, SHOULDER+1.1), .05)
        for z in (.55, 1.1): arc(WORK, R-.05, SHOULDER+z, 149, 418, .028, 5)
    ladder()


def ladder():
    a = 200; d, e = at(1, a), at(1, a+90); r = R+.75; tint(.8)
    for s in (-.23, .23): beam(WORK, d*(BASE+.35)+e*s+UP*.4, d*r+e*s+UP*(FOOT+.6), .06); beam(WORK, d*r+e*s+UP*(FOOT+.6), d*r+e*s+UP*(SHOULDER+1.1), .06)
    if not near(): return
    for i in range(int((SHOULDER+.2-.6)/.30)):
        z = .6+.30*i; q = d*(BASE+.35+(r-BASE-.35)*min(1, (z-.4)/(FOOT+.2))); beam(WORK, q-e*.23+UP*z, q+e*.23+UP*z, .035)
    for i in range(8):
        z = FOOT+1.2+i*1.15; pts = [d*r+e*.36*math.cos(t)+d*.62*math.sin(t)+UP*z for t in (0, .7, 1.57, 2.44, 3.14)]
        for p, q in zip(pts, pts[1:]): beam(WORK, p, q, .04)
        beam(IRON, d*(R+.02)+e*.23+UP*z, d*r+e*.23+UP*z, .05); beam(IRON, d*(R+.02)-e*.23+UP*z, d*r-e*.23+UP*z, .05)


def tap_and_slag():
    # The steel tap on the south-west, where its trough starts, and a higher notch for slag on the south-east.
    for a, z, wide in ((241.5, .95, 2.6), (310, 2.1, 1.7)):
        t = math.radians(a); d, e = at(1, a), at(1, a+90); tint(.74, .04)
        if z < 1.5:
            for s in (-1, 1): box(REF, d*(BASE+.05)+e*s*.88+UP*1.15, (1.1, .62, 1.5), t)
            box(REF, d*(BASE+.0)+UP*2.1, (1.0, wide, .62), t); tint(.6); box(IRON, d*(BASE+.52)+UP*2.1, (.08, wide+.1, .5), t)
            for s in (-1, 1): box(IRON, d*(BASE+.62)+e*s*.88+UP*1.12, (.08, .5, 1.4), t)
            tint(1); box(SOOT, d*(BASE+.02)+UP*1.3, (.3, 1.15, 1.0), t)
        else:
            box(REF, d*(BASE-.1)+UP*z, (.9, wide, 1.0), t); tint(1); box(SOOT, d*(BASE+.36)+UP*z, (.04, .7, .5), t); tint(.6); box(IRON, d*(BASE+.37)+UP*(z+.42), (.06, wide, .14), t)
            a0, b0 = d*(BASE+.2), d*(BASE+1.9)
            for s in (-.42, .42): beam(REF, a0+e*s+UP*(z-.18), b0+e*s+UP*(z-.52), .16, .34)
            beam(IRON, a0+UP*(z-.36), b0+UP*(z-.70), .95, .10); beam(IRON, d*(BASE+1.5)+UP*.1, d*(BASE+1.5)+UP*(z-.6), .2)
    slag_pot(at(BASE+2.75, 310), 1.15); 


def slag_pot(p, s, full=True):
    tint(.62, .05); c = (p.x, p.y); lathe(RUST, c, [(.45, .3), (.5, .62*s), (1.45, .98*s), (1.52, 1.06*s), (1.52, .9*s), (.9, .8*s)], 20)
    if full: tint(.5); disc(SOOT, c, 1.2, .9*s, 18)
    tint(.6); box(IRON, (*c, .36), (1.7*s, 1.1*s, .16))
    for x in (-.6, .6):
        for y in (-1, 1): tube(IRON, [(p.x+x*s, p.y+y*.62*s-.07, .3), (p.x+x*s, p.y+y*.62*s+.07, .3)], .2, 12)


# ------------------------------------------------------------------ the lid and what lifts it
def lid():
    """Drawn closed, about the hinge."""
    o = V((0, 0, 0)); zb = RIM+.03; tint(.60); seg = 64
    lathe(IRON, O, [(zb, LID), (zb+.62, LID), (zb+.62, LID-.35)], seg, False); hoop(zb+.14, LID, .10, .09, IRON, seg); hoop(zb+.52, LID, .07, .07, IRON, seg)
    rnd = random.Random(9); rs = [(zb+.60, LID-.3), (zb+1.05, 5.3), (zb+1.32, 2.4), (zb+1.42, 0.02)]; k = 16
    for (z0, r0), (z1, r1) in zip(rs, rs[1:]):
        for i in range(k): tint(rnd.uniform(.62, .92), rnd.choice((.06, .15, .28, .5))); plate(RUST, r0, r1, z0, z1, 360/k*i, 360/k*(i+1), 3 if not far() else 2)
    tint(.56)
    for i in range(k):
        a = 360/k*(i+.5)
        for (z0, r0), (z1, r1) in zip(rs[:-1], rs[1:-1]): beam(IRON, at(r0, a, z0+.08), at(r1, a, z1+.08), .13, .22)
    for z, r in rs[1:3]: hoop(z+.05, r, .07, .06, IRON, 40)
    lathe(IRON, O, [(zb+1.3, 1.15), (zb+1.72, 1.15), (zb+1.78, .95), (zb+1.78, .02)], 28, False)
    # Underneath: a lining of fire blocks held by an iron grid, sooty towards the middle.
    faces_down(REF, zb+.02, LID-.42, .02, 6)
    tint(.42); lathe(IRON, O, [(zb+.0, LID), (zb-.0, LID-.45)][::-1], seg, False)
    if not far():
        for i in range(12): a = 30*i; beam(IRON, at(1.2, a, zb-.03), at(LID-.3, a, zb-.03), .16, .09)
        for r in (1.2, 4.6): lathe(IRON, O, [(zb-.08, r+.1), (zb-.08, r-.1)][::-1], 40, False); lathe(IRON, O, [(zb-.08, r-.1), (zb+.02, r-.1)][::-1], 40, False); lathe(IRON, O, [(zb-.08, r+.1), (zb+.02, r+.1)], 40, False)
    # Two girders over the top reach back to the shaft.
    for s in (-1, 1):
        x = 3.2*s; tint(.66)
        beam(IRON, (x, HINGE.y, HINGE.z), (x, 7.2, zb+2.05), .42, .72); beam(IRON, (x, 7.2, zb+2.05), (x, -5.4, zb+1.72), .42, .60)
        for y in (6.6, 3.2, -.4, -4.0, -5.3):
            r = math.hypot(x, y); q = rs[0][0]+(rs[1][0]-rs[0][0])*(rs[0][1]-r)/(rs[0][1]-rs[1][1]) if r > rs[1][1] else rs[1][0]+(rs[2][0]-rs[1][0])*(rs[1][1]-r)/(rs[1][1]-rs[2][1]) if r > rs[2][1] else rs[2][0]
            box(IRON, (x, y, (q+zb+1.75)/2), (.34, .5, max(.1, zb+1.8-q)))
        if not far():
            for y in (6.6, 1.4, -4.0): beam(IRON, (-3.2, y, zb+1.8), (3.2, y, zb+1.8), .16, .28) if s > 0 else None
        # The quarter wheel the cable winds on.
        w = V((WX*s, HINGE.y, HINGE.z)); a0, a1 = -4., 94.; m = 14 if near() else 9 if not far() else 6; tint(.6)
        pt = lambda a, r, dx: w+V((dx, r*math.cos(math.radians(a)), r*math.sin(math.radians(a))))
        for dx0, dx1, r0, r1 in ((-.2, .2, WHEEL-.34, WHEEL-.06), (-.26, -.18, WHEEL-.34, WHEEL+.10), (.18, .26, WHEEL-.34, WHEEL+.10)):
            pts = [pt(a0+(a1-a0)*i/m, r, dx) for i in range(m+1) for r, dx in ((r0, dx0), (r0, dx1), (r1, dx1), (r1, dx0))]
            faces(IRON, pts, [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(m) for j in range(4)]+[(3, 2, 1, 0), (4*m, 4*m+1, 4*m+2, 4*m+3)])
        for a in (0, 30, 60, 90): beam(IRON, w, pt(a, WHEEL-.2, 0), .20, .20)
        tint(.85)
        if near(): # The cable on the wheel.
            for dx in (-.09, .09):
                q = [pt(90*i/14, WHEEL-.02, dx) for i in range(15)]
                for u, v in zip(q, q[1:]): beam(WORK, u, v, .06)
    tint(.8); tube(WORK, [(-5.5, HINGE.y, HINGE.z), (5.5, HINGE.y, HINGE.z)], .22, 18)


def faces_down(m, z, r1, r0, rings):
    n = sides(64); rnd = random.Random(3); rr = [r1+(r0-r1)*i/rings for i in range(rings+1)]
    for (a, b) in zip(rr, rr[1:]):
        k = max(8, round(n*a/r1/2)) if not far() else 12
        for i in range(k):
            v = (.34+.34*(a/r1))*rnd.uniform(.86, 1.08); tint(v, .10); p = 360/k
            q = [at(a, p*i, z), at(b, p*i, z), at(b, p*(i+1), z), at(a, p*(i+1), z)]; faces(m, q, [(0, 1, 2, 3)])


def lid_stand():
    """Bearings on the shoulder, and the guides the balance blocks run in."""
    tint(.60); surface = lambda x, y: SHOULDER+(CROWN-SHOULDER)*(R-min(R, math.hypot(x, y)))/(R-MOUTH-.75)
    for s in (-1, 1):
        for x in (2.35*s, 5.2*s):
            top = V((x, HINGE.y, HINGE.z-.05)); feet = [V((x, y, surface(x, y)-.1)) for y in (8.75, 11.0 if abs(x) < 3 else 10.75)]
            for f in feet: beam(IRON, f, top, .26, .30); box(IRON, f+UP*.14, (.6, .6, .2))
            beam(IRON, feet[0]+UP*1.2+V((0, .42, 0)), feet[1]+UP*1.3-V((0, .3, 0)), .14); box(IRON, top, (.42, .66, .62))
        for x in (WX*s-1.72, WX*s+1.72):
            beam(IRON, (x, WY, .5), (x, WY, 15.0), .24, .24)
            for z in (4.4, 7.6, 10.8, 12.7): y = math.sqrt(max(0, R*R-x*x)); beam(IRON, (x, y-.05, z), (x, WY, z), .14)
        beam(IRON, (WX*s-1.8, WY-.35, 14.9), (WX*s+1.8, WY-.35, 14.9), .16, .22); beam(IRON, (WX*s-1.8, WY+.35, 14.9), (WX*s+1.8, WY+.35, 14.9), .16, .22)
        for z in (1.2, 3.6): beam(IRON, (WX*s-1.72, WY+.2, z), (WX*s+1.72, WY+.2, z), .16)
        tint(.7); tube(IRON, [(WX*s-.16, WY, CABLE_FOOT), (WX*s+.16, WY, CABLE_FOOT)], .32, 16); box(IRON, (WX*s, WY, .68), (.62, .5, .3)); tint(.85)
        tube(WORK, [(WX*s, WY+.1, CABLE_FOOT-.3), (WX*s*.2, 15.6, 1.05)], .035, 8); tint(.6)
    # The winch that tips the balance one way or the other, with two crank handles.
    tint(.62); box(CON, (0, 15.7, .24), (3.2, 1.7, .36)); tube(WOOD, [(-.95, 15.7, 1.15), (.95, 15.7, 1.15)], .34, 18)
    for x in (-1.1, 1.1): box(IRON, (x, 15.7, .85), (.14, .9, .95)); tube(IRON, [(x*.92, 15.7, 1.15), (x*.97, 15.7, 1.15)], .62, 22)
    tube(WORK, [(-1.55, 15.15, 1.15), (1.55, 15.15, 1.15)], .05, 8)
    for s in (-1, 1): beam(WORK, (1.55*s, 15.15, 1.15), (1.55*s, 15.15, 1.15+.38*s), .06); tube(WOOD, [(1.55*s, 15.15, 1.15+.38*s), (1.95*s, 15.15, 1.15+.38*s)], .035, 8)


def weights():
    for s in (-1, 1):
        for i in range(6): tint(.62+.05*((i*7) % 3)); box(IRON, (WX*s, WY, 9.95+i*.58), (3.0, 1.1, .54))
        tint(.6)
        for x in (-.9, .9): beam(IRON, (WX*s+x, WY, 9.6), (WX*s+x, WY, 13.2), .16, 1.24)
        box(IRON, (WX*s, WY, 13.24), (2.2, .5, .24)); box(IRON, (WX*s, WY, 13.42), (.5, .36, .22)); box(IRON, (WX*s, WY, 9.6), (2.2, .5, .14))
def cables(z0, z1):
    tint(.85)
    for s in (-1, 1):
        for x in (-.09, .09): tube(WORK, [(WX*s+x, WY, z0), (WX*s+x, WY, z1)], .035, 8)


# ------------------------------------------------------------------ the hoist for liquid iron
def rail(r, z, side, drop=0.): return DIAG*r+SIDE*1.5*side+UP*(z-.26-drop)
def hoist():
    (rf, zf), (rb, zb), (rt, zt) = HOIST['foot'], HOIST['bend'], HOIST['top']; legs = [((rf+.75, zf-1.13+.36), (rb, zb)), ((rb, zb), (rt-1.05, zt))]
    u = V((rf-rb, zf-zb)).normalized(); legs[0] = ((rf+u.x*.35, zf+u.y*.35), (rb, zb))
    for s in (-1, 1):
        tint(.60)
        for i, ((r0, z0), (r1, z1)) in enumerate(legs):
            L = math.hypot(r1-r0, z1-z0); n = max(2, round(L/1.6)); depth = .95; nr, nz = (z1-z0)/L, (r0-r1)/L  # into the truss
            nr, nz = (-nr, -nz) if nz > 0 else (nr, nz)
            top = lambda t: rail(r0+(r1-r0)*t, z0+(z1-z0)*t, s); low = lambda t: top(t)+DIAG*nr*depth+UP*nz*depth
            beam(IRON, top(0), top(1), .15, .20); start = 2/n if i == 0 else 0.
            beam(IRON, low(start), low(1), .13); tint(.85); beam(WORK, top(0)+UP*.14, top(1)+UP*.14, .07); tint(.60)
            for j in range(n+1):
                if j/n < start-.01: continue
                beam(IRON, top(j/n), low(j/n), .09)
                if j < n: beam(IRON, low(j/n) if j % 2 else top(j/n), top((j+1)/n) if j % 2 else low((j+1)/n), .08)
        # The endless chain that pulls the pan, beside each rail.
        tint(.8); q = [rail(*legs[0][0], s)+SIDE*.2*s, rail(rb, zb, s)+SIDE*.2*s, rail(rt-1.0, zt, s)+SIDE*.2*s]
        for a, b in zip(q, q[1:]): beam(SOOT, a+UP*.2, b+UP*.2, .06, .05)
        for p in (q[0], q[-1]): tint(.62); tube(IRON, [p-SIDE*.05, p+SIDE*.05], .26, 14)
    # Ties under the pan's way, bents to the ground and feet on the shoulder.
    L = math.hypot(rf-rb, zb-zf); n = 9; tint(.6)
    for j in range(3, n+1):
        t = j/n; r, z = rf+(rb-rf)*t, zf+(zb-zf)*t; k = DIAG*((zf-zb)/L*.95)+UP*((rb-rf)/L*.95)
        beam(IRON, rail(r, z, -1)+k, rail(r, z, 1)+k, .12)
        if j < n: r2, z2 = rf+(rb-rf)*(j+1)/n, zf+(zb-zf)*(j+1)/n; beam(IRON, rail(r, z, -1)+k, rail(r2, z2, 1)+k, .08)
    for r in (17.6, 15.0):
        z = zf+(zb-zf)*(rf-r)/(rf-rb)-1.35; a, b = [DIAG*r+SIDE*1.55*s for s in (-1, 1)]
        for p in (a, b): beam(IRON, p+UP*.1, p+UP*z, .26, .26); box(CON, p+UP*.25, (.8, .8, .4), math.pi/4)
        m = max(2, round(z/2.8))
        for i in range(m):
            z0, z1 = z*i/m+(.3 if i == 0 else 0), z*(i+1)/m; beam(IRON, a+UP*z1, b+UP*z1, .12); beam(IRON, a+UP*z0, b+UP*z1, .09); beam(IRON, b+UP*z0, a+UP*z1, .09)
    for i in range(4): z0, z1 = .8+i*2., 2.8+i*2.; [beam(IRON, DIAG*17.6+SIDE*1.55*s+UP*z0, DIAG*15.+SIDE*1.55*s+UP*z1, .09) for s in (-1, 1)]
    for r in (11.9, 9.3):
        for s in (-1, 1): z = SHOULDER+(CROWN-SHOULDER)*(R-r)/(R-MOUTH-.75); beam(IRON, DIAG*r+SIDE*1.5*s+UP*z, rail(r, zt, s, .9 if r < rb else 0), .18); box(IRON, DIAG*r+SIDE*1.5*s+UP*(z+.08), (.5, .5, .14), math.pi/4)
    beam(IRON, rail(11.9, zt, -1, .95), rail(11.9, zt, 1, .95), .12); beam(IRON, rail(13.6, zt, -1, .95), rail(13.6, zt, 1, .95), .12)
    # Its engine at the foot, with a chain up to the rail.
    p = DIAG*20.4+SIDE*3.5; tint(.66); box(CON, p+UP*.25, (2.4, 1.6, .4), math.pi/4); tint(.62); tube(RUST, [p-DIAG*.8+UP*1.0, p+DIAG*.5+UP*1.0], .5, 18); tube(IRON, [p+DIAG*.75-SIDE*.75+UP*1.05, p+DIAG*.75-SIDE*.62+UP*1.05], .7, 24); tube(SHEET, [p-DIAG*.55+UP*1.4, p-DIAG*.55+UP*3.2], .13, 10)


def pan(origin):
    """The brick-lined pan hanging on its axle, long side along the hoist. Tipping turns it towards the mouth."""
    L, W, h0, h1 = PAN_LONG/2, PAN_WIDE/2, -.80, -.30; c = origin
    ring = lambda l, w, z: [c+DIAG*l*x+SIDE*w*y+UP*z for x, y in g.SQUARE]
    tint(.66, .08); a, b = ring(L-.16, W-.14, h0), ring(L, W, h1); faces(RUST, a+b, [(0, 3, 2, 1)] + g.CUBE[2:]); tint(.6, .06)
    i0, i1 = ring(L-.32, W-.32, h0+.12), ring(L-.14, W-.14, h1); faces(REF, b+i1, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); faces(REF, i0+i1, [tuple(reversed(f)) for f in g.CUBE[2:]]); faces(REF, i0, [(0, 1, 2, 3)]); faces(REF, i0, [(3, 2, 1, 0)])
    tint(.58)
    for s in (-1, 1): beam(IRON, c+SIDE*s*(W+.04)+UP*(h0+.05), c+SIDE*s*(W+.04)+UP*.06, .5, .07); tube(WORK, [c+SIDE*s*(W-.02), c+SIDE*s*1.42], .11, 12)
    lip = c-DIAG*(L+.22)+UP*(h1-.05); box(IRON, lip, (.5, .9, .08), math.pi*.75)
def car(origin):
    tint(.62)
    for s in (-1, 1):
        c = origin+SIDE*1.5*s; box(IRON, c+UP*.10, (1.5, .16, .30), math.pi*.75); box(IRON, c+UP*.02-SIDE*.1*s, (.5, .12, .4), math.pi*.75)
        for d in (-.52, .52): tube(WORK, [c+DIAG*d-SIDE*.06+UP*.04, c+DIAG*d+SIDE*.06+UP*.04], .19, 14)


# ------------------------------------------------------------------ the services
def flange(p, d, r, w=.10): d = V(d).normalized(); p = V(p); tube(IRON, [p-d*w/2, p+d*w/2], r, 20)
def saddle(p, r, foot=.1):
    p = V(p); box(CON, (p.x, p.y, foot+.15), (.8, .8, .4)); beam(IRON, (p.x, p.y, foot+.3), (p.x, p.y, p.z-r+.05), .2)
def services():
    # Blast: from the Ventilation at the east edge into a ring of nozzles.
    tint(.70); y = 11.; pipe = [(20, y, 1.05), (15.9, y, 1.05), (14.05, 9.75, 1.05), (14.05, 9.75, 4.9), (10.75, 7.6, 4.9)]
    tube(WORK, pipe, .42, 20, .7); r = R+.95; arc(WORK, r, 4.9, 125, 415, .36)
    tint(.58); box(IRON, (19.96, y, 1.05), (.08, 1.3, 1.3)); [flange((x, y, 1.05), (1, 0, 0), .56) for x in (19.6, 17.8)]; saddle((18.6, y, 1.05), .42); saddle((16.3, y, 1.05), .42); flange((14.05, 9.75, 3.0), (0, 0, 1), .56)
    for a in (125, 415): p = at(r, a, 4.9); q = at(1, a+90); tube(IRON, [p-q*.06, p+q*.06], .46, 18)
    for i in range(22):
        a = 131+13.2*i
        if a > 412: break
        tint(.72); tube(WORK, [at(r, a, 4.6), at(r-.05, a, 3.95), at(R-.1, a, 3.72)], .13, 10, .2); tint(.56); box(IRON, at(R+.10, a, 3.74), (.16, .46, .46), math.radians(a))
        if i % 2 == 0: beam(IRON, at(R-.1, a+6.6, 4.46), at(r+.25, a+6.6, 4.46), .16); beam(IRON, at(R-.1, a+6.6, 3.75), at(r, a+6.6, 4.42), .1)
    # Heat: a brick flue from the Heat Source at the north edge into the base.
    x = -7.; tint(.78, .03); y0, y1 = 20., 11.2
    box(BRICK, (x, (y0+y1)/2, .85), (1.7, y0-y1, 1.6)); n = 6; w = .85
    prof = [(w*math.cos(math.pi*i/n), 1.62+.5*math.sin(math.pi*i/n)) for i in range(n+1)]
    faces(BRICK, [V((x+u, yy, z)) for yy in (y0, y1) for u, z in prof], [(i, i+1, n+2+i, n+1+i) for i in range(n)]+[tuple(reversed(range(n+1)))])
    tint(1); box(SOOT, (x, y0-.022, 1.05), (.95, .04, .95)); tint(.6)
    for yy in (19.7, 17.6, 15.5, 13.4): beam(IRON, (x-.9, yy, .1), (x-.9, yy, 1.75), .1, .12); beam(IRON, (x+.9, yy, .1), (x+.9, yy, 1.75), .1, .12); beam(IRON, (x-.9, yy, 1.75), (x-.4, yy, 2.17), .1); beam(IRON, (x-.4, yy, 2.17), (x+.4, yy, 2.17), .1); beam(IRON, (x+.4, yy, 2.17), (x+.9, yy, 1.75), .1)
    # Carbon: a screw from the hopper at the north edge, a bucket lift, and a steep chute to the shoulder.
    x = 9.; tint(.68); tube(RUST, [(x, 17.1, 1.2), (x, 12.7, 1.2)], .34, 16); flange((x, 17.05, 1.2), (0, 1, 0), .46); flange((x, 14.9, 1.2), (0, 1, 0), .44); saddle((x, 16.0, 1.2), .34); saddle((x, 13.9, 1.2), .34)
    tint(.72); box(SHEET, (x, 12.2, 9.7), (1.0, 1.3, 19.2)); tint(.6)
    for i in range(11): box(IRON, (x, 12.2, .5+i*1.86), (1.12, 1.42, .12))
    for sx in (-.53, .53):
        for sy in (-.68, .68): beam(IRON, (x+sx, 12.2+sy, .1), (x+sx, 12.2+sy, 19.3), .1)
    box(IRON, (x, 12.2, 19.4), (1.2, 1.5, .2)); tube(IRON, [(x-.75, 12.2, 18.5), (x+.75, 12.2, 18.5)], .42, 16); box(CON, (x, 12.2, .2), (1.8, 2.0, .3))
    a, b = V((x, 11.65, 17.9)), V((8.05, 7.65, SHOULDER+.55)); tint(.7); beam(SHEET, a, b, .62, .62); tint(.58); box(IRON, b, (.95, .95, .5), .7)
    for t in (.25, .55, .82): p = a+(b-a)*t; dd = (b-a).normalized()*.05; beam(IRON, p-dd, p+dd, .76, .76)
    for z in (6.2, 10.4): beam(IRON, (x-.5, 11.6, z), (x-.9, math.sqrt(R*R-(x-.9)**2)-.05, z), .14); beam(IRON, (x+.5, 11.6, z), (x+.2, math.sqrt(R*R-(x+.2)**2)-.05, z), .14)
    # Smoke: from the shoulder over to the dust catcher, then along to the stack.
    dc = V((16.3, -1.4, 0)); u = at(10.6, -7); tint(.66); tube(RUST, [(u.x, u.y, SHOULDER+.2), (u.x, u.y, 17.2), (dc.x, dc.y, 17.2), (dc.x, dc.y, 12.6)], .72, 22, 1.1)
    flange((u.x, u.y, SHOULDER+.95), (0, 0, 1), .92, .16); flange((13.4, u.y+(dc.y-u.y)*.5, 17.2), (1, 0, 0), .88, .14); flange((dc.x, dc.y, 13.4), (0, 0, 1), .88, .14)
    c = (dc.x, dc.y); tint(.64, .05); shell(RUST, c, [(3.0, .42), (5.6, 2.35), (10.9, 2.35), (12.7, .8)], 32); tint(.58)
    for z in (5.6, 7.4, 9.2, 10.9): g.lathe(IRON, c, [(z-.09, 2.3), (z-.09, 2.46), (z+.09, 2.46), (z+.09, 2.3)], 32, False)
    for sx, sy in g.SQUARE: beam(IRON, (c[0]+sx*1.95, c[1]+sy*1.95, .1), (c[0]+sx*1.62, c[1]+sy*1.62, 6.4), .24, .24); box(CON, (c[0]+sx*1.95, c[1]+sy*1.95, .28), (.75, .75, .4))
    for i in range(4): (ax, ay), (bx, by) = g.SQUARE[i], g.SQUARE[(i+1) % 4]; beam(IRON, (c[0]+ax*1.9, c[1]+ay*1.9, .6), (c[0]+bx*1.72, c[1]+by*1.72, 4.4), .09); beam(IRON, (c[0]+ax*1.72, c[1]+ay*1.72, 4.4), (c[0]+bx*1.72, c[1]+by*1.72, 4.4), .12)
    tube(IRON, [(*c, 3.1), (*c, 2.1)], .30, 14); tint(.6, .05); box(RUST, (*c, 1.1), (1.7, 2.4, .9)); tint(.45); box(SOOT, (*c, 1.5), (1.5, 2.2, .16)); tint(.6)
    for sy in (-.7, .7): tube(IRON, [(c[0]-.85, c[1]+sy, .36), (c[0]+.85, c[1]+sy, .36)], .26, 14)
    lattice((dc.x+.02, 6.9), .1, 9.1, 1.3, .15, .075); beam(IRON, (dc.x-.75, 6.9, 9.2), (dc.x+.75, 6.9, 9.2), .3, .2)
    tint(.66); tube(RUST, [(dc.x, dc.y+2.2, 9.9), (dc.x, dc.y+2.6, 9.9)], .62, 20)
    tint(.58); flange((dc.x, dc.y+2.55, 9.9), (0, 1, 0), .76, .13)
    p = at(R+.05, LANCE_AT, 6.55); q = at(1, LANCE_AT); tint(.56); tube(IRON, [p-q*.1, p+q*.12], .42, 18); tint(.45); tube(IRON, [p+q*.10, p+q*.18], .30, 18) # The blanked-off opening for a small lance.
    # Water: the high tank on its tower, a ring round the rim, and the way back down.
    w = (-16.4, -11.6); lattice(w, .1, 14.6, 3.0, .22, .11, 2.6); tint(.62); box(IRON, (*w, 14.7), (4.0, 4.0, .24)); tint(.80); lathe(WOOD, w, [(14.82, 2.0), (17.3, 1.9)], 28); tint(.6)
    for z in (15.1, 15.8, 16.5, 17.1): lathe(IRON, w, [(z-.05, 1.9), (z-.05, 2.05), (z+.05, 2.05), (z+.05, 1.9)], 28, False)
    tint(.62); lathe(SHEET, w, [(17.3, 2.2), (18.4, .1)], 28, False); lathe(SHEET, w, [(17.3, 1.8), (17.3, 2.2)], 28, False)
    tint(.75); q = at(R+.22, 215, 12.5); tube(WORK, [(w[0]+1.2, w[1]+.9, 14.7), (w[0]+1.2, w[1]+.9, 13.6), (q.x, q.y, 13.6), (q.x, q.y, 12.5)], .15, 12, .3); arc(WORK, R+.24, 12.5, 124, 416, .10); q = at(R+.24, 228, 12.5); tube(WORK, [q, at(R+.24, 228, 4.2), at(BASE+.5, 228, 2.9), at(BASE+.5, 228, 1.35), at(BASE+2.6, 224, 1.35), at(BASE+2.6, 224, .95)], .11, 10, .25)
    q = at(BASE+2.6, 224); tint(.72); lathe(WOOD, (q.x-.5, q.y-.4), [(.12, 1.0), (1.0, 1.08), (1.0, .95), (.7, .93)], 22, False); tint(.35); disc(SOOT, (q.x-.5, q.y-.4), .78, .94, 20); tint(.6); [lathe(IRON, (q.x-.5, q.y-.4), [(z-.04, 1.0), (z-.04, 1.12), (z+.04, 1.12), (z+.04, 1.0)], 22, False) for z in (.32, .82)]
    tint(.7); tube(WORK, [(q.x-1.4, q.y-.6, .3), (w[0]-.6, q.y-.6, .3), (w[0]-1.2, w[1]-.6, .4)], .10, 10, .2)
    tint(.7); tube(WORK, [(w[0]-1.2, w[1]-.6, .4), (w[0]-1.2, w[1]-.6, 14.8)], .13, 10)
    # South: a rack carries cooling water from the tower round to the slag pot, and two more pipes back from the east side.
    y, z = -14.95, 3.5; x0, x1 = -5.2, 11.6; n = 5
    for i in range(n):
        x = x0+(x1-x0)*i/(n-1); tint(.62)
        for s in (-.72, .72): beam(IRON, (x, y+s, .1), (x, y+s, z+.05), .16); box(CON, (x, y+s, .14), (.42, .42, .26))
        beam(IRON, (x, y-.9, z), (x, y+.9, z), .14); beam(IRON, (x, y-.72, 2.0), (x, y+.72, 3.3), .07)
        if i < n-1:
            for s in (-.72, .72): beam(IRON, (x, y+s, z-.1), (x+(x1-x0)/(n-1), y+s, z-.1), .10)
    near_tower = (w[0]+1.6, w[1]-1.6)
    for m, dy, r, v in ((WORK, -.5, .20, .74), (RUST, .02, .26, .62), (WORK, .52, .13, .8)):
        h = z+.08+r; tint(v, .25 if m == RUST else 0)
        end = [(x1+.5, y+dy, h), (x1+.5, y+dy, .3)] if dy < 0 else [(x1+1.0, y+dy, h), (x1+1.0, y+dy, .3)] if dy < .1 else [(x1+.2, y+dy, h), (x1+.2, -13.4, h), (x1+.2, -13.4, 2.4)]
        tube(m, [(near_tower[0]+dy, near_tower[1]-.5, .3), (near_tower[0]+dy, near_tower[1]-.5, h), (near_tower[0]+dy, y+dy, h), *end], r, 12, .3)
    for x in (-3.0, 2.2, 7.4): tint(.6); [flange((x, y+dy, z+.08+r), (1, 0, 0), r+.12) for dy, r in ((-.5, .20), (.02, .26))]


# ------------------------------------------------------------------ the yard
def stack_of(m, c, n, size, rnd, shades=(.6, .85), warm=0.):
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                if k == n[2]-1 and rnd.random() < .35: continue
                tint(rnd.uniform(*shades), warm); box(m, (c[0]+(i-(n[0]-1)/2)*size[0]*1.05, c[1]+(j-(n[1]-1)/2)*size[1]*1.05, .1+size[2]*(k+.5)), [s*.97 for s in size], rnd.uniform(-.03, .03))
def scrap(c, rx, ry, h, count, seed):
    """A heap: a mound of rust with plates, bars, pipes, wheels and drums sticking out of it."""
    rnd = random.Random(seed); n = 18 if not far() else 10; rows = 5; pts = []
    for j in range(rows+1):
        t = j/rows
        for i in range(n): a = math.tau*i/n; k = (1-t)*rnd.uniform(.88, 1.06); pts.append(V((c[0]+rx*k*math.cos(a), c[1]+ry*k*math.sin(a), .08+h*(1-(1-t)**1.7)*rnd.uniform(.86, 1.0) if j else .08)))
    tint(.55, .7); faces(RUST, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(rows) for i in range(n)])
    if far(): return
    for q in range(count if near() else count//2):
        a, k = rnd.uniform(0, math.tau), math.sqrt(rnd.random())*.94; z = .08+h*(1-k**1.7)*.93; p = V((c[0]+rx*k*math.cos(a), c[1]+ry*k*math.sin(a), z)); d = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.25, .5))).normalized()
        tint(rnd.uniform(.45, .9), rnd.uniform(.25, 1.)); kind = rnd.random(); L = rnd.uniform(.5, 1.7)
        lim = lambda e: V((max(-19.3, min(19.3, e.x)), max(-19.3, min(19.3, e.y)), max(.35, e.z)))
        if kind < .34: beam(RUST, lim(p-d*L/2), lim(p+d*L/2), rnd.uniform(.08, .2), rnd.uniform(.08, .24))
        elif kind < .60: beam(rnd.choice((RUST, RUST, RUST, SHEET)), lim(p-d*L/2), lim(p+d*L/2), rnd.uniform(.5, 1.0), .05)
        elif kind < .80: tube(rnd.choice((RUST, RUST, IRON)), [lim(p-d*L/2), lim(p+d*L/2)], rnd.uniform(.07, .16), 9)
        elif kind < .92: p = lim(p); p.z = max(p.z, .56); tube(RUST, [p-d*.08, p+d*.08], rnd.uniform(.25, .45), 14)
        else: p = lim(p); p.z = max(p.z, .56); tube(RUST, [lim(p-d*.42), lim(p+d*.42)], .29, 14)
def bales(c, n, seed):
    rnd = random.Random(seed); cols = ((.42, .50, .56), (.60, .34, .27), (.55, .55, .50), (.38, .44, .36), (.62, .52, .34))
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(rnd.randint(1, n[2])):
                TINT[:] = rnd.choice(cols); p = V((c[0]+(i-(n[0]-1)/2)*1.75, c[1]+(j-(n[1]-1)/2)*1.35, .1+.78*(k+.5))); a = rnd.uniform(-.06, .06); box(SHEET, p, (1.62, 1.22, .74), a)
                if near():
                    for q in range(5): TINT[:] = [t*.8 for t in rnd.choice(cols)]; e = V((rnd.uniform(-.7, .7), rnd.uniform(-.5, .5), rnd.uniform(-.3, .36))); box(SHEET, p+e, (rnd.uniform(.3, .9), rnd.uniform(.3, .8), rnd.uniform(.1, .3)), rnd.uniform(-.4, .4))
def skip(c, turn, seed, load=True):
    """An iron skip with sloping ends and a load of scrap."""
    r = Matrix.Rotation(turn, 3, 'Z'); q = lambda x, y, z: V((*c, .1))+r@V((x, y, z)); w, l, h = 1.15, 2.6, 1.5; tint(.60, .06)
    a, b = [q(x*w, y*(l-.7), .18) for x, y in g.SQUARE], [q(x*w, y*l, h) for x, y in g.SQUARE]; faces(RUST, a+b, g.CUBE[2:]+[g.CUBE[0]]); faces(RUST, [p+(q(0, 0, p.z-.1)-p)*.04 for p in a+b], [tuple(reversed(f)) for f in g.CUBE[2:]]); tint(.5)
    for i in range(4): beam(IRON, b[i], b[(i+1) % 4], .1)
    for y in (-1.3, 0, 1.3): [beam(IRON, q(x*w, y, .2), q(x*w, y, h), .09) for x in (-1.03, 1.03)]
    for y in (-1.2, 1.2): beam(IRON, q(-1, y, .09), q(1, y, .09), .18)
    if load:
        rnd = random.Random(seed); tint(.55, .7); faces(RUST, [p-UP*.35 for p in b]+[q(.1, .2, h+.25)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        for i in range(16 if near() else 7 if not far() else 0): x, y = rnd.uniform(-.8, .8), rnd.uniform(-1.9, 1.9); d = r@V((rnd.uniform(-.5, .5), rnd.uniform(-1, 1), rnd.uniform(-.2, .3))).normalized()*rnd.uniform(.3, .7); tint(rnd.uniform(.5, .95), rnd.uniform(.3, .9)); beam(RUST, q(x, y, h-.05)-d, q(x, y, h+.12)+d, rnd.uniform(.08, .5), .08)
def shed(c, w, l, h):
    """The crew's shed: boards, a corrugated iron roof, a door and a chimney."""
    tint(.62); box(CON, (*c, .16), (w+.3, l+.3, .16)); tint(.70); x, y = c
    for sx in (-1, 1): box(WOOD, (x+sx*w/2, y, h/2+.15), (.10, l, h))
    ridge = h+1.15
    for sy in (-1, 1):
        yy = y+sy*l/2; pts = [V((x+u, yy+v, z)) for v in (-.05, .05) for u, z in ((-w/2, .2), (w/2, .2), (w/2, h+.12), (0, ridge), (-w/2, h+.12))]; faces(WOOD, pts, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)])
    tint(.52)
    if not far():
        for i in range(int(l/.62)+1):
            for sx in (-1, 1): beam(WOOD, (x+sx*(w/2+.07), y-l/2+i*.62, .2), (x+sx*(w/2+.07), y-l/2+i*.62, h+.08), .05)
    rnd = random.Random(12); n = 11
    for i in range(n):
        y0, y1 = y-l/2-.3+(l+.6)*i/n, y-l/2-.3+(l+.6)*(i+1)/n+.04
        for sx in (-1, 1): tint(rnd.uniform(.5, .8), rnd.uniform(.1, .7)); e = .012*(i % 2); hexa(RUST if rnd.random() < .6 else SHEET, [V((x+sx*u, yy, z+dz+e)) for dz in (0, .05) for u, yy, z in ((0, y0, ridge+.02), (w/2+.4, y0, h+.02), (w/2+.4, y1, h+.02), (0, y1, ridge+.02))])
    tint(1); box(SOOT, (x+w/2+.06, y-l*.22, 1.25), (.05, 1.0, 2.05)); tint(.6); box(WOOD, (x+w/2+.55, y-l*.22-.62, 1.25), (1.0, .06, 2.05), .3)
    for yy in (y+l*.12, y+l*.32): tint(1); box(SOOT, (x+w/2+.06, yy, 1.9), (.05, .9, .8)); tint(.7); box(WOOD, (x+w/2+.09, yy, 1.9), (.05, .07, .8)); box(WOOD, (x+w/2+.09, yy, 1.45), (.08, 1.05, .08))
    tint(.62); tube(RUST, [(x-.6, y+l*.3, h+.4), (x-.6, y+l*.3, ridge+1.3)], .14, 10); tube(RUST, [(x-.6, y+l*.3, ridge+1.35), (x-.6, y+l*.3, ridge+1.45)], .24, 12)
def paving():
    rnd = random.Random(2); n = 10; tint(.40, .02); box(CON, (0, 0, .03), (39.96, 39.96, .06))
    for i in range(n):
        for j in range(n):
            x, y = -18+4*i, -18+4*j
            if math.hypot(x, y) < 10.5: continue
            tint(rnd.uniform(.40, .56), rnd.uniform(0, .06)); box(CON, (x, y, .06), (3.93, 3.93, .08+rnd.uniform(0, .02)))
def yard():
    rnd = random.Random(21); paving()
    # North-west: the bunker for solid iron, with a hand crane that swings it over to the pan.
    x0, x1, y0, y1 = -14.0, -9.6, 16.5, 19.7; tint(.72)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y0), (x0, y1))):
        for k in range(5): tint(.58+.06*((k*3) % 4)); beam(WOOD, (*a, .3+k*.36), (*b, .3+k*.36), .12, .34)
        for t in (0, .5, 1): tint(.6); p = V((*a, 0))+(V((*b, 0))-V((*a, 0)))*t; beam(IRON, p+UP*.1, p+UP*2.05, .18)
    scrap(((x0+x1)/2, (y0+y1)/2-.1), 1.9, 1.35, 1.7, 40, 5)
    m = V((-14.9, 18.9, 0)); tint(.62); box(CON, m+UP*.2, (1.2, 1.2, .3)); beam(IRON, m, m+UP*5.6, .26); d = V((-.55, -.83, 0)).normalized(); beam(IRON, m+UP*5.2, m+d*3.0+UP*5.5, .16, .22); beam(IRON, m+UP*2.6, m+d*2.2+UP*5.3, .13); tint(.85); q = m+d*2.8; beam(WORK, q+UP*5.4, q+UP*3.6, .05); tint(.6, .05); lathe(RUST, (q.x, q.y), [(2.5, .45), (3.3, .55)], 14); disc(IRON, (q.x, q.y), 2.52, .45, 14); beam(IRON, q+UP*3.3, q+UP*3.65, .08)
    # West: the crew's shed. The strip between it and the edge is where a runner for iron passes.
    shed((-16.7, -2.6), 4.0, 8.6, 2.7)
# The loose stock. Each piece is a node of its own, so a runner to a moved port can take its place (molten_runners.gd).
def bricks_west():
    rnd = random.Random(31); stack_of(BRICK, (-17.2, 4.6), (3, 3, 3), (1.15, 1.0, .62), rnd, (.72, .95), .02); stack_of(REF, (-17.4, 8.1), (3, 2, 2), (1.15, .95, .62), rnd, (.36, .5), .05)
def spare_pans():
    for p, z in ((V((-16.4, -17.2, 0)), .95), (V((-16.4, -17.2, 0)), 1.62)): pan_spare(p, z)
    slag_pot(V((-13.2, -17.9, 0)), .95)
def moulds_and_plate():
    rnd = random.Random(32); stack_of(IRON, (-5.6, -17.6), (3, 3, 2), (1.0, 1.0, .85), rnd, (.5, .72), .05); stack_of(RUST, (-1.4, -17.7), (1, 2, 5), (3.6, 1.5, .16), rnd, (.45, .8), .08)
def pipes_south():
    rnd = random.Random(33)
    for k in range(3):
        for i in range(6-k): tint(rnd.uniform(.5, .8), .08); yy = -18.9+.52*i+.26*k; tube(RUST if (i+k) % 3 else WORK, [(1.2, yy, .42+.45*k), (6.0, yy, .42+.45*k)], .24, 12)
    for xx in (1.8, 5.4): tint(.6); beam(WOOD, (xx, -19.3, .16), (xx, -15.9, .16), .2, .14)
def cars_south(): bales((8.9, -17.9), (2, 2, 3), 8)
def heap(): scrap((15.6, -15.4), 4.1, 4.2, 3.4, 190, 6)
def skip_outer(): skip((17.9, -8.0), 0., 7)
def skip_inner(): skip((14.9, -8.4), .12, 13)
def cars_east(): bales((17.4, 3.6), (2, 2, 3), 31)
def cars_northeast(): bales((18.4, 7.6), (1, 2, 2), 3)
def blocks_north(): stack_of(REF, (12.5, 17.7), (2, 3, 3), (1.15, .95, .6), random.Random(34), (.34, .5), .05)
def bricks_north():
    rnd = random.Random(35); stack_of(BRICK, (5.0, 18.0), (3, 2, 2), (1.1, .95, .6), rnd, (.7, .9), .02); stack_of(WOOD, (0.9, 18.4), (2, 1, 4), (2.2, .9, .22), rnd, (.55, .8))
LOOSE = (bricks_west, spare_pans, moulds_and_plate, pipes_south, cars_south, heap, skip_outer, skip_inner, cars_east, cars_northeast, blocks_north, bricks_north)
def pan_spare(p, z): pan(p+UP*z)


# ------------------------------------------------------------------ what glows
def hot():
    tint(1); disc(HOT, O, BATH, R-1.6, 48)
def embers():
    lathe(EMBER, O, [(RIM-.1, MOUTH-.012), (12.5, MOUTH-.012), (12.2, MOUTH+.48), (11.9, R-1.52), (BATH-.05, R-1.72)], 64, False)
def lid_embers():
    n = sides(48); z = RIM-.0; faces(EMBER, [at(LID-.6, 360*i/n, z+.035) for i in range(n)], [tuple(reversed(range(n)))])
def pan_hot(c):
    r = [c+DIAG*(PAN_LONG/2-.2)*x+SIDE*(PAN_WIDE/2-.2)*y+UP*-.42 for x, y in g.SQUARE]; q = V.cross(r[1]-r[0], r[2]-r[0]).z; faces(HOT, r, [(0, 1, 2, 3) if q > 0 else (3, 2, 1, 0)])
def stream():
    """The iron falling from the tipped pan into the bath."""
    r = 7.0; tube(HOT, [DIAG*(r+.45)+UP*15.35, DIAG*(r+.1)+UP*15.1, DIAG*(r-.12)+UP*13.2, DIAG*(r-.2)+UP*(BATH-.1)], .17, 10, .5)
def carbon_pipe():
    x = 9.; tint(.72); tube(WORK, [(x, 20, 1.2), (x, 17.05, 1.2)], .20, 14); tint(.58); [flange((x, y, 1.2), (0, 1, 0), .34, .10) for y in (19.94, 18.6, 17.2)]; saddle((x, 19.1, 1.2), .2)


# ------------------------------------------------------------------ what a found chamber comes with, and what follows it
LANCE_AT = 40.
DUST = V((16.3, -1.4, 0))
def starter_flue():
    """The small flue of a found chamber: from the dust catcher to its own stack."""
    dc = DUST
    st = V((16.7, 16.2, 0)); tint(.66); tube(RUST, [(dc.x, dc.y+2.6, 9.9), (dc.x, 7.4, 9.9), (st.x, 14.9, 9.9)], .62, 20, .5)
    for yy in (6.2, 10.4): flange((dc.x+(.0 if yy < 7.4 else .16), yy, 9.9), (0, 1, 0), .76, .13)
    c = (st.x, st.y); tint(.74); box(CON, (*c, .3), (4.6, 4.6, .5)); tint(.78, .03); lathe(BRICK, c, [(.5, 2.1), (2.6, 1.95), (3.0, 1.62)], 28, False)
    prev = None
    for i in range(7): z0, z1 = 3.+2.6*i, 5.6+2.6*i; r0, r1 = 1.5-.055*i, 1.5-.055*(i+1); tint(.62+.06*((i*5) % 3), .06); lathe(RUST, c, [(z0, r0), (z1, r1)], 28); tint(.56); lathe(IRON, c, [(z1-.08, r1-.03), (z1-.08, r1+.10), (z1+.08, r1+.10), (z1+.08, r1-.03)], 28, False)
    top = 3.+2.6*7; tint(.4); lathe(SOOT, c, [(top+.05, 1.12), (top+.05, 1.0), (top-2.5, 1.0)], 24, False); tint(.75)
    for a in (45, 165, 285): p = at(1.3, a); q = at(1, a); beam(WORK, V((*c, 15.6))+p, V((max(-19.7, min(19.7, c[0]+q.x*6)), max(-19.7, min(19.7, c[1]+q.y*6)), .3)), .045)
def fume_duct():
    """Where the smoke goes without that flue: down to the Ventilation at the east edge, which has an Exhaust of its own."""
    x, y = 17.7, 12.75; tint(.66); tube(RUST, [(DUST.x, DUST.y+2.6, 9.9), (DUST.x, 7.4, 9.9), (x, y, 9.9), (x, y, 2.9), (20, y, 2.9)], .62, 20, .8); tint(.58)
    flange((DUST.x, 6.2, 9.9), (0, 1, 0), .76, .13); [flange((x, y, z), (0, 0, 1), .76, .13) for z in (4.6, 8.4)]; flange((19.7, y, 2.9), (1, 0, 0), .78, .14); box(IRON, (19.96, y, 2.9), (.08, 1.7, 1.7))
    tint(.6); beam(IRON, (18.9, y, .1), (18.9, y, 2.3), .2); box(CON, (18.9, y, .2), (.8, .8, .3)); lattice((x, y), .1, 1.9, 1.0, .12, .06); beam(IRON, (x-.6, y, 1.95), (x+.6, y, 1.95), .16)
    rnd = random.Random(5); stack_of(REF, (17.6, 17.6), (3, 3, 2), (1.15, .95, .6), rnd, (.34, .5), .05); stack_of(WOOD, (14.9, 14.7), (1, 2, 3), (1.9, 1.0, .3), rnd, (.6, .85), .05)
def starter_lance():
    """The undersized lance of a found chamber: a hand-filled hopper and a small air bottle on a skid, and a thin pipe that
    a mast holds at the opening above the blast ring."""
    p = at(R+.05, LANCE_AT, 6.55); m = V((12.75, 13.6, 0)); hold = V((m.x, m.y, 8.75)); d = (p-hold).normalized()
    tint(.55); box(CON, (m.x, m.y, .2), (1.5, 1.5, .3)); lattice((m.x, m.y), .3, 9.2, .8, .11, .055, 1.5); tint(.6)
    if not far(): # The carriage, its hand winch and the clamp.
        box(IRON, hold+UP*.02, (1.0, 1.0, .22), .5); tube(IRON, [hold-d*.35, hold+d*.35], .26, 14); tube(IRON, [V((m.x-.62, m.y-.2, 1.5)), V((m.x-.62, m.y+.45, 1.5))], .16, 12); beam(IRON, (m.x-.62, m.y+.5, 1.5), (m.x-.62, m.y+.5, 1.95), .05)
        tube(WORK, [(m.x-.55, m.y+.1, 1.6), (m.x-.55, m.y+.1, 9.3)], .03, 6)
    tint(.86); tube(WORK, [hold-d*1.5, p-d*.9], .15, 12); tint(.6); tube(IRON, [p+d*-.55, p+d*.25], .27, 14); flange(p-d*.5, d, .40, .12)
    # The skid: hopper, screw box and air bottle.
    c = V((10.95, 15.75, 0)); tint(.6)
    for sy in (-.62, .62): beam(IRON, (c.x-1.0, c.y+sy, .22), (c.x+2.9, c.y+sy, .22), .16, .2)
    for sx, sy in g.SQUARE: beam(IRON, (c.x+sx*.6, c.y+sy*.55, .3), (c.x+sx*.6, c.y+sy*.55, 1.5), .09)
    tint(.74); w = [(.28, .7), (.82, 1.45), (.82, 2.15)]
    for (r0, z0), (r1, z1) in zip(w, w[1:]):
        for (ax, ay), (bx, by) in zip(g.SQUARE, g.SQUARE[1:]+g.SQUARE[:1]): faces(SHEET, [V((c.x+ax*r0, c.y+ay*r0, z0)), V((c.x+bx*r0, c.y+by*r0, z0)), V((c.x+bx*r1, c.y+by*r1, z1)), V((c.x+ax*r1, c.y+ay*r1, z1))], [(0, 1, 2, 3)])
    tint(.55); [beam(IRON, V((c.x+ax*.84, c.y+ay*.84, 2.15)), V((c.x+bx*.84, c.y+by*.84, 2.15)), .09) for (ax, ay), (bx, by) in zip(g.SQUARE, g.SQUARE[1:]+g.SQUARE[:1])]
    tint(.4); box(SOOT, (c.x, c.y, 1.92), (1.58, 1.58, .1)); lathe(SOOT, (c.x, c.y), [(1.97, .72), (2.36, .02)], 14, False)
    tint(.62); box(IRON, (c.x, c.y, .58), (.6, .6, .36)); tint(.7, .1); tube(RUST, [(c.x+1.25, c.y+.32, .78), (c.x+2.85, c.y+.32, .78)], .42, 18); tube(IRON, [(c.x+1.8, c.y-.42, .6), (c.x+2.4, c.y-.42, .6)], .26, 14); tint(.5)
    if not far(): flange((c.x+1.55, c.y+.32, .78), (1, 0, 0), .46, .08); flange((c.x+2.55, c.y+.32, .78), (1, 0, 0), .46, .08); tube(IRON, [(c.x+2.1, c.y-.42, .85), (c.x+2.1, c.y-.42, 1.25)], .05, 8); beam(IRON, (c.x+1.75, c.y-.42, 1.25), (c.x+2.45, c.y-.42, 1.25), .06)
    tint(.6); tube(WORK, [(c.x+.3, c.y, .58), (c.x+1.3, c.y, .58)], .09, 10); tint(.35); top = hold-d*1.5
    tube(SOOT, [(c.x, c.y-.3, .58), (c.x, c.y-1.1, .55), (m.x+.1, m.y+.75, .55), (m.x+.1, m.y+.75, 8.4), (top.x, top.y+.25, top.z+.35), top], .11, 10, .45)
def ruin():
    """Seen until the chamber is repaired: shell plates fallen off the lining, and what came down with them."""
    rnd = random.Random(8)
    for a0, a1, z0, z1 in ((276, 296, 6.5, 9.2), (318, 337, 6.3, 8.9), (338, 350, 8.9, 11.4), (236, 252, 8.7, 11.2), (150, 166, 6.6, 9.3)):
        tint(.62, .1); plate(BRICK, R+.05, R+.09, z0, z1, a0, a1, 6 if near() else 4); tint(.4)
        for a in (a0, a1): beam(IRON, at(R+.10, a, z0), at(R+.10, a+rnd.uniform(-1.4, 1.4), z1), .10)
    for a, w, lean in ((287, 2.6, 3.2), (311, 2.2, 2.7), (331, 2.4, 3.0), (243, 2.3, 2.6), (158, 2.4, 3.0)): # Leaning on the brick base.
        t = V((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)); foot = at(BASE+1.45, a, .16)+t*rnd.uniform(-.4, .4); tint(rnd.uniform(.5, .7), .25); q = at(BASE+.10, a+2, lean); n = (q-foot).cross(t).normalized()*.05; h = t*w/2
        faces(RUST, [foot-h, foot+h, q+h, q-h, foot-h+n, foot+h+n, q+h+n, q-h+n], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    for a, k in ((281, 16), (300, 12), (324, 16), (248, 10), (163, 12)):
        for i in range(k if near() else k//2 if not far() else 0): q = at(BASE+rnd.uniform(.8, 2.4), a+rnd.uniform(-4, 4), .2); tint(rnd.uniform(.55, .85), .05); box(BRICK, q, (rnd.uniform(.2, .5), rnd.uniform(.18, .32), rnd.uniform(.14, .3)), rnd.uniform(0, 3))
    tint(.5, .2); tube(RUST, [(11.2, -12.4, .32), (14.6, -10.9, .32)], .24, 12); tube(RUST, [(2.4, -16.0, .30), (5.6, -15.4, .30)], .2, 12)


COUNT = {}
def counted(f):
    n = sum(len(b.faces) for b in g.B.values()); f(); COUNT[f.__name__, g.LOD] = sum(len(b.faces) for b in g.B.values())-n


foot = lambda k: DIAG*HOIST[k][0]+UP*HOIST[k][1]
PARTS = [ # name, origin, drawing
    ('Steel', V((0, 0, 0)), lambda: [counted(f) for f in (yard, drum, tap_and_slag, lid_stand, hoist, services)]),
    ('CarbonPipe', V((0, 0, 0)), carbon_pipe),
    *(('Yard_'+f.__name__, V((0, 0, 0)), f) for f in LOOSE),
    ('StarterFlue', V((0, 0, 0)), starter_flue), ('FumeDuct', V((0, 0, 0)), fume_duct), ('StarterLance', V((0, 0, 0)), starter_lance), ('Ruin', V((0, 0, 0)), ruin),
    ('ChamberLid', HINGE, lid), ('LidHot', HINGE, lid_embers),
    ('ChamberHot', V((0, 0, 0)), lambda: (hot(), embers())), ('PourStream', V((0, 0, 0)), stream),
    ('LidWeights', V((0, 0, 0)), weights),
    ('LidCables', V((0, WY, HINGE.z)), lambda: cables(HINGE.z-1, HINGE.z)), ('WinchCables', V((0, WY, CABLE_FOOT)), lambda: cables(CABLE_FOOT, CABLE_FOOT+1)),
    ('HoistCar', foot('foot'), lambda: car(foot('foot'))), ('HoistPan', foot('foot'), lambda: pan(foot('foot'))), ('PanHot', foot('foot'), lambda: pan_hot(foot('foot'))),
]
PARENT = {'LidHot': 'ChamberLid', 'HoistPan': 'HoistCar', 'PanHot': 'HoistPan'}


def mesh_of(name, origin, draw, lod):
    g.LOD, g.B = lod, {}; draw(); parts = []
    for m, b in g.B.items():
        bmesh.ops.recalc_face_normals(b, faces=[k for k in b.faces if not k.smooth and len(k.edges) == 4 and all(len(e.link_faces) == 2 for e in k.edges)])
        bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.translate(b, verts=b.verts[:], vec=-origin)
        t = bpy.data.meshes.new(name+'_'+lod); b.to_mesh(t); t.materials.append(bpy.data.materials[m]); o = bpy.data.objects.new('part', t); bpy.context.scene.collection.objects.link(o); parts.append(o)
    if not parts: return None # Nothing big enough to draw from this far.
    with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_objects=parts, selected_editable_objects=parts): bpy.ops.object.join()
    me = parts[0].data; bpy.data.objects.remove(parts[0])
    for v in me.vertices: p = v.co+origin; assert abs(p.x) <= 20.001 and abs(p.y) <= 20.001 and -.001 <= p.z < 24, (name, lod, tuple(p))
    return me


def share_textures(path):
    """Point every picture at the file the other steelworks modules already use, by the picture's name."""
    import os; sys.path.insert(0, str(g.ROOT/'tools')); import dedupe_textures as D
    base = g.ROOT/'assets/buildings/furnace'; known = {i['name']: (base/i['uri']).resolve() for i in D.read_glb(base/'furnace_g2.glb')[0]['images']}
    document, binary = D.read_glb(path); uris = {}
    for i, name, _ in D.embedded_images(document, binary):
        file = known.get(name) or g.ROOT/'assets/buildings/steelworks/ventilation'/(name+'.png'); assert file.exists(), name
        uris[i] = Path(os.path.relpath(file, path.parent.resolve())).as_posix()
    D.write_glb(path, *D.externalise(document, binary, uris))


def keep_every_tint():
    """Blender 5.2's exporter turns vertex colours white for every material of a mesh but the first: it files the others under the layer's name instead of COLOR_0."""
    from io_scene_gltf2.blender.exp import primitive_extract as P
    kind = P.PrimitiveCreator; manage = kind._PrimitiveCreator__manage_color_attributes
    def fixed(self):
        real = [c['gltf_name'] for c in self.vc_infos if not c['forced']]
        if len(real) == 1: self.material_idxs_using_vc = dict.fromkeys(self.material_idxs_using_vc, real[0])
        manage(self)
    kind._PrimitiveCreator__manage_color_attributes = fixed


def material(name, colour, emission=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*colour, 1); bs.inputs['Roughness'].default_value = .85
    if emission: bs.inputs['Emission Color'].default_value = (*emission, 1); bs.inputs['Emission Strength'].default_value = 1.
    return m


def main(out):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    material(WOOD, (.30, .22, .15)); material(EMBER, (.10, .04, .02), (.62, .13, .02)); report = {}; nodes = {}; scene = bpy.context.scene.collection
    for name, origin, draw in PARTS:
        if name not in ('Steel', 'CarbonPipe'):
            e = nodes[name] = bpy.data.objects.new(name, None); scene.objects.link(e); up = nodes.get(PARENT.get(name)); e.parent = up
            e.location = origin-(next(o for n, o, _ in PARTS if n == PARENT[name]) if up else V((0, 0, 0)))
        for lod in g.DETAIL:
            me = mesh_of(name, origin, draw, lod)
            if me is None: continue
            o = bpy.data.objects.new(name+'_'+lod, me); scene.objects.link(o); o.parent = nodes.get(name); nodes[o.name] = o
            if len(me.color_attributes): me.color_attributes.active_color = me.color_attributes['Weathering']; me.color_attributes.render_color_index = me.color_attributes.active_color_index
            report[lod] = report.get(lod, 0)+len(me.polygons)
            if name == 'Steel': report['steel_'+lod] = len(me.polygons); report['height'] = round(max(v.co.z for v in me.vertices), 2) if lod == 'near' else report['height']
    marks = {'Port_iron': (-15, 20, .8), 'Port_molten_iron': (-20, 11, .8), 'Port_heat': (-7, 20, 1.05), 'Port_carbon': (9, 20, 1.2), 'Port_air': (20, 11, 1.05), 'Port_molten': (-11, -20, .8), 'ExhaustOutlet': (16.7, 16.2, 21.2),
             'CarbonHopperPlace': (9, 15, 0), 'HoistBend': foot('bend'), 'HoistTop': foot('top'), 'WinchControl': (0, 15.15, 1.15)}
    for name, p in marks.items(): e = nodes[name] = bpy.data.objects.new(name, None); e.location = p; scene.objects.link(e)
    for o in nodes.values(): o.select_set(True)
    path = out/'process_chamber_drum.glb'
    keep_every_tint()
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    share_textures(path); print('PROCESS_CHAMBER_DRUM', json.dumps(report)); print('PARTS', {' '.join(k): v for k, v in COUNT.items()})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
