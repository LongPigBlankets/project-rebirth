"""The grade 1 Palletised Storage on its 10 x 6 m plot: three open floors of pallet racks between brick piers.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/pallet_store_builder.py -- --output assets/buildings/storage

After the mockup .asset-image/concepts/steelworks-g1/pallet_store_g1-v1.png. The front (south) is one opening from the ground to the roof.
`Steel` is the building with empty racks. Each `Load_<look>` is one pallet with one kind of goods, standing on its own origin;
scripts/pallet_store.gd sets copies of them on the racks by what the store holds. Its numbers FLOORS, LEVELS, ROWS, BAY and
RACK0 are repeated there, and so are the places of the pallet on the lift and the one in front.
People go up by the ladder between the lift and the end wall.
Hand lift: the lorry wheel on the right pier turns a shaft through the pier; a chain takes it up to the shaft under the roof, whose two
wheels wind the chains the cage hangs from. The cage runs on two forklift masts and unloads westwards, on to the walkway.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from coolant_tank_builder import COAT, GALV, BOARDS, MOSS, LIME

T = .15
X0, X1, Y0, Y1 = -4.75, 4.75, -2.0, 2.80         # the building's outside
FLOORS, THICK = (T, 2.75, 5.30), .07             # tops of the three floors
LEVELS = (0., 1.13)                              # the two pallet levels above each floor
ROWS, DEEP = (-.70, 2.05), .84                   # the middles of the two rack rows, and how deep they are
RACK0, BAY, BAYS = -3.78, 1.80, 3
SHAFT = (2.24, 3.74)                             # the lift's opening, between two columns
BACK, FRONT = 7.50, 8.24                         # the roof's height at the back wall and over the front
SLOPE = (FRONT-BACK)/(Y1-Y0)
roof_z = lambda y: BACK+(Y1-y)*SLOPE
CREAM, OXIDE, SKY, ORANGE = 'bdb49e', '7c4438', '4c6c84', 'a8562c'
PIERS = [(X0, Y0), (X1-.75, Y0), (X0, Y1-.62), (X1-.75, Y1-.62)]
AXLE, WHEEL_X, TOPSHAFT = 1.30, 4.36, 7.45


def halves(f): return [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]   # The kit turns loose flat quads round; triangles keep their side.
def brickwork(x0, x1, y0, y1, z0, z1, seed=1, sides='nesw'):
    """A block of old brick. Its shade changes a little from patch to patch; it is damp and green at the foot, sooty at the top."""
    GRAIN[0] = 1.5; r = random.Random(seed); lots = r.uniform(0, 9), r.uniform(0, 9); step = .62 if near() else 1.4 if not far() else 4.
    def shade(p):
        x, y, z = p; v = 1.22+.20*math.sin(x*2.1+y*1.7+lots[0])*math.sin(z*1.9+lots[1])+(0 if far() else r.uniform(-.09, .09))
        c = [v, v*.97, v*.95]; low = max(0, 1-(z-T)/.75); c = blend(c, [.42, .44, .36], .62*low*(.6+.4*math.sin(x*3+y*4+lots[1]))); return blend(c, [.40]*3, .35*max(0, (z-7.2)/1.2))
    def side(a, b): # upright face, seen from the right of a to b
        a, b = V(a), V(b); n, m = max(1, round((b-a).length/step)), max(1, round((z1-z0)/step)); pts = [a.lerp(b, i/n)+UP*(z0+(z1-z0)*j/m) for j in range(m+1) for i in range(n+1)]
        faces(BRICKS, pts, halves([(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]), False, [shade(p) for p in pts])
    if 's' in sides: side((x0, y0, 0), (x1, y0, 0))
    if 'e' in sides: side((x1, y0, 0), (x1, y1, 0))
    if 'n' in sides: side((x1, y1, 0), (x0, y1, 0))
    if 'w' in sides: side((x0, y1, 0), (x0, y0, 0))
    for z, f in ((z1, (0, 1, 2, 3)), (z0, (3, 2, 1, 0))): z > T+.01 and faces(BRICKS, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], halves([f]), False, [[.72]*3]*4); GRAIN[0] = 1.
def container(p, across, z0, z1, out, hue, seed):
    """The side of a shipping container: deep upright folds, rusty along its foot. Seen from both sides."""
    r = random.Random(seed); p, across, out = V(p), V(across), V(out); W = across.length; n = max(1, round(W/.28)); fold = [(0, 0), (.30, 0), (.45, 1), (.85, 1)]; deep = .05
    prof = [(i+u)/n*W for i in range(n) for u, _ in fold]+[W] if not far() else [0, W]; hi = [h for _ in range(n) for _, h in fold]+[0] if not far() else [0, 0]
    top = z1 if callable(z1) else (lambda q: z1); d = across/W; levels = (0, .05, .22, .6, 1.) if near() else (0, .2, 1.); k = len(prof)
    for s in (1, -1):
        pts, cols = [], []
        for t in levels:
            for q, h in zip(prof, hi):
                foot = p+d*q; e = top(foot); z = z0+(e-z0)*t; pts.append(foot+out*(h*deep+s*.006)+UP*z); v = (.86 if h else .52)*r.uniform(.90, 1.08)*(1. if s > 0 else .80)
                cols.append(blend(lin(hue, v), [x*1.3 for x in STAIN], (.75 if t == 0 else .38*r.random() if t < .1 else .16*r.random())))
        f = [(j*k+i, j*k+i+1, (j+1)*k+i+1, (j+1)*k+i) for j in range(len(levels)-1) for i in range(k-1)]; q = d.cross(UP).dot(out)*s
        faces(COAT, pts, halves(f if q > 0 else [x[::-1] for x in f]), False, cols)


# ------------------------------------------------------------------ the building
def walls():
    for i, (x, y) in enumerate(PIERS): brickwork(x-.03, x+.78, y-.03, y+.65, T, roof_z(y+.65)-.10, 11+i)
    y0, y1 = PIERS[0][1]+.65, PIERS[2][1]-.03
    for k, x in ((-1, X0), (1, X1-.25)): # An opening for the rollers in the middle of each end.
        brickwork(x, x+.25, y0, -.55, T, 3., 21+k, 'ew'); brickwork(x, x+.25, .55, y1, T, 3., 24+k, 'ew'); brickwork(x+.004, x+.246, -.55, .55, 1.62, 3., 27+k, 'ew'); brickwork(x+.004, x+.246, -.55, .55, T, .46, 30+k, 'ew')
        tint(.62); box(CON, (x+.125, 0, 1.55), (.30, 1.50, .17)); tint(.50); [box(CON, (x+.125, s*.555, .98), (.252, .02, 1.05)) for s in (-1, 1)]; box(CON, (x+.125, 0, .47), (.27, 1.10, .04))
        tint(.56); box(CON, (x+.125, (y0+y1)/2, 3.03), (.31, y1-y0, .07))
        side = -1 if k < 0 else 1; out = X0+.07 if k < 0 else X1-.07
        container((out, y0, 0), (0, y1-y0, 0), 3.06, lambda p: roof_z(p.y)-.07, (side, 0, 0), SKY if k < 0 else OXIDE, 5+k)
    x0, x1 = PIERS[2][0]+.78, PIERS[3][0]-.03; brickwork(x0, x1, Y1-.27, Y1-.02, T, 3., 41, 'ns'); tint(.56); box(CON, ((x0+x1)/2, Y1-.145, 3.03), (x1-x0, .31, .07))
    mid = .2; container((x0, Y1-.09, 0), (mid-x0, 0, 0), 3.06, roof_z(Y1)-.06, (0, 1, 0), OXIDE, 8); container((mid, Y1-.09, 0), (x1-mid, 0, 0), 3.06, roof_z(Y1)-.06, (0, 1, 0), SKY, 9)
    tint(.45); bar(RUST, (mid, Y1-.06, 3.06), (mid, Y1-.06, roof_z(Y1)-.06), .14, .10)
COLUMNS = [(-3.84, -1.86), (2.11, -1.86), (3.87, -1.86)]
def frame():
    r = random.Random(3)
    for x, y in COLUMNS:
        tint(r.uniform(.62, .78)); ibeam(RUST, (x, y, T+.03), (x, y, roof_z(y)-.34), .24, .22, .026); tint(.5); box(RUST, (x, y, T+.02), (.38, .30, .04))
        if near():
            tint(.45); [box(IRON, (x+a*.145, y+b*.10, T+.055), (.045, .045, .035)) for a, b in SQUARE]
            for z in FLOORS[1:]: tint(.60); box(RUST, (x, y-.125, z-.19), (.30, .022, .34)); tint(.42); [box(IRON, (x+a*.10, y-.142, z-.19+b*.11), (.038, .02, .038)) for a, b in SQUARE]
    # At the back the floors lie on the brick piers, with one post beside the racks.
    tint(.5); ibeam(RUST, (2.11, Y1-.42, T), (2.11, Y1-.42, roof_z(Y1)-.30), .20, .18, .024)
    for z in FLOORS[1:]:
        b = z-THICK-.13; tint(r.uniform(.60, .72)); ibeam(RUST, (-4.0, -1.86, b), (4.0, -1.86, b), .25, .17, .026); tint(.5); ibeam(RUST, (-4.45, Y1-.42, b), (4.45, Y1-.42, b), .25, .15, .026)
        for x in (-3.84, -2.0, 0., 2.11): tint(.46); ibeam(RUST, (x, -1.86, b), (x, Y1-.42, b), .24, .15, .024) if x != 0 or not far() else None
        tint(.46); ibeam(RUST, (2.11, -.22, b), (4.45, -.22, b), .24, .15, .024)
    tint(.66); y = -1.86; ibeam(RUST, (-4.0, y, roof_z(y)-.22), (4.0, y, roof_z(y)-.22), .24, .18, .026)
def deck():
    r = random.Random(17)
    for z in FLOORS[1:]:
        for x0, x1, y0, y1 in ((-4.45, 2.21, -1.90, Y1-.30), (2.21, 4.45, -.30, Y1-.30)):
            wide = .24 if near() else .5 if not far() else 9; n = max(1, round((y1-y0)/wide)); w = (y1-y0)/n
            for i in range(n): # Boards along the front; the ones along the edge are worn pale.
                v = r.uniform(1.30, 1.75)*(1.12 if i*w < 1.1 else .85); tint(v, 'e2cdb0'); a, b = (max(x0, -3.96), x1) if y0+(i+.5)*w < PIERS[0][1]+.70 else (x0, x1); box(BOARDS, ((a+b)/2, y0+(i+.5)*w, z-THICK/2), (b-a, w-(.012 if near() else 0), THICK))
        n = 7 if near() else 3 if not far() else 1; a, b = -3.70, 1.98 # The edge, painted for safety, a kick board high.
        for i in range(n): tint(r.uniform(1.15, 1.55), YELLOW); box(COAT, (a+(b-a)*(i+.5)/n, -1.925, z-.02), ((b-a)/n-.006, .05, .19))
        if near():
            for _ in range(26): tint(r.uniform(.5, .8), '6b4630'); x = r.uniform(a+.1, b-.1); box(COAT, (x, -1.9515, z+r.choice((-.105, -.10, .062, .066, r.uniform(-.1, .06)))), (r.uniform(.03, .15), .003, r.uniform(.010, .022)))
        if not far(): # A rail where the floor behind the lift ends.
            for x in (2.32, 3.70): tint(1.26, YELLOW); pole((x, -.24, z), (x, -.24, z+1.0), .026, COAT)
            for h in (.52, 1.0): tint(1.26, YELLOW); pole((2.32, -.24, z+h), (3.70, -.24, z+h), .026, COAT)


# ------------------------------------------------------------------ racks
def racks():
    r = random.Random(29); xs = [RACK0+BAY*i for i in range(BAYS+1)]; h = LEVELS[1]; half = DEEP/2-.03
    for f, z in enumerate(FLOORS):
        for row, y in enumerate(ROWS):
            tall = min(2.05, 2.05)
            for x in xs:
                for s in (-1, 1): tint(r.uniform(1.63, 2.25), SKY); box(COAT, (x, y+s*half, z+tall/2), (.085, .07, tall))
                if far(): continue
                if near() or row == 0: tint(1.55, SKY); [bar(COAT, (x, y-half, z+a), (x, y+half, z+b), .035, .025) for a, b in ((.25, .95), (.95, .25), (1.25, 1.85))]
                if near(): tint(.5); [box(RUST, (x, y+s*half, z+.012), (.115, .12, .024)) for s in (-1, 1)]
                if near() and row == 0: tint(.09, SKY); [box(COAT, (x, y-half-.0365, z+.17+.155*i), (.026, .003, .062)) for i in range(12)]
            for a, b in zip(xs, xs[1:]):
                for s in (-1, 1): tint(r.uniform(1.55, 2.17), ORANGE); box(COAT, ((a+b)/2, y+s*half, z+h-.065), (BAY-.09, .055, .12)); near() and s < 0 and [box(COAT, (q, y+s*half-.036, z+h-.095), (.055, .012, .16)) for q in (a+.075, b-.075)]
                if not far(): tint(1.16, ORANGE); [box(COAT, (a+BAY*q, y, z+h-.045), (.05, 2*half-.05, .035)) for q in (.12, .40, .60, .88)]


# ------------------------------------------------------------------ roof
PANE, SQUARES = 'Machine_Pane', ((0, 0), (1, 0), (1, 1), (0, 1))
WINDOW, LIGHTS = (.35, .72, 1.18), ((-1.95, 1.), (1.95, .92))      # the roof windows: their middle, half their width and length; where they lie
def roof():
    y0, y1, x = Y0-.42, Y1+.14, 4.96; lift = .06; foot = V((-x, y0, roof_z(y0)+lift)); way = V((0, y1-y0, roof_z(y1)-roof_z(y0))); r = random.Random(5)
    n = 12 if not far() else 4; w = 2*x/n; up = V((1, 0, 0)).cross(way).normalized()
    for i in range(n): # Each sheet runs from front to back; some are rusty, all are streaked.
        old = i in (3, 10) and not far(); hue = '7d6a5c' if old else 'a9aaa6'; cuts = (0, .10, .45, .92, 1.) if near() else (0, 1.); cuts = cuts if far() or not (near() or any(-x+w*i-.1 < c_+WINDOW[1] and -x+w*(i+1)+.1 > c_-WINDOW[1] for c_, _ in LIGHTS)) else sorted({*cuts, *((WINDOW[0]+s_*WINDOW[2]-y0)/(y1-y0) for s_ in (-1, 1))}); glass = lambda j, a: not far() and any(abs(-x+w*i+(w+over)*(j+.5)/k-c_) < WINDOW[1] for c_, _ in LIGHTS) and abs(y0+(y1-y0)*(cuts[a]+cuts[a+1])/2-WINDOW[0]) < WINDOW[2]; waves = (4 if near() else 3)*(1 if not far() else 0); m = COAT if old else GALV
        k = waves*4 if near() else waves*2 if waves else 1; hs = [[0, 1, 0, -1][j % 4] if near() else [1, -1][j % 2] if waves else 0 for j in range(k+1)]; over = .03 if i < n-1 else 0; out = .012*(i % 2); base = r.uniform(.42, .60) if not old else r.uniform(.9, 1.2)
        for s in (1, -1):
            pts, cols = [], []
            for t in cuts:
                for j in range(k+1): pts.append(foot+way*t+V((w*i+(w+over)*j/k, 0, 0))+up*(out+hs[j]*.026+s*.004)); c = lin(hue, base*(1 if hs[j] >= 0 else .66)*(1 if s > 0 else .6)); cols.append(blend(c, [q*1.4 for q in STAIN], min(.8, (.34 if t in (0, .92, 1.) else .16)*r.uniform(.1, 1.7)*(1 if near() else .5))))
            f = [(a*(k+1)+j, a*(k+1)+j+1, (a+1)*(k+1)+j+1, (a+1)*(k+1)+j) for a in range(len(cuts)-1) for j in range(k) if not glass(j, a)]; faces(m, pts, f if s > 0 else [q[::-1] for q in f], True, cols, [((p.x+x)*.4, (p.y-y0)*.4) for p in pts])
    at = lambda px, py, h=0.: V((px, py, roof_z(py)+lift))+up*h
    # A rusty strap holds the sheets down over the front beam; bolts through the ribs further back.
    tint(.95); bar(RUST, at(-x+.02, -1.86, .045), at(x-.02, -1.86, .045), .15, .02)
    if near(): tint(.42); [box(IRON, at(-x+.2+.414*i, q, .060 if q < 0 else .032), (.04, .04, .024)) for i in range(24) for q in (-1.86, .95, 2.5)]
    if not far(): tint(.5); [bar(RUST, at(-x+.25, q, -.085), at(x-.25, q, -.085), .08, .10) for q in (-.55, .95, 2.45)]
    for cx, v in LIGHTS: # Old factory windows laid in the roof, over holes in the sheets; panes that broke were mended with what there was.
        cy, a, b = WINDOW
        if far(): tint(.09, '9fc0c8'); faces(COAT, [at(cx+s*a, cy+q*b, .10) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
        for i in range(3 if not far() else 0):
            for j in range(2):
                q = [(cx-a+a*(j+u), cy-b+2*b*(i+t)/3) for u, t in SQUARES]; kind = {(-1, 0, 1): 'board', (1, 2, 0): 'sheet', (1, 1, 1): 'broken'}.get((-1 if cx < 0 else 1, i, j)); pts = [at(*c, h) for h in (.094, .104) for c in q]
                if kind == 'board': tint(.62); g.hexa(BOARDS, pts)
                elif kind == 'sheet': tint(.8); g.hexa(RUST, pts)
                elif kind == 'broken': tint(1.); low = at(*q[0], .10); [faces(PANE, [at(*q[c], .10), at(*q[(c+1) % 4], .10), at(*q[c], .10).lerp(at(*q[(c+2) % 4], .10), t)], [(0, 1, 2)]) for c, t in ((0, .34), (1, .46), (3, .22))]
                else: tint(1.); g.hexa(PANE, pts) if near() else faces(PANE, pts[4:], [(0, 1, 2, 3)])
        for s in (-1, 1): tint(v, CREAM); bar(COAT, at(cx+s*a, cy-b-.06, .075), at(cx+s*a, cy+b+.06, .075), .12, .17); tint(v*.92, CREAM); bar(COAT, at(cx-a+.06, cy+s*b, .075), at(cx+a-.06, cy+s*b, .075), .12, .17)
        if not far(): tint(v*.9, CREAM); bar(COAT, at(cx, cy-b, .125), at(cx, cy+b, .125), .05, .05); [bar(COAT, at(cx-a, cy+q*b/3, .125), at(cx+a, cy+q*b/3, .125), .05, .05) for q in (-1, 1)]


# ------------------------------------------------------------------ hand lift, rollers, pallet truck
CAGE = (2.33, 3.65, -1.70, -.62)
def lift():
    x0, x1, y0, y1 = CAGE; cx, cy, z = (x0+x1)/2, (y0+y1)/2, FLOORS[1]; top = z+1.95
    for x in (cx-.27, cx+.27): GRAIN[0] = 1.7; tint(1.69, YELLOW); ibeam(COAT, (x, -.42, T), (x, -.42, 7.55), .15, .20, .03); GRAIN[0] = 1.
    for q in ((.40, 2.3, 4.6, 7.2) if not far() else (7.2,)): tint(1.35, YELLOW); box(COAT, (cx, -.36, q), (.80, .05, .17))
    tint(.5); box(RUST, (cx, -.40, T+.02), (.95, .40, .04))
    planks(x0, x1, y0, y1, z-.03, 'y', .19, .05, BOARDS, 8)
    for y in (y0+.03, y1-.03): tint(1.55, YELLOW); box(COAT, (cx, y, z-.10), (x1-x0, .06, .10))
    for x in (x0+.03, x1-.03): tint(1.55, YELLOW); box(COAT, (x, cy, z-.10), (.06, y1-y0-.12, .10))
    for x in (x0+.03, x1-.03):
        for y in (y0+.03, y1-.03): tint(1.62, YELLOW); bar(COAT, (x, y, z-.05), (x, y, top), .05)
        tint(1.49, YELLOW); bar(COAT, (x, y0, top), (x, y1, top), .07, .08)
    for y in (y0+.03, cy, y1-.03): tint(1.49, YELLOW); bar(COAT, (x0, y, top), (x1, y, top), .07, .08)
    if not far(): tint(.5); [box(IRON, (cx+s*.27, -.545, q), (.12, .10, .16)) for s in (-1, 1) for q in (z+.15, z+1.70)] # Rollers on the masts.
    # The shaft under the roof, its two lifting wheels and chains, and the drive chain down behind the pier.
    drive = 4.10; tint(.6); bar(IRON, (2.24, cy, TOPSHAFT), (drive+.12, cy, TOPSHAFT), .07)
    for x in (x0+.12, x1-.12):
        with spot((x, cy, TOPSHAFT), 'X'): tint(.9); sprocket(.20, .07, RUST)
        tint(.75); bar(IRON, (x, cy+.0, top+.04), (x, cy+.0, TOPSHAFT-.1), .045, .03) if not near() else [bar(IRON, (x, cy, top+.04+.09*i), (x, cy, top+.115+.09*i), .05 if i % 2 else .026, .026 if i % 2 else .05) for i in range(int((TOPSHAFT-top-.12)/.09))]
    for x in (2.24, 3.86): tint(.55); box(RUST, (x, cy, TOPSHAFT+.10), (.10, .30, .34)); ibeam(RUST, (x, -1.86, TOPSHAFT+.32), (x, .2, TOPSHAFT+.32), .16, .12, .02)
    if far(): return
    with spot((drive, cy, TOPSHAFT), 'X'): tint(.8); sprocket(.14, .05, RUST)
    with spot((drive, cy, AXLE), 'X'): tint(.8); sprocket(.11, .05, RUST)
    chain((drive, cy, AXLE), (drive, cy, TOPSHAFT), .11, .14, (1, 0, 0)); tint(.55, GREEN); box(COAT, (WHEEL_X-.02, cy, AXLE), (.30, .34, .34)); tint(.5); box(RUST, (WHEEL_X-.02, cy, (T+AXLE-.17)/2), (.18, .20, AXLE-.17-T))
def ladder():
    """The way up for people: between the lift and the end wall, on to the floors behind the lift."""
    a, b, y, top = 3.93, 4.33, -.37, FLOORS[2]+1.05; tint(1.35, YELLOW); [bar(COAT, (x, y, T), (x, y, top), .04, .07) for x in (a, b)]
    if far(): return
    n = int((FLOORS[2]-T)/(.30 if near() else .60)); tint(1.22, YELLOW); [bar(COAT, (a, y, T+(FLOORS[2]-T)*(i+1)/n), (b, y, T+(FLOORS[2]-T)*(i+1)/n), .032) for i in range(n)]
    [bar(COAT, (x, y, top-.02), (x, y+.45, top-.02), .035) for x in (a, b)]; [bar(COAT, (x, y+.45, top), (x, y+.45, FLOORS[2]), .035) for x in (a, b)]
def hand_wheel():
    y = Y0-.14; tint(.6); not far() and bar(IRON, (WHEEL_X, y-.05, AXLE), (WHEEL_X, -1.35, AXLE), .07)
    with spot((WHEEL_X, y, AXLE), '-Y'):
        tint(.30); g.torus(BLACK, (0, 0), 0, .46, .06, 30, 8); tint(1.2, RED); rev(COAT, [(-.05, .33), (-.05, .41), (.05, .41), (.05, .33)], 26); rev(COAT, [(-.06, 0), (-.06, .10), (.08, .10), (.08, 0)], 14)
        if not far(): tint(1.05, RED); [bar(COAT, (.08*math.cos(a), .08*math.sin(a), 0), (.35*math.cos(a), .35*math.sin(a), 0), .055, .035) for a in (math.tau*i/8 for i in range(8))]
        tint(.6); bar(IRON, (.30, .29, .02), (.30, .29, .20), .045); bolts(.08, .06, 5, .025)
def rollers():
    for x0, x1 in ((-4.99, -4.02), (4.42, 4.99)): # The east one stops short: the ladder stands behind it.
        for y in (-.40, .40): tint(.62); box(RUST, ((x0+x1)/2, y, .70), (x1-x0, .05, .14)); [box(RUST, (q, y, (T+.63)/2), (.055, .055, .63-T)) for q in (x0+.10, x1-.10) if abs(q) > 4.76 or abs(q) < 4.45]
        n = round((x1-x0)/.14) if not far() else 1
        for i in range(n): x = x0+.04+(x1-x0-.08)*(i+.5)/n; tint(.95); tube(ZINC, [(x, -.37, .745), (x, .37, .745)], .052, 10) if not far() else box(ZINC, (x, 0, .72), (x1-x0, .74, .10))
def truck(hue='8c4030'):
    """A hand pallet truck, its forks towards the pallet in front."""
    x, y = -.62, -2.52
    for s in (-1, 1): tint(1.1, hue); box(COAT, (x-.45, y+s*.20, T+.085), (1.05, .15, .06)); tint(.25); far() or box(BLACK, (x-.86, y+s*.20, T+.04), (.10, .09, .08))
    tint(1.0, hue); box(COAT, (x+.13, y, T+.17), (.16, .52, .24)); box(COAT, (x+.22, y, T+.28), (.20, .22, .30)); tint(.25); far() or [box(BLACK, (x+.24, y+s*.07, T+.085), (.17, .05, .17)) for s in (-1, 1)]
    tint(.35); pole((x+.26, y, T+.35), (x+.52, y, T+1.14), .022, BLACK); far() or pole((x+.52, y-.17, T+1.16), (x+.52, y+.17, T+1.16), .022, BLACK)


# ------------------------------------------------------------------ one pallet of each kind of goods
W, D, H = .82, .84, .125
def pallet():
    r = random.Random(3)
    if far(): tint(1.0, 'ab875f'); return box(COAT, (0, 0, H/2), (W, D, H))
    if near(): [(tint(r.uniform(.8, 1.2), 'ab875f'), box(COAT, (0, -D/2+.06+i*(D-.12)/4, H-.012), (W, .125, .024))) for i in range(5)]
    else: tint(1.3, 'ab875f'); box(COAT, (0, 0, H-.012), (W, D, .024))
    if not near(): tint(.45, '97754d'); return box(COAT, (0, 0, (H-.024)/2), (W-.04, D-.04, H-.024))
    for x in (-W/2+.05, 0, W/2-.05): tint(1.0, '97754d'); box(COAT, (x, 0, (H-.024)/2), (.09, D, H-.024))
def cartons():
    r = random.Random(6); tones = ('9c7650', '8f6b48', 'a5815a')
    if far(): tint(.8, tones[0]); return box(COAT, (0, 0, H+.35), (W-.04, D-.04, .70))
    for k in range(2):
        for i in (-1, 1):
            for j in (-1, 1):
                w, d, h = .385, .395, .345; x, y, z = i*.197+r.uniform(-.006, .006), j*.202+r.uniform(-.006, .006), H+k*.35+h/2; tint(r.uniform(.66, .98), r.choice(tones)); box(COAT, (x, y, z), (w, d, h), r.uniform(-.015, .015))
                if near(): tint(.95, 'bb9c6c'); box(COAT, (x, y+j*(d/2-.02), z+.02), (.05, .05, h-.03)); k and box(COAT, (x, y, z+h/2), (.05, d-.01, .006))
def crate():
    w, d, h = .74, .76, .70; z = H+h/2; r = random.Random(2); hue = 'a27b52'
    if far(): tint(1.1, hue); return box(COAT, (0, 0, z), (w, d, h))
    if not near(): tint(.85, hue); box(COAT, (0, 0, z), (w, d, h)); tint(.6, hue); return [bar(COAT, (-w/2+.09, s*(d/2+.012), H+.09), (w/2-.09, s*(d/2+.012), H+h-.09), .022, .08) for s in (-1, 1)]
    tint(.22, hue); box(COAT, (0, 0, z), (w-.05, d-.05, h-.02)); n = 4
    for i in range(n):
        q = H+h*(i+.5)/n; e = h/n-.018
        for s in (-1, 1): tint(r.uniform(.72, 1.10), hue); box(COAT, (0, s*(d/2-.015), q), (w-.01, .03, e)); tint(r.uniform(.72, 1.10), hue); box(COAT, (s*(w/2-.015), 0, q), (.03, d-.065, e))
        tint(r.uniform(.8, 1.15), hue); box(COAT, (0, -d/2+d*(i+.5)/n, H+h), (w, d/n-.012, .03))
    if not near(): return
    for s in (-1, 1):
        y = s*(d/2+.012); tint(.80, hue); [box(COAT, (a*(w/2-.045), y, z), (.09, .025, h)) for a in (-1, 1)]; [box(COAT, (0, y, H+b), (w-.18, .025, .085)) for b in (.045, h-.045)]; bar(COAT, (-w/2+.09, y, H+.09), (w/2-.09, y, H+h-.09), .022, .08)
def plates():
    r = random.Random(8); n = 9 if near() else 4 if not far() else 1; e = .43/n
    for i in range(n): old = i % 4 == 2; tint(r.uniform(.5, .95), '7a5a48' if old else '757a7c'); box(COAT, (r.uniform(-.015, .015), r.uniform(-.02, .02), H+e*(i+.5)), (W-.05, D-.05, e-(.012 if near() else .008 if not far() else 0)), r.uniform(-.02, .02))
    if near(): tint(.30); [box(BLACK, (x, 0, H+.222), (.035, D+.012, .448)) for x in (-.22, .22)]
def pipes():
    R = .125; spots = [(-.25, 0), (0, 0), (.25, 0), (-.125, 1), (.125, 1), (0, 2)]
    if far(): tint(.75, '8a9092'); return faces(COAT, [(x, y, z) for y in (-D/2, D/2) for x, z in ((-.37, H), (.37, H), (.08, H+.68), (-.08, H+.68))], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    r = random.Random(1)
    n = 12 if near() else 10
    for x, k in spots:
        with spot((x, 0, H+R+k*R*1.732), '-Y'):
            c = lin('868b8c', r.uniform(.55, .85)); L = D/2-r.uniform(0, .03); rev(COAT, [(-L, R*.80), (-L, R-.003), (L, R-.003), (L, R*.80)], n, [c]*4); hole = lin('2a2826')
            if near(): rev(COAT, [(L, R*.80), (L-.25, R*.72), (L-.25, 0)], n, [hole]*3); rev(COAT, [(-L+.25, 0), (-L+.25, R*.72), (-L, R*.80)], n, [hole]*3)
            else: rev(COAT, [(L, R*.80), (L, 0)], n, [hole]*2); rev(COAT, [(-L, 0), (-L, R*.80)], n, [hole]*2)
    tint(.9, '97754d'); [box(COAT, (s*.385, 0, H+.035), (.05, D-.1, .07)) for s in (-1, 1)]
def ingots():
    r = random.Random(4); n, m = (4, 3) if near() else (4, 1) if not far() else (1, 1); w, h = (W-.08)/n, .42/m
    for k in range(m):
        for i in range(n):
            x = -W/2+.04+w*(i+.5); z = H+h*k; a, b = w/2-.006, w/2-(.028 if n > 1 else .02); y = D/2-.04-r.uniform(0, .03); tint(r.uniform(.48, .85), '4d4f52'); faces(COAT, [(x+u*q, v*(y-(a-q)), zz) for q, zz in ((a, z), (b, z+h-.006)) for u, v in SQUARE], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def parts():
    r = random.Random(9)
    for s in (-1, 1):
        for k in range(4 if s < 0 else 3):
            if far() and k: continue
            z = H+.115*k; h = .108 if not far() else .40; R = .185; q = r.uniform(-.012, .012)
            with spot((s*.205+q, -.17+q, z)): c = lin('43464a', r.uniform(.7, 1.15)); rev(COAT, [(.0, R-.03), (.02, R), (h-.02, R), (h, R-.03), (h, .10), (.02, .10)], 12, [c, c, c, blend(c, [.4]*3, .15), c, [x*.3 for x in c]])
    tint(.9, '5b5148'); box(COAT, (-.19, .22, H+.13), (.34, .30, .26)); tint(1.2, '6d7478'); far() or box(COAT, (.20, .21, H+.09), (.30, .32, .18)); far() or box(COAT, (.20, .21, H+.24), (.16, .32, .12))
    if near():
        with spot((-.19, .22, H+.26)): tint(.9, '7a8084'); rev(COAT, [(0, .11), (.05, .11), (.05, .05), (.14, .05), (.14, 0)], 12)
def bricks():
    r = random.Random(5); n = 6 if near() else 3 if not far() else 1; h = .60/n
    for k in range(n):
        for i in range(3 if near() else 1):
            for j in (-1, 1) if near() else (0,): L = (W-.08)/(3 if near() else 1); d = (D-.08)/(2 if near() else 1); tint(r.uniform(.75, 1.35), r.choice(('8f5140', '9a5a46', '84493a'))); box(COAT, (-W/2+.04+L*(i+.5), j*d/2, H+h*(k+.5)), (L-.012*bool(near()), d-.012*bool(near()), h-.010*bool(not far())))
def boards():
    r = random.Random(7); n, m = (5, 7) if near() else (1, 4) if not far() else (1, 1); w, h = (W-.06)/n, .56/m
    for k in range(m):
        for i in range(n): tint(r.uniform(.9, 1.5), r.choice(('b08a5e', 'a17c54'))); box(COAT, (-W/2+.03+w*(i+.5), r.uniform(-.02, .02), H+h*(k+.5)), (w-.008*(n > 1), D-.02, h-.010*(m > 1)))
LOOKS = {'box': cartons, 'crate': crate, 'plate': plates, 'pipe': pipes, 'ingot': ingots, 'part': parts, 'brick': bricks, 'board': boards}
def load(draw): return lambda: (pallet(), draw())


def damp(x, y):
    blot = .35+1.1*abs(math.sin(x*2.4+1.3*math.sin(y*2.1))*math.sin(y*2.9+1.7*math.sin(x*1.5))); inside = 1 if abs(x) < 4.6 and -1.9 < y < 2.6 else 0
    return blot*(.18*inside+.45*(.5+.5*math.sin(x*2.3+y)*math.sin(y*3.1-x*.8))+.5*max(0, 1-abs(y+2.05)/.35)*(abs(x) > 3.9)+.3*near_to((3., -1.4), 1.1)(x, y))
def fixed(): slab(T, damp); walls(); frame(); deck(); racks(); roof(); lift(); ladder(); hand_wheel(); rollers(); truck()


PARTS = [('Steel', None, Matrix.Identity(4), fixed)]+[('Load_'+k, None, Matrix.Identity(4), load(f)) for k, f in LOOKS.items()]
MARKS = {'Port_goods_in': (-5, 0, .8), 'Port_goods_out': (5, 0, .8)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); [drum.material(n, (1., 1., 1.)) for n in (COAT, GALV, BOARDS)]; pane(); export(PARTS, MARKS, (Path(q.output)/'pallet_store_g1.glb').resolve(), pictures, (5., 3.), 8.75)
