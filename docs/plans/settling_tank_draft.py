"""Free drafts at true scale: the Settling Tank in two grades on 20 x 26 m (gauntlet, 28 December 2026). Muddy liquid rises into a round well in the middle of a basin 15 m
across, the solids sink, a bridge that turns on the rim drags a rake through them to a pit in the middle; clear liquid runs over a toothed weir. The mud is pressed to cakes.
blender -b --factory-startup --python docs/plans/settling_tank_draft.py -- g1|g2 FOLDER [plain front back near:NAME:(aim):width:(direction)] [sweep] [clash] [hang] [walk] [box:NAME:x0,x1,y0,y1,z0,z1]
python3 docs/plans/settling_tank_draft.py sheet FOLDER        joins the pictures into gauntlet/settling_tank/draft.jpg and copies the plain ones"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
TO = HERE/"gauntlet/settling_tank"


def sheet(D):
    import json, shutil
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n); INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
    W, H = 1700, 1300; o = Image.new("RGB", (W*2, H*2+400), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Settling Tank, grades 1 and 2 on the same 20 x 26 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The bridge turns slowly round the basin on wheels and drags a comb of rakes through the water; the mud is pressed to cakes behind it.", font=F(34), fill=GREY)
    for i, (head, a, b, tags, rear) in enumerate(TEXT):
        g = f"g{i+1}"; im = Image.open(D/f"front_{g}.png").convert("RGB"); m, n = (json.load(open(D/f"{v}_{g}.png.json")) for v in ("front", "back")); X = W*i
        o.paste(im.resize((W, H), Image.LANCZOS), (X, 160)); o.paste(Image.open(D/f"back_{g}.png").convert("RGB").resize((W, H), Image.LANCZOS), (X, H+400)); print(g, "top", round(m["top"], 2)); shutil.copy(D/f"plain_{g}.png", TO/f"draft_{g}_plain.png")
        for Y, k, q, (t, x, y) in [(160, m, q, v) for q, v in tags.items()]+[(H+400, n, q, v) for q, v in rear.items()]:
            p = (X+k[q][0]*W, Y+(1-k[q][1])*H); w = d.textlength(t, F(30, 1))+24; x += X; y += Y; d.line((*p, x if x > p[0] else min(p[0], x+w), y+23), fill="white", width=3); d.ellipse((p[0]-6, p[1]-6, p[0]+6, p[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+46), 7, fill=INK); d.text((x+12, y+6), t, font=F(30, 1), fill="white")
        d.text((X+40, H+186), head, font=F(44, 1), fill=INK); [d.text((X+40, H+246+44*j), t, font=F(33), fill=GREY) for j, t in enumerate((a, b))]; d.text((X+40, H*2+330), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((X, 160, X, H*2+400), fill=PAPER, width=8)
    o.resize((W*2*3//4, (H*2+400)*3//4), Image.LANCZOS).save(TO/"draft.jpg", quality=90)


TEXT = (("G1, Tech Level 2: 6.9 m tall", "Patched basin on brick piers, timber bridge with an old motor and a flat belt. Closed drum for fuel,", "open filter press, sand spiral; lime and flocculant run down from the platform on the left.",
         dict(bridge=("the bridge turns", 1390, 700), rake=("comb of rakes", 470, 1130), drive=("motor, belt, wheel on the rim", 1130, 1000), well=("feed well", 270, 1060), weir=("toothed weir", 760, 1200), mix=("mixing tank", 20, 420), dose=("flocculant, lime", 60, 300), silo=("lime store", 230, 170), drum=("closed drum for fuel", 20, 1130), clay=("clay filters", 1090, 1230), clear=("clear water", 1470, 520), sand=("sand filters", 1470, 620), head=("wash water", 1430, 240), press=("filter press", 1080, 150), lift=("lift", 620, 40), screen=("screen", 1000, 60), box=("clear water out of the rim", 1270, 890)),
         dict(press=("filter press", 960, 1240), belt=("belt: cakes, sand, soil", 60, 1010), spiral=("sand spiral", 560, 1240), lift=("spoil and sand in", 1250, 1190), ret=("dirty water back to the start", 1130, 1100), silo=("lime store", 1480, 930), head=("wash water tank", 60, 400), clear=("clear water tank", 330, 330), mudt=("mud tank", 1380, 300), power=("switchboard", 60, 1160))),
        ("G2, Tech Level 4: 10.8 m tall", "Twice the output: a ring of inclined plates in the basin, a larger well, a taller lime silo, a steel bridge", "driven at both ends. Adds a closed plate settler, a covered press and its hydraulics.",
         dict(bridge=("the bridge turns", 1390, 700), drive=("a drive at each end", 1230, 990), rake=("comb of rakes", 300, 1130), ring=("+ ring of inclined plates", 400, 1210), well=("larger feed well", 200, 1050), mix=("mixing tank", 20, 480), dose=("flocculant, lime", 30, 330), silo=("lime silo", 200, 170), drum=("closed drum", 20, 1200), plates=("+ closed plate settler", 850, 1230), clay=("clay filters", 1330, 1150), clear=("clear water", 1470, 520), sand=("sand filters", 1470, 620), head=("wash water", 1430, 60), press=("+ covered filter press", 1000, 120), lift=("lift", 880, 40), power=("+ hydraulics and air", 1180, 190), box=("clear water out of the rim", 1270, 890)),
         dict(press=("+ covered filter press", 940, 1240), belt=("belt: cakes, sand, soil", 60, 1010), spiral=("sand spiral, covered", 520, 1240), lift=("spoil and sand in", 1330, 1190), ret=("dirty water back to the start", 1130, 1120), silo=("lime silo", 1500, 930), head=("wash water tank", 60, 330), clear=("clear water tank", 330, 250), mudt=("mud tank", 1420, 230), power=("+ hydraulics and air", 60, 1160))))
if sys.argv[1:2] == ["sheet"]: sheet(Path(sys.argv[2])); sys.exit()
exec("CON = (HERE"+(HERE/"granulator_draft.py").read_text().split("\nCON = (HERE", 1)[1].split("\n# ---- numbers")[0])      # shapes and paints of the earlier drafts; GR is the grade, P2 picks between them
G = GR if GR == 1 else 3; LX, LY = 20, 26             # the shapes make rusty flanges for 1, steel ones for 3
IRON = mat("dark iron", "4c4844", .7, .3, .2); FADE = [mat(f"faded{i}", h, .7, .05, q) for i, (h, q) in enumerate((("b5ad97", .36), ("8399a2", .32), ("7f937a", .34), ("939690", .32), ("b6b4a9", .36), ("948b74", .32), ("6f838c", .32), ("a09f92", .34)))]; CR, BL, GN, GY, WH, PG, SL, SA = FADE
OX, SMOOTH = mat("light grey enamel", "a5abac", .42, .05), mat("cream enamel", "bab19c", .38, .05)      # pure white is kept for the bridge of grade 2
LID = P2(mat("muddy lid", "776e5f", .85, .05, .36), SMOOTH); MUDDY = P2([mat(f"muddy plate{i}", h, .85, .05, .36) for i, h in enumerate(("8b8676", "6c7f88", "6a7c67", "7b7d75", "958f7e"))], [OX, SMOOTH])
FR = P2(IRON, mat("dark steel frame", "4f575b", .5, .35)); PI = P2(mat("old pipe", "8a8f8f", .55, .4, .2), INOX); BODY = P2(CR, SMOOTH); RL = P2(WOOD, YEL); FLOOR = P2(PLANK, mat("pale grating", "8b9092", .5, .5)); MM = P2(mat("grey-green motor", "6f7a72", .55, .2), BRUSH); LAD = P2(IRON, YEL); PALE = P2(mat("pale timber", "cdc2ad", .85, 0, .06), mat("pure white", "f8f8f5", .3, .04)); PALE2 = mat("pale plank", "b9ae98", .85, 0, .08); BOARD = mat("wet board", "9a907e", .8); GREEN = mat("dark green band", "2f4a3a", .5, .1)
CONCR = mat("clean concrete", "aaa79e", .85); MUD = mat("mud", "5f5646", .6); CAKE = mat("cake", "6f6654", .95); SAND = mat("sand", "b3a583", .95); SOIL = mat("washed soil", "6b5d49", .95); FOAM = mat("falling water", "e6efee", .2); CLOTH = mat("filter cloth", P2("9d9784", "bdb8a8"), .9); SHINE = mat("weir steel", "dfe3e2", .3, .5)
steps_ = steps
def steps(x, y, z0, z1, out, m=None): steps_(x, y, z0, z1, out, m or LAD)
C = (11., 9.); RB, RI, RW = 7.5, 7.32, 6.55; RIM = P2(3.5, 3.9); WL = RIM-.3; CH = WL-.25; FL0 = 2.1; SB = P2(6.1, 5.05); RF = P2(1.25, 1.9); DK = RIM+.7; TH = math.radians(-13); XW = P2(17.7, 17.75); FLO = lambda r: FL0-(RI-r)*.135 if r > 1 else .62


def water(r):
    """Murky brown in the middle, dark and clear at the weir: colour and depth follow the distance from the middle."""
    m = bpy.data.materials.new("water"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]; lin = lambda h: tuple(((int(h[i:i+2], 16)/255)**2.2) for i in (0, 2, 4))+(1,)
    g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeVectorMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = (*C, WL); q = n.new("ShaderNodeVectorMath"); q.operation = "LENGTH"; no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .55; no.inputs["Detail"].default_value = 5; no.inputs["Distortion"].default_value = 1.2
    ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 2.6; ad.inputs[2].default_value = -1.3; su = n.new("ShaderNodeMath"); dv = n.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = RI; c = n.new("ShaderNodeValToRGB"); a = n.new("ShaderNodeValToRGB")
    l.new(g.outputs["Position"], s.inputs[0]); l.new(s.outputs[0], q.inputs[0]); l.new(g.outputs["Position"], no.inputs["Vector"]); l.new(no.outputs[0], ad.inputs[0]); l.new(ad.outputs[0], su.inputs[0]); l.new(q.outputs["Value"], su.inputs[1]); l.new(su.outputs[0], dv.inputs[0]); l.new(dv.outputs[0], c.inputs[0]); l.new(dv.outputs[0], a.inputs[0])
    for ramp, stops in ((c, ((0, "8d7c5c"), (.26, "857859"), (.52, "707259"), (.74, "4c5f58"), (.93, "2f4a4a"))), (a, ((0, "ffffff"), (.45, "f4f4f4"), (.72, "d8d8d8"), (.95, "a8a8a8")))):
        e = ramp.color_ramp.elements; [e.new(.5) for _ in range(len(stops)-2)]
        for k, (p, h) in zip(sorted(e, key=lambda t: t.position), stops): k.position = p; k.color = lin(h)
    l.new(c.outputs[0], b.inputs["Base Color"]); l.new(a.outputs[0], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .12; w = n.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 2.6; w.inputs["Detail"].default_value = 3; bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .35; bu.inputs["Distance"].default_value = .06; l.new(g.outputs["Position"], w.inputs["Vector"]); l.new(w.outputs[0], bu.inputs["Height"]); l.new(bu.outputs[0], b.inputs["Normal"]); return m
WATER_ = water(RI); CLEARW = mat("clear water", "56706f", .1); CLEARW.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .8; FOAMY = mat("light streak", "dfe6e0", .3); FOAMY.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .4
E = random.Random(8); PARTS = {}; MOVE = ("bridge", "tie rods", "carriages", "drive", "comb")      # MOVE: what turns
def arc(c, r0, r1, a0, a1, z0, z1, m, n=6):
    """A bent plate: from r0 to r1, between two angles in degrees."""
    A_ = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; vs = [(c[0]+r*math.cos(a), c[1]+r*math.sin(a), z) for a in A_ for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]; o = mesh(vs, [(4*i+k, 4*i+(k+1) % 4, 4*i+4+(k+1) % 4, 4*i+4+k) for i in range(n) for k in range(4)]+[(3, 2, 1, 0), (4*n, 4*n+1, 4*n+2, 4*n+3)], m); return o
def patched(c, r, zs, ms, k=.4, hoop=None): revolve(c, [(zs[0], 0), (zs[0], r)], ms[0], 48); [revolve(c, [(a, r), (b, r)], ms[i % len(ms)], 48) for i, (a, b) in enumerate(zip(zs, zs[1:]))]; [ring(c, r-.02, r+.05, z-.04, hoop or IRON, .08) for z in zs]; revolve(c, dome(zs[-1], r, k, .1), LID, 48)
def tank(c, r, z0, z1, ms, lid=.12, hoops=3):
    """An upright tank with a flat lid: patched plates at grade 1, one smooth coat at grade 2."""
    if TWO: revolve(c, [(z0, 0), (z0, r), (z1, r), (z1+.05, r+.04), (z1+lid, r-.05), (z1+lid, 0)], ms, 64); [ring(c, r-.01, r+.035, z0+(z1-z0)*(i+.5)/hoops, STEEL, .06) for i in range(hoops)]
    else: [revolve(c, [(z0+(z1-z0)*i/len(ms), r), (z0+(z1-z0)*(i+1)/len(ms), r)], m, 48) for i, m in enumerate(ms)]; [ring(c, r-.02, r+.045, z0+(z1-z0)*i/len(ms)-(.03 if i else -.01), IRON, .07) for i in range(len(ms)+1)]; revolve(c, [(z0, 0), (z0, r)], IRON, 48); revolve(c, [(z1, r+.06), (z1+.05, r+.06), (z1+lid, 0)], PLANK if lid > .1 else IRON, 24)
def staves(c, r, z0, z1, hoops=4):
    n = 28; [arc(c, r-.08, r+(.012 if k % 2 else 0), 360*k/n+.15, 360*(k+1)/n-.15, z0, z1, (STAVE, WOOD, PLANK)[(k*7) % 3], 1) for k in range(n)]; revolve(c, [(z0+.05, 0), (z0+.05, r-.06)], STAVE, 40); [ring(c, r-.01, r+.05, z0+(z1-z0)*(i+.5)/hoops, IRON, .09) for i in range(hoops)]; revolve(c, [(z1-.02, 0), (z1-.02, r+.08), (z1+.05, r+.08), (z1+.4, .2), (z1+.4, 0)], PLANK, 18, False)
def stirrer(x, y, z, r=.2, h=.62): box(x-.3, x+.3, y-.09, y+.09, z-.02, z+.12, FR); tube([(x, y, z+.12), (x, y, z+.3)], r*1.25, FR); motor_((x, y, z+.32), r, h-.3, MM)
def hbeam(a, b, w, h, m): """A straight beam between two points, w wide, h high, its top at the points."""; a, b = V(a), V(b); u = (b-a).normalized(); s = V((-u.y, u.x, 0)).normalized()*w/2; return mesh([p+s*k+U*z for p in (a, b) for z in (-h, 0) for k in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def valve(x, y, z): m = P2(IRON, STEEL); tube([(x, y, z), (x, y, z+.45)], .05, m); ring((x, y), .15, .21, z+.42, m, .05); [tube([(x-a, y-b, z+.445), (x+a, y+b, z+.445)], .022, m) for a, b in ((.18, 0), (0, .18))]
def low(x, y, z): box(x-.16, x+.16, y-.1, y+.1, .25, z, P2(OLDB, CONC))      # a low block under a pipe
def green(a, b, r): tube([a, b], r*1.07, GREEN)


# ---- the basin: what stands still
def basin():
    with part("basin"):
        for k in range(12): a = math.tau*(k+.5)/12; p = at(C, 7.08, a, 0); u, s = V((math.cos(a), math.sin(a), 0))*.32, V((-math.sin(a), math.cos(a), 0))*P2(.42, .5); mesh([p+u*i+s*j+U*z for z in (.24, FL0-.06) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P2(OLDB, CONCR))
        for k in range(8): p = at(C, 3.6, math.tau*(k+.5)/8, 0); box(p.x-.22, p.x+.22, p.y-.22, p.y+.22, .24, FLO(3.6)-.05, P2(OLDB, CONCR))
        revolve(C, [(FL0-.12, RB), (FLO(1.05)-.12, 1.08), (.58, 1.0), (.5, 1.0), (.5, 0)], P2(IRON, CONCR), 96); revolve(C, [(FL0, RI), (FLO(1.001), 1.0), (.62, .92), (.62, 0)], MUD, 96); ring(C, RB-.02, RB+P2(.05, .1), FL0-.14, FR if not TWO else INOX, .16)
        if TWO:
            revolve(C, [(FL0-.12, RB), (RIM-.02, RB), (RIM, RB-.02), (RIM, RI), (FL0, RI)], CONCR, 128); [arc(C, RB-.02, RB+.1, a-1.7, a+1.7, FL0-.05, RIM-.35, CONCR, 2) for a in [7.5+15*k for k in range(24)]]; ring(C, RI-.01, RB+.13, RIM-.32, INOX, .3)
        else:
            revolve(C, [(FL0, RI), (RIM, RI), (RIM, RB-.02), (FL0-.12, RB-.02)], IRON, 96); zz = (FL0-.1, FL0+.68, RIM-.02)
            for j in (0, 1):
                a = 7.*j
                while a < 360+7*j-1: w = E.choice((15, 20, 25)); w = min(w, 360+7*j-a); w = w if 360+7*j-a-w > 8 or 360+7*j-a-w < .1 else 360+7*j-a; arc(C, RB-.03, RB, a+.2, a+w-.2, zz[j], zz[j+1], E.choice((BL, GN, GY, WH, GN, SL, CR, BL))); [tube([at(C, RB-.01, math.radians(a+.7), z), at(C, RB+.025, math.radians(a+.7), z)], .035, IRON) for z in [zz[j]+.12+.18*i for i in range(4)]]; a += w
            [ring(C, RB-.01, RB+.06, z, IRON, .09) for z in (zz[1]-.05, RIM-.1)]
        ring(C, 7.36, 7.46, RIM, STEEL, .06)
        ring(C, RW-.03, RI+.02, WL-.65, SHINE, .05); arc(C, RW-.03, RW, 93.2, 446.8, WL-.62, WL-.02, SHINE, 128); arc(C, RW-.03, RW, 86.8, 93.2, WL-.62, WL-.21, SHINE, 4)
        n = 150; vs = []; [vs.extend((at(C, RW-.04, math.tau*(k+o)/n, z)) for o, z in ((0, WL-.05), (0, WL+.09), (.5, WL-.02), (1, WL+.09), (1, WL-.05))) for k in range(n)]; mesh(vs, [tuple(5*k+i for i in range(5)) for k in range(n) if abs((k+.5)*360/n-90) > 3.6], SHINE)
        ga = math.degrees(math.asin(.35/SB)); arc(C, SB, SB+.05, 90+ga, 450-ga, WL-P2(.28, .98), WL+.22, P2(BOARD, SHINE), 120); [box_(at(C, SB+.04, math.radians(a), WL+.1), at(C, RW-.02, math.radians(a), WL+.1), .07, .08, FR) for a in [15+30*k for k in range(12)]]
        if TWO:              # the ring of inclined plates under the clear water
            for k in [k for k in range(240) if not 85.2-math.degrees(.075) < k*1.5 < 94.8]: a = math.tau*k/240; b = a+.075; mesh([at(C, SB+.1, a, WL-.95), at(C, RW-.1, a, WL-.95), at(C, RW-.1, b, WL-.13), at(C, SB+.1, b, WL-.13)], [(0, 1, 2, 3)], SHINE)
            ring(C, SB+.06, RW-.05, WL-1.02, FR, .05); arc(C, SB+.06, RW-.05, 84.5, 95.5, WL-.97, WL-.95, FR)
    with part("feed well"):
        tube([(*C, .62), (*C, WL+.2)], .3, FR); tube([(*C, WL+.2), (*C, RIM+.12)], .16, FR); ring(C, 0, .36, RIM+.12, STEEL, .08); revolve(C, [(WL-1., RF), (WL+.22, RF), (WL+.22, RF-.07), (WL-1., RF-.07), (WL-1., RF)], P2(STAVE, INOX), 64); [ring(C, RF-.01, RF+.04, z, P2(IRON, STEEL), .08) for z in (WL+.08,)]
        [box_(at(C, .2, math.radians(a), WL+.12), at(C, RF-.03, math.radians(a), WL+.12), .1, .1, FR) for a in (40, 130, 220, 310)]; [tube([at(C, .25, math.radians(a), WL-.45), at(C, .42, math.radians(a), WL-.45)], .14, FR) for a in (0, 90, 180, 270)]
    with part("water"):
        n = 96; revolve(C, [(WL, 0), (WL, .31)], WATER_, 24); revolve(C, [(WL, .32), (WL, SB+.02)], WATER_, n); mesh([at(C, q, g+(math.tau-2*(g-math.pi/2))*k/n, WL) for k in range(n+1) for q in (SB+.02, RW-.05) for g in (math.pi/2+math.asin(.35/q),)], [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(n)], WATER_); revolve(C, [(CH, RW+.01), (CH, RI-.01)], CLEARW, n)
        for k in range(230):
            a = E.uniform(0, math.tau); a += .13 if abs(a-math.pi/2) < .07 else 0; p, q = at(C, RW+.012, a, WL-.04), at(C, RW+.03, a, CH+.01); w = V((-math.sin(a), math.cos(a), 0))*E.uniform(.02, .05); mesh([p-w, p+w, q+w, q-w], [(0, 1, 2, 3)], FOAM)
    with part("scum trough"): box(C[0]-.35, C[0]+.35, C[1]+SB+.02, C[1]+RI+.02, WL-.2, WL-.15, P2(IRON, INOX)); [box(C[0]+k-.03, C[0]+k+.03, C[1]+SB+.02, C[1]+RI+.02, WL-.2, WL+.13, P2(IRON, INOX)) for k in (-.35, .35)]; ga = math.degrees(math.asin(.35/SB)); arc(C, SB, SB+.05, 90-ga, 90+ga, WL-P2(.28, .98), WL-.02, P2(IRON, INOX)); hbeam((C[0], C[1]+SB+.06, WL-.02), (C[0], C[1]+SB+.3, WL-.05), .62, .02, STEEL); box(C[0]-.33, C[0]+.33, C[1]+SB+.05, C[1]+RI, WL-.15, WL-.06, CAKE)
    with part("drop box"): y = C[1]; box(18.46, 18.98, y-.5, y+.5, 1.35, RIM-.16, P2(GN, INOX)); box(18.46, 19.02, y-.54, y+.54, RIM-.16, RIM-.1, P2(IRON, STEEL)); box(18.97, 19.0, y-.3, y+.3, 2.3, RIM-.35, PANE); [box(18.6+k, 18.7+k, y+j-.05, y+j+.05, .25, 1.35, FR) for k in (0, .24) for j in (-.4, .4)]
def box_(a, b, w, h, m): return hbeam(a, b, w, h, m)


# ---- the bridge: what turns
def bridge():
    u, v = V((math.cos(TH), math.sin(TH), 0)), V((-math.sin(TH), math.cos(TH), 0)); O = V((*C, 0)); L_ = lambda s, t, z: O+u*s+v*t+U*z
    def bb(s0, s1, t0, t1, z0, z1, m): return mesh([L_(s, t, z) for z in (z0, z1) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def bt(P, r, m, bend=None): return tube([L_(*p) for p in P], r, m, bend or .001)
    z0, z1 = RIM+.42, RIM+.64; RAIL = P2(PALE, BRUSH)
    with part("bridge"):
        [bb(-7.5, 7.5, t-P2(.09, .1), t+P2(.09, .1), z0, z1, PALE) for t in (-.6, .6)]; n = 52
        for k in range(n): s = -7.8+15.6*k/n; bb(s+.012, s+.288, -.66, .66, z1, DK, P2(E.choice((PALE2, PALE, PALE)), FLOOR) )
        [bb(s-.1, s+.1, -.6, .6, z0+.12, z1-.02, FR) for s in (-5.8, -3.9, -1.95, 1.95, 3.9, 5.8)]; bb(-.5, .5, -.6, .6, z0-.12, z0+.02, FR); bt([(0, 0, RIM+.21), (0, 0, z0-.1)], .3, STEEL)
        for t in (-.62, .62):      # railings; at grade 2 a white lattice girder
            S_ = [-7.7+15.4*k/P2(10, 14) for k in range(P2(11, 15))]
            if TWO: bb(-7.75, 7.75, t-.05, t+.05, DK+1.02, DK+1.12, PALE); [bb(s-.04, s+.04, t-.04, t+.04, DK, DK+1.05, PALE) for s in S_]; [bt([(a, t, DK+(.05 if (i+(a > -.01)) % 2 else 1.02)), (b, t, DK+(1.02 if (i+(a > -.01)) % 2 else .05))], .028, PALE) for i, (a, b) in enumerate(zip(S_, S_[1:]))]
            else: [bb(-7.75, 7.75, t-.03, t+.03, DK+h, DK+h+.09, RAIL) for h in (.5, 1.02)]; [bb(s-.045, s+.045, t-.05, t+.05, DK-.1, DK+1.08, RAIL) for s in S_]
        [bt([(s, -.6, DK+.95), (s, 0, DK+.75), (s, .6, DK+.95)], .02, IRON if not TWO else YEL, .3) for s in (-7.7, 7.7)]
        zt = DK+P2(2.15, 2.5); wt = P2(.1, .11)      # the mast in the middle, with rods to both arms
        [bb(-wt, wt, t-wt, t+wt, z1, zt, PALE) for t in (-.84, .84)]; bb(-wt-.03, wt+.03, -1.1, 1.1, zt-.02, zt+.2, PALE); [bb(-.3, .3, t-.14, t+.14, z0, z1, FR) for t in (-.8, .8)]; [bt([(0, t*.84, zt-.55), (0, t*.3, zt)], .06, PALE) for t in (-1, 1)]
    with part("tie rods"):         # their feet stand on cleats on the main beams, above the beam of the comb and before the drives
        for t in (-1, 1):
            for s in P2((-4.6, -2.3, 2.3, 4.6), (-6.1, -3.3, 3.3, 6.1)): bt([(0, t*.84, zt-.03-.12*(abs(s) < 4)), (s, t*.84, z1+.02)], .035, P2(IRON, BRUSH)); bb(s-.1, s+.1, *sorted((t*.62, t*.92)), z1-.065, z1-.005, FR); bb(s-.05, s+.05, *sorted((t*.79, t*.89)), z1-.01, z1+.07, FR)
    with part("carriages"):
        for e in (-1, 1):          # the carriages with their wheels on the rail
            q = lambda a, b: (min(a*e, b*e), max(a*e, b*e)); bb(*q(7.2, 7.62), -1.02, 1.02, RIM+.27, z0, P2(IRON, PALE)); [bb(*q(a, a+.05), t-.16, t+.16, RIM+.14, RIM+.3, FR) for t in (-.75, .75) for a in (7.2, 7.5)]
            for t in (-.75, .75): bt([(e*7.31, t, RIM+.26), (e*7.43, t, RIM+.26)], .2, STEEL); bt([(e*(7.0 if t < 0 and (e > 0 or TWO) else 7.18), t, RIM+.26), (e*7.58, t, RIM+.26)], .05, STEEL)
    with part("drive"):
        if TWO:                    # both ends driven, cased, with a lamp
            for e in (-1, 1): q = lambda a, b: (min(a*e, b*e), max(a*e, b*e)); bb(*q(6.35, 7.6), -1.5, -.72, DK-.22, DK+.62, SMOOTH); bb(*q(6.45, 7.5), -1.42, -.8, DK+.62, DK+.72, SMOOTH); bb(*q(6.33, 7.62), -1.515, -.71, DK+.12, DK+.3, FR); bb(*q(6.9, 7.1), -.86, -.64, RIM+.12, DK-.2, FR); bt([(e*7.0, -1.2, DK+.7), (e*7.0, -1.2, DK+.95)], .08, YEL); bb(*q(6.4, 7.2), -.75, -.5, z1-.16, z1-.02, FR)
        else:                      # one end driven: motor, flat belt, large pulley and gearbox, chain down to the wheel
            bb(4.9, 7.3, -1.5, -.62, z1-.02, DK, PLANK); [bb(s-.06, s+.06, -1.45, -.5, z0+.105, z1-.02, PALE) for s in (5.1, 7.05)]; [bt([(s, -1.4, z0+.12), (s, -.89, z0+.03)], .035, IRON) for s in (5.1,)]
            zp = DK+.52; bb(5.0, 5.65, -1.28, -.74, DK, DK+.08, IRON); bt([(5.32, -1.2, DK+.32), (5.32, -.76, DK+.32)], .22, TEAL); [bt([(5.32, t-.02, DK+.32), (5.32, t+.02, DK+.32)], .245, TEAL) for t in (-1.12, -1.0, -.88)]; bt([(5.32, -1.44, DK+.32), (5.32, -1.18, DK+.32)], .04, STEEL); bt([(5.32, -1.44, DK+.32), (5.32, -1.32, DK+.32)], .1, STEEL)
            bt([(6.7, -1.42, zp), (6.7, -1.34, zp)], .46, IRON); bt([(6.7, -1.445, zp), (6.7, -1.43, zp)], .36, CR); bt([(6.7, -1.46, zp), (6.7, -1.1, zp)], .06, STEEL); bb(6.45, 6.95, -1.22, -.78, DK, DK+.7, BL)
            [hbeam(L_(5.32, -1.38, DK+.32+k*.1+.01), L_(6.7, -1.38, zp+k*.455+.01), .09, .02, DARK) for k in (-1, 1)]; bt([(6.95, -1.0, DK+.3), (7.05, -1.0, DK+.3)], .1, IRON); bt([(7.0, -.75, RIM+.26), (7.08, -.75, RIM+.26)], .19, IRON); [bt([(7.05, -1.0+k*.1, DK+.3), (7.05, -.75+k*.18, RIM+.26)], .02, DARK) for k in (-1, 1)]
    with part("comb"):
        a0, a1 = RF+.35, SB-.3; sd = .8; f = lambda s: FLO(math.hypot(s, sd))+.34
        for e in (-1, 1):          # the comb behind, the scum board before the bridge: it turns against the clock, seen from above
            side = -e*sd; S_ = [a0+(a1-a0)*k/P2(4, 3) for k in range(P2(5, 4))]; [bb(*sorted((e*s-.06, e*s+.06)), side-.06, side+.06, f(s)-.05, z0+.07, PALE) for s in S_]; bt([(e*1.05, side, f(1.05)), (e*7.0, side, f(7.0))], .065, FR); bb(*sorted((e*(a0-.1), e*(a1+.1))), side-.06, side+.06, z0-.04, z0+.1, PALE); [bb(*sorted((e*s-.05, e*s+.05)), *sorted((side, side*.7)), z0, z0+.07, FR) for s in S_]
            [bt([(e*(a0+.31*k), side, f(a0+.31*k)), (e*(a0+.31*k), side, z0)], .03, P2(IRON, STEEL)) for k in range(1, int((a1-a0)/.31)+1)]; [mesh([L_(e*(s-.24), side-e*.14, f(s)-.2), L_(e*(s+.24), side+e*.14, f(s)-.2), L_(e*(s+.24), side+e*.14, f(s)+.08), L_(e*(s-.24), side-e*.14, f(s)+.08)], [(0, 1, 2, 3)], FR) for s in [1.3+.55*k for k in range(11)]]
            [bt([(e*s, side, WL-.6), (e*s, -side*.9, z0+.05)], .035, FR) for s in (S_[0], S_[-1])]
            sA, sB = RF+.1, math.sqrt((SB-.12)**2-.62**2); tq = lambda s: e*(1.45-.83*(s-sA)/(sB-sA)); sC = math.sqrt((SB-.025)**2-tq(sB+.1)**2)      # the scum board stands aslant, its outer end trails, so that it pushes outwards; a strip of rubber closes the gap to the ring
            hbeam(L_(e*sA, tq(sA), WL+.2), L_(e*sB, tq(sB), WL+.2), .06, .34, P2(PLANK, SHINE)); hbeam(L_(e*(sB-.08), tq(sB-.08)+e*.04, WL+.16), L_(e*sC, tq(sC), WL+.16), .02, .28, DARK)
            for s in (sA+.35, (sA+sB)/2, sB-.35): bb(*sorted((e*s-.04, e*s+.04)), *sorted((tq(s)-.05, tq(s)+.05)), WL+.12, z0+.08, FR); bb(*sorted((e*s-.04, e*s+.04)), *sorted((e*.6, tq(s))), z0-.02, z0+.08, FR)
    for e in (-1, 1):              # the comb's wake
        with part("wake"):
            for r in [RF+.6+.31*k for k in range(int((SB-RF-1.)/.31)) if k % 2]: a = TH+(0 if e > 0 else math.pi)-math.asin(.7/max(r, .8)); q = E.uniform(.25, .6); arc(C, r-.012, r+.012, math.degrees(a-q), math.degrees(a-.02), WL+.004, WL+.008, FOAMY, 8)


# ---- the closed way and the pumps in front
def feed():
    with part("feed line"):
        pipe([(0, 3, LIQ), (.68, 3, LIQ)], .14, PI); inline(1.02, 3, MM); pipe([(1.36, 3, LIQ), (1.75, 3, LIQ), (1.75, 3, .47), (1.75, 6.55, .47), (1.75, 6.55, DK+.3), (1.75, 8.3, DK+.3), (1.75, 8.3, DK-.08)], .14, PI, .22); green((.46, 3, LIQ), (.58, 3, LIQ), .14); tube([(1.75, 2.82, LIQ), (1.75, 3.18, LIQ)], .24, STEEL if TWO else IRON); valve(1.75, 3, LIQ+.12); low(1.75, 5.0, .33); arm((1.75, 7.05, 3.), (1.75, 6.55, 3.)); pipe([(1.75, 3, LIQ), (2.27, 3, LIQ), (2.27, 3, 2.3), (2.65, 3, 2.3)], .12, PI, .18)
    zt = P2(4.5, 5.7); c = (3.85, 3.); r = 1.2
    with part("closed drum"):
        z = [1.55+(zt-1.55)*k/4 for k in range(5)]
        if TWO: revolve(c, [(1.03, .15), (1.18, .8), (1.55, r)]+dome(zt, r, .42, .1), INOX, 72); [ring(c, r-.01, r+.04, q, STEEL, .07) for q in (1.6, 3.1, zt-.1)]; band(c, r, zt-.75, .35, DARK)
        else: [revolve(c, [(a, r), (b, r)], m, 48) for a, b, m in zip(z, z[1:], (GY, GN, SL, BL))]; [ring(c, r-.02, r+.06, q-.04, IRON, .09) for q in z]; revolve(c, [(1.03, .15), (1.18, .8), (1.55, r)], IRON, 48); revolve(c, dome(zt, r, .42, .1), LID, 48); arc(c, r, r+.03, -95, -55, 2.0, 2.7, SA)
        [(lambda p: (box(p.x-.1, p.x+.1, p.y-.1, p.y+.1, .25, 1.75, FR), box(p.x-.18, p.x+.18, p.y-.18, p.y+.18, .25, .3, FR)))(at(c, r*.92, math.tau*(i+.5)/4, 0)) for i in range(4)]; [tube([at(c, r-.1, math.radians(-40), 2.1), at(c, r+k, math.radians(-40), 2.1)], q, m) for k, q, m in ((.14, .3, FR), (.2, .36, P2(IRON, STEEL)))]; relief(c[0]-.35, c[1]+.3, zt+.42); climb(c, r+.13, 90, .25, zt+1.05); u = V((0, 1, 0)); [tube([V((*c, z))+u*(r-.03)+V((-u.y, u.x, 0))*k, V((*c, z))+u*(r+.13)+V((-u.y, u.x, 0))*k], .035, FR) for z in (2.2, zt-.4) for k in (-.225, .225)]
        green((3.85, 1.4, 1.2), (3.85, 1.4, 1.34), .1)
    with part("vent and charcoal drum"):
        q = (6.25, 1.6); rq = P2(.5, .6); zq = P2(2.3, 2.7); pipe([(3.85, 3, zt+.46), (3.85, 3, zt+.95), (3.85, 1.6, zt+.95), (6.25, 1.6, zt+.95), (6.25, 1.6, zq+.1)], .08, PI, .2); green((3.85, 2.2, zt+.95), (3.85, 2.32, zt+.95), .08); [box(6.25+a*.33-.06, 6.25+a*.33+.06, 1.6+b*.33-.06, 1.6+b*.33+.06, .25, .9, FR) for a in (-1, 1) for b in (-1, 1)]
        tank(q, rq, .8, zq, P2((SA, GY), INOX), .1 if not TWO else .08, 2); tube([(6.25+rq-.05, 1.6, 1.1), (6.25+rq+.3, 1.6, 1.1), (6.25+rq+.3, 1.6, zq+.5)], .07, PI, .12); ring((6.25+rq+.3, 1.6), 0, .16, zq+.56, P2(IRON, STEEL), .03); [tube([(6.25+rq+.3+k, 1.6, zq+.45), (6.25+rq+.3+k, 1.6, zq+.57)], .015, STEEL) for k in (-.06, .06)]
    with part("closed way"):
        z = zt-.6; xe = P2(16.85, 14.35); pipe([(3.85, 1.82, z), (3.85, 1.4, z), (3.85, 1.4, .47), (3.85, .5, .47), (xe, .5, .47), (xe, .5, P2(3.2, 2.1)), (xe, 1.4, P2(3.2, 2.1))]+([(19.2, 1.4, 3.2), (19.2, 1.4, 2.8)] if not TWO else [(14.75, 1.4, 2.1)]), .1, PI, .2); [low(x, .5, .37) for x in (6.4, 9.2, 12.4)]; valve(6.0, .5, .5); [arm((3.85, 1.85, q), (3.85, 1.4, q)) for q in P2((2.2,), (1.9, 3.6))]
        TWO or (pipe([(XW, 1.4, 3.2), (XW, 1.4, 2.8)], .1, PI, None, (0, 1)), prop(16.85, .82, 2.2), arm((16.85, .82, 2.1), (16.85, .5, 2.1)))
    if TWO:
        with part("plate settler"):
            x0, x1, y0, y1 = 14.78, 16.95, .78, 2.02; box(x0, x1, y0, y1, 1.7, 3.35, INOX); loft(x0, x1, y0, y1, .02, [(3.35, 0), (3.55, .2)], SMOOTH); funnel((x0, x1, y0, y1), 1.7, (15.72, 16.02, 1.25, 1.55), .82, INOX); box(x0-.03, x1+.03, y0-.03, y1+.03, 1.66, 1.74, STEEL); box(x0-.03, x1+.03, y0-.03, y1+.03, 3.3, 3.38, STEEL); [post(x, y, 1.72, FR, .08) for x in (x0+.1, x1-.1) for y in (y0+.1, y1-.1)]
            box(15.05, 16.7, y0-.05, y0-.02, 1.95, 3.15, INSIDE); [mesh([(15.1+.13*k, y0-.07, 2.0), (15.1+.13*k+.02, y0-.07, 2.0), (15.1+.13*k+.52, y0-.07, 3.1), (15.1+.13*k+.5, y0-.07, 3.1)], [(0, 1, 2, 3)], SHINE) for k in range(9)]; box(15.05, 16.7, y0-.1, y0-.085, 1.95, 3.15, GLASS_); [box(a, b, y0-w_, y0-.02, c_, d, FR) for a, b, c_, d, w_ in ((14.98, 15.08, 1.88, 3.22, .13), (16.68, 16.78, 1.88, 3.22, .13), (15., 16.76, 1.9, 1.97, .12), (15., 16.76, 3.13, 3.2, .12))]; relief(15.3, 1.7, 3.6)
        with part("closed way"): pipe([(16.95, 1.4, 3.1), (19.2, 1.4, 3.1), (19.2, 1.4, 2.8)], .1, PI, .16); pipe([(XW, 1.4, 3.1), (XW, 1.4, 2.8)], .1, PI, None, (0, 1))
        with part("mud drains"): pipe([(15.87, 1.4, .85), (15.87, 1.4, .47), (15.87, 3, .47), (11.7, 3, .47), (11.7, 1.7, .47), (11, 1.7, .47)], .1, PI, .16, (1, 0)); low(13.4, 3, .37); valve(15.87, 2.5, .5)
    with part("clay filters"):      # the east one leads into the west one's pipe, so that one valve at x 18.5 shuts both
        for i, x in enumerate((XW, 19.2)):
            if TWO: upright((x, 1.4), .64, 1.55, 2.5, INOX, 4, .25, .42); band((x, 1.4), .64, 1.9, .25, DARK)
            else: q = (x, 1.4); revolve(q, [(1.3, .15), (1.4, .4), (1.55, .62), (2.0, .62)], (GN, GY)[i], 40); revolve(q, [(2., .62)]+dome(2.5, .62, .4, .1), (SA, BL)[i], 40); [ring(q, .6, .67, z, IRON, .07) for z in (1.52, 1.97, 2.46)]; [box(x+a*.4-.06, x+a*.4+.06, 1.4+b*.4-.06, 1.4+b*.4+.06, .25, 1.6, FR) for a in (-1, 1) for b in (-1, 1)]
            tube([(x, .86, 2.05), (x, .68, 2.05)], .24, P2(IRON, STEEL)); pipe([(x, 1.4, 1.33), (x, 1.4, LIQ)]+([(XW, 3, LIQ)] if i == 0 else [(19.2, 2.3, LIQ), (XW, 2.3, LIQ)]), .1, PI, .16, (1, 0)); relief(x-.1, 1.4+.34, 2.7)
    with part("clear outlet"): pipe([(XW, 3, LIQ), (20, 3, LIQ)], .13, PI, None, (0, 1)); tube([(XW, 2.86, LIQ), (XW, 3.14, LIQ)], .16, PI); valve(18.5, 3, LIQ+.1); green((19.62, 3, LIQ), (19.76, 3, LIQ), .13)
    TWO or clay_store()
    with part("mud to the edge"):
        pipe([(11, 8.1, LIQ), (11, 1.34, LIQ)], .16, PI); inline(11, 1.0, MM); pipe([(11, .66, LIQ), (11, 0, LIQ)], .15, PI, None, (0, 1)); [low(11, y, LIQ-.15) for y in (3.9, 6.4)]; valve(11, 2.55, LIQ+.12)
    with part("mud drains"): pipe([(3.85, 3, 1.07), (3.85, 3, .47), (10.3, 3, .47), (10.3, 1.7, .47), (11, 1.7, .47), (11, 1.7, .78)], .1, PI, .16, (1, 0)); low(8.4, 3, .37); valve(5.9, 3, .5)
def clay_store():
    with part("clay sacks"): box(14.7, 16.3, .95, 2.05, .25, .4, PLANK); [box(14.75+.52*i+(.05 if k % 2 else 0), 15.22+.52*i+(.05 if k % 2 else 0), 1.0+.52*j, 1.46+.52*j, .4+.2*k, .585+.2*k, mat("sack", "8f8772", .95) if (i+j+k) % 3 else CLOTH) for k in range(4) for i in range(3) for j in range(2)]


# ---- the dosing tower on the west side
def dosing():
    z = DK; ze = 15.55
    with part("tower"):
        [post(x, y, z-.2, P2(WOOD, FR), .1) for x in (.72, 2.83) for y in (7.15, 10.75, 13.35, 15.4)]; [box(.55, 3.0, y-.1, y+.1, z-.42, z-.18, P2(WOOD, FR)) for y in (7.15, 10.75, 13.35, 15.4)]; [box(x-.09, x+.09, 7.0, ze, z-.3, z-.1, P2(WOOD, FR)) for x in (.72, 2.83)]
        n = 26
        for i in range(n): a, b = 7.+(ze-7.)*i/n+.01, 7.+(ze-7.)*(i+1)/n-.01; box(.5, 3.04, a, b, z-.11, z, P2(E.choice((PLANK, WOOD)), FLOOR))
        fence([(.55, 7.05), (.55, 15.5), (3.0, 15.5), (3.0, 11.55)], z, RL); fence([(3.0, 9.95), (3.0, 7.05)], z, RL); fence([(2.2, 7.05), (.55, 7.05)], z, RL); tube([(3.0, 9.95, z+.95), (3.0, 10.75, z+.8), (3.0, 11.55, z+.95)], .02, IRON); tube([(3.07, 10.1, z-.02), (3.07, 11.4, z-.02)], .035, STEEL); box(3.05, 3.09, 10.12, 11.38, z, z+.55, P2(PALE2, FLOOR)); [box(3.09, 3.11, y-.04, y+.04, z, z+.5, FR) for y in (10.4, 11.1)]; box(2.9, 2.98, 9.84, 9.98, z+.85, z+1.12, P2(GY, YEL)); tube([(2.9, 9.91, z+1.0), (2.86, 9.91, z+1.0)], .045, DARK); steps(2.6, 6.93, .25, z+1.1, (0, -1), RL); [tube([(2.6+k, 6.93, q), (2.6+k, 7.1, q)], .035, FR) for q in (z-.05,) for k in (-.22, .22)]; [tube([(x, 7.2 if s else 10.7, .4), (x, 10.7 if s else 7.2, z-.45)], .05, FR) for x in (.72,) for s in (0, 1)]; [tube([(x, 10.8, .4), (x, 13.3, z-.45)], .05, FR) for x in (.72,)]
    c = (1.75, 9.); r = 1.12
    with part("mixing tank"):
        tank(c, r, 2.05, z-.14, P2((SL, CR, GN), INOX), .04, 3); [box(.6, 2.92, y-.1, y+.1, 1.8, 2.05, FR) for y in (8.35, 9.65)]; [box(x-.09, x+.09, 7.2, 10.75, 1.6, 1.8, FR) for x in (.72, 2.83)]; box(c[0]-.45, c[0]+.45, 9.0-.1+.25, 9.0+.1+.25, z, z+.08, FR); stirrer(c[0], 9.25, z+.05, .22, .85); green((1.75, 7.3, DK+.3), (1.75, 7.44, DK+.3), .14)
    with part("feed under the basin"):
        pipe([(1.75, 9, 2.08), (1.75, 9, LIQ), (10.05, 9, LIQ)], .22, PI, .36, (1, 1)); [low(x, 9, LIQ-.21) for x in (3.3, 5.6, 8.0)]; tube([(10.0, 9, LIQ), (10.8, 9, LIQ)], .22, PI); valve(3.0, 9, LIQ+.2)
    for i, (y, m) in enumerate(((12.3, P2((GN, GY), SMOOTH)), (14.4, P2((BL, SA), SMOOTH)))):
        with part("dosing tanks"): h = P2(1., 1.55); tank((1.5, y), .85, z+.05, z+.05+h, m, .06, 2); stirrer(1.5, y-.1, z+.1+h, .17, .72); pipe([(1.75, 11.5, z+.22), (1.75, 9.85, z+.22), (1.75, 9.85, z-.08)], .05, PI, .12) if i == 0 else pipe([(1.75, 14.2, z+.03), (1.75, 14.2, z-.6), (1.75, 10.1, z-.6)], .05, PI, .12)
    with part("water for the doses"):      # a small pump lifts clear water from the channel into both tanks
        h = P2(1., 1.55); x, zp, T = 3.27, WL-.5, z+2.1; pipe([(C[0]-RB+.05, 9, zp), (x, 9, zp), (x, 11.9, zp), (x, 11.9, .58), (x, 12.47, .58)], .05, PI, .1); pipe([(x, 12.73, .58), (x, 13.3, .58), (x, 13.3, T), (1.95, 13.3, T)], .05, PI, .1); pipe([(1.95, 12.7, z+.02+h), (1.95, 12.7, T), (1.95, 14.0, T), (1.95, 14.0, z+.02+h)], .05, PI, .1)
        box(x-.17, x+.17, 12.42, 12.78, .25, .42, P2(OLDB, CONC)); tube([(x, 12.6, .42), (x, 12.6, .76)], .14, FR); tube([(x, 12.6, .76), (x, 12.6, 1.25)], .11, MM); tube([(x, 12.6, 1.25), (x, 12.6, 1.31)], .13, FR); [arm((2.83, 13.3, q), (x, 13.3, q)) for q in (2.2, z-.2)]; arm((2.83, 10.75, zp), (x, 10.75, zp))
def lime():
    c = (1.5, 18.); r = P2(1.08, 1.22); z1 = P2(5.9, 9.6); zt = z1+P2(.75, .5)
    with part("lime silo"):
        if TWO: revolve(c, [(1.62, .2), (2.9, r), (z1, r), (z1+.05, r+.04), (z1+.1, r+.04), (z1+.45, .5), (z1+.45, 0)], SMOOTH, 72); [ring(c, r-.01, r+.04, q, STEEL, .07) for q in (2.95, 5.2, 7.4)]; band(c, r, z1-1.1, .5, DARK); box(c[0]-.4, c[0]+.4, c[1]-.4, c[1]+.4, z1+.42, z1+1.1, INOX); tube([(c[0], c[1], z1+1.1), (c[0], c[1], z1+1.22)], .15, STEEL); rail(c, r-.08, z1+.1, math.radians(20), math.radians(340), YEL)
        else: Z = [2.9+(z1-2.9)*k/3 for k in range(4)]; revolve(c, [(1.62, .2), (2.9, r)], IRON, 48); [revolve(c, [(p, r), (q, r)], m, 48) for p, q, m in zip(Z, Z[1:], (GY, GN, BL))]; [ring(c, r-.02, r+.05, q-.04, IRON, .08) for q in Z]; revolve(c, [(z1, r+.06), (z1+.05, r+.06), (z1+.62, .25), (z1+.75, .25), (z1+.75, 0)], LID, 24, False)
        [(lambda p: (box(p.x-.09, p.x+.09, p.y-.09, p.y+.09, .25, 3.1, FR), box(p.x-.16, p.x+.16, p.y-.16, p.y+.16, .25, .3, FR)))(at(c, r*.9, math.tau*(i+.5)/4, 0)) for i in range(4)]; climb(c, r+.13, 0, .25, z1+P2(.3, 1.2)); [tube([(c[0]+r-.03, c[1]+k, q), (c[0]+r+.13, c[1]+k, q)], .035, FR) for q in P2((3.1, 5.5), (3.1, 6.2, 9.2)) for k in (-.225, .225)]
        pipe([(1.5, 19.42, 1.1), (1.5, 19.42, z1+P2(.88, .75))]+P2([(1.5, 18, z1+.88), (1.5, 18, z1+.72)], [(1.5, 18.38, z1+.75)]), .07, P2(PI, INOX), P2(.12, .2)); [arm((1.5, 18+r-.04, q), (1.5, 19.42, q)) for q in P2((3.4, 5.4), (4., 7., 9.2))]
    with part("lime screw"):
        zl = DK+.11+P2(1., 1.55); zs = zl+1.55; y = 16.2; tube([(1.5, 18, 1.75), (1.5, 18, 1.35)], .17, FR); tube([(1.5, 18.35, 1.25), (1.5, y-.15, 1.25)], .17, P2(SA, INOX)); lie(1.5, 18.42, 1.25, .16, .38, MM, (0, 1)); tube([(1.5, y, 1.1), (1.5, y, zs)], .16, P2(SA, INOX)); [tube([(1.5, y, q), (1.5, y, q+.08)], .22, P2(IRON, STEEL)) for q in (1.5, 3.4, 5.2, zs-.1)]; lie(1.72, y, zs-.14, .13, .32, MM); [tube([(1.5+k, y, q), (1.5+k, 17.0, q)], .035, FR) for q in P2((4.6,), (4.6, 6.4)) for k in (-.12, .12)]; tube([(1.5, y, zs-.2), (1.5, 14.95, zs-.2-1.25)], .14, P2(SA, INOX)); tube([(1.5, 14.95, zl+.2), (1.5, 14.95, zl-.03)], .15, P2(IRON, STEEL)); arm((1.5, 15.5, DK-.14), (1.5, y, DK-.14)); low(1.5, 17.2, 1.1)


# ---- clear water in the north-east
def clear():
    with part("drop pipe"): pipe([(18.72, 9.5, 1.7), (18.72, 15.75, 1.7), (15.2, 15.75, 1.7), (15.2, 17.2, 1.7)], .18, PI, .34); [prop(18.72, y, 1.52) for y in (11.6, 14.2)]; prop(16.6, 15.75, 1.52); valve(17.6, 15.75, 1.85)
    c = (15.2, 18.7); r = 1.5; zt = P2(3.2, 3.5)
    with part("clear tank"): skirt(c, r, zt-.1, SMOOTH, .2, .25) if TWO else patched(c, r, [.27, 1.2, 2.1, 3.1], (SL, GN, BL), .16); tube([(15.2, 18.7, zt+.05), (15.2, 18.7, zt+.45)], .18, FR); TWO and band(c, r, 2.6, .4, DARK); xl = P2(13.55, 13.28); steps(xl, 18.7, .25, zt+.5, (-1, 0)); [tube([(xl, 18.7+k, q), (13.75, 18.7+k, q)], .035, FR) for q in (1.4, 2.5) for k in (-.22, .22)]
    with part("clear pump"): pipe([(16.68, 18.7, LIQ), (17.1, 18.7, LIQ)], .13, PI, None, (1, 0)); inline(17.35, 18.7, MM); pipe([(17.71, 18.7, LIQ), (18.02, 18.7, LIQ), (18.02, 18.7, 3.1)], .12, PI, .2, (0, 0)); pipe([(18.02, 17.9, 3.1), (18.02, 22.1, 3.1), (18.02, 23.35, 3.1), (18.02, 23.35, P2(4.55, 6.3))], .11, PI, .22, (1, 1)); [pipe([(18.02, y, 3.1), (18.5, y, 3.1)], .1, PI, None, (0, 1)) for y in (17.9, 19.45)]; z = P2(3.62, 4.4); tube([(18.02, 23.35, z), (18.02, 23.35, z+.34)], .17, P2(IRON, STEEL)); [tube([(18.02, 23.35, q), (18.02, 23.35, q+.06)], .21, P2(IRON, STEEL)) for q in (z-.05, z+.33)]      # the thick piece is a non-return valve
    with part("sand filters"):
        for i, y in enumerate((17.9, 19.45)):
            q = (19.2, y); zt_ = P2(3.4, 3.9)
            if TWO: upright(q, .7, 1.6, zt_, INOX, 4, .25, .4); band(q, .7, 2.2, .3, DARK)
            else: revolve(q, [(1.32, .15), (1.42, .45), (1.6, .7), (2.2, .7)], (SL, GN)[i], 40); revolve(q, [(2.2, .7), (2.8, .7)], (GY, CR)[i], 40); revolve(q, [(2.8, .7)]+dome(zt_, .7, .4, .1), (BL, SL)[i], 40); [ring(q, .68, .75, z, IRON, .07) for z in (1.57, 2.17, 2.77, zt_-.03)]; [box(q[0]+a*.45-.06, q[0]+a*.45+.06, y+b*.45-.06, y+b*.45+.06, .25, 1.7, FR) for a in (-1, 1) for b in (-1, 1)]
            pipe([(19.2, y, 1.36), (19.2, y, .47)], .1, PI, .1, (1, 0)); relief(19.3, y+.25, zt_+.22); [tube([(18.55, y, 2.5), (18.55-k, y, 2.5)], q, m) for k, q, m in ((.1, .22, FR), (.16, .27, P2(IRON, STEEL)))]
    with part("clear line"): pipe([(19.2, 19.45, .47), (19.2, 3, .47), (19.2, 3, LIQ)], .12, PI, .2, (1, 0)); [low(19.2, y, .35) for y in (5., 7.6, 12.6, 15.2)]; valve(19.2, 4.2, .57); [green((19.2, y, .47), (19.2, y+.14, .47), .12) for y in (6.4, 13.6)]
    c = (18.02, 23.9); r = P2(1.6, 1.7); z0, z1 = P2((4.5, 6.35), (6.2, 9.2))
    with part("head tank"):
        [post(c[0]+a*1.12, c[1]+b*1.12, z0-.2, P2(WOOD, FR), .11) for a in (-1, 1) for b in (-1, 1)]; [box(c[0]-1.35, c[0]+1.35, c[1]+b*1.12-.1, c[1]+b*1.12+.1, z0-.25, z0-.02, P2(WOOD, FR)) for b in (-1, 0, 1)]; [box(c[0]+a*1.12-.09, c[0]+a*1.12+.09, c[1]-1.3, c[1]+1.3, z0-.45, z0-.23, P2(WOOD, FR)) for a in (-1, 1)]
        [tube([(c[0]+a*1.12, c[1]-s*1.05, .5), (c[0]+a*1.12, c[1]+s*1.05, z0-.5)], .05, FR) for a in (-1, 1) for s in (-1, 1)]; [tube([(c[0]-s*1.05, c[1]+1.12, .5), (c[0]+s*1.05, c[1]+1.12, z0-.5)], .05, FR) for s in (-1, 1)]
        if TWO: revolve(c, [(z0-.02, 0), (z0-.02, r)]+dome(z1, r, .3, .1), OX, 72); [ring(c, r-.01, r+.04, q, STEEL, .07) for q in (z0+.05, z0+1.5, z1-.1)]; band(c, r, z1-.95, .45, DARK); relief(c[0], c[1]+.4, z1+.5)
        else: staves(c, r, z0, z1)
        climb(c, r+.14, 180, .25, z1+P2(.3, .9)); [tube([(c[0]-r+.03, c[1]+k, q), (c[0]-r-.14, c[1]+k, q)], .035, FR) for q in (z0+.4, z1-.3) for k in (-.22, .22)]; [tube([(c[0]-1.12, c[1]+k, q), (c[0]-r-.14, c[1]+k, q)], .035, FR) for q in (2.4,) for k in (-.22, .22)]
    with part("wash water"):
        z = 4.2; x0 = 16.68; pipe([(x0, 24.45, z0), (x0, 24.45, z), (3.1, 24.45, z)], .07, PI, .16, (1, 0)); [tube([(x, 24.45, z), (x, 24.45, z-.16)], .03, STEEL) for x in (3.2, 3.55, 3.9, 4.25)]; [(box(x-.06, x+.06, 24.39, 24.51, .25, z-.07, FR), box(x-.15, x+.15, 24.3, 24.6, .25, .3, FR)) for x in (6.6, 9.4, 12.2)]; valve(15.9, 24.45, z+.02); tube([(3.1, 24.45, z), (3.0, 24.45, z)], .1, STEEL)


# ---- mud, press, cakes
def mud():
    with part("mud from the pit"): pipe([(11, 9.9, LIQ), (11, 16.66, LIQ)], .16, PI); inline(11, 17., MM); pipe([(11, 17.34, LIQ), (11, 17.8, LIQ), (11, 17.8, .47), (8.5, 17.8, .47)], .15, PI, .2); [low(11, y, LIQ-.15) for y in (11.6, 14.4)]; valve(11, 15.6, LIQ+.12)
    zt = P2(3.15, 3.7); z = P2(2.95, 3.35)-.02
    with part("scum pipe"): pipe([(11, 16.33, z), (11, 17.8, z), (8.5, 17.8, z)], .1, PI, .2)
    c = (7.2, 17.8); r = 1.3
    with part("mud tank"): tank(c, r, .27, zt, P2((IRON, GN, GY, SA), INOX), .08, 3); stirrer(7.2, 17.8, zt+.06, .22, .85); tube([(7.9, 17.2, zt+.05), (7.9, 17.2, zt+.12)], .26, FR)
    H = P2(3.72, 3.85)
    with part("press pump"): pipe([(5.92, 17.8, LIQ), (5.36, 17.8, LIQ)], .13, PI, None, (1, 0)); box(4.55, 5.4, 17.45, 18.15, .25, .55, P2(OLDB, CONC)); tube([(5.36, 17.8, LIQ), (4.6, 17.8, LIQ)], .26, FR); [tube([(x, 17.8, LIQ+.2), (x, 17.8, LIQ+.62)], .13, P2(BL, STEEL)) for x in (4.78, 5.16)]; lie(4.97, 18.2, LIQ, .2, .5, MM, (0, 1)); pipe([(4.6, 17.8, LIQ), (4.1, 17.8, LIQ), (4.1, 19.75, LIQ), (4.1, 19.75, H), (4.1, 21, H), (4.72, 21, H)], .11, PI, .2); valve(4.1, 18.9, LIQ+.1)
def press():
    zb = 2.95; h = P2(1.2, 1.4); zc = P2(3.72, 3.85); w = P2(.6, .68); n = P2(26, 40); x0, x1 = 5.2, 10.1
    with part("press stand"):
        X = (5.0, 7.45, 9.9, 12.1); m = P2(WOOD, FR); [post(x, y, zb-.2, m, .11) for x in X for y in (20.2, 21.86)]; [box(4.85, 12.25, y-.1, y+.1, zb-.24, zb-.02, m) for y in (20.2, 21.86)]; [box(x-.09, x+.09, 20.2, 21.86, zb-.42, zb-.22, m) for x in X if x not in X[1:3]]
        [tube([(a, 21.86, .4), (b, 21.86, zb-.3)], .05, FR) for a, b in ((5.0, 7.45), (7.45, 9.9))]
        k = 20
        for i in range(k): a, b = 4.95+(12.2-4.95)*i/k+.01, 4.95+(12.2-4.95)*(i+1)/k-.01; box(a, b, 19.3, 20.1, zb-.1, zb-.0, P2(PLANK, FLOOR))
        [box(x-.06, x+.06, 19.3, 20.2, zb-.24, zb-.1, m) for x in X]; [tube([(x, 19.42, zb-.12), (x, 20.12, zb-.95)], .045, FR) for x in X]; fence([(4.99, 19.98), (4.99, 19.34), (12.16, 19.34)], zb, RL); steps(12.36, 19.7, .25, zb+1.1, (1, 0), RL); [tube([(12.36, 19.7+q, zb-.05), (12.1, 19.7+q, zb-.05)], .035, FR) for q in (-.22, .22)]
        [box(x, x+.08, 20.42, 21.58, zb-.16, zb-.06, FR) for x in (5.0, 10.2)]; funnel((5.08, 10.2, 20.42, 21.62), zb-.08, (5.08, 10.2, 20.72, 21.28), 1.62, P2(GY, INOX))
    with part("press"):
        [box(4.75, 12.1, 21+t*(w+.1)-.06, 21+t*(w+.1)+.06, zc-.12, zc+.12, P2(IRON, STEEL)) for t in (-1, 1)]; box(4.72, 5.1, 21-w-.05, 21+w+.05, zb-.02, zc+h/2+.1, P2(SL, OX)); box(10.15, 10.5, 21-w, 21+w, zc-h/2, zc+h/2+.05, P2(SL, OX)); box(11.75, 12.1, 21-w*.8, 21+w*.8, zb-.02, zc+.55, P2(IRON, OX))
        for i in range(n): x = x0+(x1-x0)*i/n; d = (x1-x0)/n; box(x+.012, x+d*.72, 21-w, 21+w, zc-h/2, zc+h/2, E.choice(MUDDY)); box(x+d*.72, x+d+.012, 21-w+.05, 21+w-.05, zc-h/2+.05, zc+h/2-.04, CLOTH); [box(x+d*.2, x+d*.6, 21+t*(w+.1)-.09, 21+t*(w+.1)+.09, zc+.1, zc+.2, FR) for t in (-1, 1)]
        if TWO: tube([(10.5, 21, zc), (11.75, 21, zc)], .13, SHINE); tube([(11.72, 21, zc), (12.75, 21, zc)], .24, BRUSH); [tube([(x, 21, zc+.2), (x, 21.35, zc+.45), (12.4, 21.9, 3.0), (12.4, 22.9, 2.4)], .03, DARK, .2) for x in (11.95, 12.6)]
        else: tube([(10.5, 21, zc), (12.5, 21, zc)], .1, STEEL); tube([(12.5, 21, zc), (12.58, 21, zc)], .5, IRON); tube([(12.585, 21, zc), (12.6, 21, zc)], .4, WH); box(12.1, 12.45, 20.75, 21.25, zc-.95, zc-.55, IRON); lie(12.3, 21.28, zc-.72, .17, .3, MM, (0, 1)); [tube([(12.54, 21+k*.48, zc), (12.54, 21+k*.1, zc-.74)], .025, DARK) for k in (-1, 1)]; tube([(12.42, 21, zc-.74), (12.6, 21, zc-.74)], .1, IRON)
        [tube([(x, 21-w-.02, zc-h/2+.1), (x, 20.27, zc-h/2+.02)], .03, STEEL) for x in [x0+.1+(x1-x0)*i/12 for i in range(12)]]
        if TWO:                    # a cover with glass over the plates; the front is glazed, so that one sees them
            zr = zc+h/2+.55; [box(x-.05, x+.05, 21+t*.95-.05, 21+t*.95+.05, zb, zr, OX) for x in (4.92, 6.65, 8.4, 10.15, 11.95) for t in (-1, 1)]; loft(4.6, 12.3, 19.98, 22.02, .25, [(zr-.12, .0), (zr+.12, 0), (zr+.42, .4)], OX); box(4.92, 11.95, 21.93, 21.97, zb+.05, zr-.1, SMOOTH); box(4.92, 11.95, 20.03, 20.05, zc-.1, zr-.14, GLASS_); box(4.92, 11.95, 20.0, 20.08, zc-.16, zc-.08, OX); strip(4.6, 12.3, 19.98, 22.02, .25, zr-.02, zr+.06, DARK); [tube([(x, 21, zr+.4), (x, 21, zr+.75)], .22, INOX) for x in (6.6, 10.2)]
    with part("filtrate"): tube([(10.3, 20.27, zc-h/2+.0), (4.6, 20.27, zc-h/2-.04)], .1, P2(GY, INOX)); pipe([(4.62, 20.27, zc-h/2-.04), (1.6, 20.27, zc-h/2-.12), (1.6, 21.0, zc-h/2-.12), (1.6, 21.0, P2(2.5, 2.6))], .09, PI, .16, (1, 1)); prop(3.2, 20.27, zc-h/2-.18)
    with part("belt"):
        z = BULK; box(2.85, 19.98, 20.52, 21.48, z-.08, z, DARK); [box(2.85, 19.88, 21+t*.55-.04, 21+t*.55+.04, z-.16, z+.24, P2(PLANK, GREYM)) for t in (-1, 1)]; [(box(x-.05, x+.05, 21+t*.5-.05, 21+t*.5+.05, .25, z-.1, FR)) for x in (3.1, 6.2, 8.7, 11.1, 13.6, 16.1, 18.8) for t in (-1, 1)]; [box(19.88, 20., 21+t*.62-.07, 21+t*.62+.07, z-.3, z+.45, P2(IRON, STEEL)) for t in (-1, 1)]; [box(19.88, 20., 20.31, 21.69, q, q+.1, P2(IRON, STEEL)) for q in (z-.32, z+.37)]; tube([(2.95, 20.5, z-.09), (2.95, 21.5, z-.09)], .09, STEEL); lie(3.0, 21.62, z-.09, .15, .36, MM, (0, 1))
        for i in range(34): x = E.uniform(5.3, 19.6); s = E.uniform(.12, .2); body(x-s, x+s, 21+E.uniform(-.2, .2)-s, 21+E.uniform(-.2, .2)+s, z, z+E.uniform(.08, .16), CAKE, .03)


# ---- washing spoil and sand
def washing():
    with part("bulk inlet"): z = BULK; box(.02, 1.2, 24.55, 25.45, z-.08, z, DARK); [box(.12, 1.1, 25+t*.5-.04, 25+t*.5+.04, z-.16, z+.26, P2(PLANK, GREYM)) for t in (-1, 1)]; [box(0, .12, 25+t*.62-.07, 25+t*.62+.07, z-.3, z+.45, P2(IRON, STEEL)) for t in (-1, 1)]; [box(0, .12, 24.31, 25.69, q, q+.1, P2(IRON, STEEL)) for q in (z-.32, z+.37)]; [box(.5, .6, 25+t*.45-.05, 25+t*.45+.05, .25, z-.1, FR) for t in (-1, 1)]; box(.15, 1.1, 24.65, 25.35, z, z+.12, SOIL)
    zt = P2(6.72, 6.95)
    with part("bucket lift"):
        x0, x1, y0, y1 = 1.08, 1.98, 24.5, 25.5; box(x0-.04, x1+.04, y0-.04, y1+.04, .25, 1.6, P2(IRON, BRUSH)); [box(x0, x1, y0, y1, 1.6+(zt-2.5)*k/3, 1.6+(zt-2.5)*(k+1)/3, P2((GN, GY, SL)[k], OX)) for k in range(3)]; [box(x0-.03, x1+.03, y0-.03, y1+.03, 1.57+(zt-2.5)*k/3, 1.64+(zt-2.5)*k/3, P2(IRON, STEEL)) for k in range(1, 4)]; loft(x0-.1, x1+.1, y0-.08, y1+.08, .12, [(zt-.9, .08), (zt-.75, 0), (zt-.2, 0), (zt, .2)], P2(PG, INOX)); lie(1.53, 24.4, zt-.5, .17, .42, MM, (0, -1)); box(1.35, 1.7, 24.0, 24.44, zt-.76, zt-.68, FR)
        box(1.3, 1.76, y0-.05, y0-.02, 2.2, zt-1.3, FR); [box(1.36, 1.7, y0-.1, y0-.05, q, q+.14, STEEL) for q in [2.3+.42*k for k in range(int((zt-3.6)/.42))]]
    with part("lift chute"): tube([(1.85, 25, 6.12), (3.42, 25, 4.55)], .24, P2(IRON, INOX)); tube([(3.42, 25, 4.72), (3.42, 25, 4.12)], .27, P2(IRON, STEEL)); box(1.9, 2.14, 24.7, 25.3, 5.7, 6.35, P2(IRON, STEEL)); tube([(2.9, 25.65, 4.0), (2.9, 25.65, 4.6), (3.2, 25.2, 4.75)], .04, FR, .05)
    x0, x1 = 3.0, 4.5; S = lambda y: 3.15+(y-22.25)*.23
    with part("screen"):
        sl = lambda q0, q1, y0, y1, a, b, m: mesh([(x, y, S(y)+z) for y in (y0, y1) for z in (a, b) for x in (q0, q1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
        [sl(a, b, 22.3, 25.45, 0, .42, P2(GN, OX)) for a, b in ((x0-.05, x0+.02), (x1-.02, x1+.05))]; sl(x0, x1, 25.38, 25.45, 0, .42, P2(GN, OX)); sl(x0, x1, 22.3, 25.4, .08, .12, DARK); [sl(x0, x1, y, y+.05, .12, .15, STEEL) for y in [22.4+.17*k for k in range(18)]]; [sl(x0+a, x0+a+s, y, y+s, .12, .12+s*.7, SOIL) for a, y, s in [(E.uniform(.05, 1.25), E.uniform(22.4, 25.1), E.uniform(.08, .2)) for _ in range(60)]]
        mesh([(x, y, z) for y, z in ((25.4, S(25.4)-.02), (23.62, S(25.4)-.02-1.78*.577), (23.62, S(25.4)-.06-1.78*.577), (25.4, S(25.4)-.06)) for x in (x0, x1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)], FR)
        [(box(x-.07, x+.07, y-.07, y+.07, .25, S(y)-.12, FR), tube([(x, y, S(y)-.14), (x, y, S(y)+.06)], .09, STEEL)) for x in (x0-.14, x1+.14) for y in (22.33, 25.25)]; [box(min(x, k), max(x, k), y-.06, y+.06, S(y)+.04, S(y)+.16, FR) for x, k in ((x0-.2, x0), (x1+.2, x1)) for y in (22.33, 25.25)]; lie(4.6, 23.95, S(23.95)+.24, .15, .36, MM)
        mesh([(x, y, z) for y, z in ((22.36, S(22.3)+.02), (21.5, 1.42)) for x in (x0+.05, x1-.05)]+[(x, y, z) for y, z in ((22.36, S(22.3)-.02), (21.5, 1.38)) for x in (x0+.05, x1-.05)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)], P2(GY, INOX)); [mesh([(x, 22.36, S(22.3)), (x, 21.5, 1.36), (x, 21.5, 1.62), (x, 22.36, S(22.3)+.3)], [(0, 1, 2, 3)], P2(GY, INOX)) for x in (x0+.05, x1-.05)]
    XA, XB = 2.4, 10.7; Zb = lambda x: 1.5+(x-XA)*.272; Y0, Y1 = 22.5, 23.7; top = lambda x: 2.73 if x < 4.7 else Zb(x)+.95; X_ = (XA, 4.6, 6.5, XB); lv = 2.55
    with part("sand spiral"):
        m = P2(GY, OX)
        for y in (Y0, Y1): mesh([(x, y, Zb(x)) for x in X_]+[(x, y, top(x)) for x in X_], [(i, i+1, i+5, i+4) for i in range(3)], m); [box_((x, y, top(x)+.03), (xx, y, top(xx)+.03), .1, .08, P2(IRON, STEEL)) for x, xx in zip(X_, X_[1:])]
        mesh([(x, y, Zb(x)) for x in (XA, XB) for y in (Y0, Y1)], [(0, 1, 3, 2)], m); box(XA-.03, XA+.03, Y0, Y1, Zb(XA), 2.5, m); xw = XA+(lv-1.5)/.272; mesh([(XA+.03, Y0+.02, lv), (xw, Y0+.02, lv), (xw, Y1-.02, lv), (XA+.03, Y1-.02, lv)], [(0, 1, 2, 3)], mat("muddy water", "7b715a", .15))
        mesh([(x, y, Zb(x)+.22) for x in (xw-.6, XB) for y in (Y0+.03, Y1-.03)], [(0, 1, 3, 2)], SAND); a, b = V((XA+.35, 23.1, Zb(XA+.35)+.62)), V((XB+.1, 23.1, Zb(XB+.1)+.62)); tube([a, b], .09, FR); d = (b-a); u = d.normalized(); s = u.cross(V((0, 1, 0))); T_ = 15; tube([a+d*(i/(T_*12))+V((0, 1, 0))*(.47*math.cos(math.tau*i/12))+s*(.47*math.sin(math.tau*i/12)) for i in range(T_*12+1)], .045, P2(STEEL, SHINE), .01); [tube([a+d*((i*6+.0)/(T_*12)), a+d*((i*6)/(T_*12))+V((0, 1, 0))*(.47*math.cos(math.pi*i))+s*(.47*math.sin(math.pi*i))], .03, FR) for i in range(T_*2)]
        [(box(x-.09, x+.09, y-.08, y+.08, .25, Zb(x)-.02, P2(WOOD, FR)), box(x-.18, x+.18, y-.14, y+.14, .25, .3, FR)) for x in (2.7, 5.4, 8.0, 10.4) for y in (Y0+.12, Y1-.12)]; [box(x-.1, x+.1, Y0, Y1, Zb(x)-.14, Zb(x)-.01, P2(WOOD, FR)) for x in (2.7, 5.4, 8.0, 10.4)]
        box(XA+.28, XA+.42, Y0, Y1, 2.8, 2.9, FR); tube([(XA+.35, 23.1, 2.85), (*a,)], .05, FR)
        p = b+u*.15; tube([b, b+u*.35], .16, P2(BL, BRUSH)); tube([b+u*.35, b+u*.9], .22, MM); box(XB+.0, XB+.12, Y0, Y1, Zb(XB)+.9, Zb(XB)+1.0, FR); hbeam((XB+.05, 23.1, b.z-.2), (XB+1.05, 23.1, b.z+.0), .3, .08, FR)
        if TWO: mesh([(x, y, top(x)+.05+(.22 if j else 0)) for x in (6.5, XB) for j, y in ((0, Y0), (1, 23.1), (0, Y1))], [(0, 1, 4, 3), (1, 2, 5, 4)], OX)
    with part("weir box"): box(1.25, XA-.02, 22.62, 23.58, 1.75, 2.75, P2(SL, INOX)); box(1.22, XA+.0, 22.59, 23.61, 2.75, 2.8, P2(IRON, STEEL)); [box(x-.06, x+.06, y-.06, y+.06, .25, 1.75, FR) for x in (1.35, 2.2) for y in (22.8, 23.45)]; pipe([(1.6, 22.62, 2.0), (1.6, 22.26, 2.0)], .15, PI, None, (1, 1))
    with part("sand chute"):
        x0, x1 = XB+.02, XB+.72; F = lambda y: y-19.98; ya, yb = 21.32, Y1; m = P2(GY, INOX)      # one straight chute at 45 degrees from the end of the spiral down to the belt
        mesh([(x, y, F(y)-d) for d in (0, .04) for y in (ya, yb) for x in (x0, x1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)], m); mesh([(x0, ya, F(ya)), (x0, yb, F(yb)), (x0, yb, F(yb)+.01), (x0, Y0-.1, F(yb)+.01), (x0, Y0-.1, F(Y0-.1)+.5), (x0, ya, F(ya)+.5)], [(0, 1, 2, 3, 4, 5)], m); mesh([(x1, ya, F(ya)), (x1, yb, F(yb)), (x1, yb, F(yb)+.5), (x1, Y0-.1, F(yb)+.5), (x1, Y0-.1, F(Y0-.1)+.5), (x1, ya, F(ya)+.5)], [(0, 1, 2, 3, 4, 5)], m); mesh([(x, Y0-.1, z) for z in (F(Y0-.1)+.5, F(yb)+.01) for x in (x0, x1)], [(0, 1, 3, 2)], m); mesh([(x, yb, F(yb)+k) for k in (0, .5) for x in (x0, x1)], [(0, 1, 3, 2)], m)
        [box(x-.05, x+.05, y, y+.1, .25, F(y)-.02, FR) for x in (x0+.05, x1-.05) for y in (22.1, 23.58)]
    c = (1.6, 21.25)
    with part("return tank"): tank(c, 1.0, .27, P2(2.45, 2.55), P2((GY, SL, GN), INOX), .08, 3); stirrer(1.95, 21.55, P2(2.45, 2.55)+.06, .15, .6)
    with part("return line"): pipe([(1.6, 20.27, .6), (1.6, 19.85, .6), (.3, 19.85, .6), (.3, 3, .6), (.3, 3, .78)], .1, PI, .2, (1, 0)); [low(.3, y, .5) for y in (5.4, 9., 12.4, 16.)]; tube([(.3, 3, .62), (.3, 3, .9)], .1, PI); valve(.3, 4.2, .63)
def power():
    if TWO:
        with part("hydraulics and air"): x0, x1, y0, y1 = 12.2, 15.3, 22.5, 24.2; loft(x0, x1, y0, y1, .3, [(.25, 0), (3.0, 0), (3.3, .22)], OX); strip(x0, x1, y0, y1, .3, 2.0, 2.45, DARK); strip(x0, x1, y0, y1, .3, .25, .5, DARK); [fan(13.05+1.4*k, 23.35, 3.3, .5, INOX, .3) for k in (0, 1)]; [box(12.7+.2*k, 12.82+.2*k, y0-.04, y0-.01, .8, 1.7, FR) for k in range(7)]; steps(14.7, 22.37, .25, 4.2, (0, -1)); [tube([(14.7+k, 22.37, q), (14.7+k, 22.6, q)], .035, FR) for q in (1.2, 2.7) for k in (-.22, .22)]
        with part("dosing pumps"): loft(.88, 2.67, 11.0, 15.0, .2, [(.25, 0), (2.0, 0), (2.3, .15)], SMOOTH); strip(.88, 2.67, 11.0, 15.0, .2, 1.1, 1.5, DARK); strip(.88, 2.67, 11., 15., .2, .25, .45, DARK); pipe([(1.1, 12.3, 2.28), (1.1, 12.3, DK+.06)], .05, PI, None, (1, 0))
    else:
        with part("switchboard"): box(12.9, 14.9, 24.95, 25.5, .25, .4, PLANK); box(13.0, 14.8, 25.05, 25.35, .4, 2.3, DARK); [box(13.15+.55*k, 13.55+.55*k, 25.0, 25.06, 1.2, 1.7, (CR, WH, GY)[k]) for k in range(3)]; [tube([(13.35+.55*k, 25.06, 2.0), (13.35+.55*k, 24.96, 2.0)], .12, WH) for k in range(3)]; revolve((15.5, 25.0), [(.25, .45), (1.7, .45), (1.8, 0)], GY, 32); [tube([(15.5+.32*math.cos(a), 25+.32*math.sin(a), 1.75), (15.5+.32*math.cos(a), 25+.32*math.sin(a), 2.05)], .06, WH) for a in (0, 2.1, 4.2)]
        with part("spare plates"): box(12.7, 15.6, 22.55, 23.5, .25, .4, PLANK); [box(12.85+.16*k, 12.94+.16*k, 22.6, 23.45, .4, 1.55, E.choice(MUDDY)) for k in range(16)]
        with part("lime sacks"): [box(.95, 2.6, y, y+.95, .25, .38, PLANK) for y in (11.2, 12.4)]; [box(1.0+.5*i, 1.46+.5*i, y+.03+.46*j, y+.45+.46*j, .38+.19*k, .555+.19*k, CLOTH if (i+j+k) % 3 else SA) for y in (11.2, 12.4) for i in range(3) for j in range(2) for k in range(5 if y < 12 else 3)]; [(revolve((1.25+.75*k, 14.2), [(.25, .3), (1.15, .3), (1.15, 0)], (BL, GN)[k], 24), ring((1.25+.75*k, 14.2), .29, .33, .68, IRON, .05)) for k in (0, 1)]


with part("slab"): pad(0, LX, 0, LY)
box(-400, 500, -400, 500, -.3, -.02, GROUND)
basin(); bridge(); feed(); dosing(); lime(); clear(); mud(); press(); washing(); power()
MARKS = dict(bridge=tuple(V((*C, DK+1.1))+V((math.cos(TH), math.sin(TH), 0))*4.9+V((.2, .7, 0))), rake=tuple(V((*C, WL+.3))+V((math.cos(TH), math.sin(TH), 0))*4.6+V((0, -.7, 0))), drive=tuple(V((*C, DK+.5))+V((math.cos(TH), math.sin(TH), 0))*6.6+V((0, -1.4, 0))), well=(C[0]-.7, C[1]-RF, WL+.2), weir=tuple(at(C, RW, math.radians(-75), WL+.05)), mix=(1.9, 8.6, RIM+1.6), dose=(1.9, 12., DK+.8), silo=(1.6, 17., P2(5.2, 8.4)), drum=(4.4, 1.7, 3.4), clay=(18.6, .9, 2.4), plates=(15.9, .7, 2.6), clear=(15.2, 17.4, 2.6), sand=(19.2, 17.3, 3.2), head=(18., 22.4, P2(5.6, 8.)), press=(8.6, 20.5, P2(4.3, 5.4)), belt=(17., 20.5, 1.2), lift=(1.6, 24.5, 5.2), screen=(3.8, 24., 3.9), spiral=(8.2, 23.7, 3.8), sludge=(11., .5, 1.9), mudt=(7.2, 16.7, 2.9), ring=tuple(at(C, 5.9, math.radians(-112), WL)), ret=(1.4, 22., 2.4), power=P2((13.9, 25.4, 1.8), (14.2, 24.2, 2.2)), box=(18.9, 9., 2.6))
for c_ in bpy.data.curves: c_.bevel_resolution = 14 if c_.bevel_depth > .4 else 5
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); SOLID = {}
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE") and max(o.dimensions) < 100: e_ = o.evaluated_get(dg); m_ = e_.to_mesh(); w_ = [o.matrix_world @ v.co for v in m_.vertices]; f_ = [tuple(q.vertices) for q in m_.polygons]; f_ and SOLID.__setitem__(o.name, (BVHTree.FromPolygons(w_, f_), w_, o.data.materials[0].name, f_))
P = [p for t, w_, m, f in SOLID.values() for p in w_]; span = lambda w_: " ".join(f"{min(w[i] for w in w_):.2f}..{max(w[i] for w in w_):.2f}" for i in range(3)); OF = {n: k for k, v in PARTS.items() for n in v}; lo = {n: [min(w[i] for w in SOLID[n][1]) for i in range(3)] for n in SOLID}; hi = {n: [max(w[i] for w in SOLID[n][1]) for i in range(3)] for n in SOLID}
print("ON THE PLOT", WHAT, span(P), "pieces", len(SOLID)); [print("PLOT EDGE", k, span(SOLID[n][1]), SOLID[n][2]) for k, v in PARTS.items() if k != "slab" for n in v if n in SOLID and (min(lo[n][:2]) < -.001 or hi[n][0] > LX+.001 or hi[n][1] > LY+.001)]
def brick(x0, x1, y0, y1, z0, z1): return BVHTree.FromPolygons([(a, b, c) for c in (z0, z1) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def near_(a, b, d): return all(lo[a][k] <= hi[b][k]+d and lo[b][k] <= hi[a][k]+d for k in range(3))
for p_, u_, z0_, z1_ in LADDERS:                      # a climber: 0.5 m wide, 0.7 m deep, from 0.1 m above the foot to the top
    q_ = V((-u_.y, u_.x, 0)); b_ = [p_+u_*d+q_*k+U*z for z in (z0_+.1, z1_) for d, k in ((.08, -.25), (.08, .25), (.7, .25), (.7, -.25))]; t_ = BVHTree.FromPolygons(b_, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); off = min(min(b.x, b.y, LX-b.x, LY-b.y) for b in b_)
    print("PLOT LADDER", WHAT, tuple(round(v, 2) for v in p_[:2]), "off the plot" if off < 0 else "", [(OF.get(n), s_[2], span(s_[1])) for n, s_ in SOLID.items() if t_.overlap(s_[0])])
if "clash" in sys.argv:                               # which named pieces touch or cut each other, and where
    NAMES = list(PARTS)
    for i, a in enumerate(NAMES):
        for b in NAMES[i+1:]:
            if "slab" in (a, b): continue
            hit = [(p, q) for p in PARTS[a] for q in PARTS[b] if p in SOLID and q in SOLID and near_(p, q, 0) and SOLID[p][0].overlap(SOLID[q][0])]
            if hit: print("CLASH", a, "|", b, len(hit), "; ".join(f"{SOLID[p][2]}/{SOLID[q][2]} @ "+" ".join(f"{max(lo[p][k], lo[q][k]):.2f}..{min(hi[p][k], hi[q][k]):.2f}" for k in range(3)) for p, q in hit[:4]))
if "hang" in sys.argv:                                # what does not reach the slab through things that touch it (within 2 cm)
    ns = list(SOLID); got = {n for n in ns if OF.get(n) == "slab"}; go = list(got)
    def touch(a, b): return near_(a, b, .02) and (SOLID[a][0].overlap(SOLID[b][0]) or any((SOLID[b][0].find_nearest(q, .02)[0] is not None) for q in SOLID[a][1]) or any((SOLID[a][0].find_nearest(q, .02)[0] is not None) for q in SOLID[b][1]))
    while go:
        a = go.pop()
        for b in ns:
            if b not in got and touch(a, b): got.add(b); go.append(b)
    print("HANG", WHAT, sum(n not in got for n in ns)); [print("HANG", OF.get(n), SOLID[n][2], span(SOLID[n][1])) for n in ns if n not in got and OF.get(n) != "wake"]
if "sweep" in sys.argv:                               # the bridge turns: distance from the middle and height of all its points, against all that stands still
    def dots(n, s_=.05):
        w, f = SOLID[n][1], SOLID[n][3]
        for q in f:
            for i in range(1, len(q)-1):
                a, b, c = w[q[0]], w[q[i]], w[q[i+1]]; k = min(400, max(1, int(max((b-a).length, (c-a).length, (c-b).length)/s_)+1))
                for x in range(k+1):
                    for y in range(k+1-x): yield a+(b-a)*(x/k)+(c-a)*(y/k)
    cell = lambda p: (round(math.hypot(p.x-C[0], p.y-C[1])/.02), round(p.z/.02)); mv = {}
    for n in [n for k in MOVE for n in PARTS[k]]: [mv.setdefault(cell(p), SOLID[n][2]) for p in dots(n)]
    kd = KDTree(len(mv)); [kd.insert((r*.02, z*.02, 0), i) for i, (r, z) in enumerate(mv)]; kd.balance(); top_r = max(r for r, z in mv)*.02; low_z = min(z for r, z in mv)*.02; print("SWEEP", WHAT, "the bridge reaches", round(top_r, 2), "m out and down to", round(low_z, 2)); best = {}
    for n in SOLID:
        k = OF.get(n)
        if k in MOVE+("slab", "wake", None) or hi[n][2] < low_z-.1: continue
        cx = max(lo[n][0]-C[0], C[0]-hi[n][0], 0); cy = max(lo[n][1]-C[1], C[1]-hi[n][1], 0)
        if math.hypot(cx, cy) > top_r+.15: continue
        for c in {cell(p) for p in dots(n)}:
            q = kd.find((c[0]*.02, c[1]*.02, 0)); key = (k, SOLID[n][2])
            if q[2] < best.get(key, (9,))[0]: best[key] = (q[2], (round(c[0]*.02, 2), round(c[1]*.02, 2)), list(mv.values())[q[1]])
    [print("SWEEP", WHAT, k, "gap", round(v[0], 3), "at r, z", v[1], "to", v[2]) for k, v in sorted(best.items(), key=lambda t: t[1][0]) if v[0] < .12]
if "walk" in sys.argv:                                # the free floor for a person 0.5 m wide; one may step over what is less than 0.55 m above the slab
    S_ = .25; nx, ny = LX*4, LY*4; free = [[not any(all(q0 <= hi[nme][k] and lo[nme][k] <= q1 for k, (q0, q1) in enumerate(((i*S_-.12, i*S_+.37), (j*S_-.12, j*S_+.37), (.82, 2.0)))) and t_.overlap(s_[0]) for nme, s_ in SOLID.items() if OF.get(nme) != "slab") for i in range(nx) for t_ in (brick(i*S_-.12, i*S_+.37, j*S_-.12, j*S_+.37, .82, 2.0),)] for j in range(ny)]
    seen = {(i, j) for i in range(nx) for j in (0, ny-1) if free[j][i]} | {(i, j) for j in range(ny) for i in (0, nx-1) if free[j][i]}; go = list(seen)
    while go:
        i, j = go.pop()
        for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= q[0] < nx and 0 <= q[1] < ny and free[q[1]][q[0]] and q not in seen: seen.add(q); go.append(q)
    feet = {(int((p+u*.4).x/S_), int((p+u*.4).y/S_)) for p, u, z, _ in LADDERS if z < .3}; [print("WALK", f"{j*S_:5.2f}", "".join("L" if (i, j) in feet and (i, j) in seen else "X" if (i, j) in feet else "." if (i, j) in seen else "o" if free[j][i] else "#" for i in range(nx))) for j in range(ny-1, -1, -1)]
for q in sys.argv:                                    # box:name:x0,x1,y0,y1,z0,z1 lists what stands in that box
    if q.startswith("box:"): n_, c_ = q.split(":")[1:]; t_ = brick(*eval(c_)); print("PLOT BOX", WHAT, n_, [(OF.get(n), s_[2], span(s_[1])) for n, s_ in SOLID.items() if t_.overlap(s_[0])])
def view(name, d, aim=None, scale=31., w=1040, h=1300, fit=False, samples=24):
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
    if fit:
        n = V(d).normalized(); R_ = V((-n.y, n.x, 0)).normalized(); T_ = n.cross(R_); a, b = [p.dot(R_) for p in P], [p.dot(T_) for p in P]; ca, cb = (min(a)+max(a))/2, (min(b)+max(b))/2; aim = R_*ca+T_*cb; scale = max((max(a)-min(a)), (max(b)-min(b))*w/h)*1.1
    shoot(f"{OUT}/{name}_{WHAT}.png", aim, scale, w, h, MARKS, samples=samples, d=d)
only = sys.argv[sys.argv.index("--")+3:]; FRONT, BACK_ = (.5, -.866, .7265), (-.5, .866, .7265); [view(n_, eval(d_), eval(a_), float(k_), 1200, 900) for n_, a_, k_, d_ in (q.split(":")[1:] for q in only if q.startswith("near:"))]
"plain" in only and view("plain", FRONT, w=1536, h=1024, fit=True, samples=40)
if "front" in only or "back" in only: people((6.4, .85), (19.6, 14.4), (12.9, 17.)); "front" in only and view("front", FRONT, (10, 12.6, 1.9), 36, 1360, 1040); "back" in only and view("back", BACK_, (10, 13.2, 1.9), 36, 1360, 1040)
