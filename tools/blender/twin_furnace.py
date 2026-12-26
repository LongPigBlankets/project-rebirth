"""Furnace G4: two electric arc shells, each with its own electrodes, on one mast. Built by arc_furnace_builder.py --grade 4; see there."""
from arc_furnace_builder import *


class G4:
    R, LEFT, RIGHT, MAST = 4.1, (4.75, 8.4), (15.25, 8.4), (10., 13.); TOP, LIFT, OUT_Z = 9.6, 1.6, 3.2
    SHAFT = 17.15   # the lifts stand against the backs of the towers
    REACH, TURN = math.hypot(5.25, 4.6), math.atan2(-4.6, 5.25)   # from the mast to the right-hand shell; the left one is the mirror image
    ARMS = ((-.80, -.38, 12.0, 1.30), (0., .55, 12.9, 1.75), (.80, -.38, 12.0, 1.30))   # sideways, outward, height, and how far out its post stands
    TOWERS, FANS = ((3., 1), (17., -1)), tuple((x, y) for x in (9., 11.) for y in (19.6, 22.1))

    def out(s, along, side, angle): return V((along*math.cos(angle)-side*math.sin(angle), along*math.sin(angle)+side*math.cos(angle), 0))
    def holes(s, right):
        """The electrodes' places on a roof, from the middle of its shell."""
        a = s.TURN if right else -math.pi-s.TURN; return [s.out(o, d, a) for d, o, *_ in s.ARMS]
    def shell_(s, c, right):
        R = s.R
        with here(*c):
            rev(ALLOY, [(2.05, 0), (2.05, 1.8), (2.45, 2.9), (3.05, R-.42), (3.45, R-.10)], 48, [lin(DARK, v) for v in (.5, .55, .7, .85, .9)]); shell([(3.45, R-.10), (4.42, R-.08)], STEEL, 48, .80, ALLOY, .30); ring(3.48, R-.08, .16, .09)
            wall(R-.05, 4.55, 7.55, 20, 2, CERAMIC, WHITE, COAT, DARK, 1.0, .08, .15, .13); ring(4.50, R-.02, .26, .17); ring(6.05, R+.02, .10, .11); ring(7.64, R-.02, .28, .20)
            dome(R+.10, 1.55, 7.78, 1.55, 12, CARBON, SLATE, ALLOY, BRONZE, .95, .10, .15); tint(.86, BRONZE); rev(ALLOY, [(9.22, 1.66), (9.46, 1.66), (s.TOP, 1.54), (s.TOP, 0)], 36); near() and bolts(s.TOP+.02, 1.42, 18, .08)
            for p in s.holes(right):
                with here(p.x, p.y): tint(.75, STEEL); rev(ALLOY, [(s.TOP-.02, .53), (s.TOP+.09, .51), (s.TOP+.09, .38), (s.TOP+.02, .37)], 22); tint(.08); rev(BLACK, [(s.TOP+.012, .38), (s.TOP+.012, 0)], 18)
            spout(0, R)
            for i in range(14 if near() else 0): t = math.tau*(i+.5)/14; tint(.6); box(IRON, ((R+.10)*math.cos(t), (R+.10)*math.sin(t), 4.50), (.10, .10, .20), t)
        for q in (-1, 1):
            x = c[0]+q*2.85
            for y in (6.05, 10.75): block(x, y, 1.45, 1.7, 1.72)
            tint(.8, STEEL); [box(ALLOY, (x, y, 1.76), (1.15, 1.3, .08)) for y in (6.05, 10.75)]; cradle(x, 5.35, 11.45, 1.98, 2.85, DARK, COAT, .75)
    def tower(s, x, k):
        """Scrap pit at the back edge, closed skip lift up the back, and the tower where the smoke warms the scrap before it slides in."""
        y, w, z0, z1 = 14.6, 3.4, 8.2, 17.4; H = (z1-z0)/4; c = V((x, y, 0))
        for a, b in SQUARE: p = c+V((a*(w/2-.17), b*(w/2-.17), 0)); block(p.x, p.y, .72, .72, .42); tint(.95, WHITE); box(COAT, (p.x, p.y, (.42+z0)/2), (.34, .34, z0-.42))
        for q in (-1, 1): # Braces on the two sides; front and back stay open for the chute and the lift.
            X = x+q*(w/2-.17); tint(.8, STEEL); far() or [bar(ALLOY, (X, y-w/2+.2, a), (X, y+w/2-.2, b), .10, .08) for a, b in ((.9, 4.2), (4.2, .9), (4.5, 7.9), (7.9, 4.5))]; bar(ALLOY, (X, y-w/2+.2, 4.35), (X, y+w/2-.2, 4.35), .16, .16)
        for j in range(4):
            z = z0+H*(j+.5); tint(.90, SLATE); box(CARBON, (x, y, z), (w-.04, w-.04, H))
            for q in (-1, 1): tint(rnd.uniform(.95, 1.), WHITE); [box(CERAMIC, (x+u*w*.235, y+q*(w/2-.0), z), (w*.455, .10, H-.30)) for u in (-1, 1)]
        for j in range(5): z = z0+H*j; tint(.95, BRONZE); [box(ALLOY, (x, y+q*(w/2+.02), z), (w+.24, .16, .20)) for q in (-1, 1)]; [box(ALLOY, (x+q*(w/2+.02), y, z), (.16, w-.12, .20)) for q in (-1, 1)]
        cap_box((x, y, z1+.10+.80), (w+.10, w+.10, 1.60), .34, CERAMIC, WHITE); tint(1.); box(GLASS, (x, y-w/2-.055, z1+.85), (1.5, .04, .52)); lit(TEAL, lambda m: box(m, (x, y-w/2-.06, z1+.50), (1.5, .03, .06)))
        # The funnel and the closed chute into the shell's back.
        sc = V((*(s.LEFT if k > 0 else s.RIGHT), 0)); tint(.85, DARK); a = 1.45; b = .85; t = V((x+k*.25, y-.35, 0))
        g.hexa(COAT, [V((t.x+u*b, t.y+v*b, 6.7)) for u, v in SQUARE]+[V((x+u*a, y+v*a, z0-.02)) for u, v in SQUARE]); q0, q1 = V((t.x, t.y-.1, 6.95)), V((sc.x-k*1.15, sc.y+s.R-.42, 5.35)); d = (q1-q0).normalized(); side = d.cross(UP).normalized(); up = side.cross(d)
        tint(.95, STEEL); g.hexa(ALLOY, [p+side*u*.80+up*v*.62 for p in (q0, q1) for u, v in SQUARE]); far() or [(tint(.9, BRONZE), g.hexa(ALLOY, [q0.lerp(q1, f)+d*e+side*u*.88+up*v*.70 for e in (-.07, .07) for u, v in SQUARE])) for f in (.30, .66)]
        # The pit, and the lift: a straight closed shaft that leans on the tower's head.
        X, Y = x, 22.3; [(tint(.86), box(CON, p, z)) for p, z in (((X, Y+1.42, .52), (3.1, .22, .74)), ((X, Y-1.42, .52), (3.1, .22, .74)), ((X-1.44, Y, .52), (.22, 3.0, .74)), ((X+1.44, Y, .52), (.22, 3.0, .74)))]; tint(1., SAFETY); far() or [box(COAT, (X+q*1.44, Y, .92), (.24, 3.06, .05)) for q in (-1, 1)]; far() or box(COAT, (X, Y+1.42, .92), (3.1, .24, .05))
        r = random.Random(int(x)); tint(.4); box(RUST, (X, Y, .38), (2.7, 2.7, .40))
        for _ in range(60 if near() else 24 if not far() else 6):
            with placed(Matrix.Translation(V((X+r.uniform(-1.1, 1.1), Y+r.uniform(-.2, 1.1), .62+r.uniform(0, .14)))) @ Matrix.Rotation(r.uniform(0, 6.2), 4, 'Z') @ Matrix.Rotation(r.uniform(-.4, .4), 4, 'X')): tint(r.uniform(.6, 1.), r.choice(('8d9598', '7e4a3e', '6d7477'))); box(ALLOY, (0, 0, 0), (r.uniform(.25, .7), r.uniform(.12, .35), r.uniform(.03, .10)))
        # A flat covered belt, driven from its inner end, runs from the pit to the foot of the lift.
        S = s.SHAFT; e0, e1 = S+.62, Y+.95; tint(.25); box(BLACK, (X, (e0+e1)/2, .80), (1.0, e1-e0, .08)); tint(.88, DARK); [box(COAT, (X+q*.60, (e0+e1)/2, .74), (.10, e1-e0, .50)) for q in (-1, 1)]; h0, h1 = e0+.35, Y-1.50; tint(.95, SLATE); box(CARBON, (X, (h0+h1)/2, 1.30), (1.32, h1-h0, .62)); tint(.95, BRONZE); [box(ALLOY, (X, h0+(h1-h0)*i/3, 1.31), (1.40, .10, .70)) for i in range(4)]
        tint(.8); [box(CON, (X, q, .34), (1.3, .35, .38)) for q in (h0+.2, h1-.2)]; tint(.95, BLUEP); 
        with spot((X-k*.95, e0+.42, .80), 'X'): rev(COAT, [(-.30, 0), (-.30, .19), (.30, .19), (.30, 0)], 18)
        tint(.8); box(CON, (X-k*.98, e0+.42, .38), (.7, .5, .46))
        # The lift: a straight shaft against the tower's back. White panels on its sides, open behind, so the skip shows.
        W, D, top = 1.12, .72, 17.55; block(X, S, 2*W+.40, 2*D+.30, .34); rows = 7; H = (top-.34)/rows; tint(.93, DARK); [box(COAT, (X+u*W, S+v*D, (top+.34)/2), (.18, .18, top-.34)) for u, v in SQUARE]
        for j in range(rows):
            z = .34+H*(j+.5); tint(rnd.uniform(.93, 1.), WHITE); [box(CERAMIC, (X+q*(W+.01), S, z), (.08, 2*D-.18, H-.24)) for q in (-1, 1)]; far() or (tint(.8, STEEL), bar(ALLOY, (X-W, S-D, z-H/2+.2), (X+W, S-D, z+H/2-.2), .08, .06))
        for j in range(rows+1): z = .34+H*j; tint(.95, BRONZE); [box(ALLOY, (X+q*(W+.03), S, z), (.16, 2*D+.22, .17)) for q in (-1, 1)]; box(ALLOY, (X, S+D+.03, z), (2*W+.1, .12, .17)) if j else None
        tint(.85, STEEL); [bar(ALLOY, (X+q*.90, S, .34), (X+q*.90, S, top), .10, .12) for q in (-1, 1)]; [bar(ALLOY, (X+q*(W-.1), y+w/2-.05, z), (X+q*(W-.1), S-D+.02, z), .14, .14) for q in (-1, 1) for z in (z0+.35, 12.8, 16.6)]
        # The electric winder on top: motor, gearbox and drum on a deck, with the control box and a rail.
        tint(.88, DARK); box(COAT, (X, S, top+.08), (2*W+.5, 2*D+.55, .16)); tint(.70, STEEL)
        with spot((X, S, top+.62), 'X'): rev(ALLOY, [(-.34, 0), (-.34, .42), (-.27, .42), (-.27, .31), (.27, .31), (.27, .42), (.34, .42), (.34, 0)], 26)
        tint(.95, ORANGE); box(COAT, (X+.62, S, top+.50), (.42, .62, .70)); tint(1., BLUEP)
        with spot((X-.40, S, top+.62), 'X'): rev(COAT, [(-.72, 0), (-.72, .26), (-.66, .29), (-.10, .29), (-.05, .12), (.06, .12)], 22); near() and [bar(COAT, (.29*math.cos(t), .29*math.sin(t), -.62), (.29*math.cos(t), .29*math.sin(t), -.14), .03, .04) for t in (math.tau*i/12 for i in range(12))]
        tint(.85, DARK); box(COAT, (X-.78, S, top+.25), (.5, .42, .2)); tint(1., WHITE); box(COAT, (X+W+.05, S+.35, top+.55), (.26, .5, .75)); slim_rail([(X+W+.18, S-D, top+.16), (X+W+.18, S+D+.2, top+.16), (X-W-.18, S+D+.2, top+.16), (X-W-.18, S-D, top+.16)], .95, STEEL, ALLOY)
        cable([(X+W+.16, S+.42, top+.2), (X+W+.16, S+.42, .3)], .05)
        o = V((-k, 0, 0)); L = c+o*(w/2+.32); ladder(L+V((0, -.24+.6, 0)), L+V((0, .24+.6, 0)), T, z1+.9, STEEL, ALLOY, o); tint(.8, STEEL); far() or [bar(ALLOY, L+V((0, .6+e, z)), L+V((0, .6+e, z))-o*.34, .05) for e in (-.24, .24) for z in (4.35, 8.2, 10.5, 12.8, 15.1, 17.4)]
        # The smoke, drawn off near the head on the side of the mast, down and out at the back edge.
        X = 7. if k > 0 else 13.; r_ = .70; side = c+V((k*(w/2-.02), .2, 16.25)); duct([side, (X, side.y, 16.25), (X, side.y, s.OUT_Z), (X, 22.6, s.OUT_Z)], r_, 1.05); duct_end((X, 22.6, s.OUT_Z), 'Y', r_, 1.4)
        with spot(side, 'X'): tint(.9, BRONZE); rev(ALLOY, [(k*.02, .98), (k*.02+k*.14, .98), (k*.02+k*.14, .68)] if k > 0 else [(-.16, .68), (-.16, .98), (-.02, .98)], 26)
        for Y_ in (17.4, 21.6): tint(.86, DARK); block(X, Y_, .8, .6, .40); bar(COAT, (X, Y_, .4), (X, Y_, s.OUT_Z-r_-.02), .24, .24); box(COAT, (X, Y_, s.OUT_Z-r_-.02), (1.0, .30, .12))
        for z in (6.5, 11.5): tint(.85, STEEL); far() or bar(ALLOY, (x+k*(w/2-.05), side.y, z if z > 8 else 8.3), (X-k*(r_-.02), side.y, z if z > 8 else 8.3), .16, .16)
    def power(s):
        x0, x1, y0, y1, h = 7.95, 12.05, 17.9, 23.4, 6.6; cx, cy = 10., (y0+y1)/2; block(cx, cy, x1-x0+.24, y1-y0+.5, .45); panel_box((cx, cy, (.45+h)/2), (x1-x0, y1-y0, h-.45), COAT, WHITE, .97, 3, 2, STEEL); tint(.9, DARK); box(COAT, (cx, cy, h+.12), (x1-x0+.20, y1-y0+.35, .24))
        k = 9 if not far() else 4
        for i in range(k): x = x0+.45+(x1-x0-.9)*i/(k-1); tint(rnd.uniform(.86, .96), STEEL); box(COAT, (x, y0-.22, 3.2), (.17 if not far() else .4, .44, 4.4)); near() and box(COAT, (x, y0-.46, 3.2), (.24, .05, 4.5))
        tint(.8, STEEL); [bar(ALLOY, (x0+.25, y0-.25, z), (x1-.25, y0-.25, z), .15, .15) for z in (1.0, 5.45)]
        for x, y in s.FANS: fan_case(x, y, h+.24, .84, .75)
        tint(.95, DARK); box(COAT, (11., 23.70, 1.05), (1.2, .58, 1.5)); tint(1., SAFETY); box(COAT, (11., 23.996, 1.25), (.26, .008, .26)); lit(TEAL, lambda m: box(m, (11., 23.995, 1.62), (.8, .008, .05)))
        if not far():
            tint(.6, SLATE); box(COAT, (9., y1+.02, 4.5), (1.4, .05, 2.6)); tint(.9, SLATE); [box(COAT, (9., y1+.06, 3.4+.32*i), (1.32, .07, .15)) for i in range(8)]; tint(.80, STEEL); box(ALLOY, (9., y1+.03, 1.7), (1.1, .07, 2.4))
        for i in (-1, 0, 1): # Three pairs of cables to the collar under the mast's head.
            x = 10+i*.9; tint(.75, 'a86a4c'); 
            with spot((x, y0-.02, 6.0), 'Y'): rev(CERAMIC, [(-.50, 0), (-.50, .13), (-.40, .20), (-.30, .13), (-.20, .20), (-.10, .13), (0, .16)], 14)
            for e in ((-.12, .12) if not far() else (0,)): cable(sag((x+e, y0-.48, 6.0), (10+i*.50+e, 13.98, 8.62), .85, 6), .085)
        cabinets(9.0, 16.35, 3, WHITE)
    def mast(s):
        """The column between the shells. Current reaches the copper rails on top through the collar."""
        with here(*s.MAST):
            tint(.86); rev(CON, [(T, 1.55), (.62, 1.50), (.62, 0)], 36); tint(.8, STEEL); rev(ALLOY, [(.60, 1.20), (.78, 1.20), (.78, .8)], 32); near() and bolts(.80, 1.05, 14, .09); wall(.86, .78, 8.05, 6, 4, CERAMIC, WHITE, None, STEEL, 1., .05); [ring(z, .86, .14, .08) for z in (.86, 2.6, 4.42, 6.23, 7.98)]
            shell([(8.05, .92), (8.95, .92)], SLATE, 32, .9, COAT, .1); tint(.95, COPPER); [hoop(z, .93, .10, .05, ALLOY, 32) for z in (8.30, 8.62, 8.92)]
            for a in (-math.pi/2,): lit(TEAL, lambda m: box(m, (.905*math.cos(a), .905*math.sin(a), 4.9), (.16, .05, 3.4)))
            far() or [box(COAT, (-.30, -.90, 4.9), (.04, .05, 3.5)) for _ in (0,)]
            q = V((-.87, .35, 0)).normalized(); e = V((-q.y, q.x, 0))*.22; ladder(q*1.22-e, q*1.22+e, .62, 8.9, STEEL, ALLOY, q); tint(.8, STEEL); far() or [bar(ALLOY, q*1.22+e*u+UP*z, q*.85+e*u+UP*z, .05) for u in (-1, 1) for z in (2.6, 4.42, 6.23, 8.5)]
    def head(s):
        """A deck on the mast with six guide posts, three toward each shell; the arms slide on their copper rails."""
        with here(*s.MAST):
            tint(.85, STEEL); rev(ALLOY, [(8.98, .90), (9.14, 2.05), (9.36, 2.05), (9.36, 0)], 40); tint(.9, BRONZE); hoop(9.25, 2.06, .12, .05, ALLOY, 40); tint(1., WHITE); shell([(9.34, .46), (15.45, .46)], WHITE, 28, 1., CERAMIC, .1); tint(.9, BRONZE); rev(ALLOY, [(15.35, .56), (15.62, .56), (15.70, .44), (15.70, 0)], 28)
            for a in (s.TURN, -math.pi-s.TURN):
                for d, _, z, o in s.ARMS:
                    p = s.out(o, d, a); tint(.90, DARK); box(COAT, (p.x, p.y, 12.33), (.30, .30, 5.94), a); b = s.out(o-.17, d, a); tint(1., COPPER); box(ALLOY, (b.x, b.y, 12.35), (.05, .16, 5.6), a); tint(.6); box(IRON, (p.x, p.y, 9.40), (.46, .46, .08), a); tint(.85, STEEL); bar(ALLOY, (0, 0, 15.0), (p.x, p.y, 15.0), .20, .24)
    def arm(s, i):
        d, o, z, post = s.ARMS[i % 3]; a = s.TURN if i < 3 else -math.pi-s.TURN; P = lambda along, side=0.: s.out(along, d+side, a); L0, L1 = post+.30, s.REACH+o-.36; c = P((L0+L1)/2)
        tint(1., COPPER); [box(ALLOY, (*P((L0+L1)/2, q*.14).xy, z), (L1-L0, .09, .44), a) for q in (-1, 1)]; [box(ALLOY, (c.x, c.y, z+q*.19), (L1-L0, .24, .05), a) for q in (-1, 1)]; tint(.8, COPPER); far() or [box(ALLOY, (*P(L0+(L1-L0)*t).xy, z), (.10, .40, .52), a) for t in (.2, .5, .8)]
        h = P(s.REACH+o); tint(.72, STEEL); box(ALLOY, (h.x, h.y, z), (.84, .82, .52), a); tint(.95, ORANGE); e = P(s.REACH+o+.47); box(COAT, (e.x, e.y, z), (.12, .34, .30), a)
        b = P(post); tint(.92, STEEL); [box(ALLOY, (*P(post+q*.25).xy, z), (.16, .60, 1.0), a) for q in (-1, 1)]; [box(ALLOY, (*P(post, q*.25).xy, z), (.40, .12, 1.0), a) for q in (-1, 1)]
        with here(h.x, h.y): electrode(8.62, z+1.9, .29)
    def robot(s):
        """A six-jointed arm that samples the metal and clears the spouts; its reach stays under the shells' rims and clear of them."""
        def joint(p, r, w, hue=ORANGE):
            with spot(p, 'X'): tint(.95, hue); rev(COAT, [(-w, 0), (-w, r*.8), (-w+.05, r), (w-.05, r), (w, r*.8), (w, 0)], 20); tint(.6, DARK); near() and [rev(COAT, [(q*(w+.02), 0), (q*(w+.02), r*.5), (q*w, r*.5)][::q], 14) for q in (-1, 1)]
        tint(.8, DARK); rev(COAT, [(0, .46), (.16, .46), (.16, .36), (.42, .34), (.42, 0)], 24); a, b, c, e = V((0, 0, .72)), V((0, .42, 2.0)), V((0, -.98, 2.32)), V((0, -1.35, 1.75)); tint(.95, ORANGE); box(COAT, (0, .02, .58), (.54, .56, .36)); joint(a, .30, .32); tint(.95, ORANGE); bar(COAT, a, b, .34, .30); joint(b, .25, .28); tint(.95, ORANGE); bar(COAT, b, c, .24, .26); joint(c, .17, .18); tint(.85, STEEL); bar(ALLOY, c, e, .16, .16); f = e+V((0, -.42, -.62)); bar(ALLOY, e, f, .06); cable([V((.20, .1, .5)), V((.30, .45, 1.2)), V((.24, .30, 2.2)), V((.18, -.5, 2.42)), V((.12, -.9, 2.4))], .04)
    def services(s):
        block(10.05, 5.55, 1.15, 1.15, 1.25)
        # Air from the east edge to the back of one shell, and round the front to the other.
        with spot((19.45, 11., 1.05), 'X'): inlet(.17, .55)
        z = .42; tint(.95, BLUEP); X = 19.15; e = 15.25+math.sqrt(s.R**2-2.6**2); tube(COAT, [(19.5, 11, 1.05), (X, 11, 1.05), (X, 11, 5.3), (e-.1, 11, 5.3)], .15, 14, .35); tube(COAT, [(X, 11, 1.05), (X, 10.3, 1.05), (X, 10.3, z), (X, 4.25, z), (8.98, 4.25, z), (8.98, 6.5, z), (8.98, 6.5, 5.3), (4.75+math.sqrt(s.R**2-1.9**2)-.1, 6.5, 5.3)], .12, 14, .28)
        tint(.75); far() or [box(CON, (X, y, .21), (.36, .28, .14)) for y in (9.4, 7.2, 5.0)]; far() or [box(CON, (x, 4.25, .21), (.28, .36, .14)) for x in (17.6, 13., 10.8)]
        for p in ((e+.02, 11, 5.3), (4.75+math.sqrt(s.R**2-1.9**2)+.02, 6.5, 5.3)):
            with spot(p, 'X'): tint(.9, BRONZE); rev(ALLOY, [(-.12, .30), (.08, .30), (.08, .13)], 18)
        # Cooling water: two pumps for each shell, behind it.
        for x, X in ((5.2, 5.85), (14.8, 14.15)):
            q = 1 if x < 10 else -1; sc = s.LEFT if q > 0 else s.RIGHT
            for i, hue in enumerate((BLUEP, REDP)): y = 18.2+1.3*i; pump(x, y, BLUEP); z = 3.2+.42*i; ye = sc[1]+math.sqrt(s.R**2-(X-sc[0])**2); tint(1., hue); tube(COAT, [(x-.33, y, 1.0), (x-.33, y, z), (X, y, z), (X, ye+.42, z), (X, ye+.42, 4.85+.35*i), (X, ye-.1, 4.85+.35*i)], .10, 12, .24)
            tint(1., SAFETY); [bar(COAT, (X+q*.0, y, T), (X+q*.0, y, 3.08), .10) for y in (13.4, 16.8)]; [box(COAT, (X, y, 3.06), (.34, .12, .08)) for y in (13.4, 16.8)]
    def front(s):
        trough(4.05, 19.98, FLOW, w=.92, hue=STEEL, m=ALLOY)
        for a, b in ((6.05, 13.95), (16.55, 19.35)): # Lids keep the heat in wherever no metal falls.
            k = round((b-a)/1.55)
            for i in range(k): p, q = a+(b-a)*i/k+.02, a+(b-a)*(i+1)/k-.02; tint(rnd.uniform(.88, 1.), SLATE); g.hexa(CARBON, [V((x, FLOW+y, z)) for z, y_ in ((1.12, .68), (1.34, .40)) for x, y in ((p, -y_), (q, -y_), (q, y_), (p, y_))]); tint(.95, BRONZE); far() or box(ALLOY, ((p+q)/2, FLOW, 1.38), (.44, .07, .07))
        cabin(.5, 3.5, .5, 4.0, 3.75, WHITE, WHITE, CERAMIC, .62); lit(TEAL, lambda m: [box(m, (2., y, 3.62), (3.10, .03, .07)) for y in (.47, 4.03)]+[box(m, (x, 2.25, 3.62), (.03, 3.6, .07)) for x in (.47,)])
        slim_rail([(x, 1.55, T) for x in (4.4, 6.4, 8.4, 10.4, 12.4, 14.4, 16.4, 18.4, 19.7)], hue=STEEL, m=ALLOY); signal(4.35, .95)
    def skip(s):
        """A steel tub on rollers between the guide rails, heaped with scrap; its side toward the belt is low, so that the belt can tip into it."""
        tint(.95, ORANGE); [box(COAT, c, z) for c, z in (((0, 0, .04), (1.44, 1.0, .08)), ((-.70, 0, .52), (.06, 1.0, 1.0)), ((.70, 0, .52), (.06, 1.0, 1.0)), ((0, -.48, .52), (1.44, .06, 1.0)), ((0, .48, .20), (1.44, .06, .36)))]; tint(.7, STEEL); [box(ALLOY, (q*.80, 0, z), (.16, .26, .22)) for q in (-1, 1) for z in (.2, 1.25)]; [bar(ALLOY, (q*.72, 0, .9), (q*.72, 0, 1.62), .10, .08) for q in (-1, 1)]; bar(ALLOY, (-.76, 0, 1.62), (.76, 0, 1.62), .14, .12); r = random.Random(8); tint(.4); box(RUST, (0, -.08, .32), (1.34, .76, .46))
        for _ in range(26 if near() else 8 if not far() else 3):
            with placed(Matrix.Translation(V((r.uniform(-.5, .5), r.uniform(-.34, .24), .58+r.uniform(0, .20)))) @ Matrix.Rotation(r.uniform(0, 6.2), 4, 'Z') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'X')): tint(r.uniform(.6, 1.), r.choice(('8d9598', '7e4a3e', '6d7477'))); box(ALLOY, (0, 0, 0), (r.uniform(.2, .55), r.uniform(.12, .3), r.uniform(.03, .09)))
    def fixed(s):
        d = [near_to((x-10, y-12), r) for (x, y), r in ((s.LEFT, 5.2), (s.RIGHT, 5.2), ((12., FLOW), 5.), ((3., 22.), 2.6), ((17., 22.), 2.6))]; slab_new(lambda x, y: .32*max(f(x, y) for f in d), 9)
        with placed(PLOT_AT):
            s.shell_(s.LEFT, False); s.shell_(s.RIGHT, True); [s.tower(*t) for t in s.TOWERS]; s.power(); s.mast(); s.head(); s.services(); s.front()
    def parts(s):
        P = [('Steel', None, Matrix.Identity(4), s.fixed), ('ArcRobot', None, at(10.05, 5.55, 1.25), s.robot)]
        P += [(f'ArcElectrode{i}', None, at(*s.MAST), lambda i=i: s.arm(i)) for i in range(6)]+[(f'ArcFan{i}', None, at(x, y, 6.84+.46), lambda: blades(.78)) for i, (x, y) in enumerate(s.FANS)]
        for n, x in (('A', 17.), ('B', 3.)): P += [('ArcSkip'+n, None, at(x, s.SHAFT, .36), s.skip), ('ArcRope'+n, None, at(x, s.SHAFT, 17.62), lambda: (tint(.35), [bar(BLACK, (q*.10, 0, -1.), (q*.10, 0, 0), .035) for q in (-1, 1)]))]
        def glow(right):
            for p in s.holes(right):
                with here(p.x, p.y): rev(MELT, [(s.TOP+.10, .45), (s.TOP+.13, .42), (s.TOP+.13, .36), (s.TOP+.03, .36), (s.TOP+.03, 0)], 22)
        for n, c, right in (('A', s.RIGHT, True), ('B', s.LEFT, False)):
            P += [('ArcGlow'+n, None, at(*c), lambda right=right: glow(right)), ('ArcStream'+n, None, at(*c), lambda c=c: (stream(0, -s.R-.62, FLOW-c[1], 3.42, .84), box(MELT, (0, -s.R-.10, 3.385), (.80, 1.06, .07))))]
        return P+[('ArcPool', None, at(0, 0), lambda: pool(4.3, 19.96, FLOW, .86, .92))]
    def marks(s): return {'Port_ore': (-7, 12, .8), 'Port_ore_2': (7, 12, .8), 'Port_air': (10, -1, 1.05), 'Port_exhaust': (-3, 12, s.OUT_Z), 'Port_exhaust_2': (3, 12, s.OUT_Z), 'Port_electricity_in': (1, 12, 1.05), 'Port_molten_iron': (10, FLOW-12, .8)}
    top = 19.6
