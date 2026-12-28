"""Drawing & Extrusion, grades 1 to 3, on one 16 x 10 m plot: rod is pulled through dies over a row of tall drums into wire, a tall harp of strands keeps the wire tight, and pipe is pulled or pushed through a die.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build drawing_plant drawing_plant_g2 drawing_plant_g3 --out assets/buildings/drawing_plant

After the mockups docs/plans/drawing-g1/g2/g3-mockup.jpg; places come from docs/plans/drawing_draft.py, the rules from docs/plans/gauntlet/drawing/brief.md. Heights count from the ground, the slab is 0.15 m. The
other two builders only name their grade. Tech Levels 2, 4 and 5; nothing of this is in the game yet.

How it works. Along the front: a coil of rod, then the drums. Every drum pulls the wire through the die before it and turns a little faster than the one before. From the last drum the wire runs to the harp, up and
down over two wheels, which keeps the line tight while a coil is changed, and ends in a coil under the lower wheel (G1, G2) or goes on to the tower (G3). Behind the drums lies the pipe line, west to east.
G1: a rod runs through an open glowing coil and is softened; a carriage on a chain pulls it through the die. The chain gets its force from the motor over two gear wheels under the drive house, which also
holds the headframe of the harp. A second coil sits round the pipe of a home-made extruder and melts scrap plastic. A transformer feeds both coils over bare copper bars.
G2: an extrusion press. A loader brings a glowing billet out of the oven, the ram pushes it into the container and through the die, and hot pipe leaves to the west. The pump house stands on the press cylinder
and holds the harp. G3: the same press behind one large window, loaded by a robot; the tower carries a rubber extruder, whose cable hangs through the curing pipe down to the turning house and the reel.
Moving parts, all named Drawing...: Drum1 to Drum6 (the caps; the wire below them is round and looks the same however it turns), WheelTop, WheelLow; at G1 Gear, Pinion, Idler, Carriage, Rod, ChainLow and ChainTop; at
G2 Ram, Billet and Loader; at G3 Ram, Billet, BilletNext, Robot (upper arm), RobotArm, RobotHand, Reel and Fan. scripts/drawing_plant_model.gd moves them and repeats some of the sizes here: change both.
In this file: x east, y north, z up, metres from the plot's south-west corner.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plant_kit import *
import contactor_plant_builder as con, granulator_plant_builder as gran, granulator_salvage_builder as salt
KIT = sys.modules['plant_kit']; drumkit = liquid.tunnel.drum
FOLDER = g.ROOT/'assets/buildings/drawing_plant'
WIRE, HEAT, YARD, CLEAR, GLARE, DIM, OLDP, ARM = ('Drawing_'+k for k in ('Wire', 'Heat', 'Yard', 'Pane', 'Glare', 'Dim', 'Paint', 'Robot'))
PSIZE = 2.8                                           # metres that the picture of old paint covers
TIMBER, PEEL, FE, TIN = salt.TIMBER, salt.PEEL, salt.FE, salt.TIN
BELT = .80                                            # height of the goods line along the back edge
COPPERW, IRONW, RODW = 'ec8544', 'a4a6a4', '8a5a42'    # copper wire, iron wire, rusty rod
WHITE1 = 'c2bfb5'                                     # the paint of the peeling picture that takes other colours
OLD = dict(bed='6f7564', white='a8a393', blue='5c6d7e', teal='4c7069', ochre='a48c5e', green='616f5c', head='5e6b59', grey='828480', cream='b5ae99', motor='4b7876', navy='4d6d8c')
TOP = {1: 8.8, 2: 16.4, 3: 23.9}
SPEC = {1: dict(XS=(4.9, 6.8, 8.7, 10.6), DY=2.3, DR=.76, DZ=1.05, DH=1.70, XH=13.35, YS=[1.30+.155*i for i in range(7)], ZB=2.32, ZT=7.17, RB=1.00, RT=1.25, THICK=.029, MIDN=5, FARN=3),
        2: dict(XS=tuple(4.8+1.6*i for i in range(5)), DY=2.3, DR=.62, DZ=1.10, DH=1.68, XH=14.10, YS=[1.30+.17*i for i in range(10)], ZB=2.75, ZT=14.24, RB=1.15, RT=1.40, THICK=.024, MIDN=7, FARN=4),
        3: dict(XS=tuple(4.0+1.42*i for i in range(6)), DY=2.0, DR=.55, DZ=1.02, DH=1.68, XH=14.10, YS=[1.25+.15*i for i in range(12)], ZB=3.30, ZT=21.45, RB=1.25, RT=1.55, THICK=.026, MIDN=8, FARN=5)}
ZW = 2.0                                              # the wire's height between the drums


def lod(a, b, c): return a if near() else b if not far() else c
def measure(grade):
    """The sizes of a grade: the drums (places, middle, radius, foot, height), the harp (middle, strands, axles, radii, thickness of a strand, how many of them the middle and far versions draw)."""
    v = globals(); v.update(SPEC[grade]); v['YW'] = DY-DR-.055; v['HM'] = (YS[0]+YS[-1])/2; v['HW'] = YS[-1]-YS[0]+.20; v['MA'], v['MB'] = HM-HW/2-.32, HM+HW/2+.32      # the wire's line along the drums; the harp's middle, the width of its wheels, its two masts
def tangent(p, c, r, side):
    """Where a wire from `p` touches a wheel round `c` (both in x and z); `side` 1 passes on its left as seen from p."""
    d = V((c[0]-p[0], c[1]-p[1])); L = d.length; a = math.asin(r/L)*side; u = d/L; k = math.sqrt(L*L-r*r); return p[0]+k*(u.x*math.cos(a)-u.y*math.sin(a)), p[1]+k*(u.x*math.sin(a)+u.y*math.cos(a))


# ------------------------------------------------------------------ pictures; they lie beside the models and are painted once
def paint_wire(F):
    """Eight turns of wire, one above the other: bright on the crest, dark between them, with fine scratches along each turn. Grey, so that the tint makes it iron or copper."""
    import numpy as np
    h, w = 256, 256; y = (np.arange(h)+.5)/h*8; t = np.abs((y % 1)-.5)*2; e = np.random.default_rng(4); each = e.uniform(.88, 1.04, 8)[(y.astype(int)) % 8]; crest = np.sqrt(np.clip(1-t**2, 0, 1)); scratch = salt.cloud(h, w, 64, 4, 7, 2)
    a = (.20+.80*crest**1.1)[:, None]*each[:, None]*(.86+.24*scratch); KIT.write_png(F('wire_color'), np.repeat(np.clip(a, 0, 1)[..., None], 3, -1)); H = np.broadcast_to(crest[:, None], (h, w))*6.; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))*.5; q = np.stack([np.zeros_like(gy), np.clip(gy, -1.6, 1.6), np.ones_like(gy)], -1); KIT.write_png(F('wire_normal'), q/np.linalg.norm(q, axis=-1, keepdims=True)*.5+.5)
def paint_heat(F):
    """From left to right the way iron looks as it gets hotter: scaly grey-brown, dull red, orange, yellow. One picture for its skin, one for its light."""
    import numpy as np
    h, w = 64, 512; x = np.broadcast_to((np.arange(w)+.5)/w, (h, w)); q = salt.cloud(h, w, 4, 32, 3, 3)-.5; t = np.clip(x+q*.07, 0, 1); skin = salt.ramp(t, [(0, '6d6661'), (.30, '6b5148'), (.55, '6a2e1a'), (.80, '8a3c14'), (1, 'a85a28')]); light = salt.ramp(t, [(0, '000000'), (.30, '000000'), (.42, '2a0502'), (.58, '801e05'), (.74, 'd8400a'), (.90, 'ff6018'), (1, 'ff8c3e')])
    KIT.write_png(F('heat_color'), skin); KIT.write_png(F('heat_light'), light)
def paint_old(F):
    """Old thick paint, light grey so that the tint gives it any colour: brushed over more than once, chipped to brown metal in ragged spots of many sizes, rust that has run down from them. 2.8 m a side."""
    import numpy as np
    n = 1024; C = salt.cloud; base = salt.rgb(WHITE1); wide, fine, brush = C(n, n, 3, 3, 301, 4), C(n, n, 90, 90, 302, 2), C(n, n, 4, 60, 303, 2); a = base*(.84+.22*wide[..., None]+.07*fine[..., None]+.05*brush[..., None]); again = np.clip((C(n, n, 4, 4, 304, 5)-.55)*16, 0, 1); a = salt.mix(a, a*salt.rgb('e6e4da')*1.04, .55*again)
    big = C(n, n, 7, 7, 305, 5); q = np.quantile(big, .974); chip = np.clip((big-q)*70, 0, 1); mid = C(n, n, 24, 24, 306, 4); q2 = np.quantile(mid, .987); chip = np.maximum(chip, np.clip((mid-q2)*60, 0, 1)); dots = np.clip((C(n, n, 80, 80, 307, 1)-.86)*18, 0, 1); halo = np.maximum(np.clip((big-q+.045)*17, 0, 1), np.clip((mid-q2+.05)*14, 0, 1)); run = np.zeros((n, n)); w = np.maximum(chip, .5*dots)
    for i in range(1, 150): run = np.maximum(run, np.roll(w, i, 0)*(1-i/150)**1.4)      # what has washed out of a chip lies below it
    run *= np.clip((C(n, n, 2, 120, 308, 1)-.30)*2.2, 0, 1); a = salt.mix(a, a*salt.rgb('b98a63'), .60*run); a = salt.mix(a, a*salt.rgb('c2996f'), .60*halo); bare = salt.ramp(.6*fine+.4*C(n, n, 20, 20, 309, 2), [(.25, '34261f'), (.5, '553b2d'), (.75, '7a5338')]); a = salt.mix(a, bare, np.maximum(chip, .8*dots)); KIT.write_png(F('paint_color'), a)
    salt.bumps(F('paint_normal'), .16*fine-.6*chip+.10*brush+.12*again, 1.4)
def paint_yard(F):
    """The whole slab of grade 1, 16 x 10 m: old concrete in bays, cracks, oil under the machines, wet patches round the tub, scale and a warm shine under the two coils."""
    import numpy as np
    n = 1024; y, x = np.mgrid[0:n, 0:n]; x, y = (x+.5)/n*16, 10-(y+.5)/n*10; e = np.random.default_rng(11); N = lambda ky, kx, s, k=3: salt.cloud(n, n, ky, kx, s, k); near_ = lambda px, py, r: np.exp(-((x-px)**2+(y-py)**2)/r**2)
    bay = e.uniform(.84, 1.07, (5, 7))[np.clip((y/2.5).astype(int), 0, 4), np.clip((x/2.667).astype(int), 0, 6)]; a = salt.ramp(.55*N(5, 8, 1, 4)+.45*N(70, 110, 2, 1), [(.25, '7f7b72'), (.5, '98938a'), (.75, 'aba69b')])*bay[..., None]
    pits = np.clip((N(60, 96, 3, 2)-.64)*8, 0, 1); a = salt.mix(a, salt.rgb('6b665d'), .55*pits)
    dj = np.minimum(np.abs(((x+1.33) % 2.667)-1.33), np.abs(((y+1.25) % 2.5)-1.25))+(N(20, 32, 4, 2)-.5)*.02; a = salt.mix(a, salt.rgb('3d3a35'), .85*np.clip(1.3-dj/.022, 0, 1)); crack = np.clip(1-np.abs(N(6, 9, 5, 3)-.5)*230, 0, 1)*np.clip((N(4, 6, 6, 1)-.52)*7, 0, 1); a = salt.mix(a, salt.rgb('45413a'), .8*crack)
    oil = np.clip(sum(k*near_(*p) for p, k in (((9., 5.6, 1.7), .8), ((11.5, 5.4, 1.6), .7), ((14., 6.2, 2.4), 1.), ((7.7, 3.9, 1.6), .45), ((5., 1.2, 2.), .35), ((9., 1.1, 2.2), .4), ((3.1, 2.3, 1.2), .6), ((1.2, 7.4, 1.4), .8), ((3., 7.5, 1.4), .6), ((8., 7.6, 2.4), .4), ((13.6, 1.8, 1.8), .55), ((5.1, 5.5, 1.8), .8))), 0, 1.2)
    k = .7*N(16, 26, 7, 4)+.3*N(70, 110, 8, 2); spots = np.clip((k-(.66-.17*oil))*9, 0, 1); a = salt.mix(a, a*salt.rgb('665c50')*1.05, .85*spots); a = salt.mix(a, a*salt.rgb('b08d6c'), .55*np.clip((N(9, 14, 9, 4)-.55)*5, 0, 1)); wet = np.clip((k-(.68-.24*np.clip(near_(1.2, 1.4, 1.5)+.6*near_(2.4, .6, 1.2), 0, 1)))*14, 0, 1); a = salt.mix(a, a*salt.rgb('5f5b54'), .8*wet)
    warm = np.clip(near_(3.4, 5.5, 1.15)+.9*near_(1.15, 5., .95), 0, 1); a = salt.mix(a, a*salt.rgb('e07848')*1.10+np.array([.16, .035, 0.])*(.5+fine_(n))[..., None], .92*warm); KIT.write_png(F('yard_color'), a)
def fine_(n): return salt.cloud(n, n, 90, 140, 21, 1)
PAINTERS = {'paint': (paint_old, 'color normal'), 'wire': (paint_wire, 'color normal'), 'heat': (paint_heat, 'color light'), 'yard': (paint_yard, 'color')}
def finishes_():
    """Every picture of this plant hangs on a material of its own name; timber, peeling paint, oily iron and tin come from the salvaged Granulator, whose pictures lie beside that model."""
    FOLDER.mkdir(parents=True, exist_ok=True); F = lambda n: FOLDER/f'drawing_{n}.png'
    for k, (f, kinds) in PAINTERS.items(): all(F(f'{k}_{q}').exists() for q in kinds.split()) or f(F)
    if G == 1: salt.finishes_()
    def make(name, colour=(1, 1, 1), metal=0., rough=.8, light=None, alpha=None): m = drumkit.material(name, colour, light); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha or 1.; m.surface_render_method = 'BLENDED' if alpha else 'DITHERED'; return m.node_tree, b
    def picture(t, name, space='sRGB'): q = t.nodes.new('ShaderNodeTexImage'); q.image = plant_picture(FOLDER, 'drawing_'+name, space); return q.outputs['Color']
    t, b = make(WIRE, (1, 1, 1), .15, .42); t.links.new(picture(t, 'wire_color'), b.inputs['Base Color']); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(picture(t, 'wire_normal', 'Non-Color'), n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
    t, b = make(HEAT, (1, 1, 1), 0., .75, (1, 1, 1)); t.links.new(picture(t, 'heat_color'), b.inputs['Base Color']); t.links.new(picture(t, 'heat_light'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.15
    t, b = make(OLDP, (1, 1, 1), .05, .60); t.links.new(picture(t, 'paint_color'), b.inputs['Base Color']); n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(picture(t, 'paint_normal', 'Non-Color'), n.inputs['Color']); t.links.new(n.outputs['Normal'], b.inputs['Normal'])
    t, b = make(YARD, (1, 1, 1), 0., .92); t.links.new(picture(t, 'yard_color'), b.inputs['Base Color'])
    make(CLEAR, (.13, .16, .165), 0., .06, None, .10); make(GLARE, (.92, .96, .97), 0., .5, (.10, .11, .11), .05); make(DIM, (.62, .64, .62), 0., .8, (.10, .10, .095)); make(ARM, (1, 1, 1), 0., .5, (.20, .07, .01)); make('Drawing_Water', (.20, .29, .31), 0., .10)


# ------------------------------------------------------------------ light on metal, and the wire
def back(n):
    """What metal throws back towards the direction `n` in the model."""
    n = (PLACE[-1].to_3x3() @ n).normalized(); return glow(math.atan2(n.y, n.x)) if abs(n.z) < .5 else shine(n)
def soft_(k): return min(1.3, .40+.52*k)
def wound(c, r, z0, z1, pitch, hue, v=1., sides=40, seed=1):
    """Wire wound turn beside turn round the local z axis: from near every turn is a round ridge, further away the picture draws them."""
    base = lin(hue, v); k = max(2, round((z1-z0)/pitch)); p = (z1-z0)/k; n = lod(sides, 22, 14); deep = pitch*.42; A_ = [math.tau*i/n for i in range(n+1)]; e = random.Random(seed)
    with here(*c):
        S_ = [soft_(back(polar(1, a))) for a in A_]; P_, K, U, F_ = [], [], [], []
        for i in range(k if near() else 1):
            q = e.uniform(.90, 1.06); rows = ((z0+p*i, 0, .34, (i+.48)/8), (z0+p*(i+.5), deep, 1., (i+.5)/8), (z0+p*(i+1), 0, .34, (i+.52)/8)) if near() else ((z0, deep*.6, 1.1, 0), (z1, deep*.6, 1.1, k/8))
            s = len(P_)
            for z, o, d, u in rows:
                for a, w in zip(A_, S_): P_.append(polar(r+o, a, z)); K.append([min(1., x*w*d*q) for x in base]); U.append((a*r*.6+i*.13, u))
            F_ += [(s+j*(n+1)+i_, s+j*(n+1)+i_+1, s+(j+1)*(n+1)+i_+1, s+(j+1)*(n+1)+i_) for j in range(len(rows)-1) for i_ in range(n)]
        faces(WIRE, P_, F_, True, K, U)
def rope(pts, r, hue, v=1., n=None, m=None, wide=None):
    """One round wire or rod at every distance; `wide` is its radius in the middle and far versions."""
    pts = [V(p) for p in pts]; r = r if near() or not wide else wide[0 if not far() else 1]; n = n or lod(6, 4, 3); base = lin(hue, v); d = [(b-a).normalized() for a, b in zip(pts, pts[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]
    x = (UP if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K, U = [], [], []; L = 0.
    for j, (p, t) in enumerate(zip(pts, along)):
        L += (p-pts[j-1]).length if j else 0; x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
        for i in range(n): a = math.tau*(i+.5)/n; w = x*math.cos(a)+y*math.sin(a); P_.append(p+w*r); k = soft_(back(w)); K.append([min(1., q*k) for q in base]); U.append((L*.6, 4.5/8))
    faces(m or WIRE, P_, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(pts)-1) for i in range(n)], n > 3, K, U)
def strands():
    """The strings of the harp: each a closed loop over the upper and the lower wheel. From further away fewer and thicker ones stand in the same width, so that they stay parted."""
    many = lod(len(YS), MIDN, FARN); ys = [YS[0]+(YS[-1]-YS[0])*i/(many-1) for i in range(many)]; hue = IRONW if G == 1 else COPPERW; base = lin(hue); r = lod(THICK, .032, .045); n = lod(6, 4, 4); k = lod(22, 11, 7); e = random.Random(3); lean_ = math.asin((RB-RT)/(ZT-ZB)); o = THICK+.004
    line = [(XH+(RT+o)*math.cos(a), ZT+(RT+o)*math.sin(a), a) for a in (lean_+(math.pi-2*lean_)*i/k for i in range(k+1))]+[(XH+(RB+o)*math.cos(a), ZB+(RB+o)*math.sin(a), a) for a in (math.pi-lean_+(math.pi+2*lean_)*i/k for i in range(k+1))]; m = len(line)
    for y in ys:
        q = e.uniform(.92, 1.06); P_, K, U = [], [], []; L = 0.
        for j, (x, z, a) in enumerate(line+line[:1]):
            out = V((math.cos(a), 0, math.sin(a))); L += .5
            for i in range(n): t = math.tau*(i+.5)/n; w = out*math.cos(t)+V((0, 1, 0))*math.sin(t); P_.append(V((x, y, z))+w*r); s = soft_(back(w)); K.append([min(1., c*s*q) for c in base]); U.append((L, 4.5/8))
        faces(WIRE, P_, [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(m) for i in range(n)], True, K, U)
def tall_drum(x, hue=None):
    """What looks the same however it turns: the foot ring, the wound wire and the bare drum above it. The cap is a moving part."""
    r, z, h = DR, DZ, DH; FOOT_ = .17 if G == 1 else .115; prof = [(z+.02, r+FOOT_), (z+.10, r+FOOT_), (z+.16, r+.02), (z+h, r-.02)]; n = 44 if G < 3 else 40
    with here(x, DY):
        if hue: old_turned(prof, hue, round(x*10), n)
        else: bright(prof, None, 1.05, n); near() and gran.bolts(z+.10, r+.07, 20, .045)
    wound((x, DY), r+.02, z+.17, z+h*.74, .075 if G == 1 else .088, IRONW if G == 1 else COPPERW, 1.05, 44 if G < 3 else 38, round(x*7))
def drum_cap(hue=None):
    """The wide bolted cap with its hub, and three lugs on the drum below it: from these one sees it turn. Drawn round its own axis, z = 0 at the top of the drum."""
    r = DR; prof = [(.004, r-.03), (.03, r+.09), (.12, r+.09), (.16, r+.05), (.19, r*.80), (.19, r*.30)]; n = 40
    if hue: old_turned(prof, hue, 5, n); hub, hm = '6b625c', FE
    else: smooth(STAINLESS, prof, n, lambda a, out, up: [min(1., q*(.62+.24*math.cos(2*a+.5)+.14*math.cos(5*a)+.10*math.cos(9*a+1.)+(.15 if out > .5 else 0))) for q in lin('cfcac2')]); hub, hm = GUN, PAINT
    tint(1.15) if hm == FE else tint(1., hub); rev(hm, [(.19, r*.36), (.38, r*.36), (.44, r*.24), (.44, 0)], 24)
    if far(): return
    for i in range(6): a = math.tau*i/6; p = polar(r*.62, a, .19); tint(.8) if hm == FE else tint(.85, GUN); rev_(FE if hm == FE else PAINT, p, [(0, .055), (.05, .055), (.055, 0)], 6)
    tint(.75) if hm == FE else tint(.9, STEELP); [bar(FE if hm == FE else ZINC, polar(r*.05, a, .455), polar(r*.22, a, .455), .06, .03) for a in (0, math.pi)]; [g.hexa(FE if hm == FE else PAINT, [polar(1, a)*(r+d)+polar(1, a+math.pi/2)*q+UP*h for h in (-DH*.17, .01) for d, q in ((.006, -.035), (.036, -.035), (.036, .035), (.006, .035))]) for a in (0, 2.1, 4.2) if hm == FE or not tint(.9, GUN)]
def rev_(m, p, prof, n):
    with here(*p): rev(m, prof, n)
def harp_wheel(R, spokes):
    """A wide spoked wheel, drawn round its own axis (local z, which points north). Its rim is grooved for the strands."""
    w = HW/2; salvage = G == 1; m = FE if salvage else PAINT if G == 2 else STAINLESS; hue = None if salvage else GUN if G == 2 else 'c4bfb7'; v = 1.35 if salvage else 1.; T_ = lambda k: tint(v*k, hue) if hue else tint(v*k); n = 48
    T_(1.); rev(m, [(-w, R-.15), (-w, R+.055), (-w+.045, R+.055), (-w+.06, R)], n); rev(m, [(w-.06, R), (w-.045, R+.055), (w, R+.055), (w, R-.15)], n); T_(.62); rev(m, [(-w+.06, R), (w-.06, R)], n); T_(.45); rev(m, [(w, R-.15), (-w, R-.15)], n)
    if near(): T_(.35); [rev(m, [(y-HM-.02+.085, R+.001), (y-HM+.085, R+.012), (y-HM+.105, R+.001)], 36) for y in YS[:-1]]
    if G == 2 and not far(): tint(.95, STEELP); [rev(ZINC, [(s*w-.002*s, R-.05), (s*w+.004*s, R+.056)][::s], n) for s in (-1, 1)]
    T_(1.); rev(m, [(-w-.02, 0), (-w-.02, R*.20), (w+.02, R*.20), (w+.02, 0)], 20)
    for s in (-1, 1):
        for i in range(spokes):
            a = math.tau*(i+.25*s+.25)/spokes; u, q = polar(1, a), polar(1, a+math.pi/2); z = s*(w-.09); T_(.92+.1*(i % 2)); g.hexa(m, [u*d+q*k+UP*(z+h) for h in (-.045, .045) for d, k in ((R*.16, -R*.105), (R*.16, R*.105), (R-.12, R*.062), (R-.12, -R*.062))]); near() and (T_(.62), rod(m, u*(R*.2)+UP*(z+s*.055), u*(R-.13)+UP*(z+s*.055), R*.035, .03))
    near() and not salvage and gran.bolts(w+.02, R*.14, 12, .05); near() and not salvage and gran.bolts(-w-.02, R*.14, 12, .05)


# ------------------------------------------------------------------ old paint in any colour, for grade 1
def painted_hue(hue, v=1.): a, b = lin(hue), lin(WHITE1); return [x*v/y for x, y in zip(a, b)]
def coat4(q, hue, seed, v=1., edge=.35, mid=None, m=None):
    """A flat plate of old paint: foot left, foot right, head right, head left. It looks away from `mid`. Without a hue it is of the material `m`."""
    q = [V(p) for p in q]; q = [q[1], q[0], q[3], q[2]] if mid is not None and (q[1]-q[0]).cross(q[3]-q[0]).dot((q[0]+q[2])/2-V(mid)) < 0 else q; e = random.Random(seed); la, lb = (q[1]-q[0]).length, max((q[3]-q[0]).length, (q[2]-q[1]).length)
    if min(la, lb) < .008: return
    st = lod(.42, 1.0, 9.); nx, ny = max(1, round(la/st)), max(1, round(lb/st)); u0, w0 = e.random(), e.random(); base = painted_hue(hue, v) if hue else [v]*3; k_ = 1/PSIZE if hue else .4; P_, K, U = [], [], []
    for j in range(ny+1):
        for i in range(nx+1): s, t = i/nx, j/ny; P_.append(q[0].lerp(q[1], s).lerp(q[3].lerp(q[2], s), t)); rim = i in (0, nx) or j in (0, ny); K.append([min(1., c) for c in blend(base, [c*.8 for c in STAIN], 0 if far() else edge*e.uniform(.2, 1.)*(1 if rim else .15))]); U.append((s*la*k_+u0, t*lb*k_+w0))
    faces(OLDP if hue else m or FE, P_, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)], False, K, U)
def old_box(x0, x1, y0, y1, z0, z1, hue, seed, v=1., skip='B', edge=.35, m=None):
    """A box of such plates; `skip` leaves out sides: S E N W T B."""
    c = V(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); P = lambda x, y, z: V((x, y, z))
    for i, (s, q) in enumerate((('S', (P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1))), ('E', (P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1))), ('N', (P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1))), ('W', (P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1))), ('T', (P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1))), ('B', (P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0))))): s in skip or coat4(q, hue, seed*7+i, v, edge, c, m)
def casting(x0, x1, y0, y1, cut, levels, hue, seed, v=1., edge=.45, skip=()):
    """A heavy cast body with its corners taken off; `levels` are (height, how far it is drawn in)."""
    rows = [gran.outline(x0, x1, y0, y1, cut, z, i) for z, i in levels]; mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2))
    for n, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(8): (n, i) in skip or coat4((lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]), hue, seed*11+n*8+i, v, edge, mid)
    r = rows[-1]; base = [min(1., c) for c in painted_hue(hue, v*1.04)]; faces(OLDP, r, [tuple(range(8))], False, [blend(base, STAIN, .12)]*8, [(p.x/PSIZE, p.y/PSIZE) for p in r]); return rows
def old_turned(prof, hue, seed, n=40, v=1., m=None):
    """A turned shell in old paint; `prof` is a list of (z, r), each piece of it a plate of its own."""
    e = random.Random(seed); n = max(8, round(n*lod(1., .55, .36))); base = painted_hue(hue, v) if hue else [v]*3; u0 = e.random()*5.6
    for j, ((z0, r0), (z1, r1)) in enumerate(zip(prof, prof[1:])):
        L = math.hypot(z1-z0, r1-r0); big = max(r0, r1); lift = e.random(); k_ = 1/PSIZE if hue else .4; up = abs(z1-z0) > .4*L; P_, K, U = [], [], []
        for t, z, r in ((0, z0, r0), (1, z1, r1)):
            for i in range(n+1): a = math.tau*i/n; k = (.82+.18*min(1.4, back(polar(1, a)))) if up and PLACE[-1].col[2].z > .7 else 1.; P_.append(polar(r, a, z)); K.append([min(1., c*k) for c in blend(base, [c*.8 for c in STAIN], 0 if far() else e.uniform(.02, .30))]); U.append((a*big*k_+u0, (lift+t*L)*k_))
        faces(OLDP if hue else m or FE, P_, [(i, i+1, n+2+i, n+1+i) for i in range(n)], up, K, U)
def weep(a, b, out, n, long, hue, seed):
    """Narrow runs of rust that start along the line from `a` to `b` on a wall that looks `out`."""
    if far(): return
    a, b, out = V(a), V(b), V(out); e = random.Random(seed); s = (b-a).normalized(); base = [min(1., c) for c in lin(hue)]
    for _ in range(lod(n, n//2, 0)): con.drip(a.lerp(b, e.random()), s, out, e.uniform(.03, .10), e.uniform(*long), base, e)
def patch(o, a, b, hue, seed, out):
    """An odd plate riveted onto a wall."""
    o, a, b, out = V(o), V(a), V(b), V(out).normalized(); q = [o+out*.018, o+a+out*.018, o+a+b+out*.018, o+b+out*.018]; coat4(q, hue, seed, 1., .6, o-out)
    if near(): salt.rusty(1.); ua, ub = a.normalized(), b.normalized(); gran.heads([(o+out*.02+ua*(.05+(a.length-.1)*i/3)+ub*h, out, ua) for i in range(4) for h in (.045, b.length-.045)], .045, RUST)
beam = salt.beam
def iron_(v=1.): tint(v); return FE
def rust_(v=1.1): tint(v); return RUST
def girder(a, b, h, w, v=1., m=None):
    """An I-beam of iron: two flanges and a web; from far away a plain bar."""
    a, b = V(a), V(b); m = m or RUST; tint(v)
    if far(): return rod(m, a, b, w, h)
    [bar(m, a+UP*s*(h/2-.02), b+UP*s*(h/2-.02), w, .04) for s in (-1, 1)]; rod(m, a, b, .035, h-.06)
def yellow(v=1., hue=None): tint(v, hue or '94702c'); return COAT


# ------------------------------------------------------------------ shapes that more than one grade uses
def hot(pts, r, temp, n=8, cap=True, shade=.03):
    """A round piece of iron or plastic that glows; `temp` gives for each point how hot it is, from 0 (cold) to 1 (yellow)."""
    pts = [V(p) for p in pts]; d = [(b-a).normalized() for a, b in zip(pts, pts[1:])]; along = [d[0]]+[(a+b).normalized() for a, b in zip(d, d[1:])]+[d[-1]]; x = (UP if abs(d[0].z) < .9 else V((1, 0, 0))).cross(d[0]).normalized(); P_, K, U = [], [], []; L = 0.; w = n+1
    for j, (p, t) in enumerate(zip(pts, along)):
        L += (p-pts[j-1]).length if j else 0; x = (x-t*x.dot(t)).normalized(); y = t.cross(x)
        for i in range(w): a = math.tau*i/n; v = x*math.cos(a)+y*math.sin(a); P_.append(p+v*r); K.append([.80+.20*v.z]*3); U.append((max(.02, min(.98, temp[j]+shade*v.z)), i/n+L*.7))
    faces(HEAT, P_, [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(len(pts)-1) for i in range(n)], True, K, U)
    if cap: [faces(HEAT, [P_[k+i] for i in range(n)], [tuple(range(n))[::s]], False, None, [(max(.02, min(.98, t+.02)), .5)]*n) for k, s, t in ((0, -1, temp[0]), ((len(pts)-1)*w, 1, temp[-1]))]
def ember(o, axis, R, L, turns, r, hang):
    """A heating coil: thick wire in an open spiral that glows, both of its ends going up to the height `hang` where the copper bars hold them."""
    o, d = V(o), V(axis).normalized(); up = UP; s = d.cross(up); k = lod(20, 11, 7)*turns; r = lod(r, r*1.06, r*1.30); at = lambda i: o+d*(L*i/k)+up*(R*math.cos(math.tau*turns*i/k))+s*(R*math.sin(math.tau*turns*i/k)); P_ = [at(i) for i in range(k+1)]; t = [.82-.14*max(0, 1-min(i, k-i)/(k*.07)) for i in range(k+1)]
    rise = [(.5, .52), (1., .30)]; a, b = P_[0], P_[-1]; H = hang-a.z; hot([a+up*H*q for q, _ in rise[::-1]]+P_+[b+up*H*q for q, _ in rise], r, [w for _, w in rise[::-1]]+t+[w for _, w in rise], lod(8, 5, 4), False, .09)
def copper_bar(pts, r=.045):
    rope(pts, r, 'b87850', 1., lod(8, 4, 3), None, (r*1.1, r*1.5))
def insulator(x, y, z, h=.42, r=.13):
    """A brown-white porcelain post with three skirts."""
    if far(): tint(1., 'cfc6b4'); return rev_(COAT, (x, y, z), [(0, r*.75), (h, r*.6), (h, 0)], 6)
    prof = [(0, r*.7)]; [prof.extend([(h*(i+.25)/3.4, r), (h*(i+.60)/3.4, r*.62)]) for i in range(3)]; prof += [(h, r*.45), (h, 0)]
    with here(x, y, z): lid(prof, 'd8cfbe', 18, 1., PAINT)
def spin(c, r0, r1, h, pitch, hue, v=1., sides=34, seed=1):
    """A coil of wire or rod that stands on its end: `c` is the middle of its foot."""
    wound((c[0], c[1]), r1-pitch*.42, c[2], c[2]+h, pitch, hue, v, sides, seed); n = lod(sides, 16, 10); base = lin(hue, v*1.05); k = max(2, round((r1-r0)/pitch))
    with here(*c):
        A_ = [math.tau*i/n for i in range(n+1)]; faces(WIRE, [polar(r, a, h-.012) for r in (r0, r1-pitch*.2) for a in A_], [(i, n+1+i, n+2+i, i+1) for i in range(n)], False, [[min(1., q*.62*(1.+.4*math.cos(a-2.))) for q in base] for _ in (0, 1) for a in A_], [(a*.6, w) for w in (.02, k/8+.02) for a in A_])
        tint(.10); rev(BLACK, [(h-.012, r0), (h*.35, r0)], n); cover(h*.35, r0, '191a1a')
def roller_table(x0, x1, y, m, hue=None, v=1.1, w=.90, legs=2.0):
    """A row of rollers along the back edge, 0.80 m high, on which stock comes in and goods go out."""
    T_ = lambda k: tint(v*k, hue) if hue else tint(v*k); far_ = far(); n = max(2, round((x1-x0)/lod(.32, .32, .64)))
    T_(1.); [block(x0+.006, x1-.006, y+s*w/2-.05, y+s*w/2+.05, BELT-.20, BELT-.015, m) for s in (-1, 1)]; k = max(1, round((x1-x0)/legs)); X = [x0+.25+(x1-x0-.5)*i/k for i in range(k+1)]
    for x in X: T_(.8); [block(x-.05, x+.05, y+s*w/2-.05, y+s*w/2+.05, T, BELT-.20, m) for s in (-1, 1)]; far_ or rod(m, (x, y-w/2, .38), (x, y+w/2, .38), .06)
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n
        if far_: tint(.75, STEELP); rod(ZINC, (x, y-w/2+.05, BELT-.09), (x, y+w/2-.05, BELT-.09), .22, .16)
        else:
            with spot((x, y-w/2+.05, BELT-.06), 'Y'): bright([(0, .058), (w-.10, .058)], None, .8 if hue else .62, 12 if near() else 14)
def chunks(x0, x1, y0, y1, z, n, seed=3, s=.10, high=.10):
    """Pieces of old plastic in many colours."""
    e = random.Random(seed); n = lod(n, n//2, n//4); s *= lod(1., 1.25, 1.8); hues = ('c9c6bd', 'b5482f', '3f6f96', 'd0a63c', '51525a', 'd9d6cc', '4f8a86', 'a83f38')
    for i in range(n):
        a, b = e.uniform(x0+s, x1-s), e.uniform(y0+s, y1-s); t = [e.uniform(.55, 1.15)*s for _ in range(3)]; tint(e.uniform(.8, 1.05), hues[i % 8]); r = e.uniform(0, 3); u, w = polar(1, r), polar(1, r+math.pi/2); lean_ = V((e.uniform(-.4, .4), e.uniform(-.4, .4), 1)).normalized(); c = V((a, b, z+e.uniform(-.3, 1.)*high)); g.hexa(COAT, [c+u*i_*t[0]+w*j_*t[1]*.8+lean_*k_*t[2]*.55 for k_ in (-1, 1) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def chain_run(x0, x1, y, z, pitch=.21, hue='3d3733'):
    """A plate chain lying along x: outer and inner links by turns."""
    tint(1., hue)
    if far(): return block(x0, x1, y-.045, y+.045, z-.05, z+.05, COAT)
    if not near(): return [block(x0, x1, y+s*.03-.012, y+s*.03+.012, z-.045, z+.045, COAT) for s in (-1, 1)]
    n = round((x1-x0)/pitch)
    for i in range(n):
        a, b = x0+pitch*i-.03, x0+pitch*(i+1)+.03; o = .042 if i % 2 else .026; tint(1. if i % 2 else 1.5, hue); [block(max(a, x0), min(b, x1), y+s*o-.007, y+s*o+.007, z-.045, z+.045, COAT) for s in (-1, 1)]; tint(1.8, hue); rod(COAT, (x0+pitch*i, y-.05, z), (x0+pitch*i, y+.05, z), .035)
def wrap(c, r, a0, a1, y, hue='3d3733'):
    """The same chain where it lies on a sprocket, from the angle a0 to a1 in the plane y."""
    tint(1.1, hue); n = lod(9, 5, 3); q = [V((c[0]+r*math.cos(a0+(a1-a0)*i/n), y, c[1]+r*math.sin(a0+(a1-a0)*i/n))) for i in range(n+1)]; [rod(COAT, a, b, .085, .09) for a, b in zip(q, q[1:])]
def local_angle(axis, d):
    """The angle of the direction `d` round a moving part whose own z axis is `axis`."""
    q = toward(V(axis)).inverted() @ V(d); return math.atan2(q.y, q.x)


# ------------------------------------------------------------------ grade 1: salvage
GEAR, PINION = (13.30, 7.45, 1.95), (15.02, 7.45, 1.35)      # the big wheel and the small one on the motor
TG, TP, PG = 40, 12, 1.401                                   # their teeth and the big one's pitch radius
SPR, SY = .40, (5.20, 5.90)                                  # the sprockets of the two chains and their planes
BENCH, HEADX = 5.55, 5.82                                    # the draw bench's middle and where the drawn rod leaves the die
ZR = 1.70                                                    # height of rod and extruded pipe
CART = 9.90                                                  # the carriage's middle at rest
HEAD1 = (4.6, 5.6, 4.2, 6.9)                                 # the block that holds the die
HX1 = 11.0                                                   # the second hoist
def yard():
    z = T; K = [[.72]*3]*4; Q = [(.004, .004), (15.996, .004), (15.996, 9.996), (.004, 9.996)]; uv = lambda x, y: (x/16, y/10); faces(YARD, [(*q, z) for q in Q], [(0, 1, 2, 3)], False, K, [uv(*q) for q in Q])
    for (a, b), f in zip(zip(Q, Q[1:]+Q[:1]), (lambda p, h: uv(p[0], .30-h), lambda p, h: uv(16-.45+h, p[1]), lambda p, h: uv(p[0], 10-.45+h), lambda p, h: uv(.30-h, p[1]))): faces(YARD, [(*a, 0), (*b, 0), (*b, z), (*a, z)], [(0, 1, 2, 3)], False, [[.52]*3]*2+[[.82]*3]*2, [f(a, 0), f(b, 0), f(b, z), f(a, z)])
def table1(): roller_table(0, 16, 9., RUST, None, 1.15)
def stock1():
    """What lies on the rollers: rod on its way in, finished coils and window profiles on their way out."""
    z = BELT; [rope([(1.2, y, z+h), (4.4, y, z+h)], .055, RODW, 1., lod(8, 5, 4)) for y, h in ((8.78, .048), (8.92, .048), (9.06, .048), (9.20, .048), (8.85, .138), (8.99, .138))]
    spin((6.55, 9.0, z), .20, .43, .42, .06, RODW, 1., 30, 3); [spin((x, 9., z), .20, .45, h, .06, IRONW, 1., 30, 5) for x, h in ((9.1, .46), (10.15, .36))]; tint(.8); far() or [bar(FE, (x+.44*math.cos(a), 9+.44*math.sin(a), z+.02), (x+.44*math.cos(a), 9+.44*math.sin(a), z+h+.02), .05, .02) for x, h in ((9.1, .46), (10.15, .36)) for a in (.6, 2.7, 4.8)]
    for y, h in ((8.80, .034), (8.92, .034), (9.04, .034), (9.16, .034), (8.86, .107), (8.98, .107)): tint(.95, STEELP); rod(ZINC, (12.4, y, z+h), (15.4, y, z+h), .075) if far() else bar(ZINC, (12.4, y, z+h), (15.4, y, z+h), .075)
BED1 = (3.9, 11.6, 1.38, 3.3)
DIES1 = (3.98, 5.85, 7.75, 9.65)
def drums1():
    """The long cast bed with its four drums, the die posts between them and the wire that runs along the front."""
    x0, x1, y0, y1 = BED1; z = 1.05; casting(x0-.05, x1+.05, y0-.05, y1+.05, .10, [(T, 0), (.42, 0)], OLD['bed'], 3, .85); casting(x0, x1, y0, y1, .10, [(.42, 0), (z-.10, 0), (z, .10)], OLD['bed'], 5)
    for i, (x, hue) in enumerate(zip(XS, ('white', 'blue', 'teal', 'ochre'))): tall_drum(x, OLD[hue]); far() or patch((x-.42, y0, .48), (.84, 0, 0), (0, 0, .36), (OLD['grey'], None, OLD['bed'], OLD['bed'])[i], 40+i, (0, -1, 0))
    weep((x0+.1, y0-.02, z-.12), (x1-.1, y0-.02, z-.12), (0, -1, 0), 14, (.2, .6), '574a3a', 5)
    for i, x in enumerate(DIES1): old_box(x-.17, x+.17, YW-.10, YW+.24, z-.02, 2.32, OLD[('grey', 'bed', 'green', 'bed')[i]], 60+i, 1.); near() and (salt.rusty(1.), gran.heads([(V((x+a, YW-.10, h)), V((0, -1, 0)), UP) for a in (-.11, .11) for h in (1.16, 1.40, 2.22)], .045, RUST)); [die_ring((x+s*.17, YW, ZW), (s, 0, 0), .115, .05) for s in (-1, 1)]
    ends = [(RODX+.02, YW, 1.93), *[p for x in DIES1 for p in ((x-.20, YW, ZW), (x+.20, YW, ZW))], (XS[-1], YW, ZW)]; [rope([a, b], .030 if i == 0 else .026, RODW if i == 0 else IRONW, 1.1, None, None, (.030, .045)) for i, (a, b) in enumerate(zip(ends[::2], ends[1::2]))]
def die_ring(p, d, r, t):
    """A small iron ring with a dark hole, through which wire or rod goes."""
    if far(): return
    with spot(p, d): tint(1.1) if G == 1 else tint(.62, STEELP); rev(FE if G == 1 else COAT, [(0, r), (t, r), (t, r*.42)], 16); tint(.08); rev(BLACK, [(t, r*.42), (t-.04, r*.42), (t-.04, 0)], 10)
RODX = 3.02                                                  # the coil of rod that feeds the drums
def rodcoil1():
    c = (RODX, YW+.55); tint(1.1)
    with here(*c): rev(RUST, [(T, .60), (T+.18, .60), (T+.18, .30), (.46, .16), (.46, .62), (.52, .62), (.52, .1)], 24); tint(1.); rev(RUST, [(.5, .055), (2.42, .055), (2.42, 0)], 8); far() or [bar(rusty_(1.), polar(.10, a, .54), polar(.40, a, .54), .05) for a in (0, 2.09, 4.18)]
    spin((*c, .53), .36, .55, 1.50, .09, RODW, 1.05, 34, 8)
def rusty_(v): tint(v); return RUST
def harpframe1():
    """The headframe of an old mine: two A-shaped timber trestles, iron shoes, bearings. The lower wheel hangs in slides and can rise."""
    e = random.Random(4); top = 8.52; half = lambda z: .16+1.29*(top-z)/(top-T)
    for y in (MA, MB):
        [beam((XH+s*1.45, y, T), (XH+s*.16, y, top), .27, None, .80, e) for s in (-1, 1)]; [shoe1(XH+s*1.45, y, .24) for s in (-1, 1)]; s_ = -1 if y == MA else 1
        for z in (.75, ZB-.28, 4.05, 6.05): w = half(z)+.16; beam((XH-w, y+s_*.17, z), (XH+w, y+s_*.17, z), .11, .23, .82, e); near() and (salt.rusty(1.), gran.heads([(V((XH+s*half(z), y+s_*.225, z+q)), V((0, s_, 0)), UP) for s in (-1, 1) for q in (-.04, .05)], .05, RUST))
        beam((XH-half(ZT)-.18, y, ZT-.27), (XH+half(ZT)+.18, y, ZT-.27), .24, .18, .78, e); tint(1.1); block(XH-.22, XH+.22, y-.13, y+.13, ZT-.19, ZT+.17, FE); block(XH-.34, XH+.34, y-.12, y+.12, ZT-.19, ZT-.12, FE)
        tint(1.); [bar(RUST, (XH+s*.23, y, ZB-.20), (XH+s*.23, y, 4.05), .07, .10) for s in (-1, 1)]; tint(1.15); block(XH-.19, XH+.19, y-.12, y+.12, ZB-.18, ZB+.18, FE); near() and gran.heads([(V((XH+s*.29, y+s_*.12, ZT-.12)), V((0, s_, 0)), UP) for s in (-1, 1)], .06, RUST)
        with spot((XH, y+s_*.12, ZT), (0, s_, 0)): tint(1.05); rev(FE, [(0, .22), (.12, .22), (.17, .17), (.17, 0)], 18); near() and gran.bolts(.17, .11, 6, .05, RUST)
        with spot((XH, y+s_*.12, ZB), (0, s_, 0)): tint(1.05); rev(FE, [(0, .20), (.22, .20), (.27, .15), (.27, 0)], 18); near() and gran.bolts(.27, .10, 6, .05, RUST)
    tint(.95); [rod(IRON, (XH, MA-.05, z), (XH, MB+.05, z), .13) for z in (ZT, ZB)]
    beam((XH, MA-.30, top+.08), (XH, MB+.30, top+.08), .42, .20, .80, e); tint(1.); far() or [block(XH-.24, XH+.24, y-.13, y+.13, top-.05, top+.20, RUST) for y in (MA, MB)]
    [beam((XH+q, MB+.06, z), (XH+q, 4.45, z), .18, None, .78, e) for z, q in ((4.80, .72), (6.05-.02, .46), (4.80, -.72))]
def shoe1(x, y, w):
    if near(): tint(.9); block(x-w*.8, x+w*.8, y-w*.8, y+w*.8, T, T+.05, RUST)
def harpwire1():
    """The strands, the wire that comes from the last drum and the finished coil on the floor below."""
    strands(); r = .026; o = THICK+.004; t = tangent((XS[-1], ZW), (XH, ZB), RB+o, -1); rope([(XS[-1], YW, ZW), (t[0], YS[0], t[1])], r, IRONW, 1.1, None, None, (.030, .045)); c = (XH-RB-o+.52, YS[-1]-.10); rope([(XH-RB-o, YS[-1], ZB), (XH-RB-o+.10, YS[-1]-.02, .75)], r, IRONW, 1.1, None, None, (.030, .045))
    spin((*c, T+.10), .27, .55, .52, .06, IRONW, 1., 32, 9); tint(.8); [plank(c[0]-.6, c[0]+.6, c[1]+s*.34-.06, c[1]+s*.34+.06, T, T+.10, 'x', .7) for s in (-1, 1)]
def bench1():
    """The draw bench: two rails on legs, the block that holds the die, two chains with their wheels, a trough below for the finished rods."""
    LEG = (6.95, 8.7, 10.45, 12.1)
    for y in (5.05, 6.05): girder((HEAD1[1]-.02, y, 1.175), (12.95, y, 1.175), .25, .18, 1.); [old_box(x-.09, x+.09, y-.11, y+.11, T, 1.05, OLD['bed'], 70+i, .8) for i, x in enumerate(LEG)]
    for x in LEG: tint(1.); block(x-.06, x+.06, 5.0, 6.1, .60, .74, RUST)
    [rope([(HEADX+.08, y, z), (HEADX+5.32, y, z)], .088, 'a3a4a2', .8, lod(8, 5, 4)) for y, z in ((5.35, .815), (5.75, .815))]
    x0, x1, y0, y1 = HEAD1; casting(x0, x1, y0, y1, .12, [(T, -.12), (.52, -.12), (.60, 0), (3.15, 0), (3.55, .26)], OLD['head'], 81, 1., .5)
    [weep((x, y0+.15, 3.12), (x, y1-.15, 3.12), (s, 0, 0), 9, (.3, 1.2), '6b4028', 8+s) for x, s in ((x0-.012, -1), (x1+.012, 1))]; weep((x0+.15, y0-.012, 3.12), (x1-.15, y0-.012, 3.12), (0, -1, 0), 5, (.3, 1.1), '6b4028', 12)
    old_box(4.76, 5.44, y0-.06, y0+.01, .95, 2.35, OLD['blue'], 85, 1., 'BN'); far() or (tint(1.), box(FE, (4.90, y0-.09, 1.65), (.05, .06, .22)), patch((4.84, y0-.06, 2.0), (.5, 0, 0), (0, 0, .22), OLD['white'], 86, (0, -1, 0)))
    for x, s in ((x1, 1), (x0, -1)):       # the two rings round the hole, with their studs
        with spot((x, BENCH, ZR), (s, 0, 0)):
            tint(1.05); rev(FE, [(0, .62), (.11, .62), (.13, .58), (.13, .38), (.22, .34), (.22, .12)], 34); tint(.06); rev(BLACK, [(.22, .12), (.12, .12), (.12, 0)], 16); far() or [rev_(IRON, polar(.49, math.tau*(i+.5)/8, .13), [(0, .05), (.09, .05), (.09, 0)], 6) for i in range(8)]
    # Two chains, one on either side of the rod. They pull the carriage and go round small wheels at the die and larger ones on the shaft of the big gear.
    xs, xi = GEAR[0], IDLER; z0, z1 = GEAR[2]-SPR, GEAR[2]+SPR
    for y in SY: wrap((xs, GEAR[2]), SPR, -math.pi/2, math.pi/2, y); wrap((xi, GEAR[2]), SPR, math.pi/2, 1.5*math.pi, y)
    for y in (5.0, 6.10): old_box(xi-.16, xi+.16, y-.06, y+.06, 1.30, 2.16, OLD['navy'], 88, .9)
    for y in (4.80, 6.75):       # pillars that carry the shaft of the big gear
        q = [(xs-.62, T), (xs+.62, T), (xs+.22, 2.05), (xs-.22, 2.05)]; P_ = [V((a, y+s*.13, b)) for s in (-1, 1) for a, b in q]; mid = V((xs, y, 1.)); [coat4([P_[i] for i in f], OLD['bed'], 90+j, .9, .4, mid) for j, f in enumerate(((0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (3, 2, 6, 7)))]
        with spot((xs, y-.19, GEAR[2]), 'Y'): tint(1.); rev(FE, [(0, .10), (0, .25), (.38, .25), (.38, .10)], 20)
IDLER = 6.40
def chainlow1(): [chain_run(IDLER-CART, GEAR[0]-CART, y-BENCH, GEAR[2]-SPR-ZR) for y in SY]
def chaintop1(): [chain_run(IDLER-CART, GEAR[0]-CART, y-BENCH, GEAR[2]+SPR-ZR) for y in SY]
def idler1():
    """The two small chain wheels at the die on their shaft, round their own axis."""
    tint(1., '8a8078'); rev(PAINT, [(-.62, 0), (-.62, .05), (.62, .05), (.62, 0)], 10)
    for y in SY: gear(SPR-.09, SPR-.01, .055, 14, y-BENCH-.018, y-BENCH+.018, 0, '4a3f38', '8a7c70')
def cart1():
    """The carriage on its four wheels: jaws that hold the rod, a heavy bolted lid, hooks in both chains. Its own middle is on the rod's line."""
    with here(-CART, -BENCH, -ZR):
        x0, x1 = CART-.60, CART+.60; casting(x0, x1, 5.02, 6.08, .06, [(1.40, 0), (1.78, 0), (2.04, .16)], '6d6a68', 95, 1.02, .6); tint(1.15); block(x0-.18, x0+.01, BENCH-.24, BENCH+.24, ZR-.22, ZR+.22, FE); tint(.9); near() and [bar(FE, (x0-.19, BENCH+s*.12, ZR+.24), (x0+.12, BENCH+s*.12, ZR+.24), .10, .06) for s in (-1, 1)]
        near() and (salt.rusty(1.), gran.heads([(V((x0+.24+.36*i, y, 2.045)), UP, V((1, 0, 0))) for i in range(3) for y in (5.28, 5.82)], .08, RUST), gran.heads([(V((x0+.12+.24*i, 5.02, 1.60)), V((0, -1, 0)), UP) for i in range(5)], .06, RUST))
        for x in (CART-.40, CART+.40):
            for y in (5.05, 6.05):
                with spot((x, y-.07, 1.38), 'Y'): tint(1.3); rev(FE, [(0, 0), (0, .078), (.14, .078), (.14, 0)], lod(16, 10, 6))
def drawn1():
    """The rod between the die and the carriage, along its own axis: still brown at the die, bright further on. The script lengthens it."""
    L = CART-.79-HEADX; bright([(0, .088), (L*.5, .088), (L+.05, .088)], None, .95, 16); far() or bright([(-.02, .094), (.05, .094)], '9a8878', .8, 14)
def bigwheel1():
    """The big cast gear on its long shaft with the two chain wheels, round its own axis, which points north. z = 0 in the middle of the teeth."""
    a = local_angle((0, 1, 0), V(PINION)-V(GEAR)); hue, worn = '55483f', '93847a'; r0 = PG-.075; tint(1., hue)
    gear(r0, PG+.055, PG-.27, TG, -.14, .14, a, hue, worn); tint(.8, hue); rev(PAINT, [(.14, PG-.27), (-.14, PG-.27)], 40); tint(1.05); rev(FE, [(-.20, .10), (-.20, .27), (.20, .27), (.20, .10)], 20)
    for i in range(6): b = a+math.tau*(i+.5)/6; u, q = polar(1, b), polar(1, b+math.pi/2); tint(1.05); g.hexa(FE, [u*d+q*k+UP*z for z in (-.06, .06) for d, k in ((.22, -.13), (.22, .13), (PG-.25, .085), (PG-.25, -.085))]); near() and rod(FE, u*.24, u*(PG-.26), .05, .22)
    tint(1.3); rev(FE, [(4.55-GEAR[1], 0), (4.55-GEAR[1], .10), (.36, .10), (.36, 0)], 16); [gear(SPR-.09, SPR-.01, .10, 14, y-GEAR[1]-.018, y-GEAR[1]+.018, 0, '4a3f38', '8a7c70') for y in SY]
def pinion1():
    a = local_angle((0, 1, 0), V(GEAR)-V(PINION)); r = PG*TP/TG; gear(r-.075, r+.055, .07, TP, -.16, .16, a+math.pi/TP, '5a4b41', '9a8b80'); tint(1.3); rev(FE, [(-.95, 0), (-.95, .075), (.26, .075), (.26, 0)], 12); tint(1.05); far() or rev(FE, [(-.92, .15), (-.70, .15), (-.70, .08)], 14)
def motor1():
    """The blue motor of an old crane on its stand; its shaft carries the small gear."""
    x, z = PINION[0], PINION[2]; y0, y1 = 4.70, 6.48; old_box(x-.56, x+.50, 4.85, 6.35, T, .74, OLD['bed'], 100, .85)
    with spot((x, y0, z), 'Y'):
        L = y1-y0; old_turned([(0, .30), (0, .52), (.10, .62), (L-.10, .62), (L, .52), (L, .12)], OLD['blue'], 101, 34); far() or [ (lambda b: (tint(1., OLD['blue']), gran.lath(COAT, b, .20, L-.20, .60, .675, .035)))(math.tau*(i+.5)/lod(24, 12, 0)) for i in range(lod(24, 12, 0))]; tint(.10); cover(.004, .30, '1b1c1c', None, 10, -1)
    old_box(x-.30, x+.30, 5.1, 6.1, .74, z-.5, OLD['blue'], 103, .85); old_box(x-.72, x-.50, 5.35, 5.85, z-.02, z+.40, OLD['navy'], 104); tint(1.); old_box(x-.20, x+.20, 6.92, 7.10, T, z+.17, OLD['bed'], 105, .9)
    tint(.6); far() or [tube(PAINT, [(x-.62, 5.6, z), (x-.62, 5.6, T+.02)], .035, 6)]
H1 = (12.2, 15.75, 4.3, 8.1)                                 # the drive house
DOOR, WIN = (6.30, 7.10, 4.56, 6.02), (4.72, 5.62, 5.20, 6.12)
def house1():
    """The drive house stands on iron posts over gear and motor: odd corrugated sheets on a frame of beams, a window of an old bus, a door at the head of the ladder. It holds the headframe."""
    x0, x1, y0, y1 = H1; hz = lambda y: 7.0-.95*(y-y0)/(y1-y0); f0, f1 = 4.30, 4.55; e = random.Random(6)
    for x in (x0+.10, x1-.12):
        for y in (y0+.10, y1-.25): tint(1.05); block(x-.11, x+.11, y-.11, y+.11, T, f0-.18, RUST); shoe1(x, y, .24)
    [girder((x0, y, f0-.06), (x1, y, f0-.06), .24, .20) for y in (y0+.10, y1-.25)]; [girder((x, y0, f0-.06), (x, y1, f0-.06), .22, .16) for x in (x0+.10, x1-.12)]; tint(1.); far() or [bar(RUST, (x, y0+.10, 3.2), (x+s*.95, y0+.10, 4.12), .09) for x, s in ((x0+.12, 1), (x1-.14, -1))]
    far() or [bar(RUST, (x0+.10, y, 3.2), (x0+.10, y+s*.95, 4.12), .09) for y, s in ((y0+.12, 1), (y1-.27, -1))]; salt.boards(x0+.02, x1-.02, y0+.02, y1-.02, f1, 'y', 12, 7, .95, .12)
    HU = (None, 'c9c5b6', '6f8ea6', None, '8aa184', 'cfc6ab', None, '5f7f98', '7f9a86', 'c5c0b2')
    def wall(P, cuts, seed, holes=()):
        """`cuts` are the seams along the wall in metres from P's first corner; a hole is (from, to, foot, head)."""
        p, q = V((*P[0], 0)), V((*P[1], 0)); d = (q-p).normalized(); out = V((d.y, -d.x, 0))
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            u, w = p+d*a, p+d*b; h = min(hz(u.y), hz(w.y)); hue = HU[(i*3+seed) % 10]; o = out*(.012*(i % 2)); hole = [k for k in holes if a > k[0]-.01 and b < k[1]+.01]
            for z0, z1 in (((f1-.12, hole[0][2]), (hole[0][3], h)) if hole else ((f1-.12, h),)):
                if z1-z0 > .06: salt.ribbed(u+o+UP*z0, UP*(z1-z0), w-u, TIN if (i*3+seed) % 10 not in (3,) else RUST, 1.05, 200+seed*10+i, .55, hue, out, .13, .018, True)
        near() and (salt.rusty(1.), gran.heads([(p+d*(c+s*.05)+UP*z+out*.03, out, UP) for c in cuts[1:-1] for s in (-1, 1) for z in (f1+.10, 5.75) if not any(k[0]-.1 < c < k[1]+.1 for k in holes)], .035, RUST))
    wall(((x0, y1), (x0, y0)), [0, .5, 1.0, 1.4, 1.8, 2.14, 2.48, 2.93, 3.38, 3.8], 7, [(y1-DOOR[1], y1-DOOR[0], DOOR[2], DOOR[3]), (y1-WIN[1], y1-WIN[0], WIN[2], WIN[3])]); wall(((x0, y0), (x1, y0)), [(x1-x0)*i/7 for i in range(8)], 0); wall(((x1, y0), (x1, y1)), [(y1-y0)*i/7 for i in range(8)], 4); wall(((x1, y1), (x0, y1)), [(x1-x0)*i/7 for i in range(8)], 2)
    # the frames of door and window, a clear pane, the room behind them
    for (a, b, z0, z1), door in ((DOOR, 1), (WIN, 0)):
        q = [V((x0-.03, y, z)) for y, z in ((a, z0), (b, z0), (b, z1), (a, z1))]; [beam(u, w, .08, .10, .8, e) for u, w in list(zip(q, q[1:]+q[:1]))[door:]]
        if not door: salt.see_([v+V((.03, 0, 0)) for v in q][::-1]); [beam(q[0].lerp(q[1], t), q[3].lerp(q[2], t), .045, None, .8, e) for t in (1/3, 2/3)]; beam(q[0].lerp(q[3], .5), q[1].lerp(q[2], .5), .045, None, .8, e)
    [beam((x, y0, 6.93), (x, y1, 5.98), .09, .18, .75, e) for x in (x0+.03, x1-.03)]; [beam((x0, y, hz(y)-.10), (x1, y, hz(y)-.10), .10, .16, .75, e) for y in (y0+.04, y1-.04)]
    for i in range(8):
        a = x0-.25+(x1-x0+.30)*i/8; w = (x1-x0+.30)/8; k = (0, 1, 0, 2, 0, 1, 3, 0)[i]; salt.ribbed((a+.005, y0-.35, 7.13+.012*(i % 2)), (0, y1+.2-y0+.35, -1.09), (w+.02, 0, 0), RUST if k == 1 else TIN, 1.05, 300+i, .45, (None, None, '6f8ea6', '8aa184')[k], (0, 0, 1), .13, .02, True)
def ladder1():
    """The ladder at the west side goes up beside the gear to the door; a rail keeps hands out of the wheel."""
    x, y = H1[0]-.16, (DOOR[0]+DOOR[1])/2; s = .24; e = random.Random(9); [beam((x, y+q*s, T), (x, y+q*s, DOOR[2]+1.1), .06, .08, 1.0, e) for q in (-1, 1)]; far() or [beam((x, y-s, z), (x, y+s, z), .04, None, 1.2, e) for z in (T+.3*(i+1) for i in range(0, int((DOOR[2]-T+.02)/.3), lod(1, 2, 2)))]; tint(.9); far() or [bar(RUST, (x, y+q*s, z), (x+b, y+q*s, z), .04) for z, b in ((4.24, .20),) for q in (-1, 1)]
    y0 = 7.17; [beam((11.72, a, T), (11.72, a, 1.25), .08, None, .85, e) for a in (y0, 7.76)]; [beam((11.72, y0-.05, z), (11.72, 7.81, z), .05, .09, .9, e) for z in (.72, 1.2)]; [beam((11.72, y0, z), (12.75, y0, z), .05, .09, .9, e) for z in (.72, 1.2)]; beam((12.75, y0, T), (12.75, y0, 1.25), .08, None, .85, e)
EXT = 1.15                                                   # the extruder's middle
def heater1():
    """The larger heating coil and the rod in it, on two rings of fire clay; the transformer and its bare copper bars."""
    y, z = BENCH, ZR; X = (2.62, 4.24); hang = 2.60
    for x, s in ((2.50, 1), (4.36, -1)): clay((x, y, z), (s, 0, 0), .67, .15); trestle1(x, y, 1.04)
    hot([(1.90, y, z), (2.50, y, z), (2.80, y, z), (3.20, y, z), (3.9, y, z), (4.42, y, z)], .115, [.10, .22, .50, .72, .82, .78], lod(14, 8, 5)); ember((X[0], y, z), (1, 0, 0), .46, X[1]-X[0], 8, .064, hang)
    tint(1.); block(2.04, 2.18, y-.16, y+.16, T, ZR-.26, RUST); far() or (tint(1.1), rod(IRON, (2.11, y-.20, ZR-.18), (2.11, y+.20, ZR-.18), .13), [block(2.05, 2.17, y+s*.20-.02, y+s*.20+.02, ZR-.34, ZR-.10, RUST) for s in (-1, 1)])
    # the transformer
    x0, x1, y0, y1 = 2.35, 3.75, 6.88, 7.88; yi = 7.38; [plank(x-.08, x+.08, y0+.05, y1-.05, T, .32, 'y', .7) for x in (2.6, 3.5)]; casting(x0, x1, y0, y1, .10, [(.32, 0), (1.92, 0), (2.04, .08)], OLD['head'], 110)
    for i in range(lod(8, 5, 0)): x = x0+.16+(x1-x0-.32)*i/(lod(8, 5, 2)-1); [old_box(x-.022, x+.022, *q, .50, 1.75, OLD['bed'], 111+i, .8, 'BN' if q[0] < y0 else 'BS') for q in ((y0-.13, y0+.02), (y1-.02, y1+.13))]
    old_box(x1-.02, x1+.18, 7.1, 7.6, .9, 1.4, OLD['grey'], 119); tint(.6); far() or tube(PAINT, [(x1+.10, 7.35, .92), (x1+.10, 7.35, T+.02)], .04, 6)
    for x in COPX: insulator(x, yi, 2.04, .53)
    h = hang; a, b, c = COPX; copper_bar([(a, yi, h), (a, HOT2[0], h), (EXT, HOT2[0], h), (EXT, HOT2[0], h-.12)]); copper_bar([(c, yi, h), (c, 6.55, h), (X[1], 6.55, h), (X[1], y, h), (X[1], y, h-.10)]); copper_bar([(b, yi, h), (b, HOT2[1], h), (EXT, HOT2[1], h), (EXT, HOT2[1], h-.12)]); copper_bar([(b, y, h), (X[0], y, h), (X[0], y, h-.10)])
    far() or [(tint(.9, 'a86f4c'), box(COAT, p, (.13, .13, .13))) for p in ((X[0], y, h-.06), (X[1], y, h-.06), (EXT, HOT2[0], h-.06), (EXT, HOT2[1], h-.06), (b, y, h))]
COPX = (2.60, 3.05, 3.50)                                    # the three insulators: extruder coil, common bar, rod coil
HOT2 = (5.90, 4.20)                                          # north and south end of the extruder's coil
def clay(p, d, r, t):
    """A ring of fire clay with a square-cut rim: pale, stained, glowing faintly on the side `d` that looks at the coil."""
    with spot(p, d):
        n = 30; c = lin('b9ad98'); warm = lin('d98a58'); A_ = [math.tau*i/round(n*lod(1, .6, .4)) for i in range(round(n*lod(1, .6, .4))+1)]; e = random.Random(5); q = [e.uniform(.78, 1.05) for _ in A_[:-1]]; q.append(q[0])
        for (z0, r0, k0), (z1, r1, k1) in (((-t/2, .16, .4), (-t/2, r, .9)), ((-t/2, r, .9), (t/2, r, 1.)), ((t/2, r, 1.), (t/2, r*.72, 2.)), ((t/2, r*.72, 2.), (t/2, .16, 2.))): faces(CON, [polar(R_, a, z) for z, R_ in ((z0, r0), (z1, r1)) for a in A_], [(i, i+1, len(A_)+i+1, len(A_)+i) for i in range(len(A_)-1)], abs(z1-z0) > .01, [[min(1., v*w*1.15) for v in (c if k < 1.5 else blend(c, warm, .75))] for k in (k0, k1) for w in q])
        far() or (tint(1.), [gran.lath(RUST, a, -t*.34, t*.34, r-.005, r+.018, .10) for a in (.6, 2.2, 3.9, 5.4)])
def trestle1(x, y, z):
    for s in (-1, 1): tint(1.05); block(x-.06, x+.06, y+s*.46-.05, y+s*.46+.05, T, z-.05, RUST)
    tint(.95); block(x-.10, x+.10, y-.56, y+.56, z-.07, z+.06, RUST); far() or (rod(RUST, (x, y-.46, .4), (x, y+.46, .4), .06), old_box(x-.09, x+.09, y-.30, y+.30, z+.05, z+.17, OLD['grey'], 120, .8))
def extruder1():
    """The home-made extruder: scrap plastic falls from a bin into a pipe with a screw, melts inside the second coil and leaves through the die into a bath tub."""
    x, z = EXT, ZR; casting(.50, 1.80, 7.0, 8.0, .08, [(T, 0), (2.12, 0), (2.22, .08)], OLD['grey'], 130); motor(( x, 7.5, 2.24), (0, 0, 1), .27, .62, OLD['motor']); far() or patch((.72, 7.0, .55), (.75, 0, 0), (0, 0, .5), OLD['cream'], 131, (0, -1, 0)); weep((.6, 6.99, 2.05), (1.7, 6.99, 2.05), (0, -1, 0), 6, (.2, .9), '6b4028', 14)
    with spot((x, 7.0, z), (0, -1, 0)): tint(1.05); rev(FE, [(0, .46), (.14, .46), (.14, .23), (.86, .23)], 24); near() and gran.bolts(.14, .37, 14, .06)
    a, b = 6.14, 3.42; hot([(x, a, z), (x, 5.9, z), (x, 5.6, z), (x, 5.2, z), (x, 4.6, z), (x, 4.2, z), (x, 3.86, z)], .215, [.05, .25, .52, .70, .80, .74, .40], lod(16, 9, 6), False); ember((x, HOT2[0], z), (0, -1, 0), .37, HOT2[0]-HOT2[1], 9, .052, 2.60)
    for y, s in ((6.06, -1), (4.03, 1)): clay((x, y, z), (0, s, 0), .52, .10)
    with spot((x, 3.86, z), (0, -1, 0)): tint(1.); rev(FE, [(0, .22), (0, .37), (.28, .37), (.40, .20), (.40, 0)], 24); near() and gran.bolts(.28, .30, 10, .05)
    for y in (6.32, 3.72): [(tint(1.), block(x+s*.45-.045, x+s*.45+.045, y-.045, y+.045, T, 1.40, RUST)) for s in (-1, 1)]; tint(.95); block(x-.52, x+.52, y-.06, y+.06, 1.36, z-.21 if y > 5 else z-.36, RUST) if y > 5 else block(x-.52, x+.52, y-.06, y+.06, 1.22, z-.36, RUST)
    with here(x, 6.6):       # the bin: an old silo cone
        old_turned([(z+.12, .17), (2.02, .17), (2.62, .60), (3.36, .63)], OLD['white'], 140, 30); tint(.35); rev(FE, [(3.36, .63), (3.36, .60), (2.9, .58)], 30); tint(1.); far() or rev(RUST, [(2.58, .60), (2.58, .625), (2.66, .635), (2.66, .61)], 30); tint(1.); rev(RUST, [(3.31, .625), (3.31, .66), (3.38, .66), (3.38, .60)], 30); cover(3.20, .60, '8a8478')
    chunks(x-.46, x+.46, 6.16, 7.04, 3.26, 46, 4, .115, .12)
    [(tint(1.), bar(RUST, (x+s*.50, 6.6, 2.44), (x+s*.56, 7.05, 2.0), .05)) for s in (-1, 1)] if near() else None
def hood1():
    """The tin hood over the die with its stovepipe; it takes away the smell of melting plastic."""
    x, x0, x1, y0, y1 = EXT, .60, 1.70, 2.92, 3.88; z0, z1 = 2.45, 3.15; q = [V((a, b, z)) for z, i in ((z0-.13, 0), (z0, 0), (z1, .40)) for a, b in ((x0+i, y0+i), (x1-i, y0+i), (x1-i, y1-i), (x0+i, y1-i))]; mid = V((x, 3.4, 2.7))
    for k in (0, 4):
        for i in range(4): coat4((q[k+i], q[k+(i+1) % 4], q[k+4+(i+1) % 4], q[k+4+i]), None, 150+k+i, 2.0 if k else 1.4, .3, mid, FE)
    tint(.18); faces(FE, [v+UP*.02 for v in q[:4]], [(3, 2, 1, 0)]); [(tint(1.), block(a-.035, a+.035, b-.035, b+.035, T, z0-.10, RUST)) for a in (x0+.03, x1-.03) for b in (y0+.03, y1-.03)]; far() or [(tint(.95), rod(RUST, (a, y0+.03, .9), (a, y1-.03, .9), .045)) for a in (x0+.03, x1-.03)]
    lined(FE_(1.5), [(x, 3.4, z1-.06), (x, 3.4, 6.95)], .13, 12); far() or [cuff((x, 3.4, z), (0, 0, 1), .13) for z in (3.35, 4.9, 6.3)]
    with here(x, 3.4): tint(1.6); rev(FE, [(7.0, .30), (7.24, .03), (7.24, 0)], 18); tint(.4); rev(FE, [(7.0, 0), (7.0, .30)], 18); far() or [(tint(1.), rod(RUST, polar(.11, a, 6.9), polar(.11, a, 7.08), .025)) for a in (0, 2.1, 4.2)]
def FE_(v): tint(v); return FE
def lined(m, *a, **k): salt.lined(m, *a, **k)
def cuff(*a, **k): salt.cuff(*a, **k)
def tub1():
    """An enamelled bath tub on its feet, full of water; two bars of plastic cool in it, others lie beside it."""
    x0, x1, y0, y1 = .55, 1.75, .58, 2.78; ring = lambda i, z: gran.outline(x0, x1, y0, y1, .20 if i > .1 else .38, z, i); L = [ring(.34, .40), ring(.20, .50), ring(.03, 1.04)]; mid = V((EXT, 1.68, .8))
    for a, b in zip(L, L[1:]): [coat4((a[i], a[(i+1) % 8], b[(i+1) % 8], b[i]), OLD['cream'], 160+i, 1.06, .30, mid) for i in range(8)]
    a, b, c, d = L[2], ring(-.05, 1.10), ring(.07, 1.10), ring(.13, .90); [coat4((p[i], p[(i+1) % 8], q[(i+1) % 8], q[i]), OLD['cream'], 170+i, 1.05*k, .2, mid if k > .9 and p is a else None) for p, q, k in ((a, b, 1.),) for i in range(8)]
    for p, q, k in ((b, c, 1.1), (c, d, .6)): faces(OLDP, p+q, [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)], False, [[min(1., v*k) for v in painted_hue(OLD['cream'])]]*16, [((v.x+v.y)/PSIZE, .1*(j > 7)) for j, v in enumerate(p+q)])
    w = ring(.11, .965); faces(WATER, w, [tuple(range(8))], False, [[1.]*3]*8, [(v.x*.5, v.y*.5) for v in w]); [(tint(1.), rod(RUST, (EXT+s*.30, y, T), (EXT+s*.24, y, .48), .07)) for s in (-1, 1) for y in (1.1, 2.3)]
    for q, hue in ((-.13, 'cbc8bf'), (.13, '3a3c40')): tint(1., hue); line = [(EXT+q, 3.50, ZR), (EXT+q, 3.20, ZR-.04), (EXT+q, 2.66, 1.17), (EXT+q, 2.30, 1.00), (EXT+q, .85, .99)]; bar_round(line, .055, hue)
    [bar_round([(1.93+.115*i, .42, z), (1.93+.115*i, 2.30, z)], .055, 'cbc8bf' if (i+j) % 2 else '3a3c40') for j, z, k in ((0, .322, 4), (1, .428, 3)) for i in range(k)]; [plank(1.86, 2.36, y-.05, y+.05, T, .27, 'x', .7) for y in (.75, 1.95)]
def bar_round(pts, r, hue):
    """A bar of plastic: smooth, with a soft shine along its top."""
    tint(1., hue); tube(COAT, [V(p) for p in pts], r, lod(10, 6, 4), .12) if not far() else rod(COAT, pts[0], pts[-1], r*1.8) if len(pts) < 3 else [rod(COAT, a, b, r*1.8) for a, b in zip(pts, pts[1:])]
WATER = 'Drawing_Water'
def crate1():
    x0, x1, y0, y1 = 4.05, 5.25, 7.12, 8.02; e = random.Random(12); far() or [plank(x-.05, x+.05, y0, y1, T, .24, 'y', .7, e) for x in (4.3, 5.0)]
    for j in range(lod(4, 2, 1)): h = .74/lod(4, 2, 1); a, b = .24+h*j+.01, .24+h*(j+1)-.01; [plank(x0, x1, y-.03, y+.03, a, b, 'x', .95, e) for y in (y0, y1)]; [plank(x-.03, x+.03, y0+.03, y1-.03, a, b, 'y', .95, e) for x in (x0, x1)]
    tint(.4, '51525a'); block(x0+.03, x1-.03, y0+.03, y1-.03, .3, .84, COAT); chunks(x0+.05, x1-.05, y0+.05, y1-.05, .90, 60, 5, .125, .10)
def rack1():
    """Finished pipe in a rack of timber between the bench and the back edge."""
    y0, y1 = 7.12, 8.02
    for x in (6.0, 8.1, 10.2): [upright(x, y, T, 1.95, .13, .8) for y in (y0, y1)]; [beam((x, y0-.02, z), (x, y1+.02, z), .11, None, .8) for z in (.72, 1.34)]
    [rope([(5.65, y0+.16+.135*i, z), (10.62, y0+.16+.135*i, z)], .062, h, v, lod(8, 5, 4)) for z, h, v, k in ((.830, 'a9aaa8', .95, 5), (.938, 'a9aaa8', .9, 4), (1.450, RODW, 1., 5), (1.558, RODW, .95, 4), (1.666, RODW, .9, 2)) for i in range(k)]
upright = lambda *a: salt.upright(*a)
motor = lambda *a: salt.motor(*a)
plank = salt.plank
def hoists1():
    """Two hoists: timber posts, a yellow beam, one trolley each, clear of the hot coil."""
    for x, y0, y1, h, L in ((3.6, .50, 8.24, 3.05, 1.35), (HX1, .50, 6.47, 4.05, 1.3)):
        e = random.Random(round(x)); [(beam((x, y, T), (x, y, 5.18), .28, None, .80, e), shoe1(x, y, .30), tint(1.), block(x-.17, x+.17, y-.19, y+.19, 5.16, 5.30, RUST)) for y in (y0, y1)]; k = .3
        yellow(.95); z0, z1 = 5.30, 5.62; ya, yb = y0-.25, y1+.25
        if far(): block(x-.09, x+.09, ya, yb, z0, z1, COAT)
        else: [block(x-.09, x+.09, ya, yb, a, b, COAT) for a, b in ((z0, z0+.05), (z1-.05, z1))]; yellow(.8); block(x-.022, x+.022, ya, yb, z0+.05, z1-.05, COAT); weep((x-.095, ya+.1, z1-.01), (x-.095, yb-.1, z1-.01), (-1, 0, 0), 10, (.05, .2), '6b4028', 31)
        beam((x, y0+.05, 4.30), (x, y0+.95, 5.22), .10, None, .8, e); beam((x, y1-.05, 4.30), (x, y1-.95, 5.22), .10, None, .8, e)
        yellow(1.); block(x-.19, x+.19, h-.20, h+.20, 4.86, 5.20, COAT); far() or [(tint(.9, '3a3632'), block(x+s*.12-.015, x+s*.12+.015, h-.10, h+.10, 5.12, 5.44, COAT), tint(1.), [rod(IRON, (x+s*.03, h+q, 5.392), (x+s*.145, h+q, 5.392), .085) for q in (-.06, .06)]) for s in (-1, 1)]
        zc = 4.86-L; tint(1.1, '4b423c'); rod(COAT, (x, h, 4.88), (x, h, zc+.18), lod(.035, .045, .06)) if not near() else [rod(COAT, (x, h, 4.88-(L-.17)*i/n_), (x, h, 4.88-(L-.17)*(i+1)/n_-.012), .055 if i % 2 else .022, .022 if i % 2 else .055) for n_ in (round(L/.11),) for i in range(n_)]
        tint(1.); far() or (box(FE, (x, h, zc+.10), (.12, .16, .20)), hook((x, h, zc)))
def hook(p):
    p = V(p); q = [p+V((0, .085*math.cos(a), -.085+.085*math.sin(a))) for a in (math.radians(90-300*i/8) for i in range(9))]; tint(1.05); [bar(FE, a, b, .045) for a, b in zip([p+UP*.02]+q, q)]
def frames1():
    """Finished wooden window frames in a rack beside the drive house."""
    x, w, h = 14.72, 1.0, 1.60; z = .27; [plank(x-.05, x+w+.1, y-.05, y+.05, T, z, 'x', .75) for y in (3.12, 3.98)] ; [plank(a-.05, a+.05, 3.05, 4.05, z, z+.05, 'y', .75) for a in (x+.15, x+w-.15)]; z += .05
    for i in range(5): sash1((x, 3.22+.165*i, z), w, h, (1.0, 1.25, .85)[i % 3], i)
    [(beam((x+s, 3.10, T), (x+s, 3.10, 1.35), .07, None, .7), beam((x+s, 4.02, T), (x+s, 4.02, 1.35), .07, None, .7), beam((x+s, 3.06, 1.28), (x+s, 4.06, 1.28), .06, None, .7)) for s in (-.07, w+.07)] if not far() else None
def sash1(p, w, h, v, seed):
    p = V(p); e = random.Random(seed); X, Z = V((1, 0, 0)), UP; lean_ = V((0, .03, 0))
    [beam(p+X*(w*q), p+X*(w*q)+Z*h, .07, .06, v, e) for q in (.035, .5, .965)[::lod(1, 1, 2)]]; [beam(p+Z*(h*q), p+X*w+Z*(h*q), .06, .07, v, e) for q in (.02, .55, .98)]


# ------------------------------------------------------------------ grades 2 and 3: painted casings, glass, polished steel
WHITE2, GUN, GUN2, SLATE = 'b0aa9d', '363b3f', '292d31', '4d5459'
def clad(q, mid, hue, seed, wide=1.7, tall=1.5, v=1., m=None, runs=.25, studs=True):
    """A flat side of a painted casing: foot left, foot right, head right, head left. Close sheets with dark joints, each in a shade of its own, a few bolts, dirt that has run down."""
    q = [V(p) for p in q]
    if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q, V((0, 0, 0)))/4-V(mid)) < 0: q = [q[1], q[0], q[3], q[2]]
    n = (q[1]-q[0]).cross(q[2]-q[0])
    if n.length < 1e-6: return
    n.normalize(); e = random.Random(seed); m = m or COAT; w, h = max((q[1]-q[0]).length, (q[2]-q[3]).length), (q[3]-q[0]).length; base = lin(hue, v*(1. if abs(n.z) < .35 else 1.04)); at = lambda s, t: q[0].lerp(q[1], s).lerp(q[3].lerp(q[2], s), t)
    i_, j_ = (1, 1) if far() else (max(1, round(w/wide)), max(1, round(h/tall))); shade = lambda p: .90+.10*min(1., max(0., (p.z-T)/1.1)); P_, K, F = [], [], []
    for i in range(i_):
        for j in range(j_): k = e.uniform(.955, 1.03) if i_*j_ > 1 else 1.; c = [at(i/i_, j/j_), at((i+1)/i_, j/j_), at((i+1)/i_, (j+1)/j_), at(i/i_, (j+1)/j_)]; F.append(tuple(range(len(P_), len(P_)+4))); P_ += c; K += [[min(1., x*k*shade(p)) for x in base] for p in c]
    faces(m, P_, F, False, K)
    if far(): return
    P_, K, F = [], [], []; d = .008 if near() else .013
    def strip(a, b, o, k): F.append(tuple(range(len(P_), len(P_)+4))); P_.extend([x+n*.005 for x in (a-o, b-o, b+o, a+o)]); K.extend([[x*k for x in base]]*4)
    U_, W_ = (q[1]-q[0]).normalized() if (q[1]-q[0]).length > .01 else (q[2]-q[3]).normalized(), (q[3]-q[0]).normalized(); [strip(at(i/i_, 0), at(i/i_, 1), U_*d*(1 if n.dot(U_.cross(W_)) > 0 else -1)*-1, .42) for i in range(1, i_)]; [strip(at(0, j/j_), at(1, j/j_), W_*d, .42) for j in range(1, j_)]
    F and faces(m, P_, [f if (P_[f[1]]-P_[f[0]]).cross(P_[f[2]]-P_[f[0]]).dot(n) > 0 else f[::-1] for f in F], False, K)
    if near() and studs and min(w/i_, h/j_) > .45: tint(v*.72, hue); gran.heads([(at((i+a)/i_, (j+b)/j_)+n*.004, n, U_) for i in range(i_) for j in range(j_) for a in (.08, .92) for b in (.07, .93)], .032, m)
    if abs(n.z) < .4:
        for _ in range(round(w*h*runs)): c = at(e.uniform(.04, .96), round(e.uniform(1, j_))/j_-.004); con.drip(c, U_, n, e.uniform(.02, .055), min(e.uniform(.15, .7), max(.12, c.z-q[0].z-.05)), [x*.80 for x in base], e)
def case(x0, x1, y0, y1, K_, levels, hue, seed=1, v=1., skip=(), top=True, foot=False, **k):
    """A casing with its corners cut off; `levels` are (height, how far it is drawn in). Sides count from the south one against the clock: 0 south, 2 east, 4 north, 6 west."""
    rows = [gran.outline(x0, x1, y0, y1, K_, z, i) for z, i in levels]; mid = V(((x0+x1)/2, (y0+y1)/2, (levels[0][0]+levels[-1][0])/2))
    for n, (lo, hi) in enumerate(zip(rows, rows[1:])):
        for i in range(8):
            if (n, i) not in skip: clad((lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]), mid, hue, seed*13+n*8+i, v=v, **k)
    if top: r = rows[-1]; c = lin(hue, v*1.03); faces(COAT, r, [tuple(range(8))], False, [c]*8); near() and seam_lines(r, hue, v)
    if foot: r = rows[0]; faces(COAT, r, [tuple(range(8))[::-1]], False, [lin(hue, v*.45)]*8)
    return rows
def seam_lines(r, hue, v):
    x0, x1, y0, y1 = min(p.x for p in r), max(p.x for p in r), min(p.y for p in r), max(p.y for p in r); z = r[0].z+.004; k = round((x1-x0)/1.7) if x1-x0 > y1-y0 else round((y1-y0)/1.7); tint(v*.45, hue)
    for i in range(1, k): a, b = ((x0+(x1-x0)*i/k, y0+.02, z), (x0+(x1-x0)*i/k, y1-.02, z)) if x1-x0 > y1-y0 else ((x0+.02, y0+(y1-y0)*i/k, z), (x1-.02, y0+(y1-y0)*i/k, z)); rod(COAT, a, b, .016, .006)
def girdle(rows_, z0, z1, hue=GUN, out=.035, v=1., skip=()):
    """A dark band round a casing, with an upright on every corner, where its flat pieces would leave a slit."""
    gran.belt(rows_, z0, z1, out, hue, v, skip, COAT); n = len(rows_)
    if not far(): tint(v, hue); [bar(COAT, V((p.x, p.y, z0)), V((p.x, p.y, z1)), out*2, out*2) for i, p in enumerate(rows_) if not (i in skip and (i-1) % n in skip)]
def louvre(p, q, z0, z1, n, hue=GUN, slat=SLATE): gran.louvres(p, q, z0, z1, n, hue, slat)
def door(p, q, z0, z1, hue=SLATE, seed=1, handle=1, split=False):
    """A flat door in front of a wall, from `p` to `q` seen from outside, with its frame and a handle."""
    p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); o = V((d.y, -d.x, 0)); tint(.55, GUN); a, b = p+o*.012, q+o*.012; F = [a+UP*z0, b+UP*z0, b+UP*z1, a+UP*z1]
    if not far(): [rod(COAT, u, w, .05) for u, w in zip(F, F[1:]+F[:1])]
    clad([v+o*.022 for v in F], p.lerp(q, .5)-o+UP*(z0+z1)/2, hue, seed, 9, 9, .97, None, .12, False)
    if near(): c = p.lerp(q, .88 if handle > 0 else .12)+UP*((z0+z1)/2); tint(.8, STEELP); bar(ZINC, c+o*.06-UP*.11, c+o*.06+UP*.11, .028); split and (tint(.4, GUN), rod(COAT, p.lerp(q, .5)+o*.028+UP*z0, p.lerp(q, .5)+o*.028+UP*z1, .016))
def signplate(p, out, w=.30, h=.30, hue='d2a02a'):
    """A small yellow warning plate."""
    if far(): return
    with spot(p, out): tint(.95, hue); box(COAT, (0, 0, .012), (w, h, .02)); tint(.2, GUN); near() and faces(COAT, [(-w*.28, -h*.25, .026), (w*.28, -h*.25, .026), (0, h*.28, .026)], [(0, 1, 2)])
def lug(p, hue=GUN):
    """A lifting eye on top of a heavy block."""
    if far(): return
    p = V(p); tint(1.1, hue); far() or (block(p.x-.13, p.x+.13, p.y-.10, p.y+.10, p.z, p.z+.05, COAT), [bar(COAT, a, b, .05) for a, b in (lambda q: zip(q, q[1:]))([p+V((.10*math.cos(t), 0, .05+.13*math.sin(t))) for t in (math.pi*i/5 for i in range(6))])])
def steel_x(p, prof, v=1., n=40):
    with spot(p, 'X'): bright(prof, None, v, n)
def paint_x(p, prof, hue, v=1., n=40):
    """A painted round body lying along x, with a soft light along its top."""
    c = lin(hue, v)
    with spot(p, 'X'): at = PLACE[-1].to_3x3(); smooth(COAT, prof, n, lambda a, out, up: (lambda w: [min(1., x*(.74+.26*w.z+.06*max(0, -w.y))) for x in c])(at @ V((math.cos(a)*out, math.sin(a)*out, up))), .25)
def pane(q, streak=(.12, .30, .22)):
    """Really clear glass, with one soft streak of light."""
    q = [V(p) for p in q]; gran.see(q, CLEAR); streak and gran.glare(q, *streak)
def teal_motor(x, y, z, r, L):
    motor_up((x, y), z, r, L, TEAL)
TEAL = '2f7f86'


# ------------------------------------------------------------------ grade 2: an extrusion press between white and dark blue-grey casings
YP, ZP = 5.75, 3.05                                          # the press's axis
STROKE = 1.45                                                # how far its ram goes; LOAD is the way of the loader from the oven
LOAD = 2.45
BX, RX = 8.225, 8.75                                         # the middle of the billet and the tip of the ram at rest
HOUSE2 = (10.95, 15.65, 4.10, 7.60, 5.95, 9.30)              # the pump house: its four sides, floor and roof
def ground2(): ground([((8, 5.7), 4., .34), ((3., 6.), 2., .3), ((1.3, 1.9), 1.6, .4), ((13., 6.), 3., .3), ((8., 1.), 4., .16)])
def table2():
    for x0, x1 in ((0, 1.27), (14.73, 16)): roller_table(x0, x1, 9., COAT, GUN, 1., .78, 1.)
def back2():
    """The low hall along the back edge, through which the goods line runs, and the billet oven that breaks through it."""
    hall = [(T, 0), (2.4, 0), (2.95, .45)]
    for x0, x1, s, skip in ((1.3, 6.75, 21, 6), (10.35, 14.7, 22, 2)):
        cut = (.05, .30, .30, .05) if x0 > 5 else (.30, .05, .05, .30); r = case(x0, x1, 8.15, 9.80, cut, hall, WHITE2, s, skip=((0, skip), (0, 2 if skip == 2 else 6))); girdle(r[0], T, .52, GUN, .03, 1., (2 if x0 < 5 else 6,)); e = x0 if x0 < 5 else x1; o = -1 if x0 < 5 else 1
        P = (e, 9.80-.30) if o < 0 else (e, 8.45); Q = (e, 8.45) if o < 0 else (e, 9.50); hole = (.05, 1.0, .55, 1.70); gran.walled(P, Q, T, 2.4, hole, ((x0+x1)/2, 9.), WHITE2, 1., 3); gran.niche(P, Q, hole, .7, '1d2123', 1., '101213'); strips(e, o, 8.50, 9.45, .62, 1.70)
    [louvre((a, 8.15), (b, 8.15), 1.05, 1.95, 6) for a, b in ((2.9, 3.9), (12.2, 13.2))]; [louvre((b, 9.80), (a, 9.80), 1.05, 1.95, 6) for a, b in ((2.2, 3.2), (12.9, 13.9))]; door((5.5, 9.80), (4.55, 9.80), .62, 2.25, 'a9a69d', 5); door((12.1, 9.80), (11.15, 9.80), .62, 2.25, 'a9a69d', 6); signplate((5.9, 9.80, 1.6), (0, 1, 0))
OV = (6.75, 10.35, 7.75, 9.84)
def oven2():
    x0, x1, y0, y1 = OV; r = case(x0, x1, y0, y1, .34, [(T, 0), (4.75, 0), (5.50, .55)], GUN, 31, 1., ((0, 0),), wide=1.8, tall=2.3, runs=.1); girdle(r[1], 4.55, 4.80, GUN2, .05); girdle(r[0], T, .45, GUN2, .04)
    p, q = (x0+.34, y0), (x1-.34, y0); hole = (.14, 2.78, 2.00, 4.35); gran.walled(p, q, T, 4.75, hole, (8.5, 8.8), GUN, 1., 5); a, b, lo, hi = hole; o = x0+.34; Y = y0+1.95; F = [V((o+u, y0, h)) for u, h in ((a, lo), (b, lo), (b, hi), (a, hi))]; K = [V((v.x, Y, v.z)) for v in F]
    for i in range(4): faces(HEAT, [F[i], F[(i+1) % 4], K[(i+1) % 4], K[i]], [(3, 2, 1, 0)], False, [[1.]*3]*4, [(.50, 0), (.50, .9), (.74, .9), (.74, 0)])
    faces(HEAT, K, [(0, 1, 2, 3)], False, [[1.]*3]*4, [(.72, 0), (.72, 2), (.80, 2), (.80, 0)])
    for x, z, l in ((o+.38, 2.355, .22), (o+.38, 3.07, .22), (o+2.20, 2.355, .42), (o+2.20, 3.07, .42), (o+2.20, 3.79, .42)): hot([(x-l, y0+.75, z), (x+l, y0+.75, z)], .36, [.86, .86], lod(16, 9, 6))
    tint(.9, GUN2); [rod(COAT, (o+u, y0-.05, lo-.10), (o+u, y0-.05, hi+.10), .13, .09) for u in (.14, .57, 1.70, 2.06, 2.42, 2.78)]; [rod(COAT, (o+.05, y0-.05, z), (o+2.87, y0-.05, z), .09, .12) for z in (lo-.05, hi+.05)]
    door_ = (o+.65, o+1.62); clad([(door_[0], y0-.09, 3.66), (door_[1], y0-.09, 3.66), (door_[1], y0-.09, 4.45), (door_[0], y0-.09, 4.45)], (8.5, 9, 4), SLATE, 7, 9, 9); tint(.8, SLATE); block(door_[0], door_[1], y0-.09, y0-.02, 3.60, 3.66, COAT)       # the raised door, below it the way out for the billets
    tint(.9, GUN2); [block(BX+s*.24-.04, BX+s*.24+.04, 6.92, y0+.05, ZP-.98, ZP-.80, COAT) for s in (-1, 1)]; [(block(BX+q*.24-.05, BX+q*.24+.05, 7.66, 7.76, 1.95, ZP-.97, COAT), rod(COAT, (BX+q*.24, 6.97, ZP-1.06), (BX+q*.24, 7.75, 1.28), .08)) for q in (-1, 1)]; block(BX-.28, BX+.28, 6.92, 7.02, ZP-1.08, ZP-.98, COAT)       # the slide of the loader
    for x in (7.72, 9.38):
        with here(x, 8.80): bright([(5.45, .33), (5.55, .33), (5.55, .215), (6.95, .215)], None, 1., 26); tint(1., GUN2); far() or [rev(COAT, [(z-.03, .215), (z-.03, .26), (z+.03, .26), (z+.03, .215)], 20) for z in (6.1,)]; lid([(6.98, .36), (7.03, .36), (7.24, .08), (7.24, 0)], GUN, 26); cover(6.98, .36, GUN2, COAT, 0, -1); far() or (tint(.7, STEELP), [rod(ZINC, polar(.19, t, 6.85), polar(.19, t, 7.0), .03) for t in (0, 2.1, 4.2)])
    [lug((x, 9.05, 5.50)) for x in (8.55,)]; run([(x0+.02, 8.9, 4.1), (6.05, 8.9, 4.1), (6.05, 8.9, 2.95)], .09, STEELP, (True, True)); louvre((9.95, y1), (9.0, y1), 1.0, 2.2, 7); door((8.6, y1), (7.5, y1), .75, 2.5, SLATE, 9); signplate((9.45, y1, 2.75), (0, 1, 0))
    hatch = [(8.35, y1+.012, 3.0), (7.55, y1+.012, 3.0), (7.55, y1+.012, 3.7), (8.35, y1+.012, 3.7)]; faces(HEAT, hatch, [(0, 1, 2, 3)], False, [[1.]*3]*4, [(.66, 0), (.66, .8), (.74, .8), (.74, 0)]); tint(.8, GUN2); [rod(COAT, a, b, .07) for a, b in zip(hatch, hatch[1:]+hatch[:1])]
def strips(x, o, y0, y1, z0, z1):
    """Rubber strips in the mouth through which the goods line runs."""
    n = lod(7, 5, 0); tint(1., '2a2c2d'); [block(*sorted((x-o*.05, x-o*.07)), y0+(y1-y0)*i/n+.01, y0+(y1-y0)*(i+1)/n-.01, 1.02, z1, COAT) for i in range(n)]; tint(.9, GUN); [rod(COAT, a, b, .08) for a, b in (((x+o*.02, y0, .55), (x+o*.02, y0, z1+.04)), ((x+o*.02, y1, .55), (x+o*.02, y1, z1+.04)), ((x+o*.02, y0-.04, z1+.04), (x+o*.02, y1+.04, z1+.04)))]
RODS2 = [(YP+a*1.42, ZP+b*1.62) for a in (-1, 1) for b in (-1, 1)]
def press2():
    """The press: two dark blocks held together by four polished rods, the container between them and behind it the big white cylinder."""
    for x0, x1, zt, s in ((4.40, 5.60, 5.60, 41), (9.80, 11.0, 5.63, 42)):
        r = case(x0, x1, 3.95, 7.55, .30, [(T, 0), (zt-.42, 0), (zt, .32)], GUN, s, 1., ((0, 6),) if x0 > 9 else ((0, 2),), wide=1.9, tall=2.7, runs=.1); girdle(r[0], T, .42, GUN2, .04); x, o = (x1, 1) if x0 < 9 else (x0, -1); P, Q = ((x, 4.25), (x, 7.25)) if o > 0 else ((x, 7.25), (x, 4.25)); gran.walled(P, Q, T, zt-.42, (.85, 2.15, ZP-.65, ZP+.65), ((x0+x1)/2, YP), GUN, 1., 7)
        x0 < 9 and lug((5.0, 5.75, zt)); [door((x0+.32, 3.95), (x1-.32, 3.95), .70, 1.9, SLATE, 43)] if x0 < 9 else None; [tint(.7, GUN2), far() or [block(x1-.02, x1+.06, y-.10, y+.10, 2.0, 2.3, COAT) for y in (4.5, 7.0)]] if x0 < 9 else None
    signplate((5.0, 3.95, 2.5), (0, -1, 0), .34, .34); signplate((10.4, 3.95, 3.6), (0, -1, 0), .30, .30)
    for y, z in RODS2:
        steel_x((4.05, y, z), [(.06, 0), (.0, .17), (.03, .20), (7.27, .20), (7.30, .17), (7.30, 0)][1:5], 1.05, 26); cover_x((4.05, y, z), .17, -1); cover_x((11.35, y, z), .17, 1)
        for x, s in ((4.40, -1), (11.0, 1)):
            with spot((x, y, z), (s, 0, 0)): tint(.8, STEELP); rev(STAINLESS, [(0, .43), (.05, .43), (.05, .2)], 24); tint(.95, STEELP); rev(STAINLESS, [(.05, .37), (.30, .37), (.33, .33), (.33, .19)], 6)
    r = case(5.55, 14.75, 4.60, 6.90, (.05, .20, .20, .05), [(T, 0), (.82, 0), (.95, .06)], WHITE2, 44, 1., ((0, 6), (1, 6)), tall=.9); girdle(r[0], T, .36, GUN, .03, 1., (6,)); tint(.9, STEELP); far() or [rod(STAINLESS, (7.65, y, .98), (9.75, y, .98), .24, .07) for y in (YP-.95, YP+.95)]; [louvre((a, 4.60), (a+.8, 4.60), .44, .76, 3) for a in (6.0, 7.6, 11.6, 13.2)]
    clad_box(7.62, 9.70, 4.90, 6.60, .95, 1.00, GUN2, 47); far() or [(lambda q, t: hot([q, (q[0]+.02, q[1]+.01, q[2]+.11)], .29, [t, t], lod(22, 12, 6)))(q, t) for q, t in (((8.15, 5.25, 1.0), .30), ((8.55, 5.72, 1.0), .44), ((8.22, 6.12, 1.0), .22), ((8.18, 5.35, 1.112), .50))]
    # container and die
    steel_x((6.10, YP, ZP), [(0, .44), (0, 1.20), (.12, 1.32), (1.45, 1.32), (1.57, 1.20), (1.57, .44)], 1., 56); [paint_x((6.10+a, YP, ZP), [(0, 1.31), (0, 1.40), (.16, 1.40), (.16, 1.31)], GUN, 1., 56) for a in (.16, 1.25)]
    with spot((7.67, YP, ZP), 'X'): tint(.10); rev(BLACK, [(0, .44), (-1.2, .44), (-1.2, 0)], 26); near() and gran.bolts(.0, 1.02, 22, .07, STAINLESS)
    steel_x((5.60, YP, ZP), [(0, .82), (.28, .82), (.28, .46), (.50, .46)], .9, 40); case(6.20, 7.58, 4.88, 6.62, .08, [(.95, 0), (1.95, .12)], GUN, 45, 1., top=False, runs=0.)
    with spot((9.80, YP, ZP), (-1, 0, 0)): tint(.95, STEELP); rev(STAINLESS, [(0, .95), (.12, .95), (.12, .67), (-.5, .67)], 40); near() and gran.bolts(.12, .82, 18, .07, STAINLESS)
    with spot((5.60, YP, ZP), 'X'): tint(.8, GUN2); rev(COAT, [(0, .95), (.05, .95), (.05, .80)], 36)
    with spot((4.40, YP, ZP), (-1, 0, 0)): tint(.8, STEELP); rev(STAINLESS, [(0, .42), (.10, .42), (.10, .20)], 28); tint(.10); rev(BLACK, [(.10, .20), (-.05, .20), (-.05, 0)], 18); near() and gran.bolts(.10, .32, 10, .05, STAINLESS)
    # the cylinder
    c = (11.0, YP, ZP); paint_x(c, [(0, 1.62), (.20, 1.62), (.20, 1.50), (2.75, 1.50), (2.75, 1.66), (3.12, 1.66)], WHITE2, 1., 60); paint_x(c, [(3.12, 1.66), (3.26, 1.46), (3.48, .75)], WHITE2, .95, 60)
    with spot((14.48, YP, ZP), 'X'): cover(0, .75, 'a9a69d', COAT); near() and gran.bolts(.0, .58, 12, .06)
    [paint_x((11.0+a, YP, ZP), [(0, 1.49), (0, 1.565), (.15, 1.565), (.15, 1.49)], GUN, 1., 60) for a in (.72, 1.78)]
    if near():
        with spot((14.12, YP, ZP), 'X'): gran.bolts(.0, 1.56, 30, .085, ZINC); 
        with spot((13.75, YP, ZP), 'X'): gran.bolts(-.001, 1.58, 26, .07, ZINC)
    for a in (11.55, 13.25): q = [(YP-1.05, .95), (YP+1.05, .95), (YP+1.30, 2.35), (YP-1.30, 2.35)]; saddle_x(a, a+.42, q, GUN)
    lug((12.70, YP, ZP+1.49))
def cover_x(p, r, s):
    with spot(p, (s, 0, 0)): cover(0, r, 'a19d98', STAINLESS)
def saddle_x(x0, x1, q, hue):
    """A foot under a lying cylinder: four corners in (y, z), its upper side hidden by the shell."""
    P_ = [V((x, *p)) for x in (x0, x1) for p in q]; mid = sum(P_, V((0, 0, 0)))/8; [clad([P_[i] for i in f], mid, hue, 3+j, 9, 9, .95, None, 0, False) for j, f in enumerate(((0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)))]
def ram2():
    """The ram with its cross-head and the long piston behind it, along its own axis: z = 0 is the tip that pushes the billet."""
    bright([(0, 0), (0, .36), (.42, .36), (.42, .98), (.76, .98), (.76, .62), (3.55, .62), (3.55, 0)][1:], None, 1., 44); cover(0, .36, 'a8763f', STAINLESS, 0, -1)
    with placed(toward(V((1, 0, 0))).inverted().to_4x4()):       # in here x, y and z are the plant's again
        for s in (-1, 1):
            a, b = sorted((s*.55, s*1.62)); clad_box(.44, .75, a, b, -.34, .34, GUN, 51); clad_box(.46, .73, *sorted((s*.84, s*1.06)), .985+.04-ZP, -.33, GUN2, 53)
            tint(.8, STEELP); far() or [box(STAINLESS, (.595, s*1.50, h), (.36, .16, .10)) for h in (-.36, .36)]
def clad_box(x0, x1, y0, y1, z0, z1, hue, seed, v=1.):
    P_ = [V((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; mid = sum(P_, V((0, 0, 0)))/8; [clad([P_[i] for i in f], mid, hue, seed+j, 9, 9, v*(1.05 if j == 4 else 1.), None, 0, False) for j, f in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)))]
def billet2(): hot([(0, 0, -.425), (0, 0, 0), (0, 0, .425)], .40, [.80, .86, .80], lod(26, 14, 8))
def loader2():
    """The arm that carries a billet from the oven to the press: a cradle on a yellow beam that slides north."""
    z = -.54; tint(1., STEELP); [box(STAINLESS, (x, 0, z+.02), (.12, .86, .10)) for x in (-.26, .26)]; far() or [g.hexa(STAINLESS, [V((x+i*.06, s*(.44+j), z+.05+h)) for h in (0, .24) for i, j in ((-1, -.05), (1, -.05), (1, .05), (-1, .05))]) for x in (-.26, .26) for s in (-1, 1)]
    yellow(1.); block(-.17, .17, -.32, 1.45, z-.26, z-.03, COAT); tint(.9, GUN); far() or [block(-.19, .19, a, a+.10, z-.262, z-.02, COAT) for a in (-.33, .56, 1.36)]
def pumphouse2():
    """The pump house rests on the press's rear block, on two brackets on its cylinder and on two posts at the east side. Behind the open deck stand three oil pumps; the roof carries the tank and three pressure bottles."""
    x0, x1, y0, y1, zd, zr = HOUSE2; tint(1., GUN); [(block(x1-.32, x1-.06, y-.13, y+.13, T, zd-.32, COAT), far() or (tint(.8, GUN), block(x1-.45, x1+.0, y-.24, y+.24, T, T+.05, COAT), tint(1., GUN))) for y in (y0+.20, y1-.20)]
    [clad_box(a, a+.45, YP-.75, YP+.75, ZP+1.30, zd-.31, GUN, 60) for a in (12.05, 13.35)]; clad_box(x0, x1, y0, y1, zd-.32, zd, GUN, 61); far() or [rod(COAT, (x1-.19, y0+.3, 4.4), (x1-.19, y0+1.5, zd-.33), .12)]
    west = case(x0+.04, x0+1.10, y0+.04, y1-.02, .22, [(zd, 0), (zr-.12, 0)], WHITE2, 62, top=False, wide=1.2); main_ = case(x0+1.10, x1-.05, y0+1.0, y1-.02, (.02, .22, .22, .02), [(zd, 0), (zr-.12, 0)], WHITE2, 63, 1., ((0, 6),), top=False)
    tint(1., GUN); [block(x-.08, x+.08, y0+.02, y1+.03, zd, zr-.12, COAT) for x in (x0+1.10,)]; [block(x-.07, x+.07, y1-.10, y1+.05, zd, zr-.12, COAT) for x in (12.9, 14.45)]; block(x1-.24, x1-.08, y0+.06, y0+.22, zd, zr-.12, COAT); clad_box(x0-.06, x1+.04, y0-.06, y1+.06, zr-.12, zr, GUN, 64)
    tint(.45, GUN); block(x0+1.18, x1-.3, y0+.985, y0+.998, zd+.1, zr-.3, COAT)
    X = (12.62, 13.32, 14.02); far() or (run([(X[0]-.35, y0+.86, zd+.29), (X[-1]+.30, y0+.86, zd+.29)], .075, STEELP, (False, False)), tint(.9, STEELP), [rod(ZINC, (x, y0+.86, zd+.29), (x, y0+.58, zd+.29), .09) for x in X])
    for x in X: tint(1., GUN); block(x-.27, x+.27, y0+.22, y0+.76, zd, zd+.16, COAT); teal_motor(x, y0+.49, zd+.42, .215, .72); bright_up((x, y0+.49), [(zd+.16, .17), (zd+.42, .17)]); run([(x+.31, y0+.62, zd+.3), (x+.31, y0+.62, 8.35), (x+.31, y0+.99, 8.35)], .05, STEELP, (True, False)); far() or rod(ZINC, (x+.15, y0+.62, zd+.3), (x+.31, y0+.62, zd+.3), .10)
    fence([(x0+1.22, y0+.08, zd), (14.58, y0+.08, zd)]); fence([(15.22, y0+.08, zd), (15.40, y0+.08, zd)]); fence([(x1-.10, y0+.30, zd), (x1-.10, y0+.95, zd)])
    [louvre((b, y1-.02), (a, y1-.02), zd+.7, zr-.7, 9) for a, b in ((11.25, 11.80), (13.1, 14.25))]; louvre((x1-.05, 5.7), (x1-.05, 7.0), zd+.7, zr-.7, 9); signplate((x0+.55, y0+.04, 8.3), (0, -1, 0), .24, .24)
    # the roof
    q = (y0+.06, y1-.04); fence([(x0+.06, q[0], zr), (14.58, q[0], zr)]); fence([(15.22, q[0], zr), (x1-.08, q[0], zr), (x1-.08, q[1], zr), (x0+.06, q[1], zr), (x0+.06, q[0], zr)]); ladder2(14.9, y0-.17, zr+1.1)
    paint_x((11.45, 6.55, zr+.98), [(0, 0), (0, .45), (.13, .66), (.24, .70), (2.36, .70), (2.47, .66), (2.60, .45), (2.60, 0)][1:7], WHITE2, 1., 44); [cover_at((11.45+d, 6.55, zr+.98), (s, 0, 0), .45, 'b5b1a7') for d, s in ((0, -1), (2.60, 1))]; [paint_x((x, 6.55, zr+.98), [(-.05, .695), (-.05, .735), (.05, .735), (.05, .695)], GUN, 1., 44) for x in (11.98, 13.52)]
    [saddle_x(x-.12, x+.12, [(6.05, zr), (7.05, zr), (7.05, zr+.55), (6.05, zr+.55)], GUN) for x in (11.98, 13.52)]; tint(1., GUN); far() or rev_(COAT, (12.75, 6.55, zr+1.66), [(0, .16), (.10, .16), (.14, .10), (.14, 0)], 16); run([(12.75, 5.86, zr+.98), (12.75, 5.50, zr+.98), (12.75, 5.50, zr)], .08, STEELP, (True, True))
    for y in (5.15, 5.90, 6.65): tint(1., GUN); rev_(COAT, (14.85, y, zr), [(0, .36), (.16, .36), (.16, .30)], 24); bright_up((14.85, y), [(zr+.10, .27), (zr+2.05, .27), (zr+2.20, .22), (zr+2.30, .10), (zr+2.42, .10)], 26); cover_at((14.85, y, zr+2.42), (0, 0, 1), .10, 'a19d98'); far() or [rev_(COAT, (14.85, y, zr+h), [(-.04, .27), (-.04, .30), (.04, .30), (.04, .27)], 22) for h in (.75, 1.6) if not tint(1., GUN)]
    run([(14.85, 5.15, zr+2.40), (14.85, 5.15, zr+2.62), (14.85, 6.65, zr+2.62), (14.85, 6.65, zr+2.40)], .05, STEELP, (True, True), .12); far() or run([(14.85, 5.90, zr+2.40), (14.85, 5.90, zr+2.60)], .05, STEELP, (True, False)); far() or run([(14.58, 5.90, zr+.32), (14.30, 5.90, zr+.32), (14.30, 5.90, zr)], .05, STEELP, (True, True))
    # two oil lines to the lift of the oven's door, over the press
    tint(1., GUN); block(8.30, 8.80, 8.36, 8.64, 5.48, 5.72, COAT); [run([(x0+.03, y, 6.42), (x, y, 6.42), (x, 8.50, 6.42), (x, 8.50, 5.72)], .055, STEELP, (True, True), .14) for x, y in ((8.42, 6.75), (8.68, 7.05))]
    # high pressure goes straight down into the cylinder
    [run([(x, YP, zd-.31), (x, YP, ZP+r)], .13, STEELP, (True, True)) for x, r in ((11.50, 1.49), (13.0, 1.49), (14.02, 1.65))]
def bright_up(c, prof, n=28):
    with here(*c): bright(prof, None, 1., n)
def cover_at(p, d, r, hue):
    with spot(p, d): cover(0, r, hue, COAT)
def ladder2(x, y, z1, at=()):
    """The yellow ladder up to a deck and on to a roof, with a cage from three metres up."""
    ladder((x-.25, y, 0), (x+.25, y, 0), T, z1, YELLOW, COAT, (0, -1, 0)); tint(.9, GUN); far() or [bar(COAT, (x+s*.25, y, z), (x+s*.25, y+.18, z), .045) for s in (-1, 1) for z in at or (HOUSE2[4]-.16, HOUSE2[5]-.06)]
def runout2():
    """Hot pipe leaves the press to the west over rollers and is cut; below lies what is finished."""
    z = ZP; tint(1., GUN); [rod(COAT, (2.70, y, z-.36), (4.36, y, z-.36), .08, .16) for y in (5.18, 6.32)]; [block(x-.06, x+.06, y-.06, y+.06, T, z-.44, COAT) for x in (2.80, 4.20) for y in (5.18, 6.32)]; [rod(COAT, (x, 5.18, h), (x, 6.32, h), .08) for x in (2.80, 4.20) for h in (.98, 1.72)]
    for i in range(lod(6, 6, 3)):
        x = 2.88+1.38*(i+.5)/lod(6, 6, 3)-.06
        with spot((x, 5.22, z-.24), 'Y'): bright([(0, .07), (1.06, .07)], None, .85, 14)
    hot([(4.46, YP, z), (3.9, YP, z), (3.3, YP, z), (2.35, YP, z)], .15, [.80, .74, .66, .52], lod(18, 10, 6)); case(2.18, 2.66, 5.30, 6.20, .08, [(T, 0), (2.62, 0)], GUN, 71, top=True); saw = (2.42, YP, z)
    tint(1., WHITE2); [clad_box(2.24, 2.60, *q, 2.62, 3.62, WHITE2, 72) for q in ((5.32, 5.50), (6.0, 6.18))]; clad_box(2.20, 2.64, 5.30, 6.20, 3.62, 3.90, WHITE2, 73); teal_motor(2.42, 5.75, 3.90, .16, .36)
    [rope([(2.72, 5.32+.145*i, h), (4.34, 5.32+.145*i, h)], .066, c, 1., lod(8, 5, 4)) for h, c, k in ((1.09, 'b9b6b0', 7), (1.83, COPPERW, 7), (1.945, COPPERW, 5)) for i in range(k)]
BED2 = (3.90, 12.30, 1.10, 3.40)
DIES2 = (4.02, 5.60, 7.20, 8.80, 10.40)
def drums2():
    """The bed with five drums, the die posts and the copper wire. A frame with clear panes keeps hands out."""
    x0, x1, y0, y1 = BED2; z = DZ; r = case(x0, x1, y0, y1, .16, [(T, 0), (z-.10, 0), (z, .08)], WHITE2, 80, tall=.95); girdle(r[0], T, .46, GUN, .035)
    for i in range(5): a = 4.25+1.62*i; louvre((a, y0), (a+1.15, y0), .56, .90, 4, GUN2, GUN)
    [tall_drum(x) for x in XS]; dies(DIES2, z, WHITE2); wire_line(DIES2, COPPERW)
    zg = 3.72; X = [x0+.08+(x1-x0-.16)*i/4 for i in range(5)]; fy, by = y0+.10, y1-.10; tint(1., GUN); w = lod(.07, .08, .10)
    [rod(COAT, (x, fy, z), (x, fy, zg), w) for x in X]; [rod(COAT, (x, by, z), (x, by, zg), w) for x in (X[0], X[2], X[4])]; [rod(COAT, (X[0]-.03, y, zg), (X[4]+.03, y, zg), w*1.15) for y in (fy, by)]; [rod(COAT, (x, fy, zg), (x, by, zg), w) for x in (X[0], X[2], X[4])]; far() or [rod(COAT, (a, y, z+.04), (b, y, z+.04), w*.8) for a, b, y in ((X[0], X[4], fy),)]
    [pane([(a+.04, fy, z+.05), (b-.04, fy, z+.05), (b-.04, fy, zg-.04), (a+.04, fy, zg-.04)], ((.10, .26, .25), None, (.45, .30, .22), None)[i]) for i, (a, b) in enumerate(zip(X, X[1:]))]; pane([(X[4], fy+.04, z+.05), (X[4], by-.04, z+.05), (X[4], by-.04, zg-.04), (X[4], fy+.04, zg-.04)], None); pane([(X[0], by-.04, z+.05), (X[0], fy+.04, z+.05), (X[0], fy+.04, zg-.04), (X[0], by-.04, zg-.04)], None)
    [die_ring(c, (s, 0, 0), .10, .04) for c, s in (((X[0], YW, ZW), -1), ((X[4], 1.50, 1.845), 1))]
def dies(X, z, hue):
    """The slim posts that hold the dies between the drums."""
    for i, x in enumerate(X): clad_box(x-.12, x+.12, YW-.13, YW+.17, z-.02, 2.36, hue, 90+i); [die_ring((x+s*.12, YW, ZW), (s, 0, 0), .095, .045) for s in (-1, 1)]; near() and (tint(1., STEELP), gran.heads([(V((x, YW-.13, h)), V((0, -1, 0)), UP) for h in (1.3, 2.22)], .05, ZINC))
def wire_line(X, hue):
    ends = [(ROD2, YW, ZW-.02), *[p for x in X for p in ((x-.15, YW, ZW), (x+.15, YW, ZW))], (XS[-1], YW, ZW)]; [rope([a, b], .026, hue, 1.1, None, None, (.030, .045)) for a, b in zip(ends[::2], ends[1::2])]
ROD2 = 3.05
def rodcoil2():
    """The copper rod the wire is made from, on a turntable."""
    c = (ROD2, YW+.55); tint(1., GUN); rev_(COAT, (*c, T), [(0, .60), (.24, .60), (.30, .54), (.30, 0)], 30); tint(.95, STEELP); rev_(ZINC, (*c, T), [(.3, .06), (2.2, .06), (2.2, 0)], 10); spin((*c, T+.30), .36, .55, 1.62, .088, COPPERW, 1., 34, 6)
def harp2():
    """Two white masts with dark guide strips, a dark head across them, feet with braces. Two brackets tie them to the pump house."""
    for i, y in enumerate((MA, MB)):
        case(XH-.36, XH+.36, y-.20, y+.20, .07, [(T, 0), (15.72, 0)], WHITE2, 100+i, top=False, wide=1., tall=2.6, runs=.04); clad_box(XH-1.45, XH+1.45, y-.17, y+.17, T, .50, GUN, 102+i); s = -1 if y == MA else 1
        [strut((XH+k*1.25, y, .46), (XH+k*.34, y, 2.45), .17, WHITE2) for k in (-1, 1)]; tint(.85, GUN); [rod(COAT, (XH+k*.375, y, 1.2), (XH+k*.375, y, 12.4), .16, .05) for k in (-1, 1)]; near() and (tint(.9, STEELP), gran.heads([(V((XH+q, y, .50)), UP, V((1, 0, 0))) for q in (-1.35, -.7, .7, 1.35)], .09, ZINC))
        for z in (ZT, ZB):
            clad_box(XH-.44, XH+.44, *sorted((y-s*.19, y-s*.27)), z-.30, z+.30, GUN, 104)
            with spot((XH, y+s*.20, z), (0, s, 0)): tint(1., GUN2); rev(COAT, [(0, .27), (.14, .27), (.18, .23)], 26); cover(.18, .23, SLATE, COAT); near() and gran.bolts(.18, .17, 8, .04, COAT)
    tint(.9, STEELP); [rod(STAINLESS, (XH, MA, z), (XH, MB, z), .20) for z in (ZT, ZB)]
    case(XH-.52, XH+.52, MA-.30, MB+.30, .10, [(15.70, 0), (16.12, 0), (16.36, .14)], GUN, 106, 1.05, foot=True, runs=0.)
    for z in (6.0, 8.82): clad_box(XH-.20, XH+.20, MB+.19, HOUSE2[2]+.02, z, z+.30, GUN, 107); far() or clad_box(XH-.42, XH+.42, MB-.24, MB+.24, z-.05, z+.35, GUN, 108)
def strut(a, b, w, hue):
    """A slanting painted prop."""
    a, b = V(a), V(b); x, y, z = g.frame(a, b); q = [e+x*i*w/2+z*j*w/2 for e in (a, b) for i, j in SQUARE]; mid = (a+b)/2; [clad([q[i] for i in f], mid, hue, 5+k, 9, 9, 1., None, 0, False) for k, f in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))]
def harpwire2():
    strands(); o = THICK+.004; t = tangent((XS[-1], ZW), (XH, ZB), RB+o, -1); rope([(XS[-1], YW, ZW), (t[0], YS[0], t[1])], .026, COPPERW, 1.1, None, None, (.030, .045)); x = XH-RB-o; y = YS[-1]; c = (x+.55, y-.44); rope([(x, y, ZB), (x, y, 1.95), (x+.18, y-.12, .80)], .026, COPPERW, 1.1, None, None, (.030, .045))
    spin((*c, T+.14), .30, .58, .60, .07, COPPERW, 1., 32, 9); tint(1., GUN); rev_(COAT, (*c, T), [(0, .64), (.14, .64), (.14, 0)], 28)
def extruder2():
    """The plastic extruder: motor and gearbox, a heated steel barrel, the hopper with its feed pipe, a hood over the die and an open trough of water."""
    x, z = 1.30, 1.55; r = case(.62, 1.98, 6.90, 7.95, .14, [(T, 0), (2.05, 0), (2.28, .18)], WHITE2, 120, wide=2.); girdle(r[0], T, .50, GUN, .03); teal_motor(x, 7.42, 2.28, .27, .62); louvre((.62, 7.75), (.62, 7.1), .8, 1.6, 5)
    with spot((x, 6.9, z), (0, -1, 0)):
        bright([(0, .45), (.16, .45), (.16, .27), (3.10, .27), (3.10, .42), (3.42, .42), (3.50, .22)], None, 1., 34); tint(.12); cover(3.5, .22, '17191a'); near() and gran.bolts(.16, .37, 12, .06, STAINLESS)
        for a in (1.05, 1.62, 2.19, 2.76)[:lod(4, 4, 4)]: paint_local([(a-.21, .27), (a-.21, .355), (a+.21, .355), (a+.21, .27)], GUN, 30); near() and (tint(1., STEELP), [box(ZINC, (.36, 0, a+q), (.05, .10, .05)) for q in (-.14, .14)])
    with here(x, 6.35): bright([(1.78, .17), (2.05, .17), (2.62, .58), (4.72, .58), (4.86, .48), (4.95, .20), (5.02, .20)], None, 1., 36); cover(5.02, .20, 'a19d98', STAINLESS); tint(1., GUN); [rev(COAT, [(q-.05, .575), (q-.05, .63), (q+.05, .63), (q+.05, .575)], 32) for q in (2.72, 4.25)]
    tint(1., GUN); [block(x+s*.66-.05, x+s*.66+.05, y-.05, y+.05, T, 2.76, COAT) for s in (-1, 1) for y in (6.02, 6.68)]; [rod(COAT, (x+s*.66, 6.02, h), (x+s*.66, 6.68, h), .07) for s in (-1, 1) for h in (1.0, 2.66)]
    for y in (4.45,): [block(x+s*.40-.05, x+s*.40+.05, y-.06, y+.06, T, 1.10, COAT) for s in (-1, 1)]; block(x-.5, x+.5, y-.08, y+.08, 1.06, z-.27, COAT)
    run([(2.05, 8.95, 2.94), (2.05, 8.95, 5.55), (x, 8.95, 5.55), (x, 6.35, 5.55), (x, 6.35, 5.0)], .11, STEELP, (True, True), .28)
    # hood and trough
    y0, y1 = 2.72, 3.58; q = [V((a, b, h)) for h, i in ((2.32, 0), (2.44, 0), (2.92, .32)) for a, b in ((.84+i, y0+i), (1.76-i, y0+i), (1.76-i, y1-i), (.84+i, y1-i))]; mid = V((x, 3.15, 2.5)); [steel_quad((q[k+i], q[k+(i+1) % 4], q[k+4+(i+1) % 4], q[k+4+i]), mid, k+i) for k in (0, 4) for i in range(4)]; tint(.25, GUN); faces(COAT, [v+UP*.015 for v in q[:4]], [(3, 2, 1, 0)])
    with here(x, (y0+y1)/2): bright([(2.86, .13), (5.55, .13)], None, 1., 20); lid([(5.60, .22), (5.65, .22), (5.80, .04), (5.80, 0)], GUN, 22); cover(5.60, .22, GUN2, COAT, 0, -1); far() or (tint(.8, STEELP), [rod(ZINC, polar(.11, t, 5.5), polar(.11, t, 5.63), .025) for t in (0, 2.1, 4.2)], [rev(COAT, [(h-.03, .13), (h-.03, .165), (h+.03, .165), (h+.03, .13)], 16) for h in (4.2,) if not tint(1., GUN)])
    tint(1., GUN); [block(a-.035, a+.035, b-.035, b+.035, T, 2.34, COAT) for a in (.88, 1.72) for b in (y0+.04, y1-.04)]
    x0, x1, y0, y1 = .78, 1.82, .55, 3.10; trough(x0, x1, y0, y1, .70, 1.32, STEELP); tint(1., GUN); [block(a-.045, a+.045, b-.045, b+.045, T, .72, COAT) for a in (.90, 1.70) for b in (.75, 2.0, 2.92)]; far() or [rod(COAT, (a, .75, .40), (a, 2.92, .40), .06) for a in (.90, 1.70)]
    for k in (-.22, 0, .22): bar_round([(x+k, 3.42, z), (x+k, 3.18, z-.03), (x+k, 2.80, 1.22), (x+k, 2.50, 1.17), (x+k, .72, 1.17)], .045, 'd2cfc6')
def paint_local(prof, hue, n, v=1.):
    c = lin(hue, v); at = PLACE[-1].to_3x3(); smooth(COAT, prof, n, lambda a, out, up: (lambda w: [min(1., x*(.74+.30*w.z)) for x in c])(at @ V((math.cos(a)*out, math.sin(a)*out, up))), .25)
def steel_quad(q, mid, seed=1, v=1.):
    """A flat sheet of brushed steel with bands of light across it."""
    gran.plate([V(p) for p in q], mid, v, seed)
def trough(x0, x1, y0, y1, z0, z1, hue):
    """An open steel trough full of water."""
    mid = V(((x0+x1)/2, (y0+y1)/2, z0)); C = lambda i, z: [V(p) for p in ((x0+i, y0+i, z), (x1-i, y0+i, z), (x1-i, y1-i, z), (x0+i, y1-i, z))]; A_, B_, C_, D_ = C(0, z0), C(0, z1), C(.07, z1), C(.07, z0+.05); [steel_quad((A_[i], A_[(i+1) % 4], B_[(i+1) % 4], B_[i]), mid, i+2) for i in range(4)]; tint(.95, STEELP); faces(STAINLESS, B_+C_, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]); tint(.5, STEELP); faces(STAINLESS, C_+D_, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]); tint(.3, STEELP); faces(STAINLESS, A_, [(3, 2, 1, 0)])
    w = C(.068, z1-.12); faces(WATER, w, [(0, 1, 2, 3)], False, [[1.]*3]*4, [(p.x*.5, p.y*.5) for p in w])
def frames2():
    """Finished aluminium window frames with a thermal break, in a rack."""
    x, w, h = 2.14, 1.12, 1.62; tint(1., GUN); [block(x-.06, x+w+.06, y-.05, y+.05, T, .28, COAT) for y in (.56, 1.24)]; [block(a-.04, a+.04, y-.03, y+.03, T, 1.5, COAT) for a in (x-.10, x+w+.10) for y in (.48, 1.32)]; far() or [rod(COAT, (a, .48, 1.46), (a, 1.32, 1.46), .05) for a in (x-.10, x+w+.10)]; [block(a-.04, a+.04, .5, 1.3, .28, .33, COAT) for a in (x+.2, x+w-.2)]
    for i in range(5):
        y = .60+.15*i; h_ = .322; hue = ('c9c8c4', 'a7a9aa', '4b5258')[i % 3]; tint(1., hue); [rod(COAT, (x+q, y, h_), (x+q, y, h_+h), .075, .06) for q in (.04, w/2, w-.04)]; [rod(COAT, (x, y, h_+h*q), (x+w, y, h_+h*q), .06, .075) for q in (.025, .55, .975)]; near() and (tint(.5, '2a2c2d'), [rod(COAT, (x+.02, y, h_+h*q+.043), (x+w-.02, y, h_+h*q+.043), .02, .012) for q in (.025,)])
def grade2():
    draws = [ground2, table2, back2, oven2, press2, pumphouse2, runout2, drums2, rodcoil2, harp2, harpwire2, extruder2, frames2]
    moving = moving_common(None, 8)+[('DrawingRam', (RX, YP, ZP), (1, 0, 0), ram2), ('DrawingBillet', (BX, YP, ZP), (1, 0, 0), billet2), ('DrawingLoader', (BX, YP, ZP), None, loader2)]
    return draws, moving


# ------------------------------------------------------------------ grade 3: driverless
WHITE3 = 'b4aea1'
HALL3 = [(3.75, T), (3.75, 5.0), (5.05, 8.1), (7.5, 8.1), (8.6, 6.0), (9.8, 4.2), (9.8, T)]       # the hall's outline, seen from the west: y and height
ZP3 = 4.55                                                   # the press's axis; its y is YP as before
BX3, RX3 = 8.175, 8.70
BAY = (5.50, 9.60)
SHOULDER, ARM1, ARM2, HAND = (8.175, 6.0, 7.30), 1.35, 1.45, (5.75, 5.12)       # the robot hangs from the roof: its shoulder, its two links, the hand's y and height at rest
TOWER = (12.42, 15.70, 4.20, 8.20, 12.60)
HEAD3 = (12.35, 5.70, 14.65)                                 # where the curing pipe begins, and
TAIL3 = (2.62, 5.70, 9.70)                                   # where it ends, level
def curve3(x): return TAIL3[2]+(HEAD3[2]-TAIL3[2])*((x-TAIL3[0])/(HEAD3[0]-TAIL3[0]))**2
def ground3(): ground([((8, 5.7), 4., .2), ((1.4, 2.), 1.6, .3), ((13., 6.), 3., .2), ((8., .6), 4., .12)])
def table3():
    for x0, x1 in ((0, 2.84), (14.56, 16)): roller_table(x0, x1, 9., COAT, GUN, 1., .78, 1.4)
    z = BELT+.03
    for i in range(4): tint(1., ('c9c8c4', '4b5258')[i % 2]); a, b, c, d = 14.66, 15.86, 8.70+.015*i, 9.30-.015*i; h = z+.065*i; far() and i < 3 or [rod(COAT, u, w, .075, .055) for u, w in (((a, c, h), (b, c, h)), ((a, d, h), (b, d, h)), ((a+.03, c, h), (a+.03, d, h)), ((b-.03, c, h), (b-.03, d, h)), (((a+b)/2, c, h), ((a+b)/2, d, h)))]
def prism(Q, x0, x1, hue, seed, caps='WE', skip=(), **k):
    """A body with one outline all along x; `Q` lists (y, height) from the front foot over the roof to the back foot."""
    mid = V(((x0+x1)/2, sum(a for a, _ in Q)/len(Q), sum(b for _, b in Q)/len(Q)))
    for i, ((a, b), (c, d)) in enumerate(zip(Q, Q[1:])):
        if i not in skip: clad(((x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)), mid, hue, seed*7+i, **k)
    for x, side in ((x0, 'W'), (x1, 'E')):
        if side in caps: P_ = [V((x, a, b)) for a, b in Q]; n = tuple(range(len(Q))); tint(.94, hue); up = (P_[1]-P_[0]).cross(P_[2]-P_[0]).x; faces(COAT, P_, [n if (up > 0) == (side == 'E') else n[::-1]])
def grown(d): return [(a+(d if a > 6 else -d), b+(d if b > 1 else 0)) for a, b in HALL3]
def slope_louvre(x0, x1, a, b, n):
    """Broad slats in a sloping wall; `a` and `b` are its foot and head (y, height)."""
    a, b = V((0, *a)), V((0, *b)); u = (b-a).normalized(); o = V((0, -u.z, u.y)); X = V((1, 0, 0)); L = (b-a).length; faces(COAT, [a+X*x0+o*.012, a+X*x1+o*.012, b+X*x1+o*.012, b+X*x0+o*.012], [(0, 1, 2, 3)], False, [lin('16191a')]*4); tint(1., GUN); F = [a+X*x0, a+X*x1, b+X*x1, b+X*x0]; [bar(COAT, p+o*.03, q+o*.03, .10) for p, q in zip(F, F[1:]+F[:1])]
    k = lod(n, n, n//3); h = L/k; tint(.9, SLATE); [g.hexa(COAT, [X*x+a+u*(h*(i+q))+o*w for x in (x0+.04, x1-.04) for q, w in ((.80, .015), (.86, .03), (.22, .10), (.16, .085))]) for i in range(k)]
def hall3():
    """The white hall over the press with its dark ribs. One bay of it is glass from the floor to the ridge."""
    sk = dict(wide=1.15, tall=1.7, runs=.12); [prism(HALL3, a, b, WHITE3, i, '', **sk) for a, b, i in ((3.14, 5.18, 1), (9.92, 12.2, 2))]; [prism(grown(.10), a, b, GUN, 3+i, wide=3., tall=2.6, runs=0.) for i, (a, b) in enumerate(((2.90, 3.14), (5.18, 5.50), (9.60, 9.92), (12.20, 12.42)))]
    tint(1., GUN); [block(a, b, 3.68, 3.76, T, .62, COAT) for a, b in ((3.14, 5.18), (9.92, 12.2))]; [block(a, b, 9.79, 9.87, T, .62, COAT) for a, b in ((3.14, 5.18), (5.5, 9.6), (9.92, 12.2))]
    x0, x1 = BAY; prism([(3.80, T), (3.80, .90), (7.40, .90)], x0, x1, GUN2, 9, '', wide=2., runs=0.); prism([(7.40, 8.04), (7.5, 8.1), (8.6, 6.0), (9.8, 4.2), (9.8, T)], x0, x1, WHITE3, 10, '', wide=1.4, tall=1.7, runs=.12); prism([(6.50, 7.98), (6.50, 8.1), (7.5, 8.1)], x0, x1, WHITE3, 11, '', wide=1.4, runs=0.); tint(.8, GUN2); block(x0, x1, 6.5, 7.4, 7.94, 7.98, COAT)
    # the back wall of the bay: brushed steel, in it the glowing hatch the robot takes the billets from
    P, Q = (x0, 7.40), (x1, 7.40); hole = (BX3-x0-.62, BX3-x0+.62, 4.00, 5.58); mid = (7.5, 9.); [steel_quad(((a, 7.40, c), (b, 7.40, c), (b, 7.40, d), (a, 7.40, d)), (7.5, 9., 4.), 3+i, 1.35) for i, (a, b, c, d) in enumerate(((x0, x0+hole[0], .90, 7.95), (x0+hole[1], x1, .90, 7.95), (x0+hole[0], x0+hole[1], .90, hole[2]), (x0+hole[0], x0+hole[1], hole[3], 7.95)))]
    a, b, lo, hi = x0+hole[0], x0+hole[1], hole[2], hole[3]; F = [V((u, 7.40, h)) for u, h in ((a, lo), (b, lo), (b, hi), (a, hi))]; K = [V((v.x, 8.55, v.z)) for v in F]; [faces(HEAT, [F[i], F[(i+1) % 4], K[(i+1) % 4], K[i]], [(3, 2, 1, 0)], False, [[1.]*3]*4, [(.52, 0), (.52, .9), (.76, .9), (.76, 0)]) for i in range(4)]; faces(HEAT, K, [(0, 1, 2, 3)], False, [[1.]*3]*4, [(.74, 0), (.74, 1), (.82, 1), (.82, 0)]); tint(.9, STEELP); block(BX3-.50, BX3+.50, 6.66, 7.42, 4.07, 4.155, STAINLESS); tint(1., GUN2); far() or [rod(COAT, (BX3+q*.38, 6.80, 4.06), (BX3+q*.38, 7.40, 3.55), .08) for q in (-1, 1)]; [rod(COAT, u, w, .12, .10) for u, w in zip(F, F[1:]+F[:1])]
    far() or [rod(COAT, (x, 7.37, 1.0), (x, 7.37, 7.9), .09, .06) for x in (6.35, 9.30)]
    # glass and its bars
    L = [(3.80, .90), (3.80, 2.30), (3.80, 3.65), (3.78, 5.0), (4.20, 6.02), (4.63, 7.04), (5.06, 8.05), (6.50, 8.05)]; X = [x0+(x1-x0)*i/4 for i in range(5)]; tint(1., GUN); w = lod(.07, .08, .11)
    for (a, b), (c, d) in zip(((3.80, .90), (3.78, 5.0), (5.06, 8.05)), ((3.78, 5.0), (5.06, 8.05), (6.50, 8.05))): tint(1., GUN); [rod(COAT, (x, a, b), (x, c, d), w, w*1.3) for x in X[1:-1]]; pane([(x0, a, b), (x1, a, b), (x1, c, d), (x0, c, d)], (.10, .14, .16) if d > 7 and b < 7 else (.55, .20, .12) if b < 1 else None)
    tint(1., GUN); [rod(COAT, (x0, *q), (x1, *q), w, w*(1.5 if i in (0, 3, 6, 7) else 1.)) for i, q in enumerate(L) if not far() or i in (0, 3, 5, 6, 7)]
    # louvres, doors, the back
    slope_louvre(10.35, 11.75, (4.05, 5.72), (4.76, 7.42), 9); [door((a, 3.75), (b, 3.75), .75, 4.2, 'bdb8ad', 12, 1, True) for a, b in ((3.55, 4.80), (10.40, 11.70))]
    [louvre((b, 9.8), (a, 9.8), .95, 3.5, 11) for a, b in ((3.5, 4.8), (10.4, 11.8))]; tint(1., GUN); [rod(COAT, a, b, .13) for a, b in (((6.2, 9.82, .62), (6.2, 9.82, 3.45)), ((8.9, 9.82, .62), (8.9, 9.82, 3.45)), ((6.14, 9.82, 3.45), (8.96, 9.82, 3.45)))]
    for i in range(lod(9, 9, 1)): n = lod(9, 9, 1); z = .66+2.75*i/n; steel_quad(((8.86, 9.815, z), (6.24, 9.815, z), (6.24, 9.83, z+2.75/n-.02), (8.86, 9.83, z+2.75/n-.02)), (7.5, 8, 2), 3, .85)
    signplate((9.25, 9.8, 1.7), (0, 1, 0)); signplate((3.3+.0, 9.8, 1.7), (0, 1, 0), .22, .22)
    # the roof: the fan's ring, a hatch
    with here(*FAN3[:2], 8.1): tint(1., STEELP); bright([(0, .66), (.06, .66), (.10, .58), (.42, .58), (.42, .53), (.05, .53)], None, .9, 36); cover(.05, .53, '17191a'); near() and (tint(.8, STEELP), [rod(ZINC, polar(.55, a, .40), polar(.55, a+math.pi, .40), .022) for a in (0, math.pi/3, 2*math.pi/3)], g.torus(ZINC, (0, 0), .40, .34, .012, 20, 4))
    clad_box(3.45, 4.85, 6.35, 7.30, 8.10, 8.26, GUN, 13); near() and [block(3.55+.44*i, 3.90+.44*i, 6.45, 7.2, 8.26, 8.29, COAT) for i in range(3) if not tint(1., SLATE)]
    # mouths of the goods line
    for x, o in ((2.90, -1),): clad_box(x-.03, x+.0, 8.40, 9.60, .55, 1.80, GUN2, 14); strips(x-.03, o, 8.50, 9.50, .62, 1.72)
FAN3 = (11.1, 6.55, 8.36)
def fan3():
    """The blades of the roof fan, round their own axis."""
    tint(.9, STEELP); rev(ZINC, [(-.10, .11), (.06, .11), (.06, 0)], 14); n = lod(7, 7, 4); q = 1. if not far() else 1.5
    for i in range(n): a = math.tau*i/n; u, s = polar(1, a), polar(1, a+math.pi/2); faces(ZINC, [u*.08-s*.06*q+UP*-.06, u*.49-s*.13*q+UP*-.07, u*.49+s*.13*q+UP*.05, u*.08+s*.06*q+UP*.02], [(0, 1, 2, 3)], False, [[v*k for v in lin('b0aca6')] for k in (.6, .8, 1.05, .8)])
RODS3 = [(YP+a*1.05, ZP3+b*1.55) for a in (-1, 1) for b in (-1, 1)]
def press3():
    """The press behind the glass: die block, four polished rods, container; behind it the ram comes out of the rib."""
    x0, z = BAY[0], ZP3; case(x0+.10, x0+.86, 4.45, 7.05, .20, [(.90, 0), (6.36, 0), (6.62, .20)], GUN, 21, 1., wide=1.6, tall=2.4, runs=0.)
    for q in RODS3: steel_x((x0+.86, *q), [(0, .17), (BAY[1]-x0-.86, .17)], 1.05, 24); far() or [steel_x((x, *q), [(0, .26), (.14, .26), (.14, .17)] if x < 8 else [(0, .17), (0, .26), (.14, .26)], .8, 6) for x in (x0+.86, BAY[1]-.14)]
    steel_x((6.36, YP, z), [(0, .7), (.12, .7), (.12, 1.06), (.22, 1.17), (1.20, 1.17), (1.30, 1.06), (1.30, .43)], 1., 52); [paint_x((6.36+a, YP, z), [(0, 1.16), (0, 1.24), (.14, 1.24), (.14, 1.16)], GUN, 1., 52) for a in (.30, .98)]
    with spot((7.66, YP, z), 'X'): tint(.10); rev(BLACK, [(0, .43), (-1.0, .43), (-1.0, 0)], 24); near() and gran.bolts(.0, .86, 18, .06, STAINLESS)
    saddle_x(6.6, 7.55, [(YP-.80, .90), (YP+.80, .90), (YP+.80, 3.75), (YP-.80, 3.75)], GUN2)
    with spot((BAY[1], YP, z), (-1, 0, 0)): tint(.95, STEELP); rev(STAINLESS, [(0, 1.02), (.10, 1.02), (.10, .60)], 40); tint(.12); rev(BLACK, [(.10, .60), (-.05, .60), (-.05, 0)], 28); near() and gran.bolts(.10, .84, 18, .06, STAINLESS)
def ram3():
    """The ram, along its own axis: z = 0 is the tip."""
    bright([(0, .33), (.30, .33), (.30, .74), (.50, .74), (.50, .55), (2.30, .55)], None, 1., 40); cover(0, .33, 'a8763f', STAINLESS, 0, -1)
def billet3(): hot([(0, 0, -.425), (0, 0, 0), (0, 0, .425)], .38, [.80, .86, .80], lod(24, 12, 7))
def elbow3(y, z):
    """The robot's elbow for a hand at (y, z): towards the front of the plant."""
    dy, dz = y-SHOULDER[1], z-SHOULDER[2]; d = math.hypot(dy, dz); a = (ARM1**2-ARM2**2+d*d)/(2*d); h = math.sqrt(max(0., ARM1**2-a*a)); uy, uz = dy/d, dz/d; return SHOULDER[1]+uy*a+uz*h, SHOULDER[2]+uz*a-uy*h
ORANGE3 = 'f57d1a'       # the robot stands in shade behind glass: a clean orange with a little light of its own, or it looks like terracotta
def link3(a, b, w0, w1, hue=ORANGE3):
    """One arm of the robot in the plane across the press: a tapering casting with a round joint at its head."""
    a, b = V((0, *a)), V((0, *b)); d = (b-a).normalized(); s = V((0, -d.z, d.y)); X = V((1, 0, 0)); P_ = [p+X*i*w*.42+s*j*w*.5 for p, w in ((a, w0), (b, w1)) for i, j in SQUARE]; mid = (a+b)/2; c = lin(hue); tint(1., hue); faces(ARM, P_, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False, [[x*k for x in c] for k in (.95, .95, 1.05, 1.05)*2])
    with spot(a-X*w0*.62, 'X'): tint(1., hue); rev(ARM, [(0, 0), (0, w0*.60), (w0*1.24, w0*.60), (w0*1.24, 0)], 16); near() and (tint(1., GUN2), rev(COAT, [(-.03, 0), (-.03, w0*.36), (0, w0*.36)], 12), rev(COAT, [(w0*1.24, w0*.36), (w0*1.24+.03, w0*.36), (w0*1.24+.03, 0)], 12))
E3 = elbow3(*HAND)
def arm3a(): link3((0, 0), (E3[0]-SHOULDER[1], E3[1]-SHOULDER[2]), .46, .36)
def arm3b(): link3((0, 0), (HAND[0]-E3[0], HAND[1]-E3[1]), .36, .24)
def hand3():
    """The wrist and two jaws round the billet; the hand stays level."""
    with spot((-.13, 0, 0), 'X'): tint(1., GUN2); rev(COAT, [(0, 0), (0, .13), (.26, .13), (.26, 0)], 14)
    tint(1., GUN); box(COAT, (0, 0, -.115), (.34, .60, .10)); h = ZP3-HAND[1]; tint(.9, STEELP); [bar(STAINLESS, a, b, .16, .05) for s in (-1, 1) for a, b in (((0, s*.29, -.14), (0, s*.46, h+.12)), ((0, s*.46, h+.14), (0, s*.44, h-.06)))]
def rail3():
    """What the robot hangs from: a girder between the two ribs and its turning head."""
    tint(1., GUN); x, y, z = SHOULDER; block(BAY[0], BAY[1], y-.13, y+.13, 7.72, 7.94, COAT); tint(1., ORANGE3); block(x-.34, x+.34, y-.24, y+.24, 7.50, 7.74, ARM); [block(x+s*.30-.05, x+s*.30+.05, y-.20, y+.20, z-.18, 7.54, ARM) for s in (-1, 1)]
GAL = (3.00, 12.10, .85, 3.25)
DIES3 = (3.29, *(4.0+1.42*i+.71 for i in range(5)))
ROD3 = 3.13
def drums3():
    """Six drums in a gallery of clear glass along the front."""
    x0, x1, y0, y1 = GAL; z = DZ; r = case(x0, x1, y0, y1, .32, [(T, 0), (z-.07, 0), (z, .05)], WHITE3, 80, tall=1.); girdle(r[0], T, .44, GUN, .04); near() and [door((a, y0), (a+.9, y0), .54, .90, 'bdb8ad', 81+i) for i, a in enumerate((3.75, 5.15, 6.55, 7.95, 9.35, 10.7))]
    [tall_drum(x) for x in XS]; dies(DIES3[1:], z, WHITE3); clad_box(3.16, 3.42, YW-.16, YW+.20, z-.02, 2.42, GUN, 88); die_ring((3.42, YW, ZW), (1, 0, 0), .10, .05); ends = [(3.44, YW, ZW), *[p for x in DIES3[1:] for p in ((x-.15, YW, ZW), (x+.15, YW, ZW))], (XS[-1], YW, ZW)]; [rope([a, b], .026, COPPERW, 1.1, None, None, (.030, .045)) for a, b in zip(ends[::2], ends[1::2])]
    zg = 3.74; C = gran.outline(x0+.06, x1-.06, y0+.06, y1-.06, .30, 0.); at = lambda i, h: V((*C[i % 8].xy, h)); w = lod(.07, .08, .10); tint(1., GUN); [rod(COAT, at(i, z), at(i, zg), w) for i in range(8)]; X = (4.85, 6.65, 8.45, 10.25); [(rod(COAT, (x, y0+.06, z), (x, y0+.06, zg), w*.9), rod(COAT, (x, y0+.06, zg), (x, y1-.06, zg), w*.9)) for x in X]; far() or [rod(COAT, (x, y1-.06, z), (x, y1-.06, zg), w*.9) for x in X[::3]]
    tint(1.05, WHITE3); [bar(COAT, at(i, zg+.02), at(i+1, zg+.02), .13, .13) for i in range(8)]
    for i in range(8): i != 4 and pane([at(i, z+.02), at(i+1, z+.02), at(i+1, zg-.04), at(i, zg-.04)], None if i else (.06, .07, .05))
    gran.see([at(i, zg+.03) for i in range(8)], CLEAR); die_ring((x1-.06, YW, ZW), (1, 0, 0), .10, .05)
def harp3():
    """Two pale masts that widen at their feet, a dark head across them, three brackets to the tower."""
    for i, y in enumerate((MA, MB)):
        s = -1 if y == MA else 1; case(XH-.45, XH+.45, y-.22, y+.22, .10, [(T, -.32), (1.45, -.10), (2.45, 0), (23.12, .07)], WHITE3, 100+i, top=False, wide=1.2, tall=2.9, runs=.10); clad_box(XH-1.15, XH+1.15, *((max(.03, y-.70), y+.62) if s < 0 else (y-.62, y+.62)), T, T+.08, GUN, 102+i)
        near() and (tint(.9, STEELP), gran.heads([(V((XH+a, y+b, T+.08)), UP, V((1, 0, 0))) for a in (-1.02, -.5, .5, 1.02) for b in (-.52, .52)], .10, ZINC)); tint(1., GUN2); [rod(COAT, (XH, y+k*.212, 2.75), (XH, y+k*.170, 18.6), .20, .06) for k in (-1, 1)]
        for z, R_ in ((ZT, RT), (ZB, RB)):
            with spot((XH, y+s*.20, z), (0, s, 0)): bright([(-.09, .30), (.16, .30), (.20, .26)], None, .95, 30); cover(.20, .26, 'a5a09a', STAINLESS); near() and gran.bolts(.20, .19, 8, .04, STAINLESS)
            with spot((XH, y-s*.19, z), (0, -s, 0)): tint(1., GUN); rev(COAT, [(0, .32), (.09, .32), (.09, .1)], 24)
    tint(.95, STEELP); [rod(STAINLESS, (XH, MA, z), (XH, MB, z), .22) for z in (ZT, ZB)]
    case(XH-.60, XH+.60, MA-.34, MB+.34, .14, [(23.10, 0), (23.62, 0), (23.88, .18)], GUN, 106, 1.05, foot=True, runs=0.)
    for z in (6.10, 9.30, 12.02): clad_box(XH-.24, XH+.24, MB+.20, TOWER[2]+.03, z, z+.36, GUN, 107); far() or clad_box(XH-.52, XH+.52, MB-.27, MB+.27, z-.06, z+.42, GUN, 108)
def tower3():
    """The extruder tower with its three dark bands, windows to the south, louvres and a hatch to the east, the ladder up to the platform."""
    x0, x1, y0, y1, zp = TOWER; k = .5; mid = V(((x0+x1)/2, (y0+y1)/2, 6)); sk = dict(wide=1.5, tall=1.75, runs=.10)
    case(x0, x1, y0, y1, k, [(T, 0), (6.0, 0)], WHITE3, 110, 1., ((0, 0),), top=False, **sk); case(x0, x1, y0, y1, k, [(6.0, 0), (9.2, 0)], WHITE3, 111, 1., ((0, 0),), top=False, **sk); r = case(x0, x1, y0, y1, k, [(9.2, 0), (12.0, 0), (zp, .40)], WHITE3, 112, 1., ((0, 0),), **sk)
    P, Q = (x0+k, y0), (x1-k, y0); [girdle(r[0], a, b, GUN, .04) for a, b in ((T, .72), (6.0, 6.5), (9.2, 9.7))]
    for z0, z1, lo, hi, s in ((T, 6.0, 1.3, 5.3, 1), (6.0, 9.2, 6.85, 8.85, 2), (9.2, 12.0, 9.98, 11.62, 3)): window3(P, Q, z0, z1, (.12, 1.05, lo, hi), mid.xy, s)
    [louvre((x1, a), (x1, b), z0, z1, n) for a, b, z0, z1, n in ((5.2, 7.2, 6.95, 8.75, 8), (5.2, 7.2, 10.1, 11.6, 7))]; door((x1, 5.3), (x1, 6.5), .80, 3.0, 'bdb8ad', 113); signplate((x1, 6.95, 2.0), (1, 0, 0)); [louvre((b, y1), (a, y1), z0, z1, n) for a, b, z0, z1, n in ((13.1, 14.9, 6.95, 8.75, 8), (13.1, 14.9, 10.1, 11.6, 7))]; louvre((x0, 7.4), (x0, 5.0), 10.1, 11.6, 7)
    r = case(x0, 14.5, y1, 9.8, (.02, .02, .30, .30), [(T, 0), (3.5, 0), (4.05, .42)], WHITE3, 115, 1., ((0, 0), (1, 0)), **sk); girdle(r[0], T, .62, GUN, .04, 1., (0,)); clad_box(14.50, 14.53, 8.42, 9.58, .55, 1.80, GUN2, 116); strips(14.53, 1, 8.50, 9.50, .62, 1.72)
    # platform
    q = .46; F = [(x0+q, 5.42), (x0+q, y0+q+.35), (x0+q+.35, y0+q), (14.88, y0+q)]; fence([(*p, zp) for p in F]); fence([(x0+q, 6.98, zp), (x0+q, 5.98, zp)]); fence([(*p, zp) for p in ((15.52, 4.30), (15.52, 4.62), (x1-q, 4.85), (x1-q, 7.6), (14.66, 7.6))]); fence([(14.88, y0+q, zp), (14.88, 4.30, zp)]); tint(1., GUN); block(14.86, 15.54, 4.28, 4.72, zp-.06, zp, COAT); far() or [rod(COAT, (x, 4.32, zp-.08), (x, 4.62, zp-.62), .06) for x in (14.92, 15.48)]; ladder2(15.20, 4.10, zp+1.1, (6.2, 9.4))
def window3(P, Q, z0, z1, hole, mid, seed):
    """A wall with one tall clear window; behind it a lit room with a steel shaft and a dark floor."""
    p, q = V((*P, 0)), V((*Q, 0)); d = (q-p).normalized(); a, b, lo, hi = hole; w = (q-p).length; m = V((*mid, 0))
    for u0, u1, h0, h1 in ((0, a, z0, z1), (b, w, z0, z1), (a, b, z0, lo), (a, b, hi, z1)): clad([p+d*u0+UP*h0, p+d*u1+UP*h0, p+d*u1+UP*h1, p+d*u0+UP*h1], (*mid, (h0+h1)/2), WHITE3, 120+seed, 1.5, 1.75, runs=.1)
    gran.niche(P, Q, hole, .8, '59636a', 1., '8b9498'); n = V((-d.y, d.x, 0)); c = p+d*(a+b)/2+n*.42; far() or bright_up((c.x, c.y), [(lo+.02, .17), (hi-.02, .17)], 16); tint(.9, TEAL); far() or box(COAT, c+n*.05+UP*(lo+.42), (.5, .4, .7)); gran.sash(P, Q, hole, .07, GUN, CLEAR, lod(2, 1, 0) if hi-lo < 3 else lod(4, 3, 0)); F = [p+d*u+UP*h-n*.02 for u, h in ((a, lo), (b, lo), (b, hi), (a, hi))]; gran.glare(F, .15, .4, .3)
def rubber3():
    """The rubber extruder on the platform: barrel and gearbox to the north, hopper on top, the head through which the bare wire runs into the curing pipe."""
    zp = TOWER[4]; T0 = V(HEAD3); u = V((1, 0, 2*(HEAD3[2]-TAIL3[2])/(HEAD3[0]-TAIL3[0]))).normalized(); H_ = T0+u*.72; x, y, z = H_
    with spot(T0-u*.10, u): bright([(0, .30), (0, .47), (.22, .47), (.22, .38), (.34, .38)], None, .95, 34); near() and gran.bolts(.11, .47, 14, .06, STAINLESS, 0., 0)
    with spot(T0+u*.22, u): case_prism([(0, .46), (.95, .46), (1.12, .30), (1.12, 0)], GUN)
    clad_box(x-.05, x+.33, y-.24, y+.24, zp, z-.28, GUN, 130); case(x-.30, x+1.75, 7.02, 7.78, .12, [(zp-.42, 0), (z+.35, 0), (z+.52, .14)], WHITE3, 131, wide=1.2, tall=1.2); case(x+.62, x+1.75, 5.10, 6.62, .12, [(zp, 0), (zp+1.78, 0), (zp+1.92, .12)], WHITE3, 132, wide=1.3, tall=2.); louvre((x+.80, 5.10), (x+1.57, 5.10), zp+.35, zp+1.5, 6)
    with spot((x, y+.38, z), 'Y'): bright([(0, .34), (.16, .34), (.16, .26), (.86, .26), (.86, .36), (.95, .36)], None, 1., 30); [paint_local([(a, .26), (a, .325), (a+.18, .325), (a+.18, .26)], GUN, 26) for a in (.26, .58)]
    with here(x, 6.78): bright([(z+.22, .15), (z+.46, .15), (z+.88, .42), (z+1.62, .42), (z+1.76, .30), (z+1.80, .10), (z+1.92, .10), (z+1.92, 0)], None, 1., 32)
def pulleys3():
    """The bare wire's way from the harp to the head on the platform. It comes down beside the last strand, turns north, then east, and goes over a large wheel down into the head, straight along the pipe."""
    u = V((1, 0, 2*(HEAD3[2]-TAIL3[2])/(HEAD3[0]-TAIL3[0]))).normalized(); y = HEAD3[1]; Q = V(HEAD3)+u*2.30; R_, r = .42, .30; C_ = Q+V((-u.z, 0, u.x))*R_; zw = C_.z+R_; o = THICK+.004; xs = XH-(RB+(RT-RB)*(zw-ZB)/(ZT-ZB)+o); y0 = YS[-1]+.11; q = r-.03; Q = C_+V((u.z, 0, -u.x))*(R_-.03)
    def sheave(c, axis, r):
        with spot(V(c)-V(axis)*.05, axis): bright([(0, .05), (0, r+.02), (.03, r+.02), (.05, r-.03), (.07, r+.02), (.10, r+.02), (.10, .05)], None, .95, 24)
    A_, B_ = V((xs, y0+r, zw+r)), V((xs+r, y-r, zw)); sheave(A_, (1, 0, 0), r); sheave(B_, (0, 0, 1), r); sheave(C_, (0, 1, 0), R_); arc = lambda c, a, b, r, i, j, n: [c+i*(r*math.cos(a+(b-a)*k/n))+j*(r*math.sin(a+(b-a)*k/n)) for k in range(n+1)]; X, Y = V((1, 0, 0)), V((0, 1, 0)); a1 = math.atan2(-u.x, u.z); n = lod(6, 4, 2)
    rope([(xs, YS[-1], zw+3.4), (xs, YS[-1]+.03, zw+2.6), *arc(A_, math.pi, 1.5*math.pi, q, Y, UP, n), *arc(B_, math.pi, .5*math.pi, q, X, Y, n), *arc(C_, .5*math.pi, a1, R_-.03, X, UP, n+3), V(HEAD3)+u*1.2], .024, COPPERW, 1.1, None, None, (.030, .045))
    # a beam from the harp's mast to a post on the cabinet carries the first two wheels, the post also the third
    xb, zb, px = xs+.46, zw+.62, C_.x; clad_box(xb-.08, xb+.08, MB-.20, y+.40, zb, zb+.18, GUN, 140); clad_box(xb-.06, XH-.38, MB-.14, MB+.14, zb-.03, zb+.21, GUN, 141); clad_box(px-.08, px+.08, y+.22, y+.38, TOWER[4]+1.86, zb+.18, GUN, 142); clad_box(xb-.06, px+.06, y+.23, y+.37, zb+.01, zb+.17, GUN, 143)
    tint(1., GUN2); block(xb-.05, xb+.05, A_.y-.07, A_.y+.07, A_.z-.07, zb+.01, COAT); block(B_.x-.05, xb+.05, B_.y-.06, B_.y+.06, zb-.12, zb+.01, COAT); tint(.9, STEELP); rod(ZINC, tuple(A_), (xb, A_.y, A_.z), .08); rod(ZINC, tuple(B_), (B_.x, B_.y, zb-.02), .08); rod(ZINC, tuple(C_), (C_.x, y+.30, C_.z), .11)
def case_prism(prof, hue):
    """An eight-sided dark casing round the local z axis, pointed at its head."""
    c = lin(hue, 1.05); [faces(COAT, [polar(r, math.tau*(i+k+.5)/8, z) for z, r in ((z0, r0), (z1, r1)) for k in (0, 1)], [(0, 1, 3, 2)], False, [[x*(.9+.12*((i*3) % 4)/3) for x in c]]*4) for (z0, r0), (z1, r1) in zip(prof, prof[1:]) for i in range(8)]; faces(COAT, [polar(prof[0][1], math.tau*(i+.5)/8, prof[0][0]) for i in range(8)], [tuple(range(8))[::-1]], False, [c]*8)
def curing3():
    """The curing pipe: polished steel in a hanging curve from the head on the tower to the turning house, with flanges and three trestles on the hall's ribs."""
    n = lod(36, 18, 9); S_ = [V((HEAD3[0]+(TAIL3[0]-HEAD3[0])*i/n, YP-.05, curve3(HEAD3[0]+(TAIL3[0]-HEAD3[0])*i/n))) for i in range(n+1)]; steel_tube(S_, .30, .001); way = lambda x: V((1, 0, 2*(HEAD3[2]-TAIL3[2])*(x-TAIL3[0])/(HEAD3[0]-TAIL3[0])**2)).normalized()
    for x in (11.55, 10.65, 9.40, 8.30, 7.15, 6.0, 4.75, 3.65):
        with spot(V((x, YP-.05, curve3(x))), way(x)): bright([(-.10, .29), (-.10, .43), (-.012, .43), (-.012, .40), (.012, .40), (.012, .43), (.10, .43), (.10, .29)] if near() else [(-.10, .29), (-.10, .43), (.10, .43), (.10, .29)], None, .95, 30); near() and gran.bolts(-.10, .365, 14, .05, STAINLESS, 0., -1); near() and gran.bolts(.10, .365, 14, .05, STAINLESS)
    for x in (9.76, 5.34, 3.02):
        z = curve3(x); d = way(x); y = YP-.05; tint(1., GUN); [bar(COAT, (x, y+s*.62, 8.22), (x, y+s*.22, z-.36), .13) for s in (-1, 1)]; block(x-.12, x+.12, y-.80, y+.80, 8.18, 8.27, COAT); z-8.2 > 2.5 and rod(COAT, (x, y-.46, 8.2+(z-8.2)*.36), (x, y+.46, 8.2+(z-8.2)*.36), .09)
        with spot(V((x, y, z)), d): paint_local([(-.13, .29), (-.13, .39), (.13, .39), (.13, .29)], GUN, 26)
        block(x-.13, x+.13, y-.30, y+.30, z-.42, z-.30, COAT) if not tint(1., GUN) else None
TURN = (1.30, 2.62, 4.60, 8.00)
def turning3():
    """The turning house: the finished cable comes in level at the top, goes down over a wheel and out onto the reel."""
    x0, x1, y0, y1 = TURN; k = (.05, .35, .35, .05); mid = V((1.96, 6.3, 5)); sk = dict(wide=1.4, tall=1.75, runs=.10); r = case(x0, x1, y0, y1, k, [(T, 0), (6.4, 0)], WHITE3, 140, 1., ((0, 6),), top=False, **sk); u = case(x0, x1, y0, y1, k, [(6.4, 0), (10.0, 0), (10.6, .38)], WHITE3, 141, 1., ((0, 6),), **sk); girdle(r[0], T, .72, GUN, .04, 1., (6,)); girdle(u[0], 6.4, 6.9, GUN, .04)
    P, Q = (x0, y1-.05), (x0, y0+.05); wide = y1-y0-.1
    def west(z0, z1, holes):       # the west wall with its openings, given in y
        ys = sorted({y0+.05, y1-.05, *(q for h in holes for q in h[:2])})
        for a, b in zip(ys, ys[1:]):
            h = [h for h in holes if h[0] <= a and h[1] >= b]
            for c, d in (((z0, h[0][2]), (h[0][3], z1)) if h else ((z0, z1),)): clad([(x0, b, c), (x0, a, c), (x0, a, d), (x0, b, d)], mid, WHITE3, 142, 1.3, 1.75, runs=.1)
    top = [(5.19+.80*i, 5.19+.80*i+.62, 7.45, 9.65) for i in range(3)]; west(6.4, 10.0, top); west(T, 6.4, [(5.05, 7.55, 1.05, 5.25)])
    for a, b, lo, hi in top: hole = (y1-.05-b, y1-.05-a, lo, hi); gran.niche(P, Q, hole, .95, '59636a', 1., '8b9498'); gran.sash(P, Q, hole, .06, GUN, CLEAR, lod(1, 1, 0)); a > 6.5 and gran.glare([(x0-.03, b, lo), (x0-.03, a, lo), (x0-.03, a, hi), (x0-.03, b, hi)], .15, .3, .3)
    xw, zw, rw = 1.82, TAIL3[2]-.40, .40       # the wheel that turns the finished cable down, and the cable
    if not far():
        with spot((xw, TAIL3[1]-.09, zw), 'Y'): bright([(0, .05), (0, rw+.03), (.02, rw+.03), (.05, rw-.02), (.08, rw+.03), (.10, rw+.03), (.10, .05)], None, .95, 26)
        rope([(2.30, YP-.05, TAIL3[2]), *[(xw+rw*math.cos(a), YP-.05, zw+rw*math.sin(a)) for a in (math.pi*k/8 for k in range(4, 9))], (xw-rw, YP-.05, 7.42)], .035, '34373a', 1.2, 6)
    hole = (y1-.05-7.55, y1-.05-5.05, 1.05, 5.25); gran.niche(P, Q, hole, 1.16, '3a4247', 1., '2b3135')
    with spot((x1, YP-.05, TAIL3[2]), 'X'): bright([(-.02, .56), (.12, .56), (.12, .29)], None, .95, 34); near() and gran.bolts(.12, .46, 16, .06, STAINLESS)
REEL = (1.36, 6.30, 3.15)
def reelcase3():
    """The glass front of the reel, joined to the turning house, and the two stands that hold its shaft."""
    x0, x1, y0, y1 = .25, 1.30, 4.75, 7.85; K_ = (.32, .02, .02, .32); r = case(x0, x1, y0, y1, K_, [(T, 0), (.98, 0), (1.05, .05)], WHITE3, 150, 1., ((0, 2), (1, 2))); girdle(r[0], T, .62, GUN, .04, 1., (2,)); zt = 5.35; case(x0, x1, y0, y1, K_, [(zt, 0), (zt+.22, 0), (zt+.62, .34)], WHITE3, 151, 1., ((0, 2), (1, 2)), foot=True)
    C = gran.outline(x0+.05, x1, y0+.05, y1-.05, K_, 0.); at = lambda i, h: V((*C[i % 8].xy, h)); tint(1., GUN); w = lod(.07, .08, .10); [rod(COAT, at(i, 1.05), at(i, zt), w) for i in (0, 5, 6, 7)]; [rod(COAT, a, b, w) for a, b in (((x0+.05, 6.3, 1.05), (x0+.05, 6.3, zt)),)]; [rod(COAT, at(i, 1.09), at(i+1, 1.09), w) for i in (5, 6, 7, 0)]
    for i in (5, 6, 7, 0): pane([at(i, 1.08), at(i+1, 1.08), at(i+1, zt-.02), at(i, zt-.02)], (.12, .22, .2) if i == 6 else None)
    for y, s in ((5.12, -1), (7.46, 1)): tint(1., GUN); plate_y(y, .05, [(REEL[0]-.60, 1.05), (REEL[0]+.60, 1.05), (REEL[0]+.17, REEL[2]+.17), (REEL[0]-.17, REEL[2]+.17)])
def plate_y(y, t, q):
    """A flat plate that stands across y with four corners (x, height)."""
    P_ = [V((a, y+s*t, b)) for s in (-1, 1) for a, b in q]; F = ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)); faces(COAT, P_, F)
def reel3():
    """The big cable reel with its spoked steel sides, round its own axis, which points north."""
    w = .94; black = '34373a'; [wound((0, 0), .80, -w, w, .12, black, 1.3, 34, 5)]; tint(.9, STEELP); rev(ZINC, [(-w-.30, 0), (-w-.30, .09), (w+.30, .09), (w+.30, 0)], 14)
    for s in (-1, 1):
        a, b = sorted((s*w, s*(w+.09))); bright([(a, .93), (a, 1.0), (b, 1.0), (b, .93)], None, 1., 44); tint(.55, STEELP); far() and cover(s*(w+.05), .96, '7d7a76', STAINLESS, 0, s); far() or rev(ZINC, [(a, 1.0), (a, .20)] if s > 0 else [(b, .20), (b, 1.0)], 34); bright([(a, .24), (b, .24), (b+s*.0, 0)] if s > 0 else [(a, 0), (a, .24), (b, .24)], None, .9, 20)
        if not far():
            for i in range(10): u, q = polar(1, math.tau*i/10), polar(1, math.tau*i/10+math.pi/2); tint(1.05, 'c4bfb7'); g.hexa(STAINLESS, [u*d+q*k+UP*z for z in (s*(w+.03), s*(w+.085)) for d, k in ((.20, -.06), (.20, .06), (.95, .045), (.95, -.045))])
def plastic3():
    """The closed plastic extruder in front of the reel: a steel silo, a dark die box, three bars in a trough of water."""
    x0, x1, y0, y1 = .50, 2.42, .55, 4.32; r = case(x0, x1, y0, y1, .32, [(T, 0), (1.12, 0), (1.22, .06)], WHITE3, 160, top=False, tall=1.2); girdle(r[0], T, .52, GUN, .04); q = (.85, 2.07, .85, 2.62); o = r[-1]; ring_top(o, q, 1.22, WHITE3)
    a, b, c, d = q; F = [V((x, y, 1.22)) for x, y in ((a, c), (b, c), (b, d), (a, d))]; K = [V((v.x, v.y, .80)) for v in F]; tint(.6, STEELP); faces(STAINLESS, F+K, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]); faces(WATER, [V((v.x, v.y, 1.08)) for v in F], [(0, 1, 2, 3)], False, [[1.]*3]*4, [(v.x*.5, v.y*.5) for v in F]); tint(.8, STEELP); [rod(STAINLESS, u, w, .07, .04) for u, w in zip(F, F[1:]+F[:1])]
    for i in range(4): bar_round([(1.05+.27*i, 2.70, 1.15), (1.05+.27*i, 2.3, 1.13), (1.05+.27*i, 1.0, 1.13)], .055, 'dad7ce')
    case(.80, 2.12, 2.62, 3.28, .12, [(1.20, 0), (1.86, 0), (2.02, .12)], GUN, 161, wide=2.); x, y = 1.72, 3.74
    with here(x, y): bright([(1.22, .36), (1.34, .36), (1.34, .22), (1.72, .22), (2.10, .52), (4.62, .52), (4.86, .40), (5.0, .16), (5.12, .16)], None, 1., 36); tint(1., GUN); [rev(COAT, [(h-.06, .515), (h-.06, .575), (h+.06, .575), (h+.06, .515)], 32) for h in (2.35, 4.35)]
    run([(x, y, 5.10), (x, y, 6.65), (x, TURN[2]-.0, 6.65)], .11, STEELP, (True, True), .28); far() or [bar(COAT, (x+a_, y+b_, 1.22), (x+a_, y+b_, 2.30), .07) for a_, b_ in ((-.50, -.22), (-.50, .22), (.46, -.26), (.46, .26)) if not tint(1., GUN)]
def ring_top(o, q, z, hue):
    """A level top with a rectangular opening: `o` its eight corners from the south-west, `q` = (x0, x1, y0, y1) the opening."""
    a, b, c, d = q; I = [V((x, y, z)) for x, y in ((a, c), (b, c), (b, d), (a, d))]; tint(1.03, hue); faces(COAT, list(o)+I, [(0, 1, 9, 8), (1, 2, 9), (2, 3, 10, 9), (3, 4, 10), (4, 5, 11, 10), (5, 6, 11), (6, 7, 8, 11), (7, 0, 8)])
def tension3():
    """A slim cabinet at the end of the gallery straightens the wire before it goes to the harp."""
    t = tangent((XS[-1], ZW), (XH, ZB), RB+THICK, -1); at = lambda x: ZW+(t[1]-ZW)*(x-XS[-1])/(t[0]-XS[-1]); r = case(12.28, 12.62, .95, 1.95, .06, [(T, 0), (2.62, 0), (2.70, .06)], WHITE3, 170, wide=2.); girdle(r[0], T, .52, GUN, .03); [die_ring((x, YW+(YS[0]-YW)*.4, at(x)), (s, 0, 0), .12, .05) for x, s in ((12.28, -1), (12.62, 1))]
def harpwire3():
    strands(); o = THICK+.004; t = tangent((XS[-1], ZW), (XH, ZB), RB+o, -1); y1 = YS[0]; P = lambda x: (x, YW+(y1-YW)*(x-XS[-1])/(t[0]-XS[-1]), ZW+(t[1]-ZW)*(x-XS[-1])/(t[0]-XS[-1])); rope([(XS[-1], YW, ZW), P(12.24)], .026, COPPERW, 1.1, None, None, (.030, .045)); rope([P(12.66), P(t[0])], .026, COPPERW, 1.1, None, None, (.030, .045))
def eyes3():
    """What watches the plant in place of people: cameras on short masts and a terminal at the gallery."""
    if not far():
        for x, y, z, h, a in ((1.84, 5.10, 10.59, .75, -2.2), (13.55, 7.42, TOWER[4]+3.05, .70, -2.6), (4.15, 7.62, 8.02, .60, 2.4)):
            tint(1., GUN); rod(COAT, (x, y, z-.12), (x, y, z+h), .055); u, w = polar(1, a), polar(1, a+math.pi/2); c = V((x, y, z+h+.07)); g.hexa(COAT, [c+u*d+w*q+UP*k for k in (-.07, .07) for d, q in ((-.16, -.065), (.20, -.065), (.20, .065), (-.16, .065))]); near() and (tint(1., STEELP), rod(ZINC, c+u*.20, c+u*.235, .09))
    tint(1., WHITE3); block(7.42, 7.62, .42, .56, T, 1.18, COAT); g.hexa(COAT, [V((x, y, z)) for q in (0, .07) for x, y, z in ((7.30, .30, 1.14+q), (7.74, .30, 1.14+q), (7.74, .62, 1.30+q), (7.30, .62, 1.30+q))]); far() or (tint(1., '2f6f78'), faces(COAT, [V((x, y, z)) for x, y, z in ((7.34, .335, 1.234), (7.70, .335, 1.234), (7.70, .585, 1.359), (7.34, .585, 1.359))], [(0, 1, 2, 3)]))
def grade3():
    draws = [ground3, table3, hall3, press3, rail3, drums3, harp3, harpwire3, tension3, tower3, rubber3, pulleys3, curing3, turning3, reelcase3, plastic3, eyes3]
    x = SHOULDER[0]; moving = moving_common(None, 8)+[('DrawingReel', REEL, (0, 1, 0), reel3), ('DrawingFan', FAN3, None, fan3), ('DrawingRam', (RX3, YP, ZP3), (1, 0, 0), ram3), ('DrawingBillet', (BX3, YP, ZP3), (1, 0, 0), billet3), ('DrawingBilletNext', (BX3, 8.05, ZP3), (1, 0, 0), billet3), ('DrawingRobot', SHOULDER, None, arm3a), ('DrawingRobotArm', (x, *E3), None, arm3b), ('DrawingRobotHand', (x, *HAND), None, hand3)]
    return draws, moving


# ------------------------------------------------------------------ the three grades
def moving_common(caps, spokes):
    """The caps of the drums and the harp's two wheels."""
    return [(f'DrawingDrum{i+1}', (x, DY, DZ+DH), None, (lambda h: lambda: drum_cap(h))(caps[i] if caps else None)) for i, x in enumerate(XS)]+[('DrawingWheelTop', (XH, HM, ZT), (0, 1, 0), lambda: harp_wheel(RT, spokes)), ('DrawingWheelLow', (XH, HM, ZB), (0, 1, 0), lambda: harp_wheel(RB, spokes))]
def grade1():
    draws = [yard, table1, stock1, drums1, rodcoil1, harpframe1, harpwire1, bench1, motor1, house1, ladder1, heater1, extruder1, hood1, tub1, crate1, rack1, hoists1, frames1]
    y = BENCH; z = ZR
    moving = moving_common([OLD[k] for k in ('white', 'blue', 'teal', 'ochre')], 6)+[('DrawingGear', GEAR, (0, 1, 0), bigwheel1), ('DrawingPinion', PINION, (0, 1, 0), pinion1), ('DrawingIdler', (IDLER, y, GEAR[2]), (0, 1, 0), idler1), ('DrawingCarriage', (CART, y, z), None, cart1), ('DrawingRod', (HEADX, y, z), (1, 0, 0), drawn1), ('DrawingChainLow', (CART, y, z), None, chainlow1), ('DrawingChainTop', (CART, y, z), None, chaintop1)]
    return draws, moving
def main(grade=1):
    style = {1: 1, 2: 3, 3: 4}[grade]
    for m in (con, gran, *((salt, salt.elec, salt.tank) if grade == 1 else ())): m.plot(vars(m), style, 16., 10.)
    plot(globals(), style, 16., 10.); measure(grade); globals()['G'] = grade
    if grade == 1: salt.tank.measure(1)
    else: gran.measure(2); gran.MOT, gran.DARK, gran.CLEAR, gran.GLARE = TEAL, GUN, CLEAR, GLARE; gran.lean(); globals().update({k: vars(gran)[k] for k in ('bar', 'fence', 'ladder', 'collar', 'motor_up', 'motor_on')})
    if grade == 1: con.WOOD = salt.tank.WOOD = TIMBER; con.wood = salt.wood_
    draws, moving = globals()[f'grade{grade}']()
    marks = {'Port_solids_in': (0, 9., BELT), 'Port_goods_out': (16., 9., BELT)}
    finish('drawing', grade, draws, marks, TOP[grade], moving, finishes_)
if __name__ == '__main__': main()
