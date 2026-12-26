"""Furnace G3 (one great electric arc shell, Tech Level 4) and Furnace G4 (two shells around one mast, Tech Level 5), on 20 x 24 m.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/arc_furnace_builder.py -- --grade 3 --output assets/buildings/furnace

After the mockups furnace_g3_single_shell-v1.png and furnace_g4_twin_shell-v2.png in .asset-image/concepts/steelworks-g1 (owner, 26 December 2026).

Grade 3. A closed belt carries scrap from the bin at the west edge up into the shell. Current from the transformer house behind runs over
three copper-alloy arms into three graphite electrodes, which strike arcs to the metal. Smoke leaves by the elbow in the roof, drops its
dust in the round chamber at the back left and goes out at the north edge (3.2 m). Air from a Ventilation enters at the north edge (1.05 m) and
feeds two lances in the wall. Water from the three pumps keeps the wall panels cool. The shell rests on orange
rockers and rollers, so that it can lean to pour: the metal falls from the spout into a lined trough, which ends at the east edge (0.8 m).

Grade 4. While one shell melts, the other is loaded and warmed. A flat belt carries scrap from a pit at the north edge to
a vertical lift, whose electric winder hoists it to the head of the tower behind each shell (upright and powered: owner, 26 December
2026). It rests in the tower, where that shell's hot smoke rises through it; then it slides down the chute. The
smoke leaves near the tower's top and goes out at the north edge. One mast carries three electrodes for each
shell (owner: the twin has everything twice), and the current switches from one set to the other.
Both spouts pour into one covered trough. Blender's axes: X east, Y north, Z up. Lengths count from the plot's south-west corner.
"""
import argparse, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advanced_kit import *

T = .15; HALF = (10., 12.); PLOT_AT = Matrix.Translation(V((-10., -12., 0))); FLOW = 3.   # the trough's line, from the south edge
def at(x, y, z=0.): return Matrix.Translation(V((x-10, y-12, z)))
def here(x, y, z=0.): return placed(Matrix.Translation(V((x, y, z))))
def slab_new(dirt, seed):
    """Fresh concrete cast in 4 m bays, cleaner than the salvage yards'."""
    slab(T, dirt, seed)
def block(x, y, w, d, z1, z0=T, v=.86): tint(v); box(CON, (x, y, (z0+z1)/2), (w, d, z1-z0)); tint(v*.55); near() and [box(CON, (x+s*(w/2+.002), y, (z0+z1)/2), (.01, d*.98, .03)) for s in (-1, 1)]
def cradle(x, y0, y1, z0, z1, hue, m=COAT, w=.8):
    """A curved rocker on rollers: the shell rolls forward on it to pour."""
    y = (y0+y1)/2; L = y1-y0; tint(.95, hue); k = 8 if near() else 4 if not far() else 1; low = lambda t: z0+.34*(2*t-1)**2
    for i in range(k): a, b = i/k, (i+1)/k; g.hexa(m, [V((x+u*w/2, y0+L*(b if q else a), z)) for z_ in (0, 1) for u, q in ((-1, 0), (1, 0), (1, 1), (-1, 1)) for z in ((low(b if q else a) if z_ == 0 else z1),)])
    if far(): return
    for i in range(5): p = y0+L*(.12+.19*i); tint(.70, hue); [box(m, (x+s*(w/2+.02), p, (z0+z1)/2+.12), (.05, .10, z1-z0-.42)) for s in (-1, 1)]
    for q in (-.31, .31): # Two rollers under each rocker, touching it, in bearings on the block.
        with spot((x, y+L*q, z0-.11), 'X'): tint(.62, STEEL); rev(ALLOY, [(-w/2-.02, 0), (-w/2-.02, .24), (w/2+.02, .24), (w/2+.02, 0)], 20)
        tint(.75, hue); [box(m, (x+k*(w/2+.12), y+L*q, z0-.13), (.16, .52, .40)) for k in (-1, 1)]; tint(.5); near() and [bar(IRON, (x+k*(w/2+.19), y+L*q, z0-.11), (x+k*(w/2+.23), y+L*q, z0-.11), .12) for k in (-1, 1)]
def spout(y, R, hue=DARK):
    """A square, lined tapping spout on the front of a shell standing at the origin; `y` is where the wall ends."""
    tint(.92, hue); box(COAT, (0, -R-.10, 3.18), (1.30, 1.10, .12)); [box(COAT, (s*.62, -R-.10, 3.55), (.10, 1.10, .80)) for s in (-1, 1)]; tint(.9, 'c8b8a4'); box(CERAMIC, (0, -R-.10, 3.29), (1.14, 1.08, .12)); [box(CERAMIC, (s*.50, -R-.10, 3.60), (.14, 1.06, .62)) for s in (-1, 1)]; tint(.8, STEEL); far() or [box(ALLOY, (s*.70, -R+.18, 3.55), (.10, .20, 1.05)) for s in (-1, 1)]; far() or box(ALLOY, (0, -R+.18, 4.05), (1.5, .20, .12))
def stream(x, y0, y1, z0, z1, r=.15):
    """The falling metal: it leaves the spout flat and drops in a curve."""
    k = 7 if near() else 4 if not far() else 2; line = [V((x, y0+(y1-y0)*(i/k)**.62, z0+(z1-z0)*(i/k)**1.7)) for i in range(k+1)]; tint(1.)
    for i, (a, b) in enumerate(zip(line, line[1:])): w = r*2*(1.35-.5*i/k); bar(MELT, a, b+(b-a)*.04, w, w*(.55+.4*i/k))
def pool(x0, x1, y, z, w, m=MELT, crust=()):
    tint(1.); box(m, ((x0+x1)/2, y, z-.04), (x1-x0, w, .08))
    r = random.Random(4)
    for _ in range(int((x1-x0)*1.6) if near() else 0): p, q = r.uniform(x0+.3, x1-.3), y+r.uniform(-w*.36, w*.36); L = r.uniform(.10, .34); t = r.uniform(-.4, .4); tint(1.); box(EMBER, (p, q, z+.004), (L, r.uniform(.05, .12), .012), t)
def glazed(x0, x1, y0, y1, lo, hi):
    """Four clear panes with the crew's desks, screens and seats behind them; from afar one dark block will do."""
    cx, cy, w, d = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0
    if far(): tint(1.); box(GLASS, (cx, cy, (lo+hi)/2), (w-.10, d-.10, hi-lo)); return
    tint(.50, SLATE); box(COAT, (cx, cy, lo-.02), (w-.12, d-.12, .04)); tint(.70, SLATE); box(COAT, (cx, cy, hi+.01), (w-.12, d-.12, .03))
    tint(.95, DARK); box(COAT, (cx, y0+.52, lo+.03), (w-.5, .62, .08)); k = max(2, int((w-.6)/.85))
    for i in range(k): x = x0+.3+(w-.6)*(i+.5)/k; tint(.8, DARK); box(COAT, (x, y0+.36, lo+.34), (.62, .04, .40)); box(COAT, (x, y0+.36, lo+.10), (.05, .04, .14)); lit(TEAL, lambda m: box(m, (x, y0+.386, lo+.34), (.54, .012, .32)))
    for i in range(max(1, k//2)): x = x0+.3+(w-.6)*(i+.5)/max(1, k//2); tint(.95, ORANGE); box(COAT, (x, y0+1.28, lo+.16), (.46, .10, .62)); tint(.6, DARK); box(COAT, (x, y0+1.06, lo+.0), (.44, .40, .08))
    if d > 2.6: tint(.9, WHITE); [box(COAT, (x0+.45+.62*i, y1-.42, lo+.28), (.58, .5, .62)) for i in range(max(1, int((w-1.2)/.62)))]   # switch cabinets along the back, below the windows
    tint(1.); [box(PANE, (cx, y, (lo+hi)/2), (w-.12, .012, hi-lo)) for y in (y0+.05, y1-.05)]; [box(PANE, (x, cy, (lo+hi)/2), (.012, d-.12, hi-lo)) for x in (x0+.05, x1-.05)]
def cabin(x0, x1, y0, y1, h, wall_hue, roof_hue, roof=COAT, sill=1.25):
    """The control room: panel walls under a band of windows, desks and screens inside."""
    cx, cy, w, d = (x0+x1)/2, (y0+y1)/2, x1-x0, y1-y0; tint(.78); box(CON, (cx, cy, T+.06), (w+.24, d+.24, .12)); lo, hi = sill, h-.42; panel_box((cx, cy, (T+.12+lo)/2), (w, d, lo-T-.12), CERAMIC, wall_hue, 1., 4); panel_box((cx, cy, (hi+h)/2), (w, d, h-hi), CERAMIC, wall_hue, 1., 4)
    glazed(x0, x1, y0, y1, lo, hi); tint(.95, DARK); k = max(2, round(w/1.25)); [bar(COAT, (x0+w*i/k, y+s*.0, lo), (x0+w*i/k, y, hi), .08) for i in range(k+1) for y, s in ((y0+.03, -1), (y1-.03, 1))]; q = max(2, round(d/1.25)); [bar(COAT, (x, y0+d*i/q, lo), (x, y0+d*i/q, hi), .08) for i in range(1, q) for x in (x0+.03, x1-.03)]
    tint(.95, roof_hue); box(roof, (cx, cy, h+.10), (w+.36, d+.36, .20))
    if not far(): tint(.80, roof_hue); [bar(roof, (x0-.1+(w+.2)*i/9, y0-.12, h+.21), (x0-.1+(w+.2)*i/9, y1+.12, h+.21), .05, .05) for i in range(10)] if roof != CERAMIC else None; tint(.9, STEEL); box(ALLOY, (cx+w*.22, cy+d*.15, h+.42), (1.0, .8, .45)); tint(.3); box(BLACK, (cx+w*.22, cy+d*.15, h+.655), (.7, .5, .02)); tint(.95, wall_hue); box(COAT, (x1+.03, cy+d*.24, 1.18), (.06, .92, 2.05)); tint(.5); box(ALLOY, (x1+.08, cy+d*.24-.33, 1.15), (.05, .04, .26))
def cabinets(x, y, k, hue=WHITE, face='-Y'):
    for i in range(k):
        c = x+1.02*i; tint(rnd.uniform(.94, 1.), hue); box(COAT, (c, y, 1.38), (.96, .95, 2.2)); tint(.7); box(CON, (c, y, T+.07), (1.02, 1.05, .14))
        if far(): continue
        s = -1 if face == '-Y' else 1; tint(.55, hue); box(COAT, (c, y+s*.48, 1.38), (.015, .01, 2.1)); tint(.35); near() and [box(COAT, (c+q, y+s*.482, .55+.07*j), (.30, .012, .03)) for q in (-.23, .23) for j in range(4)]; tint(1., SAFETY); box(COAT, (c-.23, y+s*.482, 1.9), (.13, .012, .13)); tint(.5); near() and [box(ALLOY, (c+q, y+s*.50, 1.45), (.03, .03, .22)) for q in (-.06, .06)]
def signal(x, y, h=3.0):
    tint(1., SAFETY); bar(COAT, (x, y, T), (x, y, h), .09); tint(.6); box(IRON, (x, y, T+.03), (.3, .3, .06))
    for i, hue in enumerate(('3c8a4a', 'd89a28', 'b0392c')):
        with here(x, y, h+.02+.27*i): tint(1., hue); rev(COAT, [(0, .13), (.24, .13), (.26, 0)], 14)
def inlet(r, length):
    """The open end of an air pipe, drawn along the axis, with a clean alloy flange at `length`."""
    tint(.95, BLUEP); rev(COAT, [(0, r), (length, r)], 18); tint(.90, BRONZE); rev(ALLOY, [(length-.08, r), (length-.08, r+.14), (length, r+.14), (length, r*.92)], 22); near() and bolts(length-.09, r+.08, 8, .04); tint(.14); rev(BLACK, [(length, r*.92), (length-.4, r*.92), (length-.4, 0)], 18)
def pump(x, y, hue=BLUEP):
    """A motor pump on its block; its delivery goes up at the west end."""
    block(x, y, 1.25, .62, .42); tint(.95, hue)
    with spot((x, y, .82), 'X'): shell([(-.18, .23), (.50, .23)], hue, 20, .95, COAT, .1); tint(.7, hue); rev(COAT, [(.50, .23), (.58, .17), (.58, 0)], 20); rev(COAT, [(-.46, 0), (-.46, .30), (-.20, .30), (-.20, 0)], 22); near() and [bar(COAT, (.23*math.cos(t), .23*math.sin(t), -.10), (.23*math.cos(t), .23*math.sin(t), .44), .02, .05) for t in (math.tau*i/12 for i in range(12))]
    tint(.75, hue); box(COAT, (x+.16, y, .52), (.5, .36, .20))


# ================================================================== grade 3
class G3:
    CX, CY, R = 12.4, 9.0, 5.2; MX, MY = 12.4, 16.0; ARMS = ((-.98, -.50, 13.3), (0., 1.0, 14.3), (.98, -.50, 13.3)); TOP, LIFT = 11.12, 1.2
    AIR_X, OUT_X, OUT_Z = 7., 3., 3.2; CHAMBER = V((3., 18.5, 0)); FANS = ((10.4, 21.6), (12.4, 21.6), (14.4, 21.6))
    BELT_A, BELT_B, LEAN = V((1.42, 9., 1.62)), V((7.35, 9., 5.95)), math.atan2(5.95-1.62, 7.35-1.42)

    def shell_(s):
        R = s.R
        with here(s.CX, s.CY):
            tint(.80, DARK); rev(ALLOY, [(2.05, 0), (2.05, 2.3), (2.45, 3.7), (3.05, R-.45), (3.45, R-.12)], 56, [lin(DARK, v) for v in (.5, .55, .7, .85, .9)]); shell([(3.45, R-.12), (4.55, R-.10)], DARK, 56, 1.0, ALLOY, .25); ring(3.48, R-.10, .16, .09, ALLOY, STEEL)
            wall(R-.06, 4.70, 8.50, 24, 2, CARBON, SLATE, ALLOY, STEEL, 1.0, .10, .15, .14); ring(4.64, R-.04, .30, .17); ring(8.58, R-.04, .30, .20); ring(6.60, R+.02, .10, .10, ALLOY, STEEL)
            tint(.9, DARK); rev(ALLOY, [(8.72, R+.14), (8.72, R+.30), (8.80, R+.30), (8.80, R-.5)], 56); arc_rail(R+.22, 8.80, -2.55, 1.15); arc_rail(R+.22, 8.80, 2.75, 3.45)   # a walk round the rim, open where the smoke elbow and the arms are
            dome(R+.02, 1.95, 8.80, 2.05, 16, CERAMIC, WHITE, ALLOY, STEEL, 1., .14, .15); ring(8.86, R+.0, .12, .06, ALLOY, STEEL)
            tint(.66, SLATE); rev(CARBON, [(10.80, 2.05), (11.06, 2.02), (s.TOP, 1.86), (s.TOP, 0)], 40); tint(.8, BRONZE); hoop(10.86, 2.03, .14, .05, ALLOY, 40); bolts(s.TOP+.02, 1.72, 20, .09)
            for x, y, _ in s.ARMS:
                with here(x, y): tint(.95, 'c8b8a4'); rev(CERAMIC, [(s.TOP-.02, .66), (s.TOP+.10, .64), (s.TOP+.10, .44)], 24); tint(.10); rev(BLACK, [(s.TOP+.015, .44), (s.TOP+.015, 0)], 20)
            spout(0, R); tint(.86, DARK); far() or [box(COAT, (.8+1.0*i, R+.05, 3.75), (.7, .35, .5)) for i in (-1, 0)]
            for i in range(16 if near() else 0): t = math.tau*(i+.5)/16; tint(.6); box(IRON, ((R+.10)*math.cos(t), (R+.10)*math.sin(t), 4.64), (.10, .10, .22), t)
        for q in (-1, 1):
            x = s.CX+q*3.75
            for y in (6.0, 12.0): block(x, y, 1.6, 2.0, 1.72)
            tint(.8, STEEL); [box(ALLOY, (x, y, 1.76), (1.2, 1.5, .08)) for y in (6.0, 12.0)]; cradle(x, 5.3, 12.7, 1.98, 2.95, ORANGE)
        # The tilting rams behind the shell.
        for q in (-1, 1): x = s.CX+q*1.6; far() or (tint(.9, STEEL), bar(ALLOY, (x, 13.6, .5), (x, 12.6, 2.7), .20), tint(.95, ORANGE), bar(COAT, (x, 13.75, .2), (x, 13.15, 1.5), .36), block(x, 13.8, .8, .7, .38))
    def supply(s):
        """The scrap bin and the closed belt that climbs out of it into the shell."""
        x0, x1, y0, y1 = .10, 2.75, 7.0, 11.0; tint(.94, DARK); [box(COAT, c, z) for c, z in (((x0+.05, 9, .85), (.10, 4., 1.40)), ((x1-.05, 9, .60), (.10, 4., .90)), ((1.42, y0+.05, .85), (2.65, .10, 1.40)), ((1.42, y1-.05, .85), (2.65, .10, 1.40)))]; tint(.75, DARK); far() or [box(COAT, (x0+.35+.66*i, y+k*.09, .85), (.10, .10, 1.40)) for i in range(4) for y, k in ((y0, 1), (y1, -1))]; tint(.95, SAFETY); [box(COAT, (1.42, y, 1.58), (2.65, .14, .07)) for y in (y0+.05, y1-.05)]; box(COAT, (x0+.05, 9, 1.58), (.14, 4., .07))
        r = random.Random(12); tint(.4); box(RUST, (1.42, 9, .56), (2.4, 3.7, .78)); [box(RUST, (1.42, q, 1.02), (2.2, 1.1, .20)) for q in (7.75, 10.25)]; n = 150 if near() else 46 if not far() else 14
        for i in range(n): # Shredded sheet, short bars and turnings.
            p = V((r.uniform(.35, 2.5), r.uniform(7.35, 10.65), .98+r.uniform(0, .10)+(.24*r.random() if i % 3 else 0))); a = Matrix.Translation(p) @ Matrix.Rotation(r.uniform(0, 6.2), 4, 'Z') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'X'); k = r.random(); tint(r.uniform(.6, 1.), r.choice(('8d9598', '7e4a3e', '6d7477', '62747f')) if k < .7 else None)
            with placed(a): box(RUST if k > .7 else ALLOY, (0, 0, 0), (r.uniform(.25, .75), r.uniform(.12, .40), r.uniform(.02, .10)) if k < .75 else (r.uniform(.4, .9), .07, .07))
        a, b = s.BELT_A, s.BELT_B; L = (b-a).length; c, h, w = (a+b)/2, 2.0, 2.5
        with placed(Matrix.Translation(a) @ Matrix.Rotation(-s.LEAN, 4, 'Y')):   # local X runs up the belt
            panel_z = .10; tint(.92, SLATE); g.hexa(CARBON, [V((x, y, z)) for z in (-.85, 1.0) for x, y in ((.55, -w/2), (L, -w/2), (L, w/2), (.55, w/2))]); tint(.80, SLATE); g.hexa(CARBON, [V((x, y*q, z)) for z, q in ((1.0, 1.), (1.30, .72)) for x, y in ((.55, -w/2), (L, -w/2), (L, w/2), (.55, w/2))])
            for i in range(6): x = .62+(L-.75)*i/5; tint(rnd.uniform(.86, 1.), 'b9c0c4'); [bar(ALLOY, (x, y, -.90), (x, y, 1.02), .24, .09) for y in (-w/2-.03, w/2+.03)]; [bar(ALLOY, (x, y0_, z0), (x, y1_, z1), .24, .09) for y0_, z0, y1_, z1 in ((-w/2-.03, 1.02, -w*.36, 1.33), (-w*.36, 1.33, w*.36, 1.33), (w*.36, 1.33, w/2+.03, 1.02), (-w/2, -.88, w/2, -.88))]
            tint(.25); box(BLACK, (.30, 0, -.30), (1.3, 1.7, .10)); tint(.7); [box(ALLOY, (.05+.32*i, 0, -.22), (.06, 1.7, .10)) for i in range(4 if not far() else 0)]; tint(.6)
            with spot((-.30, 0, -.36), 'Y'): rev(IRON, [(-1.0, 0), (-1.0, .30), (1.0, .30), (1.0, 0)], 18)
            for y in (-w/2-.30,): # A walk up the south side.
                tint(.80, DARK); g.hexa(COAT, [V((x, q, z)) for z in (-.62, -.54) for x, q in ((1.2, y-.38), (L-.4, y-.38), (L-.4, y+.27), (1.2, y+.27))]); p = [V((x, y-.36, -.54)) for x in [1.2+(L-1.6)*i/6 for i in range(7)]]; tint(.95, SAFETY); up = V((math.sin(s.LEAN), 0, math.cos(s.LEAN)))
                [bar(COAT, q, q+up*.98, .045) for q in p]; [bar(COAT, u+up*h_, v+up*h_, .05) for u, v in zip(p, p[1:]) for h_ in ((.98, .5) if not far() else (.98,))]
        for x, z in ((4.55, None), (6.35, None)):
            z = a.z+(x-a.x)*math.tan(s.LEAN)-1.12
            for y in (7.95, 10.05): tint(.86, DARK); ibeam(COAT, (x, y, T+.25), (x, y, z), .26, .24, .03); block(x, y, .62, .62, T+.25)
            tint(.80, DARK); bar(COAT, (x, 7.95, z-.1), (x, 10.05, z-.1), .18, .16); far() or [bar(COAT, (x, 7.95 if q else 10.05, .6), (x, 10.05 if q else 7.95, z-.3), .09, .07) for q in (0, 1)]
        with here(s.CX, s.CY): tint(.9, BRONZE); x = -s.R-.12; [box(ALLOY, (x, y, 5.98), (.34, .18, 2.9)) for y in (-1.38, 1.38)]; [box(ALLOY, (x, 0, z), (.34, 2.9, .18)) for z in (4.62, 7.34)]
    def power(s):
        """The transformer house with its cooling fins, three lift columns and the switch cabinets."""
        x0, x1, y0, y1, h = 9.1, 15.7, 18.4, 23.5, 8.0; cx, cy = (x0+x1)/2, (y0+y1)/2; block(cx, cy, x1-x0+.4, y1-y0+.4, .45); tint(.92, SLATE); box(COAT, (cx, cy, (.45+h)/2), (x1-x0, y1-y0, h-.45)); tint(.75, DARK); box(COAT, (cx, cy, h+.12), (x1-x0+.35, y1-y0+.35, .24)); tint(.9, STEEL); far() or box(ALLOY, (cx, cy, h+.02), (x1-x0+.10, y1-y0+.10, .08))
        k = 13 if not far() else 5
        for i in range(k): x = x0+.55+(x1-x0-1.1)*i/(k-1); tint(rnd.uniform(.72, .86), SLATE); box(COAT, (x, y0-.22, 3.75), (.16 if not far() else .4, .46, 5.6)); near() and box(COAT, (x, y0-.47, 3.75), (.24, .05, 5.7))
        tint(.85, STEEL); [bar(ALLOY, (x0+.3, y0-.25, z), (x1-.3, y0-.25, z), .16, .16) for z in (.95, 6.60)]
        for q, x in ((-1, x0), (1, x1)): tint(.80, SLATE); far() or [box(COAT, (x+q*.10, y0+.7+.62*i, 4.1), (.22, .12, 5.4)) for i in range(7)]
        for x, y in s.FANS: fan_case(x, y, h+.24, .88, .85)
        if not far(): # The back: a pair of doors, two banks of louvres and a rain gutter.
            for c in (10.05, 14.75): tint(.62, SLATE); box(COAT, (c, y1+.01, 5.4), (1.5, .04, 3.4)); tint(.95, SLATE); [box(COAT, (c, y1+.05, 3.85+.34*i), (1.42, .07, .16)) for i in range(10)]
            tint(.80, STEEL); box(ALLOY, (11.45, y1+.03, 1.75), (1.15, .07, 2.55)); tint(.35); box(BLACK, (11.45, y1+.07, 1.75), (.02, .01, 2.5)); tint(1., SAFETY); [box(COAT, (11.45+q*.30, y1+.07, 2.35), (.20, .012, .20)) for q in (-1, 1)]; tint(.75, DARK); bar(COAT, (x0+.18, y1+.08, .5), (x0+.18, y1+.08, h), .12)
        tint(.95, SAFETY); far() or box(COAT, (x0-.13, 21.2, 1.9), (.02, .34, .34))
        # The power enters by a buried duct and comes up in a box at the back edge.
        tint(.95, WHITE); box(COAT, (13., 23.70, 1.05), (1.3, .58, 1.5)); tint(.7); box(CON, (13., 23.70, .24), (1.5, .60, .18)); tint(1., SAFETY); box(COAT, (13., 23.996, 1.25), (.26, .008, .26))
        # Three square columns, tied together; each guides the carriage of one arm.
        block(s.MX, s.MY, 4.4, 2.0, 1.15)
        for dx, _, z in s.ARMS:
            x = s.MX+dx; tint(.86, DARK); box(COAT, (x, s.MY, (1.15+z+1.9)/2), (.56, .72, z+1.9-1.15)); tint(.62, DARK); far() or [box(COAT, (x+q*.285, s.MY, (1.3+z+1.8)/2), (.015, .30, z+.3)) for q in (-1, 1)]; tint(.95, SAFETY); box(COAT, (x, s.MY, z+1.95), (.62, .78, .10)); tint(.6); box(IRON, (x, s.MY, 1.20), (.90, 1.05, .10))
        for z in (4.6, 8.4): tint(.95, STEEL); [box(ALLOY, (s.MX, s.MY+q*.44, z), (2.9, .16, .42)) for q in (-1, 1)]
        tint(.86, DARK); [bar(COAT, (s.MX+q*.98, s.MY+.4, 7.6), (s.MX+q*1.6, y0+.05, 6.2), .22, .22) for q in (-1, 1)]
        cabinets(17.0, 22.9, 3); [cable([(16.1+1.02*i, 23.2, .30), (15.75, 23.2, .30)], .06) for i in ()]; tint(.35); far() or box(BLACK, (16.1, 22.9, T+.04), (1.0, .35, .08))
    def smoke(s):
        """Roof elbow, dust chamber, and the way out at the back."""
        c, R = s.CHAMBER, 2.3; h = 10.9
        with here(c.x, c.y):
            tint(.8); rev(CON, [(T, R+.28), (.55, R+.24), (.55, 0)], 44); wall(R, .55, h-.35, 10, 4, CERAMIC, WHITE, None, STEEL, 1., .06); [ring(z, R, .15, .06, ALLOY, STEEL, 44, .9) for z in (.66, 3.05, 5.55, 8.05, h-.38)]; tint(.86, DARK); rev(COAT, [(h-.32, R+.12), (h-.22, R+.12), (h-.05, 1.25), (h-.05, 0)], 44); arc_rail(R+.06, h-.24, -2.0, 3.8)
            duct_end((0, 0, s.OUT_Z), 'Y', .92, 24-c.y); tint(.85, BRONZE)
            with spot((0, 0, s.OUT_Z), 'Y'): rev(ALLOY, [(R-.12, 1.20), (R+.10, 1.20), (R+.10, .9)], 28)
            a = math.radians(-20); p = V((math.cos(a), math.sin(a), 0))*(R+.30); q = V((-p.y, p.x, 0)).normalized()*.24; ladder(p-q, p+q, T, h+.75, SAFETY, COAT, p); [bar(ALLOY, p+k*q+UP*z, p*.88+k*q+UP*z, .05) for k in (-1, 1) for z in (2.6, 5.2, 7.8, 10.2) if not far()]
            tint(.9, DARK); far() or (box(COAT, (R*.0+1.35, -R-.05, 1.15), (.9, .35, 1.0)), box(COAT, (-1.0, -R+.02, 1.35), (1.1, .5, 1.25)))
        path = [(9.55, 11.55, 9.35), (9.1, 12.05, 10.9), (7.7, 13.45, 12.35), (c.x+1.2, c.y-2.3, 12.75), (c.x, c.y, 12.75), (c.x, c.y, h-.10)]; duct(path, .92, 1.15)
        p = V(path[0]); d = (V(path[1])-p).normalized()
        with spot(p+d*.34, d): tint(.9, BRONZE); rev(ALLOY, [(-.10, .92), (-.10, 1.16), (.10, 1.16), (.10, .92)], 28); bolts(.115, 1.05, 14, .07)
        with here(c.x, c.y, h-.10): tint(.9, STEEL); rev(ALLOY, [(0, 1.18), (.10, 1.18), (.28, .92)], 28)
        tint(.9, DARK); q = V((7.05, 14.1, 0)); bar(COAT, q+UP*T, q+UP*11.45, .26, .26); block(q.x, q.y, .7, .7, .42); box(COAT, (q.x, q.y, 11.45), (1.0, 1.0, .12))
    def oxygen(s):
        """From the air inlet at the back edge, low along the west side, to two lances in the wall."""
        x, r = s.AIR_X, .17; lo = 1.05
        with spot((x, 23.45, lo), 'Y'): inlet(r, .55)
        z = .42; run = [(x, 23.5, lo), (x, 22.6, lo), (x, 22.6, z), (x, 14.9, z), (7.35, 14.6, z), (7.35, 5.0, z)]; tint(.95, BLUEP); tube(COAT, run, r, 14, .35)
        for y in (21.2, 18.6, 16.0, 12.6, 10.0, 7.4): X = x if y > 14.8 else 7.35; tint(.75); far() or box(CON, (X, y, .20), (.44, .30, .12))
        for a, far_side in ((math.radians(-140), False), (math.radians(-34), True)):
            d = V((math.cos(a), math.sin(a), 0)); c = V((s.CX, s.CY, 0))+d*s.R; tip = c+d*1.55+UP*6.35; root = c-d*.15+UP*5.72; n = (tip-root).normalized()
            tint(1., '3b90b8'); tube(COAT, [root, tip], .19, 16); 
            with spot(root+n*.30, n): tint(.9, BRONZE); rev(ALLOY, [(-.10, .19), (-.10, .40), (.06, .40), (.06, .19)], 20)
            with spot(tip, n): tint(.8); rev(ALLOY, [(-.10, .19), (-.10, .27), (.05, .27), (.05, 0)], 18)
            if far_side: way = [(7.35, 5.05, z), (7.35, 4.45, z), (17.6, 4.45, z), (tip.x+.55, tip.y-.1, z), (tip.x+.55, tip.y-.1, 5.2), tip+n*.02]
            else: way = [(7.35, 5.0, z), (tip.x-.0, tip.y-.45, z), (tip.x-.0, tip.y-.45, 5.2), tip+n*.02]
            tint(.95, BLUEP); tube(COAT, way, .10, 10, .3); q = V(way[-2]); tint(.9, DARK); bar(COAT, (q.x+.16, q.y, T), (q.x+.16, q.y, 5.1), .10); near() and [box(COAT, (q.x+.08, q.y, zz), (.24, .14, .06)) for zz in (1.6, 3.2, 4.8)]
    def water(s):
        """Cooling water: three pumps, three pipes on yellow posts, and a ring main round the shell's foot."""
        X = 18.75; hues = (BLUEP, REDP, BLUEP); zs = (3.0, 3.45, 3.9)
        for y in (12.2, 15.2, 18.2): tint(1., SAFETY); [bar(COAT, (X+q*.32, y, T), (X+q*.32, y, 4.25), .11) for q in (-1, 1)]; [bar(COAT, (X-.40, y, z-.16), (X+.40, y, z-.16), .10, .07) for z in zs]; tint(.75); box(CON, (X, y, T+.05), (1.0, .4, .10))
        for i, (z, hue) in enumerate(zip(zs, hues)):
            tint(1., hue); a = math.radians(24-7*i); c = V((s.CX, s.CY, 0))+V((math.cos(a), math.sin(a), 0))*(s.R+.02); tube(COAT, [(X, 18.9+.32*i, .5), (X, 18.9+.32*i, z), (X, 11.4+.0*i, z), (c.x+.9, c.y, z+.0), (c.x+.45, c.y, z), (c.x+.45, c.y, 5.05+.28*i), (c.x-.08, c.y, 5.05+.28*i)], .13, 14, .30)
            with spot((c.x+.14*math.cos(a), c.y+.14*math.sin(a), 5.05+.28*i), (math.cos(a), math.sin(a), 0)): tint(.9, BRONZE); rev(ALLOY, [(-.10, .23), (.04, .23), (.04, .12)], 18)
            y = 13.2+1.5*i; pump(17.3, y, BLUEP); tint(1., hue); tube(COAT, [(16.97, y, 1.0), (16.97, y, z), (X, y, z)], .10, 12, .25)
        block(X, 19.25, 1.0, 1.3, .55); tint(.4); far() or box(BLACK, (X, 19.25, .56), (.7, 1.0, .02))
    def front(s):
        trough(10.9, 19.98, FLOW, w=.92); cabin(1.0, 6.3, 1.0, 4.7, 3.85, WHITE, DARK); signal(7.15, 1.35); slim_rail([(x, 1.55, T) for x in (8.6, 10.6, 12.6, 14.6, 16.6, 18.6, 19.7)]); tint(.95, SAFETY); slim_rail([(6.9, 5.6, T), (6.9, 6.7, T)])
        for i, (x, y) in enumerate(((8.7, 2.9), (9.3, 3.0))): tint(.9, DARK); box(COAT, (x, y, .42), (.5, .8, .52)); tint(.75, WHITE); far() or box(CERAMIC, (x, y, .72), (.42, .7, .10))   # bricks and lids for the trough
    def fixed(s):
        d = [near_to(p, r) for p, r in (((s.CX-10, s.CY-12), 6.8), ((5., FLOW-12), 5.), ((-8.6, -3.), 3.2), ((2.4, 9.), 4.))]; slab_new(lambda x, y: .34*max(f(x, y) for f in d), 5)
        with placed(PLOT_AT): s.shell_(); s.supply(); s.power(); s.smoke(); s.oxygen(); s.water(); s.front()
    def arm(s, i):
        """One electrode with its clamp, arm, carriage and cable, drawn round the electrode's foot in the roof's height."""
        dx, dy, z = s.ARMS[i]; Y = s.MY-s.CY-dy; tint(1., COPPER); L0, L1 = .42, Y-.42
        for q in (-1, 1): box(ALLOY, (q*.17, (L0+L1)/2, z), (.10, L1-L0, .52))
        box(ALLOY, (0, (L0+L1)/2, z+.23), (.30, L1-L0, .06)); box(ALLOY, (0, (L0+L1)/2, z-.23), (.30, L1-L0, .06)); tint(.8, COPPER); far() or [box(ALLOY, (0, L0+(L1-L0)*t, z), (.48, .10, .60)) for t in (.18, .5, .82)]
        tint(1., STEEL); box(ALLOY, (0, 0, z), (.98, 1.0, .62)); tint(.6, STEEL); far() or [box(ALLOY, (q*.50, 0, z), (.06, .5, .36)) for q in (-1, 1)]; tint(.9, ORANGE); box(COAT, (0, -.56, z), (.40, .14, .36))
        tint(.92, STEEL); [box(ALLOY, (0, Y+q*.47, z), (.80, .16, 1.15)) for q in (-1, 1)]; [box(ALLOY, (q*.36, Y, z), (.10, .84, 1.15)) for q in (-1, 1)]
        electrode(9.45-(0), z+2.35, .37)
        end = V((0, Y+.55, z-.1)); down = 18.05-s.CY-dy; [cable([end+V((q*.17, 0, 0)), V((q*.17, Y+1.0, z-.35)), V((q*.17, down, z-2.6)), V((q*.17, down, 7.0))], .11) for q in ((-1, 1) if not far() else (0,))]
    def parts(s):
        P = [('Steel', None, Matrix.Identity(4), s.fixed)]
        P += [(f'ArcElectrode{i}', None, at(s.CX+dx, s.CY+dy), lambda i=i: s.arm(i)) for i, (dx, dy, _) in enumerate(s.ARMS)]
        P += [(f'ArcFan{i}', None, at(x, y, 8.24+.52), lambda: blades(.82)) for i, (x, y) in enumerate(s.FANS)]
        def glow():
            for dx, dy, _ in s.ARMS:
                with here(dx, dy): rev(MELT, [(s.TOP+.10, .56), (s.TOP+.17, .50), (s.TOP+.17, .38)], 24)
        return P+[('ArcGlowA', None, at(s.CX, s.CY), glow), ('ArcStreamA', None, at(s.CX, s.CY), lambda: (stream(0, -s.R-.62, FLOW-s.CY, 3.42, .84), box(MELT, (0, -s.R-.10, 3.385), (.80, 1.06, .07)))), ('ArcPool', None, at(0, 0), lambda: pool(11.15, 19.96, FLOW, .86, .92))]
    def marks(s): return {'Port_ore': (-10, -3, .8), 'Port_air': (s.AIR_X-10, 12, 1.05), 'Port_exhaust': (s.OUT_X-10, 12, s.OUT_Z), 'Port_electricity_in': (3, 12, 1.05), 'Port_molten_iron': (10, FLOW-12, .8)}
    top = 17.0


GRADES = {3: G3}
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--grade', type=int, required=True); q = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if q.grade == 4: from twin_furnace import G4; GRADES[4] = G4
    s = GRADES[q.grade](); advanced_materials(); export(s.parts(), s.marks(), (Path(q.output)/f'furnace_arc_g{q.grade}.glb').resolve(), Pictures(), HALF, s.top)
