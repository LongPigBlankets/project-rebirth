"""Joins and labels the free drafts: python3 docs/plans/process_tower_sheet.py FOLDER, which holds g1.png to g4.png (towers), ref_g1.png to ref_g3.png (Reformer), crk_g1.png to crk_g3.png (Cracker), ck_g1.png to ck_g3.png (Coker), gr_g1.png to gr_g3.png with gr_fitted.png (Gas Reactor) or hx.png."""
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
    W, H, cut = 1010, 1190, 150; o = Image.new("RGB", (W*3, H+350), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Reformer, grades 1 to 3 on the same 20 x 26 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. Each grade makes twice as much as the one before. The heat exchanger stands inside at every grade.", font=F(32), fill=GREY)
    G = (("G1: one improvised box", "Box 8 x 8 m of scrap plate, chimney 20 m", "A boiler and a tank wagon as cooler and steam drum", dict(furnace=("furnace", 60, 500), stack=("chimney", 700, 330), drum=("steam drum", 780, 640), cooler=("heat exchanger", 740, 1260))),
         ("G2: two boxes of the same size", "New welded plate, one shared chimney, 24 m", "Two heat exchangers, fans, pumps and switchgear", dict(furnace=("box 1", 60, 600), second=("box 2", 780, 480), drum=("steam drum", 780, 640), cooler=("two heat exchangers", 660, 1260))),
         ("G3: one large box, Tech Level 5", "Box 10 x 16 m, chimney 30 m, stainless steel and enamel", "Process column 15 m tall, three upright tanks in front", dict(furnace=("furnace", 300, 440), tanks=("gas cleaning tanks", 30, 640), hood=("tubes behind glass", 640, 330), column=("process column", 760, 440), housing=("steam and air coolers", 660, 1140), cooler=("heat exchanger", 740, 1260))))
    for i, (head, one, two, tags) in enumerate(G):
        im, m, top = load(f"ref_g{i+1}"); assert abs(top-(20.5, 24, 30)[i]) < .2, top; o.paste(im.crop((cut, 60, cut+W, 60+H)), (W*i, 160))
        for k, (t, x, y) in tags.items(): a = m[k]; tag(d, (a[0]-cut+W*i, a[1]-60+160), W*i+x, y, t)
        d.text((W*i+40, H+180), head, font=F(40, 1), fill=INK); [d.text((W*i+40, H+236+42*j), t, font=F(30), fill=GREY) for j, t in enumerate((one, two))]
        if i: d.line((W*i, 160, W*i, H+350), fill=PAPER, width=8)
    o.resize((W*3*4//5, (H+350)*4//5), Image.LANCZOS).save(OUT/"reformer-grades-draft.jpg", quality=88)
def liquid():
    W, H = 1010, 1262; o = Image.new("RGB", (W*4, H*2+560), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Liquid Reactor, grades 1 to 4 on the same 18 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. The stirred kettle stands in the same place at every grade. Each grade makes twice as much as the one before and keeps its recipes.", font=F(32), fill=GREY)
    G_ = (("G1, Tech Level 1: 10 m tall", "Timber, old brick and salvage. A lorry's engine and axle", "stir an open iron kettle over a fire", dict(stirrer=("stirrer", 640, 330), kettle=("open kettle", 30, 560), feed=("feed tanks", 780, 470), product=("finished mix", 560, 1130), hoist=("hoist", 30, 380), engine=("lorry engine", 700, 400))),
          ("G2, Tech Level 2: 12 m tall", "A closed steel kettle with a steam jacket,", "a geared motor and flanged pipes", dict(stirrer=("stirrer drive", 620, 260), kettle=("steam-heated kettle", 30, 480), solids=("solids hopper", 30, 1120), feed=("feed tanks", 800, 380), condenser=("condenser", 640, 1130), reflux=("column", 180, 260))),
          ("G3, Tech Level 4: 18 m tall", "Adds a high-pressure vessel fed with hydrogen", "and a second kettle", dict(stirrer=("stirrer drive", 520, 170), high=("+ high-pressure vessel", 660, 110), second=("+ second kettle", 780, 1090), hydrogen=("+ hydrogen compressor", 20, 1120), exchangers=("exchangers", 30, 560), solids=("solids hopper", 640, 1180))),
          ("G4, Tech Level 5+: 21 m tall", "Adds a sealed, lined section for dangerous chemicals.", "Cased kettles, twin high-pressure vessels, no driver", dict(window=("window on the stirrer", 20, 520), stirrer=("stirrer drive", 560, 250), high=("twin high-pressure vessels", 560, 130), sealed=("+ sealed section", 60, 1190), washers=("+ fume washers", 20, 640), second=("second kettle", 790, 1100))))
    for i, (head, one, two, tags) in enumerate(G_):
        im, m, top = load(f"p{i+1}"); k = W/im.width; o.paste(im.resize((W, H), Image.LANCZOS), (W*i, 160)); o.paste(Image.open(D/f"b{i+1}.png").convert("RGB").resize((W, H), Image.LANCZOS), (W*i, H+410))
        for q, (t, x, y) in tags.items(): a = m[q]; tag(d, (a[0]*k+W*i, a[1]*k+160), W*i+x, y+60, t)
        d.text((W*i+40, H+180), head, font=F(42, 1), fill=INK); [d.text((W*i+40, H+238+42*j), t, font=F(30), fill=GREY) for j, t in enumerate((one, two))]; d.text((W*i+40, H*2+340), f"G{i+1} from behind", font=F(34, 1), fill="white")
        if i: d.line((W*i, 160, W*i, H*2+410), fill=PAPER, width=8)
    o.resize((W*4*3//4, (H*2+560)*3//4), Image.LANCZOS).crop((0, 0, W*3, (H*2+415)*3//4)).save(OUT/"liquid-reactor-grades-draft.jpg", quality=86)
def cracker():
    W, H, cut, up = 1010, 1190, 150, 30; o = Image.new("RGB", (W*3, H+350), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Cracker, grades 1 to 3 on the same 20 x 26 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. One drum fills with hot oil while the other is drilled empty and drops its coke. Each grade makes twice as much.", font=F(32), fill=GREY)
    G = (("G1: two salvaged drums", "29 m tall, patched boiler shells, oil-field derricks", "A swinging grab empties an open coke pit", dict(derrick=("derrick with drill", 640, 330), drums=("coke drums", 40, 600), column=("gas column", 780, 590), pit=("coke pit", 60, 1030), heater=("oil heater", 800, 1110))),
         ("G2: two new, taller drums", "38 m tall, welded steel, a lift to the top", "A powered crane works the coke pit", dict(derrick=("steel derrick", 700, 250), drums=("coke drums", 40, 600), column=("gas column", 790, 400), crane=("grab crane", 30, 800), heater=("oil heater", 800, 1110))),
         ("G3: four drums, Tech Level 5", "42 m tall, stainless steel, drills run by themselves", "Coke falls straight into a closed hall with a window", dict(house=("drill house", 40, 300), drums=("four coke drums", 20, 600), column=("gas column", 790, 330), hall=("coke hall", 30, 860), belt=("covered coke belt", 740, 1210), heater=("oil heater", 800, 900))))
    for i, (head, one, two, tags) in enumerate(G):
        im, m, top = load(f"crk_g{i+1}"); o.paste(im.crop((cut, up, cut+W, up+H)), (W*i, 160))
        for k, (t, x, y) in tags.items(): a = m[k]; tag(d, (a[0]-cut+W*i, a[1]-up+160), W*i+x, y, t)
        d.text((W*i+40, H+180), head, font=F(40, 1), fill=INK); [d.text((W*i+40, H+236+42*j), t, font=F(30), fill=GREY) for j, t in enumerate((one, two))]
        if i: d.line((W*i, 160, W*i, H+350), fill=PAPER, width=8)
    o.resize((W*3*4//5, (H+350)*4//5), Image.LANCZOS).save(OUT/"cracker-grades-draft.jpg", quality=88)
def coker():
    W, H, cut, up = 960, 1265, 170, 0; B = 1250; o = Image.new("RGB", (W*3, H+420+B+70), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Coker, grades 1 to 3 on the same 20 x 24 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. One drum fills with hot residue while the other is drilled empty into the pit. The frame behind carries deck, stairs, lift and pipes.", font=F(31), fill=GREY)
    G = (("G1, 33 m tall: Coke G1", "Two drums, two square derricks, coke pit", "Residue becomes coke, heavy oil, naphtha, gas", dict(drill=("drill", 640, 290), drums=("coke drums", 30, 600), column=("oil column", 760, 470), pit=("coke pit", 40, 1180))),
         ("G2, 37 m tall: adds Coke G2", "A long turning kiln roasts coke from the pit", "Powered crane and driller's cabins", dict(kiln=("+ rotary kiln", 730, 1190), drill=("drill", 640, 260), drums=("coke drums", 30, 560), crane=("grab crane", 30, 850))),
         ("G3, 40 m tall: adds Coke G3", "Filters and a slim tower clean the feed", "Drills run by themselves in closed cabins", dict(feed=("+ clean feed line", 60, 1290), tower=("+ feed tower", 740, 290), kiln=("rotary kiln", 750, 1190), drums=("coke drums", 30, 560))))
    for i, (head, one, two, tags) in enumerate(G):
        im, m, top = load(f"ck_g{i+1}"); o.paste(im.crop((cut, up, cut+W, up+H)), (W*i, 160))
        for k, (t, x, y) in tags.items(): a = m[k]; tag(d, (a[0]-cut+W*i, a[1]-up+160), W*i+x, y, t)
        d.text((W*i+40, H+190), head, font=F(40, 1), fill=INK); [d.text((W*i+40, H+250+44*j), t, font=F(31), fill=GREY) for j, t in enumerate((one, two))]
        if i: d.line((W*i, 160, W*i, H+420), fill=PAPER, width=8)
        im, m, _ = load(f"ckb_g{i+1}"); o.paste(im.crop((cut, 40, cut+W, 40+B)), (W*i, H+420)); d.text((W*i+40, H+440+B-70), f"G{i+1} from behind", font=F(32, 1), fill="white")
        if i: d.line((W*i, H+420, W*i, H+420+B), fill=PAPER, width=8)
    o.resize((W*3*4//5, (H+490+B)*4//5), Image.LANCZOS).save(OUT/"coker-grades-draft.jpg", quality=88)
def gas_reactor():
    W, H, cut, up = 1010, 1080, 120, 110; o = Image.new("RGB", (W*3, H+420), PAPER); d = ImageDraw.Draw(o)
    d.text((40, 26), "Gas Reactor, grades 1 to 3 on the same 18 x 18 m", font=F(58, 1), fill=INK); d.text((40, 100), "Free drafts at one scale. One machine that grows: each grade keeps what it had, adds equipment and makes twice as much.", font=F(32), fill=GREY)
    G = (("G1, 21 m tall: the basic machine", "Reactor, gas blower, cooler and liquid drum", "Acetylene, catalysts, lubricant, phosgene, acid", dict(vessel=("reactor", 60, 480), blower=("gas blower", 30, 1000), cooler=("cooler", 790, 560), drum=("liquid drum", 640, 1170))),
         ("G2, 23 m tall: adds two pieces", "Regenerator: cracks heavy oil, makes polyolefin plastic", "Solids feeder: gas from coal, coke and plant waste", dict(regen=("+ regenerator", 780, 330), feeder=("+ solids feeder", 700, 1170), vessel=("reactor", 40, 480))),
         ("G3, 25 m tall: adds one more", "High-pressure stage: diesel from gas, fast ammonia", "It no longer needs a Compressor beside it", dict(high=("+ high-pressure stage", 20, 620), regen=("regenerator", 800, 330), feeder=("solids feeder", 720, 1170))))
    for i, (head, one, two, tags) in enumerate(G):
        im, m, top = load(f"gr_g{i+1}"); o.paste(im.crop((cut, up, cut+W, up+H)), (W*i, 160))
        for k, (t, x, y) in tags.items(): a = m[k]; tag(d, (a[0]-cut+W*i, a[1]-up+160), W*i+x, y, t)
        d.text((W*i+40, H+190), head, font=F(40, 1), fill=INK); [d.text((W*i+40, H+250+44*j), t, font=F(31), fill=GREY) for j, t in enumerate((one, two))]
        if i: d.line((W*i, 160, W*i, H+420), fill=PAPER, width=8)
    o.resize((W*3*4//5, (H+420)*4//5), Image.LANCZOS).save(OUT/"gas-reactor-grades-draft.jpg", quality=88)
    im, m, _ = load("gr_fitted"); up = 230; o = Image.new("RGB", (1300, 1230), PAPER); d = ImageDraw.Draw(o); o.paste(im.crop((0, up, 1300, up+840)), (0, 170))
    d.text((40, 24), "Gas Reactor G2 with both attachments", font=F(50, 1), fill=INK); d.text((40, 92), "The Compressor we have and the small Heat Exchanger we planned both just touch it.", font=F(29), fill=GREY)
    for k, t, x, y in (("compressor", "Compressor G1, 12 x 18 m", 60, 420), ("reactor", "Gas Reactor G2, 18 x 18 m", 330, 260), ("exchanger", "Heat Exchanger, 2 x 6 m", 940, 940)): tag(d, (m[k][0], m[k][1]-up+170), x, y, t)
    for i, t in enumerate(("Compressor beside it: ammonia and methanol. On its own: compressed air, as before.", "Heat Exchanger beside it: formaldehyde and Acid G1.", "The Compressor's long side fits exactly. G3 has its own high-pressure stage.")): d.text((40, 1050+i*52), t, font=F(31), fill=INK)
    o.save(OUT/"gas-reactor-attachments-draft.jpg", quality=88)
def exchanger():
    b, n, _ = load("hx"); o = Image.new("RGB", (1300, 1290), PAPER); d = ImageDraw.Draw(o); o.paste(b.resize((1300, 900)), (0, 190))
    d.text((40, 24), "Heat Exchanger, 2 x 6 m", font=F(50, 1), fill=INK); d.text((40, 88), "An attachment. It slots between the Gas Reactor and the Contactor,", font=F(29), fill=GREY); d.text((40, 126), "shown in grey as they stand in the game, 6 x 6 m each.", font=F(29), fill=GREY)
    tag(d, (n["hx"][0], n["hx"][1]+190), 350, 330, "Heat Exchanger")
    for t, x, y in (("Gas Reactor", 110, 1000), ("Contactor", 1020, 860)): d.text((x, y), t, font=F(28, 1), fill=INK)
    for i, t in enumerate(("It makes nothing by itself. Attached, it opens two recipes:", "Formaldehyde, and Acid G1 by the contact process.", "The recipes stay as they are.")): d.text((40, 1125+i*44), t, font=F(32), fill=INK)
    o.save(OUT/"exchanger-draft.jpg", quality=88)
for name, make in (("g1", tower), ("p1", liquid), ("ref_g1", reformer), ("crk_g1", cracker), ("ck_g1", coker), ("gr_g1", gas_reactor), ("hx", exchanger)):
    if (D/f"{name}.png").exists(): make()
