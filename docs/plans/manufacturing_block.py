#!/usr/bin/env python3
"""The manufacturing block, drawn to scale and checked. Writes manufacturing-block.png and manufacturing-options.png beside this file.

Metres from the block's north-west corner, x east, y south. The steelworks lies north, so y -2..0 is the free strip on its
south edge, below Cooling (x 60-74). One tile is 2 m. Checked for each layout: nothing overlaps; everything is on the 2 m
grid and inside the plot; every joint and belt end meets on a real shared edge; every crew can walk in from outside; a
4 m wide vehicle can reach each store that lorries serve; no belt carries more than its rate.
"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n, b=0: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial%s.ttf" % (" Bold" if b else ""), n)
COL = {"main": "#a4573a", "steel": "#5d6c73", "assembly": "#8a6a3b", "store": "#4f7a68", "later": "#b5ad9a", "lane": "#c9c6bd"}
RATE = {"single": 30, "double": 60}  # Units an hour at G1 (scripts/goods_lines.gd).
COOLING = (60, -24, 14, 22)

# name: x, y, width, depth, colour, line under the name, has a crew
MAIN = {
 "size": (80, 80),
 "mods": {
  "Rolling Mill": (20, 4, 38, 20, "steel", "looping mill, red-hot loops on the floor", 1),
  "Wire and Tube Works": (62, 8, 14, 26, "main", "22 m chain\ndraw bench", 1),
  "Frame and Vessel Shop": (10, 26, 24, 16, "main", "12 m riveting tower, plate rolls", 1),
  "Press Shop": (34, 26, 26, 16, "main", "crank press, 5 m flywheel", 1),
  "Machine Shop": (62, 40, 14, 26, "main", "vertical turning\nmill, line shaft", 1),
  "Assembly Shop": (28, 42, 32, 22, "assembly", "travelling crane over a turntable", 1),
  "Block Yard": (0, 10, 20, 14, "main", "mixer and block press", 1),
  "Site Office": (18, 48, 10, 12, "later", "reserved, 8 x 12", 0)},
 "stores": {"S": (58, -2, 6, 10, "Steel", 0), "C": (66, 2, 10, 6, "Copper, iron", 1), "P": (62, 34, 10, 6, "Wire, pipe", 0),
  "M": (18, 42, 10, 6, "Wood, clay", 1), "D": (10, 4, 10, 6, "Rebar, sheet", 1), "B": (0, 4, 10, 6, "Sand, slag", 1),
  "F": (28, 64, 10, 6, "Parts out", 1), "G": (38, 64, 10, 6, "Frames, tools", 1)},
 "lanes": [(76, -2, 4, 82), (0, 70, 76, 10), (0, 42, 18, 28), (0, 0, 20, 4)],
 # Palletised Storage has its inlet and outlet in the middle of its short ends, and a belt only docks there. So S stands
 # end on to Cooling and the main belt starts at its south end; P is turned to face the belt.
 "belts": [("single", [(60, y) for y in range(8, 48, 2)], "steel, wire and fasteners"), ("single", [(54, 24)], "sheet"), ("single", [(60, 58)], "")],
 # a, b, vertical or horizontal edge, its line, the tile on it, what passes
 "joints": [("Cooling", "S", "h", -2, 60, "steel 12/h"), ("S", "Rolling Mill", "v", 58, 4, "steel 6"), ("S", "Wire and Tube Works", "h", 8, 62, "steel 2"),
  ("C", "Wire and Tube Works", "h", 8, 70, "copper 2"), ("S", "belt0", "h", 8, 60, ""), ("belt0", "Press Shop", "v", 60, 28, "steel 3"), ("P", "belt0", "v", 62, 36, ""),
  ("Press Shop", "belt0", "v", 60, 38, "fasteners"), ("belt0", "Machine Shop", "v", 62, 42, "steel, fasteners"), ("belt0", "Assembly Shop", "v", 60, 46, "wire"),
  ("Rolling Mill", "belt1", "h", 24, 54, "sheet"), ("belt1", "Press Shop", "h", 26, 54, ""), ("Machine Shop", "belt2", "v", 62, 58, "moving parts"), ("belt2", "Assembly Shop", "v", 60, 58, ""),
  ("Wire and Tube Works", "P", "h", 34, 66, ""), ("Rolling Mill", "D", "v", 20, 6, "rebar, sheet"), ("D", "Block Yard", "h", 10, 14, "rebar"), ("B", "Block Yard", "h", 10, 4, "sand, slag"),
  ("Press Shop", "Frame and Vessel Shop", "v", 34, 38, "steel, fasteners"), ("Press Shop", "Assembly Shop", "h", 42, 44, "cores, insulators, fasteners"),
  ("Frame and Vessel Shop", "Assembly Shop", "h", 42, 30, "frames"), ("M", "Assembly Shop", "v", 28, 44, "wood"), ("Assembly Shop", "F", "h", 64, 32, ""), ("Assembly Shop", "G", "h", 64, 42, "")],
 # belt, then what gets on (+) and off (-), in the order it runs, an hour; W&T at full speed on wire is the worst case
 "loads": {"belt0": [("steel", 4), ("steel to Press and Frames", -3), ("wire, worst case", 12), ("fasteners to the Machine Shop", 2), ("to the Machine Shop", -3), ("to Assembly", -12)],
  "belt1": [("sheet for cores", 2), ("", -2)], "belt2": [("moving parts", 6), ("", -6)]}}

STARTER = {  # Everything touches; no belt at all.
 "size": (80, 44), "title": "Option B: small starter, 80 x 44 m, everything touches", "note": "No belts, no mill. Cheapest and quickest,\nbut sheet and rebar need a second site and\nnothing can be added in the middle later.",
 "mods": {"Press Shop": (30, 4, 26, 16, "main", "crank press", 1), "Wire and Tube Works": (56, 4, 14, 28, "main", "draw bench", 1), "Frame and Vessel Shop": (6, 4, 24, 16, "main", "riveting tower", 1),
  "Assembly Shop": (26, 20, 30, 14, "assembly", "crane and turntable", 1)},
 "stores": {"S": (52, -2, 10, 6, "Steel", 0), "C": (64, -2, 10, 6, "Copper", 1), "M": (16, 20, 10, 6, "Wood, clay", 1), "F": (56, 32, 10, 6, "Parts out", 1)},
 "lanes": [(74, -2, 6, 46), (0, 38, 74, 6), (0, 20, 16, 18)], "belts": [], "loads": {},
 "joints": [("Cooling", "S", "h", -2, 60, ""), ("S", "Press Shop", "h", 4, 54, "steel"), ("S", "Wire and Tube Works", "h", 4, 58, "steel"), ("C", "Wire and Tube Works", "h", 4, 66, "copper"),
  ("Press Shop", "Frame and Vessel Shop", "v", 30, 10, "steel"), ("Press Shop", "Assembly Shop", "h", 20, 40, "fasteners"), ("Wire and Tube Works", "Assembly Shop", "v", 56, 26, "wire"),
  ("Frame and Vessel Shop", "Assembly Shop", "h", 20, 28, "frames"), ("M", "Assembly Shop", "v", 26, 22, "wood"), ("Wire and Tube Works", "F", "h", 32, 62, "")]}
LOOP = {  # One paired belt down the middle, every module on it.
 "size": (80, 80), "title": "Option C: one main belt, 80 x 80 m", "note": "Every module on one paired belt (60/h).\nEasiest to read, but one full belt stops all,\nevery module needs a splitter, sand and clay\ncannot ride it, sheet has to go back to the\nPress Shop by hand, and the Machine Shop\nand Block Yard no longer reach it.",
 "mods": {"Rolling Mill": (16, 14, 38, 20, "steel", "looping mill", 1), "Wire and Tube Works": (60, 8, 12, 26, "main", "draw bench", 1), "Press Shop": (52, 38, 22, 18, "main", "crank press", 1),
  "Frame and Vessel Shop": (26, 38, 24, 18, "main", "riveting tower", 1), "Assembly Shop": (0, 38, 24, 26, "assembly", "crane, turntable", 1)},
 "stores": {"S": (56, -2, 6, 10, "Steel", 0), "C": (64, 2, 10, 6, "Copper", 1), "M": (2, 28, 10, 6, "Wood, leather", 1), "F": (8, 64, 10, 6, "Parts out", 1), "D": (16, 8, 10, 6, "Rebar, sheet", 1)},
 "lanes": [(74, -2, 6, 82), (0, 70, 74, 10), (0, 0, 40, 8), (0, 8, 16, 20)],
 "belts": [("double", [(x, y) for y in range(8, 34, 2) for x in (56, 58)] + [(x, y) for y in (34, 36) for x in range(58, 0, -2)], "all goods")], "loads": {"belt0": [("steel", 12), ("wire", 12), ("fasteners", 12), ("frames", 2)]},
 "joints": [("Cooling", "S", "h", -2, 60, ""), ("S", "belt0", "h", 8, 58, "steel"), ("C", "Wire and Tube Works", "h", 8, 68, "copper"), ("S", "Wire and Tube Works", "h", 8, 60, "steel"), ("Wire and Tube Works", "belt0", "v", 60, 24, "wire"),
  ("belt0", "Press Shop", "h", 38, 54, ""), ("belt0", "Frame and Vessel Shop", "h", 38, 38, ""), ("belt0", "Assembly Shop", "h", 38, 12, ""), ("belt0", "Rolling Mill", "h", 34, 40, ""),
  ("M", "belt0", "h", 34, 6, ""), ("Rolling Mill", "D", "h", 14, 20, ""), ("Assembly Shop", "F", "h", 64, 12, "")]}

def check(name, L):
    W, H = L["size"]; box = {n: m[:4] for n, m in L["mods"].items()}; box.update({n: s[:4] for n, s in L["stores"].items()})
    for i, b in enumerate(L["belts"]): box.update({f"belt{i}:{c}": (*c, 2, 2) for c in b[1]})
    own = {}
    for n, (x, y, w, h) in box.items():
        assert not (x % 2 or y % 2 or w % 2 or h % 2), ("off the grid", n)
        assert 0 <= x and x + w <= W and (-2 if n in L["stores"] else 0) <= y and y + h <= H, ("outside", n)
        for i in range(x // 2, (x + w) // 2):
            for j in range(y // 2, (y + h) // 2): assert (i, j) not in own, ("overlap", n, own.get((i, j))); own[i, j] = n
    lane = {(i, j) for x, y, w, h in L["lanes"] for i in range(x // 2, (x + w) // 2) for j in range(y // 2, (y + h) // 2)}
    assert not lane & set(own), ("built on a lane", {own[t] for t in lane & set(own)})
    who = lambda t: own.get(t, "Cooling" if 30 <= t[0] < 37 and -12 <= t[1] < -1 else "").split(":")[0]
    for a, b, o, line, at, _ in L["joints"]:  # The two tiles on either side of the edge belong to the two that join.
        two = ((line // 2 - 1, at // 2), (line // 2, at // 2)) if o == "v" else ((at // 2, line // 2 - 1), (at // 2, line // 2))
        assert {who(t) for t in two} == {a, b}, ("no such edge", a, b, [who(t) for t in two])
    # On foot, from the open west, south and east sides; the steelworks closes the north. Nobody steps over a belt.
    land = lambda t: -1 <= t[0] <= W // 2 and 0 <= t[1] <= H // 2 and t not in own
    seen, todo = set(), [(-1, j) for j in range(H // 2)]
    while todo:
        t = todo.pop()
        if t in seen or not land(t): continue
        seen.add(t); todo += [(t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)]
    beside = lambda n, area: sum(any(q in area for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))) for (i, j), o in own.items() if o == n)
    for n, m in L["mods"].items():
        if m[6]: assert beside(n, seen), ("no way in", n)
    # A 4 x 4 m vehicle square moves over the lanes only; the ground outside the plot is taken as road.
    road = lambda t: t in lane or (not (0 <= t[0] < W // 2 and t[1] < H // 2) and t[1] >= 0)
    fits = lambda t: all(road((t[0] + i, t[1] + j)) for i in (0, 1) for j in (0, 1)) and -3 <= t[0] <= W // 2 + 1 and t[1] <= H // 2 + 1
    went, todo = set(), [(-3, 4)]
    while todo:
        t = todo.pop()
        if t in went or not fits(t): continue
        went.add(t); todo += [(t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)]
    driven = {(x + i, y + j) for x, y in went for i in (0, 1) for j in (0, 1)}
    for n, s in L["stores"].items():
        if s[5]: assert beside(n, driven), ("no lorry reaches", n)
    peak = {}
    for b, events in L["loads"].items():
        load = most = 0
        for _, q in events: load += q; most = max(most, load)
        limit = RATE[L["belts"][int(b[4:])][0]]; assert most <= limit, (b, most); peak[b] = f"{most} of {limit}/h"
    used = sum(w * h for n, (x, y, w, h) in box.items())
    print(f"{name}: {len(L['mods'])} modules, {len(L['stores'])} stores, {used} of {W * H} m2 built on ({100 * used / W / H:.0f}%). Belt peaks: {peak or 'no belts'}. All checks pass.")

def draw(L, K, full=True):
    W, H = L["size"]; top = 7 if full else 4; im = Image.new("RGB", (W * K + 2 * K, (H + top + 1) * K), "#f1eee6"); d = ImageDraw.Draw(im); ox, oy = K, top * K
    R = lambda x, y, w, h: (ox + x * K, oy + y * K, ox + (x + w) * K, oy + (y + h) * K)
    d.rectangle(R(0, 0, W, H), fill="#e2ddd0")
    for x, y, w, h in L["lanes"]: d.rectangle(R(x, y, w, h), fill=COL["lane"])
    for i in range(0, W + 1): d.line((ox + i * K, oy, ox + i * K, oy + H * K), fill="#c2bcab" if i % 10 == 0 else "#d8d3c6", width=1)
    for i in range(0, H + 1): d.line((ox, oy + i * K, ox + W * K, oy + i * K), fill="#c2bcab" if i % 10 == 0 else "#d8d3c6", width=1)
    d.rectangle(R(0, 0, W, H), outline="#2b2b2b", width=3)
    d.rectangle(R(0, -top, W, top - 2), fill="#b9b4a7"); d.rectangle(R(60, -top, 14, top - 2), fill="#5e8f86")
    small = F(int(K * .95 + (0 if full else 4))); d.text((ox + 67 * K, oy - (top + 2) / 2 * K), "Cooling", font=F(int(K * 1.1), 1), fill="white", anchor="mm")
    d.text((ox + 25 * K, oy - (top + 2) / 2 * K), "Steelworks, 80 x 80 m (its south edge)", font=F(int(K * 1.2), 1), fill="#3a3a3a", anchor="mm")
    for kind, cells, label in L["belts"]:
        for x, y in cells: d.rectangle(R(x, y, 2, 2), fill="#e08a3c", outline="#a85f1f")
        path = cells if kind == "single" else cells[::2][:13] + cells[26:55]
        if len(path) > 2:
            for (x, y), (u, v) in list(zip(path, path[1:]))[::2]:
                dx, dy = u - x, v - y
                if abs(dx) + abs(dy) != 2: continue
                m = 2 if kind == "single" else (4 if dy else 2); cx, cy = ox + (x + 1 + (1 if kind == "double" and dy else 0)) * K, oy + (y + 1 + (1 if kind == "double" and dx else 0)) * K; s = K * .55; ux, uy = dx / 2, dy / 2
                d.polygon([(cx + ux * s, cy + uy * s), (cx - ux * s - uy * s, cy - uy * s + ux * s), (cx - ux * s + uy * s, cy - uy * s - ux * s)], fill="white")
    for n, (x, y, w, h, c, sub, _) in L["mods"].items():
        a = R(x, y, w, h); d.rectangle(a, fill=COL[c], outline="#f7f4ec", width=3); narrow = w <= 14
        name = n.replace(" and ", "\nand ").replace(" Works", "\nWorks").replace("Machine Shop", "Machine\nShop").replace("Site Office", "Site\nOffice") if narrow else n
        big = F(int(K * (1.35 if narrow else 1.6)), 1); size = "" if n == "Site Office" else f"{w} x {h} m"; body = "\n".join(t for t in (size, sub if full else "") if t); cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2; lines = name.count("\n") + 1
        if n == "Site Office": body = "reserved\n8 x 12 m"
        d.multiline_text((cx, cy - K * .3), name, font=big, fill="white", anchor="md", align="center") if lines == 1 else d.multiline_text((cx, cy - K * .3 - lines * K * .75), name, font=big, fill="white", anchor="mm", align="center")
        d.multiline_text((cx, cy + K * .2), body, font=F(int(K * 1.05) + (0 if full else 4)), fill="white", anchor="ma", align="center", spacing=4)
    for n, (x, y, w, h, what, _) in L["stores"].items():
        a = R(x, y, w, h); d.rectangle(a, fill=COL["store"], outline="#f7f4ec", width=3); cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
        d.text((cx, cy - K * .9), f"Store {n}", font=F(int(K * 1.2), 1), fill="white", anchor="mm"); d.text((cx, cy + K * .7), what, font=F(int(K * 1.02) + (0 if full else 3)), fill="white", anchor="mm")
    for a, b, o, line, at, what in L["joints"]:
        q = (ox + line * K - K * .4, oy + at * K + 2, ox + line * K + K * .4, oy + (at + 2) * K - 2) if o == "v" else (ox + at * K + 2, oy + line * K - K * .4, ox + (at + 2) * K - 2, oy + line * K + K * .4)
        d.rectangle(q, fill="#ffd45e", outline="#5b4a1a"); box = L["mods"] | L["stores"]; r = box.get(a); mx, my = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2; s = K * .42
        if a == "Cooling": r = COOLING
        if r: dx, dy = ((1 if r[0] < line else -1), 0) if o == "v" else (0, (1 if r[1] < line else -1))
        else: r = box[b]; dx, dy = ((1 if r[0] >= line else -1), 0) if o == "v" else (0, (1 if r[1] >= line else -1))
        d.polygon([(mx + dx * s, my + dy * s), (mx - dx * s * .7 - dy * s, my - dy * s * .7 + dx * s), (mx - dx * s * .7 + dy * s, my - dy * s * .7 - dx * s)], fill="#3b2f0d")
        if full and what: # The label goes on the side with room: inside whichever of the two is a module.
            into = b in L["mods"]
            if o == "v": side = (1 if L["mods"][b][0] >= line else -1) if into else (1 if box[a][0] >= line else -1); pos, anchor = (ox + line * K + side * K * .7, my), "lm" if side > 0 else "rm"
            else: side = (1 if L["mods"][b][1] >= line else -1) if into else (1 if a in box and box[a][1] >= line else -1); pos, anchor = (mx, oy + line * K + side * K * 1.2), "mm"
            if (a, b) == ("S", "Wire and Tube Works"): pos, anchor = (mx - K * .7, pos[1]), "lm" # Clear of the belt.
            if a == "Cooling": pos, anchor = (mx - K * 1.6, my - K * 1.2), "rm"
            d.text(pos, what, font=small, fill="#fff0bd" if a != "Cooling" else "#2b2b2b", anchor=anchor)
    return im

if __name__ == "__main__":
    for n, L in (("Recommended", MAIN), ("Option B", STARTER), ("Option C", LOOP)): check(n, L)
    K = 16; plan = draw(MAIN, K); side = 320; sheet = Image.new("RGB", (plan.width + side, plan.height + 70), "#f1eee6"); sheet.paste(plan, (0, 70)); d = ImageDraw.Draw(sheet)
    d.text((K, 36), "Manufacturing block, 80 x 80 m, south of the steelworks", font=F(32, 1), fill="#2b2b2b", anchor="lm")
    d.text((ox := K + 24 * K, 0), "", font=F(10)); x = plan.width + 6; y = 90
    text = lambda t, n=17, b=0, c="#2b2b2b": (d.multiline_text((x, y), t, font=F(n, b), fill=c, spacing=5), d.multiline_textbbox((x, y), t, font=F(n, b), spacing=5)[3] + 10)[1]
    y = text("Steel, 12 an hour", 22, 1); y = text("Rolling Mill 6\nWire and Tube Works 2\nFrame and Vessel Shop 2\nPress Shop 1\nMachine Shop 1"); y += 16
    y = text("Key", 22, 1)
    for c, t in (("#a4573a", "Module with a crew"), (COL["steel"], "Rolling Mill"), (COL["assembly"], "Assembly Shop"), (COL["store"], "Store, 10 x 6 m"), ("#e08a3c", "Belt, 30 an hour"), ("#ffd45e", "Port or shared edge"), (COL["lane"], "Lorry lane, 4 m or wider"), (COL["later"], "Kept free")):
        d.rectangle((x, y, x + 26, y + 20), fill=c, outline="#2b2b2b"); d.text((x + 36, y + 10), t, font=F(17), fill="#2b2b2b", anchor="lm"); y += 29
    y += 16; y = text("Build order", 22, 1); y = text("1  Wire and Tube Works,\n    Machine Shop, Store M\n2  Rolling Mill, Assembly Shop,\n    Stores S, C and P, main belt\n3  Press Shop, Frame and Vessel\n    Shop, Block Yard, Stores B, D,\n    F and G, Site Office"); y += 16
    y = text("Notes", 22, 1); y = text("Numbers are units an hour at\nthe proposed batch sizes.\nA light square is 1 m, a darker\nline is every 10 m.\nThe west, south and east sides\nare taken to be open to roads.")
    # lane labels
    for t, cx, cy, turn in (("Lorry lane, 10 m", 37, 75, 0), ("Lorry yard, 18 x 28 m", 9, 62, 0), ("Lorry lane, 4 m", 78, 44, 1), ("4 m lane", 10, 2, 0), ("2 m path", 40, 25, 0)):
        f = F(17, 1); w = int(d.textlength(t, font=f)) + 4; g = Image.new("RGBA", (w, 24)); ImageDraw.Draw(g).text((w / 2, 12), t, font=f, fill="#55524a", anchor="mm"); g = g.rotate(90, expand=True) if turn else g
        sheet.paste(g, (int(K + cx * K - g.width / 2), int(70 + 7 * K + cy * K - g.height / 2)), g)
    sheet.save(f"{HERE}/manufacturing-block.png")
    a, b = draw(STARTER, 11, False), draw(LOOP, 11, False); pic = Image.new("RGB", (a.width + b.width + 20, b.height + 70), "#f1eee6"); d = ImageDraw.Draw(pic); at = 0
    for L, im in ((STARTER, a), (LOOP, b)):
        d.text((at + 10, 34), L["title"], font=F(25, 1), fill="#2b2b2b", anchor="lm"); pic.paste(im, (at, 70)); spot = (at + 14, 70 + a.height + 20) if L is STARTER else (at + 330, 70 + 44 + 660)
        d.multiline_text(spot, L["note"], font=F(21 if L is STARTER else 17), fill="#2b2b2b", spacing=6); at += im.width + 20
    pic.save(f"{HERE}/manufacturing-options.png"); print(sheet.size, pic.size)
