#!/usr/bin/env python3
"""Site plans with the footprints proposed on 27 December 2026. Metres, 2 m tiles, north up.
python3 module_footprints.py checks both plans and writes footprints-manufacturing.png and footprints-petrochemical.png beside this file.
Checked: everything on the grid and inside the site, no overlaps, every joint on a shared edge, every module and store reached
on foot, every pipe laid, no line over 30 an hour, fuel stores 14 m from fire and 30 m from the flare."""
import math
from pathlib import Path
from PIL import Image, ImageDraw
from petrochemical_plant import font, fit, gap, touch, ring, route, INK, PAPER, YARD, LANE
OUT = Path(__file__).parent
COL = {"shop": "#d9a08a", "steel": "#a9b6bf", "tower": "#a9cdca", "hot": "#e3a594", "clean": "#b5d3a6", "heat": "#f0c987", "stack": "#c3b9d6",
       "liquid": "#dfe9d8", "gas": "#b3cbe8", "solid": "#d8bfa0", "goods": "#b9cfc0", "belt": "#e08a3a"}
def m(id, x, y, w, d, kind, note=""): return dict(id=id, x=x, y=y, w=w, d=d, kind=kind, note=note)

MAN = dict(size=(80, 30), lanes=[(0, 0, 80, 4), (0, 24, 80, 6), (76, 4, 4, 20)], items=[
    m("Frames out", 0, 4, 6, 10, "goods"), m("Steel in", 0, 14, 6, 10, "goods"),
    m("Joining", 6, 4, 16, 10, "shop", "6 frames"), m("Press 1", 22, 4, 16, 10, "shop", "12 fasteners"),
    m("Machine Tool", 38, 4, 16, 10, "shop", "8 lumber, 1 moving part"), m("Drawing", 54, 4, 16, 10, "shop", "2 wire"),
    m("Rolling Mill", 6, 14, 32, 10, "steel", "24 sheet"), m("Press 2", 38, 14, 16, 10, "shop", "1 core, 2 fasteners"),
    m("Assembly", 54, 14, 16, 10, "shop", "1 motor"),
    m("Steel, wood, copper in", 70, 4, 6, 10, "goods"), m("Motors, sheet out", 70, 14, 6, 10, "goods")])
# From, to, and what crosses the joint in an hour. Row A runs east to west and row B west to east, as the two back edges face each other.
F = [("Steel, wood, copper in", "Drawing", dict(wood=10.67, steel=3, mill_steel=6.17, copper=.17, iron=.5)),
     ("Drawing", "Machine Tool", dict(wood=10.67, steel=3, mill_steel=6.17, iron=.5)), ("Machine Tool", "Press 1", dict(lumber=8, steel=3, mill_steel=6.17)),
     ("Press 1", "Joining", dict(lumber=8, steel=2, mill_steel=6.17, fasteners=12)), ("Joining", "Frames out", dict(frames=6, mill_steel=6.17)),
     ("Steel in", "Rolling Mill", dict(steel=6.17)), ("Rolling Mill", "Press 2", dict(sheet=24, steel=.17)),
     ("Machine Tool", "Press 2", dict(moving_parts=1)), ("Press 2", "Assembly", dict(sheet=22, cores=1, fasteners=2, moving_parts=1)),
     ("Drawing", "Assembly", dict(wire=2)), ("Assembly", "Motors, sheet out", dict(sheet=22, motors=1))]

PET = dict(size=(112, 62), lane=(56, 62), lanes=[(0, 56, 112, 6)], title="Petrochemical", items=[
    m("Flare", 0, 0, 10, 10, "stack"), m("Exhaust Chimney", 4, 10, 6, 6, "stack"), m("Coolant Tank", 4, 18, 6, 12, "liquid"), m("Water", 4, 30, 6, 10, "liquid"),
    m("Heat Source 1", 10, 2, 20, 14, "heat"), m("Settling Tank", 10, 16, 20, 26, "clean", "stale diesel, diesel"),
    m("Process Tower", 30, 2, 40, 40, "tower"), m("Heat Source 2", 70, 2, 20, 14, "heat"), m("Cracker", 70, 16, 20, 26, "hot", "heavy oil to gas and tar, or coke"),
    m("Heat Source 3", 90, 2, 20, 14, "heat"), m("Reformer", 90, 16, 20, 26, "hot", "furnace and cooler in one"),
    m("Stale diesel", 2, 46, 6, 10, "liquid"), m("Diesel", 8, 46, 6, 10, "liquid"), m("Oil waste", 14, 46, 6, 10, "liquid"),
    m("Kerosene", 22, 46, 6, 10, "liquid"), m("Light oil", 28, 46, 6, 10, "liquid"), m("Crude 1", 34, 46, 6, 10, "liquid"), m("Crude 2", 40, 46, 6, 10, "liquid"),
    m("Lubricant", 46, 46, 6, 10, "liquid"), m("Methane holder", 54, 46, 10, 10, "gas"), m("Fuel gas holder", 64, 46, 10, 10, "gas"),
    m("Heavy oil", 76, 46, 6, 10, "liquid"), m("Coke", 82, 46, 6, 10, "solid"), m("Mixed", 90, 46, 6, 10, "solid"), m("Solid fuel", 104, 46, 6, 10, "solid")],
    pipes=[("Stale diesel", "Settling Tank", "diesel"), ("Settling Tank", "Diesel", "diesel"), ("Settling Tank", "Oil waste", "heavy"), ("Process Tower", "Kerosene", "diesel"),
      ("Process Tower", "Light oil", "light"), ("Crude 1", "Process Tower", "crude"), ("Crude 2", "Process Tower", "crude"), ("Process Tower", "Lubricant", "heavy"),
      ("Cracker", "Methane holder", "gas"), ("Cracker", "Fuel gas holder", "gas"), ("Process Tower", "Heavy oil", "heavy"), ("Cracker", "Coke", "solid"),
      ("Solid fuel", "Heat Source 1", "solid")]) # One trough along the north side serves all three Heat Sources.
TOUCH = [("Settling Tank", "Process Tower", "medium oil"), ("Process Tower", "Cracker", "heavy oil"), ("Cracker", "Reformer", "fuel gas"),
         ("Heat Source 1", "Process Tower", "heat"), ("Heat Source 2", "Cracker", "heat"), ("Heat Source 3", "Reformer", "heat"), ("Exhaust Chimney", "Heat Source 1", "fumes")]
PIPE = {"crude": ("#4a2a1d", "Crude oil"), "heavy": ("#7c3b52", "Heavy oil, lubricant, oil waste"), "diesel": ("#d02f2f", "Diesel, kerosene"), "light": ("#0f8a6c", "Light oil"),
        "gas": ("#2257b8", "Fuel gas, methane"), "solid": ("#8a6a3f", "Fuel and coke in a trough")}

def check(p):
    I = p["items"]; W, H = p["size"]; bad = []; tiles = {}
    for a in I:
        if any(a[k] % 2 for k in "xywd") or a["x"] < 0 or a["y"] < 0 or a["x"]+a["w"] > W or a["y"]+a["d"] > H: bad.append(a["id"]+" off the grid or site")
        for i in range(a["x"]//2, (a["x"]+a["w"])//2):
            for j in range(a["y"]//2, (a["y"]+a["d"])//2):
                if (i, j) in tiles: bad.append(f"{a['id']} overlaps {tiles[i, j]}")
                tiles[i, j] = a["id"]
    free = {(i, j) for i in range(W//2) for j in range(H//2)}-set(tiles); start = {(i, j) for x, y, w, d in p["lanes"] for i in range(x//2, (x+w)//2) for j in range(y//2, (y+d)//2)}
    if start-free: bad.append("something stands in a lane")
    seen = set(start); q = list(start)
    while q:
        i, j = q.pop()
        for n in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if n in free and n not in seen: seen.add(n); q.append(n)
    # The ground north of the plant is open, so its north side counts as reached.
    bad += [a["id"]+" cannot be reached" for a in I if not ring(a, free) & seen and a["y"] > 2]
    return bad, sum(a["w"]*a["d"] for a in I)/(W*H)
def by(p): return {a["id"]: a for a in p["items"]}

def canvas(p, s, top, bottom, title, sub):
    W, H = p["size"]; im = Image.new("RGB", (W*s+160, H*s+top+bottom), PAPER); dr = ImageDraw.Draw(im)
    dr.text((80, 28), title, font=font(50, True), fill=INK); dr.text((80, 92), sub, font=font(28), fill="#555")
    X = lambda v: 80+v*s; Y = lambda v: top+v*s
    dr.rectangle((X(0), Y(0), X(W), Y(H)), fill=YARD)
    for x, y, w, d in p["lanes"]: dr.rectangle((X(x), Y(y), X(x+w), Y(y+d)), fill=LANE)
    for v in range(0, W+1, 10): dr.line((X(v), Y(0), X(v), Y(H)), fill="#cdc6b5"); dr.text((X(v), Y(0)-6), str(v), font=font(22), fill="#777", anchor="ms")
    for v in range(0, H+1, 10): dr.line((X(0), Y(v), X(W), Y(v)), fill="#cdc6b5"); dr.text((X(0)-8, Y(v)), str(v), font=font(22), fill="#777", anchor="rm")
    dr.rectangle((X(0), Y(0), X(W), Y(H)), outline=INK, width=3)
    return im, dr, X, Y
def boxes(dr, p, X, Y, s, big):
    for a in p["items"]:
        b = (X(a["x"]), Y(a["y"]), X(a["x"]+a["w"]), Y(a["y"]+a["d"])); area = a["w"]*a["d"]
        dr.rectangle((b[0]+1, b[1]+1, b[2]-1, b[3]-1), fill=COL[a["kind"]], outline=INK, width=3)
        if a["id"] == "Process Tower":
            for cx, cy, r, t in ((11.4, 11.4, 10, "50 m tall\n20 m across"), (31.1, 31.1, 7.5, "40 m tall\n15 m across")):
                c = (X(a["x"]+cx-r), Y(a["y"]+cy-r), X(a["x"]+cx+r), Y(a["y"]+cy+r)); dr.ellipse(c, fill="#d5e8e5", outline=INK, width=4); fit(dr, t, (c[0]+20, c[1]+20, c[2]-20, c[3]-20), 26, True)
            fit(dr, "Process Tower\n40 x 40 m", (X(a["x"]+1), Y(a["y"]+26), X(a["x"]+21), Y(a["y"]+38)), 36, True); continue
        t = a["id"]+(f"\n{a['w']} x {a['d']} m" if area >= 100 else "")
        lift = s*2.6 if a["note"] else 0
        fit(dr, t, (b[0]+7, b[1]+6, b[2]-7, b[3]-6-lift), big if area > 100 else 24, area > 100, 12)
        belt = s*1.8 if p is MAN and a["y"] == 4 else 0 # Clear of the conveyor on its south edge.
        if a["note"]: fit(dr, a["note"], (b[0]+8, b[3]-lift-s*1.2-belt, b[2]-8, b[3]-6-belt), 23, False, 14)
def arrow(dr, p, q, c, k=20):
    d = math.atan2(q[1]-p[1], q[0]-p[0]); dr.polygon([q]+[(q[0]-k*math.cos(d+t), q[1]-k*math.sin(d+t)) for t in (.5, -.5)], fill=c)
def key(dr, x, y, rows, n=26):
    for c, t, line in rows:
        if line: dr.line((x, y+n/2, x+44, y+n/2), fill=c, width=9)
        else: dr.rectangle((x, y, x+44, y+n), fill=c, outline=INK, width=2)
        dr.text((x+58, y+n/2), t, font=font(n), fill=INK, anchor="lm"); y += 40

def manufacturing():
    bad, fill = check(MAN); I = by(MAN); top = 0
    for a, b, load in F:
        if not touch(I[a], I[b]): bad.append(f"{a} does not touch {b}")
        t = sum(load.values()); top = max(top, t); print(f"   {a} -> {b}: {t:.1f} an hour")
        if t > 30: bad.append(f"{a} -> {b} carries {t}")
    print("Manufacturing", bad or "no problems", f"{fill:.0%} built, busiest joint {top:.1f} of 30")
    s = 26; im, dr, X, Y = canvas(MAN, s, 170, 300, "Manufacturing row, 80 x 30 m", "Two rows back to back. Every shop is 16 x 10 m, the mill two of them. No separate belts: neighbours pass goods on. Amounts an hour, grade 1, Machine Tool grade 2.")
    boxes(dr, MAN, X, Y, s, 34)
    # The conveyors along the two back edges.
    for y0, way in ((12.2, -1), (14, 1)):
        dr.rectangle((X(6), Y(y0)+3, X(70), Y(y0+1.8)-3), fill=COL["belt"])
        for x in range(8, 70, 4): c = (X(x), Y(y0+.9)); dr.polygon([(c[0]+way*12, c[1]), (c[0]-way*8, c[1]-10), (c[0]-way*8, c[1]+10)], fill="white")
    for x, t in ((46, "parts"), (62, "wire")):
        dr.line((X(x), Y(12.4), X(x), Y(15.6)), fill=INK, width=6); arrow(dr, (X(x), Y(12)), (X(x), Y(16.3)), INK, 22)
    dr.text((X(38), Y(2)), "4 m lane", font=font(26), fill="#555", anchor="mm"); dr.text((X(38), Y(27)), "6 m lorry lane", font=font(26), fill="#555", anchor="mm")
    y = Y(30)+30
    key(dr, 80, y, [(COL["shop"], "Shop", 0), (COL["steel"], "Rolling Mill", 0), (COL["goods"], "Palletised store, short side to the lane", 0), (COL["belt"], "Conveyor along each shop's back edge", 0)])
    for i, t in enumerate([f"{80*30:,} m². The old block took 6,400 m², with a Block Yard.", f"Busiest joint {top:.0f} of the 30 an hour a grade 1 line carries.",
        "Makes 6 frames, 1 motor and 22 sheets an hour from 9.2 steel.", "Not in it: the Mixer and concrete blocks, which need heat."]): dr.text((X(36), y+i*40), t, font=font(28), fill=INK)
    im.save(OUT/"footprints-manufacturing.png"); return bad

def petrochemical():
    bad, fill = check(PET); I = by(PET)
    bad += [f"{a} does not touch {b}" for a, b, _ in TOUCH if not touch(I[a], I[b])]
    fuel = [I[k] for k in ("Light oil", "Crude 1", "Crude 2", "Methane holder", "Fuel gas holder")]
    fire = min(gap(a, b) for a in PET["items"] if a["kind"] == "heat" or a["id"] == "Reformer" for b in fuel); flare = min(gap(I["Flare"], b) for b in fuel)
    if fire < 14 or flare < 30: bad.append(f"fire {fire:.0f} m, flare {flare:.0f} m from fuel")
    pipes, _, _ = route(PET); length = sum(2*len(x[3]) for x in pipes); cells = [c for x in pipes for c in x[3]]
    print("Petrochemical", bad or "no problems", f"{fill:.0%} built, {length} m of pipe, {len(cells)-len(set(cells))} crossings, fire {fire:.0f} m, flare {flare:.0f} m")
    s = 21; im, dr, X, Y = canvas(PET, s, 170, 350, "Petrochemical plant, 112 x 62 m", "The Process Tower takes in four of the old modules. Hot modules are 20 m wide under a Heat Source, and everything on the lane is 10 m deep.")
    boxes(dr, PET, X, Y, s, 34)
    for a, b, f, path in pipes:
        c = PIPE[f][0]; pts = [(X(2*i+1), Y(2*j+1)) for i, j in path]
        def edge(o, t): return (X(min(max(2*t[0]+1, o["x"]), o["x"]+o["w"])), Y(min(max(2*t[1]+1, o["y"]), o["y"]+o["d"])))
        pts = [edge(I[a], path[0])]+pts+[edge(I[b], path[-1])]
        dr.line(pts, fill="white", width=15, joint="curve"); dr.line(pts, fill=c, width=9, joint="curve"); arrow(dr, pts[-2], pts[-1], c, 22)
    for a, b, t in TOUCH[:3]:
        o, q = I[a], I[b]; x = q["x"]; y = {"medium oil": 36, "heavy oil": 24, "fuel gas": 32}[t]; c = {"medium oil": "#b36b00", "heavy oil": PIPE["heavy"][0], "fuel gas": PIPE["gas"][0]}[t]; k = -1 if t == "medium oil" else 1
        p0, p1 = (X(x)-k*26, Y(y)), (X(x)+k*30, Y(y)); dr.line((*p0, *p1), fill="white", width=17); dr.line((*p0, *p1), fill=c, width=10); arrow(dr, p0, (p1[0]+k*6, p1[1]), c, 26)
        dr.text((X(x)+(8 if k > 0 else -8), Y(y)-16), t, font=font(20, True), fill=INK, anchor="ls" if k > 0 else "rs")
    dr.text((X(56), Y(59)), "lorry lane", font=font(30), fill="#555", anchor="mm"); y = Y(62)+30
    key(dr, 80, y, [(COL["tower"], "Splits and washes liquids and gases", 0), (COL["hot"], "Fired reactors", 0), (COL["clean"], "Cleans fuel", 0), (COL["heat"], "Heat Source", 0), (COL["liquid"], "Liquid stores and water", 0), (COL["gas"], "Gas holders", 0), (COL["solid"], "Loose and mixed stores", 0)])
    key(dr, 720, y, [(c, t, 1) for c, t in PIPE.values()])
    for i, t in enumerate([f"{112*62:,} m² instead of 7,680 m², {fill:.0%} built on instead of 64%.", f"{length} m of pipe instead of 366 m.", f"Fire to fuel store {fire:.0f} m, flare to fuel store {flare:.0f} m.",
        "Coal gas is left out: it belongs beside the steelworks' coal.", "Heat and fumes pass between modules that touch."]): dr.text((1330, y+i*42), t, font=font(28), fill=INK)
    im.save(OUT/"footprints-petrochemical.png"); return bad
if __name__ == "__main__":
    if manufacturing()+petrochemical(): raise SystemExit("fix the problems first")
