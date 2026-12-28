"""Free draft at true scale: the new first grade of the Granulator, Tech Level 2, on 18 x 18 m (owner, 28 December 2026). An old riveted boiler shell turns on railway
wheels over a brick fire chamber and dries salt into grains. The smoke then heats an open iron pan of brine and leaves by a tin chimney. In front on the right stands a
shredder for salvaged plastic with a washing trough. Everything is recovered and fed by hand. The two finished models become G2 and G3.
blender -b --factory-startup --python docs/plans/granulator_salvage_draft.py -- g1 FOLDER [plain] [front] [back] [near:name:aim:scale:dir]
python3 docs/plans/granulator_salvage_draft.py sheet FOLDER OLD_FOLDER      joins it with the drafts of the two higher grades"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/granulator_salvage"


def sheet(D, OLD):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1700, 1300; o = Image.new("RGB", (W*2, H*2+430), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Granulator G1, Tech Level 2, on 18 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "An old boiler shell turns over a brick fire and dries salt into grains. Below, all three grades at one scale.", font=F(34), fill=GREY)
    for i, (v, tags) in enumerate((("front", TAGS), ("back", REAR))):
        m = json.load(open(D/f"{v}_g1.png.json")); o.paste(Image.open(D/f"{v}_g1.png").convert("RGB").resize((W, H), Image.LANCZOS), (W*i, 160))
        for q, (t, x, y) in tags.items(): p = (W*i+m[q][0]*W, 160+(1-m[q][1])*H); w = d.textlength(t, F(32, 1))+24; x += W*i; y += 160; d.line((*p, x if x > p[0] else min(p[0], x+w), y+24), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+48), 7, fill=INK); d.text((x+12, y+6), t, font=F(32, 1), fill="white")
        print(v, "top", round(m["top"], 2))
    h = H+430-190; w = W*2//3; Y = 160+H+30
    for i, (p, t) in enumerate(((D/"same_g1.png", "G1, Tech Level 2 (new)"), (OLD/"front_g1.png", "G2, Tech Level 4 (built last night)"), (OLD/"front_g2.png", "G3, Tech Level 6 (built last night)"))):
        im = Image.open(p).convert("RGB").resize((w, round(w*H/W)), Image.LANCZOS); o.paste(im, (w*i, Y)); d.text((w*i+30, Y+im.size[1]+20), t, font=F(42, 1), fill=INK)
        if i: d.line((w*i, Y, w*i, Y+im.size[1]), fill=PAPER, width=8)
    o = o.crop((0, 0, W*2, Y+round(w*H/W)+100)); o.resize((o.size[0]*3//4, o.size[1]*3//4), Image.LANCZOS).save(TO/"draft.jpg", quality=90)
    shutil.copy(D/"plain_g1.png", TO/"draft_g1_plain.png")


TAGS = dict(drum=("turning drum, an old boiler", 780, 50), chim=("tin chimney", 120, 50), cyc=("dust bin", 60, 230), vat=("brine vat", 40, 560), fire=("brick fire chamber", 60, 1120), hood=("grains fall behind bus windows", 430, 1220), shred=("shredder for plastic", 1130, 1190), wash=("washing trough", 1290, 1090), heat=("heat comes in here", 1330, 980), silo=("timber silo", 1400, 380), pan=("salt pan over the smoke", 1060, 250))
REAR = dict(screen=("shaking screen", 640, 240), auger=("grain screw lifts the wet salt", 1130, 340), silo=("timber silo", 60, 400), shed=("sacks under a tin roof", 330, 1190), butt=("rainwater", 30, 540), hood=("grains fall here", 760, 300))
REAR.pop("hood")
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2]), Path(sys.argv[3])); sys.exit()
CON = (HERE/"contactor_draft.py").read_text(); exec(CON.split("\nexec((HERE", 1)[1].join(["exec((HERE", ""]).split("\ndef circuit(")[0])      # shapes and paints of the Contactor's drafts
FR = RUST; TWO = False; P2 = lambda a, b: a; MM = FADE[6]; GR = 1; GRA = (HERE/"granulator_draft.py").read_text(); GLASS_ = mat("bus window", "cfe0e2", .05); GLASS_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .16
GRAN = mat("white granules", "f0ede2", .7); BED = mat("granules in the shade", "c9c8c2", .8); BORE = mat("drum inside", "343434", .8); CORR = mat("corrugated sheet", "8b9190", .6, .4, .4); BRINE = mat("brine", "9fb0a8", .12); SALT = mat("salt crust", "e9e6da", .8); GLOWF = mat("fire", "c8682a", .6); i_ = GLOWF.node_tree.nodes["Principled BSDF"].inputs; i_["Emission Color"].default_value = (1., .36, .08, 1); i_["Emission Strength"].default_value = 1.6; RUBBER = mat("belt", "33312f", .8); ZINC = mat("old zinc", "8f979a", .5, .4, .25); LOG = mat("split logs", "7c6b55", .9, 0, .15); FADE[0] = mat("faded cream", "bcb7a8", .72, .05, .4); FADE[4] = mat("faded ochre", "989182", .72, .05, .4)
exec(GRA[GRA.index("E = random.Random(5); PARTS"):GRA.index("\n# ---- numbers")])
A = V((4.4, 4., 4.15)); B = V((12.4, 4., 3.65)); R = 1.15; U_ = (B-A).normalized(); L = (B-A).length; AX = lambda s: A.lerp(B, s)
def ring_at(s, a, r): p = AX(s); n = V((0, 1, 0)); w = U_.cross(n); w = w if w.z > 0 else -w; return p+n*(r*math.cos(a))+w*(r*math.sin(a))
def belt(a, b, ra, rb, w=.09, ax=(1, 0)):
    """A flat belt round two pulleys whose shafts lie along ax."""
    a, b = V(a), V(b); u = V((*ax, 0)); n = (b-a).normalized(); s = u.cross(n); P_ = [a+s*ra, b+s*rb, b-s*rb, a-s*ra]; [mesh([p-u*w, q-u*w, q+u*w, p+u*w], [(0, 1, 2, 3)], RUBBER) for p, q in ((P_[0], P_[1]), (P_[2], P_[3]))]; [tube([c-u*w*1.2, c+u*w*1.2], r, RUST) for c, r in ((a, ra), (b, rb))]
def vat(c, r, z0, z1, m=STAVE, hoops=4, lid=True):
    """A tank of wooden staves with iron hoops (the granulator's box() keeps true places, so the staves are drawn round their own middle)."""
    n = 26; h = (z1-z0)/2
    for k in range(n): a = math.tau*k/n; w = math.pi*r/n*.96; o = box(-.07, .07, -w, w, -h, h, m); o.location = at(c, r-.05, a, z0+h); o.rotation_euler = (0, 0, a)
    revolve(c, [(z0, 0), (z0, r-.08), (z1-.15, r-.08), (z1-.15, 0)], m, 40); [ring(c, r-.02, r+.05, z0+(z1-z0)*(i+.5)/hoops, RUST, .1) for i in range(hoops)]
    if lid: revolve(c, [(z1, r+.1), (z1+.08, r+.1), (z1+.5, .3), (z1+.5, 0)], PLANK, 14, False)
def bricks(x0, x1, y0, y1, z0, z1, m=None): box(x0, x1, y0, y1, z0, z1, m or OLDB)


def drum_():
    """The boiler shell: plates of many origins between riveted seams, two railway tyres, a gear ring from a mill."""
    cuts = (0, .12, .30, .47, .64, .82, 1.); hues = (FADE[1], RUST, FADE[0], FADE[2], RUST, FADE[4])
    for (a, b), m in zip(zip(cuts, cuts[1:]), hues): along(A, B, [(L*a, R), (L*b, R), (L*b, R-.06), (L*a, R-.06), (L*a, R)], m, 72)
    for s in cuts: a, b = max(0, L*s-.07), min(L, L*s+.07); along(A, B, [(a, R), (a, R+.035), (b, R+.035), (b, R)], RUST, 72); [tube([ring_at(s, math.tau*k/28, R), ring_at(s, math.tau*k/28, R+.065)], .03, DARK) for k in range(28)]
    for j, (a, b) in enumerate(zip(cuts, cuts[1:])): [tube([ring_at(a+.012, math.tau*(k+.5*(j % 2))/3, R+.01), ring_at(b-.012, math.tau*(k+.5*(j % 2))/3, R+.01)], .035, RUST) for k in range(3)]
    for s in (.09, .91): along(A, B, [(L*s-.16, R), (L*s-.16, R+.2), (L*s+.1, R+.2), (L*s+.1, R+.28), (L*s+.16, R+.28), (L*s+.16, R)], DARK, 72)
    along(A, B, [(L*.21-.12, R), (L*.21-.12, R+.27), (L*.21+.12, R+.27), (L*.21+.12, R)], DARK, 72); [tube([ring_at(.21-.014, math.tau*k/44, R+.27), ring_at(.21+.014, math.tau*k/44, R+.27)], .05, DARK) for k in range(44)]
    along(A, B, [(L*.6, 0), (L*.6, R-.07)], DARK, 48); along(A, B, [(L*.6, R-.065), (L, R-.065)], BORE, 72)
def cradle():
    for s in (.09, .91):
        p = AX(s); d = R+.2+.33; a = math.radians(35); y, z = d*math.sin(a), p.z-d*math.cos(a); bricks(p.x-.4, p.x+.4, 2.55, 5.45, .25, z-.45); box(p.x-.46, p.x+.46, 2.5, 5.5, z-.45, z-.32, WOOD)
        for t in (-1, 1): q = V((p.x, 4.+t*y, z)); tube([q-U_*.13, q+U_*.13], .33, DARK); tube([q-U_*.42, q+U_*.42], .07, STEEL); [box(q.x+k-.06, q.x+k+.06, q.y-.2, q.y+.2, z-.32, z+.12, RUST) for k in (-.32, .32)]
    p = AX(.21); a = math.radians(28); d = R+.27+.27; q = V((p.x, 4.-d*math.cos(a), p.z-d*math.sin(a))); tube([q-U_*.14, q+U_*.14], .25, DARK); tube([q-U_*.3, q+U_*1.0], .06, STEEL); bricks(q.x-.35, q.x+1.5, 1.55, q.y+.38, .25, q.z-.95); box(q.x-.4, q.x+1.55, 1.5, q.y+.4, q.z-.95, q.z-.83, WOOD); [box(q.x+k-.06, q.x+k+.06, q.y-.18, q.y+.18, q.z-.83, q.z+.12, RUST) for k in (-.24, .5)]; belt((q.x+.86, q.y, q.z), (q.x+.86, 1.95, q.z-.45), .42, .16); lie(q.x+.72, 1.95, q.z-.45, .27, -.62, MM); return q
def fire():
    """The fire chamber: brick cheeks on both sides of the drum, three iron doors, ash holes, iron bands; behind it the smoke goes under the pan."""
    x0, x1, zt = 7.65, 11.22, 3.3; [bricks(x0, x1, *q, .25, zt) for q in ((2.4, 2.78), (5.22, 5.6))]; bricks(x0+.012, x0+.4, 2.7, 5.3, .25, 2.35); bricks(x1-.4, x1-.012, 2.7, 5.3, .25, 2.2); box(x0+.3, x1-.3, 2.75, 5.25, .25, 1.0, DARK)
    [box(x0-.04, x1+.04, y0, y1, zt, zt+.1, RUST) for y0, y1 in ((2.36, 2.82), (5.18, 5.64))]; [box(x-.05, x+.05, 2.33, 2.4, .25, zt+.05, RUST) for x in (x0+.12, 8.83, 10.02, x1-.12)]; [tube([(x, 2.36, zt+.02), (x, 5.62, zt+.02)], .001, RUST) for x in ()]
    for i, x in enumerate((8.27, 9.43, 10.6)):
        box(x-.42, x+.42, 2.33, 2.42, 1.25, 2.1, DARK); m = (FADE[6], RUST, FADE[4])[i]
        if i == 1: box(x-.32, x+.32, 2.31, 2.34, 1.33, 2.02, GLOWF); mesh([(x-.36, 2.33, 1.29), (x-.36, 1.68, 1.29), (x-.36, 1.68, 2.06), (x-.36, 2.33, 2.06), (x-.42, 2.33, 1.29), (x-.42, 1.68, 1.29), (x-.42, 1.68, 2.06), (x-.42, 2.33, 2.06)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
        else: box(x-.36, x+.36, 2.27, 2.33, 1.29, 2.06, m); [box(x-.2+.13*k, x-.14+.13*k, 2.255, 2.275, 1.4, 1.62, GLOWF) for k in range(4)]; tube([(x+.28, 2.2, 1.8), (x+.28, 2.2, 1.95)], .03, STEEL)
        box(x-.3, x+.3, 2.36, 2.42, .45, .85, DARK); box(x-.26, x+.26, 2.34, 2.37, .48, .6, GLOWF)
    # split logs and coal in front
    r_ = random.Random(3); [tube([(7.1+.0*j, .62+.17*i+(j % 2)*.08, .34+.155*j), (8.15, .62+.17*i+(j % 2)*.08, .34+.155*j)], .08, LOG) for j in range(4) for i in range(6-j)]; [box(x-.04, x+.04, .5, .56, .25, 1.0, WOOD) for x in (7.2, 8.05)]
    revolve((9.9, .95), [(.25, .62), (.45, .45), (.62, .2), (.66, 0)], DARK, 9, False); tube([(10.6, .9, .25), (10.5, 1.5, 1.45)], .03, WOOD)
def west_hood():
    """The high end: a box of patched sheet round the drum; the wet salt falls in from the grain screw, the damp air goes up to the dust bin."""
    x0, x1, y0, y1, z0, z1 = 3.15, 4.75, 2.6, 5.4, 2.55, 5.75; [box(*q, z0, z1, m) for q, m in (((x0, x1-.1, y0, y0+.05), CORR), ((x0, x1-.1, y1-.05, y1), FADE[3]), ((x0, x0+.05, y0+.05, y1-.05), FADE[1]))]; n = 48
    hole = []; edge = []; cz = AX(.03).z
    for i in range(n): a = math.tau*(i+.5)/n; c, e = math.cos(a), math.sin(a); f = min((1.4 if c > 0 else -1.4)/c, ((z1 if e > 0 else z0)-cz)/e); hole.append((x1-.1, 4.+(R+.07)*c, cz+(R+.07)*e)); edge.append((x1-.1, 4.+f*c, cz+f*e))
    mesh(hole+edge, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], CORR); mesh([(x0-.1, y0-.12, z1-.1), (x1, y0-.12, z1-.1), (x1, 4., z1+.55), (x0-.1, 4., z1+.55), (x1, y1+.12, z1-.1), (x0-.1, y1+.12, z1-.1)], [(0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 5), (1, 4, 2)], CORR); [box(a-.06, a+.06, b-.06, b+.06, .25, z1-.05, WOOD) for a in (x0+.05, x1-.16) for b in (y0+.03, y1-.03)]
    box(x0+.3, x1-.5, y0-.03, y0+.01, 3.2, 4.4, FADE[4]); box(x0+.35, x1-.55, y0-.045, y0-.02, 3.9, 4.3, PANE); [box(x0-.02, x1-.08, y0-.05, y0+.0, z, z+.08, RUST) for z in (2.55, 4.9)]; box(x0, x1-.1, y0, y1, z0-.05, z0, RUST)
def east_hood():
    """The low end: a frame of old bus windows; behind them the grains fall out of the drum onto a tin chute that feeds the shaking screen."""
    x0, x1, y0, y1, z0, z1 = 12.15, 13.95, 2.6, 5.4, 2.05, 5.2; [box(a-.06, a+.06, b-.06, b+.06, .25, z1, FADE[2] if b < 4 else WOOD) for a in (x0+.06, x1-.06) for b in (y0+.06, y1-.06)]
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        u = V((b[0]-a[0], b[1]-a[1], 0)).normalized(); w = (V((*b, 0))-V((*a, 0))).length; k = 2 if w < 2.2 else 3
        for i in range(k): p, q = V((*a, 0))+u*(w*i/k), V((*a, 0))+u*(w*(i+1)/k); mesh([p+U*2.7, q+U*2.7, q+U*4.55, p+U*4.55], [(0, 1, 2, 3)], GLASS_)
        lo, hi = (min(a[0], b[0])-.04, max(a[0], b[0])+.04), (min(a[1], b[1])-.04, max(a[1], b[1])+.04); [box(*lo, *hi, z, z+t, FADE[2]) for z, t in ((2.62, .1), (4.5, .1), (3.75, .05))]; [(lambda p: box(p.x-.045, p.x+.045, p.y-.045, p.y+.045, 2.65, 4.55, FADE[2]))(V((*a, 0))+u*(w*i/k)) for i in range(k+1)]; box(*lo, *hi, z0, 2.62, FADE[1] if a[1] == b[1] else CORR); box(*lo, *hi, 4.6, z1, FADE[0] if a[1] == b[1] else FADE[4])
    n = 48; hole = []; edge = []; cz = AX(.975).z
    for i in range(n): a = math.tau*(i+.5)/n; c, e = math.cos(a), math.sin(a); f = min((1.4 if c > 0 else -1.4)/c, ((z1 if e > 0 else z0)-cz)/e); hole.append((x0, 4.+(R+.07)*c, cz+(R+.07)*e)); edge.append((x0, 4.+f*c, cz+f*e))
    mesh(hole+edge, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], CORR); box(x0, x1, y1-.04, y1, 3.3, z1, CORR); mesh([(x0-.1, y0-.15, z1), (x1+.12, y0-.15, z1), (x1+.12, y1+.1, z1+.5), (x0-.1, y1+.1, z1+.5)], [(0, 1, 2, 3)], CORR); mesh([(x0-.1, y0-.15, z1-.03), (x1+.12, y0-.15, z1-.03), (x1+.12, y1+.1, z1+.47), (x0-.1, y1+.1, z1+.47)], [(3, 2, 1, 0)], CORR)
    mesh([(12.3, 2.75, 2.75), (13.8, 2.75, 2.75), (13.8, 6.1, 1.95), (12.3, 6.1, 1.95)], [(0, 1, 2, 3)], ZINC); a0, a1 = math.radians(-99), math.radians(-25)
    def chute(i): t = E.random(); y = 2.85+3.2*t; return (E.uniform(12.4, 13.7), y, 2.75-(y-2.75)*.8/3.35+E.uniform(0, .08))
    def fall(i): t = E.random(); q = ring_at(1., math.radians(E.uniform(-98, -48)), R-.1-E.random()*.12); return (12.45+.6*t**.6+E.uniform(-.05, .05), q.y, max(2.65, q.z+.03-(q.z-2.6)*t*t))
    def face(i): f = E.random(); q = ring_at(1.-.05*f, a0+f*(a1-a0), R-.1); return q.lerp(ring_at(1., a0, R-.1).lerp(ring_at(.95, a1, R-.1), f), E.random()**.8)
    grains(700, chute, (.03, .06)); grains(300, fall, (.03, .055)); grains(500, face, (.035, .055))
def screen():
    """The shaking screen: a tray with a wire bottom, hung on four rods in a timber frame and pushed to and fro by a crank."""
    x0, x1 = 12.35, 13.75; F_ = lambda y: 1.85-(y-5.9)*.2; [box(a-.08, a+.08, b-.08, b+.08, .25, 3.2, WOOD) for a in (12.1, 14.0) for b in (6.2, 9.3)]; [box(12., 14.1, b-.07, b+.07, 3.1, 3.25, WOOD) for b in (6.2, 9.3)]; [box(a-.06, a+.06, 6.2, 9.3, 3.0, 3.12, WOOD) for a in (12.1, 14.0)]
    [mesh([(a, 5.9, F_(5.9)-.1), (a, 9.6, F_(9.6)-.1), (a, 9.6, F_(9.6)+.28), (a, 5.9, F_(5.9)+.28), (a+.05, 5.9, F_(5.9)-.1), (a+.05, 9.6, F_(9.6)-.1), (a+.05, 9.6, F_(9.6)+.28), (a+.05, 5.9, F_(5.9)+.28)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], FADE[1]) for a in (x0, x1)]; mesh([(x0, 5.9, F_(5.9)), (x1, 5.9, F_(5.9)), (x1, 9.6, F_(9.6)), (x0, 9.6, F_(9.6))], [(0, 1, 2, 3)], ZINC); [tube([(a, b, F_(b)+.1), (a, b, 3.1)], .025, STEEL) for a in (x0-.03, x1+.08) for b in (6.5, 9.0)]
    grains(900, lambda i: (lambda y: (E.uniform(x0+.1, x1-.05), y, F_(y)+E.uniform(.01, .07)))(5.95+3.6*E.random()**1.3), (.03, .06)); tube([(13.05, 5.95, F_(5.95)-.12), (13.05, 5.62, .95)], .001, STEEL)
    tub(12.4, 13.7, 6.4, 8.6, .4, .95, FADE[4]); grains(260, lambda i: (E.uniform(12.5, 13.6), E.uniform(6.5, 8.5), .9+E.uniform(0, .05)), (.02, .035)); [tube([(12.3, y, .33), (13.8, y, .33)], .08, DARK) for y in (6.7, 8.3)]
    lie(14.75, 6.9, 1.45, .22, .5, FADE[2]); box(14.7, 15.3, 6.6, 7.2, .25, 1.2, WOOD); tube([(14.6, 6.9, 1.45), (14.45, 6.9, 1.45)], .24, DARK); tube([(14.5, 6.72, 1.45), (13.8, 6.72, 1.75)], .04, STEEL)
def tub(x0, x1, y0, y1, z0, z1, m, t=.05, liquid=None, low=.12): [box(*q, z0, z1, m) for q in ((x0, x0+t, y0, y1), (x1-t, x1, y0, y1), (x0+t, x1-t, y0, y0+t), (x0+t, x1-t, y1-t, y1))]; box(x0+.02, x1-.02, y0+.02, y1-.02, z0, z0+.06, m); liquid and box(x0+t-.01, x1-t+.01, y0+t-.01, y1-t+.01, z0+.06, z1-low, liquid)
def lift_and_silo():
    """A timber bucket lift takes what stays on the screen into a silo of staves; a slide lets it out onto a trough at the east edge."""
    funnel((12.4, 13.75, 9.6, 10.35), 1.12, (12.8, 13.3, 9.9, 10.3), .55, ZINC); box(12.65, 13.45, 9.85, 10.55, .25, 8.4, WOOD); [box(12.62, 13.48, 9.82, 10.58, z, z+.09, RUST) for z in (1.6, 3.2, 4.8, 6.4, 8.0)]; box(12.8, 13.3, 9.81, 9.86, 2.0, 7.6, DARK); [box(12.86, 13.24, 9.7, 9.86, z, z+.2, ZINC) for z in [2.2+.62*k for k in range(9)]]; mesh([(12.55, 9.75, 8.4), (13.55, 9.75, 8.4), (13.55, 10.65, 8.4), (12.55, 10.65, 8.4), (12.55, 10.2, 8.85), (13.55, 10.2, 8.85)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], CORR); lie(13.62, 10.2, 7.95, .18, .42, FADE[5]); box(13.45, 14.1, 10.0, 10.4, 7.6, 7.72, WOOD)
    c = (15., 13.); tube([(13.2, 10.5, 7.7), (14.62, 12.62, 6.58)], .17, ZINC); vat(c, 1.65, 2.7, 6.2, STAVE, 6); [box(c[0]+a-.13, c[0]+a+.13, c[1]+b-.13, c[1]+b+.13, .25, 2.62, WOOD) for a in (-1.15, 1.15) for b in (-1.15, 1.15)]; [box(c[0]-1.35, c[0]+1.35, c[1]+b-.1, c[1]+b+.1, 2.5, 2.7, WOOD) for b in (-1.15, 0, 1.15)]; [tube([(c[0]-1.15, c[1]+b, .5), (c[0]+1.15, c[1]+b, 2.4)], .05, RUST) for b in (-1.15, 1.15)]; funnel((14.4, 15.6, 12.4, 13.6), 2.6, (14.85, 15.15, 12.85, 13.15), 1.35, ZINC); steps(13.18, 13., .25, 6.4, (-1, 0), WOOD)
    box(14.7, 18., 12.75, 13.25, .98, 1.04, WOOD); [box(14.7, 18., y-.03, y+.03, .98, 1.28, WOOD) for y in (12.75, 13.25)]; grains(420, lambda i: (E.uniform(14.8, 17.95), 13.+E.uniform(-.2, .2), 1.06+E.uniform(0, .08)), (.03, .06)); [box(x-.06, x+.06, 12.8, 13.2, .25, .98, WOOD) for x in (16.6, 17.6)]
def shredder():
    """Two toothed shafts in an open iron box under a hopper of tin, turned by a flywheel and belt; beside it a heap of old plastic, behind it a long tin bath that washes the flakes and lets the heavy ones sink."""
    x, y = 16.1, 2.6; [box(x+a-.09, x+a+.09, y+b-.09, y+b+.09, .25, 1.9, RUST) for a in (-.75, .75) for b in (-.6, .6)]; tub(x-.85, x+.85, y-.7, y+.7, 1.75, 2.55, FADE[6], .09); funnel_open((x-1.2, x+1.2, y-1.1, y+1.05), 3.6, (x-.8, x+.8, y-.65, y+.65), 2.5, CORR)
    for k in (-.28, .28): tube([(x-1.05, y+k, 2.2), (x+1.25, y+k, 2.2)], .09, STEEL); [tube([(x-.7+.2*i+(.1 if k > 0 else 0), y+k, 2.2), (x-.62+.2*i+(.1 if k > 0 else 0), y+k, 2.2)], .27, DARK) for i in range(7)]
    tube([(x+1.12, y-.28, 2.2), (x+1.24, y-.28, 2.2)], .68, RUST); [tube([(x+1.18, y-.28, 2.2), (x+1.18, y-.28+.6*math.cos(a), 2.2+.6*math.sin(a))], .001, DARK) for a in ()]; belt((x+1.36, y-.28, 2.2), (x+1.36, y+1.15, .75), .3, .14, .06); lie(x+1.25, y+1.15, .75, .25, -.6, FADE[2]); box(x+.5, x+1.4, y+.85, y+1.45, .25, .5, WOOD)
    q_ = random.Random(8); pl = [mat(f"old plastic {i}", h, .5) for i, h in enumerate(("5f7f95", "c9c8bf", "6d8a73", "a7a08c", "8f9aa0", "b7b48f"))]
    for i in range(60): a = q_.uniform(0, math.tau); d = q_.random()**.6; s = q_.uniform(.1, .2); px, py = 12.6+.8*d*math.cos(a), 1.15+.8*d*math.sin(a); z = .25+.75*(1-d)*q_.uniform(.7, 1.); o = box(-s, s, -s*.7, s*.7, -s*.6, s*.6, pl[i % 6]) if i % 3 else tube([(0, 0, -s), (0, 0, s)], s*.55, pl[i % 6]); o.location = (px, py, z+s*.6); o.rotation_euler = (q_.uniform(-.6, .6), q_.uniform(-.6, .6), a)
    for i in range(16): s = q_.uniform(.12, .2); o = box(-s, s, -s*.7, s*.7, -s*.6, s*.6, pl[(i*5) % 6]); o.location = (x+q_.uniform(-.8, .8), y+q_.uniform(-.7, .65), 3.05+q_.uniform(0, .5)); o.rotation_euler = (q_.uniform(-.7, .7), q_.uniform(-.7, .7), q_.uniform(0, 3))
    boards(14.0, 15.0, 2.35, 3.6, 2.35); [box(a-.06, a+.06, b-.06, b+.06, .25, 2.26, WOOD) for a in (14.1, 14.9) for b in (2.45, 3.5)]; steps(14.5, 2.25, .25, 2.4, (0, -1), WOOD); fence([(14.04, 2.4), (14.04, 3.56), (14.96, 3.56)], 2.35, WOOD)
    # flakes slide into the bath; paddles push what floats to the north end, where a slope lifts it onto the screen's timber chute
    mesh([(15.6, 2.0, 1.75), (16.6, 2.0, 1.75), (16.6, 4.7, 1.2), (15.6, 4.7, 1.2)], [(0, 1, 2, 3), (3, 2, 1, 0)], ZINC); tub(15.35, 16.85, 4.5, 8.3, .55, 1.3, ZINC, .05, BRINE, .14); [box(x_, x_+.12, 4.6, 8.2, .25, .55, WOOD) for x_ in (15.5, 16.55)]; g = random.Random(2); [(lambda o: (setattr(o, "location", (g.uniform(15.5, 16.7), g.uniform(4.7, 8.1), 1.175)), setattr(o, "rotation_euler", (0, 0, g.uniform(0, 3)))))(box(-.05, .05, -.035, .035, 0, .02, pl[i % 6])) for i in range(150)]
    for yy in (5.6, 7.0): tube([(15.2, yy, 1.55), (17., yy, 1.55)], .05, STEEL); [box(15.5, 16.7, yy+.38*math.cos(a)-.02-.1*abs(math.cos(a)), yy+.38*math.cos(a)+.02+.1*abs(math.cos(a)), 1.55+.38*math.sin(a)-.1*abs(math.sin(a)), 1.55+.38*math.sin(a)+.1*abs(math.sin(a)), WOOD) for a in [math.tau*k/4 for k in range(4)]]; [box(a-.05, a+.05, yy-.05, yy+.05, .25, 1.6, WOOD) for a in (15.22, 16.98)]
    belt((17.12, 5.6, 1.55), (17.12, 7.0, 1.55), .2, .2, .05); mesh([(15.4, 8.25, 1.2), (15.4, 9.0, 1.75), (16.8, 9.0, 1.75), (16.8, 8.25, 1.2)], [(0, 1, 2, 3), (3, 2, 1, 0)], ZINC); mesh([(16.8, 8.95, 1.72), (16.8, 9.45, 1.72), (13.6, 9.45, 1.3), (13.6, 8.95, 1.3)], [(0, 1, 2, 3), (3, 2, 1, 0)], WOOD); [box(a-.05, a+.05, 9.15, 9.25, .25, 1.45, WOOD) for a in (14.6, 16.4)]
def funnel_open(t, z1, b, z0, m): q = lambda r, z: [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)]; f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; return mesh(q(b, z0)+q(t, z1), f+[t_[::-1] for t_ in f], m)
def brine():
    """Brine comes in at the west edge into a vat of staves; a pump lifts it into the pan; the thick wet salt goes up the grain screw into the drum."""
    c = (1.75, 5.9); pipe([(0, 3., LIQ), (.8, 3., LIQ), (.8, 4.4, LIQ), (1.75, 4.4, LIQ), (1.75, 4.62, LIQ)][:3]+[(.8, 4.95, LIQ)], .14, RUST, .2); valve(.8, 3.4, LIQ+.08); revolve(c, [(.25, 1.35), (.6, 1.35), (.6, 0)], OLDB, 32, False); vat(c, 1.3, .6, 3.2, STAVE, 4); steps(3.12, 6.6, .25, 3.3, (1, 0), WOOD); motor_((*c, 3.75), .2, .5, FADE[4])
    pipe([(1.75, 7.18, LIQ), (1.75, 7.45, LIQ)], .12, RUST); inline(1.75, 7.8, FADE[2]); pipe([(1.75, 8.15, LIQ), (1.75, 9.4, LIQ), (1.75, 9.4, 2.25), (4.6, 9.4, 2.25), (4.6, 9.4, 1.95)], .1, RUST, .22, (1, 0))
    # the pan: riveted plate on brick walls, the smoke of the drum's fire goes under it and to the chimney
    x0, x1, y0, y1 = 4.0, 11.2, 8.6, 13.2; bricks(x0, x1, y0, y0+.35, .25, 1.35); bricks(x0, x1, y1-.35, y1, .25, 1.35); bricks(x0, x0+.35, y0, y1, .25, 1.349); bricks(x1-.35, x1, y0, y1, .25, 1.349); [box(x-.06, x+.06, y-.04, y+.04, .25, 1.4, RUST) for x in (5.4, 6.8, 8.2, 9.6) for y in (y0-.03, y1+.03)]; [box(x-.28, x+.28, y1-.02, y1+.04, .5, 1.05, FADE[k]) for x, k in ((6.1, 4), (9., 6))]
    tub(x0-.05, x1+.05, y0-.05, y1+.05, 1.35, 1.85, RUST, .07, BRINE, .14); g = random.Random(6)
    for i in range(46): a = g.uniform(0, math.tau); px, py, s = g.uniform(x0+.4, x1-.4), g.uniform(y0+.4, y1-.4), g.uniform(.12, .45); revolve((px, py), [(1.7, s), (1.735, s*.9), (1.75, 0)], SALT, 7, False)
    for i in range(5): revolve((10.4-.2*(i % 2), 9.3+.8*i), [(1.7, .42), (1.95, .22), (2.08, 0)], SALT, 12)      # salt raked into heaps along the east side
    [tube([(9.6, 12.4, 1.8), (8.2, 14.3, 2.6)], .035, WOOD), box(9.35, 9.85, 12.3, 12.45, 1.72, 1.9, WOOD)]
    box(x0-.75, x0-.08, 8.5, 13.3, 1.12, 1.2, PLANK); [box(a-.05, a+.05, b-.05, b+.05, .25, 1.12, WOOD) for a in (3.35,) for b in (8.6, 10.9, 13.2)]
    # flue from the fire chamber, and the covered brick channel for heat from outside
    bricks(8.7, 10.1, 5.6, 8.6, .25, 1.15); [box(8.7-.04, 10.14, 5.75+.55*k, 6.2+.55*k, 1.15, 1.22, CONC) for k in range(5)]
    # heat from a Heat Source: a covered brick channel from the east edge into a chamber beside the pan
    bricks(12., 18., 10.66, 11.34, .25, 1.6); [box(12.02+.5*k, 12.49+.5*k, 10.58, 11.42, 1.6, 1.72, CONC) for k in range(12)]; bricks(11.28, 12., 10.4, 11.6, .25, 1.75); box(11.24, 12.04, 10.36, 11.64, 1.75, 1.85, CONC); box(17.985, 18., 10.82, 11.18, .95, 1.5, DARK); [box(17.94, 18., q, q+.07, .85, 1.6, RUST) for q in (10.72, 11.21)]; box(17.94, 18., 10.72, 11.28, 1.5, 1.6, RUST)
    # the grain screw
    a, b = V((4.35, 8.95, 1.9)), V((3.85, 4.4, 6.35)); tube([a, b], .17, FADE[4]); [tube([a.lerp(b, t-.012), a.lerp(b, t+.012)], .22, RUST) for t in (.02, .33, .66, .98)]; tube([b, b-U*.75], .15, FADE[4]); u = (b-a).normalized(); tube([b, b+u*.55], .2, FADE[6]); tube([(4.1, 7., .25), (4.1, 6.68, 3.95)], .05, WOOD); tube([(4.5, 7., .25), (4.12, 6.68, 3.95)], .05, WOOD); tub(4.05, 4.75, 8.72, 9.2, 1.4, 1.86, ZINC)
def dust():
    """The damp air of the drum goes through a round bin that catches the salt dust, then into the chimney."""
    c = (1.75, 9.55+1.15); r = .72; pipe([(3.9, 3.6, 5.9), (3.9, 3.6, 6.9), (1.75, 3.6, 6.9), (1.75, 10.0, 6.9), (1.75, 10.0, 6.4)], .24, ZINC, .5, (1, 0)) if False else pipe([(3.6, 3.7, 6.1), (3.6, 3.7, 7.1), (1.75, 3.7, 7.1), (1.75, 10.7, 7.1), (1.75, 10.7, 6.5)], .25, ZINC, .5, (1, 1)); revolve(c, [(3.1, .13), (4.6, r), (6.3, r), (6.5, .4), (6.5, 0)], ZINC, 32); [ring(c, r, r+.05, z, RUST, .08) for z in (4.62, 6.1)]; [box(c[0]+a-.06, c[0]+a+.06, c[1]+b-.06, c[1]+b+.06, .25, 5.0, WOOD) for a in (-.62, .62) for b in (-.62, .62)]; revolve(c, [(1.55, .36), (2.4, .36), (2.4, 0)], FADE[1], 24); tube([(*c, 2.35), (*c, 3.15)], .1, RUST); boards(c[0]-.75, c[0]+.75, c[1]-.75, c[1]+.75, 1.5); box(1.05, 1.13, 3.4, 4., .25, 6.8, WOOD) if False else None; [box(1.62, 1.88, y-.05, y+.05, 6.72, 6.84, WOOD) for y in (7.9,)]; box(1.7, 1.8, 7.05+.8, 7.95, 3.6, 6.75, WOOD) if False else None
    # tin chimney on a brick foot: three lengths of different sheet, stays of wire
    s = (2.1, 13.8); bricks(1.3, 2.9, 13.0, 14.6, .25, 2.2); box(1.22, 2.98, 12.92, 14.68, 2.2, 2.32, CONC); [revolve(s, [(a, .5), (b, .46), (b, .4), (a, .44)], m, 32) for a, b, m in ((2.3, 5.4, RUST), (5.3, 8.2, FADE[3]), (8.1, 11., RUST))]; [ring(s, .46, .58, z, DARK, .12) for z in (2.32, 5.3, 8.1, 10.8)]; bricks(2.9, 4.0, 12.2, 13.2, .25, 1.25); box(2.4, 4.0, 12.15, 13.25, 1.25, 1.33, CONC); bricks(2.4, 2.95, 12.2, 13.1, .25, 1.25)
    pipe([(2.47, 10.7, 5.6), (3.0, 10.7, 5.6), (3.0, 13.8, 5.6), (2.55, 13.8, 5.6)], .2, ZINC, .35, (0, 1)); [tube([(*s, 8.15), q], .015, DARK) for q in ((.3, 17.6, .3), (5.2, 17.6, .3), (.3, 9.9, .3))]
def shed():
    """Sacks of salt under a tin roof on posts; the scales; an old tarpaulin."""
    x0, x1, y0, y1 = 5.6, 12.1, 14.6, 17.6; [box(a-.09, a+.09, b-.09, b+.09, .25, h, WOOD) for a in (x0+.1, 8.85, x1-.1) for b, h in ((y0+.1, 3.7), (y1-.1, 2.9))]; [box(x0, x1, b-.07, b+.07, h-.05, h+.1, WOOD) for b, h in ((y0+.1, 3.7), (y1-.1, 2.9))]; n = 9; [mesh([(x0-.2+(x1-x0+.4)*i/n, y0-.25, 3.92+.02*(i % 2)), (x0-.2+(x1-x0+.4)*(i+1)/n+.03, y0-.25, 3.92+.02*(i % 2)), (x0-.2+(x1-x0+.4)*(i+1)/n+.03, y1+.2, 3.+.02*(i % 2)), (x0-.2+(x1-x0+.4)*i/n, y1+.2, 3.+.02*(i % 2))], [(0, 1, 2, 3), (3, 2, 1, 0)], (CORR, FADE[1], CORR, ZINC, CORR, FADE[2], CORR, FADE[0], ZINC)[i]) for i in range(n)]
    boards(x0+.3, x1-.3, y0+.5, y1-.3, .4); g = random.Random(4); [loft(x0+.5+.72*i, x0+1.15+.72*i, y0+.65+1.*j, y0+1.55+1.*j, .1, [(.4+.2*k, .05), (.47+.2*k, 0), (.53+.2*k, 0), (.6+.2*k, .05)], SACK) for i in range(8) for j in range(2) for k in range((5, 5, 4, 5, 3, 4, 2, 1)[i])]
def butt():
    """Rainwater on a timber stand, for the washing bath."""
    c = (16.3, 16.2); [box(c[0]+a-.11, c[0]+a+.11, c[1]+b-.11, c[1]+b+.11, .25, 3., WOOD) for a in (-.85, .85) for b in (-.85, .85)]; [tube([(c[0]+a, c[1]-.85, .5), (c[0]-a, c[1]-.85, 2.8)], .05, RUST) for a in (-.85, .85)]; [box(c[0]-1.05, c[0]+1.05, c[1]+b-.09, c[1]+b+.09, 2.85, 3.02, WOOD) for b in (-.85, 0, .85)]; vat(c, 1.05, 3.05, 5.1, STAVE, 4); pipe([(17.15, 16.2, 3.4), (17.5, 16.2, 3.4), (17.5, 16.2, 2.15), (17.5, 7.9, 2.15), (16.7, 7.9, 2.15), (16.7, 7.9, 1.4)], .07, RUST, .2, (1, 0)); [prop(17.5, y, 2.08, WOOD) for y in (10.2, 14.8)]


with part("slab"): pad(0, 18, 0, 18)
box(-400, 500, -400, 500, -.3, -.02, GROUND)
for n_, f_ in (("drum", drum_), ("cradle", cradle), ("fire", fire), ("west hood", west_hood), ("east hood", east_hood), ("screen", screen), ("lift and silo", lift_and_silo), ("shredder", shredder), ("brine", brine), ("dust", dust), ("shed", shed), ("butt", butt)):
    with part(n_): f_()
MARKS = dict(drum=(8.4, 3.0, 4.7), fire=(7.55, 2.2, 1.7), hood=(13.2, 2.5, 3.6), shred=(16.2, 1.6, 3.2), wash=(16.5, 5.2, 1.4), screen=(13.0, 8.6, 1.6), heat=(17.6, 10.7, 1.7), silo=(16.2, 12.2, 5.2), chim=(2.4, 13.5, 9.6), vat=(1.6, 4.7, 2.4), cyc=(2., 10.1, 5.6), pan=(6.4, 11.4, 1.75), auger=(3.7, 4.3, 6.7), shed=(8.6, 17.7, 2.2), butt=(16.6, 17.2, 4.2))
TAIL = GRA[GRA.index("\nfor c_ in bpy.data.curves")+1:]; exec(TAIL.replace("people((5.2, .28), (17.2, 10.2))", "people((6.2, .5), (17.3, 9.9))").replace('view("front", FRONT, (9, 9, 9.7), 40, 1360, 1040)', 'view("front", FRONT, (9, 9, 4.3), 28.5, 1360, 1040)').replace('view("back", BACK_, (9, 9, 9.7), 40, 1360, 1040)', 'view("back", BACK_, (9, 9, 4.3), 28.5, 1360, 1040); "same" in only and view("same", FRONT, (9, 9, 9.7), 40, 1360, 1040)'))
