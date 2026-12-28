"""Light wear for everything painted: salvage_kit.export() calls it for the models named in LEVELS, so no builder has to ask for it.

The shared enamel (`Advanced_Enamel`) is almost blank. Here each of its flat plates gets one sample of `advanced_plates` instead, whose outer 0.16 m keeps its size on every plate, so
that chips, bolt rust and dirt sit on the plate's real edges. Round and small parts get `advanced_paint_*`, a picture of the same paint that runs on at all sides. Shapes and colours
stay as the builder drew them. How much wear there is follows the Tech Level (owner, 28 December 2026: "g3 and g4 dont need to be that grimy. G2 needs ... less rust. Only a little bit"):
`used` a little rust (up to 3, and the clean parts of salvaged first grades), `neat` faint dirt (4), `clean` hardly any (5 and later).
Draw liquids and goods in `advanced_kit.GOODS`, or they get rust spots too. A new model needs its name in LEVELS. The pictures are painted when they are missing.
"""
import math, random
from pathlib import Path
import numpy as np
SIDE, RIM = 2.4, .16                                           # metres of one sample; how much of it is edge
ROWS = USED, NEAT, CLEAN, DARK = 0, 1, 2, 3                     # the rows of advanced_plates; dark steel has one of its own, with edges rubbed bright
LIGHT = (.90, .925, .94, .58)                                   # how light the clean paint of each row is
PAINT_LIGHT = {'used': .90, 'neat': .93}
ENAMEL, PLATES = 'Advanced_Enamel', 'Advanced_Plates'
ENAMEL_LIGHT = 231/255
SHEETS = (PLATES, 'Press_Salvage')                              # flat plates cut into nine: turning the middle piece by itself would put it inside out
WEAR = ((.0030, .32, .26, .80), (.0005, .20, .16, .50), (.00005, .10, .08, .35))      # bare spots, dirt, runs, strength of all of it: used, neat, clean
FOLDER = Path(__file__).resolve().parents[2]/'assets/materials/advanced'
LEVELS = {**dict.fromkeys('assembly_g1 coker_g1 contactor_rain_g1 drawing_g1 electrolyser_g1 gas_reactor_g1 granulator_salvage liquid_reactor_g1 machine_tool_g2 settling_tank_g1 press_plant_g2 assembly_g2 mixer_tipping_pot contactor_rain_g2 compressor_g2 rolling_g2 rolling_g2_goods liquid_reactor_g2 machine_tool_g3'.split(), 'used'),
          **dict.fromkeys('press_plant_g3 assembly_g3 coker_g2 compressor_g3 condenser_g2 contactor_rain_g3 drawing_g2 electrolyser_g2 gas_reactor_g2 granulator_g1 liquid_reactor_g3 machine_tool_g4 furnace_arc_g3 reformer_g2 rolling_g3 rolling_g3_goods settling_tank_g2 process_tower_g2'.split(), 'neat'),
          **dict.fromkeys('press_plant_g4 assembly_g4 coker_g3 compressor_g4 condenser_g3 contactor_rain_g4 drawing_g3 electrolyser_g3 gas_reactor_g3 granulator_g2 liquid_reactor_g4 machine_tool_g5 furnace_arc_g4 reformer_g3 process_tower_g3 process_tower_g4 mixer_tower'.split(), 'clean')}
level = None                                                    # of the model that is being built


def linear(x): return ((x+.055)/1.055)**2.4
def paint_name(): return 'Advanced_PaintUsed' if level == 'used' else 'Advanced_PaintNeat'


# ------------------------------------------------------------------ the pictures, painted once
def paint_all():
    F = lambda n: FOLDER/f'advanced_{n}.png'
    if all(F(n).exists() for n in ('plates_color', 'plates_normal', 'plates_roughness', 'paintused_color', 'paintused_roughness', 'paintneat_color', 'paintneat_roughness')): return
    import granulator_salvage_builder as salt, press_finish as skin; skin.salt = salt; n = 384; tiles = []
    for j, (chips, dirt, runs, k) in enumerate(WEAR):
        row = []
        for i in range(4): w = skin.plate(n, 7000+100*j+17*i, chips*(.6+.27*i), dirt, runs, (9, 5, 2)[j]); row.append((skin.lay(w, np.full(3, LIGHT[j]), k), skin.height(w), np.clip((.50, .47, .45)[j]+.26*w['bare']+.18*w['soil'], 0, 1)))
        tiles.append(row)
    row = []
    for i in range(4):
        w = skin.plate(n, 7600+19*i, .008, .42, .30, 14); rub = np.clip((w['rim']+.55*w['fine']-.84)*3.2, 0, 1); a = np.full(3, LIGHT[3])*w['light'][..., None]; a = salt.mix(a, a*salt.rgb('8a7a6c'), .45*w['soil']); a = salt.mix(a, .93*salt.rgb('f4f1ea'), .38*rub+.25*w['line']); a = salt.mix(a, salt.rgb('9a6a48'), .25*w['ran']+.30*np.maximum(w['bare'], .4*w['halo'])); row.append((a, skin.height(w), np.clip(.56-.15*rub+.2*w['soil'], 0, 1)))
    skin.sheet(lambda n_: F('plates_'+{'color': 'color', 'normal': 'normal', 'rough': 'roughness'}[n_.rsplit('_', 1)[1]]), '', [*tiles, row])
    for name, seed, chips, dirt, light, k in (('used', 8100, .0017, .36, .90, .80), ('neat', 8300, .0002, .17, .93, .45)): skin.paint_worn(lambda n_: F(f'paint{name}_'+('color' if n_.endswith('color') else 'roughness')), '', seed, chips, dirt, light, k, .45)


def begin(stem):
    """Notes how worn the model `stem` is and makes the materials for it."""
    global level
    level = LEVELS.get(stem)
    if level is None: return
    import bpy; paint_all(); made = {PLATES: 'plates', paint_name(): paint_name()[9:].lower()}
    for name, stem_ in made.items():
        if bpy.data.materials.get(name): continue
        m = bpy.data.materials[ENAMEL].copy(); m.name = name
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']:
            kind = next(k for k in ('color', 'normal', 'roughness') if k in n.image.name); file = FOLDER/f'advanced_{stem_}_{kind}.png'
            if not file.exists(): continue                      # round parts keep the enamel's own fine grain
            space = n.image.colorspace_settings.name; n.image = bpy.data.images.load(str(file), check_existing=True); n.image.name = file.stem; n.image.colorspace_settings.name = space


# ------------------------------------------------------------------ one sample on one plate
def slices(L):
    """Where a wall of `L` metres is cut and where that lies in a sample: its two edges keep their size."""
    r = min(RIM, .28*L); s = r/SIDE; return [0, r/L, 1-r/L, 1], [0, s, 1-s, 1]
def across(L):
    """The same for the width, where a wall over 4.5 m shows the middle more than once, every other time as in a mirror."""
    if L < 4.5: return slices(L)
    r = RIM; n = max(2, round((L-2*r)/3.2)); s = r/SIDE; S = [0]+[(r+(L-2*r)*i/n)/L for i in range(n+1)]+[1]; U = [0]+[s if i % 2 == 0 else 1-s for i in range(n+1)]; return S, U+[0 if n % 2 == 0 else 1]
def mapped(la, lb, row, seed, whole=False):
    """Shares of width and height, and the picture's coordinates for them, for one sample of the row `row`."""
    e = random.Random(seed*31+7); col, flip, q = e.randrange(4), e.random() < .5, lambda u: .004+.992*u; (S, U), (T_, W) = (([0, 1], [0, 1]), ([0, 1], [0, 1])) if whole else (across(la), slices(lb)); n = len(ROWS)
    return S, T_, [(col+q(1-u if flip else u))/4 for u in U], [1-(row+1-q(w))/n for w in W]
def row_of(c): return DARK if sum(c)/3 < .085 else {'used': USED, 'neat': NEAT, 'clean': CLEAN}[level]


# ------------------------------------------------------------------ what the builder has drawn in enamel
def corners(region):
    """The four corners of a flat plate drawn as one face or as a grid, in order, or None if it is of another shape."""
    if len(region) == 1: return [l.vert for l in region[0].loops]
    inside = set(region); use = {}
    for f in region:
        for v in f.verts: use[v] = use.get(v, 0)+1
    ends = {v for v, k in use.items() if k == 1}
    if len(ends) != 4: return None
    start = next(iter(ends)); f = next(f for f in start.link_faces if f in inside); l = next(l for l in f.loops if l.vert == start); out = [start]
    for _ in range(4*len(region)):                              # along the rim, against the clock
        while True:
            other = next((k for k in l.edge.link_loops if k.face is not l.face and k.face in inside), None)
            if other is None: break
            l = other.link_loop_next
        l = l.link_loop_next; v = l.vert
        if v is start: break
        if v in ends: out.append(v)
    return out if len(out) == 4 else None
def outward(b):
    """Turns the faces of closed bodies outward. Has to happen before a plate leaves its body: alone it no longer shows which side is the outer one."""
    import bmesh; bmesh.ops.recalc_face_normals(b, faces=[f for f in b.faces if not f.smooth and len(f.edges) == 4 and all(len(e.link_faces) == 2 for e in f.edges)])
def dress(B, lod):
    """Takes the enamel out of `B` and puts plates and worn paint in its place."""
    if level is None or ENAMEL not in B: return
    import bmesh; b = B.pop(ENAMEL); uv, tint = b.loops.layers.uv.active, b.loops.layers.float_color['Weathering']; B[paint_name()] = b
    P = B.setdefault(PLATES, bmesh.new()); puv, ptint = (P.loops.layers.uv.active or P.loops.layers.uv.new('Surface')), (P.loops.layers.float_color.get('Weathering') or P.loops.layers.float_color.new('Weathering'))
    outward(b); b.faces.ensure_lookup_table(); b.normal_update(); seen, gone, k = set(), [], linear(ENAMEL_LIGHT)
    for f in b.faces:
        if f in seen: continue
        seen.add(f)
        if f.smooth or len(f.verts) != 4 or f.normal.length < .5: continue
        n, d = f.normal.copy(), f.normal.dot(f.verts[0].co); region, todo = [f], [f]
        while todo:
            for e in todo.pop().edges:
                for o in e.link_faces:
                    if o not in seen and not o.smooth and len(o.verts) == 4 and o.normal.dot(n) > .9998 and abs(o.calc_center_median().dot(n)-d) < .004: seen.add(o); region.append(o); todo.append(o)
        q = corners(region)
        if q is None: continue
        p = [v.co.copy() for v in q]; la, lb = max((p[1]-p[0]).length, (p[2]-p[3]).length), max((p[3]-p[0]).length, (p[2]-p[1]).length)
        if min(la, lb) < .34 or max(la, lb) < .60 or min((p[1]-p[0]).length, (p[2]-p[3]).length, (p[3]-p[0]).length, (p[2]-p[1]).length) < .05: continue
        whole = (p[2]-p[0]).cross(p[3]-p[1]).length/2
        if abs(sum(o.calc_area() for o in region)-whole) > .02*whole: continue
        # The foot of the plate is its lowest edge; on a floor it is the longer one.
        s = min(range(4), key=lambda i: p[i].z+p[(i+1) % 4].z) if abs(n.z) < .85 else (0 if la >= lb else 1); p = p[s:]+p[:s]; la, lb = (la, lb) if s % 2 == 0 else (lb, la)
        # Its colour, lighter or darker towards the foot as it was drawn; where it has stripes it stays a grid.
        L = [(l.vert.co, l[tint]) for o in region for l in o.loops]; share = lambda c: ((c-p[0]).dot(p[3]-p[0]))/max(1e-9, (p[3]-p[0]).length_squared); low = [c for at, c in L if share(at) < .5] or [c for _, c in L]; high = [c for at, c in L if share(at) >= .5] or low; middle = lambda C: [float(np.median([c[i] for c in C])) for i in range(3)]; lo, hi = middle(low), middle(high); mean = [(x+y)/2 for x, y in zip(lo, hi)]
        if len(region) > 1 and np.quantile([max(abs(c[i]-mean[i]) for i in range(3)) for _, c in L], .80) > .30*max(.05, max(mean)): continue
        row = row_of([x*k for x in mean]); t = k/linear(LIGHT[row]); seed = int(abs(p[0].x*131+p[0].y*571+p[0].z*937)*10)
        S, T_, U, W = mapped(la, lb, row, seed, lod == 'far' or n.z < -.5 or min(la, lb) < .42 or max(la, lb) < (2.45 if lod == 'near' else 3.6))      # a plate no larger than a sample stays in one piece, and so do narrow and downward ones
        vs = [[P.verts.new(p[0].lerp(p[1], x).lerp(p[3].lerp(p[2], x), y)) for x in S] for y in T_]
        for j in range(len(T_)-1):
            for i in range(len(S)-1):
                o = P.faces.new((vs[j][i], vs[j][i+1], vs[j+1][i+1], vs[j+1][i])); o.normal_update()
                for l, (x, y) in zip(o.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): l[puv].uv = (U[x], W[y]); l[ptint] = (*[min(1., (u+(v-u)*T_[y])*t) for u, v in zip(lo, hi)], 1)
        gone += region
    bmesh.ops.delete(b, geom=gone, context='FACES'); t = k/linear(PAINT_LIGHT['used' if level == 'used' else 'neat'])
    for f in b.faces:
        for l in f.loops: l[uv].uv = l[uv].uv*.625; c = l[tint]; l[tint] = (*[min(1., x*t) for x in c[:3]], 1)
    for name in (PLATES, paint_name()):
        if not B[name].faces: del B[name]
