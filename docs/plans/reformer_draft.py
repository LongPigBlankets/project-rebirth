"""Free drafts at true scale: the Reformer with its cooler inside (20 x 26 m), and the small Heat Exchanger (2 x 6 m) between the game's
own Gas Reactor and Contactor. blender -b --factory-startup --python docs/plans/reformer_draft.py -- reformer|exchanger OUTPUT.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
from draft_shapes import *
from draft_shapes import V
WHAT, OUT = sys.argv[sys.argv.index("--")+1:][:2]
OX = mat("casing", "a4573f", .5, .1, .08); PALE = mat("pale", "c3c6c2", .4, .3); BLUE = mat("blue", "4f7f82", .4, .2); CLAY = mat("clay", "a9aaa6", .7); GLOW = mat("glow", "ff8a2a", .5)
GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .33, .04, 1); GLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3
def shell(a, b, r, m, saddle=.25):
    """A lying shell with a bolted head at each end."""
    drum(a, b, r, m, (.22, .78), saddle); a, b = V(a), V(b); d = (b-a).normalized(); L = (b-a).length
    for t in (.13, .87): p = a+d*L*t; tube([p-d*r*.10, p-d*r*.01], r*1.16, STEEL); tube([p+d*r*.01, p+d*r*.10], r*1.16, STEEL)

if WHAT == "reformer":
    ground(20, 26)
    # The furnace, west: a box on legs, burners in its floor, rows of tubes hanging from its roof.
    x0, x1, y0, y1 = 1.2, 11.2, 3.2, 21.2
    for x in (x0+.5, (x0+x1)/2, x1-.5):
        for i in range(5): y = y0+.5+(y1-y0-1)*i/4; box(x-.2, x+.2, y-.2, y+.2, .25, 3., DARK)
    box(x0, x1, y0, y1, 2.8, 3.2, DARK); box(x0, x1, y0, y1, 3.2, 14.6, OX)
    for i in range(10):
        y = y0+(y1-y0)*i/9
        for x in (x0, x1): box(x-.14, x+.14, y-.1, y+.1, 2.8, 14.8, DARK)
    for i in range(6): x = x0+(x1-x0)*i/5; [box(x-.1, x+.1, y-.14, y+.14, 2.8, 14.8, DARK) for y in (y0, y1)]
    for z in (6.8, 10.6): [box(x0-.12, x1+.12, y-.12, y+.12, z-.1, z+.1, DARK) for y in (y0, y1)]; [box(x-.12, x+.12, y0, y1, z-.1, z+.1, DARK) for x in (x0, x1)]
    for i in range(9): y = y0+(y1-y0)*(i+.5)/9; [box(x-.05, x+.05, y-.3, y+.3, 4.2, 5., GLOW) for x in (x0-.02, x1+.02)]
    for x in (3., 5.2, 7.2, 9.4):
        tube([(x, y0+.8, 17.2), (x, y1-.8, 17.2)], .34, LAG); [tube([(x, y0+1.2+.72*i, 17.), (x+.5, y0+1.2+.72*i, 16.3), (x+.5, y0+1.2+.72*i, 14.5)], .09, STEEL, .3) for i in range(23)]; [tube([(x, y, 14.6), (x, y, 16.9)], .1, DARK) for y in (y0+1, (y0+y1)/2, y1-1)]
        for y in (6., 9.6, 13.2, 16.8, 20.): tube([(x, y, 1.6), (x, y, 2.9)], .3, STEEL)
        tube([(x, y0+.6, 1.5), (x, y1-.6, 1.5)], .13, YEL)
    tube([(3., y0+.9, 17.2), (9.4, y0+.9, 17.2)], .42, LAG); box(x0-.9, x0, y0, y1, 14.5, 14.62, GRATE); [tube([(x0-.85, y0, z), (x0-.85, y1, z)], .04, YEL) for z in (15.1, 15.7)]
    # Fumes leave by a duct to the Heat Source or chimney on the north side.
    box(3.4, 9., 21.2, 24.4, 6., 12.6, PALE); body(4.2, 8.2, 23.6, 26., 3., 7., PALE, .2); revolve((6.2, 22.8), [(12.6, 1.5), (13.6, 1.), (18.6, 1.), (18.6, .8)], PALE, 40)
    # The cooler, east: two heavy shells and a steam drum above them. Hot gas crosses over in one lagged, lined duct.
    tube([(11.2, 6.2, 5.2), (15.4, 6.2, 5.2), (15.4, 6.2, 3.6)], .95, LAG, 1.2)
    shell((15.6, 4.2, 2.9), (15.6, 20.8, 2.9), 1.75, BLUE); shell((15.6, 4.8, 7.3), (15.6, 20.2, 7.3), 1.45, PALE, 5.)
    frame(13., 18.6, 8., 8.4, 5.6); frame(13., 18.6, 16.6, 17., 5.6); frame(13.2, 18.4, 8., 17., 11.); drum((15.8, 7., 12.9), (15.8, 18., 12.9), 1.25, LAG, (.2, .8), 11.)
    for y in (9.4, 12.5, 15.6): tube([(17.3, y, 3.2), (18.6, y, 3.8), (18.6, y, 11.4), (16.7, y, 12.4)], .24, STEEL, .8); tube([(14.6, y, 12.2), (13.2, y, 11.4), (13.2, y, 8.6), (14.4, y, 7.8)], .2, STEEL, .7)
    tube([(15.6, 19., 4.6), (15.6, 19., 5.9)], .7, LAG); tube([(15.6, 6.4, 8.7), (15.6, 6.4, 9.8), (15.6, 2.4, 9.8), (15.6, 2.4, 1.2), (20., 2.4, 1.2)], .45, YEL, .8)
    box(12.8, 18.8, 7.6, 17.4, 11., 11.1, GRATE); [tube([(12.9, y, 11.7), (18.7, y, 11.7)], .04, YEL) for y in (7.7, 17.3)]
    [body(12.6+2.3*i, 14.4+2.3*i, 22.4, 24.6, .25, 2.6, PALE if i else BLUE, .1) for i in range(3)]; tube([(0, 1.6, 1.2), (10.4, 1.6, 1.2), (10.4, 1.6, 17.2), (9.4, 4.1, 17.2)], .3, DARK, .8)
    for x, y in ((12.4, 2.2), (17.8, 1.2)): person(x, y)
    pickup(6, -5.2); shoot(OUT, (10., 11.5, 7.4), 38, 1300, 1150, dict(furnace=(1.2, 12, 9), cooler=(17.3, 12, 3.), drum=(17., 12.5, 13.2), gas=(12.3, 5.3, 5.5), out=(15.6, 2.4, 6.)), d=(.62, -1., .60))
else:
    ground(14, 6)
    def game(name, x, y):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[2]/name)); new = [o for o in bpy.data.objects if o not in old]; top = [o for o in new if o.parent not in new]
        far = [o for o in new if any(k in o.name.upper() for k in ("LOD1", "LOD2", "_COL", "-COL"))]; print(name, [o.name for o in new][:14])
        for o in top: o.location.x += x; o.location.y += y; o.location.z += .25
        for o in far+[o for o in new if o.name.endswith(("_far", "_medium"))]: o.hide_render = True
        for o in new:                                   # plain grey: only the exchanger is new
            if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(CLAY)
    game("assets/buildings/gas_reactor/gas_reactor_g1.glb", 3, 3); game("assets/buildings/reviewed/contactor_g1.glb", 11, 3)
    x = 7.; box(6.1, 7.9, .5, 5.5, .25, .4, DARK)
    for z, m in ((1.45, BLUE), (3.15, PALE)):
        shell((x, .45, z), (x, 5.55, z), .68, m, z-.9)
        for y in (1.05, 4.95): tube([(x, y, z), (x, y, z+.95)], .2, LAG)
    [box(x+a-.07, x+a+.07, y-.07, y+.07, .3, 4.2, DARK) for a in (-.86, .86) for y in (1.6, 4.4)]; [box(x-.93, x+.93, y-.07, y+.07, 4.1, 4.25, DARK) for y in (1.6, 4.4)]
    tube([(6., 3., .70), (6.5, 3., .70), (6.5, 3., 1.4)], .24, LAG, .3); tube([(8., 3., .70), (7.72, 3., .70), (7.72, 3., 3.1), (7.4, 3., 3.1)], .24, LAG, .3)
    for y, z in ((.0, 1.45), (6., 3.15)): tube([(x, y, z), (x, .6 if y == 0 else 5.4, z)], .17, STEEL)
    person(4.8, -.9, 0); person(9.4, -1.1, 0)
    shoot(OUT, (7, 2.6, 2.6), 19, 1300, 900, dict(hx=(7, .6, 3.9), a=(3, 0, .3), b=(11, 0, .3)), d=(-.42, -1., .62))
