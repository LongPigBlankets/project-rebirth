"""Joins and labels the free drafts: python3 docs/plans/process_tower_sheet.py FOLDER, which holds g1.png to g4.png, ref.png and hx.png."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D, OUT = Path(sys.argv[1]), Path(__file__).parent
F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n)
INK, PAPER, GREY = "#22262a", "#f6f3ec", "#50555a"
def tag(d, a, x, y, t):
    w = d.textlength(t, F(24, 1))+24; d.line((*a, x if x > a[0] else x+w, y+20), fill="white", width=3); d.ellipse((a[0]-6, a[1]-6, a[0]+6, a[1]+6), fill="white"); d.rounded_rectangle((x, y, x+w, y+40), 7, fill=INK); d.text((x+12, y+7), t, font=F(24, 1), fill="white")
def load(n):
    im = Image.open(D/f"{n}.png").convert("RGB"); m = json.load(open(D/f"{n}.png.json")); return im, {k: (v[0]*im.width, (1-v[1])*im.height) for k, v in m.items() if k != "top"}, m["top"]
def tower():
    X0, Y0, W, H = 85, 95, 790, 1185; o = Image.new("RGB", (W*4, H+330), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Process Tower, grades 1 to 4 on the same 40 x 40 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The gap between the towers is 10 m, up from 6 m in the first draft: as wide as the plot allows.", font=F(32), fill=GREY)
    for i, (h, slots, lines) in enumerate((("50 m and 40 m", 2, ("Riveted, patched plates", "Open pipe rack and pumps, brick hut")), ("60 m and 45 m", 3, ("Welded steel, no brick", "Fans cool the pipes, enclosed pumps")),
        ("80 m and 60 m", 4, ("Smooth cladding, a lift and bridges", "Third tank, 10 m tall and 2 m across")), ("80 m and 60 m", 4, ("Ceramic and stainless cladding", "Closed machinery, sight glasses, robots")))):
        im, m, top = load(f"g{i+1}"); assert abs(top-(50, 60, 80, 80)[i]) < .2, top; o.paste(im.crop((X0, Y0, X0+W, Y0+H)), (W*i, 160)); P = lambda k: (m[k][0]-X0+W*i, m[k][1]-Y0+160)
        q = P("pole"); d.text((q[0], q[1]-24), f"{round(top)} m", font=F(26, 1), fill=INK, anchor="mm")
        if i > 1: a = P("third"); tag(d, a, a[0]+60, a[1]+130, "third tank")
        d.text((W*i+40, H+172), f"G{i+1}: {h}", font=F(40, 1), fill=INK); [d.text((W*i+40, H+222+36*j), t, font=F(29), fill=GREY) for j, t in enumerate((*lines, f"{slots} slots in each tower"))]
        if i: d.line((W*i, 160, W*i, H+330), fill=PAPER, width=8)
    o.resize((W*4*3//4, (H+330)*3//4), Image.LANCZOS).save(OUT/"process-tower-grades-draft.jpg", quality=88)
def reformer():
    a, m, _ = load("ref"); b, n, _ = load("hx"); o = Image.new("RGB", (1300+1300, 1150+190), PAPER); d = ImageDraw.Draw(o); o.paste(a, (0, 190)); o.paste(b.resize((1300, 900)), (1310, 190))
    d.text((40, 24), "Reformer, 20 x 26 m", font=F(50, 1), fill=INK); d.text((40, 88), "4 of its 5 recipes need a heat exchanger, so it stands inside.", font=F(29), fill=GREY); d.text((40, 126), "Free draft at true scale.", font=F(29), fill=GREY)
    d.text((1350, 24), "Heat Exchanger, 2 x 6 m", font=F(50, 1), fill=INK); d.text((1350, 88), "An attachment. It slots between the Gas Reactor and the Contactor,", font=F(29), fill=GREY); d.text((1350, 126), "shown in grey as they stand in the game, 6 x 6 m each.", font=F(29), fill=GREY)
    q = lambda p, x=0: (p[0]+x, p[1]+190); tag(d, q(m["furnace"]), 30, 300, "furnace"); tag(d, q(m["gas"]), 60, 1080, "hot gas"); tag(d, q(m["cooler"]), 1010, 1130, "heat exchanger"); tag(d, q(m["drum"]), 1000, 420, "steam drum"); tag(d, q(n["hx"], 1310), 1660, 330, "Heat Exchanger")
    for t, x, y in (("Gas Reactor", 1420, 1000), ("Contactor", 2330, 860)): d.text((x, y), t, font=F(28, 1), fill=INK)
    for i, t in enumerate(("It makes nothing by itself. Attached, it opens two recipes:", "Formaldehyde, and Acid G1 by the contact process.", "The recipes stay as they are.")): d.text((1350, 1125+i*44), t, font=F(32), fill=INK)
    o.save(OUT/"reformer-exchanger-draft.jpg", quality=88)
tower(); reformer()
