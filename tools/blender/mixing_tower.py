"""The grade 3 Mixer, drawn by mixer_builder.py --grade 3: a closed drum under a deck with two silos and two tanks,
and before it an open vat with turning arms. Class Tower counts its metres from its own corner, which stands at (4, 10) on the plot."""
from mixer_builder import *

MIXC = '8fa39a'
class Tower:
    X, Y, L, D = 6.55, 5., 3.75, 1.45; H = 4.3; DECK = 8.3; top = 18.9; SY = Y+1.25; TY = Y-1.95
    def drum_(s):
        X, Y, D = s.X, s.Y, s.D
        with lying((X, Y, s.H)):
            [shell([(a, D), (b, D)], SATIN, 48, 1., COAT, .14, .3*i) for i, (a, b) in enumerate(((-2.6, -.85), (-.85, .85), (.85, 2.6)))]
            [ring(z, D, .15, .09, COAT, DARK, 48) for z in (-.85, .85)]
            for q in (-1, 1): tint(.86, DARK); rev(COAT, [(q*2.60-.09, D-.02), (q*2.60-.09, D+.13), (q*2.60+.09, D+.13), (q*2.60+.09, D-.02)], 48)
            tint(.96, PEARL); rev(COAT, [(-3.00, 0), (-3.00, .62), (-2.90, 1.10), (-2.62, D-.06)], 48); rev(COAT, [(2.62, D-.06), (2.90, 1.10), (3.00, .62), (3.00, 0)], 48)
            for z, q in ((-2.60, -1), (2.60, 1)): bolts(z+q*.10, D+.06, 28, .07)
        # The stirrer's end bearing at the east, and the drive at the west on a pedestal of its own.
        with lying((X+2.98, Y, s.H)): tint(.86, DARK); rev(COAT, [(0, .42), (.08, .42), (.08, .28), (.30, .28), (.30, 0)], 26); bolts(.09, .35, 10, .05)
        with lying((X-3.02, Y, s.H)): tint(.86, DARK); rev(COAT, [(-.10, .15), (-.10, .40), (0, .40)], 26)
        x = X-3.72; block(x+.02, Y, .92, 1.0, T+.22); tint(.95, DARK); box(COAT, (x+.04, Y, (T+.22+s.H-.46)/2), (.50, .62, s.H-.46-T-.22)); box(COAT, (x+.02, Y, s.H-.46), (.86, .92, .07))

        with spot((X-3.38, Y, s.H), '-X'): motor(.42, .82, SEA)
        # Two saddles, curved to the drum.
        for x in (X-1.75, X+1.75):
            block(x, Y, .86, 3.0, T+.22); n = 10 if near() else 6 if not far() else 2; tint(.95, DARK); low = [V((0, -1.25+2.5*i/n, 0)) for i in range(n+1)]; arc = lambda y: s.H-math.sqrt((D_+.03)**2-min(abs(y), 1.18)**2); D_ = D
            for a, b in zip(low, low[1:]): g.hexa(COAT, [(x+u*.10, Y+p.y, z(p.y)) for z in (lambda y: T+.22, arc) for u, p in ((-1, a), (1, a), (1, b), (-1, b))])
            for a, b in zip(low, low[1:]): tint(.80, DARK); g.hexa(COAT, [(x+u*.24, Y+p.y, arc(p.y)+h) for h in (-.07, .0) for u, p in ((-1, a), (1, a), (1, b), (-1, b))])
            tint(.86, DARK); far() or [box(COAT, (x, Y+y, (T+.22+2.7)/2), (.46, .07, 2.7-T-.22)) for y in (-1.02, 0, 1.02)]; box(COAT, (x, Y, T+.25), (.56, 2.6, .06))
        # Inspection window.
        a = math.radians(-6); 
        with placed(Matrix.Translation(V((X, Y, s.H))) @ Matrix.Rotation(-a, 4, 'X')):
            tint(1., ORANGE); y = -D-.02; [box(COAT, (0, y, z), (1.30, .16, .13)) for z in (-.44, .44)]; [box(COAT, (q*.59, y, 0), (.13, .16, .78)) for q in (-1, 1)]; tint(1.); box(GLASS, (0, y+.02, 0), (1.10, .10, .80)); tint(.5); near() and [box(IRON, (x, y-.09, z), (.05, .03, .05)) for x in (-.58, -.2, .2, .58) for z in (-.44, .44)]
    def tower(s):
        X, Y, L, z = s.X, s.Y, s.L, s.DECK
        for a in (-1, 1):
            for b in (-1, 1): x, y = X+a*L, Y+b*2.85; block(x, y, .80, .80, T+.24); tint(.60); box(IRON, (x, y, T+.26), (.62, .62, .04)); tint(.95, DARK); ibeam(COAT, (x, y, T+.26), (x, y, z-.42), .36, .34, .05)
        tint(.92, DARK); [ibeam(COAT, (X-L-.12, Y+b*2.85, z-.26), (X+L+.12, Y+b*2.85, z-.26), .36, .26, .04) for b in (-1, 1)]; [ibeam(COAT, (X+a*L, Y-2.85, z-.26), (X+a*L, Y+2.85, z-.26), .36, .26, .04) for a in (-1, 1)]; far() or [ibeam(COAT, (X-L, Y+y, z-.18), (X+L, Y+y, z-.18), .20, .16) for y in (-1.95, -.35, 1.25)]
        tint(.74, DARK); box(COAT, (X, Y+.10, z-.04), (2*L+.40, 6.40, .08))
        if near(): tint(.55, DARK); [box(COAT, (X, Y-3.0+.4*i, z+.003), (2*L+.36, .02, .006)) for i in range(1, 16)]
        x0, x1, y0, y1 = X-L-.15, X+L+.15, Y-3.05, Y+3.25; e = 3.9
        slim_rail([(x0, y1-.9, z), (x0, y0, z)]); n = 6; slim_rail([(x0+(x1-x0)*i/n, y0, z) for i in range(n+1)]+[(x1, e-.42, z)]); slim_rail([(x1, e+.42, z), (x1, 6.0, z), (x1, y1, z)]); slim_rail([(x1-(x1-x0)*i/n, y1, z) for i in range(n+1)])
        tint(.95, SAFETY); [box(COAT, (x, y, z+.06), d) for x, y, d in ((X, y0, (x1-x0, .03, .12)), (X, y1, (x1-x0, .03, .12)))]
        ladder((x1+.10, e-.24, 0), (x1+.10, e+.24, 0), T, z+1.0, DARK, COAT, (1, 0, 0))
        far() or [bar(COAT, (x1-.02, e+q*.24, h), (x1+.10, e+q*.24, h), .05) for q in (-1, 1) for h in (2.6, 5.2, 7.9)]
    def silo(s, q):
        x, y, R = s.X+q*2.02, s.SY, 1.88; z0, z1 = 9.9, 16.4
        with here(x, y):
            k = 4; [shell([(z0+(z1-z0)*i/k, R), (z0+(z1-z0)*(i+1)/k, R)], PEARL, 48, 1.03, COAT, .12, .5*i) for i in range(k)]; c = lin(PEARL, 1.)
            rev(COAT, [(8.52, .30), (8.62, .44), (z0, R)], 48, [blend(c, STAIN, .3), blend(c, STAIN, .15), c]); rev(COAT, [(z1, R), (z1+.55, .62), (z1+.62, .42), (z1+.62, 0)], 48, [blend(c, STAIN, .12), c, c, c]); [ring(z0+(z1-z0)*i/k, R, .10, .030 if i % k else .05, COAT, DARK if i % k == 0 else 'b9b5aa', 48) for i in range(k+1)]
            for a in range(4): t = math.pi/4+math.pi/2*a; p = V((1.62*math.cos(t), 1.62*math.sin(t), 0)); tint(.92, DARK); bar(COAT, p+UP*s.DECK, p+UP*(z0+.15), .20); box(COAT, p+UP*(s.DECK+.02), (.40, .40, .05)); far() or bar(COAT, p+UP*(s.DECK+.4), V((1.62*math.cos(t+math.pi/2), 1.62*math.sin(t+math.pi/2), z0-.15)), .06)
            far() or slim_rail([(1.30*math.cos(t), 1.30*math.sin(t), z1+.18) for t in [math.tau*(i/10)-math.pi/2 for i in range(11)]], .85)
            if not far(): tint(.80, STEEL); box(ALLOY, (-.75, -.55, z1+.44), (.42, .42, .20)); u = V((q*math.cos(math.radians(50)), -math.sin(math.radians(50)), 0)); n = V((-u.y, u.x, 0)); ladder(u*(R+.12)-n*.24, u*(R+.12)+n*.24, s.DECK, z1+.95, DARK, COAT, u)
        tint(.86, STEEL); tube(ALLOY, [(x, y, 8.56), (x, y, 8.2), (s.X+q*1.75, s.Y+1.15, 7.72), (s.X+q*1.75, s.Y+1.15, 7.30)], .20, 14, .14)
    def tank(s, q):
        x, y = s.X+q*1.75, s.TY
        with here(x, y):
            c = lin(SATIN, .95); [shell([(a, 1.), (b, 1.)], SATIN, 40, 1., COAT, .14, .7*i) for i, (a, b) in enumerate(((9., 10.3), (10.3, 11.6)))]; rev(COAT, [(8.55, .20), (8.72, .62), (9., 1.)], 40, [c, c, c]); rev(COAT, [(11.6, 1.), (11.85, .76), (12.0, .30), (12.0, 0)], 40, [c]*4); [ring(z, 1., .09, .045, COAT, DARK, 40) for z in (9.03, 10.3, 11.57)]
            for a in range(4): t = math.pi/4+math.pi/2*a; p = V((.92*math.cos(t), .92*math.sin(t), 0)); tint(.92, DARK); bar(COAT, p+UP*s.DECK, p+UP*9.2, .12); box(COAT, p+UP*(s.DECK+.02), (.26, .26, .04))
            tint(.72, STEEL); rev(ALLOY, [(12.0, .20), (12.12, .20), (12.12, 0)], 18)
        gauge((x+q*.0, y-1.03, 10.9), '-Y', .13); tint(.85, STEEL); tube(ALLOY, [(x, y, 8.60), (x, y, 7.20), (x, s.Y-.80, 6.35), (x, s.Y-.80, 5.45)], .095, 12, .25); valve((x, y, 7.68), 'Z', .095)
    def weigh(s, q):
        x, y = s.X+q*1.75, s.Y+1.15; funnel(ALLOY, STEEL, (x-.24, x+.24, y-.24, y+.24), 6.35, (x-.66, x+.66, y-.60, y+.60), 7.30, .95); tint(.75, STEEL); far() or [bar(ALLOY, (x+a*.62, y+b*.56, 7.28), (x+a*.62, y+b*.56, 7.90), .04) for a in (-1, 1) for b in (-1, 1)]; far() or [tint(.95, SEA) or box(COAT, (x+a*.62, y+b*.56, 7.60), (.10, .10, .18)) for a in (-1, 1) for b in (-1, 1)]
        tint(.38); tube(BLACK, [(x, y, 6.40), (x, y, 6.10), (x, s.Y+.75, 5.75), (x, s.Y+.75, 5.45)], .21, 14, .14); tint(.80, DARK)
        for yy in (s.Y+.75, s.Y-.80): h = math.sqrt(s.D**2-(yy-s.Y)**2); rev_at(x, yy, [(s.H+h-.18, .30 if yy > s.Y else .17), (s.H+h+.10, .30 if yy > s.Y else .17), (s.H+h+.10, .10)])
    def ways_out(s):
        """The flap to the covered belt, and apart from it the pipe with its pump."""
        X, Y = s.X, s.Y; funnel(COAT, SATIN, (X-.30, X+.30, Y-.24, Y+.24), 1.02, (X-.62, X+.62, Y-.52, Y+.52), 2.98, .9); tint(.82, DARK); box(COAT, (X, Y, 2.96), (1.36, 1.16, .16)); tint(.9, SEA); far() or bar(COAT, (X-.62, Y-.60, 1.75), (X-.20, Y-.40, 1.55), .12)
        conveyor((X-.75, .80), (12., .80), Y, .62, feet=(X-.5, X+1.0, 9.8, 11.7)); x0, x1 = X+2.15, 11.98
        for a, b in (((x0, x1), 1.),): # The cover: bent sheets on the belt's frame.
            n = 5 if not far() else 1; r = random.Random(3)
            for i in range(n): u, v = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n-.015; tint(r.uniform(.90, 1.), PEARL); p = [(-.40, .90), (-.40, 1.24), (-.20, 1.42), (.20, 1.42), (.40, 1.24), (.40, .90)]; faces(COAT, [(x, Y+y, z) for x in (u, v) for y, z in p], [(6+j, 6+j+1, j+1, j) for j in range(5)]); [faces(COAT, [(x, Y+y, z) for y, z in p], [tuple(range(6)) if x == v else tuple(range(5, -1, -1))]) for x in (u, v) if i in (0, n-1) and (x == x0)]
            tint(.80, DARK); near() and [bar(COAT, (x, Y-.42, 1.0), (x, Y-.42, 1.22), .05, .03) for x in [x0+.2+(x1-x0-.4)*i/6 for i in range(7)]]
        xx = X+.95; h = math.sqrt(s.D**2-.90**2); tint(.90, STEEL); tube(ALLOY, [(xx, Y-.90, s.H-h+.15), (xx, Y-.90, 2.60), (xx, 1.1, 1.70), (xx, 1.1, .95), (xx, -.75, .95)], .14, 16, .24); rev_at(xx, Y-.90, [(s.H-h-.14, .14), (s.H-h-.14, .25), (s.H-h+.12, .25)]); valve((xx, .35, .95), 'Y', .14)
    def elevator(s):
        """A closed bucket elevator, fed by a screw from the covered pit."""
        x, y = 1.70, s.SY; z1 = 17.5; block(x, y, 1.5, 1.6, T+.18); k = 5
        for i in range(k): a, b = T+.18+(z1-T-.18)*i/k, T+.18+(z1-T-.18)*(i+1)/k; panel_box((x, y, (a+b)/2), (1.06, 1.16, b-a), COAT, '565c61', rnd.uniform(.94, 1.03), 2, 2, DARK, COAT); tint(.92, BRONZE); box(ALLOY, (x, y, b), (1.20, 1.30, .11))
        cap_box((x, y, z1+.47), (1.40, 1.50, .84), .16, COAT, PEARL, 1.); tint(.7, STEEL); far() or [box(ALLOY, (x, y-.76, z1+.50), (.60, .04, .42))]

        tint(.90, DARK); [bar(COAT, (2.22, y+q*.45, 8.14), (s.X-s.L, y+q*.45, 8.14), .12, .16) for q in (-1, 1)]
        tint(.92, STEEL); a, b = s.X-2.02, s.X+2.02; h = 17.02; tube(ALLOY, [(2.30, y, 17.95), (2.75, y, 17.95), (a-.5, y, 17.62), (a, y, 17.62), (b, y, 17.62), (b, y, h-.05)], .17, 16, .24); tube(ALLOY, [(a, y, 17.62), (a, y, h-.05)], .17, 16)
        with spot((2.36, y, 17.95), 'X'): tint(.80, BRONZE); rev(ALLOY, [(0, .17), (0, .28), (.08, .28), (.08, .17)], 20)
        for q in (a, b): tint(.78, DARK); rev_at(q, y, [(h-.03, .32), (h+.10, .32), (h+.10, .17)]); box(COAT, (q, y, 17.62), (.46, .46, .42))
        # The pit, its roof and the screw.
        x0, x1, y0, y1 = .06, 1.86, 1.2, 4.8; m = (y0+y1)/2; tint(.80); [box(CON, c, d) for c, d in ((((x0+x1)/2, y0+.08, .57), (x1-x0, .16, .84)), (((x0+x1)/2, y1-.08, .57), (x1-x0, .16, .84)), ((x1-.08, m, .57), (.16, y1-y0, .84)), ((x0+.08, 1.6, .57), (.16, .80, .84)), ((x0+.08, 4.4, .57), (.16, .80, .84)), ((x0+.08, m, .40), (.16, 2.0, .50)))]
        n, r = (16 if near() else 8 if not far() else 3), random.Random(6); c = lin(SAND, 1.); pts, cols = [], []
        for j in range(n+1):
            for i in range(n+1): u, v = i/n, j/n; px, py = x0+.10+(x1-x0-.26)*u, y0+.12+(y1-y0-.24)*v; e = max(0, 1-math.hypot((px-.7)/1.3, (py-m)/1.8)); pts.append((px, py, .50+.72*e**.8+(0 if far() else r.uniform(-.02, .02)))); w = r.uniform(.86, 1.05); cols.append([k_*w for k_ in c])
        faces(CON, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], True, cols)
        tint(.92, DARK); [bar(COAT, (px, py, .95), (px, py, 2.66 if px < 1 else 2.50), .10) for px in (x0+.10, x1-.08) for py in (y0+.08, y1-.08)]; [bar(COAT, (x0+.10, py, 2.62), (x1-.08, py, 2.46), .08, .10) for py in (y0+.08, y1-.08)]
        p = V((x0-.02+.03, y0-.12, 2.74)); tint(1., PEARL); q = [(x0, y0-.14), (x1+.14, y0-.14), (x1+.14, y1+.14), (x0, y1+.14)]; g.hexa(COAT, [(a_, b_, 2.70-.09*a_+d) for d in (0, .06) for a_, b_ in q]); tint(.86, PEARL); near() and [bar(COAT, (x0+.02, y0-.1+.3*i, 2.775), (x1+.12, y0-.1+.3*i, 2.775-.09*(x1-x0+.10)), .05, .035) for i in range(13)]
        with spot((1.42, 4.55, .62), (0, 1, 0)): tint(.85, STEEL); rev(ALLOY, [(0, .23), (1.02, .23)], 18); 
        tint(.8, DARK); box(COAT, (1.42, s.SY-.60, .66), (.62, .10, .72))
    def liquids(s):
        """Two pipes from the north edge, up under the deck and over the rims of the two tanks."""
        a, b = s.X+1.75, s.X-1.75; z = 7.62
        for x, xr, hue, way in ((9., 9.0, STEEL, [(9.0, 3.05, z), (9.55, 3.05, z), (9.55, 3.05, 12.45), (a, 3.05, 12.45), (a, 3.05, 12.08)]), (11., 9.42, SEA, [(9.42, 2.30, z), (3.55, 2.30, z), (3.55, 3.05, z), (3.55, 3.05, 12.45), (b, 3.05, 12.45), (b, 3.05, 12.08)])):
            m = COAT if hue == SEA else ALLOY; tint(.92, hue); y = 8.95 if x == 9. else 9.32; tube(m, [(x, 9.6, .65)]+([(x, y, .65)])+([(xr, y, .65)] if xr != x else [])+[(xr, y, 1.1), (xr, 8.95, 1.6)][0 if y != 8.95 else 1:]+[(xr, 8.95, z), way[0], *way[1:]], .085, 12, .17); inlet_flange((x, 9.6, .65), 'Y', .085, hue); valve((xr, 8.95, 2.1), 'Z', .085); block(x, 9.55, .24, .24, .53)
        tint(.80, DARK); far() or [box(COAT, (9.21, 9.06, q), (.80, .07, .08)) for q in (3.2, 5.6)]; bar(COAT, (9.21, 9.14, T), (9.21, 9.14, 5.9), .12)
        for x in (9.55, 3.55): tint(.62, DARK); rev_at(x, 3.05, [(s.DECK, .20), (s.DECK+.08, .20), (s.DECK+.08, .08)])
    def scrubber(s):
        x, y = 11.2, 8.25
        with here(x, y):
            block(0, 0, 1.45, 1.45, T+.18); [shell([(a, .62), (b, .62)], PEARL, 36, 1.02, COAT, .12, .4*i) for i, (a, b) in enumerate(((T+.18, 1.95), (1.95, 3.75), (3.75, 5.55)))]; c = lin(PEARL, 1.); rev(COAT, [(5.55, .62), (6.05, .25)], 36, [blend(c, STAIN, .1), c]); [ring(z, .62, .08, .04, COAT, DARK, 36) for z in (.40, 1.95, 3.75, 5.55)]
            tint(.92, STEEL); rev(ALLOY, [(6.05, .25), (9.55, .25), (9.55, .20), (9.1, .20)], 26); [ring(z, .25, .08, .04, ALLOY, STEEL, 26, .85) for z in (6.10, 7.8, 9.50)]; tint(.1); rev(BLACK, [(9.45, .20), (9.2, 0)], 16)
        X, Y = s.X, s.Y; duct([(X+2.28, Y+.45, s.H+1.30), (X+2.28, Y+.45, 6.0), (X+2.95, 6.55, 6.0), (10.55, 7.55, 5.0), (10.80, 7.93, 5.0)], .15, .25); tint(.78, DARK); rev_at(X+2.28, Y+.45, [(s.H+1.25, .24), (s.H+1.50, .24), (s.H+1.50, .15)])
        tint(.9, SEA); tube(COAT, [(x-.62, y+.10, 1.0), (x-.95, y+.10, 1.0), (x-.95, y+.10, 4.4), (x-.60, y+.10, 4.4)], .055, 10, .10); pump_x = x-.95; box(COAT, (pump_x, y+.10, .86), (.26, .34, .40)); block(pump_x, y+.10, .36, .44, .66)
    def shaft(s):
        """The coupling between the motor and the stirrer, along X."""
        with placed(AXIS['X']): tint(.62, STEEL); rev(ALLOY, [(-.17, .07), (.17, .07)], 14); [rev(ALLOY, [(a, 0), (a, .21), (b, .21), (b, 0)], 22) for a, b in ((-.12, -.03), (.03, .12))]; tint(1., SAFETY); [box(COAT, (.21*math.cos(t), .21*math.sin(t), 0), (.05, .06, .20), t) for t in (math.tau*i/6 for i in range(6))]
    def fan(s): blades(.24, 6)


class G3(Tower):
    """The tower at the back, the vat in front of it, so that from the usual camera the arms are never hidden."""
    DX, DY = 4., 10.; VX, VY, VR, RIM, LEVEL = 6.1, 5.0, 4.25, 3.35, 2.95; top = 18.9; FAN = V((14.6, 6.9, 5.02))

    def vat(s):
        X, Y, R_, h = s.VX, s.VY, s.VR, s.RIM
        with here(X, Y):
            tint(.80); rev(CON, [(T, R_+.35), (T+.22, R_+.35), (T+.22, 0)], 56); z0 = T+.22
            [shell([(a, R_), (b, R_)], PEARL, 64, 1., COAT, .16, .4*i) for i, (a, b) in enumerate(((z0, 1.55), (1.55, 2.75)))]; shell([(2.75, R_), (h, R_)], SEA, 64, 1., COAT, .12)
            [ring(z, R_, .10, .05, COAT, DARK, 64) for z in (z0+.08, 1.55, 2.75)]
            tint(.95, DARK); rev(COAT, [(h-.14, R_-.02), (h-.14, R_+.16), (h, R_+.16), (h, R_-.10), (h-.14, R_-.10)], 64); tint(.85, PEARL); rev(COAT, [(h-.10, R_-.10), (s.LEVEL-.2, R_-.10)], 64)
            surface(R_-.12, s.LEVEL, MIXC, 4)
            for k in range(0 if far() else 14): t = math.tau*k/14; tint(.88, DARK); box(COAT, ((R_+.09)*math.cos(t), (R_+.09)*math.sin(t), (z0+2.7)/2), (.16, .09, 2.7-z0), t)
        # The bridge reaches from the west rim to the middle only: the rest of the vat stays open to view.
        x0 = X-R_-.55; zb = h+.62; tint(.95, DARK); [ibeam(COAT, (x0, Y+q*.52, zb-.14), (X+.62, Y+q*.52, zb-.14), .26, .14) for q in (-1, 1)]; tint(.74, DARK); box(COAT, ((x0+X+.62)/2, Y, zb+.02), (X+.62-x0, 1.12, .05))
        for e in (-.56, .56): slim_rail([(x0+(X+.55-x0)*i/5, Y+e, zb+.04) for i in range(6)])
        for q in (-1, 1): tint(.95, DARK); bar(COAT, (x0+.12, Y+q*.52, T+.1), (x0+.12, Y+q*.52, zb-.26), .20, .20); block(x0+.12, Y+q*.52, .42, .42, T+.14)
        tint(.95, DARK); w = math.sqrt(R_**2-2.6**2)+.05; [bar(COAT, (X+.45, Y, zb-.12), (X+2.6, Y+b*w, h-.02), .16) for b in (-1, 1)]
        ladder((x0-.10, Y-.24, 0), (x0-.10, Y+.24, 0), T, zb+1.0, DARK, COAT)
        tint(.95, DARK); rev_at(X, Y, [(zb+.04, .62), (zb+.16, .62), (zb+.16, .44), (zb+.62, .40), (zb+.62, 0)])
        with here(X, Y, zb+.62): motor(.38, 1.05)
        # What goes in: two pipes from the tanks on the deck.
        ox, oy = s.DX, s.DY
        for x, hue, a in ((ox+s.X-1.75, STEEL, 62), (ox+s.X+1.75, SEA, 38)):
            t = math.radians(a); p = V((X+(R_-.5)*math.cos(t), Y+(R_-.5)*math.sin(t))); m = COAT if hue == SEA else ALLOY; y = oy+1.62; tint(.92, hue)
            tube(m, [(x, oy+3.05, 7.4), (x, y, 7.4), (x, y, h+1.5), (p.x, p.y, h+.95), (p.x, p.y, h+.10)], .11, 14, .25); valve((x, y, 6.1), 'Z', .11)
        # Out at the foot, into the pump hall; a pipe end at the east edge.
        y = 1.0; tint(.92, STEEL); tube(ALLOY, [(X+2.6, Y-w+.15, .65), (X+2.6, y, .65), (11.2, y, .65)], .14, 16, .24); tube(ALLOY, [(15.4, y, .65), (15.6, y, .65)], .14, 16); inlet_flange((15.6, y, .65), 'X', .14)

    def halls(s):
        hall(10.95, 15.62, .35, 9.35, 3.35, 4.75, PEARL, lights=((11.9, 13.9, .95, 1.75), (11.9, 13.9, 2.70, 3.50), (11.35, 12.65, 6.20, 7.0), (11.35, 12.65, 7.75, 8.55)), roof='66808f', doors=(('S', 12.0, 14.4, T+.2, 2.95), ('E', 6.0, 8.2, T+.2, 3.1)), windows=(('W', 1.6, 8.4, 1.75, 2.75), ('S', 14.7, 15.35, 1.75, 2.75), ('E', 2.2, 5.2, 1.75, 2.9)))
        fan_case(14.6, 2.2, 4.60, .42, .55, STEEL); fan_case(s.FAN.x, s.FAN.y, s.FAN.z-.24, .30, .30, STEEL)
        tint(.7, DARK); box(COAT, (13.2, 4.7, 4.18), (1.36, 1.36, .30)); tint(.98, STEEL); cap_box((13.2, 4.7, 4.60), (1.5, 1.5, .66), .05, COAT, STEEL); tint(.5, STEEL); far() or [box(COAT, (13.2, 3.948, 4.38+.07*i), (1.15, .012, .025)) for i in range(7)]; duct([(13.2, 5.5, 4.65), (13.2, 9.0, 4.65), (13.2, 10.4, 4.65), (13.2, 10.4, 6.2)], .24)
        hall(.42, 5.98, 10.75, 15.25, 3.6, 4.9, PEARL, rise='Y', bays=3, clear=((0, 6, 12.2, 13.8),), openings=(('W', 12.45, 13.55, .85, 1.85),), doors=(('S', 3.3, 5.3, T+.2, 2.9),), windows=(('S', 1.0, 2.8, 1.75, 2.75), ('W', 13.6, 14.8, 1.9, 2.9)), roof='66808f')
        tint(.95, DARK); [box(COAT, (.40, 13.+e*.62, 1.35), (.16, .10, 1.15)) for e in (-1, 1)]; box(COAT, (.40, 13., 1.93), (.16, 1.34, .10))
        # A tank for finished mix and one for water at the back, and what drives the air of the filters.
        tall_tank(2.15, 17.75, 1.70, 7.4); skid(1.15, 9.35, 1.5, SEA); skid(1.2, 1.0, 1.4, SEA)
        tint(.92, SEA); tube(COAT, [(2.15+1.6, 17.2, .75), (4.6, 17.2, .75), (4.6, 15.2, .75)], .10, 12, .2)

    def filters(s):
        """Dust filters on the silo roofs: the air leaves here when goods drop in."""
        for q in (-1, 1):
            x, y = s.X+q*2.97, s.SY+.55; tint(.9, STEEL); rev_at(x, y, [(16.6, .30), (17.2, .30)], ALLOY); tint(1., SEA); box(COAT, (x, y, 17.55), (.74, .74, .75)); tint(.95, DARK); box(COAT, (x, y, 17.95), (.88, .88, .07))
            tint(.6, SEA); far() or [box(COAT, (x+e*.10, y-.375, 17.55), (.03, .02, .62)) for e in range(-3, 4)]

    def fixed(s):
        slab(T, lambda x, y: .28*near_to((s.VX-8, s.VY-10), 4.8)(x, y), 11)
        with placed(PLOT_AT):
            s.vat(); s.halls()
            with placed(Matrix.Translation(V((s.DX, s.DY, 0)))):
                s.drum_(); s.tower(); [(s.silo(q), s.tank(q), s.weigh(q)) for q in (-1, 1)]; s.ways_out(); s.elevator(); s.liquids(); s.scrubber(); s.filters()
            conveyor((.02, .80), (1.4, .98), s.DY+3., .62, feet=(.24,)); spread(.03, .45, s.DY+3., .80, .86, .42, SAND, .09)

    def load(s): spread(s.DX+s.X-.30, s.DX+s.X+2.6, s.DY+s.Y, .80, .80, .50, WET, .12)
    def parts(s):
        c = PLOT_AT @ Matrix.Translation(V((s.DX+s.X-3.25, s.DY+s.Y, s.H)))
        return [('Steel', None, Matrix.Identity(4), s.fixed), ('MixerShaft', None, c, s.shaft), ('MixerFan', None, at(*s.FAN), s.fan), ('MixerBelt', None, PLOT_AT, s.load), ('MixerArms', None, at(s.VX, s.VY), lambda: arms_(s.VR-.15, s.LEVEL+.30))]
    def marks(s): return {'Port_loose_in': (-8, 3, .8), 'Port_feed_in': (5, 10, .65), 'Port_additive_in': (7, 10, .65), 'Port_mix_out': (8, -9, .65), 'Port_batch_out': (8, 5, .8)}
