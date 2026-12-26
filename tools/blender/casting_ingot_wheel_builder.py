"""The grade 1 Casting Mould on its 20 x 36 m plot: a casting wheel 17 m across that pours 24 small ingots at a time.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/casting_ingot_wheel_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/casting_ingot_wheel-v1.png. The owner, 24 Dec 2026: "the casting wheel should produce ingots", "a casting
wheel that actually pours into a mould with a thin strip connecting the slots for each ingot on its spoke. But the
moulding doesnt handle cooling". So nothing here holds water, and the ingots leave glowing.

The metal's way: a channel 0.80 m up on the west edge fills a shallow pan standing on the ground. Ropes over lorry wheels and a counterweight lift it, a geared
handwheel tips it, and the metal runs down a lined trough to the pot on the hub. From the pot it falls into the inner
end of the mould plate that points west, and its runner fills 24 slots. The wheel turns one twelfth for every pour. Nine stations later the
casting stands under the yellow beam, is lifted out as one comb, dropped on a ridge that snaps its strip, and rolls out to the south.
The scripts/casting_wheel_model.gd moves it. Ingots are 0.73 x 0.28 x 0.15 m, the size a pickup or lorry carries.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from exhaust_brick_chimney_builder import shades

T = .15; WX, WY, R = -1., -1.4, 8.55          # the wheel
SPOKES, ROWS, PITCH, FIRST = 12, 12, .455, 3.15   # mould plates; rows of two ingots along each
BED, TOP_, WIDE = 1.36, 1.50, .86                 # the slots' floor, the plate's top, half its width
LY = 11.; RIM, UPPER = .70, 6.30                  # the pan: where it stands along the plot, its rim when down and up
A, DEEP = 1.20, .42                               # the pan's bore and depth
WEIGHT_LOW, SHEAVE = .30, .42
HEAD_Y, HEAD_Z, POT = LY-2.15, 4.35, 3.62           # the trough's head, its metal, and the metal in the pot
TABLE = -14.75; RIDGE, ROLL = 1.05, .81           # the breaking table
BEAM = 7.0
at = lambda x=0, y=0, z=0: Matrix.Translation(V((x, y, z)))
spin = lambda t: Matrix.Rotation(t, 4, 'Z')


def ingots(gap=0., strip=True):
    """One pour, lying along +X from the wheel's middle, its top at z = 0."""
    tint(1.)
    for j in range(ROWS):
        x = FIRST+PITCH*j
        for s in (-1, 1):
            y0, y1 = s*(.07+gap), s*(.79+gap); g.hexa(PAINT, [(x+a*(w/2), (y0+y1)/2+b*l/2, z) for z, w, l in ((-.14, .235, .68), (0., .285, .72)) for a, b in SQUARE])
    if strip: box(PAINT, ((2.9+FIRST+PITCH*11)/2, 0, -.028), (FIRST+PITCH*11-2.9, .15, .05))
def plate(ribs=True, z=0., foot=1.22):
    """A mould plate along +X. The slots are open to the runner down the middle."""
    x0, x1 = 2.86, 8.44; v = rnd.uniform(.62, .84); tint(v*.62); box(IRON, ((x0+x1)/2, 0, z+(foot+BED)/2), (x1-x0, 2*WIDE, BED-foot)); tint(v)
    [box(IRON, ((x0+x1)/2, s*(WIDE-.035), z+(BED+TOP_)/2), (x1-x0, .07, TOP_-BED)) for s in (-1, 1)]; [box(IRON, (x, s*.43, z+(BED+TOP_)/2), (.12, .72, TOP_-BED)) for x in (x0+.06, x1-.06) for s in (-1, 1)]; tint(v*.8); box(IRON, ((x0+x1)/2, 0, z+BED+.04), (x1-x0, .14, .08))
    if not far() and ribs: tint(v*.30); [box(IRON, ((x0+x1)/2, s*.43, z+BED+.012), (x1-x0-.3, .70, .024)) for s in (-1, 1)]
    if far() or not ribs: tint(v*.8); return far() and box(IRON, ((x0+x1)/2, 0, z+BED+.03), (x1-x0-.3, 1.5, .06))
    for j in range(ROWS-1):
        x = FIRST+PITCH*(j+.5)
        for s in (-1, 1): tint(v*rnd.uniform(.86, 1.12)); g.hexa(IRON, [(x+a*w/2, s*.43+b*.36, z+h) for h, w in ((BED, .225), (TOP_, .165)) for a, b in SQUARE])
    if near(): tint(v*.5); [box(RUST, (x, s*(WIDE+.02), z+1.36), (.07, .05, .07)) for x in (3.2, 5.0, 6.6, 8.1) for s in (-1, 1)]


# ------------------------------------------------------------------ the wheel and its bed
def bed():
    n = 72 if near() else 36 if not far() else 18; r0, r1, z1 = 6.35, 8.35, .55; c = shades(5, lambda u, z: .28); A_ = [math.tau*i/n for i in range(n+1)]
    with placed(at(WX, WY)):
        ring = lambda r, z: [(r*math.cos(t), r*math.sin(t), z) for t in A_]; cols = [c((i % n)*math.tau*r1/n, 0) for i in range(n+1)]; up = round(math.tau*r1*FINE)
        faces(BRICKS, ring(r1, T)+ring(r1, z1), [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [[v*.62 for v in k] for k in cols]+cols, [(i/n*up, z*FINE) for z in (T, z1) for i in range(n+1)])
        faces(BRICKS, ring(r1, z1)+ring(r0, z1), [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [[v*.42 for v in k] for k in cols]*2, [(i/n*up, r*FINE) for r in (0, 2) for i in range(n+1)])
        faces(BRICKS, ring(r0, z1)+ring(r0, T), [(i, i+1, n+2+i, n+1+i) for i in range(n)], False, [[v*.34 for v in k] for k in cols]*2, [(i/n*up, z*FINE) for z in (T, z1) for i in range(n+1)])
        for i in range(24 if not far() else 0): # Railway bogie wheels in their bearings, a ring of them.
            with placed(spin(math.tau*(i+.5)/24)):
                with spot((7.3, 0, .76), 'X'): tint(.72); rev(IRON, [(-.09, 0), (-.09, .20), (.06, .20), (.06, .25), (.10, .25), (.10, 0)], 18)
                tint(.55); [box(RUST, (7.3+s*.19, 0, .66), (.09, .34, .26)) for s in (-1, 1)]
def turntable():
    n = 72
    for r, z0, z1, w, m in ((7.3, .985, 1.12, .20, RUST), (R-.04, .94, 1.22, .10, RUST), (2.78, .96, 1.22, .12, RUST), (5.0, 1.02, 1.18, .08, IRON)):
        tint(.42); rev(m, [(z0, r-w/2), (z0, r+w/2), (z1, r+w/2), (z1, r-w/2), (z0, r-w/2)], n)
    for i in range(SPOKES):
        with placed(spin(math.tau*i/SPOKES)):
            tint(rnd.uniform(.36, .46)); [ibeam(RUST, (2.75, s*.55, 1.12), (R-.1, s*.55, 1.12), .20, .12) for s in (-1, 1)]; plate()
            if not far(): # Bracing between one spoke and the next, and the packing under the plate's outer end.
                a = math.tau/SPOKES; q = lambda r, t: V((r*math.cos(t), r*math.sin(t), 1.09)); tint(.34); bar(RUST, q(4.9, .16), q(8.35, a-.16), .09, .05); near() and bar(RUST, q(8.35, .16), q(4.9, a-.16), .09, .05)
    for i in range(108 if not far() else 0): # An excavator's track round the rim: nine shoes to a spoke.
        with placed(spin(math.tau*(i+.5)/108)):
            tint(rnd.uniform(.40, .62)); box(RUST, (R+.075, 0, 1.13), (.08, .44, .50)); tint(.7); box(IRON, (R+.15, .0, 1.13), (.08, .09, .48))
            if near(): tint(.6); [box(IRON, (R+.02, 0, 1.13+s*.12), (.06, .50, .05)) for s in (-1, 1)]
    if far(): tint(.45); rev(RUST, [(.90, R), (.90, R+.13), (1.36, R+.13), (1.36, R)], n)


def hub():
    c = shades(17, lambda u, z: .15+.5*max(0, (z-1.7)/.8)); n, m = (32, 6) if near() else (16, 3) if not far() else (10, 1); r = 1.25; z0, z1 = T, 2.50; up = round(math.tau*r*FINE*16)/16
    with placed(at(WX, WY)):
        pts = [(r*math.cos(math.tau*i/n), r*math.sin(math.tau*i/n), z0+(z1-z0)*j/m) for j in range(m+1) for i in range(n+1)]
        faces(BRICKS, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], True, [c((i % n)*math.tau*r/n, z0+(z1-z0)*j/m) for j in range(m+1) for i in range(n+1)], [(i/n*up, (z0+(z1-z0)*j/m)*FINE) for j in range(m+1) for i in range(n+1)])
        tint(.75); [hoop(z, r, .13, .035, IRON, 32) for z in (.75, 1.6, 2.35)]; tint(.6); rev(IRON, [(2.5, r+.12), (2.62, r+.12), (2.62, 1.0)], 32)
        shell([(2.62, 1.02), (3.62, 1.16)], '6d5a4c', 32, 1., RUST, .6); tint(.62); rev(RUST, [(3.60, 1.16), (3.60, 1.26), (3.74, 1.26), (3.74, 1.10)], 32); tint(.30); rev(CON, [(3.74, 1.10), (3.735, 1.0), (3.45, .98)], 32)
        if near(): tint(.5); [box(RUST, (1.13*math.cos(t), 1.13*math.sin(t), 3.3), (.08, .10, .08), t) for t in (math.tau*i/14 for i in range(14))]
        # The chute to the plate that points west: an iron gutter with a stopper lever.
        a, b = V((-1.02, 0, 3.12)), V((-2.62, 0, 2.36)); gutter(a, b, .17, .14)
        if not far(): tint(.7); bar(IRON, (-1.18, .30, 3.35), (-1.18, .30, 4.35), .06); bar(IRON, (-1.18, .30, 4.30), (-.55, 1.5, 4.05), .05); bar(IRON, (-1.18, .30, 3.4), (-1.18, 0, 3.3), .09); bar(RUST, (-1.05, -.42, 2.62), (-1.95, -.12, 2.62), .09); bar(RUST, (-1.05, .42, 2.62), (-1.95, .12, 2.62), .09)
def gutter(a, b, w, h, m=RUST, wall=.045, floor=.05):
    """An open trough whose bed runs from a to b; w is half its bore."""
    a, b = V(a), V(b); s = UP.cross(b-a).normalized(); u = (b-a).cross(s).normalized(); u = -u if u.z < 0 else u; tint(.62); g.hexa(m, [p+s*x*(w+wall)+u*z for p in (a, b) for x, z in ((-1, -floor), (1, -floor), (1, 0), (-1, 0))])
    for k in (-1, 1): tint(.74); g.hexa(m, [p+s*k*(w+wall*x)+u*z for p in (a, b) for x, z in ((0, 0), (1, 0), (1, h), (0, h))])


# ------------------------------------------------------------------ the pan, its frame, the trough
def channel():
    """The molten channel's own cross-section, from the plot's edge to the pan."""
    x0, x1 = -10., WX-2.0; half = [(0, .50), (.300, .50), (.425, .872), (.50, .872), (.50, .916), (.410, .916), (.402, .940), (.342, .940), (.215, .690), (0, .690)]
    tone = [.5, .5, .72, .8, .8, .7, .55, .5, .35, .25]
    for s in (-1, 1):
        pts = [(x, LY+s*d, z) for x in (x0, x1) for d, z in half]; k = len(half); f = [(i, i+1, k+i+1, k+i) for i in range(k-1)]
        for lo, hi, m in ((0, 5, RUST), (5, 9, BRICKS)): faces(m, pts, [q if s < 0 else q[::-1] for q in f[lo:hi]], False, [[t*1., t*.96, t*.92] for t in tone]*2)
        for x, turn in ((x0, 1), (x1, -1)):
            q = [(x, LY+s*d, z) for d, z in half]; tint(.6); faces(RUST, q, [tuple(range(k)) if s*turn > 0 else tuple(range(k))[::-1]])
    for x in (-9.0, -7.0, -5.0, -3.4): tint(.7); box(CON, (x, LY, .32), (.42, .86, .36))
    if near(): tint(.5); [box(RUST, (x, LY+s*.46, .84), (.07, .05, .12)) for x in (-9.9, -7.9, -5.9, -3.9) for s in (-1, 1)]
    tint(.6); [box(IRON, (x1+.02, LY+s*.36, .72), (.10, .10, .22)) for s in (-1, 1)]
def flap():
    """The channel's last piece. It folds up out of the way before the pan rises. Its hinge is the origin."""
    gutter((0, 0, -.02), (.66, 0, -.05), .26, .13, RUST, .05, .035)
def bowl(soot=1.):
    """The pan's cut across: a dished tank end, lined with brick. The rim is z = 0."""
    n = 40; Q = (A*A+DEEP*DEEP)/(2*DEEP); inner = [(-(DEEP-(Q-math.sqrt(Q*Q-r*r))), r) for r in (A, 1.05, .9, .7, .5, .25, 0)]; tint(.5); rev(BRICKS, [(0, 1.29), (0, A)]+inner[1:], n, [[.62, .50, .42]]+[[.30, .22, .18]]*7)
    outer = [(-.535+.50*(r/1.36)**2.6, r) for r in (0, .55, .95, 1.22, 1.36)]; c = [1.05, .92, .84]; rev(RUST, outer+[(.03, 1.36), (.03, 1.29), (0, 1.29)], n, [blend(c, [.05, .045, .04], t*soot) for t in (.7, .6, .45, .2, 0, 0, .3, .5)])
    tint(.62); rev(RUST, [(-.14, 1.33), (-.14, 1.42), (-.04, 1.42), (-.04, 1.35)], n); near() and [box(IRON, (1.43*math.cos(t), 1.43*math.sin(t), -.09), (.05, .06, .06), t) for t in (math.tau*i/20 for i in range(20))]
def pan():
    bowl(); gutter((0, -1.22, -.04), (0, -1.50, -.07), .13, .11, RUST, .05, .04)
    for s in (-1, 1):
        with spot((s*1.34, 0, -.02), 'X' if s > 0 else '-X'): tint(.7); rev(IRON, [(-.02, .20), (.04, .20), (.04, .10), (.26, .10), (.26, 0)], 16)
def pan_glow():
    n = 40; Q = (A*A+DEEP*DEEP)/(2*DEEP); tint(1.); rev(PAINT, [(-(DEEP-(Q-math.sqrt(Q*Q-r*r)))+.04, r-.012) for r in (A, 1.05, .9, .7, .5, .25, 0)], n)
def yoke():
    """What hangs on the ropes: the two bearings, and the geared handwheel that tips the pan."""
    for s in (-1, 1): tint(.7); box(IRON, (s*1.52, 0, .02), (.12, .30, .38)); tint(.8); bar(ZINC, (s*1.5, 0, .2), (s*1.5, 0, .50), .10, .05)
    tint(.75, GREEN); box(PAINT, (1.68, -.02, -.02), (.22, .44, .46)); tint(.6); bar(IRON, (1.7, 0, 0), (2.02, 0, 0), .06)
    if not far():
        with spot((2.02, 0, 0), 'X'): tint(.85, RED); handwheel(.34, 5, PAINT, .028)
def rope():
    tint(.42)
    for s in (-1, 1): bar(ZINC, (s*1.5, 0, 0), (s*1.5, 0, -1), .045)
def sheaves():
    for s in (-1, 1):
        with spot((s*1.5, 0, 0), 'X'): wheel(SHEAVE+.02, .24, RED)
    tint(.6); tube(IRON, [(-1.95, 0, 0), (1.95, 0, 0)], .05, 8)
def weight():
    """The counterweight: a block of old foundation with tractor wheels strapped on. The ropes meet it at z = 1.75."""
    tint(.74); box(CON, (0, 0, .70), (3.7, .92, 1.40)); tint(.6); [box(RUST, (s*1.5, 0, .72), (.16, .98, 1.50)) for s in (-1, 1)]; [bar(ZINC, (s*1.5, 0, 1.4), (s*1.5, 0, 1.78), .09, .05) for s in (-1, 1)]
    for x in (-.80, .80):
        with spot((x, 0, 1.60)): wheel(.60, .36, YELLOW if x > 0 else IVORY, True)
    tint(.45); bar(IRON, (-1.45, 0, 1.80), (1.45, 0, 1.80), .10, .035)
    for s in (-1, 1): tint(.7); box(IRON, (s*1.93, 0, .35), (.18, .24, .22)); box(IRON, (s*1.93, 0, 1.15), (.18, .24, .22))
def frame():
    top = 9.60; post = 2.15
    beam = lambda a, b, h=.30, w=.26, v=.95: (tint(v*rnd.uniform(.9, 1.05), YELLOW), ibeam(PAINT, a, b, h, w, .04))
    for i in (-1, 1):
        x = WX+i*post
        for j in (-1, 1):
            y = LY+j*2.; beam((x, y, T+.30), (x, y, top), .42, .38); pier(x, y, T, T+.34, .92, .92); tint(.6); box(RUST, (x, y, T+.36), (.56, .56, .05)); near() and [box(IRON, (x+a*.21, y+b*.21, T+.40), (.06, .06, .08)) for a, b in SQUARE]
        beam((x, LY-2.35, top+.16), (x, LY+3.75, top+.16), .34, .28)
        tint(.72); [pole((x, LY-j*1.86, z), (x, LY+j*1.86, z+3.0), .035, ZINC) for j in (-1, 1) for z in ((5.9, 1.6) if i < 0 else (6.4,))]
        tint(.75); pole((x, LY+3., T), (x, LY+3., top), .075, RUST) # The counterweight's guides hold up the beam's end too.
        tint(.6); [box(IRON, (WX+i*1.92, LY+y, top+.40), (.10, .30, .22)) for y in (SHEAVE, 3.-SHEAVE)]
    for y in (-2., 2.): beam((WX-post, LY+y, top-.02), (WX+post, LY+y, top-.02), .30, .24)
    beam((WX-post, LY-2., 3.62), (WX+post, LY-2., 3.62), .30, .24); beam((WX-post, LY+2., 4.9), (WX+post, LY+2., 4.9), .24, .2); tint(.42); [bar(ZINC, (WX+s*1.5, LY+SHEAVE, top+.38+SHEAVE), (WX+s*1.5, LY+3.-SHEAVE, top+.38+SHEAVE), .045) for s in (-1, 1)]
    # The hand chain that turns the wheels on top; one person can, because the weight balances the pan.
    if not far():
        with spot((WX-2.42, LY+SHEAVE, top+.38), 'X'): tint(.6); sprocket(.30, .06)
        chain((WX-2.42, LY+SHEAVE, top+.38), (WX-2.42, LY+SHEAVE, 1.25), .30, .30, (1, 0, 0)); tint(.6); tube(IRON, [(WX-1.95, LY+SHEAVE, top+.38), (WX-2.45, LY+SHEAVE, top+.38)], .045, 8)
    # Ladder and a plank platform, level with the handwheel of the raised pan.
    x = WX+post+.18; planks(x, x+1.05, LY-1.25, LY+1.25, 5.28, 'y'); tint(.8); [bar(RUST, (x-.1, LY+y, 5.16), (x+1.05, LY+y, 5.16), .10) for y in (-1.1, 1.1)]; [bar(RUST, (x-.05, LY+y, 4.2), (x+.95, LY+y, 5.10), .07) for y in (-1.1, 1.1)]
    rail([(x+.02, LY-1.22, 5.30), (x+1.0, LY-1.22, 5.30), (x+1.0, LY+1.22, 5.30)]); tint(.75); rungs((x+.25, LY+1.36, 0), (x+.80, LY+1.36, 0), T, 6.2)
def trough():
    """From the box under the pan's lip to the pot, lined with brick, on a trestle and a cradle on the hub."""
    a, b = V((WX, HEAD_Y-.40, HEAD_Z-.13)), V((WX, WY+.80, POT+.06)); lined(a, b, .22, .34)
    x, y = WX, HEAD_Y; z = HEAD_Z; tint(.66); box(RUST, (x, y, z-.30), (1.42, 1.12, .24)); tint(.42); box(BRICKS, (x, y, z-.16), (1.10, .90, .08))
    for s in (-1, 1): tint(.72); box(RUST, (x+s*.68, y, z-.02), (.07, 1.12, .50)); tint(.55); box(BRICKS, (x+s*.58, y, z-.03), (.14, .92, .46))
    tint(.72); box(RUST, (x, y+.53, z-.06), (1.40, .07, .42)); tint(.55); box(BRICKS, (x, y+.44, z-.06), (1.10, .12, .40)); [box(BRICKS, (x+s*.42, y-.44, z-.03), (.36, .12, .46)) for s in (-1, 1)]; tint(.72); [box(RUST, (x+s*.48, y-.53, z-.02), (.45, .07, .50)) for s in (-1, 1)]
    d = (b-a).normalized(); under = lambda t, u=0: a.lerp(b, t)+V((u, 0, -.32)); [(tint(.72, YELLOW), ibeam(PAINT, under(0, s*.30), under(1, s*.30), .26, .13)) for s in (-1, 1)]
    if not far():
        for i in range(8): tint(.6); bar(RUST, under((i+.5)/8, -.42)+UP*.13, under((i+.5)/8, .42)+UP*.13, .10, .05); [bar(RUST, under((i+.5)/8, s*.40)+UP*.13, under((i+.5)/8, s*.40)+UP*.66, .08, .05) for s in (-1, 1)]
    y = 7.75; z = a.lerp(b, (a.y-y)/(a.y-b.y)).z-.50
    for s in (-1, 1): tint(.92, YELLOW); ibeam(PAINT, (WX+s*1.55, y, T+.2), (WX+s*.40, y, z), .22, .20); pier(WX+s*1.55, y, T, T+.22, .60, .60)
    tint(.9, YELLOW); bar(PAINT, (WX-.75, y, z), (WX+.75, y, z), .20, .20); tint(.85, YELLOW); bar(PAINT, (WX-1.08, y, 1.9), (WX+1.08, y, 1.9), .10, .08)
    tint(.7); [bar(RUST, (WX+s*.38, WY+1.05, 2.55), (WX+s*.38, WY+1.05, POT-.36), .12) for s in (-1, 1)]; bar(RUST, (WX-.5, WY+1.05, POT-.34), (WX+.5, WY+1.05, POT-.34), .12)
def lined(a, b, w, h):
    gutter(a+UP*-.02, b+UP*-.02, w+.14, h, RUST, .05, .10); s = UP.cross(b-a).normalized(); u = V((0, 0, 1))
    for k in (-1, 1): g_ = [p+s*k*(w+x)+u*z for p in (a, b) for x, z in ((0, .0), (.14, .0), (.14, h-.03), (.05, h-.03))]; tint(.55); g.hexa(BRICKS, g_)
    tint(.25); g.hexa(BRICKS, [p+s*x*w+u*z for p in (a, b) for x, z in ((-1, -.02), (1, -.02), (1, .015), (-1, .015))])


# ------------------------------------------------------------------ the beam and the breaking table
def beam():
    hue = lambda v=.95: tint(v*rnd.uniform(.92, 1.05), YELLOW)
    for y in (-17.25, -11.0):
        for s in (-1, 1): hue(); ibeam(PAINT, (WX+s*1.95, y, T+.2), (WX+s*1.95, y, 7.55), .36, .30, .035); pier(WX+s*1.95, y, T, T+.24, .90, .84); tint(.6); box(RUST, (WX+s*1.95, y, T+.26), (.56, .56, .05))
        hue(); ibeam(PAINT, (WX-2.2, y, 7.70), (WX+2.2, y, 7.70), .38, .28, .035); tint(.6); [box(RUST, (WX+s*.17, y, 7.40), (.05, .30, .40)) for s in (-1, 1)]
        if not far(): hue(.85); [ibeam(PAINT, (WX+s*1.95, y, 6.3), (WX+s*.95, y, 7.5), .14, .12) for s in (-1, 1)]
    hue(1.); ibeam(PAINT, (WX, -17.75, BEAM), (WX, -3.6, BEAM), .52, .30, .045); tint(.6); [box(RUST, (WX, y, BEAM), (.36, .06, .60)) for y in (-17.70, -3.65)]
    # A king post and two ties hold up the long arm that reaches over the wheel.
    hue(); [ibeam(PAINT, (WX+s*1.05, -11., 7.85), (WX, -11., 9.55), .18, .16) for s in (-1, 1)]; tint(.6); box(RUST, (WX, -11., 9.58), (.34, .40, .22)); tint(.7); [pole((WX+s*.10, -11., 9.6), (WX+s*.10, y, BEAM+.27), .045, ZINC) for s in (-1, 1) for y in (-4.1, -17.5)]
def trolley():
    z = BEAM-.26; tint(.9, RED); box(PAINT, (0, 0, z-.42), (.62, .92, .46)); tint(.6)
    for s in (-1, 1):
        box(IRON, (s*.20, 0, z-.08), (.05, .80, .34))
        for y in (-.27, .27):
            with spot((s*.13, y, z+.09), 'X'): rev(IRON, [(-.05, 0), (-.05, .085), (.05, .085), (.05, 0)], 14)
    if not far(): # The loop of chain that raises the load, and its guide wheel.
        with spot((.40, 0, z-.40), 'X'): tint(.7); sprocket(.17, .05)
        chain((.40, 0, z-.40), (.40, 0, 2.6), .17, .10, (1, 0, 0))
def hoist_rope(): tint(.42); bar(ZINC, (0, 0, 0), (0, 0, -1), .06)
def spreader():
    """A beam 5.4 m long; the hook's eye is the origin. Tongs hold the casting whose top is 2.05 m lower."""
    b = -1.30; tint(.6); box(IRON, (0, 0, -.08), (.16, .16, .26)); tint(.5); [bar(ZINC, (0, 0, -.16), (0, s*2.3, b+.12), .05) for s in (-1, 1)]; tint(.75); ibeam(RUST, (0, -2.7, b), (0, 2.7, b), .22, .16, .03)
    for y in (-2.05, -.68, .68, 2.05) if not far() else (-2.05, 2.05):
        tint(.55); box(IRON, (0, y, b-.13), (.20, .10, .10))
        for s in (-1, 1): [bar(IRON, u, v, .05) for u, v in (((-s*.06, y, b-.10), (s*.30, y, b-.48)), ((s*.30, y, b-.48), (s*.22, y, b-.80)))]
def table():
    y0, y1 = -17.75, TABLE+2.95; k = 23 if near() else 13; tint(.72)
    for s in (-1, 1):
        for e in (.12, .985): tint(.7); ibeam(RUST, (WX+s*e, y0-.2, .66), (WX+s*e, y1, .66), .24, .10, .025)
        for i in range(k if not far() else 0):
            with spot((WX+s*.55, y0+(y1-y0)*(i+.5)/k, ROLL-.085), 'X'): tint(.80); rev(ZINC, [(-.40, 0), (-.40, .085), (.40, .085), (.40, 0)], 12)
        if far(): tint(.5); box(ZINC, (WX+s*.55, (y0+y1)/2, ROLL-.04), (.8, y1-y0, .05))
        for y in (-17.3, -15.4, -13.5, -12.1): tint(.6); bar(RUST, (WX+s*.985, y, T), (WX+s*.985, y, .55), .12); bar(RUST, (WX+s*.12, y, T), (WX+s*.12, y, .55), .10)
    g.hexa(RUST, [(WX+a*w, (y0+y1)/2+b*(y1-y0)/2, z) for z, w in ((.60, .06), (RIDGE, .018)) for a, b in SQUARE]); near() and [box(IRON, (WX+s*.075, y, .84), (.05, .06, .30)) for s in (-1, 1) for y in (-17.2, -15.9, -14.6, -13.3, -12.1)]


# ------------------------------------------------------------------ the drive and the edges
GEAR = V((WX+R+.13+.60, WY, 1.13)); CRANK = V((GEAR.x, WY-1.95, 1.18))
def drive():
    tint(.9, GREEN); box(PAINT, (GEAR.x, WY, .49), (1.05, 1.25, .60)); tint(.6); box(RUST, (GEAR.x, WY-.2, T+.05), (1.3, 1.9, .10)); near() and [box(IRON, (GEAR.x+a*.44, WY+b*.52, .81), (.07, .07, .06)) for a, b in SQUARE]
    tint(.85, GREEN); box(PAINT, (GEAR.x, WY-.95, .88), (.60, .72, 1.36)); tint(.7); tube(IRON, [(GEAR.x, WY-1.3, 1.18), (GEAR.x, WY-2.05, 1.18)], .05, 10)
    with spot((GEAR.x, WY, 0)): tint(.6); rev(IRON, [(.78, .16), (.92, .16), (.92, 0)], 14)
def pinion():
    tint(.62); rev(IRON, [(-.19, 0), (-.19, .47), (.19, .47), (.19, 0)], 24); [box(IRON, (.54*math.cos(t), .54*math.sin(t), 0), (.20, .13, .36), t) for t in (math.tau*(i+.5)/8 for i in range(8))] # Eight teeth, one to a shoe.
    tint(.5); rev(RUST, [(.19, .17), (.27, .17), (.27, 0)], 14)
def crank():
    with spot((0, 0, 0), '-Y'):
        tint(.8, RED); handwheel(.62, 6, PAINT, .04)
        for a in (0., math.pi): tint(.75); tube(WOOD, [(.60*math.cos(a), .60*math.sin(a), 0), (.60*math.cos(a), .60*math.sin(a), .34)], .032, 8)
def shed(x0, x1, y0, y1, low, high, seed, rusty, bays=1, up=1):
    """A lean-to of old timber; `up` is the side that stands higher."""
    ys = (y0, y1) if up > 0 else (y1, y0)
    for i in range(bays+1): x = x0+(x1-x0)*i/bays; [(tint(rnd.uniform(.6, .8)), bar(WOOD, (x, y, T), (x, y, h), .15)) for y, h in zip(ys, (low, high))]; tint(.65); bar(WOOD, (x, ys[0]-up*.3, low-.03), (x, ys[1]+up*.3, high+.03), .10, .14)
    for t in (.04, .5, .96): y = ys[0]+(ys[1]-ys[0])*t; z = low+(high-low)*t; tint(.7); bar(WOOD, (x0-.25, y, z+.09), (x1+.25, y, z+.09), .10, .08)
    e = .38; z = lambda y: low+(high-low)*(y-ys[0])/(ys[1]-ys[0])+.15; a, b = ys[0]-up*e, ys[1]+up*e; cladding((x0-.32, a, z(a)), (0, b-a, z(b)-z(a)), (x1-x0+.64, 0, 0), .8, rusty, .95, seed)
def bricks_on_pallet(x, y, courses, seed):
    r = random.Random(seed); tint(.7); [box(WOOD, (x, y+k*.42, T+.05), (1.2, .12, .10)) for k in (-1, 0, 1)]; planks(x-.62, x+.62, y-.52, y+.52, T+.12, 'x', .2, .03)
    for j in range(courses): s = r.uniform(.80, 1.0); tint(s); TINT[1] = s*.92; TINT[2] = s*.86; box(BRICKS, (x+r.uniform(-.015, .015), y, T+.20+.13*j), (1.14, .96, .122))
    for _ in range(9 if near() else 0): tint(r.uniform(.7, 1.)); box(BRICKS, (x+r.uniform(-.42, .42), y+r.uniform(-.34, .34), T+.20+.13*courses), (.25, .12, .08), r.uniform(-.5, .5))
def pile(x, y, k, step=.31):
    for i in range(3 if not far() else 0): tint(.7); box(WOOD, (x, y+2.0*(i-1), T+.06), (1.9, .16, .12))
    for i in range(k):
        with placed(at(x+rnd.uniform(-.04, .04), y+rnd.uniform(-.05, .05), T+.12+step*i-1.31) @ spin(math.pi/2+rnd.uniform(-.012, .012)) @ at(-5.65, 0, 0)): plate(i == k-1, 0., 1.31)
        if i < k-1 and not far(): tint(.6); [box(WOOD, (x+s*.78, y+2.*(j-1), T+.12+step*i+.34), (.14, .16, .12)) for s in (-1, 1) for j in range(3)]
def edges():
    pile(-7.4, -13.7, 6); pile(3.75, -14.35, 5)
    # Broken strips go back to the furnace in a blue bin.
    x, y = -4.95, -14.4; tint(.85, BLUE); w, l, h = 1.45, 2.5, 1.25
    for s in (-1, 1): box(PAINT, (x+s*w/2, y, T+.08+h/2), (.06, l, h)); box(PAINT, (x, y+s*l/2, T+.08+h/2), (w, .06, h)); [box(PAINT, (x+s*(w/2+.05), y+k*.62, T+.08+h/2), (.07, .08, h)) for k in (-1.7, -.6, .6, 1.7)]; tint(.6, BLUE); box(PAINT, (x+s*w/2, y, T+.08+h), (.13, l+.1, .07)); box(PAINT, (x, y+s*l/2, T+.08+h), (w+.1, .13, .07)); tint(.85, BLUE)
    tint(.35); box(BLACK, (x, y, T+.5), (w-.08, l-.08, .8)); r = random.Random(4)
    for _ in range(16 if near() else 8 if not far() else 2): c = V((x+r.uniform(-.40, .40), y+r.uniform(-.5, .5), T+1.0+r.uniform(0, .32))); t = r.uniform(-.35, .35)+math.pi/2; d = V((math.cos(t), math.sin(t), r.uniform(-.1, .1)))*r.uniform(.4, .75); tint(r.uniform(.5, .8)); bar(RUST, c-d, c+d, .10, .045)
    # Clay wash for the empty moulds.
    x, y = 7.0, -12.2; [(tint(.75), box(CON, (x+s*1.35, y, .50), (.14, 1.2, .70)), box(CON, (x, y+s*.53, .50), (2.8, .14, .70))) for s in (-1, 1)]; tint(.95, 'd8d2c2'); box(PAINT, (x, y, .60), (2.6, .95, .34)); tint(.7); tube(WOOD, [(x-.6, y-.2, .8), (x-1.0, y+.75, 1.75)], .025, 6); tint(.5); box(WOOD, (x-.6, y-.2, .82), (.34, .12, .10))
    # Workshop under a zinc roof.
    shed(5.7, 9.45, -17.5, -14.0, 2.55, 3.25, 7, 0., 2, 1); tint(.8); planks(6.0, 9.2, -15.1, -14.3, 1.02, 'x', .2, .06); [(tint(.65), box(WOOD, (a, b, .58), (.10, .10, .86))) for a in (6.1, 7.6, 9.1) for b in (-15.0, -14.4)]; planks(6.05, 9.15, -15.0, -14.4, .42, 'x', .2, .04)
    if not far():
        tint(.55, GREEN); box(PAINT, (6.6, -14.65, 1.16), (.42, .30, .24)); tint(.5); box(IRON, (7.35, -14.7, 1.14), (.30, .22, .20)); bar(IRON, (7.35, -14.95, 1.16), (7.35, -14.45, 1.16), .05); tint(.6); box(RUST, (8.3, -14.7, 1.11), (.55, .36, .14)); tint(.7); box(WOOD, (8.9, -16.4, .42), (.9, .7, .54)); tint(.5); [bar(IRON, (6.0+.22*i, -14.05, 1.35), (6.0+.22*i, -14.05, 1.95+.1*(i % 3)), .035) for i in range(9)]; tint(.65); bar(WOOD, (5.8, -14.0, 1.85), (9.3, -14.0, 1.85), .05, .10)
    # Fire bricks under a rusty roof.
    shed(-9.45, -4.1, 13.9, 17.45, 2.75, 3.45, 3, .5, 2, 1); [bricks_on_pallet(-8.6+1.5*i, 15.0+1.25*j, (6, 8, 5, 7, 7, 4)[i+3*j], 20+i+3*j) for i in range(3) for j in range(2)]
    # Along the back and the east side: a spare pan upside down, timbers, tyres, a chest, drums.
    with placed(at(5.4, 13.6, T+.03) @ Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Scale(1.04, 4)): bowl(.35)
    r = random.Random(8); [(tint(r.uniform(.5, .8)), box(WOOD, (5.0+r.uniform(-.15, .15), 16.45+.30*(i % 4), T+.15+.29*(i//4)), (4.2, .27, .27))) for i in range(11 if not far() else 4)]
    for i in range(3):
        with spot((8.5+.05*i, 11.4-.04*i, T+.16+.31*i)): wheel(.60, .30, IVORY)
    tint(.85, GREEN); box(PAINT, (8.1, 9.2, .62), (1.7, 1.15, .90)); tint(.6, GREEN); box(PAINT, (8.1, 9.2, 1.10), (1.8, 1.25, .07)); tint(.5); not far() and [box(IRON, (8.1+s*.5, 8.6, .95), (.08, .05, .24)) for s in (-1, 1)]
    [barrel(*q) for q in ((8.7, 16.9, BLUE, T), (9.35, 16.6, '7a5040', T), (8.95, 16.2, GREEN, T), (-9.35, -10.9, BLUE, T), (-8.75, -10.55, '7a5040', T), (1.9, 16.9, '7a5040', T))]


def fixed():
    pour, out, wheel_ = near_to((WX, 9.4), 3.6), near_to((WX, TABLE), 4.6), lambda x, y: max(0, 1-abs(math.hypot(x-WX, y-WY)-8.6)/1.5)
    slab(T, lambda x, y: max(.80*pour(x, y), .78*out(x, y), .72*wheel_(x, y), .8*(math.hypot(x-WX, y-WY) < 6.4), .5*max(0, 1-abs(y-LY)/1.1)*(x < -1), .14+.14*math.sin(x*1.3+y*.9)*math.sin(y*.7-x*.4)))
    bed(); hub(); channel(); frame(); trough(); beam(); table(); drive(); edges()


# ------------------------------------------------------------------ liquid metal, each a mesh of its own
def flat(x0, x1, y0, y1, z0, z1, along='x'): tint(1.); faces(PAINT, [(x0, y0, z0), (x1, y0, z1 if along == 'x' else z0), (x1, y1, z1), (x0, y1, z0 if along == 'x' else z1)], [(0, 1, 2, 3)])
def disc_(r, z=0.): n = 32 if near() else 18; tint(1.); faces(PAINT, [(r*math.cos(math.tau*i/n), r*math.sin(math.tau*i/n), z) for i in range(n)], [tuple(range(n))])
def fall(d, w):
    """A stream that leaves level and drops: one metre out along d and one metre down, to be stretched to size."""
    n = 10 if near() else 5; d = V(d); s = V((-d.y, d.x, 0)); k = 6; tint(1.); pts = []
    for i in range(n+1):
        t = i/n; c = d*t-UP*t*t; q = w*(1-.35*t); pts += [c+s*q*math.cos(math.tau*j/k)+(d*.10+UP*.02)*math.sin(math.tau*j/k) for j in range(k)]
    faces(PAINT, pts, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)], True)
def in_channel(): flat(-10., WX-2.0, LY-.279, LY+.279, .80, .80)
def on_flap(): flat(0, .67, -.25, .25, .055, .03)
def in_trough():
    flat(WX-.53, WX+.53, HEAD_Y-.40, HEAD_Y+.38, HEAD_Z, HEAD_Z); a, b = V((WX, HEAD_Y-.38, HEAD_Z)), V((WX, WY+.78, POT+.17)); tint(1.); faces(PAINT, [a-V((.24, 0, 0)), a+V((.24, 0, 0)), b+V((.24, 0, 0)), b-V((.24, 0, 0))], [(3, 2, 1, 0)])
def in_chute(): a, b = V((-1.0, 0, 3.19)), V((-2.63, 0, 2.42)); tint(1.); faces(PAINT, [a+V((0, s*.16, 0)) for s in (-1, 1)]+[b+V((0, s*.16, 0)) for s in (1, -1)], [(0, 1, 2, 3)[::-1]])


ID = Matrix.Identity(4); hub_at = at(WX, WY)
PARTS = [('Steel', None, ID, fixed), ('CastingWheel', None, hub_at, turntable), ('Casting', None, hub_at @ at(0, 0, TOP_-.012), ingots), ('LooseIngots', None, at(WX, TABLE+5.65, ROLL+.14) @ spin(-math.pi/2), lambda: ingots(.04, False)),
    ('PanLift', None, at(WX, LY, RIM), yoke), ('Pan', 'PanLift', ID, pan), ('PanGlow', 'Pan', ID, pan_glow), ('metal_pan', 'PanLift', ID, lambda: disc_(1.)), ('PanRope', None, at(WX, LY, 9.98), rope), ('WeightRope', None, at(WX, LY+3, 9.98), rope), ('Counterweight', None, at(WX, LY+3, WEIGHT_LOW), weight),
    ('SheaveFront', None, at(WX, LY+SHEAVE, 9.98), sheaves), ('SheaveBack', None, at(WX, LY+3-SHEAVE, 9.98), sheaves), ('ChannelFlap', None, at(WX-2.0, LY, .745), flap), ('metal_flap', 'ChannelFlap', ID, on_flap), ('metal_channel', None, ID, in_channel),
    ('metal_fill', None, at(WX-1.33, LY, .77) @ Matrix.Diagonal((.3, 1, .3, 1)), lambda: fall((1, 0, 0), .20)), ('metal_pour', None, at(WX, LY-1.5, 6.) @ Matrix.Diagonal((1, .5, .5, 1)), lambda: fall((0, -1, 0), .13)), ('metal_trough', None, ID, in_trough), ('metal_runoff', None, at(WX, WY+.79, POT+.17), lambda: fall((0, -1, 0), .18)), ('metal_pot', None, at(WX, WY, POT), lambda: disc_(.995)),
    ('metal_chute', None, hub_at, in_chute), ('metal_mould', None, hub_at @ at(-2.62, 0, 2.42), lambda: fall((-1, 0, 0), .10)),
    ('HoistTrolley', None, at(WX, 0, 0), trolley), ('HoistRope', 'HoistTrolley', at(0, 0, BEAM-.90), hoist_rope), ('Spreader', 'HoistTrolley', at(0, 0, 5.), spreader), ('CastingPinion', None, Matrix.Translation(GEAR), pinion), ('CastingCrank', None, Matrix.Translation(CRANK), crank)]
MARKS = {'Port_molten': (-10, LY, .80), 'Port_casting': (WX, -18, .80)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); export(PARTS, MARKS, (Path(q.output)/'casting_ingot_wheel.glb').resolve(), pictures, (10., 18.), 11.)
