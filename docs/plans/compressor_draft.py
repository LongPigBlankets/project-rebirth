"""Draft of the Compressor, grades 2 to 4, on the 12 x 18 m of grade 1 (which exists: a rocking girder and two leather bellows).
The great wheel names it at every grade: an open flywheel with belts, then two rows of pistons with the wheel cased, then turbo stages on fast motors of their own, with the wheel in a vacuum case as a store of power.

    blender -b --factory-startup --python docs/plans/compressor_draft.py -- g2 OUT_FOLDER [front] [back] [plain]
    python3 docs/plans/compressor_draft.py sheet OUT_FOLDER
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/compressor"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1040, 1300; o = Image.new("RGB", (W*4, H*2+330), PAPER); d = ImageDraw.Draw(o); IMG = Image.open(D/"g1.jpg").convert("RGB")
    d.text((40, 26), "Compressor: grades 2 to 4 beside the grade 1 of the game", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale on the same 12 x 18 m. The great wheel names the machine at every grade.", font=F(34), fill=GREY)
    for i, (head, a, b, tags) in enumerate(TEXT):
        g = f"g{i+1}"; X = W*i
        if i: im, bk = (Image.open(D/f"{q}_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS) for q in ("front", "back")); m = {q: seen(v) for q, v in POINTS[i].items()}; (D/f"plain_{g}.png").exists() and shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        else: w = IMG.size[0]//2; im, bk = (IMG.crop((w*k+4, 62, w*k+w-10, IMG.size[1])).resize((W, H), Image.LANCZOS) for k in (0, 1))
        o.paste(im, (X, 160)); o.paste(bk, (X, H+330))
        for q, (t, x, y) in tags.items():
            p = (X+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(26, 1))+24; x += X; y += 160; d.line((*p, x if x > p[0] else min(p[0], x+w), y+21), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+42), 7, fill=INK); d.text((x+12, y+6), t, font=F(26, 1), fill="white")
        d.text((X+40, H+176), head, font=F(42, 1), fill=INK); [d.text((X+40, H+230+42*j), t, font=F(32), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+270), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+330), fill=PAPER, width=8)
    o.resize((o.size[0]*3//5, o.size[1]*3//5), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


def seen(p, aim=(6, 9, 8.), scale=27., d=(.62, -1., .60), w=1040, h=1300):
    """Where a point of the plot falls in the front picture, as shares of its width and height."""
    k = sum(q*q for q in d)**.5; n = [q/k for q in d]; c = (n[0]**2+n[1]**2)**.5; R = (-n[1]/c, n[0]/c, 0); T = (n[1]*R[2]-n[2]*R[1], n[2]*R[0]-n[0]*R[2], n[0]*R[1]-n[1]*R[0]); v = [a-b for a, b in zip(p, aim)]
    return .5+sum(a*b for a, b in zip(v, R))/(scale*w/h), .5+sum(a*b for a, b in zip(v, T))/scale


POINTS = (dict(), dict(wheel=(6., 4.5, 5.2), motor=(1.4, 2.4, 1.6), low=(2., 7.6, 3.6), high=(10.2, 7.6, 3.2), inter=(4., 7.6, 7.1), tank=(10.6, 13.4, 8.6), dry=(10.6, 1.1, 2.8), fans=(2.2, 13.1, 13.3), stack=(2.6, 12.2, 10.6)),
          dict(wheel=(5.2, 4.3, 4.6), motor=(1.4, 2.5, 1.8), low=(10.2, 10.4, 3.4), inter=(3.4, 7.3, 7.4), tank=(10.6, 14.1, 8.), co2=(7.6, 1.4, 1.8), fans=(2.2, 13.1, 15.1), stack=(2.6, 12.2, 12.)),
          dict(wheel=(5.2, 4.2, 4.6), low=(9.6, 6.6, 3.9), inter=(3.4, 5.7, 7.4), tank=(10.6, 13.5, 8.), co2=(7.6, 1.4, 1.8), fans=(2.2, 13.1, 16.9), stack=(3., 12.2, 13.)))
TEXT = (("G1, Tech Level 2 (in the game)", "A girder rocks on a line shaft and squeezes", "two leather bellows in turn", {}),
        ("G2, Tech Level 3", "An electric motor turns a 5 m flywheel by belts for a large", "and a small piston; the hot air goes up the funnel", dict(fans=("four large fans", 20, 40), stack=("cooling funnel", 20, 200), inter=("cooler over the pistons", 20, 420), low=("large piston", 20, 640), wheel=("flywheel", 20, 780), motor=("motor and belts", 20, 1180), tank=("air tank", 860, 240), high=("small piston", 800, 1130), dry=("air dryers", 830, 1210))),
        ("G3, Tech Level 4", "Four pistons in two rows, the wheel in a closed case.", "Adds the CO2 line for supercritical CO2", dict(fans=("four large fans", 20, 40), stack=("cooling funnel", 20, 200), inter=("two coolers", 20, 480), wheel=("wheel behind glass", 20, 700), motor=("closed belt drive", 20, 1180), tank=("air tank", 860, 240), low=("+ second row of pistons", 660, 1120), co2=("+ CO2 line", 560, 1210))),
        ("G4, Tech Level 5", "Four turbo stages on two fast motors replace the pistons. The", "wheel spins in a vacuum and stores power. Runs without people", dict(fans=("four large fans", 20, 40), stack=("cooling funnel", 20, 200), inter=("two coolers", 20, 500), wheel=("power wheel behind glass", 20, 720), tank=("twin air towers", 780, 220), low=("+ four turbo stages", 730, 1120), co2=("CO2 line", 560, 1210))))
if "sheet" in sys.argv: sheet(Path(sys.argv[-1])); sys.exit()
R_ = (HERE/"contactor_rain_draft.py").read_text(); exec(R_[R_.index("\nOLD = "):R_.index("\ndef g1():")])      # shapes and paints of the Contactor's draft
E = V((1, 0, 0)); Nn = V((0, 1, 0)); BELT = mat("belt", "2b2a28", .8); GLASS = paint("window", "b9cdd1", .05, .1, (.6, .75, .8), .05, .28); LAMP = paint("lamp behind glass", "e9dfc0", .5, 0, (1, .85, .55), .5)


def lathe(o, ax, prof, m, n=64):
    """A turned part: prof lists (distance along the axis, radius)."""
    o, ax = V(o), V(ax).normalized(); s = ax.cross(U if abs(ax.z) < .9 else E).normalized(); t = ax.cross(s); k = len(prof)
    return mesh([o+ax*a+(s*math.cos(math.tau*i/n)+t*math.sin(math.tau*i/n))*max(r, .001) for a, r in prof for i in range(n)], [(j*n+i, j*n+(i+1) % n, j*n+n+(i+1) % n, j*n+n+i) for j in range(k-1) for i in range(n)], m)
def wheel(c, R, w, m, rim, spokes=8, deep=.36):
    """The flywheel: a heavy rim, tapered spokes, a hub; its shaft runs north."""
    lathe(c, Nn, [(-w/2, R-deep), (-w/2, R-.05), (-w/2+.05, R), (w/2-.05, R), (w/2, R-.05), (w/2, R-deep), (-w/2, R-deep)], m, 96); lathe(c, Nn, [(-w/2-.03, R-.13), (-w/2-.03, R-.03)], rim, 96); lathe(c, Nn, [(-w/2-.03, R-.13), (-w/2, R-.13)], rim, 96)
    lathe(c, Nn, [(-w/2-.12, 0), (-w/2-.12, .3), (-w/2-.02, .5), (w/2+.02, .5), (w/2+.1, 0)], m, 48); lathe(c, Nn, [(-w/2-.3, 0), (-w/2-.3, .17), (-w/2-.1, .17)], rim, 32)
    for i in range(spokes):
        a = math.tau*(i+.5)/spokes; u = V((math.cos(a), 0, math.sin(a))); s = V((-u.z, 0, u.x)); p, q = V(c)+u*.4, V(c)+u*(R-deep+.04); mesh([b+s*(i_*k)+Nn*(j_*h) for b, k, h in ((p, .2, w*.36), (q, .13, w*.3)) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
def belts(c, R, p, r, n, y):
    """n belts from the wheel's rim to the small pulley, on the true tangents."""
    c, p = V(c), V(p); v = p-c; v.y = 0; L = v.length; u = v/L; w = V((-u.z, 0, u.x)); k = (R-r)/L; h = math.sqrt(1-k*k)
    for s in (1, -1):
        d = u*k+w*(s*h); a, b = c+d*(R+.03), p+d*(r+.03); [bar((a.x, y+.13*(j-(n-1)/2), a.z), (b.x, y+.13*(j-(n-1)/2), b.z), .1, .06, BELT) for j in range(n)]
    [lathe((c.x, y+.13*(j-(n-1)/2)-.05, c.z), Nn, [(0, R), (0, R+.06), (.1, R+.06), (.1, R)], BELT, 96) for j in range(n)]
def cylinder(x0, x1, y, z, r, m, trim, valves=1):
    """A piston cylinder lying along x, x0 at the crankcase end, x1 its closed outer end."""
    s = 1 if x1 > x0 else -1; L = abs(x1-x0); lathe((x0, y, z), E*s, [(0, 0), (0, r*1.16), (.16, r*1.16), (.16, r*.96), (.34, r*.96), (.36, r*1.06), (L-.62, r*1.06), (L-.6, r*.96), (L-.46, r*.96), (L-.46, r*1.16), (L-.28, r*1.16), (L-.28, r*.9), (L-.06, r*.72), (L, r*.4), (L, 0)], m, 72)
    [lathe((x0, y, z), E*s, [(a, r*1.06), (a, r*1.09), (a+.08, r*1.09), (a+.08, r*1.06)], trim, 72) for a in (.62, L*.5-.14, L-.95)]
    for q in (.16, L-.46):
        for i in range(20): a = math.tau*i/20; c_ = V((x0+s*q, y+r*1.07*math.cos(a), z+r*1.07*math.sin(a))); tube([c_-E*(.24*s), c_+E*(.04*s) if q < 1 else c_+E*(.24*s)], .035, STEEL) if q > 1 else None
    for a in ((40, 140) if valves else ()):
        u = V((0, math.cos(math.radians(a)), math.sin(math.radians(a))))
        for d in (.78, L-1.05): c_ = V((x0+s*d, y, z)); tube([c_+u*(r*.9), c_+u*(r*1.06+.2)], r*.2, trim); tube([c_+u*(r*1.06+.2), c_+u*(r*1.06+.28)], r*.25, STEEL)
def yoke(x0, x1, y, z, r, m):
    """Between crankcase and cylinder: four round stays, and the bright piston rod with its crosshead in the open."""
    [tube([(x0, y+r*i, z+r*j), (x1, y+r*i, z+r*j)], .13, m) for i in (-1, 1) for j in (-1, 1)]; tube([(x0, y, z), (x1, y, z)], .13, INOX); xm = x0+(x1-x0)*.42; box(xm-.2, xm+.2, y-.32, y+.32, z-.3, z+.3, STEEL); box(min(x0, x1), max(x0, x1), y-.5, y+.5, z-r-.32, z-r-.2, m)
def drum(a, b, r, m, end, head=.34):
    """A lying shell with a flanged flat head at each end."""
    a, b = V(a), V(b); u = (b-a).normalized(); L = (b-a).length; lathe(a, u, [(0, 0), (0, r*.93), (.05, r), (head, r), (head, r*1.13), (head+.2, r*1.13), (head+.2, r), (L-head-.2, r), (L-head-.2, r*1.13), (L-head, r*1.13), (L-head, r), (L-.05, r), (L, r*.93), (L, 0)], m, 72); [lathe(a, u, [(q, r*1.02), (q, r*1.16), (q+.05, r*1.16), (q+.05, r*1.02)], end, 72) for q in (head+.075, L-head-.125)]
def foot(x, y, z, w, d, m): box(x-w, x+w, y-d, y+d, .25, z, m); box(x-w-.12, x+w+.12, y-d-.12, y+d+.12, .25, .5, CONC)
def house(x0, x1, y0, y1, zt, m, trim, k=.12, bay=2):
    """The intake: a louvred house that draws air from three sides through filters."""
    loft(x0, x1, y0, y1, k, [(.25, 0), (zt-.35, 0), (zt-.35, -.16), (zt-.12, -.16), (zt, .1)], m); loft(x0-.03, x1+.03, y0-.03, y1+.03, k, [(.25, 0), (.6, 0)], trim)
    for a0, a1, p, ax, s in ((y0, y1, x0, 0, -1), (x0, x1, y1, 1, 1)):
        n = max(1, round((a1-a0)/1.7)); w = (a1-a0-2*max(.25, k))/n
        for i in range(n):
            a = a0+max(.25, k)+w*i+.1; b = a+w-.2; P_ = (lambda q, d, z: (p+s*d, q, z)) if ax == 0 else (lambda q, d, z: (q, p+s*d, z)); v = [P_(q, d, z) for d in (-.1, .03) for z in (1., zt-.75) for q in (a, b)]; mesh(v, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], DARK)
            [mesh([P_(a, .16, z), P_(b, .16, z), P_(b, .02, z+.17), P_(a, .02, z+.17)], [(0, 1, 2, 3), (3, 2, 1, 0)], trim) for z in [1.05+.25*k_ for k_ in range(int((zt-2.05)/.25)+1)]]
def corners(x0, x1, y0, y1, k): return [(x0+k, y0), (x1-k, y0), (x1, y0+k), (x1, y1-k), (x1-k, y1), (x0+k, y1), (x0, y1-k), (x0, y0+k)]
def bigfan(x, y, z, R, m, blade, guard):
    """A large fan level with the rim, seen from above: collar, dark well, seven twisted blades, hub, a light wire guard."""
    revolve((x, y), [(z-.58, R), (z+.1, R), (z+.1, R+.13), (z-.64, R+.13)], m, 72); revolve((x, y), [(z-.58, R), (z-.58, 0)], DARK, 48); revolve((x, y), [(z-.3, .36), (z-.06, .36), (z+.02, .22), (z+.02, 0)], guard, 40)
    for i in range(7):
        a = math.tau*i/7; u = V((math.cos(a), math.sin(a), 0)); w = V((-u.y, u.x, 0)); o = V((x, y, z)); q = [o+u*r_+w*t+U*d for r_, t, d in ((.3, -.13, -.28), (R-.05, -.36, -.26), (R-.05, .36, -.04), (.3, .15, -.1))]; mesh(q, [(0, 1, 2, 3)], blade)
    [ring((x, y), r_, r_+.03, z+.1, guard, .03) for r_ in (R*.45, R*.75)]; [tube([(x, y, z+.1), (x+(R+.05)*math.cos(a), y+(R+.05)*math.sin(a), z+.1)], .022, guard) for a in [math.tau*i/6+.3 for i in range(6)]]
def fantower(x0, x1, y0, y1, zb, zf, zt, R, m, trim, k, blade, top, rl=YEL, skin=None):
    """Intake below, cooler above: outside air is drawn through the louvres into the pistons; four large fans in the mouth of a widening funnel draw air through finned walls on all sides and throw it out at the top."""
    house(x0, x1, y0, y1, zb, m, trim, k); X0, X1, Y0, Y1 = x0+.65, x1-.65, y0+.6, y1-.6; zc = (zb+zf)/2+.05; fence([*corners(x0+.12, x1-.12, y0+.12, y1-.12, k), corners(x0+.12, x1-.12, y0+.12, y1-.12, k)[0]], zb+.05, rl)
    loft(X0, X1, Y0, Y1, k, [(zb, 0), (zf, 0)], m); loft(X0-.05, X1+.05, Y0-.05, Y1+.05, k, [(zb, 0), (zb+.18, 0)], trim); loft(X0-.07, X1+.07, Y0-.07, Y1+.07, k, [(zf-.16, 0), (zf+.12, 0)], trim)
    for y, q in ((Y0, -1), (Y1, 1)): a, b = X0+max(.2, k), X1-max(.2, k); box(a, b, min(y, y+q*.07), max(y, y+q*.07), zb+.35, zf-.3, DARK); [box(a, b, min(y, y+q*.13), max(y, y+q*.13), z, z+.05, STEEL if G > 2 else FR) for z in [zb+.42+.17*i for i in range(int((zf-zb-.75)/.17))]]; [box(a+(b-a)*j/3-.08, a+(b-a)*j/3+.08, min(y, y+q*.16), max(y, y+q*.16), zb+.35, zf-.3, trim) for j in (1, 2)]
    for x, q in ((X0, -1), (X1, 1)): a, b = Y0+max(.2, k), Y1-max(.2, k); box(min(x, x+q*.07), max(x, x+q*.07), a, b, zb+.35, zf-.3, DARK); [box(min(x, x+q*.13), max(x, x+q*.13), a, b, z, z+.05, STEEL if G > 2 else FR) for z in [zb+.42+.17*i for i in range(int((zf-zb-.75)/.17))]]; box(min(x, x+q*.16), max(x, x+q*.16), (a+b)/2-.08, (a+b)/2+.08, zb+.35, zf-.3, trim)
    A0, A1 = corners(X0, X1, Y0, Y1, k), corners(*top, k*1.4); t = .1; I0, I1 = corners(X0+t, X1-t, Y0+t, Y1-t, k), corners(top[0]+t, top[1]-t, top[2]+t, top[3]-t, k*1.4); z0 = zf+.12
    mesh([(*p, z) for P, z in ((A0, z0), (A1, zt), (I1, zt), (I0, z0)) for p in P], [(8*j+i, 8*j+(i+1) % 8, 8*j+8+(i+1) % 8, 8*j+8+i) for j in range(3) for i in range(8)], skin or m); mesh([(*p, z0+.05) for p in I0], [tuple(range(8))], DARK)
    f = lambda q, P=0: [(a[0]+(b[0]-a[0])*q+.0, a[1]+(b[1]-a[1])*q) for a, b in zip(A0, A1)]; big = lambda P, d: [(x+d*(1 if x > (X0+X1)/2 else -1), y+d*(1 if y > (Y0+Y1)/2 else -1)) for x, y in P]
    for q, h in ((.33, .1), (.66, .1), (1., .22)): P = big(f(q), .05); z = z0+(zt-z0)*q; [bar((*P[i], z-h/2), (*P[(i+1) % 8], z-h/2), .12, h, trim) for i in range(8)]
    for i in range(8):
        a, b = big(A0, .03)[i], big(A1, .03)[i]; bar((*a, z0), (*b, zt-.1), .12, .12, trim)
        if i % 2 == 0: c0, c1 = big(A0, .03)[(i+1) % 8], big(A1, .03)[(i+1) % 8]; n = 3 if i in (0, 4) else 2; [bar((a[0]+(c0[0]-a[0])*j/n, a[1]+(c0[1]-a[1])*j/n, z0), (b[0]+(c1[0]-b[0])*j/n, b[1]+(c1[1]-b[1])*j/n, zt-.1), .08, .1, trim) for j in range(1, n)]
    zr = zt+.02; mesh([(*p, zr-.62) for p in I1], [tuple(range(8))], DARK if G < 4 else BRUSH); w, g = top[1]-top[0], top[3]-top[2]; [bigfan(top[0]+w*a, top[2]+g*b, zr, R, trim, blade, STEEL) for a in (.26, .74) for b in (.265, .735)]
def crank(y0, y1, zt, m, trim, rows, x0=4.6, x1=7.4):
    """The crankcase: a cast body with round inspection covers, and a railed deck on top."""
    loft(x0-.25, x1+.25, y0-.05, y1+.1, .1, [(.25, 0), (.7, 0), (.7, .2)], CONC); loft(x0, x1, y0, y1, .3, [(.7, -.1), (1., -.1), (1.05, 0), (zt-.45, 0), (zt-.1, .3), (zt, .32)], m)
    for y in rows:
        for x, s in ((x0, -1), (x1, 1)): lathe((x, y, ZC), E*s, [(-.1, 1.12), (.14, 1.12), (.14, 0)], trim, 48); [tube([(x+s*.14, y+.98*math.cos(a), ZC+.98*math.sin(a)), (x+s*.2, y+.98*math.cos(a), ZC+.98*math.sin(a))], .045, STEEL) for a in [math.tau*i/14 for i in range(14)]]
    [lathe((x, y1, 2.2), Nn, [(-.05, .42), (.08, .42), (.08, 0)], trim, 32) for x in (x0+.75, x1-.75)]
def seat(x, y, z, r, m, zt): box(x-.16, x+.16, y-r*.8, y+r*.8, zt, z-r*.55, m); box(x-.2, x+.2, y-r*.95, y+r*.95, z-r*.62, z-r*.45, m)
def switch(m, trim): loft(.02, .85 if G < 4 else .66, 6.35, 7.65, .06, [(.25, 0), (2.3, 0)], m); box(.0, .1, 6.8, 7.2, 1.1, 1.5, YEL); G < 4 and [box(.84, .88, y, y+.5, .55, 2.05, trim) for y in (6.45, 6.95)]
def dryers(P, r, z1, m, trim, bank):
    """Twin bottles that take the last water out of the air; the valves between them lead to the east edge."""
    for x, y in P: revolve((x, y), [(.95, .2), (1.05, r*.7), (1.3, r), (z1, r)]+dome(z1, r, .5)[1:], m, 48); [tube([at((x, y), r-.08, a, .25), at((x, y), r-.08, a, 1.45)], .05, FR) for a in (.8, 2.36, 3.93, 5.5)]; band((x, y), r, z1-.5, .1, trim); tube([(x, y, z1+r*.45), (x, y, z1+r*.5+.3)], .1, INOX)
    (xa, ya), (xb, yb) = P; zt = z1+r*.5+.28; tube([(xa, ya, zt), (xb, yb, zt)], .1, INOX); tube([(xa, ya, .7), (xb, yb, .7)], .13, INOX); [tube([(xa, y, zt-.16), (xa, y, zt+.16)], .15, bank) for y in (ya+.5*(yb-ya)-.35, ya+.5*(yb-ya)+.35)]

def oilset(x0, x1, y0, y1, m, trim, mm): body(x0, x1, y0, y1, .3, 1.15, m, .06); box(x0-.04, x1+.04, y0-.04, y1+.04, .25, .4, trim); tube([(x0+.35, (y0+y1)/2, 1.15), (x0+.35, (y0+y1)/2, 1.95)], .2, mm); tube([(x0+.95, (y0+y1)/2, 1.15), (x0+.95, (y0+y1)/2, 1.75)], .13, INOX); tube([(x0+1.35, (y0+y1)/2, 1.15), (x0+1.35, (y0+y1)/2, 1.75)], .13, INOX)
def roof(x0, x1, y0, y1, z, trim): fence([(x0+.15, y0+.15), (x1-.15, y0+.15), (x1-.15, y1-.15), (x0+.15, y1-.15), (x0+.15, y0+.15)], z+.08, YEL); box(x0+1., x0+2., y0+2.6, y0+3.6, z+.05, z+.3, trim); steps(x1+.12, y0+.9, .25, z+1.1, (1, 0))
def cased(c, R, p, r, y0, y1, m, trim, win=1.95):
    """The wheel and its belts in one closed case, with a round pane as large as the case allows; the wheel turns behind it."""
    lathe((c[0], y0, c[2]), Nn, [(.1, win), (0, win+.06), (0, R-.16), (.16, R), (y1-y0, R), (y1-y0, 0)], m, 96); lathe((c[0], y0, c[2]), Nn, [(-.05, win-.04), (-.05, win+.16), (.02, win+.16)], trim, 96); lathe((c[0], y0+.03, c[2]), Nn, [(0, 0), (0, win)], GLASS, 96); lathe((c[0], y1-.06, c[2]), Nn, [(0, 0), (0, R-.1)], DARK, 64)
    [tube([(c[0]+(win+.07)*math.cos(a), y0-.09, c[2]+(win+.07)*math.sin(a)), (c[0]+(win+.07)*math.cos(a), y0, c[2]+(win+.07)*math.sin(a))], .035, STEEL) for a in [math.tau*i/28 for i in range(28)]]
    q = V(p)-V(c); q.y = 0; L = q.length; a0 = math.atan2(q.z, q.x); k = math.acos((R-.25-r)/L); O_ = [(p[0]+r*math.cos(a0+k-2*k*i/16), p[2]+r*math.sin(a0+k-2*k*i/16)) for i in range(17)]; O_ += [(c[0]+(R-.25)*math.cos(a0-k), c[2]+(R-.25)*math.sin(a0-k)), (c[0]+(R-.25)*math.cos(a0+k), c[2]+(R-.25)*math.sin(a0+k))]; n = len(O_)
    a, b = y0+.12, y1-.12; mesh([(x, y, z) for y in (a, b) for x, z in O_], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], m); lathe((p[0], a-.05, p[2]), Nn, [(0, 0), (0, r*.72), (.08, r*.72)], trim, 40)
def volute(c, side, end, way, m, trim, R=.74, t0=.13, t1=.4, up=.5):
    """A turbo stage: a snail shell on an axis along x; air enters at the middle of its outer side and leaves on the tangent, up or down."""
    c = V(c); n, k = 48, 20; vs = []
    for i in range(n+1):
        a = end-way*math.tau*(1-i/n); t = t0+(t1-t0)*i/n; q = R+t*.55; u = V((0, math.cos(a), math.sin(a))); vs += [c+u*(q+t*math.cos(b))+E*(t*math.sin(b)) for b in [math.tau*j/k for j in range(k)]]
    mesh(vs, [(i*k+j, i*k+(j+1) % k, i*k+k+(j+1) % k, i*k+k+j) for i in range(n) for j in range(k)]+[tuple(range(k))], m); u = V((0, math.cos(end), math.sin(end))); w = V((0, -math.sin(end), math.cos(end)))*way; o = c+u*(R+t1*.55); tube([o-w*.02, o+w*up], t1, m); tube([o+w*(up-.12), o+w*up], t1*1.35, trim)
    lathe(c, E*side, [(-.34, 0), (-.34, R+.1), (-.05, R+.16), (.12, R+.05), (.3, R*.78), (.44, .42), (.86, .38)], m, 56); lathe(c, E*side, [(.76, .38), (.76, .54), (.9, .54), (.9, 0)], trim, 40); [lathe(c, E*side, [(a, r_), (a, r_+.04), (a+.05, r_+.04), (a+.05, r_)], trim, 56) for a, r_ in ((.1, R+.05),)]
    return o+w*up
def co2(m, trim, mm, y=1.):
    """The CO2 line along the front edge: a small high-pressure pump, a heater, and the way out."""
    if G < 4: body(.75, 2.75, .45, 1.55, .35, 1.3, m, .06); box(.7, 2.8, .4, 1.6, .25, .45, trim); [(tube([(x, y, 1.3), (x, y, 1.85)], .19, INOX), tube([(x, y, 1.85), (x, y, 1.95)], .25, trim)) for x in (1.1, 1.65, 2.2)]
    else: loft(.6, 2.9, .4, 2.0, .3, [(.25, 0), (1.7, 0), (2.0, .25)], m); loft(.56, 2.94, .36, 2.04, .3, [(.8, 0), (1.25, 0)], DARK)
    zt = 1.62; pipe([(0, y, GAS), (.75, y, GAS)], .22, INOX, None, (1, 0)); tube([(1.1, y, 1.75), (2.2, y, 1.75)], .1, INOX); pipe([(2.75 if G < 4 else 2.9, y, 1.05), (3.2, y, 1.05), (3.2, y+.75, 1.05), (3.2, y+.75, zt), (3.55, y+.75, zt)], .12, INOX, .18, (1, 0)); drum((3.45, y+.75, zt), (8.75, y+.75, zt), .44, INOX if G > 2 else OX, trim, .2); [box(x-.12, x+.12, y+.35, y+1.15, .25, zt-.3, trim) for x in (4.3, 7.75)]
    pipe([(5., 0, HEAT), (5., y+.35, HEAT)], .19, INOX, None, (1, 1)); pipe([(8.7, y+.75, zt), (9., y+.75, zt), (9., y+.75, HEAT), (9., 0, HEAT)], .16, INOX, .15, (0, 1))


ZC = 3.0
def g2():
    """Painted steel: one large and one small piston on either side of an open flywheel, a cooler bridging both."""
    W = (6., 4.9, ZC); y = 8.2; box(3.7, 8.3, 4.3, 5.6, .25, .42, CONC); wheel(W, 2.5, .72, FR, STEEL); belts(W, 2.5, (1.35, 4.9, 1.55), .42, 5, 4.9); lathe((1.35, 4.52, 1.55), Nn, [(0, 0), (0, .42), (.76, .42), (.76, 0)], DARK, 40)
    box(5.6, 6.4, 3.75, 4.25, .25, .6, CONC); [bar((6+s*.62, 4.0, .5), (6+s*.16, 4.0, 2.8), .28, .22, FR) for s in (-1, 1)]; lathe((6, 3.74, ZC), Nn, [(0, 0), (0, .33), (.52, .33), (.52, 0)], OX, 32); tube([W, (6, 6.6, ZC)], .2, INOX)
    box(.55, 2.15, 2.0, 4.35, .25, .7, CONC); motor_((1.35, 2.2, 1.55), .72, 1.95, TEAL, False); [box(.75, 1.95, q-.12, q+.12, .7, 1.1, FR) for q in (2.6, 3.8)]; fence([(2.75, 3.15), (8.75, 3.15), (8.75, 5.75)], .25, YEL)
    crank(6.35, 10.05, 4.55, OX, FR, (y,)); yoke(4.5, 3.6, y, ZC, .74, FR); yoke(7.5, 8.35, y, ZC, .6, FR); cylinder(3.6, .95, y, ZC, 1.18, OX, FR); cylinder(8.35, 10.95, y, ZC, .82, OX, FR); foot(2.1, y, 1.85, .3, .8, FR); foot(9.75, y, 2.2, .28, .55, FR)
    zi = 6.75; drum((1.2, y, zi), (10.9, y, zi), .82, LAG, FR); [seat(x, y, zi, .82, FR, 4.5) for x in (5.05, 6.95)]; pipe([(2.15, y, ZC+1.2), (2.15, y, zi-.75)], .42, OX, None, (1, 1)); pipe([(9.75, y, zi-.75), (9.75, y, ZC+.85)], .32, OX, None, (1, 1)); relief(6., y, zi+.85)
    fence([(4.75, 6.5), (7.25, 6.5), (7.25, 7.2)], 4.55, YEL); fence([(4.75, 6.5), (4.75, 7.2)], 4.55, YEL); fence([(4.75, 9.25), (4.75, 9.85), (5.55, 9.85)], 4.55, YEL); fence([(6.45, 9.85), (7.25, 9.85), (7.25, 9.25)], 4.55, YEL); steps(6., 10.2, .25, 5.6, (0, 1))
    oilset(.45, 2.3, .35, 1.45, OX, FR, TEAL); fantower(.6, 7.7, 12.4, 17.6, 4.7, 7.4, 13.2, 1.33, OX, FR, .1, STEEL, (.15, 8.2, 11.4, 17.87)); steps(7.85, 13.2, .25, 5.8, (1, 0)); pipe([(2.15, 12.4, ZC), (2.15, y+1.2, ZC)], .5, LAG)
    pipe([(9.75, y, ZC-.8), (9.75, y, .8), (9.75, 11.6, .8), (6.75, 11.6, .8), (6.75, 11.6, 5.15), (6.75, 13., 5.15)], .24, OX, .4, (1, 1)); T_ = (9.95, 14.6); skirt(T_, 1.42, 9.3, OX); band(T_, 1.42, 7.6, .5, FR); [band(T_, 1.42, z, .1, FR) for z in (3.2, 5.6)]; walk(T_, 1.44, 1.98, 8.7, GRATE, YEL, -2.75, 1.0, gate=-118); climb(T_, 2.05, -118, .25, 9.8); relief(T_[0], T_[1], 9.95); pipe([(7.05, 14.6, 5.15), (8.55, 14.6, 5.15)], .22, OX)
    pipe([(9.95, 13.15, 1.2), (9.95, 12.35, 1.2), (11.55, 12.35, 1.2), (11.55, 5.55, 1.2), (10.35, 5.55, 1.2), (10.35, 4.95, 1.2)], .2, OX, .35); dryers(((10.35, 1.5), (10.35, 4.45)), .52, 3.4, OX, FR, TEAL); pipe([(10.35, 3., HEAT), (12, 3., HEAT)], .2, OX, None, (0, 1)); box(10.1, 10.6, 2.7, 3.3, .25, 1.6, FR)
    pipe([(7., 0, LIQ), (7., .8, LIQ)], .17, LAG); pmp(6.2, 1.55, TEAL); pipe([(7., .8, LIQ), (7., 1.55, LIQ), (7., 1.55, LIQ)][:2], .17, LAG, None, (0, 0)); pipe([(5.25, 1.55, LIQ+.3), (5.25, 2.6, LIQ+.3), (9.2, 2.6, LIQ+.3), (9.2, 6.3, LIQ+.3), (9.2, 6.3, zi), (9.2, y-.8, zi)], .15, LAG, .35, (0, 1))
    switch(OX, FR); box(.3, .55, 3.2, 6.4, .7, .8, DARK)
    return dict(wheel=(6., 4.5, 5.2), motor=(1.4, 2.4, 1.6), low=(2., 7.6, 3.6), high=(10.2, 7.6, 3.2), inter=(4., 7.6, 7.1), tank=(10.6, 13.4, 8.6), dry=(10.6, 1.1, 2.8))


def g3():
    """Stainless steel: a second row of pistons doubles the output, the wheel runs in a closed case behind glass, a CO2 line stands along the front edge."""
    W = (6., 4.95, ZC); p = (1.35, 4.95, 1.55); Y = (7.75, 10.95); box(3.4, 8.6, 4.3, 5.6, .25, .5, CONC); wheel(W, 2.42, .6, BRUSH, INOX, 6, .42); cased(W, 2.72, p, .72, 4.35, 5.5, OX, INOX); box(4.9, 7.1, 4.45, 5.45, .25, .9, DARK); lathe((6, 4.24, ZC), Nn, [(0, 0), (0, .3), (.2, .3)], INOX, 32)
    box(.55, 2.15, 2.35, 4.2, .25, .7, CONC); motor_((1.35, 2.45, 1.55), .68, 1.7, BRUSH, False); [box(.75, 1.95, q-.12, q+.12, .7, 1.1, FR) for q in (2.8, 3.8)]; fence([(2.6, 3.1), (8.75, 3.1), (8.75, 5.7)], .25, YEL)
    crank(6.3, 12.35, 4.55, OX, INOX, Y); zi = 6.8
    for y in Y:
        yoke(4.5, 3.6, y, ZC, .74, STEEL); yoke(7.5, 8.35, y, ZC, .6, STEEL); cylinder(3.6, .95, y, ZC, 1.18, INOX, FR); cylinder(8.35, 10.95, y, ZC, .82, INOX, FR); foot(1.55, y, 1.85, .22, .75, FR); foot(9.1, y, 2.2, .2, .5, FR); drum((1.2, y, zi), (10.9, y, zi), .8, INOX if y > 9 else OX, FR); [seat(x, y, zi, .8, FR, 4.5) for x in (5.05, 6.95)]
        pipe([(2.15, y, ZC+1.2), (2.15, y, zi-.73)], .42, INOX); pipe([(9.75, y, zi-.73), (9.75, y, ZC+.85)], .32, INOX); pipe([(2.6, y, .95), (2.6, y, ZC-1.15)], .36, INOX, None, (0, 1)); pipe([(9.9, y, .8), (9.9, y, ZC-.8)], .24, INOX, None, (0, 1)); relief(6., y, zi+.83)
    steps(7.56, 9.35, .25, 5.65, (1, 0)); fence([(7.25, 9.0), (7.25, 8.7)], 4.55, YEL); fence([(7.25, 9.7), (7.25, 9.95)], 4.55, YEL); fence([(4.75, 8.7), (4.75, 9.95)], 4.55, YEL)
    fantower(.5, 7.75, 12.95, 17.75, 5.6, 8.6, 15.0, 1.34, OX, FR, .3, INOX, (.15, 8.3, 11.4, 17.87)); steps(7.9, 13.6, .25, 6.7, (1, 0)); pipe([(2.6, 12.95, .95), (2.6, Y[0]-.5, .95)], .42, INOX)
    pipe([(9.9, Y[0]-.4, .8), (9.9, 12.5, .8), (6.8, 12.5, .8), (6.8, 12.5, 6.05), (6.8, 13.4, 6.05)], .24, INOX, .4, (0, 1)); T_ = (9.95, 15.35); skirt(T_, 1.5, 9.8, INOX); revolve(T_, [(3.0, 1.55), (8.2, 1.55)], OX, 72); walk(T_, 1.52, 2.0, 9.2, DARK, YEL, -2.75, 1.0, gate=-118); climb(T_, 2.07, -118, .25, 10.3); relief(T_[0], T_[1], 10.5); pipe([(7.1, 15.35, 6.05), (8.45, 15.35, 6.05)], .24, INOX)
    pipe([(9.95, 13.8, 1.2), (9.95, 13.2, 1.2), (11.55, 13.2, 1.2), (11.55, 5.55, 1.2), (10.35, 5.55, 1.2), (10.35, 4.95, 1.2)], .22, INOX, .35); dryers(((10.35, 1.5), (10.35, 4.45)), .55, 3.9, INOX, FR, BRUSH); pipe([(10.35, 3., HEAT), (12, 3., HEAT)], .2, INOX, None, (0, 1)); box(10.1, 10.6, 2.7, 3.3, .25, 1.6, FR)
    pipe([(7., 0, LIQ), (7., 2.65, LIQ), (9.25, 2.65, LIQ), (9.25, 6.1, LIQ), (9.25, 6.1, zi), (9.25, Y[0]-.78, zi)], .15, INOX, .3); pipe([(8.6, Y[0]+.7, zi), (8.6, Y[1]-.7, zi)], .15, INOX); co2(OX, FR, BRUSH); switch(OX, FR); box(.3, .55, 4.0, 6.4, .3, .4, DARK)
    return dict(wheel=(5.2, 4.3, 4.6), motor=(1.4, 2.5, 1.8), low=(1.6, 10.9, 4.), inter=(5., 7.5, 7.5), tank=(10.6, 14.1, 8.), co2=(7.6, 1.4, 1.8))


def g4():
    """Driverless: the wheel is the bull gear of a turbo compressor, four snail shells stand where the pistons were."""
    W = (6., 4.95, 3.2); Y = (7.6, 11.0); R = 2.72
    lathe(W, Nn, [(-.22, .5), (-.22, 1.84), (-.16, 1.9), (.2, 1.9)], DARK, 96); lathe(W, Nn, [(-.23, 1.5), (-.23, 1.58)], INOX, 96); lathe(W, Nn, [(-.23, .92), (-.23, 1.0)], INOX, 96); lathe(W, Nn, [(-.42, 0), (-.42, .3), (-.3, .52), (-.2, .52)], INOX, 64)
    lathe((6, 4.3, 3.2), Nn, [(.1, 1.98), (0, 2.04), (0, R-.16), (.16, R), (1.3, R), (1.3, 0)], SMOOTH, 96); lathe((6, 4.3, 3.2), Nn, [(-.05, 1.94), (-.05, 2.14), (.02, 2.14)], INOX, 96); lathe((6, 4.33, 3.2), Nn, [(0, 0), (0, 1.98)], GLASS, 96); lathe((6, 5.5, 3.2), Nn, [(0, 0), (0, R-.1)], BRUSH, 64); [tube([(6+2.05*math.cos(a), 4.21, 3.2+2.05*math.sin(a)), (6+2.05*math.cos(a), 4.3, 3.2+2.05*math.sin(a))], .035, STEEL) for a in [math.tau*i/28 for i in range(28)]]
    loft(4.0, 8.0, 4.35, 5.6, .25, [(.25, 0), (1.5, 0), (1.8, .3)], SMOOTH); loft(3.96, 8.04, 4.31, 5.64, .25, [(.25, 0), (.75, 0)], BRUSH); loft(.45, 2.65, 2.45, 5.35, .4, [(.25, 0), (2.7, 0), (3.0, .3)], SMOOTH); loft(.41, 2.69, 2.41, 5.39, .4, [(1.2, 0), (1.9, 0)], DARK); box(2.6, 4.05, 4.75, 5.15, .7, 1.05, BRUSH)
    loft(4.1, 7.9, 5.65, 12.75, .7, [(.25, 0), (4.6, 0), (5.2, .5)], SMOOTH); loft(4.05, 7.95, 5.6, 12.8, .7, [(.25, 0), (.8, 0)], BRUSH); loft(4.06, 7.94, 5.61, 12.79, .7, [(2.55, 0), (3.5, 0)], DARK); zi = 6.95
    for y in Y:
        yd = y-1.15; [lathe((x, y, 3.), E*q, [(0, 1.05), (.5, .8), (.95, .8)], INOX, 56) for x, q in ((4.2, -1), (7.8, 1))]; a = volute((2.95, y, 3.0), -1, math.pi, -1, INOX, BRUSH, .9, .14, .45, .6); b = volute((9.1, y, 3.0), 1, 0., -1, INOX, BRUSH, .94, .14, .42, .6)
        drum((1.75, yd, zi), (9.6, yd, zi), .85, SMOOTH if y < 9 else INOX, BRUSH); [seat(x, yd, zi, .85, BRUSH, 5.1) for x in (4.95, 7.05)]; pipe([a, (a.x, yd, zi-.78)], .45, INOX); pipe([(9.55, yd, zi), (10.95, yd, zi), (10.95, y, zi), (10.95, y, 3.), (9.98, y, 3.)], .36, INOX, .5); pipe([(1.12, y, .95), (1.12, y, 3.), (2.07, y, 3.)], .38, INOX, .55, (0, 1)); [foot(x, y, 1.5, .16, .3, BRUSH) for x in (2.95, 9.1)]; pipe([b, (b.x, b.y, .8)], .34, INOX, None, (1, 0)); relief(6., yd, zi+.88)
    pipe([(1.12, 12.95, .95), (1.12, Y[0]-.42, .95)], .42, INOX); fantower(.4, 7.8, 12.95, 17.8, 5.8, 9.2, 16.8, 1.35, SMOOTH, BRUSH, .5, INOX, (.15, 8.4, 11.4, 17.87), BRUSH); steps(7.95, 13.35, .25, 6.9, (1, 0))
    pipe([(9.1, Y[0]+.7, .8), (9.1, 12.55, .8), (6.6, 12.55, .8), (6.6, 12.55, 6.3), (6.6, 13.5, 6.3)], .28, INOX, .4, (0, 1))
    for q in (14.35, 16.65): skirt((10.05, q), 1.02, 10.9, INOX); revolve((10.05, q), [(2.6, 1.06), (9.0, 1.06)], SMOOTH, 64); relief(10.05, q, 11.35)
    loft(8.8, 11.3, 13.0, 17.95, .9, [(9.6, .1), (9.8, 0), (9.85, 0)], BRUSH); fence([(9.6, 13.05), (10.5, 13.05), (11.25, 13.9), (11.25, 15.2)], 9.85, BRUSH); fence([(11.25, 15.8), (11.25, 17.05), (10.5, 17.9), (9.6, 17.9), (8.85, 17.05), (8.85, 13.9), (9.6, 13.05)], 9.85, BRUSH); steps(11.37, 15.5, .25, 10.9, (1, 0)); tube([(10.05, 15.3, 1.6), (10.05, 15.7, 1.6)], .25, INOX); pipe([(7.15, 14.35, 6.3), (9.05, 14.35, 6.3)], .26, INOX)
    pipe([(10.6, 13.5, 1.2), (10.6, 12.85, 1.2), (11.62, 12.85, 1.2), (11.62, 5.35, 1.2), (10.6, 5.35, 1.2), (10.6, 4.75, 1.2)], .22, INOX, .35); loft(9.75, 11.45, .7, 4.8, .35, [(.25, 0), (1.75, 0), (2.05, .3)], SMOOTH); loft(9.71, 11.49, .66, 4.84, .35, [(.75, 0), (1.45, 0)], DARK); pipe([(11.45, 3., HEAT), (12, 3., HEAT)], .2, INOX, None, (0, 1)); [tube([(10.6, q, 2.0), (10.6, q, 2.35)], .28, INOX) for q in (1.7, 2.75, 3.8)]
    pipe([(7., 0, LIQ), (7., 2.65, LIQ), (9.15, 2.65, LIQ), (9.15, 5.2, LIQ), (9.15, 5.2, zi), (9.15, Y[0]-1.98, zi)], .15, INOX, .3); pipe([(8.6, Y[0]-.35, zi), (8.6, Y[1]-1.95, zi)], .15, INOX); co2(SMOOTH, BRUSH, BRUSH); switch(SMOOTH, BRUSH)
    return dict(wheel=(5.2, 4.2, 4.6), low=(9.3, 7.4, 3.9), inter=(9.4, 8.2, 7.4), tank=(10.6, 13.5, 8.), co2=(7.6, 1.4, 1.8))


exec(OLD[OLD.index("\nbox(-400, 500, -400, 500"):].replace("(g1, g2, g3, g4)[G-1]()", "globals()['g%d' % G]()").replace("(5.9, .75), (11.3, 5.75 if G < 4 else 5.45)", "(3.4, 1.2), (8.6, 1.3)").replace("scale=31.", "scale=27.").replace("(6, 9, 9.7)", "(6, 9, 8.)"))
