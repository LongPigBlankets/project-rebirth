"""The Rolling Mill, grades 1 to 3, on one 20 x 24 m plot: single hot ingots ride a snaking roller table through five stands in a row and leave as beams, sheet or bars.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build rolling_mill rolling_mill_g2 rolling_mill_g3 --out assets/buildings/rolling_plant

After the mockups docs/plans/rolling-g1/g2/g3-mockup.jpg; places come from docs/plans/rolling_draft.py, the rules from docs/plans/gauntlet/rolling_mill/brief.md. The lanes stand 3.2 m apart instead of 3.3, so that the
last one meets the opening at x 17. Tech Levels 1, 3 and 4. The other two builders only name their grade; nothing of this is in the game yet.

How it works. The table begins at the north edge (0.8 m high), turns west along the back, goes down lane 1 and up lane 2, and so on; the last lane falls gently to 0.8 m at the south edge. Every stand makes the piece
longer and thinner. The finished length runs through the shear, is pushed sideways onto the rack and moves west there place by place while it cools.
G1: three rolls one above the other, so that pieces go south between the lower two and north between the upper two; its table climbs and falls in the turns. All stands hang on one shaft that a flywheel drives, and that
gets its force by a belt from the west edge. G2: two rolls and a motor for each stand, a tunnel furnace for cold metal, a zinc bath. G3: four rolls under each hood, a finishing stand in the last lane, a filter house.

The goods follow the recipe. What shows WHAT is rolled belongs to one of three groups, frames, sheet and rebar, each with five parts: Rack, Last, RunA, RunB and Yard. The grade's own group is in the model, the other two are in
rolling_gN_goods.glb. Their metal is a tint: `Rolling_Goods` is a picture that runs from cold on its left to hot on its right, `Rolling_Stock` the same metal without any light.
Moving parts, all named Rolling...: Piece<section>_<number> (their meshes are shared, one for each section), the goods, Pusher, Carrier (two walking beams that lift the goods and carry them
west), Shaft... (spindles), Blade with G1's ShearWheel, and by grade Wheel (flywheel and big gear), Pulley, Fan1..., Finish. scripts/rolling_plant_model.gd moves them and repeats the way of the table and the times below: change both.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import argparse, bisect, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, granulator_plant_builder as gran, granulator_salvage_builder as salt, drawing_plant_builder as dr, contactor_rain_builder as rain
from drawing_plant_builder import clad, case, girdle, clad_box, lod, soft_, back, louvre, door, signplate, lug, pane, bright_up, cover_at, GUN, GUN2, SLATE, OLDP, CLEAR, GLARE
KIT, SK = sys.modules['plant_kit'], sys.modules['salvage_kit']; drumkit = liquid.tunnel.drum
FOLDER = g.ROOT/'assets/buildings/rolling_plant'; WIDE_, DEEP_ = 20., 24.
PLATE, BRICKM, YARD, HOT, GOODS, STOCK, ZINCB, FLOOD = ('Rolling_'+k for k in ('Plate', 'Brick', 'Yard', 'Hot', 'Goods', 'Stock', 'Zinc', 'Water'))
TEAL = dr.TEAL
LX = (4.2, 7.4, 10.6, 13.8, 17.0); YS = 13.5                  # five lanes and the row of stands
YA, YB, YR, RC = 7.9, 19.0, 22.2, 1.2                         # front turns, rear turns, the run along the back, the radius of the corners
EDGE, FLAT = .80, 12.4                                        # height at both edges; south of FLAT the last lane falls
LEVEL = {1: (1.05, 1.95), 2: (1.2, 1.2), 3: (1.4, 1.4)}       # height of the table going south and going north
TOP = {1: 9.3, 2: 9.4, 3: 11.2}
SIZE = ((.95, .46, .36), (1.10, .56, .25), (1.25, .64, .18), (1.40, .70, .13), (1.50, .76, .10))      # length, width, height of the piece before the first stand and after each of the next four
MANY = (7, 7, 6, 6, 5)                                        # pieces on the way at one time from the edge to stand 1, from stand 1 to 2 and so on
PERIOD, REST = 4., .6                                         # seconds between two pieces; so far into the cycle everything is drawn
LAST, SPEED = 4.9, 1.4                                        # the finished length, and how fast it leaves the last stand
FRONT = .95                                                   # where it stops, its front end
W2 = .70                                                      # half the width of the table
RACK = {'frames': (10, 15.80, .70), 'rebar': (10, 15.80, .70), 'sheet': (7, 15.68, .98)}      # how many places, the first one's x, their distance
DOWN, POCKET = .45, 8.35                                      # the pocket at the rack's cold end lies so much lower, and here is its middle
METAL_ = dict(iron='474039', steel='6d7479', copper='6c4532', lead='53585f', aluminium='8f9598')
OWN = {1: 'frames', 2: 'frames', 3: 'sheet'}


# ------------------------------------------------------------------ the way of the table
def route():
    """Its middle line, every few centimetres. The script draws the same line."""
    S_ = []; lo, hi = LEVEL[G]; q = [t*lo+(1-t)*EDGE for t in (0, .6/6.77, 2.485/6.77, 4.885/6.77, 1)]
    def line(a, b, z0, z1): S_.append([(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, z0+(z1-z0)*t) for t in (i/24 for i in range(25))])
    def arc(c, a0, a1, z0, z1): S_.append([(c[0]+RC*math.cos(math.radians(a0+(a1-a0)*i/10)), c[1]+RC*math.sin(math.radians(a0+(a1-a0)*i/10)), z0+(z1-z0)*i/10) for i in range(11)])
    def turn(a, b, z0, z1, y, s):
        P_ = [(a+RC-RC*math.cos(w), y+s*RC-s*RC*math.sin(w)) for w in (math.pi/2*i/10 for i in range(11))]+[(b-RC+RC*math.sin(w), y+s*RC-s*RC*math.cos(w)) for w in (math.pi/2*i/10 for i in range(11))]; k = len(P_)-1; S_.append([(*p, z0+(z1-z0)*i/k) for i, p in enumerate(P_)])
    line((9., 24.), (9., YR+RC), q[0], q[1]); arc((9.-RC, YR+RC), 0, -90, q[1], q[2]); line((9.-RC, YR), (LX[0]+RC, YR), q[2], q[3]); arc((LX[0]+RC, YR-RC), 90, 180, q[3], q[4]); y = YR-RC
    for i, x in enumerate(LX):
        z = hi if i % 2 else lo; e = FLAT if i == 4 else YA+RC if i % 2 == 0 else YB-RC; line((x, y), (x, e), z, z); y = e
        if i < 4: turn(x, LX[i+1], z, lo if i % 2 else hi, YB if i % 2 else YA, -1 if i % 2 else 1)
    line((LX[4], FLAT), (LX[4], 0.), lo, EDGE); P_ = [V(p) for s in S_ for p in s]; P_ = [P_[0]]+[b for a, b in zip(P_, P_[1:]) if (a-b).length > 1e-4]; D_ = [0.]
    for a, b in zip(P_, P_[1:]): D_.append(D_[-1]+(b-a).length)
    gates = [D_[k-1]+(D_[k]-D_[k-1])*(YS-P_[k-1].y)/(P_[k].y-P_[k-1].y) for k in range(1, len(P_)) if P_[k].x > 3 and abs(P_[k].y-P_[k-1].y) > 1e-6 and (P_[k-1].y-YS)*(P_[k].y-YS) <= 0 and P_[k-1].y != YS]
    globals().update(WAY=P_, DIST=D_, GATE=gates)
def at(s):
    """The table's middle at the distance `s` from the north edge."""
    i = max(1, min(len(DIST)-1, bisect.bisect_left(DIST, s))); a, b = WAY[i-1], WAY[i]; return a+(b-a)*((s-DIST[i-1])/(DIST[i]-DIST[i-1]))
def heading(s, k=.25): return (at(min(DIST[-1], s+k))-at(max(0., s-k))).normalized()
def ends(s, L): h = max(.05, L/2); return at(max(0., s-h)), at(min(DIST[-1], s+h))
def lie_of(s, L): a, b = ends(s, L); return (b-a).normalized()
def rest_at(s, L):
    """The middle of a straight piece that lies on a table which climbs: as high as the rollers under its ends and its middle allow."""
    p, (a, b) = at(s), ends(s, L); return V((p.x, p.y, max(p.z, (a.z+b.z)/2)))
def fall(y):
    """Height of the last lane, and with it of the rack."""
    lo = LEVEL[G][0]; return lo if y >= FLAT else EDGE+(lo-EDGE)*y/FLAT
def pieces(t):
    """Every hot piece `t` seconds into the cycle: name, section, its middle on the way, the share of its length that shows."""
    S_ = [.04]+GATE; out = []; speed = [(S_[n+1]-S_[n])/(MANY[n]*PERIOD) for n in range(5)]; takes = [SIZE[n][0]/speed[n] for n in range(5)]+[LAST/SPEED]
    for n in range(5):
        L = SIZE[n][0]
        for j in range(MANY[n]+1):
            if j < MANY[n]: f = speed[n]*(t+j*PERIOD); see_ = min(L, f); s = S_[n]+f-see_/2
            else: see_ = L*max(0., 1-t/takes[n+1]); s = S_[n+1]-see_/2
            out.append((f'RollingPiece{n}_{j}', n, s, max(.001, see_/L)))
    return out
def leaving(t):
    """The finished length `t` seconds after its front end left the last roll: its x, the y of its front end and the share that shows. It is on the rack after 7 s."""
    T1, T2 = LAST/SPEED, 6.; ease = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
    if t <= T1: return LX[4], YS-SPEED*t, max(.001, t/T1)
    y0 = YS-LAST; u = min(1., (t-T1)/(T2-T1)); h = T2-T1; y = y0*(2*u**3-3*u*u+1)-SPEED*h*(u**3-2*u*u+u)+FRONT*(3*u*u-2*u**3); return LX[4], y, 1.


# ------------------------------------------------------------------ pictures; they lie beside the models and are painted once
def paint_plate(F):
    """Old iron plate, 3 m a side: brown-grey, bloomed with rust in patches, dark where oil and soot lie, streaks that have run down. Lighter than it looks on the model, for the tint darkens it."""
    import numpy as np
    n = 1024; C = salt.cloud; fine, wide = C(n, n, 90, 90, 401, 2), C(n, n, 3, 3, 402, 4); a = salt.ramp(.7*wide+.3*C(n, n, 22, 22, 403, 3), [(.28, '6e625a'), (.45, '85776c'), (.62, '978678'), (.8, 'a59384')]); rust = np.clip((C(n, n, 6, 6, 404, 5)-.50)*5.5, 0, 1); a = salt.mix(a, salt.ramp(fine, [(.2, '7c4c30'), (.5, '9a623f'), (.8, 'b57a52')]), .80*rust)
    run = C(n, n, 2, 70, 405, 2); a = salt.mix(a, a*salt.rgb('a8764f'), .50*np.clip((run-.56)*6, 0, 1)*np.clip(C(n, n, 3, 5, 406, 2)*2-.6, 0, 1)); soot = np.clip((C(n, n, 4, 4, 407, 4)-.50)*4.5, 0, 1); a = salt.mix(a, a*salt.rgb('6a5f58'), .70*soot); pit = np.clip((C(n, n, 60, 60, 408, 2)-.68)*9, 0, 1); a = salt.mix(a, salt.rgb('3c2b22'), .6*pit); worn = np.clip((C(n, n, 50, 34, 409, 2)-.66)*6, 0, 1); a = salt.mix(a, salt.rgb('c4b8ab'), .28*worn*(1-rust))
    KIT.write_png(F('plate_color'), a*(.90+.22*fine[..., None])); salt.bumps(F('plate_normal'), .30*fine+.45*rust*fine-.5*pit+.35*C(n, n, 10, 10, 410, 3), 1.8)
def paint_brick(F):
    """The salvage kit's brick wall, darker and sooty: deep red-brown bricks, some nearly black, dull joints."""
    import numpy as np
    n = 1024; a = salt.picture_of(g.ROOT/'assets/materials/salvage/salvage_brick_color.png', n); v = a.mean(-1); chroma = a-v[..., None]; v = np.clip(v/v.mean(), .3, 1.8)**1.05; out = v[..., None]*salt.rgb('5a3d36')+.32*chroma; C = salt.cloud; soot = np.clip((C(n, n, 4, 4, 421, 4)-.47)*3.4, 0, 1); out = salt.mix(out, out*salt.rgb('756a64'), .85*soot); pale = np.clip((C(n, n, 9, 9, 422, 4)-.62)*5, 0, 1); KIT.write_png(F('brick_color'), salt.mix(out, salt.rgb('a89a8c')*(.55+.5*v[..., None]), .22*pale))
def paint_yard(F):
    """The whole slab of grade 1, 20 x 24 m: old concrete in bays, cracks, oil and scale under the stands, wet patches along the drain, tracks of carts."""
    import numpy as np
    n = 1536; y, x = np.mgrid[0:n, 0:n]; x, y = (x+.5)/n*20, 24-(y+.5)/n*24; e = np.random.default_rng(31); N = lambda ky, kx, s, k=3: salt.cloud(n, n, ky, kx, s, k); near_ = lambda px, py, r, q=1.: np.exp(-((x-px)**2+((y-py)*q)**2)/r**2)
    bay = e.uniform(.80, 1.06, (9, 8))[np.clip((y/3).astype(int), 0, 8), np.clip((x/3.334).astype(int), 0, 7)]; fine = N(150, 130, 32, 1); a = salt.ramp(.55*N(10, 8, 33, 4)+.45*fine, [(.25, '77716a'), (.5, '938c83'), (.75, 'a9a298')])*bay[..., None]; pits = np.clip((N(90, 76, 34, 2)-.63)*8, 0, 1); a = salt.mix(a, salt.rgb('655f57'), .55*pits)
    wob = (N(30, 26, 35, 2)-.5)*.03; dj = np.minimum(np.abs(((x+1.667) % 3.334)-1.667), np.abs(((y+1.5) % 3)-1.5))+wob; a = salt.mix(a, salt.rgb('3a3631'), .85*np.clip(1.3-dj/.026, 0, 1)); crack = np.clip(1-np.abs(N(9, 8, 36, 3)-.5)*230, 0, 1)*np.clip((N(5, 4, 37, 1)-.50)*7, 0, 1); a = salt.mix(a, salt.rgb('413c36'), .8*crack)
    under = np.clip((1-np.clip(np.abs(y-YS)-1.6, 0, 9)/1.8), 0, 1)*np.clip((x-1.)/1.5, 0, 1); table = sum(near_(px, py, 1.9) for px, py in ((5.8, 8.2), (4.4, 10.5), (7.2, 10.5), (12.2, 8.2), (10.8, 10.5), (13.6, 10.5), (17, 10.5), (9., 18.6), (7.6, 16.5), (10.4, 16.5), (15.4, 18.6), (14., 16.5), (16.8, 16.5), (4.4, 17.5)))
    oil = np.clip(1.05*under+.75*np.clip(table, 0, 1)+sum(k*near_(*p) for p, k in (((1., 13.5, 3.4), .9), ((1., 21., 1.6), .9), ((15., 22.2, 3.), .5), ((17., 5., 2.4), .55), ((12., 3.2, 3.6), .45), ((19., 8., 1.6), .7), ((6.5, 22.2, 3.4), .55), ((3.8, 3., 3.), .30), ((18.9, 17., 1.4), .7))), 0, 1.25); k = .62*N(24, 20, 38, 4)+.38*N(120, 100, 39, 2)
    grime = np.clip((k-(.70-.24*oil))*8, 0, 1); a = salt.mix(a, a*salt.rgb('5b5047'), .88*grime); a = salt.mix(a, a*salt.rgb('b08a68'), .55*np.clip((N(14, 12, 40, 4)-.53)*5, 0, 1)); scale = np.clip((N(150, 130, 41, 1)-(.80-.14*np.clip(under+table, 0, 1)))*14, 0, 1); a = salt.mix(a, salt.rgb('2d2824'), .85*scale); wet = np.clip((k-(.70-.26*np.clip(near_(11., 12.0, 1.2, 1.)*0+np.exp(-((y-11.95)/.7)**2)*(x > 3)+near_(5.8, 10.8, 1.3)+near_(19., 17., 1.1), 0, 1)))*14, 0, 1); a = salt.mix(a, a*salt.rgb('5a5650'), .8*wet); KIT.write_png(F('yard_color'), a)
HOTS = (('80481c', 'ff901e'), ('7e401a', 'fb7e1c'), ('78361a', 'f66c1b'), ('702e18', 'f05c1a'), ('682818', 'e64e19'), ('8a4a20', 'ff7a20'))      # colour and light of the six sections: yellow-orange to dull red; the last one is for coals
def paint_hot(F):
    """Six columns, one for each section. Lower half: the bright side of a piece. Upper half: its top under a skin of scale, darker, with flecks where it has come off."""
    import numpy as np
    h, w = 256, 768; col, light = np.zeros((h, w, 3)), np.zeros((h, w, 3)); k = w//6
    for i, (c, l) in enumerate(HOTS):
        q = salt.cloud(h, k, 6, 3, 60+i, 4); f = salt.cloud(h, k, 34, 17, 70+i, 2); c, l = salt.rgb(c), salt.rgb(l); flat = np.ones((h, k, 1))
        side = (.90+.16*q)[..., None]; top_ = (.74+.24*q)[..., None]; fleck = np.clip((.6*f+.4*q-.60)*12, 0, 1); lit = salt.mix(l*top_*flat, l*.42*flat, .50*fleck); skin = salt.mix(c*(top_+.12)*flat, salt.rgb('4a342b')*flat, .55*fleck); half = np.arange(h)[:, None, None] < h//2
        col[:, i*k:(i+1)*k] = np.where(half, skin, c*side); light[:, i*k:(i+1)*k] = np.where(half, lit, l*side)
    KIT.write_png(F('hot_color'), col); KIT.write_png(F('hot_light'), light)
def paint_goods(F):
    """From left to right: cold metal, a brown bloom, dull red, orange. Nearly white where it is cold, so that a tint makes it iron, steel, copper, lead or aluminium."""
    import numpy as np
    h, w = 64, 512; x = np.broadcast_to((np.arange(w)+.5)/w, (h, w)); q = salt.cloud(h, w, 8, 6, 81, 3)-.5; t = np.clip(x+q*.05, 0, 1); skin = salt.ramp(t, [(0, 'e8e8e8'), (.24, 'dedcda'), (.34, 'b8a8a0'), (.46, '7a5a54'), (.60, '6a3c34'), (.78, '6e3a2a'), (1, '7c4426')])*(1+q[..., None]*.25); light = salt.ramp(t, [(0, '000000'), (.33, '000000'), (.42, '140503'), (.52, '380f07'), (.62, '702109'), (.72, 'a5370d'), (.86, 'cc4a10'), (1, 'e45614')])
    KIT.write_png(F('goods_color'), np.clip(skin, 0, 1)); KIT.write_png(F('goods_light'), light)
def paint_zinc(F):
    """The skin of molten zinc: smooth silver in large soft crystal patches, each with a brightness of its own."""
    import numpy as np
    h, w = 256, 1024; e = np.random.default_rng(9); y, x = np.mgrid[0:h, 0:w]/h; P_ = e.random((130, 2))*(1, 4); v = e.uniform(.80, 1.0, 130); d = np.stack([(np.minimum(np.abs(x-b), 4-np.abs(x-b)))**2+(np.minimum(np.abs(y-a), 1-np.abs(y-a)))**2 for a, b in P_]); i = np.argsort(d, 0)[:2]; d0, d1 = np.sqrt(np.take_along_axis(d, i[:1], 0)[0]), np.sqrt(np.take_along_axis(d, i[1:2], 0)[0]); edge = np.clip((d1-d0)/.05, 0, 1); tone = v[i[0]]*edge+(v[i[0]]+v[i[1]])/2*(1-edge)
    KIT.write_png(F('zinc_color'), np.clip(salt.rgb('9aa1a6')*(tone*(.93+.12*salt.cloud(h, w, 3, 12, 91, 2)))[..., None], 0, 1))
PAINTERS = {'plate': (paint_plate, 'color normal'), 'brick': (paint_brick, 'color'), 'yard': (paint_yard, 'color'), 'hot': (paint_hot, 'color light'), 'goods': (paint_goods, 'color light'), 'zinc': (paint_zinc, 'color')}
def finishes_():
    """Every picture hangs on a material of its own name. Chipped paint, timber and tin come from the plants that have them already."""
    FOLDER.mkdir(parents=True, exist_ok=True); F = lambda n: FOLDER/f'rolling_{n}.png'
    for k, (f, kinds) in PAINTERS.items(): all(F(f'{k}_{q}').exists() for q in kinds.split()) or f(F)
    dr.finishes_()
    def make(name, colour=(1, 1, 1), metal=0., rough=.8, light=None, alpha=None): m = drumkit.material(name, colour, light); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha or 1.; m.surface_render_method = 'BLENDED' if alpha else 'DITHERED'; return m.node_tree, b
    def picture(t, name, space='sRGB'): q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, 'rolling_'+name, space); return q.outputs['Color']
    t, b = make(PLATE, (1, 1, 1), .12, .72); t.links.new(picture(t, 'plate_color'), b.inputs['Base Color']); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(picture(t, 'plate_normal', 'Non-Color'), n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
    m = bpy.data.materials[BRICKS].copy(); m.name = BRICKM
    for q in m.node_tree.nodes:
        if q.type == 'TEX_IMAGE' and 'color' in q.image.name: q.image = plant_picture(FOLDER, 'rolling_brick_color')
    t, b = make(YARD, (1, 1, 1), 0., .92); t.links.new(picture(t, 'yard_color'), b.inputs['Base Color'])
    for name, stem, metal, rough, k in ((HOT, 'hot', 0., .75, 1.15), (GOODS, 'goods', .25, .52, 1.10)): t, b = make(name, (1, 1, 1), metal, rough, (1, 1, 1)); t.links.new(picture(t, stem+'_color'), b.inputs['Base Color']); t.links.new(picture(t, stem+'_light'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k
    make(STOCK, (1, 1, 1), .30, .50); t, b = make(ZINCB, (1, 1, 1), .62, .30); t.links.new(picture(t, 'zinc_color'), b.inputs['Base Color']); make(FLOOD, (.62, .70, .72), 0., .08, None, .34)


# ------------------------------------------------------------------ one word for a finish: material, tint, turns of its picture for each metre
class Paint:
    def __init__(s, m, base, uv=.33, clad=None, v=1.): s.m, s.base, s.uv, s.clad, s.v = m, [min(1., c) for c in base], uv, clad, v
    def on(s, k=1.): TINT[:] = [min(1., c*k) for c in s.base]; return s.m
def old(hue, v=1.): return Paint(OLDP, dr.painted_hue(hue, v), 1/2.8)
def iron_(v, r=1., b=1.): return Paint(PLATE, [v*r, v, v*b])
def coat(hue, v=1.): return Paint(COAT, lin(hue, v), .25, hue, v)
DK, DK2, DK3 = iron_(.155, 1.08, .92), iron_(.20, 1.20, .82), iron_(.11, 1.04, 1.)       # dark iron, dark iron gone rusty, black iron
RU, RU2 = iron_(.32, 1.36, .66), iron_(.42, 1.36, .62)                                  # rusty plate, two shades
OLDG, OLDL, TINP, YEL1 = old('5a6552', .70), old('55656f', .72), iron_(.56, .96, .94), old('b58418', .86)
WHITE2, WHITE3 = 'b3aea2', 'b9b6ab'
def wall4(q, f, seed, mid=None, edge=.4, k=1.):
    """One flat plate: foot left, foot right, head right, head left; it looks away from `mid`."""
    if f.clad: return clad(q, mid, f.clad, seed, v=f.v*k, runs=.2) if mid is not None else faces(f.m, q, [(0, 1, 2, 3)], False, [f.base]*4)
    q = [V(p) for p in q]; q = [q[1], q[0], q[3], q[2]] if mid is not None and (q[1]-q[0]).cross(q[3]-q[0]).dot((q[0]+q[2])/2-V(mid)) < 0 else q; e = random.Random(seed); la, lb = max((q[1]-q[0]).length, (q[2]-q[3]).length), max((q[3]-q[0]).length, (q[2]-q[1]).length)
    if min(la, lb) < .008: return
    st = lod(.60, 1.6, 9.); nx, ny = max(1, round(la/st)), max(1, round(lb/st)); u0, w0 = e.random(), e.random(); base = [min(1., c*k*e.uniform(.92, 1.06)) for c in f.base]; P_, K, U = [], [], []
    for j in range(ny+1):
        for i in range(nx+1): s, t = i/nx, j/ny; P_.append(q[0].lerp(q[1], s).lerp(q[3].lerp(q[2], s), t)); rim = i in (0, nx) or j in (0, ny); K.append([c*(1-(0 if far() else edge*e.uniform(.15, .9)*(.55 if rim else .18))) for c in base]); U.append((s*la*f.uv+u0, t*lb*f.uv+w0))
    faces(f.m, P_, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], False, K, U)
def bx(x0, x1, y0, y1, z0, z1, f, seed=1, skip='B', edge=.4, k=1.):
    """A box; `skip` leaves out sides: S E N W T B. Small ones are drawn plainly."""
    if max(x1-x0, y1-y0, z1-z0) < .5 or (f.clad and min(sorted((x1-x0, y1-y0, z1-z0))[1:]) < .3): m = f.on(k); return block(x0, x1, y0, y1, z0, z1, m)
    c = V(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); P = lambda x, y, z: V((x, y, z))
    for i, (s, q) in enumerate((('S', (P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1))), ('E', (P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1))), ('N', (P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1))), ('W', (P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1))), ('T', (P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1))), ('B', (P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0))))): s in skip or wall4(q, f, seed*7+i, c, edge, k)
def body(x0, x1, y0, y1, cut, levels, f, seed=1, skip=(), top=True, edge=.45, k=1.):
    """A body with its corners taken off; `levels` are (height, how far it is drawn in)."""
    rows = [gran.outline(x0, x1, y0, y1, cut, z, i) for z, i in levels]; mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2))
    for n, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(8): (n, i) in skip or wall4((lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]), f, seed*11+n*8+i, mid, edge, k)
    if top: r = rows[-1]; faces(f.m, r, [tuple(range(8))], False, [[min(1., c*k*1.05) for c in f.base]]*8, [(p.x*f.uv, p.y*f.uv) for p in r])
    return rows
def spun(prof, f, n=40, seed=1, k=1., lit=True):
    """A turned shell round the local z axis; `prof` is a list of (z, r). It catches the light like the metal it is made of."""
    e = random.Random(seed); n = max(6, round(n*lod(1., .55, .36))); u0 = e.random()
    for j, ((z0, r0), (z1, r1)) in enumerate(zip(prof, prof[1:])):
        L = math.hypot(z1-z0, r1-r0); big = max(r0, r1); lift = e.random(); wall_ = abs(z1-z0) > .4*L; P_, K, U = [], [], []
        for t, z, r in ((0, z0, r0), (1, z1, r1)):
            for i in range(n+1): a = math.tau*i/n; s = (.80+.22*min(1.5, back(polar(1, a)))) if wall_ and lit else 1.; P_.append(polar(r, a, z)); K.append([min(1., c*k*s*(1 if far() else e.uniform(.84, 1.06))) for c in f.base]); U.append((a*big*f.uv+u0, (lift+t*L)*f.uv))
        faces(f.m, P_, [(i, i+1, n+2+i, n+1+i) for i in range(n)], wall_, K, U)
def spun_at(p, d, prof, f, n=40, seed=1, k=1., lit=True):
    with spot(p, d): spun(prof, f, n, seed, k, lit)
def steel_at(p, d, prof, v=1., n=32, hue=None):
    with spot(p, d): bright(prof, hue, v, n)
def rivets(P_, s=.045, f=None, k=1.2):
    """Heads at places (point, outwards, sideways); near only."""
    if near(): f = f or DK2; m = f.on(k); gran.heads([(V(p), V(o), V(u)) for p, o, u in P_], s, m)
def row(a, b, n, out, s=.045, f=None, k=1.2): a, b = V(a), V(b); u = (b-a).normalized(); rivets([(a.lerp(b, (i+.5)/n), out, u) for i in range(n)], s, f, k)
def rail_(a, b, w, h=None, f=DK, k=1.): bar(f.on(k), a, b, w, h) if near() else rod(f.on(k), a, b, w, h)
def ibar(a, b, h, w, f, k=1., t=.03):
    a, b = V(a), V(b)
    if far(): return rod(f.on(k), a, b, w, h)
    x, y, z = g.frame(a, b); z = z if z.z >= 0 else -z; [bar(f.on(k), a+z*s*(h/2-t/2), b+z*s*(h/2-t/2), w, t) for s in (-1, 1)]; rod(f.on(k*.85), a, b, t, h-2*t)
def line_pipe(pts, r, f, n=10, bend=None, v=1.):
    """A pipe in any finish; bright steel for 'steel'."""
    if f == 'steel': gran.steel_tube([V(p) for p in pts], r, bend or r*2.2, v); return
    m = f.on(v); salt.lined(m, pts, r, n, bend) if r > .05 or not far() else None
def ring_of(p, d, r, w, out, f, n=28, k=1.): spun_at(p, d, [(-w/2, r-.01), (-w/2, r+out), (w/2, r+out), (w/2, r-.01)], f, n, 3, k)
def brick(x0, x1, y0, y1, z0, z1, seed=1, skip='', v=1.):
    """A block of the dark brick; courses run on round its corners."""
    was, salt.MASONRY = salt.MASONRY, BRICKM; salt.bricks(x0, x1, y0, y1, z0, z1, seed, skip, (), 1.0*v); salt.MASONRY = was
def glow(q, column=5, v=1., up=False):
    """A flat face that glows, one of the six colours of the pieces."""
    u, w = (column+.08)/6, (column+.92)/6; a, b = (.53, .97) if up else (.03, .47); faces(HOT, q, [(0, 1, 2, 3)], False, [[v]*3]*4, [(u, a), (w, a), (w, b), (u, b)])


# ------------------------------------------------------------------ hot pieces and finished goods; each lies along its local z axis, y is up, x its left
def piece(n):
    """A hot piece of section `n`: bright sides, a darker skin of scale on top, edges taken off."""
    L, w, h = SIZE[n]
    def draw():
        c = min(.045, h*.28) if near() else 0; a, b = w/2, h; S_ = [(-a, 0), (a, 0), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c)] if c else [(-a, 0), (a, 0), (a, b), (-a, b)]; k = len(S_); u0, u1 = (n+.05)/6, (n+.95)/6; m = near() and L > 1.2; Z = (-L/2, L/2)
        for i in range(k):
            p, q = S_[i], S_[(i+1) % k]; up = p[1] > b-.001 and q[1] > b-.001; v = (.52, .98) if up else (.04, .34) if i else (.04, .2); t = 1. if i else .7; faces(HOT, [(p[0], p[1], Z[0]), (q[0], q[1], Z[0]), (q[0], q[1], Z[1]), (p[0], p[1], Z[1])], [(0, 1, 2, 3)[::-1]], False, [[t]*3]*4, [(u0, v[0]), (u0, v[1]), (u1, v[1]), (u1, v[0])])
        for s, z in ((-1, Z[0]), (1, Z[1])): faces(HOT, [(*p, z) for p in S_], [tuple(range(k))[::-s or 1] if s < 0 else tuple(range(k))], False, None, [((n+.5+p[0]*.8)/6, .20+p[1]*.3) for p in S_])
    draw.once = f'piece{n}'; return draw
def tint_of(kind, metal=None): return lin(METAL_[metal or {'frames': 'iron' if G == 1 else 'steel', 'rebar': 'iron' if G == 1 else 'steel', 'sheet': 'aluminium'}[kind]])
THICK = {1: .055, 2: .035, 3: .022}
def length(kind, L, u, m=GOODS, seed=0, shade=1.):
    """One finished length from local z = 0 to L with its underside at y = 0. `u` is how hot it is, from 0 to 1."""
    u = max(.03, u); base = tint_of(kind); e = random.Random(seed); v0 = e.random(); U = lambda z: (u, v0+z*.21); K = lambda k: [min(1., c*k*shade) for c in base]
    def extrude(S_, tones, cap=True):
        k = len(S_); P_, C_, F_, T_ = [], [], [], []
        for i in range(k):
            p, q = S_[i], S_[(i+1) % k]; n = len(P_); P_ += [(*p, 0), (*q, 0), (*q, L), (*p, L)]; C_ += [K(tones[i])]*4; F_.append((n+3, n+2, n+1, n)); T_ += [U(0), U(0), U(L), U(L)]
        faces(m, P_, F_, False, C_, T_)
        if cap: [faces(m, [(*p, z) for p in S_], [f], False, [K(.8)]*k, [U(.3)]*k) for z, f in ((0, tuple(range(k))[::-1]), (L, tuple(range(k))))]
    if kind == 'frames':
        w, h, t, s = .15, .34, .05, .026; extrude([(-w, 0), (w, 0), (w, t), (s, t), (s, h-t), (w, h-t), (w, h), (-w, h), (-w, h-t), (-s, h-t), (-s, t), (-w, t)], (.5, .95, 1.05, .72, .45, .95, 1.22, .95, .45, .72, 1.05, .95), not far())
    elif kind == 'sheet':
        w, t = .45, THICK[G]; n = lod(5, 2, 1) if G == 1 else 1; q = [e.uniform(0, .018) if 0 < i < n else 0 for i in range(n+1)]
        for i in range(n):
            z0, z1 = L*i/n, L*(i+1)/n; a, b = q[i], q[i+1]; P_ = [(-w, a+t, z0), (w, a+t, z0), (w, b+t, z1), (-w, b+t, z1)]; faces(m, P_, [(3, 2, 1, 0)], False, [K(1.05+.12*(i % 2)), K(.92), K(.95), K(1.12)], [U(z0), U(z0), U(z1), U(z1)]); far() or [faces(m, [(s*w, a, z0), (s*w, a+t, z0), (s*w, b+t, z1), (s*w, b, z1)], [(0, 1, 2, 3)[::s]], False, [K(.8)]*4, [U(z0), U(z0), U(z1), U(z1)]) for s in (-1, 1)]
        far() or [faces(m, [(-w, 0, z), (w, 0, z), (w, t, z), (-w, t, z)], [(0, 1, 2, 3)[::s]], False, [K(.85)]*4, [U(.3)]*4) for z, s in ((0, -1), (L, 1))]
    else:
        r = .034; n = lod(5, 4, 3); many = lod(6, 5, 3); r *= lod(1, 1.15, 1.9)
        for j in range(many): x = -.275+.55*j/(many-1); d = e.uniform(-.06, .06); P_ = [(x+r*math.cos(math.tau*(i+.5)/n), r+r*math.sin(math.tau*(i+.5)/n), z) for z in (d, L+d*.5) for i in range(n)]; C_ = [K(.80+.35*math.sin(math.tau*(i+.5)/n)) for _ in (0, 1) for i in range(n)]; faces(m, P_, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], n > 4, C_, [U(z) for z in (0, L) for _ in range(n)])
def rack_z(y): return fall(y)
def on_rack(kind, x, u, seed, drop=0., dx=0.):
    y0, y1 = FRONT+LAST, FRONT; d = V((0, y1-y0, fall(y1)-fall(y0))).normalized()
    with placed(Matrix.Translation(V((x+dx, y0, fall(y0)+.012-drop))) @ toward(d)): length(kind, LAST, u, GOODS, seed)
def heat_at(kind, i): n = RACK[kind][0]; return .04+.90*(1-i/(n+1))      # the script shifts the picture by .90/(n+1) during a step
def rack_goods(kind):
    """What cools on the rack: places 2 to the last but one, as one part that steps west."""
    n, x0, p = RACK[kind]
    def draw():
        with here(-x0, -FRONT, 0): [on_rack(kind, x0-p*i, heat_at(kind, i+1), 0) for i in range(1, n-1)]
    return draw
def last_goods(kind):
    n, x0, p = RACK[kind]
    def draw():
        with here(-x0, -FRONT, 0): on_rack(kind, x0-p*(n-1), heat_at(kind, n), 0)
    return draw
def run_goods(kind, u): return lambda: length(kind, LAST, u, GOODS, 0)
def goods_parts(kind):
    """The six parts of a group: (name, place, direction, drawing), and the size at which a part still hidden in the last stand is drawn."""
    name = 'Rolling'+kind.capitalize(); n, x0, p = RACK[kind]; out = [(name+'Rack', (x0, FRONT, 0), None, rack_goods(kind)), (name+'Last', (x0, FRONT, 0), None, last_goods(kind)), (name+'Yard', (0, 0, 0), None, lambda: yard_goods(kind)), (name+'Pocket', (0, 0, 0), None, lambda: pocket(kind))]
    for k, t in (('RunA', REST), ('RunB', REST+PERIOD)):
        x, y, s = leaving(t); y1 = y+LAST*s; a = V((x, y1, fall(y1)+.012)); d = (V((x, y, fall(y)+.012))-a).normalized(); out.append((name+k, tuple(a), tuple(d), run_goods(kind, heat_at(kind, 0)))); SCALE[name+k] = s
    return out
SCALE = {}
def moving_pieces():
    out = []
    for name, n, s, k in pieces(REST): d = lie_of(s, SIZE[n][0]*k); left = UP.cross(d).normalized(); up = d.cross(left); out.append((name, tuple(rest_at(s, SIZE[n][0]*k)+up*.012), tuple(d), piece(n))); SCALE[name] = k
    return out


# ------------------------------------------------------------------ finished goods in the yard
def stock(f=1., kind='frames'): return Paint(STOCK, [c*f for c in tint_of(kind)], .3)
def lying(x0, x1, y, z, kind, seed=0, shade=1.):
    with placed(Matrix.Translation(V((x0, y, z))) @ toward((1, 0, 0))): length(kind, x1-x0, 0., STOCK, seed, shade)
def timber(x0, x1, y0, y1, z0, z1, along):
    if G == 1: salt.plank(x0, x1, y0, y1, z0, z1, along, .62)
    else: bx(x0, x1, y0, y1, z0, z1, coat(GUN if G == 2 else '6d7072'), 3, '')
def beam_pile(x0, x1, y, n, k):
    """Finished beams side by side, timber between the layers."""
    e = random.Random(round(y*10))
    for j in range(k): z = T+.14+j*.44; [timber(x0+q, x0+q+.14, y-.24, y+.36*(n-1)+.24, z-(.14 if not j else .10), z, 'y') for q in (.6, (x1-x0)*.5, x1-x0-.8)]; [lying(x0+e.uniform(0, .22), x1-e.uniform(0, .25), y+.36*i, z, 'frames', i+j, e.uniform(.88, 1.08)) for i in range(n)]
def joint(x, y, z, kind, L=.98, h=.34, seed=1):
    """A beam joint lying flat: short beam ends that meet in a cross, a tee or a corner between two gusset plates, with a drilled plate at each open end."""
    beam_, plate_ = stock(.95), stock(2.1 if G == 1 else 1.4); arms = {'knee': ((1, 0), (0, 1)), 'tee': ((1, 0), (-1, 0), (0, 1)), 'cross': ((1, 0), (-1, 0), (0, 1), (0, -1))}[kind]; e = random.Random(seed); dark = stock(.35)
    def flat(u, v, a, b, w, z0, z1, f): bx(*sorted((x+u*a-v*w, x+u*b+v*w)), *sorted((y+v*a-u*w, y+v*b+u*w)), z0, z1, f, 1, '')
    for u, v in arms:
        k = beam_.on(e.uniform(.9, 1.1)); [block(*sorted((x+u*.1-v*.15, x+u*L+v*.15)), *sorted((y+v*.1-u*.15, y+v*L+u*.15)), a, a+.05, k) for a in (z, z+h-.05)]; beam_.on(.7); block(*sorted((x+u*.1-v*.028, x+u*L+v*.028)), *sorted((y+v*.1-u*.028, y+v*L+u*.028)), z+.05, z+h-.05, STOCK); m = plate_.on(1.); block(*sorted((x+u*L-v*.25, x+u*(L+.05)+v*.25)), *sorted((y+v*L-u*.25, y+v*(L+.05)+u*.25)), z-.05, z+h+.06, m)
        if near(): dark.on(); [box(STOCK, (x+u*(L+.05)-v*q, y+v*(L+.05)-u*q, z+r), (.012 if u else .06, .012 if v else .06, .06)) for q in (-.17, .17) for r in (.05, h-.04)]
    C_ = {'knee': ((1, 1),), 'tee': ((1, 1), (-1, 1)), 'cross': ((1, 1), (-1, 1), (1, -1), (-1, -1))}[kind]
    for zz, o in ((z+h, 1), (z-.03, -1)):
        if o < 0 and not near(): continue
        m = plate_.on(1.05); r = .30; block(x-r, x+r, y-r, y+r, zz, zz+.032, m)
        for u, v in C_:
            Q = [V((x+u*a, y+v*b, zz+t)) for t in (.001, .031) for a, b in ((.1, .1), (.70, .1), (.1, .70))]; F = [(3, 4, 5)] if o > 0 else [(0, 2, 1)]; F += [(1, 2, 5, 4)]; m = plate_.on(1.); faces(m, Q, [f if u*v > 0 else f[::-1] for f in F])
        if o > 0 and near():
            if G == 1: m = plate_.on(.72); gran.heads([(V((x+u*a, y+v*a, zz+.034)), UP, V((1, 0, 0))) for u, v in arms for a in (.20, .44) if a < .3 or len(C_) > 2]+[(V((x+u*.24+(0 if u else q), y+v*.24+(0 if v else q), zz+.034)), UP, V((1, 0, 0))) for u, v in arms for q in (-.10, .10)], .05, STOCK)
            else: dark.on(1.2); [box(STOCK, (x+u*.22+(0 if u else q), y+v*.22+(0 if v else q), zz+.036), (.05, .05, .012)) for u, v in arms for q in (-.09, .09)]
def joints(x0, y0):
    """Beam joints of three kinds in two or three layers on timbers."""
    for q in (y0-.5, y0+.5): timber(x0, x0+7.1, q-.08, q+.08, T, T+.16, 'x')
    for k, x in (('cross', 1.1), ('tee', 3.42), ('knee', 4.95), ('knee', 6.05)):
        for j in range(3 if k == 'knee' else 2): joint(x0+x, y0-(0 if k == 'cross' else .55), T+.21+.47*j, k, .98 if k != 'knee' else .82, seed=round(x*10)+j)
def sheet_pile(x0, x1, y0, y1, n, seed=1):
    """Sheets laid edge on edge; the picture of their edges is drawn as a few steps of light and dark."""
    e = random.Random(seed); t = {1: .055, 2: .045, 3: .038}[G]; z = T+.17; base = stock(1., 'sheet'); [timber(x0+.1, x1-.1, y0+q, y0+q+.16, T, z, 'x') for q in (.2, (y1-y0)-.36)]; k = lod(n, max(2, n//3), 1); h = t*n/k
    for i in range(k): d = [e.uniform(-.035, .035) if not far() else 0 for _ in range(4)]; m = base.on(e.uniform(.62, .95)); block(x0+d[0], x1+d[1], y0+d[2], y1+d[3], z+h*i+(.010 if k > 1 else 0), z+h*(i+1), m)
    zt = z+h*k+.004; P_ = [V((x0+(x1-x0)*a, y, zt)) for a in (0, .22, .34, .48, .75, 1) for y in (y0, y1)]; K = [[min(1., c*w) for c in base.base] for w in (.82, .90, 1.45, 1.35, .74, .98) for _ in (0, 1)]; faces(STOCK, P_, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(5)], False, K)
    if G > 1 and not far(): m = coat(GUN).on(.8); [(block(a-.02, a+.02, y0-.045, y1+.045, zt, zt+.012, m), [block(a-.02, a+.02, y-.006, y+.006, z, zt, m) for y in (y0-.045, y1+.045)]) for a in (x0+(x1-x0)*.3, x0+(x1-x0)*.7)]
def bundle(x0, x1, y, z, seed=1):
    """Bars tied into a round bundle with wire."""
    e = random.Random(seed); f = stock(1., 'rebar'); C_ = [(0, 0)]+[(.082*math.cos(math.tau*i/6), .082*math.sin(math.tau*i/6)) for i in range(6)]+[(.160*math.cos(math.tau*(i+.5)/12), .160*math.sin(math.tau*(i+.5)/12)) for i in range(12)]; r = .20
    if far(): m = f.on(.85); return rod(m, (x0, y, z+r), (x1, y, z+r), .36)
    for a, b in C_[7:] if not near() else C_[1:]: d = e.uniform(-.08, .08); m = f.on(e.uniform(.7, 1.15)); n = 4; L = [(x0+d, 1), (x1+d, 1)]; P_ = [(x, y+a+.042*math.cos(math.tau*(i+.5)/n), z+r+b+.042*math.sin(math.tau*(i+.5)/n)) for x, _ in L for i in range(n)]; faces(m, P_, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+([tuple(range(n))[::-1], tuple(range(n, 2*n))] if near() else []))
    dark = coat('2c2b29'); near() and [spun_at((x0+(x1-x0)*q, y, z+r), 'X', [(-.03, .19), (-.03, .215), (.03, .215), (.03, .19)], dark, 12) for q in (.08, .36, .64, .92)]
def bundles(x0, x1, y, n, k):
    for j in range(k): z = T+.15+j*.50; [timber(x0+q, x0+q+.16, y-.3, y+.5*(n-1)+.3, z-(.15 if not j else .10), z, 'y') for q in (.5, (x1-x0)*.5-.08, x1-x0-.66)]; [bundle(x0+.1*((i+j) % 2), x1-.12*((i*2+j) % 3), y+.5*i, z, i+j*5) for i in range(n)]
def pocket(kind):
    """The last length on the lowering table at the rack's cold end; the table takes it down into the collecting pit."""
    on_rack(kind, POCKET, 0., 0, DOWN)
def yard_goods(kind):
    low = 2.35 if G == 2 else .55          # G2's zinc bath lies along the front edge
    if kind == 'frames':
        if G == 2: joints(.6, 3.55); beam_pile(.7, 7.3, 5.25, 3, 1)
        else: beam_pile(.7, 7.4, .80, 3, 2); joints(.6, 3.55); beam_pile(.7, 6.9, 5.25, 3 if G == 1 else 2, 1)
    elif kind == 'sheet':
        if G == 2: [sheet_pile(x, x+w, *q, n, i) for i, (x, w, q, n) in enumerate(((.7, 3.1, (2.45, 3.85), 15), (4.3, 3.2, (2.45, 3.85), 11), (.7, 2., (4.35, 6.1), 17), (3.05, 2., (4.35, 6.1), 13), (5.4, 2.1, (4.35, 6.1), 16)))]
        else: [sheet_pile(x, x+w, *q, n, i) for i, (x, w, q, n) in enumerate(((.7, 3.2, (.6, 2.05), 11 if G == 1 else 15), (4.3, 3.2, (.6, 2.05), 8 if G == 1 else 19), (.7, 2.2, (2.65, 4.75), 14 if G == 1 else 27), (3.2, 2.1, (2.65, 4.75), 10 if G == 1 else 22), (5.6, 2., (2.65, 4.75), 12 if G == 1 else 26)))]
    elif G == 2: bundles(.7, 7.4, 2.75, 3, 2); bundles(.7, 7.4, 4.75, 3, 1)
    else: bundles(.7, 7.4, .85, 3, 2); bundles(.7, 7.4, 3.1, 3, 2); G == 1 and bundles(.7, 6.9, 5.15, 2, 1)


# ------------------------------------------------------------------ the table, the rack and the shear, for every grade
SHEARY = 6.35                                                 # the shear stands over the last lane here (G1, G2)
FINISH = 9.6                                                  # G3: the finishing stand
SKIDS = (1.15, 2.05, 2.95, 3.85, 4.75, 5.60); CARRY = (2.50, 4.30); PUSHY = (1.70, 3.60)
LOWSIDE = 6.05                                                # south of this the last lane has no rim on its west side: the goods are pushed off there
def broken(p, d): return p.x > 3 and p.y < 21 and (abs(p.y-YS) < d or G == 3 and p.x > 16.5 and abs(p.y-FINISH) < d)
def covered(p): return G == 1 and p.x < 9.9 and 21.30 < p.y < 23.15
def table(side, leg, v=.66):
    """Rollers, side beams and legs of the whole way; open where the stands are."""
    L = DIST[-1]; r = .115; n = lod(8, 5, 0); w = W2-.04; P_, F_, K = [], [], []; base = lin(STEEL, v); count = int(L/.40)
    for i in range(count):
        s = .2+.40*i; p = at(s); t = heading(s, .06); l = UP.cross(t).normalized(); u = t.cross(l)
        if broken(p, .55) or covered(p): continue
        q = len(P_)
        if n:
            c = p-u*r
            for e in (-1, 1):
                for k in range(n): a = math.tau*k/n; o = t*math.cos(a)+u*math.sin(a); P_.append(c+l*w*e+o*r); K.append([min(1., x*(.35+.75*shine(o))) for x in base])
            F_ += [(q+k, q+(k+1) % n, q+n+(k+1) % n, q+n+k) for k in range(n)]
        else:
            for d0, d1, k in ((-.2, 0, .95), (0, .2, .22)): q = len(P_); P_ += [p+t*a+l*w*b-u*.02 for a, b in ((d0, -1), (d0, 1), (d1, 1), (d1, -1))]; K += [[x*k for x in base]]*4; F_.append((q, q+1, q+2, q+3))
    if n: faces(STAINLESS, P_, F_, True, K)
    else: faces(STAINLESS, P_, [f if (P_[f[1]]-P_[f[0]]).cross(P_[f[2]]-P_[f[1]]).z > 0 else f[::-1] for f in F_], False, K)
    step = lod(.2, .4, .8); m = side.on(1.); base = side.base; e = random.Random(8)
    for e_ in (-1, 1):
        runs = [[]]; s = 0.
        while s <= L+1e-6:
            p = at(min(s, L-1e-4) if s > 0 else 1e-4); t = heading(min(max(s, .05), L-.05), .05); l = UP.cross(t).normalized()*e_
            q = p+l*W2
            if broken(p, .97) or covered(p) or G > 1 and 8.2 < q.x < 9.8 and 21.4 < q.y < 22.95 and e_*(1 if l.x > 0 else -1)*l.x > 0: runs[-1] and runs.append([])      # open where the furnace joins
            else: runs[-1].append((p, l, s))
            s += step
        for R_ in runs:
            if len(R_) < 2: continue
            P_, K, U = [], [], []; k = len(R_)
            for p, l, s in R_:
                west = p.x > 16.9 and p.y < LOWSIDE and l.x < 0; hi = -.05 if west else .10; f = e.uniform(.85, 1.12) if not far() else 1.
                for o, z, c in ((W2+.07, hi, 1.35), (W2+.07, -.36, .7), (W2-.05, hi, 1.45), (W2-.05, -.02, .6)): P_.append(p+l*o+UP*z); K.append([min(1., x*c*f) for x in base]); U.append((s*.33, (o+z)*.33))
            q = lambda a, b: [(4*i+a, 4*i+b, 4*i+4+b, 4*i+4+a) for i in range(k-1)]; F_ = q(0, 1)+q(2, 0)+q(3, 2); mid = lambda f: sum((P_[j] for j in f), V((0, 0, 0)))/4
            fix = lambda f, o: f if (P_[f[1]]-P_[f[0]]).cross(P_[f[2]]-P_[f[0]]).dot(o) > 0 else f[::-1]; OUT = [R_[i][1] for i in range(k-1)]; faces(m, P_, [fix(f, OUT[i]) for i, f in enumerate(q(0, 1))]+[fix(f, UP) for f in q(2, 0)]+[fix(f, -OUT[i]) for i, f in enumerate(q(3, 2))], False, K, U)
            for j, i in ((0, 0), (1, k-1)):
                a = 4*i; Q = [P_[a+0], P_[a+1], P_[a+1]-R_[i][1]*.12, P_[a+2]]; d = (R_[1][0]-R_[0][0]) if j == 0 else (R_[k-1][0]-R_[k-2][0]); d = -d if j == 0 else d; o = (Q[1]-Q[0]).cross(Q[2]-Q[0]).dot(d) > 0; faces(m, Q, [(0, 1, 2, 3) if o else (3, 2, 1, 0)], False, [[x*.8 for x in base]]*4)
    s = .45; legs = lod(1.7, 1.7, 3.4)
    while s < L-.3:
        p = at(s); t = heading(s); l = UP.cross(t).normalized(); s += legs
        if broken(p, 1.35) or covered(p) or (G < 3 and p.x > 16.5 and abs(p.y-SHEARY) < .6): continue
        for e_ in (-1, 1): q = p+l*(W2+.01)*e_; rod(leg.on(.9), (q.x, q.y, T), (q.x, q.y, p.z-.30), .13); near() and box(leg.m, (q.x, q.y, T+.02), (.24, .24, .04))
        far() or rod(leg.on(.7), p+l*W2-UP*.42, p-l*W2-UP*.42, .08, .12)
def rack(f, rail, foot=None):
    """The cooling rack: skids from the last lane west, each at the height of the lane, and at the cold end the pit into which the lowering table takes them."""
    x1 = LX[4]-W2-.02; hi, lo = 9.30, 8.88
    for y in SKIDS:
        z = fall(y); m = rail.on(1.); rod(m, (hi, y, z-.06), (x1, y, z-.06), .10, .12); rod(m, (hi+.03, y, z-.06), (lo+.05, y, z-DOWN+.05), .10, .12)
        if not far(): rod(f.on(.85), (lo, y, z-.24), (x1, y, z-.24), .07, .24)
    for i, x in enumerate((9.45, 12.6, 15.9)):
        a, b = SKIDS[0]-.35, SKIDS[-1]+.22; d = 0; bar(f.on(1.), (x, a, fall(a)-.46-d*.35), (x, b, fall(b)-.46-d*.35), .16, .22)
        for y in (a+.2, (a+b)/2, b-.2): rod(f.on(.9), (x, y, T), (x, y, fall(y)-.5-d*.35), .16); far() or box((foot or f).on(1.), (x, y, T+.05), (.34, .34, .10))
    x0, x1, y0, y1 = PIT; tint(.02); faces(BLACK, [(x0, y0, T+.012), (x1, y0, T+.012), (x1, y1, T+.012), (x0, y1, T+.012)], [(0, 1, 2, 3)]); m = (foot or f).on(1.05)
    for a, b, c, d in ((x0-.09, x1+.09, y0-.09, y0), (x0-.09, x1+.09, y1, y1+.09), (x0-.09, x0, y0, y1), (x1, x1+.09, y0, y1)): block(a, b, c, d, T, T+.07, m)
PIT = (7.80, 8.90, .82, 5.98)
def lowering(f):
    """The lowering table: a cross bar under each skid on two long beams."""
    m = f.on(1.); [rod(m, (7.86, y, fall(y)-DOWN-.06), (8.84, y, fall(y)-DOWN-.06), .10, .12) for y in SKIDS]; [rod(f.on(.8), (x, .95, fall(.95)-DOWN-.17), (x, 5.85, fall(5.85)-DOWN-.17), .10, .10) for x in (8.08, 8.62)]; far() or [rod(f.on(.8), (x, y, T-.10), (x, y, fall(y)-DOWN-.16), .12) for x in (8.08, 8.62) for y in (1.6, 5.15)]
def carrier(f):
    """Two walking beams between the skids: they rise under the goods, carry them one place west, sink and go back. Drawn where they lie at rest, one place west of where they lift."""
    for y in CARRY:
        z = fall(y)-.10; p = RACK[OWN[G]][2]; a, b = (9.55 if p < .9 else 9.80)-p, 16.08-p; rod(f.on(1.), (a, y, z), (b, y, z), .12, .11); far() or rod(coat('8a8f91').on(1.), (a+.04, y, z+.058), (b-.04, y, z+.058), .07, .012)
def carrier_drive(f, hue):
    """A geared motor below the rack; its shaft carries a crank for each beam of the carrier."""
    if far(): return
    x, z = 11.6, .47; body(x-.32, x+.32, 3.05, 3.75, .06, [(T, 0), (.62, 0), (.70, .06)], f, 5); gran.motor_on((x-.34, 3.4, .42), (-1, 0, 0), .16, .55, hue); steel_at((x, CARRY[0]-.10, z), 'Y', [(0, .045), (CARRY[1]-CARRY[0]+.2, .045)], .7, 10); [bar(f.on(1.2), (x, y, z-.02), (x+.08, y, fall(y)-.17), .09, .06) for y in CARRY]
def pusher(f, face):
    """The beam that pushes a finished length off the lane; its rods run in two cylinders. Drawn round the place of its face at rest."""
    x, y0, y1 = 17.60, 1.25, 5.55
    with here(-x, 0, 0):
        n = lod(4, 4, 1)
        for i in range(n): a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; g.hexa(face.on(1.), [(p, q, fall(q)+h) for h in (.14, .30) for p, q in ((x, a), (x+.10, a), (x+.10, b), (x, b))])
        for y in PUSHY: steel_at((x+.08, y, fall(y)+.22), 'X', [(0, .045), (1.94, .045)], .95, 10); far() or bx(x+.08, x+.17, y-.12, y+.12, fall(y)+.125, fall(y)+.34, f, 1, '')
def pusher_base(f, trim):
    for y in PUSHY:
        z = fall(y)+.22; spun_at((17.92, y, z), 'X', [(0, .06), (0, .15), (.10, .15), (.10, .11), (1.62, .11), (1.62, .15), (1.72, .15), (1.72, 0)], f, 14)
        for x in (18.0, 19.45): bx(x-.10, x+.10, y-.13, y+.13, T, z-.10, trim, 3)
def scale_bits(n, seed):
    """Dark flakes of scale that have dropped below the stands and the turns."""
    if not near(): return
    e = random.Random(seed)
    for _ in range(n):
        i = e.randrange(5); a = e.choice((0, 0, 1)); x, y = (LX[i]+e.uniform(-.75, .75), YS+e.choice((-1, 1))*e.uniform(1.2, 2.3)) if a == 0 else (LX[i]+e.uniform(-1., 1.), e.choice((8.3, 18.6))+e.uniform(-.6, .6)); r = e.uniform(0, 3); s = e.uniform(.03, .09); u, w = polar(s, r), polar(s*e.uniform(.4, .9), r+1.4); p = V((x, y, T+.006)); tint(e.uniform(.03, .10)); faces(CON, [p-u-w, p+u-w*.6+UP*.012, p+u*.8+w+UP*.02, p-u*.7+w*.8], [(0, 1, 2, 3)])
def chips(x0, x1, y0, y1, z, n, seed, hot_=.35, high=.22):
    """A heap of crop ends: short dark lengths, some still hot."""
    e = random.Random(seed); n = lod(n, n//2, n//4)
    for i in range(n):
        x, y = e.uniform(x0+.22, x1-.22), e.uniform(y0+.22, y1-.22); a = e.uniform(0, math.tau); L, w, h = (e.uniform(.12, .26), e.uniform(.06, .13), e.uniform(.04, .09)); top_ = high*(1-((x-(x0+x1)/2)/(x1-x0)*2)**2*.6)*(1-((y-(y0+y1)/2)/(y1-y0)*2)**2*.6); u = V((math.cos(a), math.sin(a), e.uniform(-.5, .5))).normalized(); s = u.cross(UP).normalized(); o = s.cross(u); c = V((x, y, z+top_*e.uniform(.3, 1.)))
        Q = [c+u*L*i_+s*w*j_+o*h*k_ for k_ in (-1, 1) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if e.random() < hot_: [glow([Q[j] for j in f], 4, e.uniform(.55, .95)) for f in g.CUBE[1:]]
        else: g.hexa((DK if G == 1 else coat('3f4245')).on(e.uniform(.7, 1.5)), Q)
def skip_(x0, x1, y0, y1, h, f, trim, seed):
    """An open bin for crop ends, its walls leaning out."""
    c = V(((x0+x1)/2, (y0+y1)/2, .6)); lo = [V(p) for p in ((x0+.12, y0+.12, T+.12), (x1-.12, y0+.12, T+.12), (x1-.12, y1-.12, T+.12), (x0+.12, y1-.12, T+.12))]; hi = [V(p) for p in ((x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h))]
    for i in range(4): a, b, d, e_ = lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]; wall4((a, b, d, e_), f, seed+i, c, .6); t = lambda p: p+(V((c.x, c.y, p.z))-p).normalized()*.05; wall4((t(b), t(a), t(e_), t(d)), f, seed+7+i, None, .8, .55); bar(trim.on(1.), e_, d, .07, .06)
    far() or [bar(trim.on(.8), lo[i].lerp(lo[(i+1) % 4], q), hi[i].lerp(hi[(i+1) % 4], q), .06, .05) for i in range(4) for q in (.33, .67)]
    m = (DK3 if G == 1 else coat('3a3836')).on(1.2); z = h-.16; block(x0+.08, x1-.08, y0+.08, y1-.08, z-.03, z, m); [bx(x, x+.14, y0+.15, y1-.15, T, T+.12, trim, 1, '') for x in (x0+.25, x1-.39)]; chips(x0+.05, x1-.05, y0+.05, y1-.05, z, 34, seed)
def spot_z(x): return V((x, YS, 0))
def prism(line, z0, z1, f, k=1., caps=True):
    """An outline drawn along the local z axis."""
    n = len(line); m = f.on(k); P_ = [V((*p, z)) for z in (z0, z1) for p in line]; F_ = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]; faces(m, P_, F_+([tuple(range(n))[::-1], tuple(range(n, 2*n))] if caps else []))
def clover(r0, r1, n=4):
    k = lod(4, 2, 2); return [(math.cos(a)*(r0+(r1-r0)*(.5+.5*math.cos(n*a))**.7), math.sin(a)*(r0+(r1-r0)*(.5+.5*math.cos(n*a))**.7)) for a in (math.tau*i/(n*k) for i in range(n*k))]
def coupling(x0, x1, f, r=.24):
    """A spindle between two stands with a lobed box at each end; it lies along the local z axis."""
    if far(): return rod(f.on(1.), (0, 0, x0), (0, 0, x1), r*1.2)
    L = x1-x0; w = min(.30, L*.36); prism(clover(r*.66, r), x0+.02, x0+w, f, 1.1); prism(clover(r*.66, r), x1-w, x1-.02, f, 1.1); spun([(x0, r*.5), (x1, r*.5)], f, 10, 2, 1.5, False)
def torus_(p, d, R_, r, f, n=26, k=6, v=1.):
    with spot(p, d): m = f.on(v); g.torus(m, (0, 0), 0, R_, r, n, k)
def wheel_(p, R_, f, spokes=6, hub=.13, v=1.):
    """A hand wheel with a flat rim."""
    if far(): return spun_at(p, 'Z', [(-.03, R_), (.03, R_), (.03, R_-.12)], f, 14, 1, v)
    torus_(p, 'Z', R_, .036, f, 24, 5, v); m = f.on(v*.9); p = V(p); [rod(m, p, p+polar(R_, math.tau*(i+.3)/spokes), .055, .045) for i in range(spokes)]; spun_at(p, 'Z', [(-.05, hub), (.07, hub), (.09, 0)], f, 10, 1, v)


# ------------------------------------------------------------------ grade 1: dark iron and brick, all of it salvaged
Z1 = (.66, 1.56, 2.46); RR = .39                              # the axes of the three rolls in every stand, and their radius
WHEEL, PUL = V((.72, YS, 4.65)), V((.72, 21., 1.05)); RW, RP = 4.1, .75; GEARX = 1.78
RG_, RS_ = (4.65-1.56)*44/60, (4.65-1.56)*16/60               # pitch radii of the big gear (44 teeth) and of the pinion (16)
HOUSINGS = (DK2, DK2, DK, OLDG, DK2, DK, DK, OLDG, DK, DK2)
def yard1():
    """The slab: one picture over the whole plot."""
    tint(.40, 'a59d90'); block(.004, 19.996, .004, 23.996, 0, T, CON); h = T+.003; faces(YARD, [(.004, .004, h), (19.996, .004, h), (19.996, 23.996, h), (.004, 23.996, h)], [(0, 1, 2, 3)], False, [[.80, .76, .71]]*4, [(0, 0), (1, 0), (1, 1), (0, 1)]); scale_bits(230, 4)
def table1(): table(DK2, DK)
def stands1():
    for i, x in enumerate(LX):
        for j, s in enumerate((-1, 1)):
            f = HOUSINGS[2*i+j]; a, b = sorted((x+s*.76, x+s*1.14)); xm = (a+b)/2; q = i*20+j*7; brick(a-.10, b+.10, YS-1.17, YS+1.17, T, .36, q+1)
            for e in (-1, 1): y = YS+e*.70; bx(a, b, y-.25, y+.25, .36, 2.86, f, q+e, 'BT', .8); far() or [bx(a-.03, b+.03, *sorted((YS+e*.93, YS+e*1.0)), z0, z0+.10, DK, 1, '') for z0 in (.55, 1.5, 2.45)]
            bx(a, b, YS-.45, YS+.45, .36, .40, f, q, 'B'); body(a-.03, b+.03, YS-1.02, YS+1.02, .07, [(2.80, 0), (3.32, 0), (3.60, .15)], f, q+3, (), True, .8)
            for z in Z1: bx(a+.04, b-.04, YS-.43, YS+.43, z-.26, z+.26, DK2 if z != Z1[1] else DK, q+round(z*3), ''); far() or spun_at((x+s*1.12, YS, z), (s, 0, 0), [(0, .23), (.07, .23), (.09, .17)], RU, 14)
            if near(): [row((xm+s*.20, y, .55), (xm+s*.20, y, 2.75), 7, (s, 0, 0), .05, DK2 if f is not DK2 else RU, 1.1) for y in (YS-.88, YS-.52, YS+.52, YS+.88)]; [row((xm+s*.23, YS-.9, z), (xm+s*.23, YS+.9, z), 7, (s, 0, 0), .05, DK2 if f is not DK2 else RU, 1.1) for z in (2.92, 3.24)]; [row((a+.07, YS-1.025, z), (b-.07, YS-1.025, z), 2, (0, -1, 0), .05, DK2 if f is not DK2 else RU, 1.1) for z in (2.92, 3.24)]
            spun_at((xm, YS, 3.58), 'Z', [(0, .21), (.10, .21), (.10, .15), (.20, .15), (.20, .085), (.62, .085)], DK2, 14, 2, 1.2); wheel_((xm, YS, 4.20), .52, RU if (i+j) % 3 else RU2, 6)
        for e in (-1, 1): bx(x-.78, x+.78, YS+e*.80-.09, YS+e*.80+.09, 2.90, 3.14, DK, i+4, '')
        for k, z in enumerate(Z1):
            R_ = RR; cut = [(.10, R_), (1.38, R_)] if i < 2 else [(.10, R_), (.40, R_), (.42, R_-.10), (.52, R_-.10), (.54, R_-.02), (.60, R_-.02), (.62, R_-.13), (.86, R_-.13), (.88, R_-.02), (.94, R_-.02), (.96, R_-.10), (1.06, R_-.10), (1.08, R_), (1.38, R_)] if near() else [(.10, R_), (1.38, R_)]
            steel_at((x-.74, YS, z), 'X', [(-.12, .20), (.07, .20), (.07, R_-.03), *cut, (1.41, R_-.03), (1.41, .20), (1.60, .20)], .80, 26)
def shafts1(j):
    """What turns on one axis of the rolls: the couplings between the stands; on the middle one also the pinion."""
    def draw():
        spun([(2.95, .16), (3.10, .16)], DK2, 12, 1, 1.4, False)
        for i in range(4): coupling(LX[i]+1.13, LX[i+1]-1.13, DK2 if i % 2 else DK)
        prism(clover(.16, .24), 18.13, 18.42, DK2, 1.1)
        if j == 1: gear(RS_-.10, RS_+.09, .16, 16, GEARX-.17, GEARX+.17, math.pi/2+math.pi/16, 'a09a94', 'e2dcd4', PLATE); spun([(1.12, .12), (2.46, .12)], DK2, 12, 1, 1.6, False); spun([(GEARX-.24, .30), (GEARX+.24, .30)], DK2, 14, 1, 1.2, False); far() or [spun([(GEARX+s*.24-.002*s, .30), (GEARX+s*.24, .10)][::s], DK2, 14, 1, 1.2, False) for s in (-1, 1)]
    draw.__name__ = f'shaft1_{j}'; return draw
def flywheel1():
    """The wheel, its shaft and the big gear on it. Local z runs east."""
    n = 56; w = .35; spun([(-w, 3.52), (-w, 4.06), (-w+.05, RW), (w-.05, RW), (w, 4.06), (w, 3.52), (w-.12, 3.44), (-w+.12, 3.44), (-w, 3.52)], DK2, n, 3, 1.15, False)
    if not far(): [spun(([(s*w-.001*s, 3.88), (s*(w+.03), 3.86), (s*(w+.03), 3.72), (s*w-.001*s, 3.70)])[::s], DK2, n, 5, .9, False) for s in (-1, 1)]
    if near(): m = RU.on(1.2); gran.heads([(polar(3.97, math.tau*i/52, s*w), UP*s, polar(1, math.tau*i/52)) for i in range(52) for s in (-1, 1)], .075, m)
    for i in range(8):
        a = math.tau*(i+.5)/8; u, s = polar(1, a), polar(1, a+math.pi/2); m = DK2.on(1.05 if i % 2 else .95); R_ = [(.50, .30, .20), (1.9, .21, .15), (3.55, .27, .17)] if near() else [(.5, .28, .18), (3.55, .24, .16)]
        for (r0, a0, t0), (r1, a1, t1) in zip(R_, R_[1:]): g.hexa(m, [u*r+s*q*x_+UP*t*y_ for r, q, t in ((r0, a0, t0), (r1, a1, t1)) for x_, y_ in SQUARE])
    spun([(-.44, 0), (-.44, .42), (-.36, .62), (.36, .62), (.44, .42), (.44, .20)], DK2, 24, 7, 1.1, False); spun([(-.52, 0), (-.52, .17), (1.66, .17), (1.66, 0)], DK, 14, 1, 2.2, False); near() and gran.bolts(.40, .50, 14, .09, RU.on(1.3)); near() and gran.bolts(-.40, .50, 14, .09, RU.on(1.3), 0, -1)
    x = GEARX-WHEEL.x; gear(RG_-.11, RG_+.10, RG_-.44, 44, x-.14, x+.14, -math.pi/2, '9c948c', 'dcd4c8', PLATE); far() or spun([(x+.14, RG_-.44), (x-.14, RG_-.44)], DK, 44, 1, 1., False)
    for i in range(6): a = math.tau*(i+.25)/6; u, s = polar(1, a), polar(1, a+math.pi/2); m = DK.on(1.15); g.hexa(m, [u*r+s*q*x_+UP*(x+.09*y_) for r, q in ((.28, .17), (RG_-.42, .11)) for x_, y_ in SQUARE])
    spun([(x-.20, .16), (x-.20, .36), (x+.20, .36), (x+.20, .16)], DK, 20, 1, 1.2, False)
def pulley1():
    r, w = RP, .33; spun([(-w, r-.12), (-w, r-.012), (0, r), (w, r-.012), (w, r-.12), (-w, r-.12)], DK2, 30, 1, 1.2, False); m = DK2.on(1.1); [g.hexa(m, [polar(1, a)*q+polar(1, a+math.pi/2)*b*x_+UP*.10*y_ for q, b in ((.14, .12), (r-.10, .08)) for x_, y_ in SQUARE]) for a in (math.tau*i/5 for i in range(5))]; spun([(-w-.05, .10), (-w-.05, .20), (w+.05, .20), (w+.05, .10)], DK2, 16, 1, 1.2, False); spun([(-PUL.x+.004, 0), (-PUL.x+.004, .085), (1.14, .085), (1.14, 0)], DK, 12, 1, 2.4, False); far() or prism(clover(.13, .20), -PUL.x+.004, -PUL.x+.12, DK2, 1.3)
def belt1():
    """The leather belt from the pulley over the flywheel, with a laced joint."""
    c, p = V((WHEEL.y, WHEEL.z)), V((PUL.y, PUL.z)); d = p-c; L = d.length; phi = math.atan2(d.y, d.x); be = math.acos((RW-RP)/L); Q = lambda c_, r, a: V((c_.x+r*math.cos(a), c_.y+r*math.sin(a))); o = .022; k = lod(40, 22, 12); line = [Q(p, RP+o, phi-be+2*be*i/lod(12, 7, 4)) for i in range(lod(12, 7, 4)+1)]+[Q(c, RW+o, phi+be+(math.tau-2*be)*i/k) for i in range(k+1)]; line.append(line[0]); P_, K, U, s = [], [], [], 0.; x0, x1 = PUL.x-.29, PUL.x+.29; e = random.Random(4)
    for i, q in enumerate(line): s += (q-line[i-1]).length if i else 0; v = e.uniform(.85, 1.1); P_ += [V((x, *q)) for x in (x0, x1)]; K += [[.34*v, .205*v, .135*v]]*2; U += [(x*.3, s*.3) for x in (x0, x1)]
    n = len(line)-1; F_ = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; out = lambda f: (P_[f[1]]-P_[f[0]]).cross(P_[f[2]]-P_[f[0]]).dot(P_[f[0]]-V((0, *(c if f[0] > 2*lod(12, 7, 4)+1 else p))))
    F_ = [f if out(f) > 0 else f[::-1] for f in F_]; faces(PLATE, P_, F_, True, K, U); In = [q+(V((q.x, *(c if i > 2*lod(12, 7, 4)+1 else p)))-q).normalized()*.016 for i, q in enumerate(P_)]; faces(PLATE, In, [f[::-1] for f in F_], True, [[x*.6 for x in q] for q in K], U)
    far() or [faces(PLATE, [P_[2*i+j], P_[2*i+2+j], In[2*i+2+j], In[2*i+j]], [(0, 1, 2, 3), (3, 2, 1, 0)], False, [[.22, .14, .09]]*4) for i in range(n) for j in (0, 1)]
def drive1():
    """What carries the wheel and the gears: two iron trestles on brick, the case that shares the force among the three shafts, the bearings of the pulley."""
    for x in (1.32, 2.20):
        brick(x-.17, x+.17, YS-1.3, YS+1.3, T, .55, round(x*9)); bx(x-.15, x+.15, YS-1.15, YS+1.15, .55, .68, DK, 3, 'B')
        for s in (-1, 1): bar(DK2.on(1.), (x, YS+s*.95, .66), (x, YS+s*.26, 4.36), .22, .24)
        for z, w in ((1.56, .72), (3.0, .46)): bar(DK.on(1.1), (x, YS-w, z-.02), (x, YS+w, z-.02), .20, .26 if z < 2 else .18)
        spun_at((x-.14, YS, 1.56), 'X', [(0, .12), (0, .25), (.28, .25), (.28, .12)], RU, 18); bx(x-.17, x+.17, YS-.42, YS+.42, 4.26, 4.44, DK2, 4, ''); spun_at((x-.16, YS, 4.65), 'X', [(0, .17), (0, .33), (.32, .33), (.32, .17)], RU, 22, 5); near() and [bar(DK2.on(1.4), (x, YS+s*.36, 4.4), (x, YS+s*.36, 4.98), .06) for s in (-1, 1)]; near() and spun_at((x, YS, 4.96), 'Z', [(0, .05), (.10, .05), (.12, .08), (.20, .08), (.22, 0)], RU2, 8)
    body(2.44, 2.96, YS-.78, YS+.78, .08, [(T, 0), (2.92, 0), (3.12, .12)], OLDL, 31, (), True, .7); [bx(2.41, 2.99, YS-.82, YS+.82, z, z+.10, DK, 2, '') for z in (.30, 1.08, 2.0, 2.86)]; near() and [row((2.97, YS-.7, z+.17), (2.97, YS+.7, z+.17), 8, (1, 0, 0), .05, DK2) for z in (.30, 1.08, 2.0)]; near() and [row((2.5, YS-.785, z+.17), (2.9, YS-.785, z+.17), 3, (0, -1, 0), .05, DK2) for z in (.30, 1.08, 2.0)]
    brick(1.42, 1.80, 20.45, 21.55, T, .58, 77); body(1.48, 1.74, 20.62, 21.38, .04, [(.58, 0), (.95, .10)], DK2, 6, (), True); spun_at((1.44, 21., 1.05), 'X', [(0, .09), (0, .19), (.34, .19), (.34, .09)], RU, 16); brick(.10, .32, 20.55, 21.45, T, .58, 78); body(.12, .30, 20.7, 21.3, .03, [(.58, 0), (.95, .06)], DK2, 6, (), True); spun_at((.12, 21., 1.05), 'X', [(0, .09), (0, .17), (.18, .17), (.18, .09)], RU, 14)
TX0, TX1, TY0, TY1, TZ, TR = 3.15, 9.95, 20.85, 23.55, 1.95, 1.25      # the brick tunnel: its sides, where the vault springs, its rise
def tunnel_line(n, o=0.):
    ym, h = (TY0+TY1)/2, (TY1-TY0)/2; return [(ym-(h+o)*math.cos(math.pi*i/n), TZ+(TR+o)*math.sin(math.pi*i/n)) for i in range(n+1)]
def brick_quads(P_, F_, U, v=1., seed=1, smooth_=False):
    e = random.Random(seed); faces(BRICKM, P_, F_, smooth_, [[.97*v*e.uniform(.9, 1.08)]*3 for _ in P_], [(a*.21, b*.21) for a, b in U])
def tunnel1():
    """Brick vault with iron bands. The ingots come in on the north side, go round two corners inside and leave to the south, into the first lane."""
    was, salt.MASONRY = salt.MASONRY, BRICKM; N_, S_ = (9.-.66, 9.+.66, .46, 1.62), (LX[0]-.66, LX[0]+.66, .66, 1.80)
    salt.bricks(TX0, TX1, TY0, TY1, T, TZ, 41, 'NT', (), 1.45, .30, ('S', *S_)); salt.bricks(TX0, TX1, TY0, TY1, T, TZ, 42, 'SEWT', (), 1.45, .30, ('N', *N_)); salt.MASONRY = was
    n = lod(16, 9, 6); A_ = tunnel_line(n); nx = lod(12, 5, 1); L = [0.]; [L.append(L[-1]+math.hypot(b[0]-a[0], b[1]-a[1])) for a, b in zip(A_, A_[1:])]; w = nx+1
    P_ = [V((TX0+(TX1-TX0)*i/nx, *q)) for q in A_ for i in range(w)]; brick_quads(P_, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(n) for i in range(nx)], [(TX0+(TX1-TX0)*i/nx, TZ+l) for l in L for i in range(w)], 1., 3, True)
    for x, s in ((TX0, -1), (TX1, 1)): brick_quads([V((x, *q)) for q in A_], [tuple(range(n+1))[::-s]], [q for q in A_], .95, 4)
    for x in (3.28, 5.6, 7.75, 9.82):
        B_ = tunnel_line(n, .025); [rod(DK.on(1.15), (x, *a), (x, *b), .17, .05) if abs(a[0]-b[0]) > 1e-6 else None for a, b in zip(B_, B_[1:])]
        for y, s in ((TY0, -1), (TY1, 1)): bar(DK.on(1.05), (x, y+s*.05, T), (x, y+s*.05, TZ+.16), .16, .10); far() or bx(x-.13, x+.13, *sorted((y, y+s*.16)), TZ+.02, TZ+.20, DK2, 1, '')
        far() or bar(DK2.on(1.3), (x, TY0-.09, TZ+.11), (x, TY0-.17, TZ+.11), .07)
    for c, y, s, q in ((LX[0], TY0, -1, S_), (9., TY1, 1, N_)):
        a, b, lo, hi = q; Y = lambda d: y+s*d; K = [V(p) for p in ((a, Y(-.62), lo), (b, Y(-.62), lo), (b, Y(-.62), hi), (a, Y(-.62), hi))]; F0 = [V(p) for p in ((a, Y(0), lo), (b, Y(0), lo), (b, Y(0), hi), (a, Y(0), hi))]; K, F0 = (K, F0) if s < 0 else ([K[i] for i in (1, 0, 3, 2)], [F0[i] for i in (1, 0, 3, 2)])
        glow(K, 0, .82); mid = sum(K+F0, V((0, 0, 0)))/8
        for i in range(4): Q = [F0[i], F0[(i+1) % 4], K[(i+1) % 4], K[i]]; o = (Q[1]-Q[0]).cross(Q[2]-Q[0]).dot(mid-Q[0]) > 0; Q = Q if o else Q[::-1]; glow(Q, 3 if i else 4, .62)
        for x0, x1 in ((a-.22, a), (b, b+.22)): bx(x0, x1, *sorted((Y(.01), Y(.14))), T, hi+.02, DK, 5, '')
        bx(a-.24, b+.24, *sorted((Y(.01), Y(.17))), hi, hi+.22, DK2, 6, ''); near() and row((a-.1, Y(.18), hi+.11), (b+.1, Y(.18), hi+.11), 7, (0, s, 0), .06, RU); 
        z = hi+.62; far() or (wall4([V((a-.16, Y(.20), hi+.14)), V((b+.16, Y(.20), hi+.14)), V((b+.16, Y(.20), z)), V((a-.16, Y(.20), z))], RU, 8, V((c, Y(-1), z)), .7), wall4([V((a-.16, Y(.20), z)), V((b+.16, Y(.20), z)), V((b+.16, Y(.13), z)), V((a-.16, Y(.13), z))], RU, 8, V((c, Y(.1), 0)), .7), [bar(DK2.on(1.2), (q_, Y(.24), hi+.16), (q_, Y(.24), z+.30), .05) for q_ in (a+.12, b-.12)])      # the lifted door
    for x in (6.35, 8.55):
        glow([V((x-.15, TY0-.012, 1.05)), V((x+.15, TY0-.012, 1.05)), V((x+.15, TY0-.012, 1.30)), V((x-.15, TY0-.012, 1.30))], 1, 1.); f_ = lambda a, b, c, d: bx(x+a, x+b, TY0-.08, TY0-.005, c, d, DK2, 1, ''); f_(-.30, -.15, .92, 1.44); f_(.15, .30, .92, 1.44); f_(-.15, .15, .92, 1.05); f_(-.15, .15, 1.30, 1.44); far() or bx(x+.30, x+.36, TY0-.42, TY0-.04, .96, 1.40, RU, 2, '')
    z = TZ+TR; ym = (TY0+TY1)/2; bx(6.15, 7.15, ym-.32, ym+.32, z-.08, z+.26, DK2, 12, 'B'); far() or [bar(DK.on(1.), (x, ym+s*.28, z+.2), (x, ym+s*.28, z+.46), .05) for x in (6.2, 7.1) for s in (-1, 1)]; bx(6.05, 7.25, ym-.42, ym+.42, z+.44, z+.49, RU, 13, '')      # a low vent for the smoke, under a plate
def hood1():
    """Over the turn between the second and the third lane: patched sheets that gather the smoke and let it out under a raised cap."""
    x0, x1, y0, y1 = 6.35, 11.75, 15.05, 19.30; z0, z1, z2 = 3.25, 3.62, 5.15; a, b = (x0+x1)/2, 17.2; A_ = [V((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; B_ = [V((x, y, 0)) for x, y in ((a-1.15, b-.78), (a+1.15, b-.78), (a+1.15, b+.78), (a-1.15, b+.78))]; mid = V((a, b, 3.9)); S_ = (RU, TINP, DK2, RU2, OLDL, RU, TINP, RU, DK2, OLDG, RU)
    for i in range(4):
        p, q, r, s = A_[i], A_[(i+1) % 4], B_[(i+1) % 4], B_[i]; n = lod((6, 5)[i % 2], 3, 2); wall4((p+UP*z0, q+UP*z0, q+UP*z1, p+UP*z1), DK2, 40+i, mid, .7)
        for k in range(n): u, w = k/n, (k+1)/n; wall4((p.lerp(q, u)+UP*z1, p.lerp(q, w)+UP*z1, s.lerp(r, w)+UP*z2, s.lerp(r, u)+UP*z2), S_[(i*5+k*2) % 11], 50+i*6+k, mid, .8); wall4((p.lerp(q, w)+UP*(z1-.03), p.lerp(q, u)+UP*(z1-.03), s.lerp(r, u)+UP*(z2-.03), s.lerp(r, w)+UP*(z2-.03)), DK3, 5, None, .3)
        n_ = (q-p).normalized(); near() and [row(p.lerp(q, k/n)+UP*(z1+.03), s.lerp(r, k/n)+UP*z2, 7, ((q-p).cross(s+UP*(z2-z1)-p)).normalized(), .05, RU2) for k in range(1, n)]; bar(DK.on(1.2), p+UP*z1, q+UP*z1, .10, .08); far() or rod(DK2.on(1.1), p+UP*z1, s+UP*z2, .07); wall4((s+UP*z2, r+UP*z2, r+UP*(z2+.30), s+UP*(z2+.30)), DK2, 71+i, V((a, b, z2)), .7); bar(DK.on(1.1), s+UP*(z2+.30), r+UP*(z2+.30), .07)
    faces(BLACK, [V((a+i*1.17, b+j*.80, z2+.10)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], False, [[.05]*3]*4); [bar(DK.on(1.2), (a+i*1.08, b+j*.72, z2+.25), (a+i*1.08, b+j*.72, z2+.82), .07) for i in (-1, 1) for j in (-1, 1)]
    for s, f in ((-1, RU), (1, TINP)):
        for k in range(lod(4, 2, 1)): n = lod(4, 2, 1); u, w = a-1.5+3.*k/n, a-1.5+3.*(k+1)/n; q = [V((u, b+s*1.12, z2+.72)), V((w, b+s*1.12, z2+.72)), V((w, b, z2+1.12)), V((u, b, z2+1.12))]; wall4(q, (f, RU2, RU, TINP)[(k+(s > 0)) % 4], 80+k, V((a, b, z2)), .7); wall4([p-UP*.025 for p in q[::-1]] if s < 0 else [p-UP*.025 for p in q], DK3, 3, V((a, b, z2+3)), .2)
    bar(DK.on(1.1), (a-1.5, b, z2+1.13), (a+1.5, b, z2+1.13), .10, .05); far() or [bar(DK.on(1.1), (a+i*1.08, b-1.0, z2+.74), (a+i*1.08, b+1.0, z2+.74), .05) for i in (-1, 1)]
    for x, y in ((x0+.02, y0+.10), (x1-.10, y0+.10), (x0+.02, y1-.10), (x1-.10, y1-.10)): bar(DK.on(1.1), (x, y, T), (x, y, z0+.05), .17); brick(x-.20, x+.20, y-.20, y+.20, T, .42, round(x*7+y))
    far() or [bar(DK.on(1.), a_, b_, .08) for a_, b_ in (((x0+.1, y0+.1, 2.5), (x0+.9, y0+.1, z0+.05)), ((x1-.1, y0+.1, 2.5), (x1-.9, y0+.1, z0+.05)), ((x1-.1, y0+.1, 2.5), (x1-.1, y0+.9, z0+.05)), ((x1-.1, y1-.1, 2.5), (x1-.1, y1-.9, z0+.05)))]
TANK, RT = V((16.5, 17.75, 0)), 2.15
def ring_plates(c, r, z0, z1, k, fs, seed, turn=0.):
    """One course of a round shell from old plates, each in a finish of its own."""
    e = random.Random(seed); n = lod(6, 3, 2); m = lod(3, 1, 1)
    for i in range(k):
        f = fs[i % len(fs)]; q = e.uniform(.88, 1.1); u0, w0 = e.random(), e.random(); P_, K, U = [], [], []
        for j in range(m+1):
            for t in range(n+1): a = turn+math.tau*(i+t/n)/k; s = .72+.26*min(1.6, back(polar(1, a))); edge = 1-(0 if far() else (.30 if j in (0, m) or t in (0, n) else .05)*e.uniform(.3, 1.)); P_.append(c+polar(r, a, z0+(z1-z0)*j/m)); K.append([min(1., x*q*s*edge) for x in f.base]); U.append((a*r*f.uv+u0, (z1-z0)*j/m*f.uv+w0))
        faces(f.m, P_, [(j*(n+1)+t, j*(n+1)+t+1, (j+1)*(n+1)+t+1, (j+1)*(n+1)+t) for j in range(m) for t in range(n)], True, K, U)
        if near(): a = turn+math.tau*i/k; row(c+polar(r, a+.03, z0+.06), c+polar(r, a+.03, z1-.06), 6, polar(1, a+.03), .05, RU2); [rivets([(c+polar(r, b, z), polar(1, b), UP) for b in (turn+math.tau*(i+(t+.5)/6)/k for t in range(6))], .05, RU2) for z in (z0+.13, z1-.13)]
def tank1():
    """The water tank: riveted boiler plates under a low cone, on a timber platform with iron legs over the other rear turn."""
    x0, x1, y0, y1, z = 13.98, 19.02, 15.42, 20.10, 4.10; c = TANK
    for x, y in ((15.4, 15.62), (18.78, 15.62), (18.78, 19.52), (14.64, 19.92)): bar(DK2.on(1.1), (x, y, .52), (x, y, z-.42 if y != 19.52 else z-.20), .24); brick(x-(.32 if x > 15 else .24), x+(.32 if x > 15 else .24), y-.26, y+.26, T, .52, round(x*5+y))
    for y in (15.62, 19.92): ibar((x0, y, z-.27), (x1, y, z-.27), .30, .18, DK2, 1.1)
    for x in (14.2, 15.4, 16.6, 17.7, 18.78): ibar((x, y0, z-.15), (x, y1, z-.15), .14, .14, DK, 1.) if not far() else None
    far() or [bar(DK.on(1.), a, b, .09) for a, b in (((18.78, 15.62, 3.0), (18.78, 16.5, z-.3)), ((18.78, 19.52, 3.0), (18.78, 18.6, z-.2)), ((18.78, 15.62, 3.0), (17.9, 15.62, z-.3)), ((15.4, 15.62, 3.0), (16.3, 15.62, z-.3)), ((15.4, 15.62, 3.0), (14.5, 15.62, z-.3)))]
    salt.boards(x0, x1, y0, y1, z, 'y', 17, 5, .62); [bar(DK.on(1.), a, b, .06, .16) for a, b in (((x0, y0, z-.06), (x1, y0, z-.06)), ((x1, y0, z-.06), (x1, y1, z-.06)))]
    F_ = ((RU, OLDL, RU, RU2, RU, OLDL, RU, DK2), (OLDL, RU, OLDL, RU, OLDL, OLDL, RU, OLDL), (RU, RU2, OLDL, RU, RU, OLDL, RU2, RU)); e0 = z+.10; h = 1.02
    with here(c.x, c.y): spun([(z, RT+.06), (e0, RT+.06), (e0, RT)], DK, 40)
    for j in range(3): ring_plates(c, RT, e0+h*j, e0+h*(j+1), 8, F_[j], 60+j, .22*j)
    for q in (e0+.05, e0+h, e0+2*h, e0+3*h-.03): ring_of((c.x, c.y, q), 'Z', RT, .13, .05, DK2, 40, 1.2)
    zt = e0+3*h; ztop = zt+.72
    for i in range(12): a0, a1 = math.tau*i/12, math.tau*(i+1)/12; am = (a0+a1)/2; f = RU if i % 4 else RU2; [wall4([c+polar(RT+.08, p, zt), c+polar(RT+.08, q, zt), c+polar(.40, q, ztop), c+polar(.40, p, ztop)], f, 90+i, c+UP*(zt-1), .5) for p, q in (((a0, am), (am, a1)) if near() else ((a0, a1),))]; near() and row(c+polar(RT, a0, zt+.05), c+polar(.45, a0, ztop), 9, UP, .05, DK2)
    with here(c.x, c.y): spun([(ztop-.04, .46), (ztop+.10, .46), (ztop+.10, .40), (ztop+.17, .40), (ztop+.22, 0)], RU, 22, 3); spun([(zt-.02, RT+.04), (zt-.02, RT+.10), (zt+.03, RT+.10)], DK2, 40)
    far() or line_pipe([(c.x+1.0, c.y+1.2, zt+.3), (c.x+1.0, c.y+1.2, zt+.72), (c.x+1.35, c.y+1.6, zt+.72), (c.x+1.35, c.y+1.6, zt+.5)], .07, OLDG, 8, .15)
    y = 20.24
    for s in (-1, 1): rail_((c.x+s*.24, y, T), (c.x+s*.24, y, zt+.75), .07, .06, DK2, 1.2)
    far() or [rod(DK2.on(1.4), (c.x-.24, y, q), (c.x+.24, y, q), .04) for q in (T+.3*i for i in range(1, 25 if near() else 0))]; far() or [bar(DK2.on(1.), (c.x+s*.24, y, q), (c.x+s*.24, y1-.02 if q < 5 else c.y+RT-.02, q), .045) for s in (-1, 1) for q in (z-.05, 5.9, 7.1)]
    [bar(DK2.on(1.2), (c.x+s*.24, y, zt+.72), (c.x+s*.24, y-.65, zt+.22), .05) for s in (-1, 1)] if not far() else None
    line_pipe([(19.996, 17., .65), (18.25, 17., .65), (18.25, 17., z+.12)], .16, DK2, 12, .32); ring_of((19.94, 17., .65), 'X', .16, .10, .09, RU, 14); ring_of((18.25, 17., 2.3), 'Z', .16, .10, .07, RU, 14); bx(19.15, 19.35, 16.87, 17.13, T, .50, DK, 1)
def water1():
    """One pipe from the tank along the stands, with a tap and a spray bar for each."""
    y, z = 12.24, 4.52; line_pipe([(14.62, 17.0, z), (12.20, 17.0, z), (12.20, y, z)], .12, DK2, 10, .3, 1.15); line_pipe([(3.35, y, z), (18.35, y, z)], .12, DK2, 10, None, 1.15); [spun_at((x, y, z), (s, 0, 0), [(0, .11), (0, .16), (.10, .16), (.12, 0)], RU, 12) for x, s in ((3.4, -1), (18.3, 1))]
    far() or [ring_of((x, y, z), 'X', .12, .09, .06, RU, 12) for x in (5.0, 6.6, 9.0, 11.3, 13.0, 15.4)]; [ring_of(p, d, .12, .09, .06, RU, 12) for p, d in (((12.2, 14.2, z), 'Y'), ((14.0, 17., z), 'X'))]
    for i, x in enumerate(LX):
        far() or line_pipe([(x, y, z), (x, y, 3.05)], .055, DK2, 8, None, 1.2); far() or line_pipe([(x-.62, y, 3.05), (x+.62, y, 3.05)], .05, DK2, 8, None, 1.1); far() or ring_of((x, y, 3.72), 'Z', .055, .16, .05, RU, 10); near() and wheel_side((x, y-.16, 3.72), .11, RU2)
        for s in (-1, 1): bar(DK.on(1.1), (x+s*.95, YS-1.0, 3.20), (x+s*.95, y, z-.14), .07, .09)
        near() and [spun_at((x+q, y+.02, 3.02), (0, .75, -1), [(0, .02), (.10, .035), (.10, 0)], RU, 6) for q in (-.45, -.15, .15, .45)]
def wheel_side(p, R_, f): torus_(p, 'Y', R_, .018, f, 12, 4); m = f.on(1.); [rod(m, V(p)+V((R_*math.cos(a), 0, R_*math.sin(a))), V(p)-V((R_*math.cos(a), 0, R_*math.sin(a))), .025) for a in (.4, .4+math.pi/2)]; rod(m, p, V(p)+V((0, .24, 0)), .03)
def cabin1():
    """The rollers' cabin between the two front turns, patched from sheets, on four legs."""
    x0, x1, y0, y1, z0, zw, z1 = 8.10, 9.90, 8.10, 9.95, 2.70, 3.62, 4.62; c = V((9., 9., 3.3))
    for x in (8.42, 9.58):
        for y in (8.24, 9.80): bar(RU.on(1.), (x, y, T), (x, y, z0), .13); far() or bx(x-.15, x+.15, y-.15, y+.15, T, T+.07, DK, 1)
    far() or [bar(DK2.on(1.1), a, b, .07) for a, b in (((8.42, 8.24, 1.2), (9.58, 8.24, 2.55)), ((9.58, 8.24, 1.2), (9.58, 9.80, 2.55)), ((9.58, 8.24, 1.2), (8.42, 8.24, 2.55)))]; bx(x0, x1, y0, y1, z0-.10, z0, DK, 3, '')
    W_ = (((x0, y0), (x1, y0), (RU, TINP, OLDG)), ((x1, y0), (x1, y1), (OLDL, RU, TINP)), ((x1, y1), (x0, y1), (RU, None, TINP)), ((x0, y1), (x0, y0), (TINP, OLDL, RU)))
    for j, (a, b, fs) in enumerate(W_):
        a, b = V((*a, 0)), V((*b, 0))
        for i, f in enumerate(fs):
            u, w = a.lerp(b, i/3), a.lerp(b, (i+1)/3)
            if f: wall4((u+UP*z0, w+UP*z0, w+UP*zw, u+UP*zw), f, 30+j*4+i, c, .8); wall4((w+UP*z0, u+UP*z0, u+UP*zw, w+UP*zw), DK3, 1, None, .1)
        d = (b-a).normalized(); o = V((d.y, -d.x, 0)); m = DK2.on(1.1)
        for i in range(4 if not far() else 2): p = a.lerp(b, i/3 if not far() else i); p.z = 0; bar(m, p+UP*(zw if 0 < i < 3 else z0), p+UP*z1, .07 if 0 < i < 3 else .10)
        [bar(m, a+UP*z, b+UP*z, .09, .08) for z in (z0+.03, zw, z1)]; near() and row(a+o*.006+UP*(zw-.10), b+o*.006+UP*(zw-.10), 9, o, .04, RU2); pane((a+UP*zw, b+UP*zw, b+UP*z1, a+UP*z1), (.10+.2*j, .16, .12))
    tint(.05); faces(BLACK, [(x0, y0, z0+.02), (x1, y0, z0+.02), (x1, y1, z0+.02), (x0, y1, z0+.02)], [(0, 1, 2, 3)]); far() or (bx(8.35, 9.65, 8.35, 8.75, z0+.02, zw+.02, OLDG, 6), [bar(DK2.on(1.5), (x, 8.6, zw), (x+.04, 8.7, zw+.34), .035) for x in (8.6, 8.85, 9.1, 9.35)], bx(8.8, 9.2, 9.2, 9.5, z0+.02, z0+.5, DK2, 3))
    P_ = [(x0-.18, y0-.22), (x1+.18, y0-.22), (x1+.18, y1+.16), (x0-.18, y1+.16)]; m0, m1 = V((x0-.18, 9.0, z1+.36)), V((x1+.18, 9.0, z1+.36))
    for s, a, b in ((-1, P_[0], P_[1]), (1, P_[3], P_[2])):
        for k in range(lod(4, 2, 1)): n = lod(4, 2, 1); p, q = V((*a, z1+.06)), V((*b, z1+.06)); Q = [p.lerp(q, k/n), p.lerp(q, (k+1)/n), m0.lerp(m1, (k+1)/n), m0.lerp(m1, k/n)]; wall4(Q, (RU, RU2, RU, DK2)[(k+(s > 0)*2) % 4], 100+k+4*(s > 0), V((9., 9., z1-1)), .8); near() and row(Q[0], Q[3], 6, UP, .045, DK2)
        bar(DK2.on(1.1), V((*a, z1+.05)), V((*b, z1+.05)), .07)
    for x, a in ((x0-.18, -1), (x1+.18, 1)): faces(PLATE, [V((x, P_[0][1], z1+.05)), V((x, P_[3][1], z1+.05)), V((x, 9., z1+.35))], [(0, 1, 2)[::a]], False, [RU.base]*3)
    tint(.04); faces(BLACK, [(P_[0][0], P_[0][1], z1+.045), (P_[1][0], P_[0][1], z1+.045), (P_[1][0], P_[3][1], z1+.045), (P_[0][0], P_[3][1], z1+.045)], [(3, 2, 1, 0)]); bar(DK.on(1.1), m0, m1, .10, .05)
    far() or ([rail_((9.+s*.22, 10.14, T), (9.+s*.22, 10.14, z0+.95), .055, None, DK2, 1.2) for s in (-1, 1)], [rod(DK2.on(1.5), (8.78, 10.14, z), (9.22, 10.14, z), .035) for z in (T+.29*i for i in range(1, lod(9, 0, 0)))], [bar(DK2.on(1.1), (9.+s*.22, 10.14, z0-.06), (9.+s*.22, y1-.05, z0-.06), .05) for s in (-1, 1)])
def pump1():
    """In the first front turn: a pump on brick that lifts the used water from the drain back into the pipe."""
    x = 5.80; brick(x-.55, x+.55, 9.25, 11.55, T, .48, 91); spun_at((x, 9.42, .98), 'Y', [(0, 0), (0, .30), (.05, .38), (.22, .38), (.22, .34), (.95, .34), (.95, .38), (1.05, .38), (1.12, .2), (1.12, .05)], OLDL, 22, 4); far() or [bar(OLDL.on(.7), (x+.355*math.cos(a), 9.7, .98+.355*math.sin(a)), (x+.355*math.cos(a), 10.32, .98+.355*math.sin(a)), .05, .03) for a in (math.tau*i/10 for i in range(10))]
    bx(x-.30, x+.30, 9.6, 10.35, .48, .64, DK, 3); steel_at((x, 10.5, .98), 'Y', [(0, .06), (.35, .06)], .8, 8); spun_at((x, 10.80, .98), 'Y', [(0, .05), (0, .42), (.08, .50), (.30, .50), (.38, .42), (.38, 0)], DK2, 24, 5, 1.2); bx(x-.22, x+.22, 10.85, 11.12, .48, .7, DK, 3)
    line_pipe([(x+.38, 10.99, 1.10), (x+.38, 10.99, 4.0), (x+.38, 12.24, 4.0), (x+.38, 12.24, 4.45)], .10, DK2, 10, .22, 1.2); line_pipe([(x, 11.16, .98), (x, 11.93, .98), (x, 11.93, .20)], .11, DK2, 10, .2, 1.2); far() or [ring_of(p, d, .10, .07, .06, RU, 12) for p, d in (((x+.38, 10.99, 1.7), 'Z'), ((x+.38, 10.99, 3.2), 'Z'), ((x, 11.3, .98), 'Y'))]
    far() or [spun_at((x-.35, 8.98, T), 'Z', [(0, .16), (.42, .16), (.46, .10), (.46, 0)], RU, 12)]
def hearth1():
    """In the second front turn: a brick hearth for tongs and tools, its smoke leaves freely under a small iron roof."""
    x0, x1, y0, y1 = 11.50, 12.90, 9.35, 11.25; brick(x0, x1, y0, y1, T, .84, 95); bx(x0-.04, x1+.04, y0-.04, y1+.04, .84, .92, DK, 4, 'B'); glow([V((x0+.18, y0+.2, .935)), V((x1-.18, y0+.2, .935)), V((x1-.18, y1-.2, .935)), V((x0+.18, y1-.2, .935))], 5, .9, True); e = random.Random(5)
    for i in range(lod(26, 10, 0)): p = V((e.uniform(x0+.25, x1-.25), e.uniform(y0+.27, y1-.27), .95)); a = e.uniform(0, 3); s = e.uniform(.05, .11); Q = [p+polar(s, a+math.tau*j/4, 0) for j in range(4)]+[p+UP*s]; m = DK3.on(e.uniform(.6, 1.6)); faces(m, Q, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    z0, z1 = 2.15, 2.85; A_ = [V((x, y, z0)) for x, y in ((x0-.1, y0-.1), (x1+.1, y0-.1), (x1+.1, y1+.1), (x0-.1, y1+.1))]; m_ = V(((x0+x1)/2, (y0+y1)/2, 0)); B_ = [m_+V((i*.20, j*.28, z1)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): j = (i+1) % 4; wall4((A_[i], A_[j], B_[j], B_[i]), RU if i % 2 else DK2, 110+i, m_+UP*z0, .8); wall4((A_[j]-UP*.03, A_[i]-UP*.03, B_[i]-UP*.03, B_[j]-UP*.03), DK3, 1, None, .1); bar(DK.on(1.1), A_[i], A_[j], .06); far() or rod(DK2.on(1.2), A_[i], B_[i], .045)
    [bar(DK2.on(1.1), (x, y, .9), (x, y, z0+.16), .07) for x in (x0+.04, x1-.04) for y in (y0+.04, y1-.04)]; far() or ([bar(DK.on(1.), m_+V((i*.17, 0, z1-.03)), m_+V((i*.17, 0, z1+.22)), .04) for i in (-1, 1)], bx(m_.x-.36, m_.x+.36, m_.y-.42, m_.y+.42, z1+.21, z1+.25, RU2, 5, ''))
    if near(): [bar(DK2.on(1.6), (x0+.35+.2*i, y0-.40, .60+.0*i), (x0+.45+.2*i, y0+.55, 1.02), .035) for i in range(3)]; bx(x0+.2, x1-.2, y0-.42, y0-.34, .50, .57, DK, 1, ''); [bar(DK.on(1.), (x, y0-.38, T), (x, y0-.38, .52), .06) for x in (x0+.25, x1-.25)]
def spares1():
    """Spare rolls on timber behind the first two lanes, old bars at the west edge, drums between the lanes."""
    for y in (15.7, 17.1): timber(5.03, 6.24, y-.10, y+.10, T, .34, 'x')
    for i, x in enumerate((5.33, 5.97)):
        steel_at((x, 15.1, .34+.30), 'Y', [(0, 0), (0, .13), (.45, .13), (.45, .30), (1.95, .30), (1.95, .13), (2.4, .13), (2.4, 0)], .55+.1*i, 20); far() or [spun_at((x, y, .64), 'Y', [(0, .305), (0, .315), (.05, .315), (.05, .305)], RU, 20) for y in (15.9, 16.5)]
    for y in (7.7, 8.7): timber(.45, 2.0, y-.08, y+.08, T, .28, 'x')
    e = random.Random(12)
    for i in range(lod(9, 6, 3)): x, z = (.62+.26*(i % 5), .37) if i < 5 else (.75+.26*(i-5), .575); f = (DK2, RU, DK, OLDL, RU2)[i % 5]; spun_at((x, 7.25+e.uniform(-.1, .15), z), 'Y', [(0, 0), (0, .115), (1.75, .115), (1.75, 0)], f, 10, i, 1.2)
    for x, y, f in ((12.28, 15.9, RU), (12.62, 16.55, OLDL), (12.05, 16.7, DK2)): spun_at((x, y, T), 'Z', [(0, .27), (.27, .27), (.27, .285), (.31, .285), (.31, .27), (.58, .27), (.58, .285), (.62, .285), (.62, .27), (.85, .27), (.85, .24), (.82, .24), (.82, 0)], f, 18, round(x*3))
def lathe1():
    """At the back an old lathe on brick that turns worn rolls true again."""
    y = 22.25; brick(10.9, 19.5, y-.88, y+.88, T, .42, 120); bx(11.0, 19.4, y-.62, y+.62, .42, 1.02, DK2, 9, 'B', .7); [bar(DK.on(1.8), (11.1, y+s*.45, 1.05), (17.4, y+s*.45, 1.05), .16, .08) for s in (-1, 1)]
    body(17.45, 19.42, y-.98, y+.98, .12, [(1.0, 0), (3.05, 0), (3.35, .20)], OLDG, 122, (), True, .7); body(11.05, 12.0, y-.70, y+.70, .10, [(1.08, 0), (2.42, 0), (2.62, .16)], DK2, 123, (), True, .7)
    far() or [bx(17.42, 19.45, y-1.01, y+1.01, z, z+.08, DK2, 2, '') for z in (1.12, 2.72)]; spun_at((18.45, y-.98, 2.05), (0, -1, 0), [(0, .36), (.08, .36), (.10, .30), (.10, .12), (.22, .12), (.22, 0)], DK2, 18); far() or bx(17.9, 18.7, y-.28, y+.28, 3.35, 3.47, DK2, 2); near() and torus_((18.3, y, 3.60), 'Y', .15, .035, DK2, 14, 5)
    steel_at((12.0, y, 1.95), 'X', [(0, .12), (.35, .12), (.35, .20), (.9, .20), (.9, .55), (2.6, .55), (2.62, .42), (2.8, .42), (2.82, .55), (4.4, .55), (4.4, .20), (4.95, .20), (4.95, .62), (5.45, .62)], .62, 30); near() and [box(DK2.on(1.2), (16.86, y+.44*math.cos(a), 1.95+.44*math.sin(a)), (.30, .16, .16)) for a in (0, math.pi/2, math.pi, 3*math.pi/2)]
    bx(14.1, 15.2, y-1.02, y-.42, 1.02, 1.62, RU, 124); bar(DK.on(1.8), (14.65, y-.5, 1.66), (14.65, y-.50, 1.80), .3, .3); far() or steel_at((14.65, y-.78, 1.95), 'Y', [(0, .05), (.3, .05)], .8, 8); near() and wheel_side((14.65, y-1.20, 1.35), .20, DK2); near() and [spun_at((15.6+.4*i, y-.72, T), 'Z', [(0, .13), (.36, .13), (.36, 0)], OLDL if i else RU, 10) for i in range(2)]
AX = (2.95, 8.40, 13.70, 19.30)
def arc_pts(a, b, n): return [(YS+.05-a*math.cos(math.pi*i/n), .90+(b-.90)*math.sin(math.pi*i/n)**.8) for i in range(n+1)]
def arches1():
    """Four lattice arches from a scrapped hall on brick feet, tied by long rods; between them hangs the crane's girder."""
    n = lod(18, 14, 10); O, I = arc_pts(6.95, 9.10, n), arc_pts(6.40, 8.55, n)
    for x in AX:
        if far():
            for L, w in ((O, .20), (I, .14)): [rod(DK2.on(1.15), (x, *a), (x, *b), w, .12) for a, b in zip(L, L[1:])]
        else:
            for q in (-.13, .13): [bar(DK2.on(1.1 if q > 0 else .95), (x+q, *a), (x+q, *b), .075, .11) for L in (O, I) for a, b in zip(L, L[1:])]
            [rod(DK2.on(.95), (x, *(O if i % 2 else I)[i]), (x, *(I if i % 2 else O)[i+1]), .07, .05) for i in range(n)]; [rod(DK2.on(1.2), (x, *a), (x, *b), .23, .05) for a, b in zip(O, I)]; [bar(DK2.on(1.3), (x-.19, *a), (x+.19, *a), .06, .05) for a in O[1:-1]] if near() else None
        for y in (O[0][0]+.27, O[-1][0]-.27): y_ = min(y, 20.39); brick(x-.40 if x < 19 else x-.42, x+.40, y_-.35, y_+.35, T, .80, round(x*3+y)); tint(.55); block(x-.45, x+.45, y_-.40, y_+.40, .80, .92, CON)
    P_ = arc_pts(6.95, 9.10, 18)
    for k, x1 in ((3, 19.6), (5, 19.6), (7, 19.6), (9, 19.6), (12, 14.0), (15, 14.0)): y, z = P_[k]; rod(DK2.on(1.25), (2.65, y, z+.09), (x1, y, z+.09), .075)
    z0, z1 = 6.55, 7.15; f = YEL1; X0, X1 = 2.55, 19.62; k = lod(20, 12, 8)
    for q in (-.32, .32):
        [rod(f.on(1.), (X0, YS+q, z), (X1, YS+q, z), .10, .11) for z in (z0, z1)]; [rod(f.on(.9), (X0+(X1-X0)*i/k, YS+q, z0 if i % 2 else z1), (X0+(X1-X0)*(i+1)/k, YS+q, z1 if i % 2 else z0), .055 if not far() else .10) for i in range(k)]
    far() or [rod(f.on(.85), (X0+(X1-X0)*i/10, YS-.32, z), (X0+(X1-X0)*i/10, YS+.32, z), .06) for i in range(11) for z in (z0, z1)]; far() or [bar(f.on(.95), (x, YS+q, z0-.05), (x, YS+q, z1+.05), .12, .10) for x in (X0+.05, X1-.05) for q in (-.32, .32)]
    for x in AX: [bar(DK2.on(1.1), (x, YS+q, z1+.05), (x, YS+q*.6, 8.58), .06) for q in (-.32, .32)]+[bar(DK2.on(1.1), (x-.17, YS+q*.6, 8.57), (x+.17, YS+q*.6, 8.57), .08) for q in (-.32, .32)] if not far() else bar(DK2.on(1.1), (x, YS, z1), (x, YS, 8.55), .12)
def trolley(x, f, z, low, m2=None):
    """The crane's trolley below its girder, with a rope drum, its motor and the hook block."""
    bx(x-.52, x+.52, YS-.46, YS+.46, z-.42, z-.06, f, 7, '', .6); far() or [bx(x+q-.05, x+q+.05, YS+s*.40-.05, YS+s*.40+.05, z-.08, z+.10, DK2 if G == 1 else coat(GUN), 1, '') for q in (-.4, .4) for s in (-1, 1)]; spun_at((x-.34, YS-.47, z-.24), 'Y', [(-.02, 0), (-.02, .13), (.0, .13)], RU if G == 1 else coat(GUN), 12) if near() else None
    m = coat('2e2d2b'); [rod(m.on(1.), (x+s*.09, YS, z-.40), (x+s*.07, YS, low+.40), lod(.026, .045, .09)) for s in lod((-1, 1), (-1, 1), (0,))]; body(x-.17, x+.17, YS-.12, YS+.12, .05, [(low, .05), (low+.10, 0), (low+.40, 0), (low+.48, .05)], f, 8, (), True, .6); far() or bx(x-.13, x+.13, YS-.08, YS+.08, low-.015, low+.03, f, 1, '') or spun_at((x, YS-.13, low+.26), 'Y', [(0, 0), (0, .13), (.26, .13), (.26, 0)], DK2 if G == 1 else coat(GUN), 12)
    if not far(): q = [V((x, YS, low+.03)), V((x, YS, low-.12)), V((x+.09, YS, low-.20)), V((x+.05, YS, low-.32)), V((x-.06, YS, low-.32)), V((x-.10, YS, low-.24))]; [rod((DK2 if G == 1 else coat(GUN)).on(1.4), a, b, .055) for a, b in zip(q, q[1:])]
def trolley1(): trolley(9.9, YEL1, 6.50, 5.10)
def shear1():
    """The shear over the last lane: a heavy yoke, a crank shaft with a toothed wheel, a motor from somewhere else."""
    x, y, H = LX[4], SHEARY, 3.10
    for s in (-1, 1): bx(*sorted((x+s*.88, x+s*1.28)), y-.42, y+.42, T, H, DK2 if s < 0 else RU, 130+s, 'B', .8); far() or [bx(*sorted((x+s*.85, x+s*1.31)), y-.45, y+.45, z, z+.09, DK, 1, '') for z in (.30, 1.4)]; near() and row((x+s*1.0, y-.425, .5), (x+s*1.0, y-.425, H-.7), 8, (0, -1, 0), .05, RU); near() and row((x+1.285, y+s*.3, .5), (x+1.285, y+s*.3, H-.7), 8, (1, 0, 0), .05, DK2)
    bx(x-1.38, x+1.38, y-.47, y+.47, H-.62, H, DK2, 133, '', .8); near() and [row((x-1.3, y-.475, z), (x+1.3, y-.475, z), 14, (0, -1, 0), .055, RU) for z in (H-.52, H-.10)]
    for q in (-1.05, .42): body(x+q-.13, x+q+.13, y-.26, y+.26, .04, [(H, 0), (H+.55, 0), (H+.72, .08)], DK, 134, (), True)
    for s in (-1, 1): bx(x+s*.80-.05, x+s*.80+.05, y-.14, y+.14, 1.30, H-.60, DK, 1, '')
    z = fall(y); Q = [V(p) for p in ((x+.80, y-.62, z+.02), (x+.80, y+.0-.45, z+.02), (18.62, 5.60, z-.12), (18.62, 5.12, z-.12))]; m = RU.on(1.2); far() or [faces(m, Q, [f]) for f in ((0, 1, 2, 3), (3, 2, 1, 0))]; far() or [bar(DK2.on(1.1), Q[0]+UP*.05, Q[3]+UP*.05, .04, .12), bar(DK2.on(1.1), Q[1]+UP*.05, Q[2]+UP*.05, .04, .12)]
    steel_at((x-1.18, y, H+.42), 'X', [(0, .09), (1.60, .09)], .8, 14)
def shearwheel1():
    """The crank shaft's toothed wheel, east of the yoke. Local z runs east."""
    gear(.60, .74, .10, 24, -.09, .09, 0, 'a49c94', 'dcd4c8', PLATE); spun([(-.16, .09), (-.16, .17), (.16, .17), (.16, 0)], DK2, 14, 1, 1.3, False); spun([(-.62, .085), (-.14, .085)], DK, 12, 1, 2.2, False); near() and [spun_at((.36*math.cos(a), .36*math.sin(a), -.092), 'Z', [(0, .12), (.184, .12)], DK3, 10, 1, .5) for a in (math.tau*i/5 for i in range(5))]
def blade(f, w=.74):
    """The blade with its two guide rods, drawn round the middle of its edge."""
    tint(.9); Q = [(-w, 0), (w, .05), (w, .42), (-w, .42)]; steel = lambda k: tint(k, STEEL)
    steel(.75); prism_y = lambda L, y0, y1, m: faces(m, [V((a, y, b)) for y in (y0, y1) for a, b in L], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); prism_y(Q, -.05, .05, STAINLESS); bx(-w-.02, w+.02, -.13, .13, .36, .78, f, 6, '', .6); far() or [steel_at((q, 0, .74), 'Z', [(0, .06), (1.10, .06)], .9, 8) for q in (-.45, .45)]
def bin1(): skip_(18.45, 19.88, 4.05, 5.72, .80, RU, DK2, 140)
def rack1(): rack(DK, DK2, DK2); carrier_drive(DK2, TEAL)
def pushers1(): pusher_base(DK2, DK)
def drain1():
    """A covered channel in the floor takes the cooling water; the pump draws from it, the rest leaves through a grate at the east edge."""
    tint(.10); block(3.5, 19.7, 11.80, 12.06, T, T+.012, CON); m = DK2.on(1.4)
    if near(): [box(m, (3.6+.16*i, 11.93, T+.018), (.05, .26, .014)) for i in range(100)]
    [rod(DK2.on(1.2), (3.5, y, T+.018), (19.7, y, T+.018), .05, .03) for y in (11.78, 12.08)]
def moving1():
    X = (1, 0, 0); out = [('RollingWheel', tuple(WHEEL), X, flywheel1), ('RollingPulley', tuple(PUL), X, pulley1)]+[(f'RollingShaft{k}', (0, YS, z), X, shafts1(j)) for j, (k, z) in enumerate(zip(('Low', 'Mid', 'Top'), Z1))]
    return out+[('RollingShearWheel', (LX[4]+1.14-.06+.06, SHEARY, 3.10+.42), X, shearwheel1), ('RollingBlade', (LX[4], SHEARY, fall(SHEARY)+.44), None, lambda: blade(DK2)), ('RollingPusher', (17.60, 0, 0), None, lambda: pusher(DK2, RU)), ('RollingCarrier', (0, 0, 0), None, lambda: carrier(DK2)), ('RollingLift', (0, 0, 0), None, lambda: lowering(DK2))]
def grade1():
    draws = [yard1, table1, stands1, belt1, drive1, tunnel1, hood1, tank1, water1, cabin1, pump1, hearth1, spares1, lathe1, arches1, trolley1, shear1, bin1, rack1, pushers1, drain1]
    marks = {'Port_casting_in': (9., 24., EDGE), 'Port_goods_out': (17., 0, EDGE), 'Port_mechanical_in': (0, 21., 1.05), 'Port_water_in': (20., 17., .65)}
    return draws, moving1(), marks


# ------------------------------------------------------------------ grades 2 and 3: parts they share
OFF = {2: '9c9586', 3: '9d998e'}
def off(v=1.): return coat(OFF[max(2, G)], v)
def gun(v=1.): return coat(GUN, v)
def shell_(x0, x1, y0, y1, cut, levels, seed=1, skip=(), v=1., foot=.32, **k):
    """A pale casing on a dark foot: plates with a few stains at grade 2, bevelled composite at grade 3."""
    z0 = levels[0][0]
    if foot: case(x0-.03, x1+.03, y0-.03, y1+.03, cut, [(z0, 0), (z0+foot, 0)], GUN, seed+50, .9)
    if G == 2: return case(x0, x1, y0, y1, cut, [(z0+(foot or 0), levels[0][1]), *levels[1:]], OFF[2], seed, v, skip, **k)
    soft(x0, x1, y0, y1, cut, [(z0+(foot or 0), levels[0][1]), *levels[1:]], COAT, OFF[3], v, (1.9, 1.5, .5, .04), c=.09, seed=seed); return [gran.outline(x0, x1, y0, y1, cut, z, i) for z, i in levels]
def vent(p, q, z0, z1, n):
    """A louvre; far away one dark plate in its place, so that big walls do not lose their rhythm."""
    if not far(): return louvre(p, q, z0, z1, n)
    p, q = V((*p, 0)), V((*q, 0)); o = (q-p).cross(UP).normalized()*.012; faces(COAT, [p+o+UP*z0, q+o+UP*z0, q+o+UP*z1, p+o+UP*z1], [(0, 1, 2, 3)], False, [lin(SLATE, .7)]*4)
DUCT = ((0., .80), (.16, .62), (.32, .92), (.40, 1.45), (.49, 1.20), (.62, .70), (.82, .78))
def duct_(pts, s, seed=1, every=1.45, ribs=False, start=True, end=True):
    """A square duct of stainless sheet with dark flanges."""
    pts = [V(p) for p in pts]; n = len(pts)-1; base = lin(STEEL, 1.85); e = random.Random(seed)
    def sheet(a, b, v):
        x, y, z = g.frame(a, b); p = [q+x*i*s/2+z*j*s/2 for q in (a, b) for i, j in SQUARE]; [rain.steel_face(STAINLESS, [p[i] for i in f], [c*v for c in base], along=7*a.x+5*a.y+3*a.z, table=DUCT) for f in g.CUBE]
        if ribs and near():
            k = max(1, round((b-a).length/.24)); tint(.95, STEEL)
            for i in range(1, k): c = a.lerp(b, i/k); Q = [c+x*i_*(s/2+.004)+z*j_*(s/2+.004) for i_, j_ in SQUARE]; [rod(STAINLESS, u, w, .03) for u, w in zip(Q, Q[1:]+Q[:1])]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        u = (q-p).normalized(); a = p+u*(s/2 if i else 0); b = q-u*(s/2 if i < n-1 else 0); L = (b-a).length
        if i < n-1: sheet(q-u*s/2, q+u*s/2, 1.)
        if L < .05: continue
        k = max(1, round(L/every)); [sheet(a.lerp(b, j/k), a.lerp(b, (j+1)/k), e.uniform(.88, 1.1)) for j in range(k)]
        for j in range(k+1):
            if (j == 0 and i == 0 and not start) or (j == k and i == n-1 and not end): continue
            c = a.lerp(b, j/k); c = c+u*(.05 if j == 0 and i == 0 else -.05 if j == k and i == n-1 else 0); rod_ends(gun(1.1), c-u*.045, c+u*.045, s+.13)
def rod_ends(f, a, b, w): kit_box(f, a, b, w)
def kit_box(f, a, b, w): x, y, z = g.frame(a, b); g.hexa(f.on(1.), [q+x*i*w/2+z*j*w/2 for q in (a, b) for i, j in SQUARE])
def outlet(seed=5):
    """The duct's open end at the west edge, where an Exhaust docks: a dark flange, darkness behind it."""
    y, z, s = 19., 3.2, .95; m = gun(1.1).on(1.)
    for a, b, c, d in ((-1, 1, .5, .62), (-1, 1, -.62, -.5)): block(.003, .16, y+a*.62*s/.95, y+b*.62*s/.95, z+c, z+d, m)
    for a, b in ((-.62, -.5), (.5, .62)): block(.003, .16, y+a, y+b, z-.5, z+.5, m)
    tint(.05); faces(BLACK, [(.05, y-.5, z-.5), (.05, y+.5, z-.5), (.05, y+.5, z+.5), (.05, y-.5, z+.5)], [(3, 2, 1, 0)]); near() and rivets([((.002+.0, y+a, z+b), (-1, 0, 0), (0, 1, 0)) for a in (-.56, -.2, .2, .56) for b in (-.56, .56)], .001, gun())
def fan_ring(x, y, z, r, foot=True):
    """The fixed part of a roof fan: dark throat, broad ring, guard."""
    with here(x, y, z):
        f = gun(.95); spun([(0, r+.14), (.08, r+.12), (.10, r+.07), (.42, r+.07), (.44, r+.03), (.44, r), (.04, r)], f, 28, 1, 1.05); cover(.04, r, '17191a')
        if near(): m = gun(.8).on(1.); [g.torus(m, (0, 0), .45, r*q, .013, 24, 4) for q in (.35, .68)]; [bar(m, polar(r*.12, a, .45), polar(r+.03, a, .45), .022) for a in (math.tau*i/8 for i in range(8))]; spun([(.42, r*.16), (.49, r*.16), (.49, 0)], f, 10)
        elif not far(): m = gun(.8).on(1.); [bar(m, polar(r+.03, a, .45), polar(r+.03, a+math.pi, .45), .04) for a in (0, math.pi/3, 2*math.pi/3)]
def fan_blades(r):
    """Its blades, drawn round the axis."""
    def draw():
        for i in range(6): a = math.tau*i/6; u, s = polar(1, a), polar(1, a+math.pi/2); tint(.75, STEELP); Q = [u*(r*.16)-s*.10*r+UP*.14, u*(r-.05)-s*.27*r+UP*.11, u*(r-.05)+s*.23*r+UP*(.13+.17*r), u*(r*.16)+s*.10*r+UP*.24]; faces(ZINC, Q, [(0, 1, 2, 3), (3, 2, 1, 0)])
        spun([(.08, r*.20), (.30, r*.20), (.34, r*.12), (.34, 0)], gun(1.2), 12, 1, 1., False)
    return draw
def ribbed_motor(p, d, r, L, hue=TEAL, cap=True, foot=None):
    """A teal motor: a body of upright ribs between a dark flange and a rounded cap."""
    d = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}.get(d, d) if isinstance(d, str) else d
    with spot(p, d):
        n = 14 if near() else 9; line = [(q, math.tau*(i+o)/n) for i in range(n) for o, q in ((-.30, .88*r), (-.18, r*1.04), (.18, r*1.04), (.30, .88*r))] if not far() else [(r, math.tau*i/8) for i in range(8)]; m = len(line); at_ = PLACE[-1].to_3x3(); lit = lambda a: .72+.30*max(-.3, (at_ @ polar(1, a)).normalized().dot(V((.45, -.65, .6)).normalized())); K = [lin(hue, lit(a)*(1.05 if q > r*.95 else .40)) for q, a in line] if not far() else [lin(hue, lit(a)*.85) for q, a in line]
        faces(COAT, [polar(q, a, h) for h in (.10, L) for q, a in line], [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], False, K*2); far() or spun([(0, r*1.18), (.10, r*1.18), (.10, r*.85)], gun(), 18); f = coat(hue); spun([(L-.02, r*.9), (L-.02, r*1.12), (L+.10, r*1.12), (L+.24, r*.80), (L+.28, r*.35), (L+.28, 0)] if cap else [(L, r*1.05), (L+.05, r*1.05), (L+.05, 0)], f, 20, 3, 1.05)
        if not far(): spun([(.10, r*1.10), (.18, r*1.10), (.18, r*.9)], f, 18, 2)
    if near(): p, d = V(p), V(d).normalized(); up = UP if abs(d.z) < .5 else V((1, 0, 0)); q = p+d*L*.45+up*r*1.12; box(coat(hue, .8).on(1.), q, (.26, .20, .16) if abs(d.z) < .5 else (.14, .26, .34))
    if foot is not None: p, d = V(p), V(d).normalized(); c = p+d*L*.5; bx(*(c.x+q*(L*.36 if abs(d.x) > .5 else r*.8) for q in (-1, 1)), *(c.y+q*(r*.8 if abs(d.x) > .5 else L*.36) for q in (-1, 1)), foot, p.z-r*.80, gun(), 3)
def grate(x, y, w=.62, h=.42):
    """A drain."""
    tint(.12); block(x-w/2, x+w/2, y-h/2, y+h/2, T, T+.012, CON); m = gun(1.3).on(1.); Q = [V((x+a*w/2, y+b*h/2, T+.02)) for a, b in SQUARE]; [rod(m, a, b, .05, .03) for a, b in zip(Q, Q[1:]+Q[:1])]; near() and [bar(m, (x-w/2+w*(i+.5)/7, y-h/2, T+.02), (x-w/2+w*(i+.5)/7, y+h/2, T+.02), .03, .02) for i in range(7)]
def deck_(x0, x1, y0, y1, z, legs, gaps_=()):
    """A steel platform over a rear turn, with yellow rails."""
    f = gun(1.05); gran.grating(x0, x1, y0, y1, z); [ibar((x0, y, z-.30), (x1, y, z-.30), .34, .18, f) for y in (y0+.16, y1-.16)]; far() or [ibar((x, y0+.1, z-.2), (x, y1-.1, z-.2), .18, .14, f, .8) for x in (x0+(x1-x0)*(i+.5)/6 for i in range(6))]
    for x, y in legs: bar(f.on(1.), (x, y, T), (x, y, z-.46), .24); far() or bx(x-.24, x+.24, y-.24, y+.24, T, T+.07, f, 2); far() or [bar(f.on(.9), (x, y, z-1.15), (x+s*.62, y, z-.48), .09) for s in (-1, 1) if x0+.3 < x+s*.62 < x1-.3]
    P_ = [(x0+.06, y0+.06, z), (x1-.06, y0+.06, z), (x1-.06, y1-.06, z), (x0+.06, y1-.06, z)]; runs = [P_[3], P_[0], P_[1]]
    if gaps_: (a, b) = gaps_; fence([P_[3], P_[0], P_[1], (x1-.06, a, z)]); fence([(x1-.06, b, z), P_[2], P_[3]])
    else: fence([*P_, P_[0]])
    if not far(): m = coat(YELLOW).on(.75); [rod(m, a, b, .02, .11) for a, b in zip([V(p)+UP*.06 for p in P_], [V(p)+UP*.06 for p in P_[1:]+P_[:1]])]
def cabin23(x0, x1, y0, y1, z0, z1, legs):
    """The rollers' cabin: a pale sill, glass all round, a flat roof."""
    zw = z0+.92; c = V(((x0+x1)/2, (y0+y1)/2, z0+.5)); L = gran.outline(x0, x1, y0, y1, .14 if G == 3 else .05, z0, 0); roof = gun() if G == 2 else coat('7d8183'); f = off(); post_ = f if G == 3 else gun(1.2)
    for i, (p, q) in enumerate(zip(L, L[1:]+L[:1])): p, q = V((*p.xy, 0)), V((*q.xy, 0)); wall4((p+UP*z0, q+UP*z0, q+UP*zw, p+UP*zw), f, 60+i, c); wall4([a+(V((c.x, c.y, a.z))-a).normalized()*.05 for a in (q+UP*z0, p+UP*z0, p+UP*zw, q+UP*zw)], coat('55595a'), 1, None); (q-p).length > .4 and pane((p+UP*zw, q+UP*zw, q+UP*(z1-.28), p+UP*(z1-.28)), (.12+.1*i, .20, .15)); (q-p).length > .4 or pane((p+UP*zw, q+UP*zw, q+UP*(z1-.28), p+UP*(z1-.28)), None); [bar(post_.on(1.), a+UP*zw, a+UP*(z1-.26), .07) for a in ([p, p.lerp(q, .5)] if (q-p).length > 1.2 and not far() else [p])]; [rod(post_.on(.95), p+UP*z, q+UP*z, .09, .07) for z in (zw, z1-.28)]
    faces(COAT, [V((*p.xy, z0+.01)) for p in L], [tuple(range(8)), tuple(range(8))[::-1]], False, [lin(GUN)]*8); (case if G == 2 else lambda *a, **k: soft(*a[:6], COAT, a[6], 1., None, c=.06, seed=2))(x0-.16, x1+.16, y0-.20, y1+.14, .12, [(z1-.28, 0), (z1-.08, 0), (z1, .14)], GUN if G == 2 else '7f8385', 21); faces(COAT, [V((a, b, z1-.275)) for a, b in ((x0-.1, y0-.1), (x1+.1, y0-.1), (x1+.1, y1+.1), (x0-.1, y1+.1))], [(3, 2, 1, 0)], False, [lin(GUN, .5)]*4)
    far() or (bx(x0+.2, x1-.2, y0+.16, y0+.55, z0+.02, zw+.04, gun(1.1), 4), bx(c.x-.22, c.x+.22, c.y+.1, c.y+.5, z0+.02, z0+.55, gun(), 4), bx(c.x-.22, c.x+.22, c.y+.45, c.y+.52, z0+.5, z0+1.1, gun(), 4)); near() and [box(coat(TEAL if i % 2 else 'c9a23a').on(1.2), (x0+.35+.16*i, y0+.35, zw+.06), (.07, .07, .05)) for i in range(6)]
    for x, y in legs: bar(gun(1.1).on(1.), (x, y, T), (x, y, z0), .15); far() or bx(x-.20, x+.20, y-.20, y+.20, T, T+.06, gun(), 1)
    x = c.x; y = y1+.24; ladder((x-.23, y, 0), (x+.23, y, 0), T, z0+1.05, YELLOW, COAT); far() or [bar(coat(YELLOW).on(.9), (x+s*.23, y, z), (x+s*.23, y1-.02, z), .045) for s in (-1, 1) for z in (z0-.04, z0+.75)]
XC = (3.05, 19.35); YC = (10.95, 16.05)
def crane23(z, y, low):
    """A yellow crane with two girders on two portals; its trolley carries a teal motor."""
    f = gun(1.05) if G == 2 else off(.98); w = .30
    for x in XC:
        for y_ in YC: bar(f.on(1.), (x, y_, T), (x, y_, z-.62), w); bx(x-.26, x+.26 if x < 10 else x+.26, y_-.26, y_+.26, T, T+.08, gun(), 3); near() and rivets([((x+a, y_+b, T+.08), UP, (1, 0, 0)) for a in (-.2, .2) for b in (-.2, .2)], .06, gun(1.4))
        if G == 2: ibar((x, YC[0]-.30, z-.42), (x, YC[1]+.12, z-.42), .42, .30, f)
        else: rod_ends(f, V((x, YC[0]-.30, z-.42)), V((x, YC[1]+.12, z-.42)), .40)
        far() or [bar(f.on(.95), (x, a, z-1.75), (x, a+s*1.0, z-.60), .16) for a, s in ((YC[0], 1), (YC[1], -1))]; tint(.75, STEELP); rod(ZINC, (x, YC[0]-.28, z-.18), (x, YC[1]+.10, z-.18), .10, .08)
        bx(x-.20, x+.20, y-1.05, y+1.05, z-.14, z+.18, YEL2(), 8, ''); far() or [spun_at((x-.06, y+s*.82, z-.06), 'X', [(0, 0), (0, .14), (.12, .14), (.12, 0)], gun(), 14) for s in (-1, 1)]
        far() or [bx(x-.16, x+.16, y+s*1.05-.03, y+s*1.05+.03, z-.10, z+.10, gun(), 1, '') for s in (-1, 1)]
    a, b = XC[0]-.12, XC[1]+.12
    for s in (-1, 1): yb = y+s*.60; bx(a, b, yb-.15, yb+.15, z+.16, z+.72, YEL2(), 9+s, '', .2); far() or [rod(YEL2().on(.8), (a, yb+q*.19, h), (b, yb+q*.19, h), .05, .04) for q in (-1, 1) for h in (z+.18, z+.70)]; near() and [bx(x_-.012, x_+.012, yb-.162, yb+.162, z+.20, z+.68, YEL2(), 1, '', .2, .8) for x_ in (a+1.6*i for i in range(1, 10))]
    for x in (a+.06, b-.06): bx(x-.10, x+.10, y-.46, y+.46, z+.20, z+.66, YEL2(), 5, '')
    x = 10.2; bx(x-.62, x+.62, y-.78, y+.78, z+.76, z+.98, YEL2(), 11, '', .3); far() or [spun_at((x+q, y+s*.60, z+.76), 'Y', [(-.05, 0), (-.05, .09), (.05, .09), (.05, 0)], gun(), 10) for q in (-.45, .45) for s in (-1, 1)]; ribbed_motor((x-.42, y+.18, z+1.22), 'X', .21, .62); spun_at((x-.35, y-.38, z+1.16), 'X', [(0, 0), (0, .19), (.75, .19), (.75, 0)], gun(1.2), 16)
    m = coat('2e2d2b'); [rod(m.on(1.), (x+s*.09, y, z+.8), (x+s*.07, y, low+.40), lod(.026, .045, .09)) for s in lod((-1, 1), (-1, 1), (0,))]; body(x-.20, x+.20, y-.14, y+.14, .05, [(low, .05), (low+.10, 0), (low+.46, 0), (low+.55, .05)], YEL2(), 8, (), True, .3)
    if not far(): bx(x-.16, x+.16, y-.10, y+.10, low-.015, low+.03, YEL2(), 1, ''); Q = [V((x, y, low+.03)), V((x, y, low-.12)), V((x+.10, y, low-.22)), V((x+.05, y, low-.36)), V((x-.07, y, low-.36)), V((x-.12, y, low-.26))]; [rod(gun(1.4).on(1.), p, q, .06) for p, q in zip(Q, Q[1:])]; ribbed_motor((XC[0]+.28, y-.86, z+.02), 'X', .13, .36)
    if near(): [wire([V((a+.6+1.45*i+1.45*t/4, y-.80, z+.60-.34*(1-(t/2-1)**2))) for t in range(5)], .014, '222426', .8) for i in range(5)]; rod(gun().on(1.), (a+.3, y-.80, z+.63), (b-.3, y-.80, z+.63), .03)
def YEL2(): return coat('b27c15', 1.)
FX0, FX1, FY0, FY1 = 10.90, 19.60, 20.75, 23.70
def furnace23(zt):
    """The tunnel furnace on the run along the back: cold metal goes in at the east edge and joins the hot ingots at its west mouth."""
    lo, hi, w = 1.02, 2.20, .66; y = YR; cut = .16 if G == 2 else .34; L = [(T, 0), (zt-.42, 0), (zt, .38)]; mid = V((15, y, 2))
    case(FX0-.03, FX1+.03, FY0-.03, FY1+.03, cut, [(T, 0), (.62, 0)], GUN, 75, .9)
    shell_(FX0, FX1, FY0, FY1, cut, [(.62, 0), *L[1:]], 70, ((0, 2), (0, 6)), foot=0) if G == 2 else soft(FX0, FX1, FY0, FY1, cut, [(.62, 0), *L[1:]], COAT, OFF[3], 1., (1.9, 1.5, .5, .04), c=.09, skip=((0, 2), (0, 6)), seed=70)
    a0, a1 = FY0+cut, FY1-cut; hue = OFF[G]
    for x, s in ((FX0, -1), (FX1, 1)):
        for u0, u1, h0, h1 in ((a0, y-w, .62, zt-.42), (y+w, a1, .62, zt-.42), (y-w, y+w, .62, lo), (y-w, y+w, hi, zt-.42)): clad((V((x, u0, h0)), V((x, u1, h0)), V((x, u1, h1)), V((x, u0, h1))), mid, hue, round(u0*9+h0), runs=.1 if G == 2 else 0)
        F0 = [V((x, u, h)) for u, h in ((y-w, lo), (y+w, lo), (y+w, hi), (y-w, hi))]; K = [p-V((s*.9, 0, 0)) for p in F0]; hot_ = s < 0; face_ = lambda Q, k, c: (glow(Q, c, k) if hot_ else faces(BLACK, Q, [(0, 1, 2, 3)], False, [[.12*k]*3]*4)); inn = sum(F0+K, V((0, 0, 0)))/8
        for Q, k, c in [(K, .85, 0)]+[([F0[i], F0[(i+1) % 4], K[(i+1) % 4], K[i]], .6, 3) for i in range(4)]: Q = Q if (Q[1]-Q[0]).cross(Q[2]-Q[0]).dot(inn-Q[0]) > 0 else Q[::-1]; face_(Q, k, c)
        m = gun(1.05); q0, q1 = sorted((x+s*.01, x+s*.15)); [block(q0, q1, *u, *h, m.on(1.)) for u, h in (((y-w-.20, y-w), (T, hi)), ((y+w, y+w+.20), (T, hi)), ((y-w-.20, y+w+.20), (hi, hi+.22)))]; block(q0, q1, y-w, y+w, lo-.18, lo-.02, m.on(.8)); near() and row((x+s*.155, y-w-.1, hi+.11), (x+s*.155, y+w+.1, hi+.11), 7, (s, 0, 0), .05, gun(1.5))
        bx(min(x+s*.13, x+s*.19), max(x+s*.13, x+s*.19), y-w-.05, y+w+.05, hi+.19, hi+1.05, coat(SLATE), 4, ''); far() or [bar(gun().on(1.), (x+s*.10, y+q, hi+.9), (x+s*.10, y+q, hi+1.5), .06) for q in (-.5, .5)]      # its lifted door
    for x in (12.4, 15.25, 18.1):
        z = 1.95; glow([V((x-.24, FY0-.045, z-.27)), V((x+.24, FY0-.045, z-.27)), V((x+.24, FY0-.045, z+.27)), V((x-.24, FY0-.045, z+.27))], 0, 1.); m = gun(1.05).on(1.); [block(x+a, x+b, FY0-.12, FY0, z+c, z+d, m) for a, b, c, d in ((-.42, -.24, -.45, .45), (.24, .42, -.45, .45), (-.24, .24, -.45, -.27), (-.24, .24, .27, .45))]
    # The short tables before both mouths.
    r = gun(1.05)
    for x0, x1 in ((9.72, FX0), (FX1, 19.995)):
        lo_ = lo+.14; [block(x0, x1, y+s*(W2+.01)-.06, y+s*(W2+.01)+.06, lo_-.36, lo_+.08, r.on(1.)) for s in (-1, 1)]
        for x in ((9.62, 10.0, 10.4, 10.78) if x0 < 15 else (19.80,)): steel_at((x, y-W2+.04, lo_-.115), 'Y', [(0, .115), (2*W2-.08, .115)], .8, 12)
        for x in ((9.95, 10.7) if x0 < 15 else ()): [bar(r.on(.9), (x, y+s*.72, T), (x, y+s*.72, lo_-.34), .12) for s in (-1, 1)]
    with placed(Matrix.Translation(V((10.35, y, lo+.15))) @ toward((-1, 0, 0))): piece(0)()
def water23(pts, port, r=.16):
    """A steel pipe from the edge."""
    gran.steel_tube([V(p) for p in pts], r, .4); a = V(pts[0]); d = (V(pts[1])-a).normalized(); ring_of(a+d*.05, d, r, .09, .09, gun(1.2), 18)
def spares23():
    for y in (15.5, 17.2): bx(5.03, 6.24, y-.10, y+.10, T, .34, gun(), 3, '')
    for x in (5.33, 5.95): steel_at((x, 15.0, .64), 'Y', [(0, 0), (0, .12), (.42, .12), (.42, .29), (2.2, .29), (2.2, .12), (2.6, .12), (2.6, 0)], .95, 20)
def mast(x, y, z0, z1):
    """Where the electric cables arrive: a short mast with three insulators."""
    bar(gun().on(1.1), (x, y, z0), (x, y, z1), .12); bar(gun().on(1.1), (x-.50, y, z1-.12), (x+.50, y, z1-.12), .09)
    for s in (-1, 0, 1): spun_at((x+s*.42, y, z1-.08), 'Z', [(0, .05), (.06, .09), (.10, .05), (.16, .09), (.20, .05), (.26, .08), (.30, .02), (.30, 0)], coat('cfcabd'), 10); near() and wire([V((x+s*.42, y, z1+.20)), V((x+s*.32, y+.12, z1-.3)), V((x+s*.10, y+.10, z0+.2)), V((x+s*.08, y+.05, z0))], .016, '222426', .8)
def couplings23(z, r, first):
    """The couplings of one roll in every second stand, between the stand and its motor's gear case, and the bolted end on the other side."""
    def draw():
        for x in LX[first::2]: prism(clover(r*.72, r), x+1.145, x+1.305, coat('8a8f91'), 1., not far()); far() or prism(clover(r*.8, r, 6), x-1.24, x-1.145, coat('6c7173'))
    return draw


# ------------------------------------------------------------------ grade 2: pale paint and dark steel, a motor for every stand
Z2 = (.70, 1.82); R2 = .50
def ground2(): ground([*(((x, YS), 1.9, .30) for x in LX), ((5.8, 8.4), 1.8, .18), ((12.2, 8.4), 1.8, .18), ((17., 6.), 1.8, .3), ((4.3, 1.2), 3., .16), ((12., 3.), 3., .12), ((7.4, 22.), 2.4, .25), ((1.4, 11.), 3., .12)]); scale_bits(130, 6); [grate(*p) for p in ((3.05, 7.0), (7.75, 6.9), (18.9, 9.2), (19.2, 17.8))]
def table2(): table(gun(1.05), gun(), .85)
def stands2():
    G_, D_ = gun(1.05), coat(GUN2)
    for i, x in enumerate(LX):
        for j, s in enumerate((-1, 1)):
            a, b = sorted((x+s*.76, x+s*1.14)); xm = (a+b)/2; q = i*20+j*7; bx(a-.05, b+.05, YS-1.10, YS+1.10, T, .46, G_, q)
            for e in (-1, 1): y0, y1 = sorted((YS+e*.44, YS+e*.96)); bx(a, b, y0, y1, .46, 3.36, off(), q+e, 'BT'); far() or bx(a-.02, b+.02, *sorted((YS+e*.90, YS+e*1.0)), 1.05, 1.35, G_, 1, '')
            case(a-.03, b+.03, YS-1.02, YS+1.02, .10, [(3.30, 0), (3.98, 0), (4.22, .10)], OFF[2], q+3)
            bx(a+.02, b-.02, YS-.45, YS+.45, .46, .50, G_, 2)
            for z in Z2: bx(a+.03, b-.03, YS-.43, YS+.43, z-(.24 if z < 1 else .36), z+.42, D_, q+round(z*3), ''); far() or near() and rivets([((xm+s*.17, YS+u, z+w), (s, 0, 0), (0, 1, 0)) for u in (-.34, .34) for w in (-.16, .30)], .06, gun(1.6))
            steel_at((xm, YS, 2.22), 'Z', [(0, .13), (1.1, .13)], .9, 14); body(xm-.23, xm+.23, YS-.36, YS+.36, .06, [(4.18, 0), (4.62, 0), (4.70, .06)], G_, 8); far() or spun_at((xm, YS-.34, 4.42), (0, -1, 0), [(0, .19), (.34, .19), (.40, .13), (.40, 0)], D_, 14); near() and bx(xm-.12, xm+.12, YS+.10, YS+.34, 4.68, 4.80, D_, 1)
        for e in (-1, 1): bx(x-.78, x+.78, YS+e*.80-.12, YS+e*.80+.12, 2.92, 3.22, G_, i+4, '')
        for k, z in enumerate(Z2):
            R_ = R2; cut = [(.10, R_), (.36, R_), (.38, R_-.13), (.52, R_-.13), (.54, R_-.03), (.60, R_-.03), (.62, R_-.15), (.86, R_-.15), (.88, R_-.03), (.94, R_-.03), (.96, R_-.13), (1.10, R_-.13), (1.12, R_), (1.38, R_)] if near() and i > 1 else [(.10, R_), (1.38, R_)]
            steel_at((x-.74, YS, z), 'X', [(-.12, .24), (.07, .24), (.07, R_-.04), *cut, (1.41, R_-.04), (1.41, .24), (1.60, .24)], 1., 30)
        X = x+1.61; shell_(X-.30, X+.30, YS-.66, YS+.66, .06, [(T, 0), (2.30, 0), (2.44, .07)], 30+i, foot=.30); ribbed_motor((X, YS, 2.44), 'Z', .40, 2.02); near() and [bx(X-.31, X+.31, YS-.68, YS-.655, z, z+.03, gun(), 1, '') for z in (1.2, 1.75)]
WATERY, WATERZ = 15.02, 3.72
def water2():
    """From the tanks to a spray bar behind every stand."""
    r = .11; line_pipe([(12.35, 17.0, 5.55), (12.75, 17.0, 5.55), (12.75, WATERY, 5.55), (12.75, WATERY, WATERZ)], r, 'steel', bend=.28); line_pipe([(3.35, WATERY, WATERZ), (17.75, WATERY, WATERZ)], r, 'steel'); far() or [ring_of((x, WATERY, WATERZ), 'X', r, .08, .06, gun(1.2), 12) for x in (3.38, 5.8, 9.0, 12.2, 15.4, 17.72)]
    for x in LX: far() or (line_pipe([(x, WATERY, WATERZ), (x, 14.62, WATERZ), (x, 14.62, 2.72)], .06, 'steel', bend=.14), line_pipe([(x-.6, 14.62, 2.72), (x+.6, 14.62, 2.72)], .05, 'steel'), [bar(gun().on(1.), (x+s*.95, YS+1.0, 3.62), (x+s*.95, WATERY, WATERZ-.13), .07) for s in (-1, 1)]); near() and spun_at((x, WATERY-.22, WATERZ+.06), 'Z', [(0, .05), (.12, .05), (.12, .10), (.16, .10), (.16, 0)], coat(TEAL), 10)
def deck2():
    """Over both rear turns: two water tanks and the cooler."""
    z = 4.60; deck_(6.25, 18.65, 15.70, 19.95, z, ((6.45, 15.92), (6.45, 19.74), (9.0, 15.92), (12.2, 15.92), (12.2, 19.74), (15.4, 15.92), (18.45, 15.92), (18.45, 19.74)), (17.05, 17.65))
    for y, v in ((17.0, 1.05), (18.75, .98)):
        dr.paint_x((7.2, y, 5.70), [(0, 0), (.04, .34), (.16, .60), (.38, .76), (.50, .78), (4.65, .78), (4.77, .76), (4.99, .60), (5.11, .34), (5.15, 0)], 'c3beb2', v, 34); [spun_at((x, y, 5.70), 'X', [(-.05, .775), (-.05, .81), (.05, .81), (.05, .775)], gun(), 30) for x in (8.2, 9.8, 11.3)]
        for x in (8.2, 11.3): hexa_foot(x, y, z, 5.70, .78)
    far() or (spun_at((9.0, 17.0, 6.46), 'Z', [(0, .26), (.12, .26), (.12, .33), (.20, .33), (.22, 0)], gun(), 16), line_pipe([(9.0, 18.75, 6.45), (9.0, 18.75, 6.75), (9.0, 17.45, 6.75), (9.0, 17.45, 6.35)], .07, 'steel', bend=.18))
    shell_(13.20, 17.80, 16.45, 19.30, .16, [(z, 0), (6.35, 0), (6.62, .16)], 44, foot=.18); [fan_ring(x, 17.87, 6.62, .92) for x in (14.42, 16.58)]
    far() or (louvre((13.5, 16.45), (15.4, 16.45), 4.95, 6.15, 6), louvre((15.6, 16.45), (17.5, 16.45), 4.95, 6.15, 6), louvre((17.80, 16.8), (17.80, 18.6), 4.95, 6.15, 6), louvre((13.20, 18.9), (13.20, 16.8), 4.95, 6.15, 6)); line_pipe([(12.35, 18.75, 5.5), (13.22, 18.75, 5.5)], .12, 'steel'); far() or [ring_of(p, 'X', .12, .07, .06, gun(1.2), 12) for p in ((12.42, 18.75, 5.5), (13.15, 18.75, 5.5))]
    x, y = 18.80, 17.35; ladder((x, y-.24, 0), (x, y+.24, 0), T, z+1.08, YELLOW, COAT); far() or [bar(coat(YELLOW).on(.9), (x, y+s*.24, q), (18.60, y+s*.24, q), .05) for s in (-1, 1) for q in (z-.2, z+1.0)]
def hexa_foot(x, y, z, zc, r): g.hexa(gun().on(1.), [(x+q*.14, y+w*(r*.86), h) for h, w0 in ((z, 1.), (zc-r*.5, 1.)) for q, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def pumps2():
    """In the front turns: cooling-water pumps on pale blocks, driven by teal motors."""
    for k, X in enumerate((5.80, 12.20)):
        shell_(X-.62, X+.62, 9.20, 11.60, .12, [(T, 0), (.86, 0), (.94, .08)], 80+k, foot=.18); ribbed_motor((X, 10.32, 1.32), (0, -1, 0), .26, .78, foot=.94); shell_(X-.40, X+.40, 10.45, 11.25, .10, [(.94, 0), (1.72, 0), (1.82, .08)], 84+k, foot=0); far() or bx(X-.16, X+.16, 10.28, 10.46, 1.16, 1.48, gun(1.2), 1, '')
        gran.steel_tube([V((X+.2, 11.22, 1.45)), V((X+.2, 11.95, 1.45)), V((X+.2, 11.95, .20))], .09, .2); line_pipe([(X-.2, 11.22, 1.45), (X-.2, 12.05, 1.45), (X-.2, 12.05, 3.35)], .08, 'steel', bend=.2); far() or [ring_of((X+q, 11.36, 1.45), 'Y', .09, .06, .06, gun(1.2), 12) for q in (-.2, .2)]
        x0, x1 = (4.05, 7.55) if k == 0 else (10.45, 13.95); line_pipe([(x0, 12.05, 3.35), (x1, 12.05, 3.35)], .08, 'steel'); far() or [(line_pipe([(x, 12.05, 3.35), (x, 12.42, 2.78)], .05, 'steel', bend=.05), line_pipe([(x-.55, 12.42, 2.78), (x+.55, 12.42, 2.78)], .045, 'steel')) for x in (LX[2*k], LX[2*k+1])]
        far() or [bar(gun().on(1.), (x, 12.48, 3.45), (x, 12.05, 3.30), .06) for x in (x0+.95, x1-.95)]
def cabin2(): cabin23(8.15, 9.85, 7.90, 9.70, 2.90, 4.95, ((8.42, 8.1), (9.52, 8.1), (8.42, 9.4), (9.52, 9.4)))
def switch2():
    """The switch house in the west strip, a steel water vessel behind it, the mast for the cables."""
    x0, x1, y0, y1 = .40, 2.66, 7.55, 15.55; shell_(x0, x1, y0, y1, .18, [(T, 0), (3.28, 0), (3.56, .22)], 90)
    for i in range(5): y = 7.95+1.48*i; door((x1, y), (x1, y+1.16), .62, 2.95, SLATE, 100+i); far() or (louvre((x1+.035, y+.18), (x1+.035, y+.98), .85, 1.30, 3), pane_dark(x1+.05, y+.22, y+.94, 2.25, 2.72))
    far() or (louvre((.9, y0), (1.9, y0), 2.2, 2.9, 5), signplate((2.25, y0-.02, 1.7), (0, -1, 0)), signplate((x1+.05, 9.28, 1.9), (1, 0, 0)))
    for i, y in enumerate((8.4, 10.7, 13.0)): bx(.82, 2.22, y, y+.92, 3.54, 3.98, gun(1.05), 110+i); far() or louvre((2.225, y+.10), (2.225, y+.82), 3.62, 3.90, 3)
    mast(1.0, 15.0, 3.54, 5.55)
    x, y, r = 1.55, 17.05, 1.10; [bar(gun(1.05).on(1.), (x+a*.80, y+b*.80, T), (x+a*.80, y+b*.80, 2.35), .16) for a, b in SQUARE]; far() or [bx(x+a*.80-.17, x+a*.80+.17, y+b*.80-.17, y+b*.80+.17, T, T+.06, gun(), 1) for a, b in SQUARE]; bright_up((x, y, 0), [(1.15, .22), (2.1, r), (4.75, r), (5.02, r*.92), (5.25, r*.66), (5.38, .30), (5.62, .30), (5.62, 0)], 40); [ring_of((x, y, z), 'Z', r, .12, .045, gun(1.1), 36) for z in (2.16, 4.72)]
    gran.steel_tube([V((x, y, 1.2)), V((x, y, .55)), V((3.05, y, .55)), V((3.05, y, .16))], .13, .28); far() or line_pipe([(x+.2, y-.2, 5.6), (x+.2, y-.2, 6.05), (2.60, y-.2, 6.05), (2.60, WATERY, 6.05), (2.60, WATERY, WATERZ), (3.4, WATERY, WATERZ)], .08, 'steel', bend=.22)
def pane_dark(x, y0, y1, z0, z1):
    """A small window of dark glass in a door."""
    faces(COAT, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], [(0, 1, 2, 3)], False, [lin('5e6b6e'), lin('39454a'), lin('4c5a5f'), lin('8a999c')])
def oven2():
    furnace23(4.55); x0, x1, y0, y1 = 11.60, 19.10, 21.20, 23.25; shell_(x0, x1, y0, y1, .16, [(4.48, 0), (6.05, 0), (6.30, .18)], 120, foot=.10); [vent((12.0+.92*i, y0), (12.62+.92*i, y0), 4.92, 5.88, 5) for i in range(7)]
    for y in (21.72, 22.72): spun_at((x1-.02, y, 5.35), 'X', [(0, .36), (.34, .36), (.34, .43), (.46, .43), (.46, .30), (.30, .30)], coat(TEAL), 24, 3, 1.05); spun_at((x1+.28, y, 5.35), 'X', [(0, .30), (0, 0)][::-1], gun(.5), 18); near() and [bar(gun().on(1.2), (x1+.43, y+.36*math.cos(a), 5.35+.36*math.sin(a)), (x1+.43, y-.36*math.cos(a), 5.35-.36*math.sin(a)), .03) for a in (0, math.pi/3, 2*math.pi/3)]
def gas2():
    """The blue gas pipe along the furnace, with a branch to every burner; another one comes out of the ground at the zinc bath."""
    f = coat('4b7ea6'); y = 20.42; line_pipe([(19.996, 21., .45), (19.79, 21., .45), (19.79, y, .45), (19.20, y, .45), (19.20, y, 3.05), (11.7, y, 3.05)], .11, f, 10, .16); ring_of((19.94, 21., .45), 'X', .11, .10, .08, gun(1.2), 14); far() or [ring_of(p, d, .11, .07, .05, gun(1.2), 12) for p, d in (((19.20, y, 1.6), 'Z'), ((17., y, 3.05), 'X'), ((13.8, y, 3.05), 'X'))]
    for x in (12.4, 15.25, 18.1): far() or (line_pipe([(x+.62, y, 3.05), (x+.62, y, 1.95), (x+.62, 20.78, 1.95)], .06, f, 8, .14), spun_at((x+.62, y, 2.5), 'Z', [(-.07, .09), (.07, .09)], gun(1.2), 8))
    far() or [bar(gun().on(1.), (x, y, 3.05), (x, FY0+.02, 3.05), .06) for x in (12.0, 14.4, 16.8, 18.6)]
def duct2():
    P_ = [(11.62, 22.22, 5.35), (1.35, 22.22, 5.35), (1.35, 19.0, 5.35), (1.35, 19.0, 3.2), (.16, 19.0, 3.2)]; duct_(P_, .95, 3, 1.5, False, True, False); outlet()
    for x in (5.95, 10.2): [bar(gun(1.05).on(1.), (x, y, T), (x, y, 4.72), .16) for y in (21.18, 23.22)]; bar(gun(1.05).on(1.), (x, 21.10, 4.78), (x, 23.30, 4.78), .16, .14); far() or [bx(x-.2, x+.2, y-.2, min(23.9, y+.2), T, T+.06, gun(), 1) for y in (21.18, 23.22)]
    bar(gun(1.05).on(1.), (1.35, 22.22, T), (1.35, 22.22, 4.88), .20); far() or bx(1.10, 1.60, 21.97, 22.47, T, T+.07, gun(), 1); bar(gun(1.05).on(1.), (1.35, 19.0, T), (1.35, 19.0, 2.73), .20); far() or bx(1.10, 1.60, 18.75, 19.25, T, T+.07, gun(), 1)
def crane2(): crane23(7.70, YS, 5.35)
def shear2():
    x, y, H = LX[4], SHEARY, 3.05
    for s in (-1, 1): a, b = sorted((x+s*.88, x+s*1.28)); shell_(a, b, y-.42, y+.42, .06, [(T, 0), (H-.5, 0)], 130+s, foot=.25)
    bx(x-1.30, x+1.30, y-.43, y+.43, H-.63, H-.58, gun(.8), 1, ''); case(x-1.34, x+1.34, y-.46, y+.46, .08, [(H-.62, 0), (H, 0)], OFF[2], 133); case(x-1.20, x+1.20, y-.42, y+.42, .10, [(H, 0), (H+.52, 0), (H+.66, .10)], GUN, 134); ribbed_motor((x+1.20, y, H+.32), 'X', .23, .52)
    for s in (-1, 1): bx(x+s*.80-.05, x+s*.80+.05, y-.14, y+.14, 1.30, H-.60, gun(), 1, '')
    chute(gun(1.05)); near() and signplate((x+1.0, y-.44, 2.1), (0, -1, 0), .22, .22)
def chute(f, to=(18.62, 5.60, 5.12)):
    x, y, z = LX[4], SHEARY, fall(SHEARY); Q = [V(p) for p in ((x+.80, y-.95, z+.02), (x+.80, y-.45, z+.02), (to[0], to[1], z-.12), (to[0], to[2], z-.12))]; far() or [faces(ZINC, Q, [q], False, [lin(STEEL, .7)]*4) for q in ((0, 1, 2, 3), (3, 2, 1, 0))]; far() or [bar(f.on(1.), Q[a]+UP*.05, Q[b]+UP*.05, .04, .14) for a, b in ((0, 3), (1, 2))]
def bin2(): skip_(18.42, 19.90, 4.05, 6.95, .82, coat(TEAL), coat(TEAL, .8), 140)
def rack2(): rack(gun(1.05), coat('5b6063'), gun()); carrier_drive(gun(1.1), TEAL)
def pushers2(): pusher_base(coat('7c8284'), gun(1.05))
def bath2():
    """The zinc bath along the front edge: a steel trough in dark clamps, heated from below by gas burners."""
    x0, x1, y0, y1, h = .65, 7.55, .55, 1.85, .98; c = V(((x0+x1)/2, (y0+y1)/2, .6)); O = [V((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; I = [V((x, y, 0)) for x, y in ((x0+.16, y0+.16), (x1-.16, y0+.16), (x1-.16, y1-.16), (x0+.16, y1-.16))]; b_ = lin(STEEL, .86)
    for i in range(4): j = (i+1) % 4; rain.steel_face(STAINLESS, [O[i]+UP*.36, O[j]+UP*.36, O[j]+UP*h, O[i]+UP*h], b_, along=i); faces(STAINLESS, [O[i]+UP*h, O[j]+UP*h, I[j]+UP*h, I[i]+UP*h], [(0, 1, 2, 3)], False, [lin(STEEL, 1.1)]*4); faces(STAINLESS, [I[j]+UP*(h-.14), I[i]+UP*(h-.14), I[i]+UP*h, I[j]+UP*h], [(0, 1, 2, 3)], False, [lin(STEEL, .45)]*4)
    P_ = [p+UP*(h-.10) for p in I]; faces(ZINCB, P_, [(0, 1, 2, 3)], False, [[1.]*3]*4, [((p.x-x0)/6.6, (p.y-y0)/1.65) for p in P_]); block(x0+.05, x1-.05, y0+.05, y1-.05, .30, .37, gun(.7).on(1.))
    for x in (1.35, 4.1, 6.85): [bx(x-.13, x+.13, y-.06, y+.06, T, h+.05, gun(1.05), 1, '') for y in (y0-.05, y1+.05)]; bx(x-.13, x+.13, y0-.11, y0+.17, h, h+.07, gun(1.05), 1, ''); bx(x-.13, x+.13, y1-.17, y1+.11, h, h+.07, gun(1.05), 1, '')
    f = coat('4b7ea6'); line_pipe([(.36, 1.2, T-.0), (.36, 1.2, .27), (7.2, 1.2, .27)], .06, f, 8, .1); far() or (ring_of((.36, 1.2, T+.03), 'Z', .06, .06, .06, gun(1.2), 12), [glow([V((x-.10, y0-.004+.05, .20)), V((x+.10, y0-.004+.05, .20)), V((x+.10, y0+.046, .29)), V((x-.10, y0+.046, .29))], 1, .8) for x in (2.2, 3.1, 5.0, 5.9)])
def moving23(Z, r, fans):
    X = (1, 0, 0); return [*((f'RollingShaft{k}{w}', (0, YS, Z[i]), X, couplings23(Z[i], r, j)) for i, k in enumerate(('Low', 'Top')) for j, w in enumerate(('South', 'North'))), *((f'RollingFan{i+1}', (x, y, z), None, fan_blades(q)) for i, (x, y, z, q) in enumerate(fans)), ('RollingPusher', (17.60, 0, 0), None, lambda: pusher(gun(), coat('8d9396'))), ('RollingCarrier', (0, 0, 0), None, lambda: carrier(gun(1.2))), ('RollingLift', (0, 0, 0), None, lambda: lowering(gun(1.05)))]
def grade2():
    draws = [ground2, table2, stands2, water2, deck2, pumps2, cabin2, switch2, oven2, gas2, duct2, crane2, shear2, bin2, rack2, pushers2, bath2, spares23, lambda: water23([(19.996, 19., .65), (19.12, 19., .65), (19.12, 19., 5.36), (17.78, 19., 5.36)], None, .13)]
    moving = moving23(Z2, .26, [(x, 17.87, 6.62, .92) for x in (14.42, 16.58)])+[('RollingBlade', (LX[4], SHEARY, fall(SHEARY)+.44), None, lambda: blade(gun()))]
    return draws, moving, {'Port_casting_in': (9., 24., EDGE), 'Port_goods_out': (17., 0, EDGE), 'Port_smoke_out': (0, 19., 3.2), 'Port_gas_in': (20., 21., .45), 'Port_water_in': (20., 19., .65)}


# ------------------------------------------------------------------ grade 3: bevelled composite shells, stainless steel and glass
Z3 = (1.20, 1.68)
def ground3(): ground([*(((x, YS), 1.8, .16) for x in LX), ((17., 6.), 1.8, .14), ((12., 3.), 3., .08), ((7.4, 22.), 2.4, .12)]); [grate(*p) for p in ((7.9, 6.75), (18.1, 1.0), (15.4, 21.0))]
def table3(): table(coat('787d7f'), gun(), 1.)
def stands3():
    for i, x in enumerate(LX):
        for s in (-1, 1):
            a, b = sorted((x+s*.76, x+s*1.12)); bx(a-.03, b+.03, YS-1.08, YS+1.08, T, .40, gun(), 3)
            for e in (-1, 1): bx(a, b, *sorted((YS+e*.50, YS+e*1.0)), .40, 3.12, gun(1.1), 5+i, 'BT')
            bx(a+.03, b-.03, YS-.50, YS+.50, .42, 1.02, coat('6f7577'), 2, ''); bx(a+.03, b-.03, YS-.50, YS+.50, 1.90, 2.76, coat('6f7577'), 2, ''); bx(a+.05, b-.05, YS-.28, YS+.28, 1.02, 1.90, gun(.9), 2, 'TB')
        for z, r in ((.58, .42), (1.20, .20), (1.68, .20), (2.30, .42)): steel_at((x-.74, YS, z), 'X', [(-.12, r*.6), (.06, r*.6), (.06, r-.02), (.09, r), (1.39, r), (1.42, r-.02), (1.42, r*.6), (1.60, r*.6)], 1.05, 28)
        shell_(x-1.14, x+1.14, YS-1.16, YS+1.16, .30, [(3.05, 0), (4.62, 0), (5.02, .34)], 30+i, foot=.20)
        for s in (-1, 1): bright_up((x+s*.52, YS-.36, 0), [(4.98, .27), (5.05, .27), (5.05, .21), (5.50, .21), (5.56, .16), (5.56, 0)], 20)
        X = x+1.60; shell_(X-.27, X+.27, YS-.92, YS+.92, .10, [(T, 0), (2.92, 0), (3.10, .12)], 50+i, foot=.28); far() or louvre((X-.18, YS-.92), (X+.18, YS-.92), .85, 2.55, 8); near() and (bx(x+.35, x+.75, YS-1.175, YS-1.155, 3.75, 3.80, gun(), 1, ''), bx(X-.10, X+.10, YS-.945, YS-.92, 2.66, 2.76, coat(TEAL), 1, ''))
DY3, DZ3 = 14.10, 6.40
def duct3():
    """The smoke's way: a neck on every cover, one duct over the row, the filter house, and from there round to the west edge."""
    duct_([(3.55, DY3, DZ3), (17.75, DY3, DZ3)], .70, 3, 1.42); [duct_([(x, DY3, 4.90), (x, DY3, DZ3-.35)], .50, 5, 9., False, True, False) for x in LX]; duct_([(15.4, DY3+.35, DZ3), (15.4, 16.40, DZ3)], .70, 6, 1.2, False, False, True)
    far() or [bx(x-.24, x+.24, DY3-.385, DY3-.352, DZ3-.06, DZ3+.04, coat('e6e4da'), 1, '') for x in (3.9+1.42*i for i in range(10))]
    duct_([(14.2, 20.30, 6.45), (14.2, 21.20, 6.45), (1.35, 21.20, 6.45), (1.35, 19.0, 6.45), (1.35, 19.0, 3.2), (.16, 19.0, 3.2)], .95, 8, 1.55, False, True, False); outlet(); f = off(.95)
    for x, y, z in ((10.3, 21.20, 5.97), (5.6, 21.20, 5.97), (1.35, 21.20, 5.97), (1.35, 19.0, 2.72)): bar(gun(1.05).on(1.), (x, y, T), (x, y, z), .20); far() or bx(x-.25, x+.25, y-.25 if x > 9 or y < 20 else y-.25, min(y+.22, 21.42) if 2 < x else y+.25, T, T+.07, gun(), 1)
def filter3():
    """The filter house on its legs over the second rear turn; three hoppers below it gather the dust."""
    x0, x1, y0, y1 = 12.55, 19.70, 16.38, 20.32
    for x, y in ((12.75, 16.6), (19.48, 16.6), (19.48, 20.1), (12.75, 20.1), (15.4, 16.6)): bar(gun(1.05).on(1.), (x, y, T), (x, y, 5.4), .28); far() or bx(x-.25 if x < 19 else x-.25, x+.25, y-.24, y+.24, T, T+.07, gun(), 1)
    far() or [bar(gun().on(1.), a, b, .12) for a, b in (((19.48, 16.6, 4.1), (19.48, 17.9, 5.35)), ((19.48, 20.1, 4.1), (19.48, 18.8, 5.35)), ((12.75, 16.6, 4.1), (13.9, 16.6, 5.35)), ((19.48, 16.6, 4.1), (18.3, 16.6, 5.35)))]
    shell_(x0, x1, y0, y1, .55, [(5.35, 0), (10.0, 0), (10.75, .75)], 60, foot=.24); L = gran.outline(x0, x1, y0, y1, .55, 0, 0); girdle(L, 7.95, 8.12, GUN, .035)
    block(x0+.35, x1-.35, y0+.35, y1-.35, 5.34, 5.40, gun(.7).on(1.))
    ([vent((x1, 17.10+1.0*i), (x1, 17.85+1.0*i), 8.35, 9.85, 9) for i in range(3)], [vent((x1, 17.10+1.0*i), (x1, 17.85+1.0*i), 5.85, 7.75, 9) for i in range(3)], [vent((13.35+1.22*i, y0), (14.25+1.22*i, y0), 6.95 if i in (1, 2) else 5.85, 7.75, 8 if i not in (1, 2) else 4) for i in range(5)])
    for x in (14.35, 16.1, 17.85):
        with here(x, 18.35): spun([(5.38, .82), (4.55, .24), (4.30, .24), (4.30, .30), (4.18, .30), (4.18, 0)][::-1], coat('8b9092'), 16, 2, 1.)
    if near(): line_pipe([(19.9, 16.95, 8.2), (19.9, 16.95, 5.2), (19.62, 16.75, 5.2)], .03, gun(), 6, .1)
def oil3():
    """Over the first rear turn: oil pressure and cooling in one shell, two fans on its back."""
    z = 4.50; deck_(6.25, 11.95, 15.70, 19.95, z, ((6.45, 15.92), (6.45, 19.74), (9.0, 15.92), (11.72, 15.92), (11.72, 19.74)), (18.85, 19.45)); shell_(7.75, 11.25, 16.35, 18.70, .28, [(z, 0), (6.35, 0), (6.68, .30)], 66, foot=.20); [fan_ring(x, 17.52, 6.68, .72) for x in (8.66, 10.34)]
    bright_up((7.05, 18.95, 0), [(z+.02, .42), (6.0, .42), (6.16, .30), (6.22, .12), (6.42, .12), (6.42, 0)], 24); far() or (louvre((8.2, 16.35), (10.8, 16.35), 4.95, 6.1, 6), gran.steel_tube([V((7.05, 18.95, 4.9)), V((7.05, 17.6, 4.9)), V((7.8, 17.6, 4.9))], .08, .2)); x, y = 12.10, 19.15; ladder((x, y-.24, 0), (x, y+.24, 0), T, z+1.08, YELLOW, COAT); far() or [bar(coat(YELLOW).on(.9), (x, y+s*.24, q), (11.9, y+s*.24, q), .05) for s in (-1, 1) for q in (z-.2, z+1.0)]
    for i, h in enumerate((4.72, 4.86)): yy = 14.86+.13*i; far() and i or line_pipe([(9.6, 16.4, h+.25), (9.6, yy, h+.25), (9.6, yy, h), (3.55, yy, h)], .045, 'steel', bend=.12); far() and i or line_pipe([(9.6, yy, h), (17.6, yy, h)], .045, 'steel')
    for x in LX: far() or [(line_pipe([(x+s*.62, 14.86+.13*(s > 0), 4.72+.14*(s > 0)), (x+s*.62, 14.86+.13*(s > 0), 5.34), (x+s*.52, YS-.16, 5.34)], .032, gun(.9), 6, .12)) for s in (-1, 1)]
def guards3():
    """Round both front turns a guard of clear panes in pale frames, on slim posts; within each turn a closed drive case."""
    for k, (a, b) in enumerate(((LX[0], LX[1]), (LX[2], LX[3]))):
        x0, x1, y0, y1 = a-.90, b+.90, 6.98, 11.70; z = LEVEL[3][0]; cut = 1.05; f = off(1.05); line_ = lambda h, i: [V((x, y, h)) for x, y in ((x0+i, y1), (x0+i, y0+cut), (x0+cut, y0+i), (x1-cut, y0+i), (x1-i, y0+cut), (x1-i, y1))]; Lo, Mi, Hi = line_(z+.22, 0), line_(z+.98, 0), line_(z+1.22, .20)      # open to the north, where the lanes run into the stands
        for i in range(5):
            j = i+1; pane((Lo[i], Lo[j], Mi[j], Mi[i]), (.1+.07*i, .18, .15)); pane((Mi[i], Mi[j], Hi[j], Hi[i]), None); [rod_f(f, u, w, q) for u, w, q in ((Lo[i], Lo[j], .09), (Mi[i], Mi[j], .09), (Hi[i], Hi[j], .07))]
            L = (Lo[j]-Lo[i]).length; n = max(1, round(L/1.35)); far() or [bar(f.on(1.), Lo[i].lerp(Lo[j], t/n), Mi[i].lerp(Mi[j], t/n), .055) for t in range(1, n)]
        for i in range(6): bar(f.on(1.), V((*Lo[i].xy, z+.20)), Mi[i], .085); bar(f.on(1.), Mi[i], Hi[i], .06); bar(gun(1.1).on(1.), V((*Lo[i].xy, T)), V((*Lo[i].xy, z+.22)), .10); far() or bx(Lo[i].x-.07, Lo[i].x+.07, Lo[i].y-.12, Lo[i].y+.12, T, T+.05, gun(), 1)
        xm = (a+b)/2; shell_(xm-.70, xm+.70, 9.35, 11.15, .20, [(T, 0), (1.95, 0), (2.18, .22)], 70+k, foot=.25); far() or louvre((xm-.42, 9.35), (xm+.42, 9.35), .7, 1.5, 5); near() and bx(xm-.18, xm+.18, 10.0, 10.5, 2.17, 2.22, coat('8d9294'), 1)
def rod_f(f, a, b, w): bar(f.on(1.), a, b, w) if near() else rod(f.on(1.), a, b, w*lod(1, 1.1, 1.5))
def cabin3(): cabin23(8.38, 9.62, 7.55, 9.75, 3.35, 5.35, ((9.0, 7.85), (9.0, 9.45)))
def drive3():
    x0, x1, y0, y1 = .40, 2.68, 7.60, 16.60; shell_(x0, x1, y0, y1, .32, [(T, 0), (3.95, 0), (4.40, .34)], 92, foot=.38); [fan_ring(1.54, y, 4.40, .72) for y in (9.35, 12.1, 14.85)]
    [vent((x1, 8.35+1.32*i), (x1, 9.35+1.32*i), 1.15, 3.35, 11) for i in range(6)]; far() or (door((1.05, y0), (1.95, y0), .56, 2.55, 'a9a79e', 93), signplate((2.18, y0-.02, 1.75), (0, -1, 0), .2, .2)); mast(.95, 16.1, 4.3, 6.2); near() and [gran.steel_tube([V((.62, y, 4.18)), V((.62, y, 4.66)), V((.62, y+1.6, 4.66)), V((.62, y+1.6, 4.18))], .04, .12) for y in (9.9, 12.7)]
def oven3():
    furnace23(4.45); [bright_up((x, 22.6, 0), [(4.40, .42), (4.60, .42), (4.60, .50), (4.68, .50), (4.68, 0)], 24) for x in (18.6, 17.3)]; shell_(11.5, 15.9, 21.80, 23.30, .22, [(4.40, 0), (5.20, 0), (5.45, .22)], 95, foot=.10); far() or [louvre((11.9+1.0*i, 21.80), (12.6+1.0*i, 21.80), 4.68, 5.08, 3) for i in range(4)]
    f = coat('4b7ea6'); line_pipe([(19.996, 23., .45), (19.80, 23., .45), (19.80, 23.05, 3.0), (19.55, 23.05, 3.0)], .09, f, 10, .16); ring_of((19.95, 23., .45), 'X', .09, .09, .07, gun(1.2), 14)
def finish3():
    """The finishing stand in the last lane: a pale portal with four thin rolls, which gives sheet its last tenths."""
    x, y = LX[4], FINISH; z = fall(y)
    for s in (-1, 1): a, b = sorted((x+s*.80, x+s*1.22)); shell_(a, b, y-.62, y+.62, .08, [(T, 0), (3.40, 0)], 150+s, foot=.28); bright_up((x+s*.55, y, 0), [(3.98, .24), (4.42, .24), (4.48, .18), (4.48, 0)], 20)
    shell_(x-1.22, x+1.22, y-.66, y+.66, .10, [(3.0, 0), (3.80, 0), (4.0, .16)], 153, foot=0); far() or [louvre((x+s*1.01-.12, y-.62), (x+s*1.01+.12, y-.62), .8, 2.4, 7) for s in (-1, 1)]
    for h, r in ((z-.13, .13), (z+.05+.13, .13), (z-.26-.34, .34), (z+.05+.26+.34, .34)): h > .4 and steel_at((x-.80, y, h), 'X', [(0, r), (1.60, r)], 1.05, 26)
    shell_(x+1.42, x+1.96, y-.55, y+.55, .08, [(T, 0), (2.2, 0), (2.35, .08)], 157, foot=.25); far() or steel_at((x+1.20, y, z+.18), 'X', [(0, .10), (.24, .10)], .9, 10)
def bales3():
    """Pressed bales of trimmings."""
    e = random.Random(5); f = coat('8f9394')
    for i in range(2):
        for j in range(4):
            for k in range(1+(i+j) % 2 if not (i == 1 and j == 3) else 1):
                x, y, z = 18.48+.70*i, 4.20+.70*j, T+.62*k; w = .62; m = f.on(e.uniform(.45, .95)); P_, F_, K = [], [], []; n = lod(3, 1, 1)
                for u, v_, o in ((V((1, 0, 0)), UP, V((0, -1, 0))), (V((0, 1, 0)), UP, V((1, 0, 0))), (V((-1, 0, 0)), UP, V((0, 1, 0))), (V((0, -1, 0)), UP, V((-1, 0, 0))), (V((1, 0, 0)), V((0, 1, 0)), UP)):
                    c = V((x+w/2, y+w/2, z+w/2-.01)); q = len(P_)
                    for a in range(n+1):
                        for b in range(n+1): r_ = 0 if a in (0, n) or b in (0, n) else e.uniform(-.05, .008); P_.append(c+u*(a/n-.5)*w+v_*(b/n-.5)*w*.96+o*(w/2*(1 if o != UP else .96)+r_)); t = e.uniform(.05, .40); K.append([t*.95, t, t*1.02])
                    F_ += [(q+a*(n+1)+b, q+(a+1)*(n+1)+b, q+(a+1)*(n+1)+b+1, q+a*(n+1)+b+1) for a in range(n) for b in range(n)]
                faces(STOCK, P_, F_, False, K); far() or [rod(gun().on(1.), (x+w*q, y-.004, z+.02), (x+w*q, y-.004, z+w-.02), .025, .012) for q in (.3, .7)]; far() or [rod(gun().on(1.), (x+w+.004, y+w*q, z+.02), (x+w+.004, y+w*q, z+w-.02), .025, .012) for q in (.3, .7)]
def rack3():
    """The rack, and over its hot end a light frame that keeps hands away."""
    rack(coat('6d7274'), coat('7b8183'), gun()); carrier_drive(gun(1.1), TEAL); f = coat('8c9294'); X = (11.05, 13.6, 16.12)
    for y in (.45, 6.05): [rod_f(f, V((x, y, T if x < 16 else T)), V((x, y, 2.05)), .07) for x in X]; [rod_f(f, V((X[0], y, h)), V((X[-1], y, h)), .06) for h in (2.05, 1.62)]
    [rod_f(f, V((x, .45, 2.05)), V((x, 6.05, 2.05)), .06) for x in (X[0], 12.3, X[1], 14.9, X[2])]
def pushers3(): pusher_base(coat('9a9f9f'), gun(1.05))
def desk3(): bx(18.75, 19.35, 8.15, 8.50, T, 1.05, off(), 3); far() or g.hexa(coat('5f6567').on(1.), [(18.72, 8.10, 1.05), (19.38, 8.10, 1.05), (19.38, 8.53, 1.05), (18.72, 8.53, 1.05), (18.72, 8.10, 1.10), (19.38, 8.10, 1.10), (19.38, 8.53, 1.38), (18.72, 8.53, 1.38)])
def shaft_finish(): prism(clover(.11, .17), 1.225, 1.41, coat('8a8f91'), 1., not far())
def grade3():
    draws = [ground3, table3, stands3, duct3, filter3, oil3, guards3, cabin3, drive3, oven3, finish3, lambda: crane23(8.60, 12.40, 6.75), bales3, rack3, pushers3, desk3, spares23, lambda: water23([(19.996, 21., .65), (19.76, 21., .65), (19.76, 20.50, .65), (10.80, 20.50, .65), (10.80, 20.50, 3.8), (10.80, 18.35, 3.8), (10.80, 18.35, 4.56)], None, .13)]
    fans = [(1.54, y, 4.40, .72) for y in (9.35, 12.1, 14.85)]+[(x, 17.52, 6.68, .72) for x in (8.66, 10.34)]
    return draws, moving23(Z3, .17, fans)+[('RollingFinish', (LX[4], FINISH, fall(FINISH)+.18), (1, 0, 0), shaft_finish)], {'Port_casting_in': (9., 24., EDGE), 'Port_goods_out': (17., 0, EDGE), 'Port_smoke_out': (0, 19., 3.2), 'Port_gas_in': (20., 23., .45), 'Port_water_in': (20., 21., .65)}


# ------------------------------------------------------------------ building
def main(grade=1, extra=True):
    """Builds a grade: the model with its own goods, and beside it the two other groups of goods."""
    style = {1: 1, 2: 3, 3: 4}[grade]
    for m in (con, gran, dr, rain, salt, salt.elec, salt.tank) if grade == 1 else (con, gran, dr, rain): m.plot(vars(m), style, WIDE_, DEEP_)
    plot(globals(), style, WIDE_, DEEP_); globals()['G'] = dr.G = grade
    if grade == 1: salt.tank.measure(1); gran.CLEAR, gran.GLARE = CLEAR, GLARE; con.WOOD = salt.tank.WOOD = salt.TIMBER; con.wood = salt.wood_
    else:
        gran.measure(2); gran.MOT, gran.DARK, gran.CLEAR, gran.GLARE = TEAL, GUN, CLEAR, GLARE; gran.lean(); lean_ = {k: vars(gran)[k] for k in ('bar', 'fence', 'ladder', 'collar', 'motor_up', 'motor_on')}; globals().update(lean_); vars(dr).update(lean_)
    g.DETAIL.update(near=(0., 1.), medium=(.05, .49), far=(.11, .31)); route(); SCALE.clear(); draws, moving, marks = globals()[f'grade{grade}'](); own = OWN[grade]; moving = moving+moving_pieces()+goods_parts(own)
    real, made, kept = KIT.export, SK.mesh_of, {}
    def mesh_of(name, world, draw, lod_):
        key = (getattr(draw, 'once', name), lod_)
        def true_(): SK.BASE[0] = 1.; draw()      # a part that is drawn shortened keeps its picture as it is
        if key not in kept: kept[key] = made(name, world, true_, lod_)
        return kept[key]
    def export(parts, marks_, path, *a, **k): kept.clear(); return real([(n, p, at_ @ Matrix.Diagonal((1, 1, SCALE.get(n, 1.), 1)), d) for n, p, at_, d in parts], marks_, path, *a, **k)
    KIT.export, SK.mesh_of = export, mesh_of
    try:
        finish('rolling', grade, draws, marks, TOP[grade], moving, finishes_)
        if extra and not {'--audit', '--count'} & set(sys.argv):
            KIT.export = lambda parts, marks_, path, *a, **k: export([p for p in parts if p[0] != 'Steel'], {}, path.with_name(f'rolling_g{grade}_goods.glb'), *a, **k); finish('rolling', grade, [], {}, TOP[grade], [p for kind in ('frames', 'sheet', 'rebar') if kind != own for p in goods_parts(kind)], finishes_)
    finally: KIT.export, SK.mesh_of = real, made
if __name__ == '__main__': main()
