"""The grade 1 Cooling Station on its 14 x 22 m plot: a U-bend of rollers under four spray arches, and a long bath.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/cooling_ubend_builder.py -- --output assets/buildings/steelworks/salvage

After the mockup .asset-image/concepts/steelworks-g1/cooling_ubend_bath-v1.png. The owner, 23 and 24 Dec 2026: "add a simple bath for
the cooling station to fill the space better", "follow a U Bend and then the bath could be longer/wider", "coolant station
should have a port that then feeds the liquid/gas through a pipe to the bath".

The ingots' way: glowing, two abreast, over the north edge 0.80 m up, south under the arches, round the bend and back north, climbing.
A table at the top turns pairs west, down a slide into the bath, four abreast. The bath's rollers carry them south, up out of the water,
over the wall and down to the south edge, cold. Water comes in on the east side at 0.65 m, crosses over the rollers, falls into the bath
through three spouts, feeds the arches through a branch, and goes on to the west edge for a second station.
What the arches spray is caught in trays and lifted back by the hand pump. The tractor wheel turns the rollers.
scripts/cooling_ubend_model.gd moves it and lays the ingots with shaders/cooling_ingots.gdshader, which knows the same way: keep them alike.
Blender's axes: X east, Y north, Z up, metres. The origin is the middle of the plot.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from salvage_kit import *
from casting_ingot_wheel_builder import shed, at

COAT, GALV, BOARDS = 'Loose_Paint', 'Loose_Galvanised', 'Loose_Timber'   # clean sheet and grey boards, made in scripts/loose_store.gd
T = .15
EAST, WEST, BEND, HALF = 2., -.9, -7.5, 1.1          # the rollers' two legs, where the bend begins, half their width
MID, RAD = (EAST+WEST)/2, (EAST-WEST)/2
IN_Z, END_Z, END_Y = .80, 1.65, 8.4                  # height of the rollers' top at the inlet and at the end, and where the end is
L1, L2, L3 = 11-BEND, math.pi*RAD, END_Y-BEND
BX, BW, BY0, BY1, RIM, WATER = -4.37, 1.65, -5.75, 9.35, 1.10, .72   # the bath: middle, half its bore, its ends inside, rim, water
WALL = .25
RACK, RISE, CREST, CREST_Z = .42, -1.6, -6.1, 1.38   # the bath's rollers; where they start to climb; the top of the climb
MAIN_Y, MAIN_Z, PIPE = 4., 3.75, .17
ARCHES = ((-5.8, RED), (-3.4, YELLOW), (-1., BLUE), (1.4, IVORY)); LEG_W, LEG_E = -2.31, 3.46
NOZZLES = [x+d for x in (WEST, EAST) for d in (-.62, 0, .62)]
BRANCH = 4.02
SHAFT_Y = -6.6
STACK = (-4.425, 7.765, 8.80)                        # the middle of the hood's stack, and its mouth


def way(s):
    """The top of the rollers s metres from the north edge, and the heading."""
    if s < L1: return V((EAST, 11-s, IN_Z)), -math.pi/2
    if s < L1+L2: a = -(s-L1)/RAD; return V((MID+RAD*math.cos(a), BEND+RAD*math.sin(a), IN_Z)), a-math.pi/2
    return V((WEST, BEND+s-L1-L2, IN_Z+(END_Z-IN_Z)*(s-L1-L2)/L3)), math.pi/2
def side(h): return V((math.sin(h), -math.cos(h), 0))
def lift(y): return RACK if y > RISE else RACK+(CREST_Z-RACK)*(RISE-y)/(RISE-CREST) if y > CREST else CREST_Z+(IN_Z-CREST_Z)*(CREST-y)/(CREST+11)
def roller(p, d, half, r=.085):
    if near():
        with spot(p, d): rev(ZINC, [(-half, 0), (-half, r), (half, r), (half, 0)], 10)
    else: d = V(d); bar(ZINC, p-d*half, p+d*half, r*1.8)


# ------------------------------------------------------------------ the rollers with the bend
def ribbon():
    n = 14 if near() else 9 if not far() else 6; total = L1+L2+L3-.52; stops = [0, L1]+[L1+L2*(i+1)/n for i in range(n)]+[total]
    for k in (-1, 1): # Channel steel on both sides, a little higher than the rollers, so that nothing slides off.
        for a, b in zip(stops, stops[1:]):
            (p, h), (q, i) = way(a), way(b); o = lambda d, z, v=1.: (tint(v), [e+side(t)*k*d+UP*z for e, t in ((p, h), (q, i))])[1]
            for w0, w1, z0, z1, v in ((HALF+.02, HALF+.08, -.26, .10, .74), (HALF+.08, HALF+.15, .05, .10, .82), (HALF+.08, HALF+.15, -.26, -.21, .6)):
                if far() and w1 > HALF+.1: continue
                lo, hi, lo1, hi1 = o(w0, z0, v), o(w0, z1, v), o(w1, z0, v), o(w1, z1, v); g.hexa(RUST, [lo[0], lo1[0], hi1[0], hi[0], lo[1], lo1[1], hi1[1], hi[1]])
    gap = .30 if near() else .60
    if far(): tint(.42); [g.hexa(ZINC, [e+side(t)*k*(HALF+.02)+UP*z for e, t in (way(a), way(b)) for k, z in ((-1, -.16), (1, -.16), (1, -.03), (-1, -.03))]) for a, b in zip(stops, stops[1:])]
    for i in range(int(total/gap) if not far() else 0): p, h = way((i+.5)*gap); tint(rnd.uniform(.50, .82)); roller(p-UP*.088, side(h), HALF+.01)
    for i in range(18 if not far() else 10): # Legs, on both sides, away from the arches' feet and the shaft.
        p, h = way(.45+(total-.9)*i/(17 if not far() else 9))
        for k in (-1, 1): q = p+side(h)*k*(HALF+.06); tint(.55); bar(RUST, (q.x, q.y, T), (q.x, q.y, p.z-.2), .12); near() and (tint(.5), box(RUST, (q.x, q.y, T+.02), (.24, .24, .04)))
        tint(.45); near() and bar(RUST, V((p.x, p.y, p.z-.30))+side(h)*(HALF+.05), V((p.x, p.y, p.z-.30))-side(h)*(HALF+.05), .07)
    if near(): # Bearings on the outside, one to a roller.
        for i in range(int(total/gap)):
            p, h = way((i+.5)*gap); q = p+side(h)*(HALF+.115)*(1 if i % 2 else -1)-UP*.09; tint(.55); box(IRON, q, (.07, .09, .09), h)
    for x in (EAST, WEST): # Trays that catch the water, falling to a gutter into the sump.
        tint(.62); box(ZINC, (x, -1.6, T+.07), (1.86, 9.6, .04)); [box(ZINC, (x+k*.93, -1.6, T+.14), (.04, 9.6, .18)) for k in (-1, 1)]; [box(ZINC, (x, y, T+.14), (1.86, .04, .18)) for y in (-6.4, 3.2)]
        if not far(): tint(.30, '3d5452'); box(PAINT, (x, -1.6, T+.105), (1.76, 9.5, .03))
    tint(.6); box(ZINC, (1.45, -.55, T+.03), (6.0, .30, .06)); tint(.35, '3d5452'); not far() and box(PAINT, (3.6, -.55, T+.065), (1.3, .22, .02))
def transfer():
    """The table at the end of the climb, its pusher, and the slide into the bath."""
    z = END_Z; tint(.62); box(ZINC, (WEST-.0, END_Y+.02, z-.05), (2.2, 1.1, .05)); [(tint(.5), bar(RUST, (WEST+a*1.0, END_Y+b*.45, T), (WEST+a*1.0, END_Y+b*.45, z-.07), .11)) for a, b in SQUARE]
    a, b = V((-1.98, END_Y, z-.045)), V((-2.80, END_Y, 1.095)); tint(.72); g.hexa(ZINC, [p+V((0, k*.55, d)) for p in (a, b) for k, d in ((-1, -.04), (1, -.04), (1, 0), (-1, 0))])
    for k in (-1, 1): tint(.6); g.hexa(RUST, [p+V((0, k*.55+w, d)) for p in (a, b) for w, d in ((-.03, -.06), (.03, -.06), (.03, .20), (-.03, .20))])
    tint(.7); tube(ZINC, [(.42, END_Y, z+.12), (1.55, END_Y, z+.12)], .06, 8); tint(.55); box(RUST, (.53, END_Y, z+.02), (.20, .30, .34)); bar(RUST, (.53, END_Y, T), (.53, END_Y, z-.12), .14)
def pusher(): tint(.75, YELLOW); box(PAINT, (0, 0, .13), (.08, .32, .22)); tint(.7); tube(ZINC, [(0, 0, .12), (1.2, 0, .12)], .035, 8)


# ------------------------------------------------------------------ the bath and the way out
def plank(p, axis, long, size): # Its grain runs along it.
    with spot(p, axis): box(BOARDS, (0, 0, 0), (*size, long))
def bath():
    x0, x1, y0, y1 = BX-BW-WALL, BX+BW+WALL, BY0-WALL, BY1+WALL; r = random.Random(4)
    tint(.30); box(CON, (BX, (y0+y1)/2, T+.03), (2*BW+.1, BY1-BY0+.1, .06))
    for x, s in ((x0, -1), (x1, 1)): # Planks behind steel posts, lined with sheet.
        tint(.28); box(RUST, (x-s*(WALL-.04), (y0+y1)/2, (T+RIM)/2), (.07, y1-y0, RIM-T-.06))
        for j in range(4 if not far() else 1): h = (RIM-T-.08)/(4 if not far() else 1); tint(r.uniform(.8, 1.5), 'c2ab93'); plank((x-s*.10, (y0+y1)/2, T+h*(j+.5)), 'Y', y1-y0-.02, (h-.012, .12))
        n = 9
        for i in range(n):
            y = y0+.10+(y1-y0-.2)*i/(n-1)
            if s < 0: tint(r.uniform(.5, .72)); ibeam(RUST, (x-.05, y, T), (x-.05, y, RIM-.05), .15, .16, .022); near() and [box(IRON, (x-.12, y+k*.05, T+z), (.03, .03, .03)) for k in (-1, 1) for z in (.25, .75)]
            elif not far(): tint(r.uniform(.5, .7)); box(RUST, (x-.015, y, (T+RIM)/2), (.03, .14, RIM-T-.06))
    for y, s in ((y0, -1), (y1, 1)):
        tint(.28); box(RUST, (BX, y-s*(WALL-.04), (T+RIM)/2), (2*BW+.1, .07, RIM-T-.06))
        for j in range(4 if not far() else 1): h = (RIM-T-.08)/(4 if not far() else 1); tint(r.uniform(.8, 1.5), 'c2ab93'); plank((BX, y-s*.10, T+h*(j+.5)), 'X', 2*BW+.2, (.12, h-.012))
        for x in (x0+.10, BX-.85, BX+.85, x1-.10): tint(.6); ibeam(RUST, (x, y+s*.05, T), (x, y+s*.05, RIM-.05), .15, .16, .022)
    tint(.66); [box(RUST, (x-s*(WALL/2-.02), (y0+y1)/2, RIM-.02), (WALL+.02, y1-y0+.10, .06)) for x, s in ((x0, -1), (x1, 1))]; [box(RUST, (BX, y-s*(WALL/2-.02), RIM-.02), (2*BW, WALL+.10, .06)) for y, s in ((y0, -1), (y1, 1))]
    if near(): tint(.95, 'b9b3a4'); [box(CON, (x-s*(WALL-.0), (y0+y1)/2, WATER+.05), (.012, y1-y0-.5, .05)) for x, s in ((x0, -1), (x1, 1))] # Lime at the water's edge.
    # A plank gangway with a rail over the water, and three steps up to it.
    y, z = .55, RIM+.10; tint(.6); [ibeam(RUST, (x0-.02, y+k*.33, RIM+.045), (x1+.02, y+k*.33, RIM+.045), .09, .08) for k in (-1, 1)]; planks(x0-.05, x1+.02, y-.40, y+.40, z+.025, 'y', .22, .045); rail([(x0+.05, y-.36, z+.04), (BX, y-.36, z+.04), (x1-.05, y-.36, z+.04)]) if far() else yellow_rail(x0+.05, x1-.05, y-.36, z+.04)
    for i in range(3 if not far() else 0): tint(.6); box(WOOD, (x0-.36, y, T+.28*(i+1)), (.30-.0*i, .62, .05)); [box(RUST, (x0-.36, y+k*.33, T+.16*(i+1)), (.30, .04, .28)) for k in (-1, 1)]
def yellow_rail(x0, x1, y, z):
    tint(.9, YELLOW); [bar(PAINT, (x, y, z), (x, y, z+.95), .05) for x in (x0, (x0*2+x1)/3, (x0+2*x1)/3, x1)]; [bar(PAINT, (x0, y, z+h), (x1, y, z+h), .05) for h in (.5, .95)]
def climb():
    """The bath's rollers and the way out: up through the water, over the wall, down to the edge."""
    gap = .30 if near() else .62; w = 1.60; tops = [(BY1-.2, RACK), (RISE, RACK), (CREST, CREST_Z), (-10.98, IN_Z)]
    for k in (-1, 1):
        for (a, za), (b, zb) in zip(tops[1:], tops[2:]): tint(.95, YELLOW); bar(PAINT, (BX+k*(w-.01), a, za+.06), (BX+k*(w-.01), b, zb+.06), .09, .24); tint(.5); far() or bar(RUST, (BX+k*(w-.0), a, za-.12), (BX+k*(w-.0), b, zb-.12), .07, .12)
        tint(.4); bar(RUST, (BX+k*w, tops[0][0], RACK-.09), (BX+k*w, RISE, RACK-.09), .06, .14)
    y = BY1-.35
    while y > -10.95 and not far(): tint(rnd.uniform(.42, .62) if y < RISE else .35); roller(V((BX, y, lift(y)-.088)), (1, 0, 0), w-.03); y -= gap
    if far(): tint(.42); [g.hexa(ZINC, [V((BX+k*w, y, z+d)) for y, z in (p, q) for k, d in ((-1, -.14), (1, -.14), (1, -.03), (-1, -.03))]) for p, q in zip(tops, tops[1:])]
    for y in (-6.75, -8.1, -9.5, -10.8):
        for k in (-1, 1): tint(.55); bar(RUST, (BX+k*w, y, T), (BX+k*w, y, lift(y)-.18), .13); near() and box(RUST, (BX+k*w, y, T+.02), (.26, .26, .04))
        tint(.5); far() or bar(RUST, (BX-w, y, T+.34), (BX+w, y, T+.34), .07)
    # The chain case that takes the shaft's turning up to the rollers.
    tint(.85, GREEN); box(PAINT, (BX+w+.24, SHAFT_Y, .86), (.20, .46, 1.12)); tint(.5); near() and [box(IRON, (BX+w+.35, SHAFT_Y+a*.17, .86+b*.48), (.03, .04, .04)) for a, b in SQUARE]


# ------------------------------------------------------------------ the water
def arches():
    for i, (y, hue) in enumerate(ARCHES): # The frames of a car wash.
        top = 3.45
        for x in (LEG_W, LEG_E):
            tint(rnd.uniform(.72, .84), hue); box(PAINT, (x, y, (T+top-.44)/2+.02), (.24, .50, top-.44-T)); tint(.5); box(RUST, (x, y, T+.03), (.25, .66, .06))
            if near(): tint(.3); [box(BLACK, (x, y-.252, z), (.10, .006, .16)) for z in (2.72,)]; tint(.45); [box(IRON, (x, y+k*.29, T+.08), (.05, .05, .05)) for k in (-1, 1)]
        x0, x1 = LEG_W-.14, LEG_E+.14; tint(.84, hue); box(PAINT, ((x0+x1)/2, y, top-.22), (x1-x0, .54, .44)); tint(.7, hue); near() and [box(PAINT, ((x0+x1)/2, y+k*.275, top-.22+d), (x1-x0-.1, .015, .04)) for k in (-1, 1) for d in (-.17, .17)]
        if near(): tint(.55); [box(RUST, (x0+.12+(x1-x0-.24)*j/9, y+k*.285, top-.22), (.05, .02, .05)) for j in range(10) for k in (-1, 1)]
        tint(.72); tube(ZINC, [(x0+.35, y, top-.60), (x1-.05, y, top-.60)], .055, 8) if not far() else bar(ZINC, (x0+.35, y, top-.60), (x1-.05, y, top-.60), .1)
        for x in NOZZLES if not far() else (): tint(.55); bar(IRON, (x, y, top-.60), (x, y, top-.84), .06); tint(.75, 'a5864a'); near() and box(PAINT, (x, y, top-.80), (.11, .11, .07)); tint(.5); near() and box(IRON, (x, y, top-.50), (.05, .10, .14))
        # A small pipe with its cock from the branch.
        tint(.85, BLUE); tube(PAINT, [(BRANCH, y+.36, MAIN_Z), (BRANCH, y+.36, top-.60), (BRANCH, y, top-.60), (x1-.05, y, top-.60)], .05, 8) if not far() else bar(PAINT, (BRANCH, y, top-.60), (x1, y, top-.60), .1)
        if near(): tint(.8, RED); box(PAINT, (x1+.16, y, top-.48), (.16, .05, .03))
        tint(.6); far() or bar(RUST, (x1-.02, y-.18, top-.10), (BRANCH, y-.18, MAIN_Z-.13), .06)
def collar(p, d, r=PIPE):
    if far(): return
    with spot(p, d): tint(.72, BLUE); rev(PAINT, [(-.05, r), (-.05, r*1.45), (.05, r*1.45), (.05, r)], 16)
    near() and flange_bolts(p, d, r)
def flange_bolts(p, d, r):
    with spot(p, d): tint(.5); bolts(.055, r*1.25, 6, .035)
def main():
    y, z = MAIN_Y, MAIN_Z; up, down = 4.70, -6.64; hue = lambda v=.95: tint(v, BLUE); hue(); r = PIPE
    path = [(7., y, .65), (up, y, .65), (up, y, z), (down, y, z), (down, y, .65), (-7., y, .65)]
    tube(PAINT, path, r, 14, .30) if not far() else [bar(PAINT, a, b, r*1.9) for a, b in zip(path, path[1:])]
    for p, d in (((6.95, y, .65), (1, 0, 0)), ((-6.95, y, .65), (-1, 0, 0))): # Flanges exactly at the edges, where another module or a pipe joins.
        with spot(p, d): tint(.72, BLUE); rev(PAINT, [(-.05, r), (-.05, r*1.55), (.05, r*1.55), (.05, r*.84)], 18); tint(.12); rev(BLACK, [(.05, r*.84), (-.1, r*.84), (-.1, 0)], 18)
    [collar(p, d) for p, d in (((up, y, 1.35), (0, 0, 1)), ((up, y, 2.9), (0, 0, 1)), ((3.7, y, z), (1, 0, 0)), ((-.2, y, z), (1, 0, 0)), ((-2.7, y, z), (1, 0, 0)), ((-6.1, y, z), (1, 0, 0)), ((down, y, 2.9), (0, 0, 1)), ((down, y, 1.35), (0, 0, 1)))]
    for k, x in ((1, 6.62), (-1, down)): # A second, lower flange for a Water Pipe.
        tint(.85, BLUE); tube(PAINT, [(x, y, .62), (x, y, .35), (k*7., y, .35)], .075, 10, .06)
        with spot((k*6.96, y, .35), (k, 0, 0)): tint(.72, BLUE); rev(PAINT, [(-.04, .07), (-.04, .125), (.04, .125), (.04, 0)], 14)
    # The valve.
    tint(.85, RED); box(PAINT, (5.75, y, .68), (.42, .46, .52)); tint(.7, RED); [box(PAINT, (5.75+k*.27, y, .65), (.07, .54, .54)) for k in (-1, 1)]; tint(.6); tube(IRON, [(5.75, y, .9), (5.75, y, 1.45)], .04, 8)
    with spot((5.75, y, 1.42)): tint(.9, RED); handwheel(.33, 5, PAINT, .03)
    tint(.6); box(CON, (5.75, y, T+.13), (.5, .5, .26))
    # Posts; the pipe lies on their cross pieces.
    for x, h in ((up-.52, z), (LEG_W, z), (-5.6, z)):
        yy = y+.33 if x < -3 else y+.0; low = RIM+.02 if x < -3 else T
        if x < -3: tint(.92, YELLOW); [ibeam(PAINT, (BX+k*(BW+.12), y+.42, RIM), (BX+k*(BW+.12), y+.42, z-.05), .16, .16) for k in (-1,)]; bar(PAINT, (BX-BW-.12, y+.46, z-.10), (BX-BW-.12, y-.10, z-.10+-.12), .12); continue
        tint(.94, YELLOW); ibeam(PAINT, (x, y+.36, T), (x, y+.36, z+.12), .20, .20, .03); tint(.9, YELLOW); bar(PAINT, (x, y+.40, z-r-.07), (x, y-.24, z-r-.07), .14, .12); tint(.6); box(RUST, (x, y+.36, T+.03), (.24 if x < 0 else .40, .40, .06)); near() and (tint(.5), tube(ZINC, [(x, y-.20, z-.12), (x, y-.19, z+.10), (x, y, z+.20), (x, y+.19, z+.10), (x, y+.20, z-.12)], .022, 6))
    for x in (BX-1.05, BX, BX+1.05): # Three spouts.
        hue(.9); tube(PAINT, [(x, y, z), (x, y, 1.86)], .085, 10) if not far() else bar(PAINT, (x, y, z), (x, y, 1.86), .16); tint(.7); near() and (box(IRON, (x, y, 2.9), (.24, .24, .14)), bar(RUST, (x, y, 2.93), (x+.30, y, 3.03), .04, .03)); tint(.6)
        with spot((x, y, 1.80)): rev(RUST, [(0, .10), (.10, .10), (.10, .085)], 10)
    # The branch along the arches.
    end = ARCHES[0][0]+.36; p = [(BRANCH, y, z), (BRANCH, end-.1, z)]; hue(.9); tube(PAINT, p, .11, 12) if not far() else bar(PAINT, *p, .2); [collar((BRANCH, q, z), (0, 1, 0), .11) for q in (3.55, .4, -2.2, end-.08)]
def hood():
    """The roof of a grain bin over the plunge, with a stack of drums. Steam leaves by it."""
    x0, x1, y0, y1 = -6.54, LEG_W, 5.55, 9.98; z0, z1 = 3.35, 4.25; cx, cy = (x0+x1)/2, (y0+y1)/2; a, b = (x1-x0)/2+.12, (y1-y0)/2+.10
    b = min(b, 10.95-cy)
    for x in (x0, x1):
        for y in (y0, y1): tint(rnd.uniform(.88, 1.), YELLOW); ibeam(PAINT, (x, y, T), (x, y, z1), .22, .20, .03); tint(.6); box(RUST, (x, y, T+.03), (.23, .34, .06))
    for y in (y0, y1): tint(.6); bar(RUST, (x0, y, z1-.08), (x1, y, z1-.08), .10)
    for x in (x0, x1): tint(.6); bar(RUST, (x, y0, z1-.08), (x, y1, z1-.08), .10)
    cladding((cx-a, cy-b, z0), (0, 0, z1-z0), (2*a, 0, 0), .72, .85, .9, 3); cladding((cx+a, cy+b, z0), (0, 0, z1-z0), (-2*a, 0, 0), .72, .7, .9, 4); cladding((cx-a, cy+b, z0), (0, 0, z1-z0), (0, -2*b, 0), .72, .75, .9, 5); cladding((cx+a, cy-b, z0), (0, 0, z1-z0), (0, 2*b, 0), .72, .8, .9, 6)
    a += .06; b += .06; top, r = 5.75, .50; low = [V((cx+u*a, cy+v*b, z1-.02)) for u, v in SQUARE]; hi = [V((cx+u*r, cy+v*r, top)) for u, v in SQUARE]
    for i in range(4): # Galvanised, folded along each corner, two sheets to a side.
        j = (i+1) % 4; n = 3 if not far() else 1
        for k in range(n):
            v = .22+.09*rnd.random(); p = [low[i].lerp(low[j], k/n), low[i].lerp(low[j], (k+1)/n), hi[i].lerp(hi[j], (k+1)/n), hi[i].lerp(hi[j], k/n)]; cols = [[v*.86]*3, [v*.86]*3, [v]*3, [v]*3]; m = (cx, cy)
            uv = [(p[0].x*.1+p[0].y*.1, 0), (p[1].x*.1+p[1].y*.1, 0), (p[2].x*.1+p[2].y*.1, .5), (p[3].x*.1+p[3].y*.1, .5)]; f = (0, 1, 2, 3); q = (p[1]-p[0]).cross(p[2]-p[0]); f = f if q.z > 0 else f[::-1]; faces(GALV, p, [f], False, cols, uv); faces(RUST, [e-UP*.02 for e in p], [f[::-1]], False, [[.3]*3]*4, uv)
        tint(.30); bar(GALV, low[i]+UP*.015, hi[i]+UP*.015, .09, .05); tint(.24); bar(GALV, low[i], low[j], .06, .08); far() or [(tint(.20), bar(GALV, low[i].lerp(low[j], k/3)+UP*.02, hi[i].lerp(hi[j], k/3)+UP*.02, .035, .035)) for k in (1, 2)]
    with spot((cx, cy, 0)):
        for i in range(4): shell([(top-.12+.80*i, .52), (top-.12+.80*(i+1), .52)], '7d4a37', 22, .95, RUST, .5)
        tint(.6); [hoop(top-.06+.80*i, .52, .09, .05, RUST, 22) for i in range(5)]; tint(.2); rev(BLACK, [(top+3.07, .50), (top+2.4, .48), (top+2.4, 0)], 18)


# ------------------------------------------------------------------ pump, drive, edges
PIVOT = V((5.35, -.30, 1.98)); WHEEL = V((5.42, SHAFT_Y, 1.31))
def sump():
    x0, x1, y0, y1, h = 4.32, 6.40, -2.75, .42, .80; tint(.80, '69757a')
    for k, x in ((-1, x0), (1, x1)): box(PAINT, (x, (y0+y1)/2, T+h/2), (.06, y1-y0, h)); [box(PAINT, (x+k*.04, y0+.1+(y1-y0-.2)*i/4, T+h/2), (.06, .08, h)) for i in range(5)]
    for k, y in ((-1, y0), (1, y1), (0, -1.25)): box(PAINT, ((x0+x1)/2, y, T+h/2), (x1-x0, .06, h)); k and [box(PAINT, (x0+.1+(x1-x0-.2)*i/3, y+k*.04, T+h/2), (.08, .06, h)) for i in range(4)]
    tint(.7, '69757a'); [box(PAINT, ((x0+x1)/2, y, T+h), (x1-x0+.14, .12, .06)) for y in (y0, y1)]; [box(PAINT, (x, (y0+y1)/2, T+h), (.12, y1-y0+.14, .06)) for x in (x0, x1)]
    tint(.72); box(ZINC, ((x0+x1)/2, -.41, T+h+.02), (x1-x0-.1, 1.62, .05)); tint(.35, '3d5452'); box(PAINT, ((x0+x1)/2, -2., T+h-.22), (x1-x0-.1, 1.44, .03)); tint(.6); box(ZINC, (x0-.12, -.55, T+.14), (.30, .34, .16))
    for y in (-.75, .15): # Two cylinders from old farm pumps.
        with spot((PIVOT.x, y, T+h+.04)): shell([(0, .20), (.62, .20)], RED, 18, .95, stain=.45); tint(.8, RED); rev(PAINT, [(.62, .24), (.70, .24), (.70, .05)], 18); hoop(.05, .20, .08, .05, RUST, 18); tint(.6); bolts(.70, .20, 6, .03)
    tint(.6); [bar(RUST, (PIVOT.x+k*.16, PIVOT.y, T+h+.04), (PIVOT.x+k*.11, PIVOT.y, PIVOT.z+.12), .08) for k in (-1, 1)]
    with spot(PIVOT, 'X'): tint(.7); rev(IRON, [(-.2, 0), (-.2, .05), (.2, .05), (.2, 0)], 12)
    # From the cylinders up to the branch.
    p = [(5.15, -.75, 1.22), (4.66, -.75, 1.22), (4.66, -.30, 1.22), (4.66, -.30, 2.9), (BRANCH, -.30, 2.9), (BRANCH, -.30, MAIN_Z)]; tint(.8, BLUE); tube(PAINT, p, .07, 10, .12) if not far() else [bar(PAINT, a, b, .13) for a, b in zip(p[2:], p[3:])]; far() or tube(PAINT, [(5.15, .15, 1.22), (4.66, .15, 1.22), (4.66, -.30, 1.22)], .07, 10, .12); tint(.8, RED); near() and box(PAINT, (4.66, -.30, 2.1), (.20, .20, .26))
def beam():
    """The pump's beam rocks on its pivot; one worker at the north end."""
    r = random.Random(2); tint(.78); bar(WOOD, (0, -.85, 0), (0, 2.60, .0), .11, .16); tint(.6); [bar(RUST, (0, y-.05, 0), (0, y+.05, 0), .135, .19) for y in (-.45, 0, .45)]; tint(.75); tube(WOOD, [(-.32, 2.52, 0), (.32, 2.52, 0)], .032, 8)
def rod(): tint(.75); bar(ZINC, (0, 0, 0), (0, 0, -.62), .05)
def drive():
    y = SHAFT_Y; x = 4.34; hue = '5a6058'; tint(.8, hue); box(PAINT, (x, y, .84), (.92, 1.00, 1.20)); box(PAINT, (x, y-.10, 1.52), (.64, .56, .18)); box(PAINT, (x-.02, y-.72, .52), (.62, .46, .60)); tint(.7, hue); [box(PAINT, (x+k*.48, y, .84), (.05, 1.08, 1.28)) for k in (-1, 1)]; near() and [box(PAINT, (x, y+k*.52, z), (.8, .06, .05)) for k in (-1, 1) for z in (.95, 1.12, 1.29)]; tint(.6); far() or tube(RUST, [(x-.02, y-.72, .82), (x-.02, y-.72, 1.02)], .09, 10)
    tint(.55); box(RUST, (x+.35, y-.14, T+.05), (2.0, 1.66, .10)); near() and [box(IRON, (x+a*.40, y+b*.52, T+.12), (.07, .07, .05)) for a, b in SQUARE]
    tint(.72); tube(ZINC, [(x-.5, y, .46), (BX+1.94, y, .46)], .05, 10) if not far() else bar(ZINC, (x-.5, y, .46), (BX+1.94, y, .46), .1); tube(ZINC, [(x+.5, y, WHEEL.z), (WHEEL.x+.62, y, WHEEL.z)], .05, 10)
    for q in (3.55, .45, -2.24): tint(.6); box(RUST, (q, y, .34), (.14, .26, .38)); near() and (tint(.7), box(IRON, (q, y, .46), (.18, .20, .18)))
    for q in (WEST, EAST): # Sprockets on the shaft and their chains up to the rollers.
        with spot((q+1.0, y, .46), 'X'): tint(.6); far() or sprocket(.10, .05)
        far() or chain((q+1.0, y, .46), (q+1.0, y, way(L1+L2+SHAFT_Y-BEND)[0].z-.09 if q == WEST else IN_Z-.09), .10, .07, (1, 0, 0))
    tint(.7); [bar(RUST, (WHEEL.x+.5, y+k*.34, T+.1), (WHEEL.x+.5, y, WHEEL.z), .08) for k in (-1, 1)]
def tractor():
    with spot((0, 0, 0), 'X'): wheel(1.02, .42, '6e4a38', True)
    tint(.7); bar(IRON, (.62, 0, 0), (.62, 0, .42), .06, .05); tube(WOOD, [(.62, 0, .42), (.92, 0, .42)], .032, 8)
def ingot(): # One ingot as the casting wheel makes them, across the way it travels: long side along X here, its foot at z = 0.
    tint(1.); g.hexa(PAINT, [(a*l/2, b*w/2, z) for z, l, w in ((0, .73, .285), (.145, .69, .235)) for a, b in SQUARE])
def cold(x, y, z, turn=0., v=1.):
    tint(.62*v*rnd.uniform(.8, 1.2), '4b525b')
    with placed(at(x, y, z) @ spin(turn)): g.hexa(COAT, [(a*l/2, b*w/2, h) for h, l, w in ((0, .73, .285), (.145, .69, .235)) for a, b in SQUARE])
spin = lambda t: Matrix.Rotation(t, 4, 'Z')
def edges():
    # A pallet of cold ingots and the steel bin.
    x, y = 2.95, -10.33; tint(.7); [box(WOOD, (x, y+k*.42, T+.05), (1.6, .12, .10)) for k in (-1, 0, 1)]; planks(x-.80, x+.80, y-.52, y+.52, T+.12, 'x', .2, .03)
    if far(): tint(.5, '4b525b'); box(COAT, (x, y, T+.48), (1.50, .95, .66))
    else: [cold(x+(i-.5)*.76, y+(j-1)*.31, T+.14+.155*k, rnd.uniform(-.03, .03)) for k in range(4) for i in range(2) for j in range(3)]
    x, y, w, l, h = 4.62, -10.32, 1.45, .98, .92; tint(.85, BLUE)
    for k in (-1, 1): box(PAINT, (x+k*w/2, y, T+.06+h/2), (.06, l, h)); box(PAINT, (x, y+k*l/2, T+.06+h/2), (w, .06, h)); [box(PAINT, (x+j*.42, y+k*(l/2+.04), T+.06+h/2), (.07, .06, h)) for j in (-1, 0, 1)]
    tint(.7, BLUE); [(box(PAINT, (x+k*w/2, y, T+.06+h), (.12, l+.1, .06)), box(PAINT, (x, y+k*l/2, T+.06+h), (w+.1, .12, .06))) for k in (-1, 1)]; tint(.3); box(BLACK, (x, y, T+.45), (w-.06, l-.06, .66))
    far() or [cold(x+rnd.uniform(-.30, .30), y+rnd.uniform(-.22, .22), T+.79+.05*i, rnd.uniform(-1.4, 1.4), 1.1) for i in range(4)]
    # The workshop roof on the east side, over a bench.
    shed(4.48, 6.62, -9.55, -7.98, 2.35, 3.0, 11, .4, 1, 1); planks(4.62, 6.50, -8.72, -8.06, 1.02, 'x', .2, .06); [(tint(.65), box(WOOD, (a, b, .58), (.09, .09, .86))) for a in (4.70, 6.42) for b in (-8.64, -8.14)]
    if not far(): tint(.5); box(IRON, (5.66, -8.3, 1.13), (.24, .18, .18)); tint(.6); box(RUST, (6.2, -8.3, 1.11), (.42, .28, .12)); tint(.45); [bar(IRON, (5.40+.18*i, -7.93, 1.2), (5.40+.18*i, -7.93, 1.75+.1*(i % 3)), .03) for i in range(7)]; tint(.65); bar(WOOD, (5.32, -7.90, 1.72), (6.6, -7.90, 1.72), .05, .09)
    # The big lean-to: timber, crates of spare rollers, long tongs.
    shed(3.95, 6.60, 6.30, 9.95, 2.75, 3.55, 5, .45, 1, 1); r = random.Random(6)
    for i in range(10 if not far() else 3): tint(r.uniform(.5, .8)); box(WOOD, (5.95+.27*(i % 4)-.35, 8.2, T+.14+.27*(i//4)), (.24, 2.9, .24))
    tint(.62); box(WOOD, (4.75, 9.2, T+.42), (1.1, .9, .76)); [(tint(r.uniform(.5, .8)), tube(ZINC, [(4.32+.17*(i % 5), 7.0, T+.10+.17*(i//5)), (4.32+.17*(i % 5), 8.5, T+.10+.17*(i//5))], .08, 8)) for i in range(10 if near() else 0)]; tint(.6); far() or [bar(IRON, (4.2+.24*i, 9.92, T), (4.2+.24*i, 10.02, 2.1+.15*(i % 2)), .035) for i in range(8)]
    [barrel(*q) for q in ((6.60, -10.55, BLUE, T), (5.92, -10.60, '7a5040', T), (6.62, -9.90, GREEN, T), (.32, 10.55, GREEN, T), (-.34, 10.48, BLUE, T), (6.55, 2.95, '7a5040', T))]


def fixed():
    blot = lambda x, y: .35+1.1*abs(math.sin(x*2.7+1.3*math.sin(y*1.9))*math.sin(y*3.1+1.7*math.sin(x*1.3)))
    wet = lambda x, y: max(0, 1-abs(x-MID)/3.4)*(-10.6 < y < 3.8); out = lambda x, y: max(0, 1-abs(x-BX)/2.6)*(y < -5.6)
    slab(T, lambda x, y: blot(x, y)*max(.62*wet(x, y), .66*out(x, y), .7*near_to((5.3, -1.), 2.4)(x, y), .55*near_to((5., SHAFT_Y), 1.8)(x, y), .5*near_to((-6.6, 4.), 1.6)(x, y), .16+.16*math.sin(x*1.3+y*.9)*math.sin(y*.7-x*.4)))
    ribbon(); transfer(); bath(); GRAIN[0] = 1.25; climb(); arches(); main(); hood(); sump(); drive(); GRAIN[0] = 1.; edges()


# ------------------------------------------------------------------ water, each a mesh of its own; UV.y runs down the fall
def cone(p, r0, r1, z1, k=9):
    x, y, z = p; tint(1.); faces(PAINT, [(x+r*math.cos(math.tau*i/k), y+r*math.sin(math.tau*i/k), h) for h, r in ((z, r0), (z1, r1)) for i in range(k+1)], [(k+1+i, k+2+i, i+1, i) for i in range(k)], True, None, [(i/k, t) for t in (0, 1) for i in range(k+1)])
def spray():
    for y, _ in ARCHES:
        for x in NOZZLES: base = IN_Z+.16 if x > MID else way(L1+L2+y-BEND)[0].z+.16; far() or cone((x, y, 2.61), .03, .27, base, 9 if near() else 6)
def spouts():
    for x in (BX-1.05, BX, BX+1.05): far() or cone((x, MAIN_Y, 1.80), .075, .10, WATER-.02, 8)
def steam():
    """Three upright sheets across one another over the stack; the shader draws the steam on them."""
    if far(): return
    tint(1.); x, y, h = STACK
    for i in range(3):
        a = math.pi*i/3; d = V((math.cos(a), math.sin(a), 0)); faces(PAINT, [V((x, y, h+z))+d*k*w for z, w in ((0, .5), (3.6, 1.7)) for k in (-1, 1)], [(0, 1, 3, 2)], True, None, [(0, 0), (1, 0), (0, 1), (1, 1)])
def pool(): tint(1.); faces(PAINT, [(BX+a*(BW-.01), (BY0+BY1)/2+b*(BY1-BY0)/2, WATER) for a, b in SQUARE], [(0, 1, 2, 3)])


ID = Matrix.Identity(4)
PARTS = [('Steel', None, ID, fixed), ('Pusher', None, at(.24, END_Y, END_Z), pusher), ('PumpBeam', None, Matrix.Translation(PIVOT), beam), ('PumpRodSouth', None, at(PIVOT.x, -.75, PIVOT.z), rod), ('PumpRodNorth', None, at(PIVOT.x, .15, PIVOT.z), rod),
    ('DriveWheel', None, Matrix.Translation(WHEEL), tractor), ('Ingot', None, ID, ingot), ('Spray', None, ID, spray), ('Spouts', None, ID, spouts), ('Pool', None, ID, pool), ('Steam', None, ID, steam)]
MARKS = {'Port_casting': (EAST, 11, IN_Z), 'Port_steel': (-4, -11, IN_Z), 'Port_coolant_in': (7, MAIN_Y, .65), 'Port_coolant_on': (-7, MAIN_Y, .65)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:]); pictures = g.ROOT/'assets/materials/salvage'
    materials(pictures); [drum.material(n, (1., 1., 1.)) for n in (COAT, GALV, BOARDS)]; export(PARTS, MARKS, (Path(q.output)/'cooling_ubend.glb').resolve(), pictures, (7., 11.), 12.6)
