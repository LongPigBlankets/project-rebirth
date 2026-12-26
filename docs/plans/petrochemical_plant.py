#!/usr/bin/env python3
"""Rough petrochemical plant: checks three layouts and draws them to scale (metres, 2 m tiles, north up).
python3 petrochemical_plant.py writes petrochem-options.png, petrochem-recommended.png and petrochem-heights.png beside this file."""
import heapq, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).parent
FD = "/System/Library/Fonts/Supplemental/"
font = lambda n, bold=False: ImageFont.truetype(FD+("Arial Bold.ttf" if bold else "Arial.ttf"), n)
INK, PAPER, YARD, LANE = "#22262a", "#f6f3ec", "#e7e1d3", "#c9c4b8"
KIND = {"sep": ("#a9cdca", "Splits oil by boiling point"), "hot": ("#e3a594", "Hot reactors that crack or reform"),
        "clean": ("#b5d3a6", "Cleans fuel or gas"), "heat": ("#f0c987", "Heat Source: burns fuel, gives heat and steam"),
        "stack": ("#c3b9d6", "Flare and chimneys"), "liquid": ("#dfe9d8", "Liquid stores and water"),
        "gas": ("#b3cbe8", "Gas holders"), "solid": ("#d8bfa0", "Loose and mixed stores")}
#        kind, w, d, tallest element (m), stage, short name
M = {"HS": ("heat", 20, 14, 10.5, "Heat Source"), "WORKS": ("clean", 24, 20, 18, "Diesel Works"),
     "COL": ("sep", 20, 20, 40, "Crude Column"), "CRACK": ("hot", 24, 20, 38, "Cracker"),
     "VAC": ("sep", 16, 14, 30, "Vacuum Column"), "LIGHT": ("sep", 16, 12, 28, "Light Oil Column"),
     "REF": ("hot", 20, 16, 22, "Gas Reformer"), "WASH": ("clean", 14, 14, 24, "Gas Washer"),
     "BENCH": ("hot", 20, 14, 14, "Coal Gas Bench"), "FLARE": ("stack", 12, 12, 40, "Flare"),
     "BIG": ("stack", 10, 10, 40, "Large Exhaust Chimney"), "SMALL": ("stack", 6, 6, 22, "Exhaust Chimney"),
     "HOLD": ("gas", 12, 12, 14, "Gas Holder"), "TANK": ("liquid", 10, 6, 6.5, ""), "COOL": ("liquid", 12, 6, 6.3, "Coolant Tank"),
     "LOOSE": ("solid", 10, 6, 5.6, "Loose Store"), "MIX": ("solid", 10, 6, 7, "Mixed Storage")}
def place(key, x, y, stage, name=None, turn=False):
    k, w, d, h, n = M[key]
    if turn: w, d = d, w
    return dict(key=key, kind=k, x=x, y=y, w=w, d=d, h=h, stage=stage, name=name or n, id=name or n)
p = place
A = dict(title="A. Compact, 80 x 80 m", size=(80, 80), lane=(62, 68), items=[
    p("FLARE",0,0,3), p("HS",14,0,2,"Heat Source 2"), p("BIG",34,4,2), p("HS",44,0,3,"Heat Source 3"), p("VAC",64,0,3),
    p("COOL",2,14,2), p("TANK",4,20,2,"Water"), p("COL",14,14,2), p("CRACK",34,14,3), p("REF",58,14,3), p("LIGHT",12,34,2),
    p("WORKS",32,34,1), p("HS",56,34,1,"Heat Source 1"), p("TANK",56,48,1,"Oil waste"), p("LOOSE",66,48,1,"Solid fuel"),
    p("TANK",0,56,2,"Light oil"), p("TANK",12,56,2,"Heavy oil"), p("TANK",24,56,2,"Kerosene"), p("TANK",36,56,1,"Stale diesel"),
    p("TANK",48,56,1,"Diesel"), p("TANK",60,56,3,"Lubricant"), p("TANK",0,68,2,"Crude 1"), p("TANK",12,68,2,"Crude 2"), p("MIX",24,68,1),
    p("HOLD",44,68,3,"Fuel gas holder")],
    pipes=[("Crude 1","Crude Column","crude"),("Crude Column","Diesel Works","medium"),("Crude Column","Heavy oil","heavy"),
      ("Stale diesel","Diesel Works","diesel"),("Diesel Works","Diesel","diesel"),("Diesel Works","Kerosene","diesel"),("Light Oil Column","Light oil","light"),
      ("Cracker","Fuel gas holder","gas"),("Vacuum Column","Lubricant","heavy"),("Crude Column","Flare","relief")],
    note=["No Coal Gas Bench and no Gas Washer: they do not fit.", "Only one gas holder. Stage 1 stands in the middle, boxed in later."])
Bp = dict(title="B. Along the road, 120 x 64 m  -  RECOMMENDED", size=(120, 64), lane=(58, 64), stages=[(0,32,1,"Stage 1"),(33,77,2,"Stage 2"),(78,120,3,"Stage 3")], items=[
    p("HS",0,0,1,"Heat Source 1"), p("LOOSE",20,0,1,"Solid fuel"), p("SMALL",20,8,1), p("WORKS",0,14,1), p("TANK",24,14,1,"Oil waste",True),
    p("HOLD",0,34,3,"Methane holder"), p("HOLD",14,34,3,"Fuel gas holder"),
    p("HS",34,0,2,"Heat Source 2"), p("BIG",54,4,2), p("COL",34,14,2), p("LIGHT",34,34,2), p("COOL",50,34,2,None,True), p("TANK",56,34,2,"Water",True),
    p("HS",64,0,3,"Heat Source 3"), p("CRACK",54,14,3), p("LOOSE",64,34,3,"Coke"), p("VAC",84,0,3), p("REF",78,14,3), p("WASH",98,14,3), p("BENCH",98,28,3),
    p("FLARE",108,0,3),
    p("TANK",0,52,1,"Stale diesel"), p("TANK",12,52,1,"Diesel"), p("TANK",24,52,2,"Kerosene"), p("TANK",36,52,2,"Crude 1"), p("TANK",48,52,2,"Light oil"),
    p("TANK",60,52,2,"Crude 2"), p("TANK",72,52,2,"Heavy oil"), p("TANK",84,52,3,"Lubricant"), p("LOOSE",98,52,3,"Coal"), p("MIX",110,52,1)],
    pipes=[("Crude Column","Diesel Works","medium"),("Light Oil Column","Light oil","light"),("Crude 1","Crude Column","crude"),
      ("Cracker","Heavy oil","heavy"),("Diesel Works","Diesel","diesel"),("Stale diesel","Diesel Works","diesel"),("Diesel Works","Kerosene","diesel"),
      ("Cracker","Fuel gas holder","gas"),("Cracker","Methane holder","gas"),("Vacuum Column","Lubricant","heavy"),("Gas Washer","Flare","relief"),("Coal","Coal Gas Bench","solid")],
    note=["Each stage is a finished plant and stands beside the last one.", "Stores share one lorry lane. Coal gas is included."])
C = dict(title="C. Three yards, 120 x 108 m", size=(120, 108), lane=(48, 56), items=[
    p("HS",0,0,1,"Heat Source 1"), p("LOOSE",20,0,1,"Solid fuel"), p("SMALL",20,8,1), p("WORKS",0,14,1), p("TANK",24,18,1,"Oil waste",True),
    p("TANK",0,42,1,"Stale diesel"), p("TANK",12,42,1,"Diesel"), p("TANK",24,42,2,"Kerosene"), p("MIX",36,42,1), p("TANK",48,42,2,"Light oil"),
    p("HS",60,0,2,"Heat Source 2"), p("BIG",80,4,2), p("HS",90,0,3,"Heat Source 3"), p("COL",60,14,2), p("CRACK",80,14,3), p("LOOSE",104,14,3,"Coke"),
    p("COOL",54,14,2,None,True), p("TANK",54,26,2,"Water",True), p("LIGHT",60,34,2), p("TANK",78,42,2,"Crude 1"), p("TANK",90,42,2,"Crude 2"), p("TANK",102,42,2,"Heavy oil"),
    p("HOLD",28,56,3,"Fuel gas holder"), p("HOLD",42,56,3,"Methane holder"), p("TANK",60,56,3,"Lubricant"), p("SMALL",70,72,3,"Exhaust Chimney 2"),
    p("VAC",48,78,3), p("HS",64,78,3,"Heat Source 4"), p("REF",84,78,3), p("WASH",104,78,3), p("BENCH",98,94,3), p("LOOSE",88,96,3,"Coal"), p("FLARE",0,96,3)],
    pipes=[("Crude 1","Crude Column","crude"),("Crude Column","Diesel Works","medium"),("Light Oil Column","Light oil","light"),("Stale diesel","Diesel Works","diesel"),
      ("Diesel Works","Diesel","diesel"),("Diesel Works","Kerosene","diesel"),("Cracker","Heavy oil","heavy"),("Heavy oil","Heat Source 4","heavy"),
      ("Cracker","Fuel gas holder","gas"),("Cracker","Methane holder","gas"),("Fuel gas holder","Gas Reformer","gas"),("Vacuum Column","Lubricant","heavy"),("Fuel gas holder","Flare","relief")],
    note=["Most room between fire and fuel, but nearly twice the land,", "a fourth Heat Source and pipes under the road."])
FLUID = {"crude": ("#4a2a1d", "Crude oil"), "medium": ("#b36b00", "Medium oil"), "heavy": ("#7c3b52", "Heavy oil, lubricant"), "diesel": ("#d02f2f", "Diesel, kerosene"),
         "light": ("#0f8a6c", "Light oil"), "gas": ("#2257b8", "Fuel gas and methane"), "relief": ("#6f48a8", "Surplus gas to the flare"), "solid": ("#8a6a3f", "Loose goods in a trough")}
NEEDS_HEAT = {"Diesel Works", "Crude Column", "Cracker", "Vacuum Column"}   # through a chain of touching heat users
FIRED = {"HS", "REF", "BENCH"}; LIGHT = {"Light oil", "Fuel gas holder", "Methane holder", "Crude 1", "Crude 2"}

def gap(a, b):
    dx = max(b["x"]-a["x"]-a["w"], a["x"]-b["x"]-b["w"]); dy = max(b["y"]-a["y"]-a["d"], a["y"]-b["y"]-b["d"])
    return math.hypot(max(dx, 0), max(dy, 0)) if max(dx, dy) >= 0 else -1
def touch(a, b):
    ox = min(a["x"]+a["w"], b["x"]+b["w"])-max(a["x"], b["x"]); oy = min(a["y"]+a["d"], b["y"]+b["d"])-max(a["y"], b["y"])
    return (ox >= 2 and oy == 0) or (oy >= 2 and ox == 0)
def cells(m): return {(i, j) for i in range(m["x"]//2, (m["x"]+m["w"])//2) for j in range(m["y"]//2, (m["y"]+m["d"])//2)}
def ring(m, free): return {(i+a, j+b) for i, j in cells(m) for a, b in ((1,0),(-1,0),(0,1),(0,-1))} & free
def route(opt, tries=250):
    """Lays the pipes one after another and keeps the shortest of many orders."""
    rnd = random.Random(7); order = list(opt["pipes"]); best = None; stuck = {}
    for _ in range(tries):
        r = lay(opt, order)
        if isinstance(r, str): stuck[r] = stuck.get(r, 0)+1
        elif best is None or r[3] < best[3]: best = r
        rnd.shuffle(order)
    if best is None: raise SystemExit(f"{opt['title']}: cannot lay every pipe {stuck}")
    return best[:3]
def lay(opt, order):
    W, H = opt["size"][0]//2, opt["size"][1]//2; it = {m["id"]: m for m in opt["items"]}
    solid = set().union(*(cells(m) for m in opt["items"])); free = {(i, j) for i in range(W) for j in range(H)}-solid
    lane = {(i, j) for i, j in free if opt["lane"][0] <= j*2 < opt["lane"][1]}; used = {}; res = []
    total = 0
    for a, b, f in order:
        if touch(it[a], it[b]): continue
        goal = ring(it[b], free); q = []; best = {}
        for s in ring(it[a], free):
            for d in ((1,0),(-1,0),(0,1),(0,-1)): heapq.heappush(q, (0, s, d, (s,)))
        while q:
            c, n, d, path = heapq.heappop(q)
            if (n, d) in best: continue
            best[n, d] = 1
            if n in goal and n not in used: break
            for e in ((1,0),(-1,0),(0,1),(0,-1)):
                m = (n[0]+e[0], n[1]+e[1])
                if m not in free or e == (-d[0], -d[1]): continue
                if n in used and e != d: continue                       # cross another pipe straight, never run on it
                if m in used and used[m] == (abs(e[0]), abs(e[1])): continue
                heapq.heappush(q, (c+1+(1.5 if e != d else 0)+(12 if m in used else 0)+(6 if m in lane else 0), m, e, path+(m,)))
        else: return f"{a} -> {b}"
        total += c
        for i, c in enumerate(path):
            o = path[i+1] if i+1 < len(path) else path[i-1] if i else c
            used.setdefault(c, (abs(o[0]-c[0]), abs(o[1]-c[1])) if len(path) > 1 else (0, 0))
        res.append((a, b, f, path))
    return res, free, lane, total
def check(opt):
    I = opt["items"]; W, H = opt["size"]; bad = []
    for i, a in enumerate(I):
        if a["x"] < 0 or a["y"] < 0 or a["x"]+a["w"] > W or a["y"]+a["d"] > H: bad.append(a["id"]+" leaves the plot")
        if a["y"] < opt["lane"][1] and a["y"]+a["d"] > opt["lane"][0]: bad.append(a["id"]+" stands in the lane")
        for b in I[i+1:]:
            if gap(a, b) < 0: bad.append(f"{a['id']} overlaps {b['id']}")
    hot = {m["id"] for m in I if m["key"] == "HS"}
    for _ in I: hot |= {m["id"] for m in I if m["id"] in NEEDS_HEAT and any(touch(m, n) for n in I if n["id"] in hot)}
    bad += [n+" touches no heat" for n in NEEDS_HEAT & {m["id"] for m in I} if n not in hot]
    ref = next(m for m in I if m["id"] == "Gas Reformer")
    if not any(touch(ref, m) for m in I if m["key"] == "HS"): bad.append("Gas Reformer has no steam")
    flue = {m["id"] for m in I if m["key"] in ("BIG", "SMALL")}
    for _ in I: flue |= {m["id"] for m in I if m["key"] in ("HS", "WORKS", "COL", "CRACK", "REF", "VAC", "BENCH") and any(touch(m, n) for n in I if n["id"] in flue)}
    bad += [m["id"]+" has no way to a chimney" for m in I if m["key"] in FIRED and m["id"] not in flue]
    near = min((gap(a, b), a["id"], b["id"]) for a in I if a["key"] in FIRED for b in I if b["id"] in LIGHT)
    flare = min((gap(a, b), b["id"]) for a in I if a["key"] == "FLARE" for b in I if b["id"] in LIGHT)
    if near[0] < 14: bad.append(f"fire too near fuel {near}")
    if flare[0] < 30: bad.append(f"flare too near fuel {flare}")
    pipes, free, lane = route(opt)
    seen = set(lane); q = list(lane)
    while q:
        c = q.pop()
        for e in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (c[0]+e[0], c[1]+e[1])
            if n in free and n not in seen: seen.add(n); q.append(n)
    shut = [m["id"] for m in I if not ring(m, free) & seen]
    bad += [n+" cannot be reached" for n in shut if next(m for m in I if m["id"] == n)["y"] > 4]   # the open land north of the plot is walkable
    ends = [m["id"] for m in I if m["key"] in ("TANK", "MIX") and m["id"] not in ("Water", "Oil waste") and min(abs(m["y"]+m["d"]-opt["lane"][0]), abs(m["y"]-opt["lane"][1])) > 0]
    bad += [e+" is not on the lane" for e in ends]
    area = sum(m["w"]*m["d"] for m in I); length = sum(2*len(x[3]) for x in pipes)
    allc = [c for x in pipes for c in x[3]]; print(opt['title'][:2], len(allc)-len(set(allc)), 'places where one pipe steps over another')
    crossings = sum(1 for x in pipes if any(c in lane for c in x[3]))
    return dict(bad=bad, shut=shut, near=near, flare=flare, area=area, fill=area/(W*H), pipes=pipes, length=length, lane=crossings, count=len(I), joints=sum(touch(a, b) for i, a in enumerate(I) for b in I[i+1:]))

def fit(dr, text, box, big, bold=False, small=13, fill=INK):
    """Wrap text centred in a box at the largest size that fits."""
    x0, y0, x1, y1 = box
    for n in range(big, small-1, -1):
        f = font(n, bold); lines = []
        for part in text.split("\n"):
            line = ""
            for w in part.split():
                t = (line+" "+w).strip()
                if dr.textlength(t, f) <= x1-x0: line = t
                else: lines.append(line); line = w
            lines.append(line)
        lines = [l for l in lines if l]
        if all(dr.textlength(l, f) <= x1-x0 for l in lines) and len(lines)*n*1.16 <= y1-y0: break
    y = (y0+y1)/2-len(lines)*n*1.16/2
    for l in lines: dr.text(((x0+x1)/2, y), l, font=f, fill=fill, anchor="ma"); y += n*1.16
def draw(dr, opt, r, ox, oy, s):
    W, H = opt["size"]; X = lambda v: ox+v*s; Y = lambda v: oy+v*s
    dr.rectangle((X(0), Y(0), X(W), Y(H)), fill=YARD)
    dr.rectangle((X(0), Y(opt["lane"][0]), X(W), Y(opt["lane"][1])), fill=LANE)
    for v in range(0, W+1, 10): dr.line((X(v), Y(0), X(v), Y(H)), fill="#cdc6b5"); dr.text((X(v), Y(0)-6), str(v), font=font(int(s*1.5)), fill="#777", anchor="ms")
    for v in range(0, H+1, 10): dr.line((X(0), Y(v), X(W), Y(v)), fill="#cdc6b5"); dr.text((X(0)-6, Y(v)), str(v), font=font(int(s*1.5)), fill="#777", anchor="rm")
    dr.rectangle((X(0), Y(0), X(W), Y(H)), outline=INK, width=3)
    for m in opt["items"]:
        b = (X(m["x"]), Y(m["y"]), X(m["x"]+m["w"]), Y(m["y"]+m["d"]))
        dr.rectangle((b[0]+2, b[1]+2, b[2]-2, b[3]-2), fill=KIND[m["kind"]][0], outline=INK, width=max(2, int(s/6)))
        t = m["name"]+(f"\n{m['w']} x {m['d']} m\n{m['h']} m tall" if m["w"]*m["d"] > 80 or m["key"] == "BIG" else "")
        if m["key"] == "SMALL": t = "Exhaust Chimney 22 m"
        fit(dr, t, (b[0]+6, b[1]+4, b[2]-6, b[3]-4), int(s*2), m["w"]*m["d"] > 150)
        c = int(s*.85)
        if m["w"]*m["d"] > 100: dr.ellipse((b[0]+5, b[1]+5, b[0]+5+2*c, b[1]+5+2*c), fill=INK); dr.text((b[0]+5+c, b[1]+5+c), str(m["stage"]), font=font(int(c*1.4), True), fill="white", anchor="mm")
    for a, b, f, path in r["pipes"]:
        col = FLUID[f][0]; it = {m["id"]: m for m in opt["items"]}; pts = [(X(2*i+1), Y(2*j+1)) for i, j in path]
        def edge(m, c):
            x, y = 2*c[0]+1, 2*c[1]+1
            return (X(min(max(x, m["x"]), m["x"]+m["w"])), Y(min(max(y, m["y"]), m["y"]+m["d"])))
        pts = [edge(it[a], path[0])]+pts+[edge(it[b], path[-1])]
        dr.line(pts, fill="white", width=int(s*.75), joint="curve"); dr.line(pts, fill=col, width=int(s*.45), joint="curve")
        def head(p, q):
            d = math.atan2(q[1]-p[1], q[0]-p[0]); k = s*1.15
            dr.polygon([q]+[(q[0]-k*math.cos(d+t), q[1]-k*math.sin(d+t)) for t in (.5, -.5)], fill=col)
        head(pts[-2], pts[-1])
        if len(pts) > 12: m = len(pts)//2; head(pts[m-1], pts[m])
    cy = Y(sum(opt["lane"])/2); dr.text((X(W/2), cy), "lorry lane", font=font(int(s*2)), fill="#555", anchor="mm")

def legend(dr, x, y, n=26):
    for k, (c, t) in KIND.items():
        dr.rectangle((x, y, x+n*1.6, y+n), fill=c, outline=INK, width=2); dr.text((x+n*2.1, y+n/2), t, font=font(n), fill=INK, anchor="lm"); y += n*1.5
    return y
def legend2(dr, x, y, n=26):
    for k, (c, t) in FLUID.items():
        dr.line((x, y+n/2, x+n*1.6, y+n/2), fill=c, width=8); dr.text((x+n*2.1, y+n/2), t, font=font(n), fill=INK, anchor="lm"); y += n*1.5
    dr.ellipse((x+4, y, x+4+n, y+n), fill=INK); dr.text((x+4+n/2, y+n/2), "1", font=font(18, True), fill="white", anchor="mm")
    dr.text((x+n*2.1, y+n/2), "Building stage", font=font(n), fill=INK, anchor="lm"); return y
def facts(o, r):
    return [f"{o['size'][0]*o['size'][1]:,} m², {r['fill']:.0%} built on, {r['count']} modules and stores", f"{r['length']} m of pipe, {r['joints']} joints by touching, {r['lane'] or 'no'} pipes under the lane",
            f"Fire to fuel store {r['near'][0]:.0f} m, flare to fuel store {r['flare'][0]:.0f} m"]+o["note"]

def heights():
    s = 11; row = ["FLARE","BIG","COL","CRACK","VAC","LIGHT","WASH","REF","SMALL","WORKS","HS","HOLD","BENCH","TANK"]
    G = 7; W = int((sum(M[k][1] for k in row)+G*(len(row)+1))*s)+90; top = 170; H = top+44*s+230
    im = Image.new("RGB", (W, H), PAPER); dr = ImageDraw.Draw(im); g = top+44*s
    dr.text((60, 30), "How tall each module is", font=font(48, True), fill=INK)
    dr.text((60, 92), "Lined up side by side to one scale, not as they stand in the plant. Four elements reach 38 to 40 m. Shapes are rough.", font=font(28), fill="#555")
    for h in range(0, 41, 10): dr.line((70, g-h*s, W-20, g-h*s), fill="#d6cfbf" if h else INK, width=2 if h else 4); dr.text((62, g-h*s), f"{h} m", font=font(24), fill="#666", anchor="rm")
    x = 80+G*s/2
    for k in row:
        kind, w, d, h, n = M[k]; c = KIND[kind][0]; w *= s; Y = lambda m: g-m*s; cx = x+w/2; n = n or "Liquid Storage"
        box = lambda a, b, lo, hi, f=c: dr.rectangle((x+a*s, Y(hi), x+b*s, Y(lo)), fill=f, outline=INK, width=2)
        def tower(a, b, lo, hi):
            r = (b-a)*s/2; dr.rounded_rectangle((x+a*s, Y(hi), x+b*s, Y(lo)), radius=min(r, 26), fill=c, outline=INK, width=2)
            for t in range(int(lo)+4, int(hi)-1, 5): dr.line((x+a*s-6, Y(t), x+b*s+6, Y(t)), fill=INK, width=3)
        if k == "FLARE":
            for e in (.6, 11.4): dr.line((cx, Y(28), x+e*s, g), fill=INK, width=2)
            box(5.5, 6.5, 0, 37); dr.polygon([(cx-9, Y(37)), (cx-14, Y(39)), (cx, Y(40)), (cx+13, Y(38.7)), (cx+8, Y(37))], fill="#f08a24"); box(1, 4, 0, 4)
        elif k == "BIG": dr.polygon([(x+s, g), (x+2.6*s, Y(9)), (x+7.4*s, Y(9)), (x+9*s, g)], fill="#b9705a", outline=INK); box(3.6, 6.4, 9, 40)
        elif k == "SMALL": box(1.8, 4.2, 0, 3, "#b9705a"); box(2.1, 3.9, 3, 22)
        elif k == "COL": box(0, 4, 0, 8); box(15, 20, 0, 6); tower(6.5, 13, 0, 40); dr.line((x+13*s, Y(38), x+17*s, Y(38), x+17*s, Y(6)), fill=INK, width=5)
        elif k == "CRACK":
            box(1, 23, 0, 7); tower(3, 10, 7, 24); tower(14, 21, 7, 24)
            for a, b in ((3, 10), (14, 21)):
                dr.line((x+a*s, Y(24), x+(a+b)/2*s-8, Y(38), x+(a+b)/2*s+8, Y(38), x+b*s, Y(24)), fill=INK, width=4)
                for t in (27, 30, 33): q = (t-24)/14*(b-a)/2; dr.line((x+(a+q)*s, Y(t), x+(b-q)*s, Y(t)), fill=INK, width=2)
        elif k == "VAC": tower(3.5, 12, 4, 30); box(2.5, 13, 0, 4)
        elif k == "LIGHT": tower(3, 6.5, 0, 28); tower(9, 12.5, 0, 24); box(13, 16, 0, 4)
        elif k == "WASH": tower(2, 6, 0, 24); tower(8, 12, 0, 20)
        elif k == "REF": box(1, 19, 2, 15); box(3, 17, 15, 18); box(8.5, 11.5, 18, 22); [box(a, a+1, 0, 2) for a in (2, 9, 17)]
        elif k == "WORKS": [tower(a, a+3.6, 0, 18) for a in (1, 5.6, 10.2)]; dr.polygon([(x+15*s, Y(12)), (x+23*s, Y(12)), (x+23*s, Y(6)), (x+19*s, Y(2)), (x+15*s, Y(6))], fill=c, outline=INK); [dr.line((x+a*s, Y(6), x+a*s, g), fill=INK, width=4) for a in (15, 23)]
        elif k == "HS": box(0, 14, 0, 6); box(14, 20, 0, 8.5); box(15.5, 17.5, 8.5, 10.5)
        elif k == "HOLD": box(1, 11, 0, 10); [box(a, a+.5, 0, 14) for a in (0, 5.75, 11.5)]
        elif k == "BENCH": box(0, 16, 0, 9); box(2, 14, 9, 11); box(16.5, 19, 0, 14)
        else: box(0, 10, 0, 6.5)
        fit(dr, n, (x-G*s/2+4, g+14, x+w+G*s/2-4, g+90), 27, True); dr.text((cx, g+98), f"{h} m", font=font(32, True), fill=INK, anchor="ma")
        x += w+G*s
    dr.text((60, H-60), "The Heat Source is the grade 1 model, 10.5 m; grade 2 is still being drawn. The Crude Column is 32 m at grade 1 and 40 m at grade 2.", font=font(26), fill="#555")
    im.save(OUT/"petrochem-heights.png")

if __name__ == "__main__":
    res = []
    for o in (A, Bp, C):
        r = check(o); res.append(r); print(o["title"]); print("  problems:", r["bad"] or "none", "| reached only from outside the north edge:", r["shut"] or "none")
        for l in facts(o, r): print("  "+l)
        print("  nearest fire to fuel:", r["near"], "| flare:", r["flare"])
    if any(r["bad"] for r in res): raise SystemExit("fix the problems first")
    s = 13; L, T = 90, 260; w = L*4+int(320*s)+60; h = T+108*s+270
    im = Image.new("RGB", (w, h), PAPER); dr = ImageDraw.Draw(im)
    dr.text((L, 40), "Petrochemical plant, grades 1 and 2: three footprints at one scale", font=font(64, True), fill=INK)
    dr.text((L, 122), "Grid 10 m, north up. Rough plan, 25 December 2026. Heights are the tallest element of each module. Modules that touch join by themselves, so only longer pipes are drawn.", font=font(32), fill="#555")
    x = L
    for o, r in zip((A, Bp, C), res):
        dr.text((x, T-84), o["title"], font=font(44, True), fill="#a5341f" if "REC" in o["title"] else INK)
        draw(dr, o, r, x, T, s); y = T+o["size"][1]*s+24
        for l in facts(o, r): dr.text((x, y), l, font=font(30), fill=INK); y += 42
        if o is Bp: legend(dr, x, y+40, 30); legend2(dr, x+840, y+40, 30)
        x += o["size"][0]*s+L+30
    im.save(OUT/"petrochem-options.png")
    s = 20; im = Image.new("RGB", (120*s+160, 64*s+560), PAPER); dr = ImageDraw.Draw(im)
    dr.text((90, 26), "Recommended: along the road, 120 x 64 m", font=font(52, True), fill=INK); draw(dr, Bp, res[1], 90, 140, s)
    legend(dr, 90, 64*s+170, 28); legend2(dr, 930, 64*s+170, 28)
    for i, l in enumerate(facts(Bp, res[1])): dr.text((1500, 64*s+170+i*42), l, font=font(28), fill=INK)
    im.save(OUT/"petrochem-recommended.png"); heights()
